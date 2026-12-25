"""Treasure chest with a hinged lid. Shapes and proportions only; everything else is shared."""
import math
from mathutils import Matrix

NAME = 'chest'
TEXTURE = 2048
W, D, H, Z0 = .90, .56, .38, .02      # body width, depth, height, lift from the floor
TOP = Z0 + H
RISE, WALL = .24, .028
LID = (D / 2, RISE)
HINGE = {'part': 'lid', 'axis': 0, 'degrees': -105, 'clip': 'Open'}


def body(k):
    k.begin('body')
    if k.hi:
        rows = 4
        h = H / rows
        for i in range(rows):
            z = Z0 + h * (i + .5)
            for s in (-1, 1):
                k.slab((0, s * (D / 2 - .008), z), (W, .016, h - .007), 'wood_x', .006, .003)
                k.slab((s * (W / 2 - .008), 0, z), (.016, D - .034, h - .007), 'wood_y', .006, .003)
                k.slab((0, s * (D / 2 - .022), z), (W - .034, .012, h - .003), 'wood_x', .003, .001)
                k.slab((s * (W / 2 - .022), 0, z), (.012, D - .058, h - .003), 'wood_y', .003, .001)
        for i in range(5):
            step = (D - .03) / 5
            k.slab((0, -D / 2 + .015 + step * (i + .5), Z0 + .014), (W - .03, step - .004, .028), 'wood_x', .003, .001)
    else:
        k.tray((W, D, H), Z0, WALL, 'wood_x')
    # Iron frame. Different heights keep overlapping strips from flickering.
    for s in (-1, 1):
        for x in (-.27, .27):
            k.slab((x, s * (D / 2 + .002), Z0 + H / 2), (.058, .014, H), 'iron', .003)
            for z in (.09, .19, .29):
                k.rivet((x, s * (D / 2 + .009), Z0 + z), (0, s, 0), 'iron')
        for t in (-1, 1):
            k.slab((t * (W / 2 - .024), s * (D / 2 + .003), Z0 + H / 2), (.064, .016, H), 'iron', .003)
            k.slab((t * (W / 2 + .003), s * (D / 2 - .024), Z0 + H / 2), (.016, .062, H), 'iron', .003)
            for z in (.09, .19, .29):
                k.rivet((t * (W / 2 - .026), s * (D / 2 + .011), Z0 + z), (0, s, 0), 'iron')
                k.rivet((t * (W / 2 + .011), s * (D / 2 - .026), Z0 + z), (t, 0, 0), 'iron')
            k.slab((t * (W / 2 - .025), s * (D / 2 - .025), .022), (.092, .092, .044), 'iron', .006)
        for z, tall in ((Z0 + .02, .038), (TOP - .018, .034)):
            k.slab((0, s * (D / 2 + .005), z), (W + .022, .018, tall), 'iron', .003)
            k.slab((s * (W / 2 + .005), 0, z), (.018, D + .022, tall), 'iron', .003)
        for i in range(9):
            x = -.40 + .1 * i
            if s > 0 or abs(x) > .08:
                k.rivet((x, s * (D / 2 + .014), TOP - .018), (0, s, 0), 'iron', .006)
        # Side handle
        x = s * (W / 2 + .004)
        z = Z0 + .245
        k.slab((x, 0, z), (.014, .19, .052), 'iron', .003)
        for y in (-.06, .06):
            k.rod((x + s * .012, y, z), (1, 0, 0), .014, .03, 'brass')
        k.bail((x + s * .017, 0, z), .06, .0085, 'brass')
        k.rod((s * .27, D / 2 + .012, TOP), (1, 0, 0), .015, .10, 'iron')
    y = -D / 2 - .012
    k.slab((0, y, TOP - .068), (.15, .022, .15), 'brass', .005)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.rivet((sx * .06, y - .011, TOP - .068 + sz * .06), (0, -1, 0), 'brass', .0065)
    if k.hi:
        k.rod((0, y - .0112, TOP - .098), (0, 1, 0), .0085, .001, 'void', 0)
        k.slab((0, y - .0112, TOP - .114), (.008, .001, .026), 'void', 0)


def lid(k):
    k.begin('lid', (0, D / 2 + .012, TOP))
    gap = .002
    base = TOP + gap
    if k.hi:
        n = 9
        for i in range(n):
            a, b = math.pi * i / n, math.pi * (i + 1) / n
            k.arch(-W / 2 + .015, W / 2 - .015, LID, .016, base, 'wood_x', a + .013, b - .013, .006, .003)
            k.arch(-W / 2 + .02, W / 2 - .02, (LID[0] - .015, LID[1] - .015), .013, base, 'wood_x', a + .004, b - .004, .002, .001)
        for s in (-1, 1):
            for i in range(3):
                x = sorted((s * W / 2, s * (W / 2 - WALL)))
                k.dome_end(*x, (LID[0] - .001, LID[1] - .001), base, 'wood_y', .004,
                           base + RISE * i / 3 + .0035, base + RISE * (i + 1) / 3 - .0035)
    else:
        k.hood(W / 2, LID, base, WALL, 'wood_x')
    for x, half, lift in ((-.27, .029, .009), (.27, .029, .009), (-W / 2 + .022, .034, .012), (W / 2 - .022, .034, .012)):
        k.arch(x - half, x + half, (LID[0] + lift, LID[1] + lift), .016, base, 'iron')
        for i in range(1, 10):
            a = math.pi * i / 10
            p = (x, -(LID[0] + lift) * math.cos(a), base + (LID[1] + lift) * math.sin(a))
            k.rivet(p, (0, -math.cos(a) / LID[0], math.sin(a) / LID[1]), 'iron')
    for s in (-1, 1):
        k.slab((0, s * (D / 2 + .005), base + .017), (W + .022, .018, .034), 'iron', .003)
        k.slab((s * (W / 2 + .005), 0, base + .017), (.018, D + .022, .034), 'iron', .003)
    y = -D / 2 - .029
    k.slab((0, y + .004, base + .0), (.066, .016, .115), 'brass', .005)
    k.slab((0, y - .005, base + .012), (.032, .012, .032), 'brass', .004, turn=Matrix.Rotation(math.pi / 4, 4, 'Y'))


def build(k):
    body(k)
    lid(k)
