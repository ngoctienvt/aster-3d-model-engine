"""Wave-1 & Stage-G ink-wash weapons and props (ink-prop + ink-cloth materials)."""
import numpy as np
from shape import SIDES, TAU, pi, sin, cos, exp, clip, vec, grid, mix, smooth, surface, unit, path, tube
from rig import CORE, NAMES
from ink_hair import strip, RIBBON, RIBBON_DEEP
from ink_robe import GOLD, GOLD_DEEP, INK, INK_LIGHT, IVORY
from ink_props import sweep, tassel, BRONZE, BRONZE_DARK
from ink_robe import on_body

# Right hand grip origin in bind space (matches `jian` in ink_props.py)
HAND_O = np.array([-27.3, 86.2, 6.2])
HAND_AXIS = unit(np.array([-.16, -.12, .98]))
HAND_SIDE = unit(np.cross(HAND_AXIS, [0, 1., 0]))
WOOD = '7a5234'
WOOD_DARK = '472d1b'
STEEL = 'aeb4bc'
STEEL_DARK = '58606a'
BAMBOO = 'a8915c'
BAMBOO_DARK = '6e5a30'


def prop_wooden_sword(obj):
    """Training wooden sword (kiếm gỗ) in right hand."""
    o, ax, sd = HAND_O, HAND_AXIS, HAND_SIDE
    sweep(obj, o, ax, sd, [(-14, .95, .75), (0, 1.05, .8), (2, 3.6, .9), (4, 1.8, .7), (58, 1.4, .5), (72, .2, .15)],
          lambda d, a: mix(WOOD_DARK, WOOD, .45 + .4 * abs(cos(a))), 'WristR', m=36, n=14, power=2.6)


def prop_dao(obj):
    """Heavy curved martial broadsword (đao) in right hand."""
    o, ax, sd = HAND_O, HAND_AXIS, HAND_SIDE
    up = unit(np.cross(sd, ax))
    # Grip + disc guard
    sweep(obj, o, ax, sd, [(-16, 1.1, .85), (0, 1.2, .9), (1.5, 4.4, 4.4), (3.0, 1.8, 1.0)],
          GOLD_DEEP, 'WristR', n=18)
    # Curved broad blade
    t = np.linspace(0, 1, 28)
    pts = [o + ax * (3.0 + 74.0 * u) + up * (6.5 * (u ** 2.2)) for u in t]
    for sgn in (1, -1):
        p = np.zeros((len(t), 5, 3))
        for i, u in enumerate(t):
            w = 3.2 + 3.6 * smooth(u / 0.7) * (1 - 0.8 * smooth((u - 0.85) / 0.15))
            th = 0.55 * (1 - 0.5 * u)
            ys = np.array([-w * 0.45, -w * 0.15, w * 0.2, w * 0.55, w * 0.85])
            zs = np.array([0.0, th * 0.8, th, th * 0.6, 0.0]) * sgn
            p[i] = pts[i] + up * ys[:, None] + sd * zs[:, None]
        c = mix(STEEL_DARK, STEEL, np.broadcast_to(np.linspace(0.25, 0.9, 5)[None, :], p.shape[:2]))
        surface(obj, p, c, 'WristR', 'ink-prop', np.full((*p.shape[:2], 2), 25.0), flip=sgn < 0)


def prop_spear(obj):
    """Long martial spear (thương) held upright-angled with crimson tassel."""
    o = HAND_O
    ax = unit(np.array([0.05, 0.95, 0.30]))
    sd = unit(np.cross(ax, [1.0, 0.0, 0.0]))
    sweep(obj, o, ax, sd, [(-76, 1.15, 1.15), (72, 1.15, 1.15)],
          lambda d, a: mix(WOOD_DARK, WOOD, .45 + .35 * cos(2 * a)), 'WristR', n=14)
    sweep(obj, o, ax, sd, [(71, 1.4, 1.4), (75, 1.7, 1.7), (78, 2.8, .9), (92, 1.9, .6), (105, .15, .1)],
          lambda d, a: mix(STEEL_DARK, STEEL, .5 + .45 * abs(cos(a))), 'WristR', m=22, n=14, power=2.4)
    tassel(obj, o + ax * 73.0, 14.0, 'a82024', '631014', 'WristR', r=1.4)


def prop_staff(obj):
    """Daoist / elder wooden staff (trượng) held vertically like a walking staff."""
    o = HAND_O
    ax = unit(np.array([-0.03, 0.992, 0.12]))
    sd = unit(np.cross(ax, [1.0, 0.0, 0.0]))
    sweep(obj, o, ax, sd, [(-73, 1.35, 1.35), (0, 1.45, 1.45), (76, 1.55, 1.55), (86, 2.5, 2.5), (94, 1.1, 1.1)],
          lambda d, a: mix(WOOD_DARK, WOOD, .45 + .35 * sin(3 * a + d * 0.2)), 'WristR', m=30, n=14)


def prop_fan(obj):
    """Scholar folding ink-wash fan (quạt) in right hand."""
    o, ax, sd = HAND_O, HAND_AXIS, HAND_SIDE
    up = unit(np.cross(sd, ax))
    u, v = grid(24, 10)
    ang = (u - .5) * 1.95
    r = 4.0 + 24.0 * v
    pleat = 0.45 * sin(u * 14 * pi) * v
    p = o + ax * (r * cos(ang))[..., None] + up * (r * sin(ang))[..., None] + sd * pleat[..., None]
    col = mix(IVORY, INK_LIGHT, smooth(1 - v) * 0.35 + 0.2 * smooth(np.abs(ang)))
    surface(obj, p, col, 'WristR', 'ink-cloth', vec(25 + u * 2, v))
    surface(obj, p, col, 'WristR', 'ink-cloth', vec(25 + u * 2, v), flip=True)
    # Outer dark ribs
    for end_ang in (-0.98, 0.98):
        tube(obj, [o, o + ax * 28.0 * cos(end_ang) + up * 28.0 * sin(end_ang)], .45, INK, 'WristR', 'ink-prop', 8)


def prop_umbrella(obj):
    """Oiled-paper umbrella (ô) held high above right shoulder so canopy clears head and bun completely."""
    o = HAND_O
    ax = unit(np.array([-0.14, 0.97, -0.18]))
    sd = unit(np.cross(ax, [0, 0, 1.0]))
    up = unit(np.cross(sd, ax))
    # Tall bamboo handle extending cleanly above head height (y ~ 183 cm, within verify.py 1.9m bound)
    sweep(obj, o, ax, sd, [(-14, .85, .85), (96, .85, .85)], BAMBOO_DARK, 'WristR', n=12)
    # Canopy dome resting cleanly above head & high bun
    tip = o + ax * 100.0
    u, v = grid(36, 14)
    a = u * TAU
    r = 36.0 * v
    drop = -11.0 * (v ** 1.35)
    p = tip + ax * drop[..., None] + sd * (r * cos(a))[..., None] + up * (r * sin(a))[..., None]
    col = mix(INK, RIBBON, 0.35 + 0.35 * v + 0.1 * sin(16 * a))
    surface(obj, p, col, 'WristR', 'ink-cloth', vec(25 + u * 3, v), wrap=True)
    surface(obj, p, mix(BAMBOO, BAMBOO_DARK, v), 'WristR', 'ink-prop', vec(25 + u * 3, v), wrap=True, flip=True)
    tube(obj, p[-1], .28, GOLD, 'WristR', 'ink-cloth', 6)


def prop_chain(obj):
    """Thorny dark vine/chain wrapped around forearm and trailing from hand (Ta Vo Hoan)."""
    o, ax, sd = HAND_O, HAND_AXIS, HAND_SIDE
    up = unit(np.cross(sd, ax))
    ts = np.linspace(0, 1, 48)
    pts = [o + ax * (-18.0 + 62.0 * t) + sd * (3.5 * cos(t * 22)) + up * (3.5 * sin(t * 22)) for t in ts]
    tube(obj, pts, .65, INK, 'WristR', 'ink-prop', 8)
    # Crimson thorns along chain
    for i in range(4, 44, 5):
        p0 = pts[i]
        d = unit(sd * cos(i) + up * sin(i))
        tube(obj, [p0, p0 + d * 2.8], .32, '8c1c22', 'WristR', 'ink-prop', 6)


def prop_herb_basket(obj):
    """Woven bamboo herb basket (gùi thuốc) strapped on the back."""
    c = np.array([0, 118.0, -21.5])
    u, v = grid(32, 16)
    a = u * TAU
    r = 8.5 + 4.2 * v
    h = 26.0 * v
    p = c + vec(r * sin(a), h - 10.0, r * cos(a) * 0.78)
    col = mix(BAMBOO_DARK, BAMBOO, .45 + .25 * sin(18 * a) * sin(14 * v * pi))
    surface(obj, p, col, CORE, 'ink-prop', vec(25 + u * 3, v * 2), wrap=True)
    surface(obj, p, BAMBOO_DARK, CORE, 'ink-prop', vec(25 + u * 3, v * 2), wrap=True, flip=True)
    # Shoulder straps
    for s in SIDES:
        ys = np.array([139.0, 133.0, 126.0, 118.0, 112.5])
        front = on_body(s * np.array([9.6, 9.4, 9.6, 10.4, 12.0]), ys, 2.3)        # The strap lies on the tunic, never inside it.
        pts = np.vstack([[(s * 7.5, 134.0, -13.5), (s * 10.5, 144.6, -5.0), (s * 10.6, 144.8, 1.5)], front, [(s * 16.5, 110.5, -2.0), (s * 8.0, 110.0, -14.0)]])
        tube(obj, pts, .65, WOOD_DARK, CORE, 'ink-cloth', 6)


def prop_bow(obj):
    """Recurve ink-wash hunting bow (cung) held in right hand."""
    o, ax, sd = HAND_O, HAND_AXIS, HAND_SIDE
    up = unit(np.cross(sd, ax))
    t = np.linspace(-1, 1, 32)
    pts = [o + up * (52.0 * u) - ax * (16.0 * (u ** 2) - 4.0 * (u ** 4)) for u in t]
    tube(obj, pts, 1.05, WOOD_DARK, 'WristR', 'ink-prop', 10)
    # Bowstring
    tube(obj, [pts[0], pts[-1]], .16, IVORY, 'WristR', 'ink-prop', 6)


def prop_beads(obj):
    """Buddhist prayer beads necklace (chuỗi hạt) draped over chest."""
    n = 28
    u, v = grid(10, 8)
    a, ph = u * TAU, (v - .5) * pi
    for k in range(n):
        th = TAU * k / n
        cx = 9.5 * sin(th)
        cy = 135.0 + 10.5 * cos(th) - 6.0 * smooth(cos(th) * .5 + .5)
        cz = 11.8 * cos(th) - 1.5
        if cos(th) < 0:
            cz = -7.5 * abs(cos(th)) - 2.0
            cy = 144.5 + 1.5 * cos(th)
        r = 1.15
        p = np.array([cx, cy, cz]) + vec(r * cos(ph) * cos(a), r * sin(ph), r * cos(ph) * sin(a))
        surface(obj, p, mix(WOOD_DARK, WOOD, .4 + .4 * sin(ph)), CORE, 'ink-prop', np.full((*p.shape[:2], 2), 25.0), wrap=True)
