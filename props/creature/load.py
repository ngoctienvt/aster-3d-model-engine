"""One character folder -> numbers the pipeline reads. The rest design stays untouched; fit and strokes sit on top.

characters/<name>/creature.py   shape, colours, bones: code of this character only
characters/<name>/fit.json      optional bending found by props/fit/solve.py
characters/<name>/strokes.json  optional local sculpting marks, in rest-design coordinates
"""
import importlib.util
import json
import os
import re
import sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
CHARACTERS = HERE.parents[1] / 'characters'
for folder in (HERE, HERE.parent / 'fit', HERE.parent / 'finish'):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))
import field                                   # noqa: E402
import strokes as marks                        # noqa: E402
from warp import Warp                          # noqa: E402


def design(name):
    """The character's own module, exactly as written."""
    if not re.fullmatch(r'[a-z][a-z0-9_]*', name):
        raise SystemExit(f'Character name must be lower_snake_case, got {name!r}')
    file = CHARACTERS / name / 'creature.py'
    if not file.is_file():
        known = sorted(p.parent.name for p in CHARACTERS.glob('*/creature.py'))
        raise SystemExit(f'No character {name!r}. Known: {", ".join(known)}')
    spec = importlib.util.spec_from_file_location(f'character_{name}', file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def saved(name, file, key):
    path = CHARACTERS / name / file
    return json.loads(path.read_text(encoding='utf8'))[key] if path.is_file() else []


class Character:
    """The rest design seen through its bending and strokes. Same attributes as the module it wraps."""
    def __init__(self, module, warp=None, strokes=()):
        self._module, self.warp = module, warp or Warp()
        self.strokes = marks.validate(strokes)
        if not self.warp.lattices:
            return
        go = self.place
        low, high = (np.array(v, float) for v in module.BOUNDS)
        self.BOUNDS = tuple(low - [0, .04, 0]), tuple(high + .04)
        self.JAW = go(module.JAW)
        self.NOSE = (go(module.NOSE[0]), *module.NOSE[1:])
        self.EYE = {**module.EYE, 'centre': go(module.EYE['centre'])}
        self.BONES = [(n, p, go(a), go(b)) for n, p, a, b in module.BONES]
        self.PARTS = [{**part, 'line': [(*go(q[:3]), q[3]) for q in part['line']]} for part in getattr(module, 'PARTS', ())]
        # Lower fangs are listed on the closed jaw, but the skin is bent while the jaw is open.
        self.FANGS = [(self._tooth(a, bone), self._tooth(b, bone), r, bone) for a, b, r, bone in module.FANGS]

    def __getattr__(self, key):                # Only reached for things the bending does not touch.
        if key == '_module':
            raise AttributeError(key)
        return getattr(self._module, key)

    def _tooth(self, p, bone):
        if bone != 'jaw':
            return self.place(p)
        turn = lambda q, pivot, a: field.turn_x(np.array([q], float), pivot, a)[0]
        return tuple(turn(self.place(turn(p, self._module.JAW, self._module.JAW_OPEN)), self.JAW, -self._module.JAW_OPEN))

    def place(self, p):
        """Rest-design point -> where it sits on the finished creature."""
        return tuple(float(x) for x in self.warp.forward(p)[0]) if self.warp.lattices else tuple(p)

    def rest(self, P):
        return self.warp.back(P).astype(np.float32) if self.warp.lattices else P

    def shape(self, P):
        Q = self.rest(P)
        d = self._module.shape(Q)
        if self.strokes:
            d = marks.apply(Q, d, self.strokes)
        return np.maximum(d, -P[:, 2]) if self.warp.lattices or self.strokes else d

    def owners(self, P):
        return self._module.owners(self.rest(P))

    def paint(self, P):
        return self._module.paint(self.rest(field.mirror(P)))

    def tips(self):
        """Every designed fur point, on the finished creature."""
        field.TIPS.clear()
        self._module.shape(np.zeros((1, 3), np.float32))
        return [self.place(t) for t in sorted(field.TIPS)]


def load(name, fitted=None):
    """REST=1 in the environment builds the untouched design, for before/after comparisons."""
    fitted = os.environ.get('REST') != '1' if fitted is None else fitted
    return Character(design(name), Warp.from_json(saved(name, 'fit.json', 'lattices')) if fitted else None,
                     saved(name, 'strokes.json', 'strokes') if fitted else ())
