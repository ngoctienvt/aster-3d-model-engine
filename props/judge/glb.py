"""Read a delivered GLB without Blender or Godot. Points come back +Z up, facing -Y, in metres."""
import io
import json
import struct
from pathlib import Path
import numpy as np
from PIL import Image

KIND = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDTH = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


class Glb:
    def __init__(self, path):
        raw = Path(path).read_bytes()
        if raw[:4] != b'glTF':
            raise ValueError(f'{path} is not a binary glTF file')
        size = struct.unpack_from('<I', raw, 12)[0]
        self.doc = json.loads(raw[20:20 + size])
        self.bin = raw[28 + size:]
        self.bytes = len(raw)

    def read(self, index):
        a = self.doc['accessors'][index]
        if 'sparse' in a or 'bufferView' not in a:
            raise ValueError('Sparse or empty accessors are not supported')
        view, kind, width = self.doc['bufferViews'][a['bufferView']], KIND[a['componentType']], WIDTH[a['type']]
        start, item = view.get('byteOffset', 0) + a.get('byteOffset', 0), np.dtype(kind).itemsize * width
        stride = view.get('byteStride', item)
        if stride == item:
            out = np.frombuffer(self.bin, kind, a['count'] * width, start).reshape(-1, width)
        else:
            rows = np.frombuffer(self.bin, np.uint8, stride * (a['count'] - 1) + item, start)
            out = np.lib.stride_tricks.as_strided(rows, (a['count'], item), (stride, 1)).copy().view(kind).reshape(-1, width)
        if a.get('normalized') and kind is not np.float32:
            out = out.astype(np.float32) / np.iinfo(kind).max
        return out

    def image(self, material):
        """Base colour picture of a material as floats, or None."""
        pbr = self.doc['materials'][material].get('pbrMetallicRoughness', {})
        if 'baseColorTexture' not in pbr:
            return None
        img = self.doc['images'][self.doc['textures'][pbr['baseColorTexture']['index']]['source']]
        view = self.doc['bufferViews'][img['bufferView']]
        start = view.get('byteOffset', 0)
        return np.asarray(Image.open(io.BytesIO(self.bin[start:start + view['byteLength']])).convert('RGB'), np.float32) / 255

    def pieces(self):
        """Every drawn surface: points, triangles, corner colours source and bone weights."""
        out = []
        for mesh in self.doc.get('meshes', []):
            for p in mesh['primitives']:
                a = p['attributes']
                v = self.read(a['POSITION']).astype(float)
                f = self.read(p['indices']).reshape(-1, 3).astype(np.int64) if 'indices' in p else np.arange(len(v)).reshape(-1, 3)
                n = self.read(a['NORMAL']).astype(float) if 'NORMAL' in a else np.zeros_like(v)
                out.append(dict(v=np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1), n=np.stack([n[:, 0], -n[:, 2], n[:, 1]], 1), f=f, material=p.get('material'),
                                uv=self.read(a['TEXCOORD_0']).astype(float) if 'TEXCOORD_0' in a else None,
                                joints=self.read(a['JOINTS_0']) if 'JOINTS_0' in a else None,
                                weights=self.read(a['WEIGHTS_0']) if 'WEIGHTS_0' in a else None))
        return out

    def joint(self, name):
        """Position of a bone in the skin's own order, or None."""
        for skin in self.doc.get('skins', []):
            for k, node in enumerate(skin['joints']):
                if self.doc['nodes'][node].get('name') == name:
                    return k
        return None


def with_closed_jaw(glb, pivot, degrees):
    """Pieces with the jaw bone turned shut around the side axis; design sheets show a closed mouth."""
    # Normals stay in the resting pose, so folds must be read from glb.pieces() itself.
    jaw = glb.joint('jaw')
    a = np.radians(-degrees)
    turn = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
    out = []
    for p in glb.pieces():
        if jaw is not None and p['joints'] is not None:
            share = np.where(p['joints'] == jaw, p['weights'], 0).sum(1, keepdims=True)
            p = {**p, 'v': p['v'] * (1 - share) + ((p['v'] - pivot) @ turn.T + pivot) * share}
        out.append(p)
    return out
