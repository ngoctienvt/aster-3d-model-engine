"""Story props of the region: ruins, camp remains, lairs, shrines, village and stream furniture."""
import math
from recipes.land_shared import ART, tilt, turn_z

TAU = 2 * math.pi


def giant_root(k):
    k.begin('body')
    for y, r, h, s in ((0, .85, 3.3, 1), (1.3, .5, 2.2, -1), (-1.1, .42, 1.5, 1)):
        k.tube([(-5.2, y + s * .6, -.2), (-3.4, y, h * .62), (-.6, y - s * .3, h), (2.4, y, h * .7), (5.2, y + s * .5, -.2)],
               [r * .75, r, r * .9, r * .85, r * .5], 'ink_black_root', segs_lo=8, wobble=.03)
    for x, a in ((-2.6, 40), (1.6, 130), (3.6, 80)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        k.tube([(x, 0, 1.7), (x + c * 1.2, s * 1.4, .9), (x + c * 2.4, s * 2.8, 0)], [.32, .22, .08], 'ink_black_root', segs_lo=6)


def root_claw(k):
    k.begin('body')
    for i in range(6):
        a = i * TAU / 6
        c, s = math.cos(a), math.sin(a)
        k.tube([(c * 1.5, s * 1.3, -.1), (c * 1.25, s * 1.1, .9 + .2 * (i % 3)), (c * .5, s * .45, 1.9 + .5 * (i % 2)), (c * .1, s * .5, 2.5 + .4 * (i % 3))],
               [.3, .22, .13, .03], 'ink_black_root', segs_lo=6, wobble=.02)


def boat(k):
    k.begin('body')
    def hull(u, v):
        x = (u - .5) * 6.4
        w = .98 * max(.05, 1 - abs(2 * u - 1) ** 2.6)
        a = math.pi * v
        return x, -w * math.cos(a), .95 + .45 * (2 * u - 1) ** 2 - .85 * math.sin(a) * (1 - .35 * (2 * u - 1) ** 4)
    k.cloth(hull, 'ink_stone_dark', nu_lo=14, nv_lo=8, thick=.16, wobble=.01)
    for x in (-1.7, 0, 1.6):
        k.slab((x, 0, .92), (.42, 1.75, .12), 'ink_wood_dark')
    k.tube([(2.9, .3, 1.3), (3.8, .9, .5), (4.6, 1.6, .06), (5.3, 1.3, .05)], .06, 'ink_rope', segs_lo=5)
    k.tube([(-1.2, -1.3, .1), (-.4, -.6, 1.2), (1.1, .5, 1.6)], [.06, .06, .05], 'ink_wood', segs_lo=5)
    k.stone((-2.7, -1.2, .25), (1.4, 1.1, .8), 'ink_stone_dark', cuts=6, seed=4)


def stele(k, turn=5):
    k.begin('body')
    k.slab((0, 0, .2), (1.7, 1.05, .4), 'ink_temple_stone', bevel=.03)
    k.slab((0, 0, 1.75), (1.15, .32, 2.8), 'ink_stone_dark', bevel=.04, wobble=.006, turn=tilt(x=turn))
    k.slab((0, -.02, 3.2), (1.4, .46, .34), 'ink_temple_stone', bevel=.05, turn=tilt(x=turn))
    for z in (1.0, 1.45, 1.9, 2.35):
        for x in (-.26, .02, .28):
            k.slab((x, -.17 - (z - 1.6) * .08, z), (.12, .05, .22), 'ink_slate_dark', bevel=.004, detail_only=True)


def stele_bamboo(k):
    stele(k, 9)
    for x, y, lean, h in ((.35, .1, .5, 7.2), (-.75, .35, -.4, 6.2), (.95, -.3, .7, 5.4)):
        k.tube([(x, y, 0), (x + lean * .25, y, h * .35), (x + lean * .6, y, h * .7), (x + lean, y, h)], [.11, .1, .08, .03], 'ink_bamboo', segs_lo=6)


def bones(k):
    k.begin('body')
    for i in range(6):
        k.tube([(i * .34 - .9, -.62 + .03 * i, .02), (i * .34 - .85, -.5, .72 - .06 * i), (i * .34 - .82, 0, .98 - .08 * i), (i * .34 - .85, .5, .7 - .06 * i)],
               [.035, .05, .055, .04], 'ink_bone', segs_lo=5)
    k.tube([(-1.2, .02, .86), (0, .02, .82), (1.1, 0, .5), (1.9, -.2, .12)], [.1, .09, .07, .04], 'ink_bone', segs_lo=6)
    k.stone((-1.75, -.1, .38), (.85, .6, .6), 'ink_bone', cuts=5, seed=3)
    k.stone((-2.25, -.12, .22), (.62, .34, .3), 'ink_bone', cuts=4, seed=8)
    for x, y, a in ((.8, -1.1, 30), (-.6, 1.2, 110), (1.5, .9, 70)):
        k.rod((x, y, .07), (math.cos(math.radians(a)), math.sin(math.radians(a)), 0), .055, .9, 'ink_bone')


def banner(k):
    k.begin('body')
    k.tube([(0, 0, 0), (.25, 0, 2.3), (.62, 0, 4.6)], [.09, .075, .05], 'ink_wood_dark', segs_lo=6)
    k.rod((1.05, 0, 4.35), (1, 0, .12), .04, 1.5, 'ink_wood_dark')
    def flag(u, v):
        torn = .22 * abs(math.sin(u * 9.0)) + .12 * math.sin(u * 23)
        return .55 + u * 1.25, .16 * math.sin(v * 5 + u * 2), 4.25 + .1 * u - v * (2.5 - torn * 2.6)
    k.cloth(flag, 'ink_cloth_wine', nu_lo=12, nv_lo=6, thick=.03)
    k.stone((0, 0, .16), (.95, .8, .5), 'ink_stone_dark', cuts=6, seed=6)
    for x, y, a in ((-.9, -.7, 20), (1.2, -.5, 140)):
        k.tube([(x, y, .05), (x + math.cos(a) * .8, y + .2, .55), (x + math.cos(a) * 1.5, y + .35, 1.0)], [.03, .03, .025], 'ink_wood', segs_lo=4)


def cart(k):
    k.begin('body')
    bed = tilt(y=13)
    for i in range(5):
        k.slab((0, -.72 + i * .36, .82), (3.0, .33, .1), 'ink_wood_x', turn=bed)
    for y in (-.92, .92):
        k.slab((0, y, 1.05), (3.0, .09, .42), 'ink_wood_x', turn=bed)
    def wheel(center, turn):
        k.lathe([(.62, -.06), (.76, -.06), (.76, .06), (.62, .06)], 'ink_wood_dark', closed=True, segs_lo=14, center=center, turn=turn)
        for i in range(3):
            from mathutils import Matrix
            k.slab(center, (1.3, .09, .07), 'ink_wood', turn=turn @ Matrix.Rotation(i * math.pi / 3, 4, 'Z'))
    wheel((-.5, 1.12, .76), tilt(x=90))
    wheel((1.9, -1.7, .1), tilt(x=4))
    for x, y, z, t in ((-2.3, -.9, .32, 20), (-2.9, .1, .3, -14), (2.5, .5, .34, 35)):
        k.slab((x, y, z), (.75, .65, .6), 'ink_wood_light', turn=turn_z(t))
    k.stone((-1.9, .9, .3), (.95, .75, .65), 'ink_cloth', cuts=3, seed=5)
    k.tube([(-1.4, -.5, .5), (-2.7, -.55, .2), (-3.6, -.5, .08)], .05, 'ink_wood', segs_lo=5)


def cocoon(k):
    k.begin('body')
    for x, y, h, r, lean in ((0, 0, 2.3, .52, .1), (.95, .4, 1.5, .4, -.15), (-.85, .3, 1.2, .36, .2)):
        k.tube([(x, y, 0), (x + lean * .3, y, h * .35), (x + lean, y, h * .75), (x + lean, y, h)], [r * .7, r, r * .8, r * .2], 'ink_silk', segs_lo=9, wobble=.03)
        for i in range(4):
            a = i * TAU / 4 + x
            k.tube([(x + lean, y, h * .8), (x + math.cos(a) * 1.0, y + math.sin(a) * 1.0, h * .3), (x + math.cos(a) * 1.6, y + math.sin(a) * 1.6, 0)],
                   [.03, .025, .05], 'ink_silk', segs_lo=4)


def web(k):
    k.begin('body')
    for s in (-1, 1):
        k.tube([(s * 1.9, 0, 0), (s * 1.75, .05, 1.8), (s * 1.95, 0, 3.6)], [.17, .13, .05], 'ink_bark', segs_lo=6)
    k.begin('silk', direct_tex=str(ART / 'silk_web.png'), alpha=True, mat_name='silk_web', cull=False)
    k.leaf_card((0, 0, 1.95), 3.7, 3.5, (0, 0, 1, 1), 'silk_web', pitch=math.radians(90), arch=.12, droop=0)


def mushroom(k):
    k.begin('body')
    for x, y, h, r in ((0, 0, 1.5, .85), (.85, -.4, .9, .5), (-.75, -.35, .75, .45), (.35, .75, 1.05, .55), (-.6, .55, .5, .3)):
        k.lathe([(r * .26, 0), (r * .18, h * .5), (r * .2, h * .78), (r * .95, h * .72), (r, h * .8), (r * .72, h * 1.0), (0, h * 1.1)], 'ink_cloth_cream',
                segs_lo=10, center=(x, y, 0), cap_bot=False)


def stone_lantern(k):
    k.begin('body')
    k.lathe([(.5, 0), (.5, .16), (.24, .26), (.17, .5), (.17, 1.05), (.4, 1.2), (.42, 1.3)], 'ink_temple_stone', segs_lo=8)
    for x in (-.24, .24):
        for y in (-.24, .24):
            k.slab((x, y, 1.52), (.1, .1, .46), 'ink_temple_stone')
    k.slab((0, 0, 1.52), (.34, .34, .4), 'ink_paper_warm')
    k.lathe([(.66, 1.72), (.6, 1.82), (.22, 2.05), (.1, 2.12), (.13, 2.24), (0, 2.42)], 'ink_temple_stone', segs_lo=6)


def statue(k):
    k.begin('body')
    k.slab((0, 0, .25), (2.2, 2.0, .5), 'ink_temple_stone', bevel=.04)
    k.lathe([(.85, .5), (.72, 1.0), (.55, 1.9), (.6, 2.5), (.5, 2.75)], 'ink_stone_dark', segs_lo=10)
    k.stone((-.02, -.5, 1.9), (.8, .45, .6), 'ink_stone_dark', cuts=5, seed=2)
    k.stone((1.9, -.9, .5), (1.4, .95, .95), 'ink_stone_dark', cuts=6, seed=9, turn=turn_z(25))
    k.stone((2.75, -1.35, .35), (.7, .65, .7), 'ink_stone_dark', cuts=4, seed=14)
    k.tube([(.5, .3, 0), (.75, -.4, 1.1), (.1, -.65, 1.8), (-.55, -.2, 2.5)], [.12, .1, .08, .03], 'ink_black_root', segs_lo=5)


def hut(k):
    """Hunter's lean-to: pole frame, sloping thatch, a bench and firewood."""
    k.begin('body')
    for x in (-1.6, 1.6):
        k.tube([(x, -1.25, 0), (x, -1.2, 2.45)], [.09, .08], 'ink_wood', segs_lo=6)
        k.tube([(x, 1.25, 0), (x, 1.2, 1.35)], [.09, .08], 'ink_wood', segs_lo=6)
    k.cloth(lambda u, v: ((u - .5) * 4.1, -1.75 + v * 3.5, 2.75 - 1.55 * v + .1 * math.sin(u * 9)), 'ink_herb_gold', nu_lo=8, nv_lo=4, thick=.2, detail_ripple=.03)
    k.slab((0, .75, .42), (2.6, .55, .1), 'ink_wood_x')
    for i in range(5):
        k.rod((-1.0 + i * .2, -.3, .1 + .16 * (i % 2)), (0, 1, 0), .09, .9, 'ink_wood_light')
    k.stone((1.0, -2.3, .12), (.9, .9, .3), 'ink_stone_dark', cuts=4, seed=3)


def tent(k):
    k.begin('body')
    for s in (-1, 1):
        k.cloth(lambda u, v: ((u - .5) * 3.6, s * (.05 + 1.45 * v), 2.25 * (1 - v) - .22 * math.sin(u * math.pi) * (1 - v) + .02), 'ink_cloth', nu_lo=6, nv_lo=4, thick=.05)
    for x in (-1.75, 1.75):
        k.tube([(x, -.5, 0), (x, 0, 2.35), (x, .12, 2.7)], [.06, .06, .05], 'ink_wood', segs_lo=5)
    k.stone((2.6, -1.4, .1), (1.0, 1.0, .25), 'ink_slate_dark', cuts=4, seed=5)
    for i in range(3):
        k.rod((2.6, -1.4, .25), (math.cos(i * 2.1), math.sin(i * 2.1), .3), .07, 1.0, 'ink_wood_dark')
    k.lathe([(.2, 0), (.34, .2), (.3, .45), (.2, .52)], 'ink_ceramic', center=(-2.5, -1.0, 0), segs_lo=8)


def waterwheel(k):
    from mathutils import Matrix
    k.begin('body')
    side = tilt(x=90)
    for y in (-.5, .5):
        k.lathe([(1.75, -.06), (1.95, -.06), (1.95, .06), (1.75, .06)], 'ink_wood_dark', closed=True, segs_lo=18, center=(0, y, 2.0), turn=side)
        for i in range(4):
            k.slab((0, y, 2.0), (3.6, .1, .08), 'ink_wood', turn=side @ Matrix.Rotation(i * math.pi / 4, 4, 'Z'))
    for i in range(12):
        a = i * TAU / 12
        k.slab((1.9 * math.cos(a), 0, 2.0 + 1.9 * math.sin(a)), (.42, 1.15, .06), 'ink_wood_light', turn=tilt(y=-math.degrees(a)))
    k.rod((0, 0, 2.0), (0, 1, 0), .13, 2.4, 'ink_wood_dark')
    for y in (-1.05, 1.05):
        for s in (-1, 1):
            k.tube([(s * .95, y, 0), (0, y, 2.15)], [.12, .1], 'ink_wood', segs_lo=6)
    k.slab((2.7, 0, 3.4), (3.2, .5, .12), 'ink_wood_x', turn=tilt(y=5))
    k.tube([(4.1, 0, 0), (4.1, 0, 3.3)], .1, 'ink_wood', segs_lo=6)


def pavilion(k):
    k.begin('body')
    k.slab((0, 0, .2), (5.4, 4.6, .4), 'ink_stone', bevel=.04)
    for x in (-2.1, 2.1):
        for y in (-1.7, 1.7):
            k.rod((x, y, 1.75), (0, 0, 1), .15, 2.8, 'ink_wood')
    for y in (-1.7, 1.7):
        k.slab((0, y, 3.05), (4.7, .2, .24), 'ink_wood_x')
    k.slab((0, 1.7, .95), (4.0, .12, .12), 'ink_wood_x')
    k.slab((-2.1, 0, .95), (.12, 3.2, .12), 'ink_wood_x')
    k.roof((0, 0, 3.2), (6.2, 5.4, 1.7), 'ink_tile', eave_lift=.5, ridge_mat='ink_tile_trim')
    k.lathe([(.55, .4), (.5, .5), (.2, .6), (.2, .95), (.62, 1.05), (.62, 1.15)], 'ink_stone_dark', segs_lo=10)


def log(k):
    k.begin('body')
    k.tube([(-3.2, 0, .5), (-1.2, .12, .55), (1.2, -.1, .5), (3.1, .1, .42)], [.62, .55, .5, .42], 'ink_bark_elder', segs_lo=10, wobble=.03)
    k.tube([(.4, 0, .7), (.9, -.8, 1.3), (1.0, -1.3, 1.9)], [.2, .13, .05], 'ink_bark', segs_lo=6)
    k.tube([(-1.5, .1, .8), (-1.9, .9, 1.2), (-2.4, 1.4, 1.3)], [.18, .12, .05], 'ink_bark', segs_lo=6)
    for i in range(5):
        a = i * TAU / 5
        k.tube([(-3.1, 0, .5), (-3.6, .75 * math.cos(a), .55 + .7 * math.sin(a)), (-3.7, 1.25 * math.cos(a), max(.05, .55 + 1.1 * math.sin(a)))], [.22, .13, .04], 'ink_bark', segs_lo=5)


def shoot(k):
    """Giant bamboo shoot: overlapping sheaths, each with a green tip leaning out."""
    k.begin('body')
    for x, y, h, r in ((0, 0, 4.4, .8), (1.35, -.35, 2.5, .48), (-1.1, -.55, 1.7, .4)):
        rings = 5
        for i in range(rings):
            z, w = h * i / (rings + .6), r * (1 - .16 * i)
            k.lathe([(w, z), (w * 1.04, z + h * .10), (w * .78, z + h * .24), (w * .5, z + h * .30)], 'ink_herb_brown' if i % 2 else 'ink_wood_light', segs_lo=9, center=(x, y, 0))
            a = i * 2.4 + x
            c, s = math.cos(a), math.sin(a)
            k.tube([(x + c * w * .7, y + s * w * .7, z + h * .16), (x + c * w * .95, y + s * w * .95, z + h * .27), (x + c * w * 1.5, y + s * w * 1.5, z + h * .33)],
                   [w * .26, w * .16, .01], 'ink_leaf', segs_lo=4)
        k.lathe([(r * .36, h * .82), (r * .2, h * .95), (0, h * 1.1)], 'ink_leaf', segs_lo=7, center=(x, y, 0))


def go_table(k):
    k.begin('body')
    k.lathe([(.75, 0), (.6, .2), (.55, .55), (1.05, .72), (1.05, .88)], 'ink_stone', segs_lo=12)
    k.slab((0, 0, .92), (1.2, 1.2, .1), 'ink_wood_light')
    for i, (x, y) in enumerate(((-.3, -.2), (.1, .3), (.35, -.1), (-.1, 0), (.2, -.35), (-.35, .3), (0, -.2))):
        k.lathe([(.07, .97), (.06, 1.03), (0, 1.05)], 'ink_obsidian' if i % 2 else 'ink_silk', segs_lo=6, center=(x, y, 0))
    for s in (-1, 1):
        k.lathe([(.38, 0), (.46, .28), (.38, .55)], 'ink_stone_dark', segs_lo=8, center=(s * 1.7, 0, 0))


def shrine(k):
    k.begin('body')
    k.slab((0, 0, .2), (2.4, 2.0, .4), 'ink_stone', bevel=.03)
    k.slab((0, .15, 1.05), (1.5, 1.2, 1.3), 'ink_stone_dark')
    k.slab((0, -.46, 1.0), (.8, .1, .95), 'ink_obsidian')
    k.stone((0, -.42, .85), (.4, .3, .6), 'old_gold', cuts=2, seed=2)
    k.roof((0, .1, 1.7), (2.3, 2.0, .75), 'ink_tile', eave_lift=.22, tile_cols=9, ridge_mat='ink_tile_trim', nu_lo=6, nv_lo=4)
    k.lathe([(.2, .4), (.24, .6), (.2, .7)], 'ink_bronze', segs_lo=8, center=(0, -.8, 0))


def grave(k):
    k.begin('body')
    k.lathe([(1.5, 0), (1.25, .45), (.75, .85), (0, 1.0)], 'ink_herb_brown', segs_lo=11, wobble=.03)
    for i in range(7):
        a = i * TAU / 7
        k.stone((1.5 * math.cos(a), 1.5 * math.sin(a), .18), (.6, .5, .45), 'ink_stone_dark', cuts=5, seed=i + 2)
    k.slab((0, -1.55, .7), (.62, .12, 1.4), 'ink_wood_dark', turn=tilt(x=6, y=-5))
    k.tube([(.9, -.9, 0), (1.0, -1.0, 1.9)], .045, 'ink_wood', segs_lo=4)
    k.cloth(lambda u, v: (.98 + .8 * u, -1.0 + .1 * math.sin(u * 6), 1.9 - .5 * v - .1 * u), 'ink_silk', nu_lo=6, nv_lo=3, thick=.02)


def sword(k):
    k.begin('body')
    k.crag((0, 0, 0), (1.9, 1.5, .95), 'ink_cliff', sides=7, tiers=2, seed=8, wobble=.02)
    lean = tilt(y=14)
    k.slab((.32, 0, 1.75), (.24, .06, 2.0), 'ink_silk', turn=lean)
    k.slab((.57, 0, 2.75), (.7, .14, .12), 'old_gold', turn=lean)
    k.rod((.68, 0, 3.12), (.25, 0, 1), .055, .65, 'ink_wood_dark')
    k.tube([(.75, 0, 3.4), (1.1, -.1, 3.0), (1.15, -.15, 2.5)], [.04, .05, .02], 'ink_cloth_wine', segs_lo=4)


def bell(k):
    k.begin('body')
    for x in (-1.25, 1.25):
        k.rod((x, 0, 1.6), (0, 0, 1), .14, 3.2, 'ink_wood_dark')
        k.stone((x, 0, .15), (.7, .7, .4), 'ink_temple_stone', cuts=4, seed=4)
    k.slab((0, 0, 3.15), (3.5, .24, .26), 'ink_wood_x')
    k.lathe([(.62, 1.35), (.58, 1.5), (.45, 1.9), (.42, 2.4), (.25, 2.7), (.08, 2.78)], 'ink_bronze', segs_lo=12)
    k.rod((0, 0, 2.95), (0, 0, 1), .05, .4, 'ink_bronze')


def censer(k):
    k.begin('body')
    lean = tilt(y=62, z=20)
    k.lathe([(.35, -.5), (.8, -.35), (.95, .15), (.75, .55), (.9, .7), (.75, .7), (.6, .5)], 'ink_bronze', segs_lo=12, center=(0, 0, .85), turn=lean)
    for i in range(3):
        a = i * TAU / 3
        k.tube([(-.35, .4 * math.cos(a), .75 + .4 * math.sin(a)), (-.9, .62 * math.cos(a), .75 + .6 * math.sin(a))], [.14, .08], 'ink_bronze', segs_lo=5)
    k.lathe([(.9, 0), (.6, .16), (0, .24)], 'ink_slate_dark', segs_lo=9, center=(1.6, -.3, 0), wobble=.02)


def steps(k):
    k.begin('body')
    for i in range(5):
        k.slab((.12 * (-1) ** i, 1.5 - i * .75, .12 + .16 * (4 - i)), (3.4 - .25 * (i % 3), .82, .24 + .32 * (4 - i)), 'ink_temple_stone', bevel=.03, turn=turn_z(3 * (-1) ** i))
    k.slab((1.9, -1.6, .2), (1.2, .7, .25), 'ink_temple_stone', turn=tilt(y=12, z=28))
    k.slab((-1.9, 1.2, .7), (.55, .55, 1.4), 'ink_temple_stone', bevel=.03)
    k.stone((-1.95, -1.1, .3), (.8, .7, .6), 'ink_temple_stone', cuts=5, seed=3)


def scarecrow(k):
    k.begin('body')
    k.tube([(0, 0, 0), (.06, 0, 2.1)], [.07, .06], 'ink_wood', segs_lo=5)
    k.rod((.05, 0, 1.55), (1, 0, .08), .05, 1.9, 'ink_wood')
    k.lathe([(.42, .75), (.34, 1.2), (.24, 1.65)], 'ink_cloth_indigo', segs_lo=8)
    for s in (-1, 1):
        k.cloth(lambda u, v: (.05 + s * (.15 + .7 * u), .02, 1.68 - .45 * v), 'ink_cloth_indigo', nu_lo=3, nv_lo=2, thick=.14)
    k.stone((.06, 0, 1.95), (.42, .4, .45), 'ink_cloth_cream', cuts=1, seed=2, flat_bottom=False)
    k.lathe([(.62, 2.0), (.3, 2.2), (0, 2.45)], 'ink_herb_gold', segs_lo=9)


def rope_stone(k):
    k.begin('body')
    k.crag((0, 0, 0), (1.5, 1.3, 2.1), 'ink_cliff', sides=7, tiers=3, seed=12, wobble=.02)
    for z in (.85, 1.0, 1.15):
        k.lathe([(.56, z - .06), (.66, z), (.56, z + .06)], 'ink_rope', segs_lo=10, closed=True)
    k.tube([(.6, 0, 1.0), (1.3, -.5, .3), (2.2, -.7, .05), (3.0, -.3, .05)], .06, 'ink_rope', segs_lo=5)


def lotus(k):
    k.begin('body')
    for i in range(9):
        a, r = i * 2.4, .35 + .3 * i
        s = .55 + .22 * ((i * 5) % 4) / 3
        k.lathe([(.05, .08), (s * .6, .07), (s, .13), (s * .6, .1), (0, .1)], 'ink_leaf', segs_lo=10, center=(r * math.cos(a), r * .7 * math.sin(a), .02 * (i % 3)), cap_bot=False)
    for x, y in ((.4, .3), (-1.4, -.6)):
        for j in range(7):
            b = j * TAU / 7
            k.tube([(x, y, .25), (x + .2 * math.cos(b), y + .2 * math.sin(b), .42), (x + .24 * math.cos(b), y + .24 * math.sin(b), .66)], [.05, .11, .02], 'ink_fur_white', segs_lo=4)


def mound(k):
    k.begin('body')
    for x, y, h, r in ((0, 0, 2.5, .85), (.85, -.3, 1.6, .55), (-.8, .2, 1.3, .55), (.1, -.8, .9, .45)):
        k.lathe([(r, 0), (r * .85, h * .3), (r * .55, h * .65), (r * .3, h * .92), (0, h)], 'ink_herb_brown', segs_lo=9, center=(x, y, 0), wobble=.05)


def paddy(k):
    """Terraced rice bed: low earth banks around still water with rows of seedlings."""
    k.begin('body')
    for x, y, w, d in ((0, 2.4, 7.4, .5), (0, -2.4, 7.4, .5), (-3.6, 0, .5, 5.0), (3.6, 0, .5, 5.0)):
        k.slab((x, y, .14), (w, d, .3), 'ink_herb_brown', bevel=.08, wobble=.02)
    k.slab((0, 0, .06), (6.8, 4.4, .06), 'ink_celadon', bevel=0)
    for i in range(9):
        for j in range(5):
            x, y = -3.0 + i * .75, -1.8 + j * .9
            for a in (0, 2.1, 4.2):
                k.tube([(x, y, .05), (x + .1 * math.cos(a), y + .1 * math.sin(a), .32), (x + .24 * math.cos(a), y + .24 * math.sin(a), .5)], [.03, .03, .008], 'ink_leaf', segs_lo=3, segs_hi=6)


def bamboo_fallen(k):
    k.begin('body')
    for y, a, l in ((0, 6, 6.5), (.35, -8, 5.8), (-.4, 14, 5.0), (.1, 24, 4.2)):
        t = math.radians(a)
        k.tube([(-l / 2 * math.cos(t), y - l / 2 * math.sin(t), .12), (0, y, .3), (l / 2 * math.cos(t), y + l / 2 * math.sin(t), .14)], [.12, .11, .06], 'ink_bamboo', segs_lo=6)
    for x in (-.9, .2, 1.1):
        k.lathe([(.13, 0), (.12, .55), (.06, .8)], 'ink_bamboo', segs_lo=6, center=(x, 1.2 + .2 * x, 0))


def bamboo_hut(k):
    k.begin('body')
    for x in (-1.3, 1.3):
        for y in (-1.1, 1.1):
            k.rod((x, y, 2.0), (0, 0, 1), .1, 4.0, 'ink_bamboo')
    for i in range(7):
        k.rod((-1.35 + i * .45, 0, 1.75), (0, 1, 0), .1, 2.7, 'ink_bamboo')
    k.rod((0, -1.25, 2.4), (1, 0, 0), .06, 2.9, 'ink_bamboo')
    k.roof((0, 0, 3.7), (3.9, 3.4, 1.3), 'ink_herb_gold', eave_lift=.1, tile_cols=11, nu_lo=6, nv_lo=4)
    for i in range(5):
        k.rod((-.35, -1.75 + i * .1, .3 + i * .33), (1, 0, 0), .045, .8, 'ink_wood')
    for x in (-.75, .05):
        k.tube([(x, -1.8, 0), (x, -1.25, 1.85)], .05, 'ink_wood', segs_lo=5)
