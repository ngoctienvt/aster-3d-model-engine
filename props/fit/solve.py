"""Bend a rest design until its outlines and landmarks meet the design sheet: python props/fit/solve.py jade_tiger [--dry]

Space is bent, not the parts, so nothing can detach and paint, bones and eyes follow. Coarse lattice first, finer next.
A result is written only when no outline, landmark, fur point or connection got worse.
"""
import argparse
import json
import sys
import time
from pathlib import Path
import numpy as np
from numba import njit, prange
from PIL import Image
from scipy import ndimage, sparse

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'props' / d) for d in ('creature', 'fit', 'judge')]
from field import ball, mirror                 # noqa: E402
from load import CHARACTERS, Character, load   # noqa: E402
import parts                                   # noqa: E402
from measure import across, axes, both_sides, buried, landmarks, limbs, overlap, solid_widths, thinning  # noqa: E402
from sheet import Sheet                        # noqa: E402
from warp import Lattice, Warp, box_points                 # noqa: E402

LEVELS = ((.30, .018, 8), (.16, .014, 8))      # Lattice step, sampling step, rounds.
REACH = .05                                    # Outline errors beyond this do not pull harder.
STIFF, SMALL = .2, .03                         # Price of uneven bending and of any bending.
STIFFER = (1., 4., 16.)                        # Tried in turn when a softer bend breaks a rule.
MARK = 15.                                     # Weight of one landmark against the outline.
FOLD = (.35, 2.6)                              # Allowed local volume change.
CALM, FIRM = (.55, 2.0), 25.                   # Beyond this change the solver pushes back, this hard.
ROUND, SLIM = 2., .80                          # Slim limbs may bend and grow longer, but resist a new thickness; below SLIM is refused.
KEEP, NEAR = 1.2, .10                          # Around the eye the bend may move and turn little by little, but not stretch.
SPECK = 40                                     # Coarse samples; smaller islands are fur points thinner than the sampling.


@njit(parallel=True, cache=True)
def _sample(field, P, low, cell, out):
    """Trilinear reading of a grid; points outside read its border."""
    n = field.shape
    for i in prange(len(P)):
        at, t = np.empty(3, np.int64), np.empty(3)
        for k in range(3):
            q = min(max((P[i, k] - low[k]) / cell, 0.), n[k] - 1.001)
            at[k] = int(q)
            t[k] = q - at[k]
        x, y, z = at
        s = 0.
        for a in range(2):
            for b in range(2):
                for c in range(2):
                    s += (t[0] if a else 1 - t[0]) * (t[1] if b else 1 - t[1]) * (t[2] if c else 1 - t[2]) * field[x + a, y + b, z + c]
        out[i] = s


class Rest:
    """Distance to the rest design with a closed mouth and its nose, sampled once."""
    def __init__(self, spec, cell=.006):
        low, high = (np.array(v, float) for v in spec.BOUNDS)
        self.low, self.cell = low - [2 * cell, .12, .06], cell
        n = np.ceil((high + .12 - self.low) / cell).astype(int) + 1
        axes_ = [self.low[k] + np.arange(n[k]) * cell for k in range(3)]
        P = mirror(np.stack(np.meshgrid(*axes_, indexing='ij'), -1).reshape(-1, 3).astype(np.float32))
        jaw, spec.JAW_OPEN = spec.JAW_OPEN, 0.
        try:
            d = np.minimum(np.minimum(spec.shape(P), ball(P, *spec.NOSE[:2])), parts.distance(spec, P))
        finally:
            spec.JAW_OPEN = jaw
        self.d = np.clip(d, -.1, .15).reshape(n)
        self.slope = [np.ascontiguousarray(g) for g in np.gradient(self.d, cell)]

    def _at(self, field, P):
        out = np.empty(len(P))
        _sample(field, P, self.low, self.cell, out)
        return out

    def distance(self, P):
        return self._at(self.d, P)

    def gradient(self, P):
        return np.stack([self._at(g, P) for g in self.slope], 1)


class View:
    """Rays through one drawing, with the signed distance to the drawn outline."""
    def __init__(self, sheet, name, cell):
        s = sheet.views[name]
        self.name, fine = name, .004
        u, z = np.arange(-.95, .95 + fine / 2, fine), np.arange(-.10, 1.35, fine)
        U, Z = np.meshgrid(u, z)
        ink = sheet.sample(name, U, Z)
        d = (ndimage.distance_transform_edt(~ink) - ndimage.distance_transform_edt(ink)) * fine
        u2, z2 = np.arange(-.90, .90, cell), np.arange(cell / 2, 1.30, cell)
        U, Z = np.meshgrid(u2, z2)
        keep = sheet.usable(name, Z)
        if s.get('symmetric'):
            keep &= U >= 0                     # The other half says the same.
        want = ndimage.map_coordinates(d, [(Z - z[0]) / fine, (U - u[0]) / fine], order=1, mode='nearest')
        keep &= want < .12
        self.right, self.back = axes(s['yaw'])
        self.want, self.weight = want[keep], cell / .018 * (1.4 if s.get('symmetric') else 1.)
        self.depth = np.arange(-.90, .90, cell)
        self.base = U[keep][:, None] * self.right + Z[keep][:, None] * np.array([0, 0, 1.])
        self.points = self.base[:, None] + self.depth[None, :, None] * self.back

    def nearest(self, rest, warp):
        """For every ray the point closest to the skin, its distance, and its bent position."""
        P = self.points.reshape(-1, 3)
        Q = warp.back(np.abs(P) * [1, 0, 0] + P * [0, 1, 1])
        d = rest.distance(Q).reshape(len(self.base), -1)
        k = d.argmin(1)
        rows = np.arange(len(k)) * len(self.depth) + k
        P = P[rows]
        return np.abs(P) * [1, 0, 0] + P * [0, 1, 1], Q[rows], d.min(1)


def clip(d):
    return np.clip(d, -REACH * .4, REACH)


def smoothness(shape):
    """Second differences of the control offsets along each axis."""
    n = np.arange(np.prod(shape)).reshape(shape)
    rows = []
    for k in range(3):
        m = np.moveaxis(n, k, 0)
        rows.append(np.stack([m[:-2].ravel(), m[1:-1].ravel(), m[2:].ravel()], 1))
    rows = np.concatenate(rows)
    D = np.zeros((len(rows), n.size))
    for col, value in enumerate((1, -2, 1)):
        D[np.arange(len(rows)), rows[:, col]] = value
    return D.T @ D


def marks_wanted(spec, sheet):
    """Landmarks as (rest point, view direction, wanted picture position)."""
    built = {'eye': spec.EYE['centre'], 'nose': spec.NOSE[0]}
    return [(np.array(built[k], float), axes(v['yaw'])[0], sheet.point(name, p))
            for name, v in sheet.views.items() for k, p in v.get('landmarks', {}).items()]


def level(rest, views, marks, warp, lattice, rounds, box, face, slim, stiffer=1.):
    """Gauss-Newton on one lattice; every ray gives its slope directly, so no trial runs per number are needed."""
    trial = Warp([*warp.lattices, lattice])
    n = lattice.offsets.size
    smooth = np.kron(smoothness(lattice.shape), np.eye(3)) * STIFF * stiffer + np.eye(n) * SMALL * stiffer
    unit = 100.                                # Errors and offsets are weighed in centimetres.

    def rows(P, slope):
        """d(residual)/d(offsets) for points P whose rest-space slope is known."""
        index, w = lattice.basis(P)
        part = w[:, :, None] * (slope * lattice.hold(P))[:, None, :]
        return sparse.csr_matrix((part.ravel(), (index[:, :, None] * 3 + np.arange(3)).ravel(), np.arange(len(P) + 1) * 192), (len(P), n))

    def fold(want_rows, e=1e-3):
        """Errors (and slopes) of places squeezed or stretched too far."""
        M = trial.stretch(box)
        volume = np.linalg.det(M)
        over = np.minimum(volume - CALM[0], 0) + np.maximum(volume - CALM[1], 0)
        at = np.flatnonzero(over)
        if not want_rows or not len(at):
            return over[at] * FIRM, None
        co = np.linalg.inv(M[at]) * volume[at][:, None, None]
        J = sum((rows(box[at] + v, co[:, k]) - rows(box[at] - v, co[:, k])) / (2 * e) for k, v in enumerate(np.eye(3) * e))
        return over[at] * FIRM, J * (FIRM / unit)

    def stretched(want_rows, e=1e-3):
        """Errors (and slopes) of any size change around the eye, where paint and eyeball must keep their design."""
        M = trial.stretch(face)
        errors, slopes = [], []
        for a in range(3):
            for k in range(a, 3):              # Symmetric part only: turning is free.
                errors.append(((M[:, a, k] + M[:, k, a]) / 2 - (a == k)) * unit * KEEP * .1)
                if want_rows:
                    J = 0
                    for x, y in ((a, k), (k, a)):
                        out, v = np.broadcast_to(np.eye(3)[x], face.shape), np.eye(3)[y] * e
                        J = J + (rows(face + v, out) - rows(face - v, out)) / (4 * e)
                    slopes.append(J * KEEP * .1)
        return np.concatenate(errors), sparse.vstack(slopes).tocsr() if want_rows else None

    def thinned(want_rows, e=1e-3):
        """Errors (and slopes) of thickness changes square to slim limbs. Bones are followed as the limb moves."""
        P, side, up = slim
        if not len(P):
            return np.zeros(0), None
        at = trial.forward(P)
        errors, slopes = [], []
        for v in (side, up):                   # Length of a fixed step across the limb, seen in rest space.
            step = (trial.back(at + v * e) - trial.back(at - v * e)) / (2 * e)
            errors.append((np.einsum('ij,ij->i', step, v) - 1) * unit * ROUND * .1)
            if want_rows:
                slopes.append((rows(at + v * e, v) - rows(at - v * e, v)) / (2 * e) * ROUND * .1)
        return np.concatenate(errors), sparse.vstack(slopes).tocsr() if want_rows else None

    def cost(want_rows):
        A, b, total = np.zeros((n, n)), np.zeros(n), 0.
        for view in views:
            P, Q, d = view.nearest(rest, trial)
            r = (clip(d) - clip(view.want)) * unit * view.weight
            total += r @ r
            if want_rows:
                live = (d > -REACH * .4) & (d < REACH)
                J = rows(P[live], rest.gradient(Q[live])) * view.weight
                A += (J.T @ J).toarray()
                b += J.T @ r[live]
        for p, right, want in marks:
            x = trial.forward(p)
            e = (np.array([x[0] @ right, x[0, 2]]) - want) * unit * MARK
            total += e @ e
            if want_rows:                      # Moving space back by u moves the point forward by about -u.
                for axis, error in ((right, e[0]), (np.array([0, 0, 1.]), e[1])):
                    J = -rows(x, axis[None]) * MARK
                    A += (J.T @ J).toarray()
                    b += J.T @ np.array([error])
        for r, J in (fold(want_rows), stretched(want_rows), thinned(want_rows)):
            total += r @ r
            if J is not None:
                A += (J.T @ J).toarray()
                b += J.T @ r
        o = lattice.offsets.ravel() * unit
        return total + o @ smooth @ o, A + smooth, b + smooth @ o

    best, A, b = cost(True)
    for _ in range(rounds):
        keep, better = lattice.offsets.copy(), False
        full = np.linalg.solve(A, b).reshape(lattice.offsets.shape) / unit
        for share in (1., .5, .2):
            lattice.offsets = keep - full * share
            try:
                now = cost(False)[0]
            except ValueError:                 # Folded space cannot be inverted: take a shorter step.
                continue
            if now < best * .998:
                better = True
                break
        if not better:
            lattice.offsets = keep
            break
        best, A, b = cost(True)
    return trial


def overlaps(rest, warp, sheet, cell=.007):
    out = {}
    for name in sheet.views:
        v = View(sheet, name, cell)
        d = v.nearest(rest, warp)[2]
        out[name] = round(overlap(d < 0, v.want < 0), 4)
    return out


def connected(character, cell=.012):
    low, high = (np.array(v, float) for v in character.BOUNDS)
    n = [np.arange(a, b + cell, cell) for a, b in zip((0, low[1] - .02, 0), high + .02)]
    P = np.stack(np.meshgrid(*n, indexing='ij'), -1)
    solid = (character.shape(P.reshape(-1, 3).astype(np.float32)) < 0).reshape(P.shape[:3])
    label, n = ndimage.label(np.concatenate([solid[:0:-1], solid]))
    return int((ndimage.sum(label > 0, label, range(1, n + 1)) >= SPECK).sum())


def state(module, rest, warp, sheet, strokes=()):
    c = Character(module, warp, strokes)
    return {'overlap': overlaps(rest, warp, sheet), 'landmarks': landmarks(c, sheet),
            'buried_tips': len(buried(c, both_sides(c.tips()))), 'pieces': connected(c), 'thinnest': thinnest(module, c),
            'volume': [round(x, 2) for x in warp.squeeze(*rest_box(module))]}


def thinnest(module, c):
    """Smallest built-over-designed thickness on any slim limb, and where."""
    ratio = thinning(module, c.BONES, lambda a, b, t: solid_widths(c, a, b, t))
    place = min(ratio, key=lambda k: min(ratio[k]), default=None)
    return [min(ratio[place]), place] if place else [1., '']


def slim_points(module):
    """Points in and around the core of every slim limb, with the two directions across it."""
    P, S, U = [], [], []
    for k, _, t, w in limbs(module):
        a, b = (np.array(p, float) for p in module.BONES[k][2:])
        side, up = across(a, b)
        c = a * (1 - t) + b * t
        for x, y in ((0, 0), (.35, 0), (-.35, 0), (0, .35), (0, -.35)):
            P.append(c + side * w[0] * x + up * w[1] * y)
            S.append(side)
            U.append(up)
    return tuple(np.array(x, float).reshape(-1, 3) for x in (P, S, U))


def rest_box(module):
    return (0, module.BOUNDS[0][1], 0), module.BOUNDS[1]


def worse(before, after):
    """Named reasons to refuse the new shape."""
    out = [f'overlap {k}: {v} -> {after["overlap"][k]}' for k, v in before['overlap'].items() if after['overlap'][k] < v - .003]
    out += [f'landmark {k}: {v} -> {after["landmarks"][k]}' for k, v in before['landmarks'].items() if after['landmarks'][k] > max(v, .01) + .002]
    out += [f'{k}: {before[k]} -> {after[k]}' for k in ('buried_tips', 'pieces') if after[k] > before[k]]
    if after['thinnest'][0] < min(SLIM, before['thinnest'][0]):
        out.append(f'limb {after["thinnest"][1]} keeps only {after["thinnest"][0]:.0%} of its thickness')
    if not FOLD[0] <= after['volume'][0] <= after['volume'][1] <= FOLD[1]:
        out.append(f'local volume change {after["volume"]} outside {FOLD}')
    return out


def picture(rest, warp, sheet, cell=.004):
    """Grey: both. Red: only drawn. Blue: only built."""
    tiles = []
    for name in sheet.views:
        v = View(sheet, name, cell)
        d, spot = v.nearest(rest, warp)[2], ((v.base @ np.stack([v.right, [0, 0, 1.]], 1) + [.9, 0]) / cell + .01).astype(int)
        img = np.full((330, 460, 3), 255, np.uint8)
        a, b = d < 0, v.want < 0
        for mask, colour in ((a & b, (185, 185, 185)), (b & ~a, (220, 60, 60)), (a & ~b, (50, 90, 230))):
            img[np.clip(329 - spot[mask, 1], 0, 329), np.clip(spot[mask, 0], 0, 459)] = colour
        tiles.append(img)
    return np.hstack(tiles)


def solve(module, sheet, strokes=(), log=print):
    rest, warp, start = Rest(module), Warp(), time.time()
    before = state(module, rest, warp, sheet, strokes)
    log('BEFORE', json.dumps(before))
    marks, low, high = marks_wanted(module, sheet), (0, module.BOUNDS[0][1] - .06, -.02), np.array(module.BOUNDS[1]) + .06
    best, report, box = Warp(), before, box_points(*rest_box(module), .04)
    eye = np.array(module.EYE['centre'])
    slim = slim_points(module)
    face = box_points(eye - NEAR, eye + NEAR, .025)
    face = face[(np.linalg.norm(face - eye, axis=1) < NEAR) & (face[:, 0] > .01)]
    for step, cell, rounds in LEVELS:
        views = [View(sheet, n, cell) for n in sheet.views]
        for stiffer in STIFFER:
            trial = level(rest, views, marks, best, Lattice(low, high, step), rounds, box, face, slim, stiffer)
            trial = Warp.from_json(json.loads(json.dumps(trial.to_json())))       # Judge exactly what would be saved.
            after = state(module, rest, trial, sheet, strokes)
            faults = worse(report, after)
            log(f'STEP {step:.2f} m x{stiffer:g}', json.dumps(after), f'{time.time() - start:.0f}s',
                'REFUSED: ' + '; '.join(faults) if faults else 'KEPT')
            if not faults:
                break
        if faults:
            break
        best, report = trial, after
    return best, before, report, rest


def main():
    args = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    args.add_argument('name')
    args.add_argument('--dry', action='store_true', help='measure only, write nothing into the character folder')
    a = args.parse_args()
    bare, sheet = load(a.name, fitted=False), Sheet(CHARACTERS / a.name)
    warp, before, after, rest = solve(bare._module, sheet, load(a.name).strokes)
    out = ROOT / 'props' / 'out' / a.name
    out.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.vstack([picture(rest, w, sheet) for w in (Warp(), warp)])).save(out / 'fit.png')
    if not a.dry and warp.lattices:
        body = {'about': 'Written by props/fit/solve.py. Do not edit by hand.', 'before': before, 'after': after, 'lattices': warp.to_json()}
        (CHARACTERS / a.name / 'fit.json').write_text(json.dumps(body, separators=(',', ':')) + '\n', encoding='utf8')
    print('FIT', a.name, before['overlap'], '->', after['overlap'])


if __name__ == '__main__':
    main()
