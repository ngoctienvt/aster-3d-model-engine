"""Is a character its own design? Outline overlap with every other one: python props/judge/compare.py jade_tiger [MODEL.glb]"""
import argparse
import json
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'props' / d) for d in ('creature', 'judge')]
from glb import Glb                             # noqa: E402
from load import CHARACTERS                     # noqa: E402
from measure import look, overlap               # noqa: E402

ALIKE = .85                                     # Above this in every view two characters read as the same shape.
VIEWS = {'front': 0, 'side': 90, 'three-quarter': 45}


def trimmed(pieces, yaw, size=160):
    """Outline scaled to the same height and centred, so size alone never counts as a difference."""
    mask, _, _, _ = look(pieces, yaw, step=.006)
    rows, cols = np.flatnonzero(mask.any(1)), np.flatnonzero(mask.any(0))
    cut = mask[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1].astype(np.float32)
    cut = ndimage.zoom(cut, size / cut.shape[0], order=1) > .5
    out = np.zeros((size + 2, size * 4), bool)
    x = (out.shape[1] - cut.shape[1]) // 2
    out[:cut.shape[0], max(x, 0):max(x, 0) + min(cut.shape[1], out.shape[1])] = cut[:, :out.shape[1]]
    return out


def alike(a, b):
    """Overlap per view between two sets of pieces."""
    return {n: round(overlap(trimmed(a, y), trimmed(b, y)), 3) for n, y in VIEWS.items()}


def newest(name):
    """The waiting build when there is one, else the delivered model."""
    folder = ROOT / 'props' / 'out' / name
    return next((p for p in (folder / 'next' / f'{name}.glb', folder / f'{name}.glb') if p.is_file()), None)


def compare(name, model=None):
    mine = Glb(model or newest(name)).pieces()
    others = [p.parent.name for p in sorted(CHARACTERS.glob('*/creature.py')) if p.parent.name != name]
    rows = {o: alike(mine, Glb(newest(o)).pieces()) for o in others if newest(o)}
    return {'limit': ALIKE, 'against': rows, 'own_design': all(min(r.values()) < ALIKE for r in rows.values())}


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    args.add_argument('name')
    args.add_argument('model', nargs='?')
    a = args.parse_args()
    print('COMPARE', a.name, json.dumps(compare(a.name, a.model)))
