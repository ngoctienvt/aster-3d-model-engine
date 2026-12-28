"""Wood God (Moc Than), fallen village guardian: a moon-white tree whose trunk is a giant lotus bud around a jade core.

Approved direction: art/ink/library/creature/wood-god-t1.png. Front is -Y. The -X half is still pure and in bloom,
the +X half has rotted black. Petals are hinged at the base so attacks can open the bud and bare the core.
"""
import numpy as np
from meshkit import Builder, shape, _grid_quads, _norm, _smooth_normals
from treekit import ball, bark, crack, foliage, grooved, heading, tuft_paint

NAME = 'ink_lotus_tree'
BUILD_MODE = 'mesh'
TRIANGLES = 60000
TEX_SIZE = 2048

COLORS = {k: np.array([int(v[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255 for k, v in dict(
    ink='211e22', bark='4a444a', bark_pale='6e666c', dead='ece8e1', dead_dark='aaa49e',
    jade='8fdcc0', jade_glow='7df5cc', jade_deep='2f8f78', bloom='f6dfe0', bloom_dark='d9adb4', bloom_pale='fffaf8',
    stone='8d9089', stone_dark='5f635e', stone_pale='a9aca4', gold='c9a65a',
).items()}

FLOOR = .42                                                      # Top of the altar.
CORE = np.array([0., -.84, 2.10])
# Petals: degrees from the front, height, belly radius, half width in metres, rotten, how far the tip closes (0 open, 1 shut).
# Outer petals stay outside the inner ones all the way up, so rows never cut through each other.
PETALS = [(54, 2.70, 1.66, .84, 1, .05), (-54, 2.70, 1.66, .84, 0, .05), (106, 3.00, 1.68, .92, 1, .05), (-106, 3.00, 1.68, .92, 0, .05),
          (158, 3.20, 1.66, .92, 1, .05), (-158, 3.20, 1.66, .92, 0, .05),
          (38, 4.05, 1.30, .78, 1, .56), (-38, 4.05, 1.30, .78, 0, .56), (92, 4.35, 1.28, .86, 1, .58), (-92, 4.35, 1.28, .86, 0, .58), (150, 4.55, 1.28, .84, 1, .58), (-150, 4.55, 1.28, .84, 0, .58),
          (-8, 5.05, .86, .86, 0, .74), (180, 5.15, .90, .90, 0, .74)]
OUTER = 6
ROOTS = [(24, 1.), (-24, 1.), (72, 1.06), (-72, 1.06), (122, 1.02), (-122, 1.02), (170, 1.), (-170, 1.)]
PADS = [((-.70, .70, 2.60), (-2.55, .75, 3.60), 1.50), ((-.55, .75, 3.30), (-1.75, 1.45, 4.75), 1.62), ((-.10, .70, 3.90), (-.35, 1.70, 5.75), 1.55),
        ((-.65, .75, 2.10), (-2.30, 2.00, 2.55), 1.18)]
CLAWS = [((.75, .35, 2.70), 1.0, 62), ((.60, .70, 3.40), 1.08, 105), ((.35, .85, 3.90), .92, 38)]


def root_path(deg, size):
    way, side = heading(deg), heading(deg + 90)
    bend = 1 if round(deg) % 4 else -1
    knots = [(.80, 1.25, .42, 0), (1.50, .88, .40, .14 * bend), (2.15, .72, .37, .10 * bend), (2.70, .66, .31, -.16 * bend), (3.10, .30, .25, -.26 * bend), (3.55, .06, .15, .02), (4.10, -.04, .02, .26 * bend)]
    return [(*(way * r * size + side * s)[:2], z, w) for r, z, w, s in knots]


def _bones():
    rows = [('root', None, (0, 0, 0), (0, -.5, 0)), ('hips', 'root', (0, .10, FLOOR), (0, .15, 1.8)), ('trunk', 'hips', (0, .15, 1.8), (0, .55, 3.6)),
            ('core', 'hips', tuple(CORE), tuple(CORE + (0, 0, .5)))]
    for i, (deg, h, r, *_) in enumerate(PETALS, 1):
        a = heading(deg) * r * .62
        rows.append((f'petal{i}', 'hips', (a[0], a[1] + .10, FLOOR + .25), (a[0], a[1] + .10, FLOOR + h * .6)))
    for i, (a, c, _) in enumerate(PADS, 1):
        rows.append((f'pad{i}', 'trunk', a, c))
    for i, (a, size, deg) in enumerate(CLAWS, 1):
        rows.append((f'claw{i}', 'trunk', a, tuple(np.array(a) + heading(deg) * 1.6 * size + (0, 0, 1.2))))
    for i, (deg, size) in enumerate(ROOTS, 1):
        p = root_path(deg, size)
        rows += [(f'whip{i}a', 'root', p[1][:3], p[3][:3]), (f'whip{i}b', f'whip{i}a', p[3][:3], p[5][:3]), (f'whip{i}c', f'whip{i}b', p[5][:3], p[6][:3])]
    return rows


BONES = _bones()


def _petal_paint(rotten):
    def paint(U, V, C):
        x = np.abs(U - .5) * 2
        vein = np.abs(((U - .5) * (9 - 5 * V) + .25 * np.sin(5 * V)) % 1 - .5)
        line = np.clip((.045 - vein) / .03, 0, 1)[..., None] * (.55 if rotten else .30)
        shade = np.clip(.95 - 1.6 * V, 0, .8)[..., None]
        if rotten:
            img = C['bark'] * (1 - line) + C['ink'] * line
            edge = np.clip((.40 + .30 * np.sin(V * 21) * .4 - V), 0, 1)[..., None]
            img = img * (1 - .5 * edge) + C['ink'] * .5 * edge
            glow = _petal_crack(U, V)
            img = img * (1 - glow) + C['jade_glow'] * glow
        else:
            img = C['dead'] * (1 - line) + C['dead_dark'] * line
            img = img * (1 - .55 * shade) + C['dead_dark'] * .55 * shade
            side = np.clip((x - .62) / .38, 0, 1)[..., None] ** 1.5
            img = img * (1 - .42 * side) + C['dead_dark'] * .42 * side
            tip = np.clip((V - .70) / .30, 0, 1)[..., None]
            img = img * (1 - .85 * tip) + C['bloom'] * .85 * tip
        return np.where((x > .955)[..., None], C['ink'] if rotten else C['dead_dark'] * .8, img)
    return paint


def _petal_crack(U, V):
    out = np.zeros(U.shape, np.float32)
    for x, lo, hi, p in ((.36, .10, .62, 0.), (.66, .34, .88, 2.)):
        w = .020 * np.clip((V - lo) / .08, 0, 1) * np.clip((hi - V) / .10, 0, 1)
        out = np.maximum(out, np.clip((w - np.abs(U - x - .05 * np.sin(V * 25 + p) - .02 * np.sin(V * 71))) / .008, 0, 1))
    return out[..., None]


pure_petal, dark_petal = _petal_paint(False), _petal_paint(True)


def dark_petal_emit(U, V, C):
    return C['jade_glow'] * _petal_crack(U, V) * .75


def petal(b, i, deg, height, belly, half, rotten, shut):
    """Closed cupped shell. It leans on the bud and turns outwards at its tip."""
    nu, nv, thick = 13, 17, .10
    s, t = np.linspace(-1, 1, nu), np.linspace(0, 1, nv)
    S, T = np.meshgrid(s, t)
    rise = np.clip(T / .40, 0, 1)
    r = belly * (.62 + .38 * np.sin(rise * np.pi / 2)) * (1 - shut * np.clip((T - .34) / .66, 0, 1) ** 1.35) + (.42 - .2 * shut) * np.clip((T - .66) / .34, 0, 1) ** 2
    w = half * np.sin(np.pi * np.clip(.20 + .80 * T, 0, 1) ** 1.05) ** .72 + .012
    ang = np.radians(deg) + S * w / np.maximum(r, .50)

    def surface(rr):
        return np.stack([np.sin(ang) * rr, -np.cos(ang) * rr + .10 + .42 * T ** 2 * height / 4, FLOOR - .05 + T * height - .05 * S ** 2 * height * T], -1)
    outer, inner = surface(r - .10 * S ** 2 + .10 * np.exp(-(S / .16) ** 2) * (1 - T) + .05), surface(np.maximum(r - .10 * S ** 2 - thick * (1 - .7 * S ** 2), .02))
    V = np.concatenate([outer.reshape(-1, 3), inner[:, ::-1].reshape(-1, 3)])
    F1 = _grid_quads(nu, nv)
    F = np.vstack([F1, F1 + nu * nv])
    out = _norm(np.concatenate([(outer - inner).reshape(-1, 3), (inner - outer)[:, ::-1].reshape(-1, 3)]))
    n = _smooth_normals(V, F1)
    front = n[:nu * nv]
    if (front * out[:nu * nv]).sum() < 0:
        front = -front
    N = np.concatenate([front, -front.reshape(nv, nu, 3)[:, ::-1].reshape(-1, 3)])
    uv = np.stack([(S + 1) / 2, T], -1)
    UV = np.concatenate([uv.reshape(-1, 2), uv[:, ::-1].reshape(-1, 2)])
    b._add(V, F, UV, f'petal{i}', dark_petal if rotten else pure_petal, rough=.80, emit=dark_petal_emit if rotten else None, n=N, tile=(300, 460))
    for k, sign in ((0, -1), (nu - 1, 1)):                       # The rim has its own points and light, so it stays one clean line.
        rim = np.stack([outer[:, k], inner[:, k]], 1).reshape(-1, 3)
        way = np.array([np.cos(np.radians(deg)), np.sin(np.radians(deg)), 0]) * sign
        b._add(rim, _grid_quads(2, nv), np.full((2 * nv, 2), .5), f'petal{i}', 'bark' if rotten else 'dead_dark', rough=.85, n=np.tile(way, (2 * nv, 1)), tile=(8, 8))


def core_paint(U, V, C):
    a, z = (U - .5) * 2 * np.pi, (V - .5) * 2
    r = np.clip(np.hypot(a / 1.5, z), 0, 1)[..., None]
    img = C['jade_glow'] * (1 - r) + C['jade_deep'] * r
    flame = np.zeros(U.shape)
    for k in range(-3, 4):
        flame = np.maximum(flame, np.clip((.06 * (1.2 - V) - np.abs(a - k * .42 * np.sin(np.clip(V * 2.4, 0, 1.57)) - .06 * np.sin(V * 19 + k))) / .03, 0, 1) * (V < .92 - .08 * abs(k)))
    return img * (1 - flame[..., None]) + flame[..., None]


def core_emit(U, V, C):
    a, z = (U - .5) * 2 * np.pi, (V - .5) * 2
    return core_paint(U, V, C) * np.clip(1.15 - .7 * np.hypot(a / 1.8, z), .25, 1)[..., None] * .8


def white_bark(U, V, C):
    return bark(U, V, {**C, 'ink': C['dead_dark'] * .72, 'bark': C['dead'] * .97, 'bark_pale': C['dead']}, 5, 1.2, [])


def dark_bark(U, V, C):
    glow = crack(U, V, 4, 1.4, [(1, .05, .55), (3, .25, .75)])
    return bark(U, V, C, 4, 1.4, []) * (1 - glow) + C['jade_glow'] * glow


def dark_emit(U, V, C):
    return C['jade_glow'] * crack(U, V, 4, 1.4, [(1, .05, .55), (3, .25, .75)]) * .75


def stone_paint(U, V, C):
    n = np.sin(U * 13 + 2 * np.sin(V * 9)) * np.sin(V * 11 + 1.5 * np.sin(U * 7))
    img = np.where((n > .45)[..., None], C['stone_pale'], C['stone'])
    return np.where((np.minimum(np.minimum(U, 1 - U), np.minimum(V, 1 - V)) < .035)[..., None], C['stone_dark'], img)


bloom_paint = tuft_paint('bloom_dark', 'bloom', 'bloom_pale', size=.017, count=2100)


def build(out_dir):
    b = Builder(COLORS, tex_size=TEX_SIZE)
    # Broken round altar. Missing blocks on the rotten side.
    b.lathe([(.02, 2.62), (.30, 2.62), (FLOOR - .02, 2.50)], (0, 0), 'root', stone_paint, nu=40, rough=.9, tile=(320, 96))
    for k in range(18):
        if k in (5, 11):
            continue
        a = 360 / 18 * k + 10
        p = heading(a) * 2.72
        drop = .10 if k in (4, 6, 12) else 0
        b.beveled_stone((p[0], p[1], .27 - drop), (.88, .50, .54), (0, 6 * (drop > 0), a), 'root', stone_paint, seed=k, tile=(160, 128))
    for z, y in ((.12, -3.32), (.24, -3.05)):
        b.beveled_stone((0, y, z), (1.5, .36, .24), (0, 0, 0), 'root', stone_paint, seed=int(z * 100), tile=(160, 128))

    grooved(b, [(0, .12, FLOOR - .1, 1.05), (0, .14, 1.2, .82), (0, .20, 2.2, .70), (-.02, .40, 3.2, .52), (-.06, .62, 4.2, .30), (-.05, .95, 5.1, .14)],
            ['hips', 'trunk'], white_bark, 40, 6, 5, 1.2, .16, tile=(256, 420))
    ball(b, CORE, (.56, .52, .98), 'core', core_paint, 33, 21, span=(-np.pi, np.pi), emit=core_emit, rough=.22, tile=(460, 360))
    for i, p in enumerate(PETALS, 1):
        petal(b, i, *p)

    for i, (deg, size) in enumerate(ROOTS, 1):
        rotten = 40 < deg < 130
        whip = [f'whip{i}a', f'whip{i}b', f'whip{i}c']
        grooved(b, root_path(deg, size), whip, dark_bark if rotten else white_bark, 24, 5, 4 if rotten else 5, 1.4 if rotten else 1.2, .27,
                emit=dark_emit if rotten else None, tile=(256, 420))
        fork = root_path(deg, size)
        for start, turn, reach, r in ((2, -46, 1.35, .20), (3, 40, 1.25, .17), (4, -30, .95, .12)):        # Side roots sink into the soil.
            way, q = heading(deg + turn), np.array(fork[start][:3])
            low = q * (1, 1, 0)
            grooved(b, [(*(q - (0, 0, .06)), r), (*(q + way * reach * .35 + (0, 0, .02)), r * .92), (*(low + way * reach * .8 + (0, 0, .10)), r * .55), (*(low + way * reach * 1.2 + (0, 0, -.06)), .015)],
                    whip[:2] if start < 4 else whip[1:], dark_bark if rotten else white_bark, 12, 4, 4 if rotten else 5, 1.4 if rotten else 1.2, .20, emit=dark_emit if rotten else None, tile=(256, 420))

    for i, (start, centre, width) in enumerate(PADS, 1):
        a, c = np.array(start), np.array(centre)
        for dx, dy, r in ((0, 0, .20), (.45, .08, .11), (-.42, -.10, .11)):
            end = c + np.array([dx * width, dy * width, -.05])
            mid = a * .5 + end * .5 + (0, 0, -.28)
            grooved(b, [(*a, r), (*(a * .75 + mid * .25), r), (*mid, r * .75), (*end, r * .3)], f'pad{i}', white_bark, 12, 4, 5, 1.2, .14, tile=(256, 420))
        foliage(b, centre, width, f'pad{i}', 40 + i, bloom_paint)
    for i, (start, size, deg) in enumerate(CLAWS, 1):
        a, way, side = np.array(start), heading(deg) * size, heading(deg + 90) * size
        up = np.array([0, 0, 1.]) * size
        stem = [a, a + way * .65 + up * .10, a + way * 1.15 + up * .62 + side * .14, a + way * 1.62 + up * .92 - side * .10, a + way * 1.95 + up * 1.62]
        grooved(b, [(*p, r) for p, r in zip(stem, (.30, .25, .18, .12, .015))], f'claw{i}', dark_bark, 14, 5, 4, 1.4, .18, emit=dark_emit, tile=(256, 420))
        for k, (s, u, w) in enumerate(((.75, .55, .3), (-.70, .60, .5), (.35, .95, 1.0), (-.45, .10, 1.0))):
            p = stem[2 + k % 2]
            q = p + side * s * .55 + up * u * .5 + way * w * .3
            grooved(b, [(*p, .11), (*(p * .45 + q * .55 + up * .06), .075), (*(q + up * .30 + side * s * .12), .01)], f'claw{i}', dark_bark, 9, 3, 4, 1.4, .14, emit=dark_emit, tile=(256, 420))

    b.bake_and_save(NAME, out_dir, BONES, motion_module='motion_lotus', clips=('Idle', 'Attack', 'Spell', 'Death'),
                    extra_rig={'whips': [d for d, _ in ROOTS], 'petals': [p[0] for p in PETALS], 'outer': OUTER,
                               'game_clips': {'stand': 'Idle', 'attack': 'Attack', 'spell': 'Spell', 'death': 'Death'}})
