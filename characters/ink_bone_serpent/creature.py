"""Bone Matron (Cot Mau), true form: a giant bone centipede that rears over its glowing egg.

Approved direction: art/ink/library/creature/bone-matron-true.png. Front is -Y. One spine curve carries everything:
plates, legs, ribs, mane and skull are placed in its local frame (along the body, sideways, towards the back).
"""
import numpy as np
from meshkit import Builder, curve, shape, _grid_quads, _norm, _smooth_normals
from treekit import ball, bark, grooved

NAME = 'ink_bone_serpent'
BUILD_MODE = 'mesh'
TRIANGLES = 60000
TEX_SIZE = 2048

COLORS = {k: np.array([int(v[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255 for k, v in dict(
    ink='1a1a20', bark='2c2c35', bark_pale='4c4c59', dead='e6dfd2', dead_dark='a39a8c', bone_deep='6e665d',
    jade='8fdcc0', jade_glow='7df5cc', jade_deep='2f8f78', gold='c9a65a',
).items()}

KNOTS = [(0, -.95, 4.72, .36), (0, -.30, 4.82, .40), (0, .22, 4.35, .47), (0, .30, 3.55, .56), (0, .10, 2.70, .64), (0, -.12, 1.90, .70), (0, -.02, 1.15, .74), (.18, .55, .72, .72),
         (.95, 1.25, .62, .66), (1.95, 1.75, .58, .60), (2.15, 2.80, .52, .54), (1.05, 3.45, .47, .48), (-.45, 3.35, .42, .42), (-1.75, 2.75, .37, .36), (-2.60, 1.65, .32, .30), (-2.75, .35, .28, .23), (-2.35, -.75, .26, .15), (-1.75, -1.40, .42, .04)]
PLATES = 36
UP = ((0, 1.15), (0, 2.05), (0, 2.95), (0, 3.80))
EGG = np.array([0, -.66, 3.02])


def spine():
    """Even samples of the body curve with a frame: along (towards the tail), side, back."""
    c = curve(KNOTS, 14).astype(np.float64)
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c[:, :3], axis=0), axis=1))]
    want = np.linspace(0, run[-1], PLATES + 1)
    p = np.stack([np.interp(want, run, c[:, k]) for k in range(4)], 1)
    d = _norm(np.gradient(p[:, :3], axis=0))
    flat = np.clip((np.arange(len(p)) - 10) / 4, 0, 1)[:, None]
    back = np.array([0, 1, 1.]) * (1 - flat) + np.array([0, 0, 1.]) * flat
    back = _norm(back - d * (back * d).sum(1, keepdims=True))
    return p, d, np.cross(back, d), back


P, D, SIDE, BACK = spine()
RAISED = int(np.argmin(np.abs(P[:, 2] - 1.0)[:16]))             # Last plate of the reared part.
UP_AT = [RAISED, int(RAISED * .75), int(RAISED * .50), int(RAISED * .26), 1]
TAIL_AT = [int(k) for k in np.linspace(RAISED, PLATES, 8)]
LEGS = [i for i in range(RAISED - 2, PLATES - 3)]
HEAD = P[0, :3] + np.array([0, -.10, .02])


def bone_of(i):
    """Joints that carry plate i."""
    if i <= RAISED:
        k = max(j for j, at in enumerate(UP_AT) if i <= at)
        return f'up{min(k + 1, 4)}'
    k = max(j for j, at in enumerate(TAIL_AT) if i >= at)
    return f'tail{min(k + 1, 7)}'


def _bones():
    at = lambda i: tuple(P[i, :3])
    rows = [('root', None, (0, 0, 0), (0, -.5, 0)), ('hips', 'root', at(RAISED), at(RAISED - 1))]
    for k in range(4):
        rows.append((f'up{k + 1}', 'hips' if k == 0 else f'up{k}', at(UP_AT[k]), at(UP_AT[k + 1])))
    rows += [('head', 'up4', tuple(HEAD), tuple(HEAD + (0, -1, -.2))), ('mouth', 'head', tuple(HEAD + (0, -.25, -.16)), tuple(HEAD + (0, -1.1, -.5)))]
    for k in range(7):
        rows.append((f'tail{k + 1}', 'hips' if k == 0 else f'tail{k}', at(TAIL_AT[k]), at(TAIL_AT[k + 1])))
    for i in LEGS:
        for tag, s in (('l', 1), ('r', -1)):
            a = P[i, :3] + SIDE[i] * s * P[i, 3] * .7
            rows.append((f'leg{i}{tag}', bone_of(i), tuple(a), tuple(a + SIDE[i] * s * .6)))
    for tag, s in (('l', 1), ('r', -1)):
        rows += [(f'rib_{tag}', 'up2', (s * .35, .25, 3.05), (s * .85, -.35, 3.05)),
                 (f'scythe_{tag}1', 'up3', (s * .42, .12, 3.95), (s * 1.55, .20, 4.75)), (f'scythe_{tag}2', f'scythe_{tag}1', (s * 1.55, .20, 4.75), (s * 1.50, -2.05, 2.55))]
    return rows


BONES = _bones()


def bone_paint(U, V, C):
    """Old bone: pale crown, darker rims, ink pooled in the underside and a few cracks."""
    a = np.abs(U - .5) * 2                                       # 0 is the ridge of the back.
    rim = np.clip((np.abs(V - .5) * 2 - .58) / .30, 0, 1)
    img = C['dead'] * (1 - .55 * rim[..., None]) + C['dead_dark'] * .55 * rim[..., None]
    low = np.clip((a - .52) / .34, 0, 1)[..., None]
    img = img * (1 - .85 * low) + C['ink'] * .85 * low
    way = U - .5 - .10 * np.sin(V * 9) - .03 * np.sin(V * 31)
    line = np.minimum(np.abs(way), np.minimum(np.abs(way - .17), np.abs(way + .15)))
    fine = np.clip((.006 - line) / .004, 0, 1)[..., None] * .7
    return img * (1 - fine) + C['bone_deep'] * fine


def claw_paint(U, V, C):
    grain = (np.sin(U * 25 + 2 * np.sin(V * 9)) > .8)[..., None]
    img = np.where(grain, C['dead_dark'], C['dead'])
    tip = np.clip((V - .52) / .30 + .10 * np.sin(U * 25), 0, 1)[..., None]
    return img * (1 - tip) + C['ink'] * tip


def pale_claw(U, V, C):
    grain = (np.sin(U * 25 + 2 * np.sin(V * 9)) > .8)[..., None]
    img = np.where(grain, C['dead_dark'], C['dead'])
    base = np.clip(1 - V / .12, 0, 1)[..., None]
    return img * (1 - base) + C['bone_deep'] * base


def sinew(U, V, C):
    return bark(U, V, C, 7, 6., [])


def mane_paint(U, V, C):
    ridge = np.clip(1 - np.abs(U - .5) * 5, 0, 1)[..., None]
    return C['ink'] * (1 - .8 * ridge) + C['bark_pale'] * .8 * ridge


def egg_paint(U, V, C):
    r = np.clip(np.hypot((U - .5) * 2.6, (V - .5) * 1.9), 0, 1)[..., None]
    img = C['jade_glow'] * (1 - r) + C['jade_deep'] * r
    vein = np.abs(np.sin(9 * U + 3 * np.sin(7 * V) + 1.4 * np.sin(23 * V + 5 * U)))
    return np.where((vein < .10)[..., None], img * .4 + .6, img)


def egg_emit(U, V, C):
    return egg_paint(U, V, C) * np.clip(1.1 - .8 * np.hypot((U - .5) * 2, (V - .5) * 1.6), .3, 1)[..., None] * .85


def _rune(U, V):
    x, y = (U - .5) / .040, (V - .40) / .15
    ring = np.abs(np.abs(x) + np.abs(y) - 1) < .20
    stem = (np.abs(U - .5) < .0055) & (V > .22) & (V < .66)
    return (ring | stem | (np.abs(x) + np.abs(y) < .34)).astype(np.float32)[..., None]


def skull_paint(U, V, C):
    a = np.abs(U - .5) * 2
    img = C['dead'] * (1 - .0 * a[..., None])
    low = np.clip((a - .50) / .40, 0, 1)[..., None]
    img = img * (1 - .7 * low) + C['bone_deep'] * .7 * low
    seam = np.clip((.010 - np.abs(a - .20 - .10 * V - .02 * np.sin(V * 26))) / .006, 0, 1)[..., None] * .8
    img = img * (1 - seam) + C['bone_deep'] * seam
    nose = ((np.abs(a - .15) < .055) & (V > .86) & (V < .95))[..., None]
    img = np.where(nose, C['ink'], img)
    k = _rune(U, V)
    return img * (1 - k) + C['jade_glow'] * k


def skull_emit(U, V, C):
    return C['jade_glow'] * _rune(U, V) * .9


def oriented(b, i, radii, bones, paint, nu, nv, bump=None, tile=(256, 256), shift=(0, 0, 0)):
    """Ball in the frame of plate i: x sideways, y towards the head, z towards the back."""
    before = len(b.parts)
    ball(b, (0, 0, 0), radii, bones, paint, nu, nv, bump=bump, rough=.72, tile=tile)
    part = b.parts[before]
    v, n = part['v'], part['n']
    d = _norm(v / np.asarray(radii))
    # Picture: U runs around the body with the ridge at .5, V along it.
    around = np.arctan2(d[:, 0], d[:, 2]) / (2 * np.pi) + .5
    part['uv'] = np.stack([around, (d[:, 1] + 1) / 2], 1).astype(np.float32)
    M = np.stack([SIDE[i], -D[i], BACK[i]])
    part['v'] = ((v + np.asarray(shift)) @ M + P[i, :3]).astype(np.float32)
    part['n'] = (n @ M).astype(np.float32)
    if np.linalg.det(M) < 0:
        part['f'] = part['f'][:, ::-1].copy()


def skull(b):
    """Long beast skull: lofted sections from the nape to the muzzle, eye pits under heavy brows, horns and hooked jaws."""
    ts = np.linspace(0, 1, 26)
    knots = [0, .12, .30, .46, .62, .80, .93, 1]
    wide = np.interp(ts, knots, [.20, .46, .60, .50, .30, .21, .15, .03])
    top = np.interp(ts, knots, [.18, .42, .50, .40, .25, .17, .12, .02])
    low = np.interp(ts, knots, [.14, .24, .26, .22, .15, .11, .08, .01])
    nu = 32
    U, T = np.meshgrid(np.linspace(0, 1, nu + 1), ts)
    a = (U - .5) * 2 * np.pi
    s, c = np.sin(a), np.cos(a)
    x = np.sign(s) * np.abs(s) ** .86 * wide[:, None]
    z = np.where(c > 0, np.abs(c) ** .90 * top[:, None], -np.abs(c) ** .8 * low[:, None])
    pit = np.exp(-((T - .45) / .085) ** 2) * np.exp(-((np.abs(a) - .98) / .30) ** 2)
    brow = np.exp(-((T - .34) / .07) ** 2) * np.exp(-((np.abs(a) - .80) / .30) ** 2)
    keel = np.exp(-(a / .16) ** 2) * np.sin(np.pi * T)
    grow = 1 - .30 * pit + .20 * brow + .10 * keel
    y = .30 - 1.95 * T
    V = np.stack([x * grow, y, z * grow - .34 * T ** 1.6 + .05], -1) + HEAD
    F = _grid_quads(nu + 1, len(ts))
    V = V.reshape(-1, 3)
    n = _smooth_normals(V, F)
    if ((V - HEAD - (0, -.6, 0)) * n)[:, [0, 2]].sum() < 0:
        n = -n
    n = n.reshape(len(ts), nu + 1, 3)
    n[:, 0] = n[:, -1] = _norm(n[:, 0] + n[:, -1])
    b._add(V, F, np.stack([U, T], -1).reshape(-1, 2), 'head', skull_paint, rough=.62, emit=skull_emit, n=n.reshape(-1, 3), tile=(520, 520))

    def side():
        eye = HEAD + (.395, -.60, .165)
        ball(b, eye + (-.03, .02, 0), (.145, .25, .125), 'head', 'ink', 14, 9, rough=.9, tile=(24, 24))
        ball(b, eye + (.060, -.03, .035), (.092, .175, .070), 'head', 'jade_glow', 12, 7, emit='jade_glow', rough=.2, tile=(24, 24))
        lid = [(*(eye + (-.13, .32, .20)), .06), (*(eye + (-.02, .12, .165)), .06), (*(eye + (-.05, -.12, .115)), .05), (*(eye + (-.12, -.36, .0)), .015)]
        grooved(b, lid, 'head', pale_claw, 10, 4, 3, .6, .12, tile=(160, 256))
        cheek = [(*(HEAD + (.44, -.10, -.02)), .11), (*(HEAD + (.60, -.42, -.14)), .10), (*(HEAD + (.44, -.86, -.26)), .06), (*(HEAD + (.22, -1.15, -.30)), .02)]
        grooved(b, cheek, 'head', pale_claw, 10, 4, 3, .6, .12, tile=(160, 256))
        horn = [(*(HEAD + (.30, .02, .32)), .20), (*(HEAD + (.66, .28, .70)), .185), (*(HEAD + (1.02, .78, 1.05)), .145), (*(HEAD + (1.12, 1.22, 1.62)), .09), (*(HEAD + (.82, 1.30, 2.18)), .008)]
        grooved(b, horn, 'head', horn_paint, 16, 6, 5, 2.4, .14, tile=(224, 384))
        spur = [(*(HEAD + (.42, .10, .10)), .12), (*(HEAD + (.80, .34, .10)), .09), (*(HEAD + (1.05, .70, .26)), .01)]
        grooved(b, spur, 'head', horn_paint, 10, 4, 5, 2.4, .14, tile=(224, 384))
        hook = [(*(HEAD + (.36, -.30, -.20)), .13), (*(HEAD + (.62, -.74, -.52)), .135), (*(HEAD + (.52, -1.22, -.92)), .10), (*(HEAD + (.20, -1.46, -1.22)), .008)]
        grooved(b, hook, 'mouth', claw_paint, 12, 5, 3, .6, .12, tile=(160, 256))
        for k in range(4):
            q = HEAD + (.19 - .022 * k, -.92 - .17 * k, -.27 - .06 * k)
            grooved(b, [(*q, .035), (*(q + (.01, -.03, -.11)), .024), (*(q + (0, -.02, -.21 + .02 * k)), .003)], 'head', pale_claw, 6, 2, 3, .6, .05, tile=(160, 256))
    before = len(b.parts)
    b.mirror_add(side)
    for part in b.parts[before:]:                                # mirror_add only knows .L/.R names; head parts are shared.
        part['bones'] = list(part['bones'])


def horn_paint(U, V, C):
    ring = np.clip((np.sin(V * 62 + 1.5 * np.sin(U * 6)) - .55) / .3, 0, 1)[..., None] * np.clip(1 - V, 0, 1)[..., None]
    img = C['dead'] * (1 - .45 * ring) + C['bone_deep'] * .45 * ring
    tip = np.clip((V - .55) / .35, 0, 1)[..., None]
    gold = ((V > .07) & (V < .13))[..., None]
    return np.where(gold, C['gold'], img * (1 - tip) + C['ink'] * tip)


def build(out_dir):
    b = Builder(COLORS, tex_size=TEX_SIZE)
    # Black sinew inside, one tube for the reared part and one for the tail.
    up = [(*P[i, :3], P[i, 3] * .66) for i in range(0, RAISED + 2)]
    grooved(b, up, ['hips', 'up1', 'up2', 'up3', 'up4'], sinew, 26, 1, 7, 6., .14, tile=(256, 420))
    tail = [(*P[i, :3], P[i, 3] * .52) for i in range(RAISED, PLATES + 1)]
    grooved(b, tail, [f'tail{k}' for k in range(1, 8)], sinew, 20, 1, 7, 6., .14, tile=(256, 420))

    step = np.linalg.norm(P[1, :3] - P[0, :3])
    for i in range(1, PLATES):
        r = P[i, 3]

        def bump(d):
            keel = np.exp(-(np.arctan2(d[..., 0], d[..., 2]) / .20) ** 2) * (d[..., 2] > 0)
            flare = np.clip(-d[..., 1], 0, 1) ** 2                # The rear rim flares over the next plate.
            return 1 + .16 * keel + .14 * flare
        oriented(b, i, (r * 1.02, step * .74, r * .94), bone_of(i), bone_paint, 25, 11, bump=bump, tile=(300, 200), shift=(0, 0, r * .06))
        # Dorsal spike.
        base = P[i, :3] + BACK[i] * r * .95
        lean = D[i] * (.34 + .2 * r)
        if i > RAISED - 2:
            tall = r * .95
            grooved(b, [(*base, r * .20), (*(base + BACK[i] * tall * .5 + lean * .35), r * .13), (*(base + BACK[i] * tall + lean), .006)], bone_of(i), mane_paint, 7, 3, 3, .4, .1, tile=(96, 160))
    # Black mane down the reared back, three rows of flame blades.
    for i in range(0, RAISED):
        r = P[i, 3]
        for turn, size in ((0, 1.), (.62, .86), (-.62, .86), (1.15, .62), (-1.15, .62)):
            out = BACK[i] * np.cos(turn) + SIDE[i] * np.sin(turn)
            base = P[i, :3] + out * r * .78
            far = size * (1.28 - .035 * i)
            swing = 1 if (i + (turn > 0)) % 2 else -1
            tips = [(*base, .17 * size + .04), (*(base + out * far * .40 + D[i] * far * .16), .17 * size), (*(base + out * far * .66 + D[i] * far * .52 + SIDE[i] * .05 * swing), .11 * size),
                    (*(base + out * far * .74 + D[i] * far * 1.02 + SIDE[i] * .12 * swing), .006)]
            grooved(b, tips, bone_of(i) if i else 'head', mane_paint, 7, 3, 3, .4, .1, tile=(96, 160))

    for i in LEGS:
        r = P[i, 3]
        size = .55 + .75 * r
        for tag, s in (('l', 1), ('r', -1)):
            a = P[i, :3] + SIDE[i] * s * r * .72
            out = SIDE[i] * s
            drop = a[2]
            leg = [(*a, .15 * size + .03), (*(a + out * .55 * size + (0, 0, .24 * size)), .15 * size), (*(a + out * 1.05 * size + (0, 0, -.10 * size) + D[i] * .08), .105 * size), (*(a + out * 1.22 * size + (0, 0, -drop + .02) + D[i] * .22), .008)]
            grooved(b, leg, f'leg{i}{tag}', claw_paint, 9, 4, 3, .6, .12, tile=(160, 256))

    # Egg inside a cage of ribs that can open.
    ball(b, EGG, (.43, .40, .66), 'up2', egg_paint, 29, 19, span=(-np.pi, np.pi), emit=egg_emit, rough=.22, tile=(360, 300))
    for k, z in enumerate((3.72, 3.40, 3.06, 2.72, 2.40)):
        grow = 1 - .10 * abs(k - 2)
        for tag, s in (('l', 1), ('r', -1)):
            rib = [(s * .30, .28, z + .05, .10), (s * .78 * grow, .02, z + .12, .115), (s * .92 * grow, -.50, z + .02, .10), (s * .62 * grow, -1.06 * grow, z - .12, .075), (s * .16, -1.26 * grow, z - .20, .012)]
            grooved(b, rib, f'rib_{tag}', pale_claw, 10, 5, 3, .6, .12, tile=(160, 256))

    # Two mantis scythes.
    for tag, s in (('l', 1), ('r', -1)):
        upper = [(s * .34, .15, 3.90, .20), (s * .95, .26, 4.42, .21), (s * 1.55, .20, 4.78, .17)]
        grooved(b, upper, f'scythe_{tag}1', pale_claw, 14, 5, 3, .6, .14, tile=(160, 256))
        ball(b, (s * 1.55, .20, 4.78), (.25, .25, .25), f'scythe_{tag}1', bone_paint, 15, 9, rough=.7, tile=(300, 200))
        blade = [(s * 1.55, .20, 4.78, .17), (s * 1.70, -.55, 4.70, .24), (s * 1.74, -1.30, 4.15, .23), (s * 1.62, -1.85, 3.35, .15), (s * 1.42, -2.05, 2.55, .006)]
        grooved(b, blade, f'scythe_{tag}2', claw_paint, 14, 6, 3, .6, .20, tile=(160, 256))
        for k in range(4):
            q = np.array([s * 1.70, -.55 - .30 * k, 4.48 - .24 * k])
            grooved(b, [(*q, .075), (*(q + (0, .10, -.18)), .05), (*(q + (0, .10, -.40)), .005)], f'scythe_{tag}2', claw_paint, 7, 2, 3, .6, .1, tile=(160, 256))
    skull(b)

    axes = {f'leg{i}': [float(x) for x in D[i]] for i in LEGS}
    b.bake_and_save(NAME, out_dir, BONES, motion_module='motion_serpent', clips=('Idle', 'Walk', 'Attack', 'Spell', 'Death'),
                    extra_rig={'leg_axes': axes, 'game_clips': {'stand': 'Idle', 'walk': 'Walk', 'attack': 'Attack', 'spell': 'Spell', 'death': 'Death'}})
