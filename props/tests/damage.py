"""Does the picture reviewer notice real faults? python props/tests/damage.py OUT_DIR

Makes damaged copies of the delivered tiger in OUT_DIR (never in props/out), photographs them in Godot and asks the reviewer.
Costs eight short AI calls, so it is run by hand after changes to review.py, its questions or its model.
"""
import io
import json
import shutil
import struct
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'props' / d) for d in ('judge', 'creature')]
from glb import Glb                              # noqa: E402
from load import load                            # noqa: E402
import review                                    # noqa: E402

NAME = 'jade_tiger'
GODOT = '/c/Users/PC/Desktop/Godot_v4.8-stable_win64.exe/Godot_v4.8-stable_win64_console.exe'
BASH = r'C:\Program Files\Git\bin\bash.exe'
CAUGHT = {'tail': 'review-tail-tuft', 'eye': 'review-eyes-open', 'colour': 'review-main-colours', 'hole': 'review-holes'}


class Copy(Glb):
    """A GLB held in memory whose points, triangles and colour picture can be overwritten."""
    def __init__(self, path):
        super().__init__(path)
        self.bin = bytearray(self.bin)

    def put(self, index, rows):
        a = self.doc['accessors'][index]
        view = self.doc['bufferViews'][a['bufferView']]
        old = self.read(index)
        raw = np.asarray(rows, old.dtype).reshape(old.shape).tobytes()
        if view.get('byteStride', old.dtype.itemsize * old.shape[1]) != old.dtype.itemsize * old.shape[1]:
            raise ValueError('Interleaved data cannot be overwritten')
        start = view.get('byteOffset', 0) + a.get('byteOffset', 0)
        self.bin[start:start + len(raw)] = raw

    def paint(self, material, change):
        out = io.BytesIO()
        Image.fromarray((np.clip(change(self.image(material)), 0, 1) * 255).astype(np.uint8)).save(out, 'PNG')
        pbr = self.doc['materials'][material]['pbrMetallicRoughness']
        img = self.doc['images'][self.doc['textures'][pbr['baseColorTexture']['index']]['source']]
        self.bin = self.bin + b'\0' * (-len(self.bin) % 4)
        self.doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(self.bin), 'byteLength': out.tell()})
        self.bin = self.bin + out.getvalue()
        img.update(bufferView=len(self.doc['bufferViews']) - 1, mimeType='image/png')

    def save(self, path):
        self.bin = self.bin + b'\0' * (-len(self.bin) % 4)
        self.doc['buffers'][0]['byteLength'] = len(self.bin)
        head = json.dumps(self.doc).encode()
        head += b' ' * (-len(head) % 4)
        path.write_bytes(struct.pack('<4sIII4s', b'glTF', 2, 28 + len(head) + len(self.bin), len(head), b'JSON') + head + struct.pack('<I4s', len(self.bin), b'BIN\0') + bytes(self.bin))


def damaged(kind, spec):
    glb = Copy(ROOT / 'props' / 'out' / NAME / f'{NAME}.glb')
    prims = [p for m in glb.doc['meshes'] for p in m['primitives']]
    pieces = glb.pieces()
    if kind == 'tail':
        goal = max(spec.tips(), key=lambda p: p[1])
        v = pieces[0]['v'].copy()
        near = np.linalg.norm(v - goal, axis=1) < .26
        root = v[near][v[near][:, 1].argmin()]
        v[near] = root + (v[near] - root) * .05
        glb.put(prims[0]['attributes']['POSITION'], np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1))
    elif kind == 'eye':
        for p, prim in zip(pieces[1:], prims[1:]):
            v = p['v'] + [0, .05, 0]
            glb.put(prim['attributes']['POSITION'], np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1))
    elif kind == 'colour':
        glb.paint(prims[0]['material'], lambda c: np.where(np.abs(c - spec.COLORS['body']).max(2, keepdims=True) < .25, c[..., [2, 1, 0]], c))
    elif kind == 'hole':
        f = pieces[0]['f'].copy()
        middle = pieces[0]['v'][f].mean(1)
        side = middle[:, 0].max() * np.array([1, 0, 0]) + np.array([0, np.median(middle[:, 1]), np.median(middle[:, 2])])
        f[np.linalg.norm((middle - side) * [.4, 1, 1], axis=1) < .11] = 0
        f[np.linalg.norm((middle - side * [-1, 1, 1]) * [.4, 1, 1], axis=1) < .11] = 0
        glb.put(prims[0]['indices'], f)
    return glb


def main():
    out = Path(sys.argv[1]).resolve()
    viewer = ROOT / 'props' / 'viewer'
    spec = load(NAME, True)
    names = {k: f'damaged_{k}' for k in CAUGHT}
    try:
        for kind, name in names.items():
            damaged(kind, spec).save(viewer / f'{name}.glb')
            (out / kind / 'shots').mkdir(parents=True, exist_ok=True)
        subprocess.run([BASH, '-c', f'cd "{viewer.as_posix()}" && "{GODOT}" --headless --path . --import'], capture_output=True, timeout=100)
        for kind, name in names.items():
            subprocess.run([BASH, '-c', f'cd "{viewer.as_posix()}" && "{GODOT}" --path . --script res://creature.gd -- {name} "{(out / kind / "shots").as_posix()}"'], capture_output=True, timeout=60, check=True)
    finally:
        for name in names.values():
            for file in viewer.glob(f'{name}*'):
                shutil.rmtree(file) if file.is_dir() else file.unlink()
    with ThreadPoolExecutor(2) as pool:
        results = dict(zip(names, pool.map(lambda k: review.creature(NAME, out / k / 'shots')[0], names)))
    missed = 0
    for kind, r in results.items():
        (out / kind / 'review.json').write_text(json.dumps(r, indent=1, ensure_ascii=False), encoding='utf8')
        found = {c['id']: c['severity'] for c in r['cards']}
        hit = found.get(CAUGHT[kind]) == 'block'
        missed += not hit
        print('DAMAGED', kind, 'caught' if hit else 'MISSED', 'agreement', r['agreement'], found)
    sys.exit(1 if missed else 0)


if __name__ == '__main__':
    main()
