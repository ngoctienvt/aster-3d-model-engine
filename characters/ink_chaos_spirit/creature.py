"""Primordial Chaos Spirit (Hon Linh, id 502, Elite). Follows chaos-spirit.png: hovering ink-smoke orb, 4 wings, stone ring."""
import numpy as np
from meshkit import Builder, shape, _norm
from treekit import ball, grooved

NAME = 'ink_chaos_spirit'
BUILD_MODE = 'mesh'
TRIANGLES = 16000
TEX_SIZE = 2048

COLORS = {k: np.array([int(v[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255 for k, v in dict(
    ink='242730', ink_deep='14161c',
    cloud='e4e6e8', cloud_shade='aeb4bc',
    stone='686e6c', stone_dark='3d4240',
    gold='c8a85c', gold_dark='85682a',
    jade='76c8a8', jade_glow='7df5cc',
).items()}

BONES = [
    ('root', None, (0, 0, 0), (0, -.25, 0)),
    ('hips', 'root', (0, 0, 1.45), (0, 0, 1.90)),
    ('ring', 'hips', (0, 0, 1.45), (0, -.30, 1.45)),
    ('wing_u.L', 'hips', (.68, 0, 1.88), (1.38, .12, 2.38)),
    ('wing_l.L', 'hips', (.58, 0, .98), (1.16, .10, .62)),
    ('wisp1', 'hips', (.48, -.28, 1.56), (.82, -.12, 1.72)),
    ('wisp2', 'hips', (-.48, .22, 1.32), (-.82, .36, 1.18)),
]


MID = np.array([0, 0, 1.45])


def _smoke(U, V, C):
    """Quiet ink body; the locks on top carry the swirl."""
    k = (.5 + .5 * np.sin(6 * np.pi * U + 5 * np.sin(4 * V)))[..., None] * .35
    return C['ink'] * (1 - k) + C['ink_deep'] * k


def _lock(top, low):
    def paint(U, V, C):
        k = np.clip(.5 + .5 * np.sin(4 * np.pi * U + 7 * V), 0, 1)[..., None] ** 2 * .55
        root = np.clip(1 - V / .22, 0, 1)[..., None]
        img = C[top] * (1 - k) + C[low] * k
        return img * (1 - root) + C['ink'] * root
    return paint


def _rift(U, V, C):
    vein = np.abs(np.sin(9 * V + 14 * U + 2 * np.sin(17 * V))) < .16
    return np.where(vein[..., None], C['jade_glow'] * .45 + .55, C['jade_glow'])


def _rift_emit(U, V, C):
    return _rift(U, V, C) * .95


def _feather(U, V, C):
    """Ink rim around a jade vane that opens towards the tip."""
    vane = (np.abs(U - .5) < .17 * np.clip((V - .22) / .15, 0, 1) * np.clip((1.02 - V) / .25, 0, 1))[..., None]
    return np.where(vane, C['jade'], C['ink'])


def _feather_emit(U, V, C):
    vane = (np.abs(U - .5) < .13) & (V > .32) & (V < .86)
    return np.where(vane[..., None], C['jade'] * .30, 0.)


def _paint_stone_ring(U, V, C):
    """Carved ancient grey-jade stone ring etched with glowing jade meander runes."""
    rune = (np.sin(U * 140.0) * np.sin(V * 24.0) > 0.35) & (np.abs(V - 0.5) < 0.28)
    return np.where(rune[..., None], C['jade_glow'], C['stone'])


def _emit_stone_ring(U, V, C):
    rune = (np.sin(U * 140.0) * np.sin(V * 24.0) > 0.35) & (np.abs(V - 0.5) < 0.28)
    return np.where(rune[..., None], C['jade_glow'] * 0.75, 0.0)


def build(out_dir):
    b = Builder(COLORS, tex_size=TEX_SIZE)

    # Ink body with a deep rift eye on the front.
    ball(b, MID, (.84, .78, .82), 'hips', _smoke, 29, 19, rough=.86, tile=(160, 160))
    slit = lambda wide, tall, out: [(0, MID[1] - .52 - out, MID[2] + tall * k, r * wide) for k, r in ((-1, .03), (-.66, .30), (-.30, .74), (0, 1), (.30, .74), (.66, .30), (1, .03))]
    curve_out = lambda pts: [(x, y - .27 * np.cos(1.25 * (z - MID[2]) / .72), z, r) for x, y, z, r in pts]
    grooved(b, curve_out(slit(.27, .74, -.10)), 'hips', 'ink_deep', 14, 4, 3, .4, .08, rough=.6, tile=(48, 48))
    grooved(b, curve_out(slit(.155, .60, .06)), 'hips', _rift, 14, 4, 3, .4, .05, emit=_rift_emit, rough=.2, tile=(128, 200))

    # Smoke locks wind around the body and leave it in hooked flames; none may cross the rift.
    rng = np.random.default_rng(11)
    placed, tries = [], 0
    while len(placed) < 34 and tries < 4000:
        tries += 1
        d = _norm(rng.normal(size=3))
        if (d[1] < -.45 and abs(d[0]) < .55) or any(np.dot(d, q) > .84 for q in placed):
            continue
        turn = _norm(np.cross((.25, -.35, 1.), d) + .30 * rng.normal(size=3))
        size = rng.uniform(.85, 1.25)
        way = [_norm(d * np.cos(a) + _norm(turn - d * (turn @ d)) * np.sin(a)) for a in (0, .32 * size, .66 * size, .92 * size, 1.10 * size)]
        if any(w[1] < -.55 and abs(w[0]) < .34 for w in way):
            continue
        placed.append(d)
        lift = (.84, .97, 1.02, 1.10, 1.30)
        thick = (.09, .20, .18, .10, .006)
        pts = [(*(MID + w * np.array([.86, .80, .84]) * k), t * size) for w, k, t in zip(way, lift, thick)]
        light = len(placed) % 2 == 0
        grooved(b, pts, 'wisp1' if d[0] > .5 else 'wisp2' if d[0] < -.5 else 'hips', _lock('cloud', 'cloud_shade') if light else _lock('ink', 'ink_deep'), 9, 4, 3, 1.2, .16, rough=.9, tile=(64, 96))

    # Four wings: a thick curved arm and a fan of separate feathers.
    def wings():
        for bone, root, far, tilt, count, size in (('wing_u.L', (.60, .06, 1.92), (1.52, .22, 2.72), 1, 5, 1.), ('wing_l.L', (.52, .06, 1.00), (1.26, .20, .44), -1, 4, .78)):
            a, z = np.array(root), np.array(far)
            arm = [(*a, .11 * size), (*(a + (z - a) * .35 + (0, 0, .16 * tilt)), .12 * size), (*(a + (z - a) * .75 + (0, 0, .10 * tilt)), .08 * size), (*z, .008)]
            grooved(b, arm, bone, 'ink', 9, 5, 3, .8, .12, rough=.7, tile=(48, 64))
            for k in range(count):
                t = k / (count - 1)
                q = a + (z - a) * (.18 + .62 * t) + (0, 0, .11 * tilt)
                out = _norm(np.array([1., .10, tilt * (-.45 + 1.05 * t)]))
                long = (.52 + .34 * t) * size
                bow = np.array([0, 0, .10 * tilt * long])
                b.ribbon([q, q + out * long * .45 - bow, q + out * long * .8, q + out * long + bow * 1.5], [.075 * size, .125 * size, .085 * size, .006], .045, (0, -1, 0), bone,
                         _feather, emit=_feather_emit, steps=5, nu=8, rough=.65, tile=(64, 128))
    b.mirror_add(wings)

    # 4. Orbiting carved ancient stone halo ring with glowing jade runes & 4 antique-gold clasps!
    b.torus_arc((0, 0, 1.45), 1.18, .095, 0, 360, 'xz', 'ring', _paint_stone_ring, emit=_emit_stone_ring, nu=36, nv=10, rough=0.66, tile=(256, 64))
    for ang_deg in (0, 90, 180, 270):
        a = np.radians(ang_deg)
        cx, cz = 1.18 * np.cos(a), 1.45 + 1.18 * np.sin(a)
        b.beveled_stone((cx, 0, cz), (.30, .30, .26), (0, -ang_deg, 0), 'ring', 'gold', bevel=.3, rock_rough=.02, rough=0.36, metal=0.42, tile=(48, 48))
        b.beveled_stone((1.18 * np.cos(a) * 1.10, 0, 1.45 + (cz - 1.45) * 1.10), (.16, .20, .42), (0, -ang_deg, 0), 'ring', 'gold_dark', bevel=.3, rock_rough=.02, rough=0.4, metal=0.4, tile=(48, 48))

    b.bake_and_save(
        NAME, out_dir, BONES,
        motion_module='motion_special', motion_style='floater',
        clips=('Idle', 'Walk', 'Attack', 'Spell', 'Death'),
    )
