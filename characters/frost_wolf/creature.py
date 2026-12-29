"""Frost Wolf (Sói Sương): lean lupine body, stone shards read off the design, a shingled frost mane."""
from __future__ import annotations
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / 'props' / 'creature')]

import motion_frost_wolf as motion
from anime_textures import TILES
from glb_exporter import export_glb
from kit_carved import Carved, unit
from kit_frost import limb_weights, z_chain_weights

NAME = 'frost_wolf'
OUT = ROOT / 'props' / 'out' / NAME / 'next'

SOCKETS = [
    ('glint', 'head', [0.0, 0.04, 0.16]),
    ('jaw',   'jaw',  [0.0, -0.02, 0.18]),
]


# Places on the side view of design.jpg, as (z, y) in metres
def P(px: float, py: float) -> tuple[float, float]:
    return (px - 1230) / 489 + .40, (750 - py) / 489


def sculpt() -> dict[str, list[tuple]]:
    g = Carved(('body', 'ice'))
    torso_w = z_chain_weights([('hips', -0.44), ('spine', -0.02), ('chest', 0.34), ('neck', 0.58)])
    neck_w = z_chain_weights([('chest', 0.36), ('neck', 0.54), ('head', 0.74)])
    tail_w = z_chain_weights([('tail3', -1.04), ('tail2', -0.78), ('tail1', -0.58), ('hips', -0.46)])
    FUR, TUFT, PLATE, MANE = TILES['fur_dark'], TILES['fur_chest'], TILES['basalt_plate'], TILES['ice_mane']
    GLOW, SEAM, DARK, VIS = TILES['glow_crystal'], TILES['glow_seam'], TILES['leather_dark'], TILES['stone_visage']

    # 1. Trunk: deep chest, tucked waist; the neck carries the head low and forward
    g.loft(torso_w, [
        (0, .85, -.60, .055, .05, .06), (0, .85, -.52, .125, .10, .13), (0, .845, -.36, .165, .135, .17), (0, .835, -.14, .150, .145, .165),
        (0, .825, .08, .170, .165, .215), (0, .815, .27, .195, .180, .270), (0, .825, .42, .185, .195, .255), (0, .86, .55, .135, .16, .20), (0, .88, .63, .06, .08, .10),
    ], tile=FUR, axis='z', n=18, steps=2, power=2.0, crease=80)
    g.tube(neck_w, [(0, .90, .38, .185), (0, 1.00, .52, .165), (0, 1.09, .64, .140), (0, 1.12, .74, .118)], tile=FUR, sides=14, flatten=(.9, 1.08), smooth_steps=3)

    # 2. Head: flat brow, a stop under the eyes, long straight muzzle
    g.loft('head', [
        (0, 1.135, .575, .075, .06, .07), (0, 1.135, .64, .134, .096, .120), (0, 1.13, .72, .148, .106, .130), (0, 1.118, .79, .130, .094, .118),
        (0, 1.092, .85, .098, .070, .080), (0, 1.072, .905, .074, .052, .050), (0, 1.062, .965, .062, .045, .042), (0, 1.056, 1.010, .046, .034, .034),
    ], tile=FUR, axis='z', n=16, steps=2, power=1.85, crease=60)
    g.loft('jaw', [(0, 1.000, .74, .088, .03, .062), (0, .992, .83, .070, .03, .050), (0, .998, .91, .052, .026, .036), (0, 1.008, .972, .030, .016, .018)],
           tile=FUR, axis='z', n=12, steps=2, power=2.2, crease=60)
    g.loft('head', [(0, 1.076, .990, .012, .010, .012), (0, 1.076, 1.012, .032, .020, .022), (0, 1.072, 1.034, .028, .015, .018), (0, 1.070, 1.040, .010, .006, .007)], tile=DARK, axis='z', n=10, crease=60)
    for s in (-1, 1):
        ear = 'ear' + ('.L' if s > 0 else '.R')
        g.loft(ear, [(s * .082, 1.150, .672, .058, .030, .040), (s * .090, 1.225, .668, .049, .020, .034), (s * .100, 1.300, .660, .032, .012, .024), (s * .112, 1.392, .648, .003, .003, .004)],
               tile=FUR, n=10, steps=2, power=1.5, crease=45)
        g.tuft(ear, (s * .084, 1.180, .702), (s * .108, 1.355, .664), .062, .005, (s * .25, 0, 1), DARK, 'body')
        g.tuft('head', (s * .055, 1.185, .72), (s * .085, 1.275, .700), .05, .014, (s * .1, 0, 1), TUFT, 'body', lift=.1)
        # stone mask over brow and cheekbone, with the eye burning between
        side = (s * .62, .30, .72)
        g.slab('head', [(s * .018, 1.150, .85), (s * .050, 1.205, .82), (s * .088, 1.190, .79), (s * .142, 1.232, .74), (s * .124, 1.158, .79), (s * .072, 1.140, .84)], side, .012, PLATE, crown=.010, bevel=.28, ridge=(.35, .3), sink=.02)
        g.slab('head', [(s * .056, 1.098, .86), (s * .080, 1.112, .84), (s * .130, 1.128, .79), (s * .112, 1.080, .82), (s * .078, 1.070, .85)], side, .009, PLATE, crown=.006, bevel=.3, ridge=(.35, .3), sink=.02)
        g.slab('head', [(s * .052, 1.118, .85), (s * .072, 1.142, .84), (s * .112, 1.156, .80), (s * .100, 1.126, .82), (s * .076, 1.114, .84)], side, .012, GLOW, 'ice', crown=.004, bevel=.3, sink=.02)
        g.crack('head', [(s * .13, 1.105, .74), (s * .13, 1.075, .78), (s * .13, 1.078, .81), (s * .11, 1.04, .85), (s * .09, 1.045, .90)], (s, .0, .35), .013, SEAM)
        # cheek ruff, swept back
        for k, (y, z, ln, dy, w) in enumerate(((1.15, .70, .15, .015, .075), (1.10, .715, .18, -.035, .085), (1.05, .73, .17, -.085, .080), (1.01, .745, .13, -.10, .062))):
            g.tuft('head', (s * .105, y, z), (s * (.185 - .012 * k), y + dy, z - ln), w, .024, (s, .15, .2), TUFT, 'body', lift=.10)

    # 3. Legs with a real elbow and hock, toes and claws
    for s in (-1, 1):
        q = '.L' if s > 0 else '.R'
        front, hind = limb_weights('arm' + q, 'fore' + q, .42, .10), limb_weights('thigh' + q, 'shin' + q, .40, .09)
        g.loft(front, [(s * .165, .075, .365, .040, .05, .045), (s * .165, .15, .352, .042, .046, .046), (s * .167, .28, .338, .046, .050, .052), (s * .168, .40, .325, .054, .058, .066),
                       (s * .166, .50, .335, .064, .070, .078), (s * .158, .64, .355, .080, .100, .100), (s * .135, .78, .35, .088, .125, .125), (s * .10, .90, .33, .070, .09, .10)],
               tile=FUR, n=14, steps=2, crease=80)
        g.loft(hind, [(s * .165, .075, -.455, .038, .05, .045), (s * .165, .16, -.480, .037, .040, .042), (s * .165, .28, -.525, .040, .042, .046), (s * .165, .38, -.560, .047, .050, .052),
                      (s * .163, .47, -.520, .060, .080, .072), (s * .155, .58, -.455, .078, .115, .105), (s * .135, .72, -.41, .092, .140, .135), (s * .10, .86, -.39, .080, .11, .12)],
               tile=FUR, n=14, steps=2, crease=80)
        for bone, z in (('hand' + q, .395), ('foot' + q, -.425)):
            g.loft(bone, [(s * .165, .052, z - .085, .034, .028, .045), (s * .165, .055, z - .03, .056, .040, .052), (s * .165, .045, z + .04, .062, .036, .043), (s * .165, .034, z + .085, .048, .020, .032)],
                   tile=FUR, axis='z', n=12, steps=2, power=2.4, crease=80)
            for j in (-1.5, -.5, .5, 1.5):
                x, f = s * .165 + j * .030, z + .088 - .010 * abs(j)
                g.loft(bone, [(x, .034, f - .05, .015, .020, .030), (x, .032, f - .005, .018, .022, .030), (x, .022, f + .028, .011, .012, .020)], tile=FUR, axis='z', n=8, steps=2, crease=80)
                g.tuft(bone, (x, .026, f + .016), (x, .004, f + .068), .015, .008, (0, 1, .3), DARK, 'body', lift=.12)

    # 4. Stone shards grown out of shoulder, haunch and foreleg; outlines read off the side view
    def shard(bone, s, px, x, thick=.026, crown=.026, way=(1, .06, .06), **k):
        pts = [P(x_ - (24 + max(0, y_ - 400) * .48) * bone.startswith(('thigh', 'shin')), y_) for x_, y_ in px]
        g.slab(bone, [(s * x, y, z) for z, y in pts], (s * way[0], way[1], way[2]), thick, PLATE, crown=crown, **{**dict(bevel=.24, ridge=(.16, .55), sink=.05, stiff=.55), **k})
    for s in (-1, 1):
        q = '.L' if s > 0 else '.R'
        shard('spine', s, [(1008, 318), (1078, 312), (1140, 338), (1128, 372), (1062, 352)], .2, stiff=.3)
        shard('spine', s, [(1060, 350), (1135, 362), (1130, 398), (1085, 380)], .2, thick=.018, stiff=.3)
        shard('arm' + q, s, [(1118, 298), (1172, 318), (1200, 378), (1190, 430), (1150, 392), (1132, 360)], .2, thick=.030)
        shard('arm' + q, s, [(1126, 232), (1170, 262), (1228, 305), (1268, 392), (1226, 494), (1192, 440), (1196, 380), (1150, 310)], .2, thick=.050, crown=.034)
        g.crack('arm' + q, [(s * .2, y, z) for z, y in (P(1168, 318), P(1200, 330), P(1216, 345), P(1218, 385), P(1232, 415), P(1224, 470))], (s, .06, .06), .017, SEAM)
        g.crack('arm' + q, [(s * .2, y, z) for z, y in (P(1216, 345), P(1226, 325), P(1222, 300))], (s, .06, .06), .013, SEAM)
        shard('thigh' + q, s, [(792, 322), (826, 356), (846, 404), (832, 418), (800, 398)], .2)
        shard('thigh' + q, s, [(843, 342), (868, 374), (864, 396), (846, 398)], .2, thick=.018)
        shard('thigh' + q, s, [(802, 402), (838, 412), (866, 388), (886, 486), (872, 520), (842, 462)], .2, thick=.036)
        shard('shin' + q, s, [(868, 488), (894, 490), (882, 536), (852, 560), (844, 530)], .2, thick=.022, stiff=.4)
        # the greave wraps the foreleg from the front
        fore = 'fore' + q
        x, out = s * .167, s * .05
        g.slab(fore, [(x - out, .16, .4), (x + s * .002, .125, .4), (x + out, .16, .4), (x + out * 1.15, .40, .4), (x + out * .95, .535, .4), (x + out * .15, .43, .4), (x - out * .9, .40, .4)], (s * .55, .0, .84), .020, PLATE, crown=.020, bevel=.24, ridge=(.05, .8), sink=.03)
        g.slab(fore, [(x + out, .40, .36), (x + s * .062, .575, .33), (x + s * .062, .46, .30), (x + s * .062, .30, .31)], (s, .0, .15), .018, PLATE, crown=.014, sink=.03, stiff=.4)
        g.crack(fore, [(x + s * .015, .385, .4), (x + s * .030, .34, .4), (x + s * .024, .29, .4), (x + s * .034, .24, .4)], (s * .55, 0, .84), .012, SEAM)
        # throat light
        g.crack('neck', [(s * .1, y, z) for z, y in (P(1338, 262), P(1322, 296), P(1312, 330), P(1306, 366))], (s, 0, .5), .013, SEAM)

    # 5. Dark fur breaking the outline: chest, belly, elbow, haunch, croup
    for s in (-1, 1):
        for x, y, z, tx, ty, tz, w in ((.05, .90, .60, .055, .73, .635, .10), (.10, .85, .555, .115, .68, .575, .10), (.045, .78, .585, .045, .59, .56, .10), (.09, .70, .52, .085, .52, .47, .09),
                                       (.07, .60, .30, .07, .50, .15, .075), (.06, .63, .14, .06, .56, .0, .065), (.150, .64, -.50, .155, .44, -.60, .06), (.150, .76, -.50, .155, .54, -.64, .07)):
            bone = 'chest' if z > 0 else 'thigh' + ('.L' if s > 0 else '.R')
            g.tuft(bone, (s * x, y, z), (s * tx, ty, tz), w * .86, .026, (s * .5, 0, 1) if z > .3 else ((s * .2, -1, 0) if z > 0 else (s * .6, 0, -1)), TUFT, 'body', lift=.10)
    for z, ln in ((-.22, .14), (-.34, .15), (-.46, .16)):
        for x in (-.055, .055):
            g.tuft('hips', (x, .965, z), (x * 1.2, .972, z - ln * 1.25), .070, .020, (x, 1, 0), TUFT, 'body', lift=.06)
    for z, y, ln in ((.60, .80, .20), (.61, .92, .18)):
        g.tuft('chest', (0, y, z), (0, y - ln, z + .015), .11, .032, (0, 0, 1), TUFT, 'body', lift=.12)

    # 6. Frost mane: a full mass, then rows of clumps laid back over it like shingles
    g.tube(neck_w, [(0, 1.17, .66, .085), (0, 1.13, .54, .150), (0, 1.06, .40, .185), (0, .99, .24, .165), (0, .95, .10, .08)], tile=MANE, part='ice', sides=14, flatten=(1.05, 1.0), smooth_steps=2)
    rng = np.random.default_rng(7)
    rows = [  # middle, radius, how far round, clumps, length, bone
        ((0, 1.17, .70), .085, 62, 5, .20, 'head'), ((0, 1.14, .615), .135, 104, 8, .245, 'neck'), ((0, 1.09, .52), .180, 122, 10, .27, 'neck'),
        ((0, 1.04, .42), .200, 118, 10, .28, 'chest'), ((0, .99, .31), .195, 96, 8, .27, 'chest'), ((0, .955, .19), .165, 78, 7, .25, 'chest'), ((0, .945, .09), .120, 62, 5, .20, 'chest')]
    for r, (mid, rad, span, count, length, bone) in enumerate(rows):
        for k in range(count):
            t = (k + .5 * (r % 2) + .25) / (count - .0) * 2 - 1
            a = np.radians(span * np.clip(t, -1, 1) + rng.uniform(-4, 4))
            out = np.array([np.sin(a), np.cos(a), 0.])
            low = np.clip(-np.cos(a) + .55, 0, 1)
            root = np.asarray(mid) + out * rad * .86
            way = unit(np.array([0, .13 - .75 * low, -1.]) + out * (.50 - .22 * low))
            ln = length * rng.uniform(.85, 1.15) * (1 + .12 * np.cos(a))
            g.tuft(bone, root, root + way * ln, .125 * rng.uniform(.88, 1.1), .034, out, MANE, 'ice', lift=.13)
    for s in (-1, 1):  # two long locks falling before the shoulder
        for x, y, z, tx, ty, tz, w in ((.125, 1.06, .60, .150, .80, .575, .10), (.145, 1.02, .54, .178, .73, .535, .11), (.155, 1.00, .47, .200, .80, .40, .11)):
            g.tuft('chest', (s * x, y, z), (s * tx, ty, tz), w, .032, (s, 0, .6), MANE, 'ice', lift=.12)
    g.tuft('head', (0, 1.205, .755), (0, 1.40, .60), .085, .03, (0, 1, .7), MANE, 'ice', lift=.14)

    # 7. Tail: dark to the middle, then one long frost brush
    g.tube(tail_w, [(0, .87, -.50, .070), (0, .80, -.66, .078), (0, .67, -.80, .088), (0, .54, -.92, .080), (0, .45, -1.01, .045)], tile=FUR, sides=12, smooth_steps=2)
    along = unit((0, -.72, -.70))
    for k, (y, z, bone) in enumerate(((.80, -.66, 'tail1'), (.70, -.77, 'tail2'), (.61, -.86, 'tail2'))):
        for a in np.radians([0, 72, 144, 216, 288]) + k * .6:
            out = np.array([np.sin(a), np.cos(a) * .72, -np.cos(a) * .70])
            g.tuft(bone, np.array([0, y, z]) + out * .068, np.array([0, y, z]) + out * .100 + along * .25, .066, .024, out, TUFT, 'body', lift=.10)
    for ring, (y, z, rad, ln, count) in enumerate(((.575, -.895, .066, .26, 7), (.50, -.965, .052, .28, 6))):
        for a in np.arange(count) * 2 * np.pi / count + ring * .5:
            out = np.array([np.sin(a), np.cos(a) * .72, -np.cos(a) * .70])
            g.tuft('tail3', np.array([0, y, z]) + out * rad, np.array([0, y, z]) + out * rad * .75 + along * ln, .095, .032, out, MANE, 'ice', lift=.16)
    g.tuft('tail3', (0, .50, -.96), (0, .245, -1.20), .12, .055, (0, .7, -.7), MANE, 'ice', lift=.05)
    return g.parts


def build(out_dir: Path = OUT) -> Path:
    return export_glb(
        NAME,
        sculpt(),
        Path(out_dir) / 'game',
        motion.REST,
        motion,
        tex_size=1024,
        sockets=SOCKETS,
        ice_parts={'ice'},
        has_metal=False,
    )


if __name__ == '__main__':
    build()
