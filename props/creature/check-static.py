import json
from pathlib import Path
import sys
import tempfile
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'judge'))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from glb import Glb
import check


def validate(model):
    folder = model.parent
    rig = json.loads((folder / 'rig.json').read_text(encoding='utf8'))
    if rig.get('body') != 'static' or rig['name'] != model.stem:
        raise ValueError('Expected corresponding static rig')
    document = Glb(model)
    pieces = document.pieces()
    if document.doc.get('skins') or len(pieces) != 1:
        raise ValueError('Expected a single unskinned surface')
    mesh = pieces[0]
    points, faces = mesh['v'], mesh['f']
    if not np.isfinite(points).all() or mesh['uv'] is None:
        raise ValueError('Invalid positions or missing UVs')
    _, indices = np.unique(points, axis=0, return_inverse=True)
    welded = indices.reshape(-1)[faces]
    edges = np.sort(np.vstack([welded[:, pair] for pair in [(0, 1), (1, 2), (2, 0)]]), axis=1)
    counts = np.unique(edges, axis=0, return_counts=True)[1]
    with Image.open(folder / (model.stem + '_color.png')) as texture:
        info = {'open_edges': int(np.sum(counts != 2)), 'texture': texture.width}
    with tempfile.TemporaryDirectory(dir=folder) as scratch:
        target = Path(scratch)
        with np.load(folder / 'game.npz') as source:
            np.savez(target / 'source.npz', points=source['v'], faces=source['f'])
        np.savez(target / 'game.npz', points=points, faces=faces)
        np.save(target / 'uv.npy', mesh['uv'][faces])
        (target / 'report.json').write_text(json.dumps(info))
        failed = check.main(str(target.resolve()), [])
        (folder / 'check.json').write_bytes((target / 'check.json').read_bytes())
        return failed


if __name__ == '__main__':
    sys.exit(validate(Path(sys.argv[1]).resolve()))
