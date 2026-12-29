"""Mirror Guard (Vệ Binh Gương): bevelled stone plate over dark padding, pauldrons hewn from ice, a tower mirror shield."""
from __future__ import annotations
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / 'props' / 'creature')]

import motion_mirror_guard as motion
from anime_textures import TILES
from glb_exporter import export_glb
from kit_carved import Carved, unit
from kit_frost import _closed_loft_uv, limb_weights, spine_weights

NAME = 'mirror_guard'
OUT = ROOT / 'props' / 'out' / NAME / 'next'

SOCKETS = [
    ('glint',  'hand.R', [0.0, -0.56, 0.04]),
    ('shield', 'shield', [0.0, 0.0, 0.08]),
]
ATTACHMENTS = {
    'shield':       ('shield', True),
    'shield_frame': ('shield', False),
}


# Places on the front view of design.jpg, as (x, y) in metres; the guard's left is the picture's right
def P(px: float, py: float) -> tuple[float, float]:
    return (px - 278) / 315, (757 - py) / 315


def sculpt() -> dict[str, list[tuple]]:
    g = Carved(('body', 'ice', 'shield', 'shield_frame'))
    PLATE, TRIM, ICE, MIRROR = TILES['basalt_plate'], TILES['basalt_trim'], TILES['ice_crystal'], TILES['ice_mirror']
    GLOW, SEAM, DARK, BASE = TILES['glow_crystal'], TILES['glow_seam'], TILES['leather_dark'], TILES['stone_visage']
    F, B = (0, 0, 1), (0, 0, -1)
    trunk = spine_weights([('hips', 1.06), ('spine', 1.24), ('chest', 1.40)])

    def front(bone, px, way=F, z=0., **k):
        g.slab(bone, [(*P(*p), z) for p in px], way, **{**dict(thick=.018, tile=PLATE, crown=.022, bevel=.16, ridge=(.05, .8), sink=.02), **k})

    def both(px):  # half an outline from top to bottom on the right of the picture, closed by its reflection
        return px + [(556 - x, y) for x, y in reversed(px) if abs(x - 278) > .5]

    # 1. Dark padding under everything
    g.loft(trunk, [(0, .90, 0, .15, .11, .12), (0, 1.02, 0, .175, .125, .14), (0, 1.16, 0, .155, .115, .12), (0, 1.26, 0, .150, .115, .11), (0, 1.36, 0, .17, .12, .12)], tile=DARK, n=16, steps=2, power=2.3)
    g.loft('neck', [(0, 1.62, .0, .11, .10, .10), (0, 1.80, .01, .085, .085, .085)], tile=DARK, n=12)

    # 2. Cuirass: a keeled shell, breastplate and back plate over it, chevron lames at the waist
    g.loft('chest', [(0, 1.295, .005, .165, .135, .115), (0, 1.36, .005, .195, .165, .130), (0, 1.46, .0, .245, .195, .155), (0, 1.56, -.005, .262, .190, .168),
                     (0, 1.65, -.01, .235, .150, .150), (0, 1.715, -.01, .165, .110, .115)], tile=BASE, n=20, steps=2, power=1.9, crease=40)
    front('chest', both([(278, 262), (312, 236), (338, 222), (346, 262), (332, 292), (300, 306), (278, 322)]), thick=.026, crown=.030)
    front('chest', both([(278, 268), (296, 254), (318, 246), (300, 272), (278, 288)]), thick=.014, crown=.012, tile=TRIM)
    front('chest', both([(278, 216), (300, 206), (322, 214), (312, 232), (278, 250)]), thick=.016, crown=.012)
    front('chest', both([(278, 228), (318, 218), (336, 240), (326, 292), (278, 318)]), way=B, thick=.022, crown=.026)
    for k, (y, w, drop) in enumerate(((1.335, .160, .055), (1.262, .148, .050), (1.190, .150, .050))):
        for way in (F, B):
            q = way[2]
            g.slab('spine' if k else 'chest', [(0, y - .012, 0), (w * .62, y + .030, 0), (w, y + .034, 0), (w * .98, y - .034, 0), (0, y - .034 - drop, 0), (-w * .98, y - .034, 0), (-w, y + .034, 0), (-w * .62, y + .030, 0)],
                   (0, 0, q), .016, PLATE if k % 2 else TRIM, crown=.014, bevel=.22, ridge=(.05, .4), sink=.03)
    # gorget: a standing collar of two lames
    for r, y, h, tile in ((.135, 1.655, .085, PLATE), (.112, 1.715, .070, TRIM)):
        g.sheet('chest' if tile == PLATE else 'neck', lambda u, v, r=r, y=y, h=h: np.array([np.sin(u * 2 * np.pi + np.pi) * r * (1.12 - .10 * v), y + h * v - .035 * np.cos(u * 2 * np.pi + np.pi) * (1 - v), np.cos(u * 2 * np.pi + np.pi) * r * (1.10 - .06 * v)]),
                18, 2, .018, tile, uv=lambda u, v: (.1 + .8 * (1 - v), .4 + .5 * v))

    # 3. Belt, pointed tabard and flared tassets in three overlapping rows
    skirt = lambda u, v, a0, a1, y0, y1, r0, r1, tip: (lambda a, y, r: np.array([np.sin(a) * r, y, np.cos(a) * r * .80]))(
        a0 + (a1 - a0) * u, y1 + (y0 - tip * (1 - abs(2 * u - 1)) - y1) * (1 - v), r1 + (r0 - r1) * (1 - v))
    lame_uv = lambda u, v: (min(1, 4.5 * min(u, 1 - u, .5 * v, .9 - .9 * v + .1)), v)
    for k, (y1, y0, r1, r0, tile) in enumerate(((.99, .765, .215, .285, PLATE), (1.075, .885, .195, .262, TRIM), (1.145, 1.00, .175, .232, PLATE))):
        for s in (-1, 1):
            for a0, a1 in ((22, 84), (80, 128), (124, 172)):
                lo, hi = np.radians(a0) * s, np.radians(a1) * s
                if s < 0:
                    lo, hi = hi, lo
                g.sheet('hips', lambda u, v, lo=lo, hi=hi, y0=y0, y1=y1, r0=r0, r1=r1: skirt(u, v, lo, hi, y0, y1, r0, r1, .035), 6, 3, .016, tile, uv=lame_uv, crease=30)
    front('hips', [(240, 372), (258, 380), (298, 380), (316, 372), (314, 446), (278, 486), (242, 446)], thick=.024, crown=.030, z=.2, stiff=.6)
    front('hips', [(236, 372), (278, 384), (320, 372), (316, 446), (278, 480), (240, 446)], way=B, thick=.022, crown=.026, z=-.2, stiff=.6)
    g.sheet('hips', lambda u, v: np.array([np.sin(u * 2 * np.pi) * .186, 1.115 + .052 * v, np.cos(u * 2 * np.pi) * .160]), 22, 2, .02, TRIM, uv=lambda u, v: (.35, v))
    front('hips', [(278, 362), (300, 382), (278, 404), (256, 382)], thick=.026, crown=.026, bevel=.3, tile=TRIM, ridge=(.1, .1), stiff=.8)

    # 4. Great helm: pointed crest swept up from the brow, long ribbed visor with a burning slit
    g.loft('head', [(0, 1.735, .010, .080, .085, .080), (0, 1.80, .005, .104, .110, .105), (0, 1.88, .0, .116, .124, .128), (0, 1.95, .0, .112, .120, .128), (0, 2.01, .0, .086, .094, .100), (0, 2.045, .0, .040, .05, .05)],
           tile=BASE, n=18, steps=2, power=2.0, crease=40)
    front('head', both([(278, 158), (300, 152), (309, 158), (306, 196), (278, 226)]), thick=.030, crown=.040, ridge=(.04, .82), bevel=.14, only=('body',))
    g.loft('head', [(0, 1.925, .040, .118, .100, .060), (0, 1.955, .045, .110, .098, .070), (0, 2.00, .045, .080, .078, .070), (0, 2.07, .040, .046, .050, .050), (0, 2.14, .034, .022, .026, .028), (0, 2.215, .024, .003, .003, .004)],
           tile=PLATE, n=12, steps=1, power=1.45, crease=26)
    front('head', both([(278, 150), (292, 142), (306, 136), (314, 146), (300, 156), (278, 166)]), thick=.016, crown=.012, tile=TRIM, bevel=.25)
    g.crack('head', [(*P(*p), 0) for p in ((245, 153), (262, 160), (279, 168))], F, .034, GLOW, 'ice', raise_by=.012)
    g.crack('head', [(*P(*p), 0) for p in ((311, 153), (294, 160), (277, 168))], F, .034, GLOW, 'ice', raise_by=.012)
    for s in (-1, 1):
        for k in (0, 1, 2):
            g.crack('head', [(s * (.026 + .022 * k), 1.862 - .004 * k, 0), (s * (.020 + .019 * k), 1.80 - .0 * k, 0), (s * (.012 + .013 * k), 1.755 + .012 * k, 0)], F, .008, DARK, raise_by=.002)
        g.slab('head', [(0, 1.94, .06), (0, 1.95, -.05), (0, 1.86, -.10), (0, 1.79, -.04), (0, 1.80, .06), (0, 1.87, .09)], (s, 0, .1), .010, TRIM, crown=.010, sink=.02)

    # 5. Arms: stacked lames, a winged elbow, a flared vambrace; pauldrons hewn from clear ice
    for s in (-1, 1):
        q = '.L' if s > 0 else '.R'
        arm, fore, hand = 'arm' + q, 'fore' + q, 'hand' + q if s < 0 else 'shield'  # (the fist stays closed on the shield's grip)
        g.tube(limb_weights(arm, fore, 1.32, .09), [(s * .27, 1.64, 0, .075), (s * .345, 1.48, .01, .066), (s * .38, 1.32, .025, .060), (s * .40, 1.16, .055, .054), (s * .42, 1.00, .09, .042)], tile=DARK, sides=12, smooth_steps=2)
        for k in range(3):
            y = 1.535 - .062 * k
            x = .325 + .014 * k
            g.loft(arm, [(s * x, y - .045, .008, .092, .092, .088), (s * x, y - .036, .008, .094, .095, .090), (s * (x - .004), y + .030, .008, .078, .080, .076)], tile=TRIM if k % 2 else PLATE, n=12, crease=30)
        g.loft(fore, [(s * .383, 1.255, .025, .060, .062, .06), (s * .381, 1.295, .022, .080, .076, .082), (s * .380, 1.345, .018, .070, .066, .076), (s * .375, 1.385, .012, .045, .045, .05)], tile=PLATE, n=10, power=1.6, crease=25)
        g.gem(fore, (s * .435, 1.315, -.035), (s * .72, .42, -.55), .085, .05, .040, TRIM, 'body', sides=5)
        g.loft(fore, [(s * .418, .995, .088, .054, .056, .056), (s * .414, 1.045, .078, .058, .060, .062), (s * .405, 1.13, .062, .074, .074, .078), (s * .398, 1.205, .046, .086, .084, .090), (s * .396, 1.225, .043, .080, .078, .084)],
               tile=BASE, n=12, power=1.7, crease=30)
        g.slab(fore, [(s * .41, 1.02, .1), (s * .41, 1.03, .045), (s * .41, 1.13, .0), (s * .41, 1.265, -.01), (s * .41, 1.22, .06), (s * .41, 1.18, .125), (s * .41, 1.09, .13)], (s, .05, .25), .014, PLATE, crown=.020, bevel=.18, sink=.02)
        g.sculpted_hand(hand, (s * .42, 1.00, .09), (0, -.95, .30), side=s, scale=1.22, tile=BASE, grip=.95)
        g.slab(hand, [(s * .43, .985, .13), (s * .43, .985, .06), (s * .43, .90, .085), (s * .43, .90, .145)], (s, .0, .2), .010, TRIM, crown=.008, sink=.01, reach=.05)
        # the pauldron: one cut block, an outer and an inner horn, a hanging lame
        def at(px, py, z):
            x, y = P(px, py)
            return (-x * s, y, z)  # read off the picture's left shoulder
        core = [at(*v) for v in ((152, 222, .0), (150, 214, .07), (150, 214, -.07), (172, 196, .10), (172, 196, -.10), (205, 190, .105), (205, 190, -.105), (222, 206, .07), (222, 206, -.07),
                                 (222, 236, .10), (222, 236, -.10), (186, 236, .145), (186, 236, -.145), (150, 246, .115), (150, 246, -.115), (142, 262, .06), (142, 262, -.06), (176, 268, .13), (176, 268, -.13), (212, 262, .09), (212, 262, -.09))]
        g.crease = 14
        g.hull(core, ICE, arm, 'ice')
        g.hull([at(*v) for v in ((122, 188, -.01), (148, 240, .06), (148, 240, -.08), (176, 200, .06), (176, 200, -.08), (168, 236, .0))], ICE, arm, 'ice')
        g.hull([at(*v) for v in ((207, 176, -.01), (194, 206, .06), (194, 206, -.08), (222, 214, .05), (222, 214, -.07), (205, 230, .0))], ICE, arm, 'ice')
        g.hull([at(*v) for v in ((133, 276, .0), (142, 254, .08), (142, 254, -.08), (166, 278, .115), (166, 278, -.115), (208, 270, .09), (208, 270, -.09), (196, 252, .10), (196, 252, -.10), (150, 250, .0))], ICE, arm, 'ice')
        g.crease = None

    # 6. Legs: cuisse, pointed knee, greave with a calf, lamed sabaton
    for s in (-1, 1):
        q = '.L' if s > 0 else '.R'
        thigh, shin, foot = 'thigh' + q, 'shin' + q, 'foot' + q
        g.fresh()
        g.tube(limb_weights(thigh, shin, .54, .09), [(s * .125, 1.00, 0, .095), (s * .15, .78, .01, .082), (s * .168, .54, .025, .066), (s * .172, .32, .01, .06), (s * .172, .10, .01, .05)], tile=DARK, sides=12, smooth_steps=2)
        g.loft(thigh, [(s * .165, .625, .022, .076, .084, .072), (s * .160, .70, .018, .086, .098, .084), (s * .150, .82, .010, .100, .112, .098), (s * .138, .94, .0, .100, .105, .100)], tile=BASE, n=14, steps=2, power=1.9, crease=40)
        g.slab(thigh, [(s * .105, .90, 0), (s * .200, .90, 0), (s * .228, .78, 0), (s * .215, .66, 0), (s * .165, .625, 0), (s * .110, .66, 0), (s * .092, .78, 0)], (s * .15, 0, 1), .014, PLATE, crown=.020, sink=.02)
        g.loft(shin, [(s * .172, .125, .012, .058, .058, .062), (s * .172, .20, .010, .062, .062, .070), (s * .173, .31, .006, .076, .072, .092), (s * .173, .40, .006, .086, .080, .104), (s * .170, .485, .012, .078, .078, .082)], tile=BASE, n=14, steps=2, power=1.9, crease=40)
        g.slab(shin, [(s * .118, .46, 0), (s * .170, .42, 0), (s * .226, .46, 0), (s * .236, .36, 0), (s * .206, .20, 0), (s * .212, .125, 0), (s * .172, .10, 0), (s * .134, .125, 0), (s * .138, .20, 0), (s * .108, .37, 0)], (s * .1, 0, 1), .016, PLATE, crown=.026, ridge=(.04, .86), sink=.02)
        g.slab(shin, [(s * .170, .655, 0), (s * .222, .60, 0), (s * .226, .535, 0), (s * .170, .455, 0), (s * .114, .535, 0), (s * .118, .60, 0)], (s * .12, .05, 1), .034, TRIM, crown=.040, bevel=.26, ridge=(.08, .5), sink=.04, stiff=.8)
        g.slab(shin, [(s * .17, .645, -.030), (s * .17, .60, .045), (s * .17, .53, .05), (s * .17, .485, -.01), (s * .17, .56, -.045)], (s, .05, 0), .022, PLATE, crown=.018, sink=.02)
        g.fresh()
        g.loft(foot, [(s * .172, .060, -.095, .036, .040, .055), (s * .172, .066, -.06, .056, .075, .064), (s * .173, .066, .01, .064, .072, .064), (s * .175, .050, .09, .064, .050, .049), (s * .177, .036, .16, .050, .030, .035), (s * .180, .026, .235, .010, .010, .024)],
               tile=BASE, axis='z', n=14, steps=2, power=1.9, crease=40)
        for z0, z1, w, y in ((.0, .075, .058, .2), (.07, .135, .054, .2)):
            g.slab(foot, [(s * .174 - w, y, z0), (s * .174 + w, y, z0), (s * .174 + w * .92, y, z1), (s * .174, y, z1 + .025), (s * .174 - w * .92, y, z1)], (0, 1, .25), .010, TRIM, crown=.008, bevel=.24, sink=.012, up=(0, 0, 1))

    g.fresh(False)

    # 7. Tower shield: an eight-sided stone frame with claws at its corners, holding one great mirror
    sx, sy, sz = .56, 1.0, .235
    half = [(0, .665), (.165, .56), (.285, .36), (.272, -.28), (.17, -.50), (0, -.665)]
    outline = lambda k, h=0.: [(sx + x * k, sy + y * (1 - (1 - k) * .55), sz + h) for x, y in half + [(-x, y) for x, y in reversed(half[1:-1])]]
    g.crease = 16
    rings = [np.array(outline(k, h)) for k, h in ((.90, -.040), (1.0, -.018), (1.0, .016), (.93, .040), (.80, .040), (.77, .006))]
    faces, uvs = _closed_loft_uv(rings)
    uvs = np.stack([np.clip(np.abs((faces[..., 0] - sx)) * 0 + np.where(faces[..., 2] > sz + .02, .1, .55), 0, 1), np.clip((faces[..., 1] - sy) / 1.35 + .5, 0, 1)], -1)
    g.add_faces('shield_frame', 'shield', PLATE, faces, uvs)
    rings = [np.array(outline(k, h)) for k, h in ((.80, .004), (.80, .022), (.70, .040), (.34, .052))]
    faces, _ = _closed_loft_uv(rings)
    g.add_faces('shield', 'shield', MIRROR, faces, np.stack([np.clip((faces[..., 0] - sx) / .56 + .5, 0, 1), np.clip((faces[..., 1] - sy) / 1.33 + .5, 0, 1)], -1))
    g.crease = None
    for k, (x, y) in enumerate(half):
        for s in ((1,) if abs(x) < .01 else (-1, 1)):
            inward = unit((-s * x, -y * .55, 0))
            base = np.array([sx + s * x * .93, sy + y * .965, sz + .030])
            g.gem('shield', base, inward, .15 if k in (0, 5) else .11, .055, .040, TRIM, 'shield_frame', sides=5, flat=.6)
    for s in (-1, 1):
        g.crack('shield', [(sx + s * .02, sy + .47, sz), (sx + s * .155, sy + .30, sz), (sx + s * .15, sy - .22, sz), (sx + s * .02, sy - .44, sz)], F, .016, SEAM, 'shield', only=('shield',))
        g.crack('shield', [(sx + s * .155, sy + .30, sz), (sx + s * .215, sy + .36, sz)], F, .012, SEAM, 'shield', only=('shield',))
        g.crack('shield', [(sx + s * .15, sy - .22, sz), (sx + s * .20, sy - .28, sz)], F, .012, SEAM, 'shield', only=('shield',))
    for dy in (.12, -.02):
        g.bar('shield', (sx - .20, sy + dy, sz - .055), (sx - .02, sy + dy, sz - .055), .020, DARK, 'shield_frame')

    # 8. Broadsword of ice with a stone hilt
    bx, by, bz = -.44, .96, .12
    g.tube('hand.R', [(bx, by + .13, bz, .017), (bx, by - .06, bz, .019)], tile=DARK, sides=8)
    g.gem('hand.R', (bx, by + .15, bz), (0, 1, 0), .035, .035, .032, TRIM, 'body', sides=6)
    g.box('hand.R', (bx, by - .075, bz), (.11, .055, .052), tile=TRIM)
    for s in (-1, 1):
        g.tuft('hand.R', (bx + s * .03, by - .075, bz), (bx + s * .165, by - .035, bz), .058, .022, F, PLATE, 'body', lift=.0, sway=-.10 * s)
    g.stone('hand.R', (bx, by - .075, bz + .028), (.016, .020, .010), tile=GLOW, part='ice', n=8)
    rings = []
    for y, w, t in ((-.09, .050, .016), (-.16, .044, .017), (-.52, .040, .015), (-.72, .044, .013), (-.84, .022, .008), (-.915, .002, .002)):
        c = np.array([bx, by + y, bz])
        rings.append(np.array([c + (w, 0, 0), c + (w * .42, 0, t), c + (0, 0, t * .55), c + (-w * .42, 0, t), c + (-w, 0, 0), c + (-w * .42, 0, -t), c + (0, 0, -t * .55), c + (w * .42, 0, -t)]))
    faces, _ = _closed_loft_uv(rings)
    u = 1 - np.clip(np.abs(faces[..., 0] - bx) / .05, 0, 1)
    g.add_faces('ice', 'hand.R', ICE, faces, np.stack([u, np.clip((by - faces[..., 1]) / .92, 0, 1)], -1), 14)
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
        attachments=ATTACHMENTS,
        ice_parts={'ice', 'shield'},
        has_metal=True,
    )


if __name__ == '__main__':
    build()
