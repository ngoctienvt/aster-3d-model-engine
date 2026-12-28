"""Wave-1 modular beards, hair ornaments, and 3D facewear masks."""
import numpy as np
from shape import SIDES, TAU, pi, sin, cos, exp, vec, grid, mix, smooth, surface, unit, path, tube, clip
from ink_head import skull, hairline
from ink_hair import DARK, LIGHT, HUB, on_skull, leaf, lock, strip, RIBBON, RIBBON_DEEP
from ink_robe import GOLD, GOLD_DEEP, INK, INK_LIGHT, IVORY

JADE = '44a088'
JADE_DEEP = '236355'
BONE = 'e6dec8'
BONE_DEEP = 'a89d86'


# --------------------------------------------------------------------------- Beards (ink-beard-*)

def beard_ria_mong(obj):
    """Thin martial-arts drooping mustache hugging upper lip + small chin wisp."""
    for s in SIDES:
        pts = [(s * 0.3, 154.6, 9.75), (s * 1.5, 154.3, 9.55), (s * 2.7, 153.2, 8.75), (s * 3.3, 151.5, 8.0)]
        lock(obj, pts, .40, .24, (s * .2, .1, 1.0), tone=.04 * s, m=16, n=8, w=lambda t: leaf(t, .25, .65, 1.7))
    lock(obj, [(0, 151.4, 9.25), (0, 149.8, 9.35), (0, 147.8, 9.0)], .52, .28, (0, 0, 1), tone=-.04, m=14, n=8,
         w=lambda t: leaf(t, .3, .7, 1.6))


def beard_ba_chom_dai(obj):
    """Classic Daoist three-tuft long flowing beard hugging upper lip and jaw."""
    for s in SIDES:
        pts = [(s * 0.3, 154.6, 9.75), (s * 1.8, 154.1, 9.50), (s * 3.2, 152.0, 8.65),
               (s * 3.8, 147.5, 8.20), (s * 4.0, 142.0, 7.90)]
        lock(obj, pts, .66, .34, (s * .3, .1, 1.0), tone=.06 * s, m=24, n=10, w=lambda t: leaf(t, .25, .65, 1.5))
    # Layered 5-lock central beard down to chest for lush volume
    for i, (dx, y_end, w_lock, dz) in enumerate([(-1.7, 137.0, .82, -.25), (-0.85, 132.5, 1.05, .0),
                                                 (0.0, 129.5, 1.30, .20), (0.85, 132.5, 1.05, .0),
                                                 (1.7, 137.0, .82, -.25)]):
        pts = [(dx, 151.3, 9.25 + dz), (dx * 1.05, 146.5, 9.45 + dz),
               (dx * 0.85, (146.5 + y_end) * 0.5, 9.55 + dz), (dx * 0.35, y_end, 9.25 + dz)]
        lock(obj, pts, w_lock, .52, (0, 0, 1), tone=.05 * ((i % 3) - 1), m=26, n=10,
             w=lambda t: leaf(t, .30, .65, 1.4))


def beard_quai_non(obj):
    """Full rugged jawline beard and thick mustache."""
    for s in SIDES:
        # Mustache
        pts_m = [(s * 0.3, 154.7, 10.1), (s * 1.9, 154.4, 9.9), (s * 3.3, 153.2, 9.1), (s * 3.8, 151.8, 8.3)]
        lock(obj, pts_m, .65, .36, (s * .2, .1, 1.0), tone=.04 * s, m=16, n=8, w=lambda t: leaf(t, .35, .75, 1.6))
        # Jawline beard sweep from ear to chin
        pts_j = [(s * 7.2, 158.0, 2.2), (s * 6.5, 154.2, 4.8), (s * 4.8, 151.2, 7.6), (s * 2.2, 149.4, 9.3), (s * 0.3, 148.6, 9.7)]
        lock(obj, pts_j, 1.65, .78, (s * .6, -.3, .7), tone=-.05, m=24, n=10, w=lambda t: 0.65 + 0.35 * smooth(t / .3))
    lock(obj, [(0, 151.4, 9.6), (0, 149.0, 9.8), (0, 146.2, 9.3)], 2.1, .85, (0, -.2, 1), tone=.02, m=16, n=10,
         w=lambda t: leaf(t, .35, .8, 1.6))


def beard_de(obj):
    """Neat goatee and mustache."""
    for s in SIDES:
        pts = [(s * 0.3, 154.6, 10.1), (s * 1.6, 154.3, 9.9), (s * 2.6, 153.4, 9.3)]
        lock(obj, pts, .48, .28, (s * .2, .1, 1.0), tone=.04, m=12, n=8, w=lambda t: leaf(t, .3, .7, 1.6))
    lock(obj, [(0, 151.6, 9.6), (0, 149.2, 9.7), (0, 146.5, 9.2)], 1.25, .52, (0, -.1, 1), tone=.0, m=16, n=10,
         w=lambda t: leaf(t, .3, .75, 1.5))


# --------------------------------------------------------------------------- Hair Ornaments (ink-orn-*)

def orn_quan_vang(obj):
    """Gold Daoist hair crown (guan) with horizontal pin."""
    c = np.array([0, 175.8, -3.4])
    u, v = grid(36, 12)
    a = u * TAU
    r = 3.55 + 0.45 * v + 0.25 * cos(a) * v
    h = 4.6 * v + 1.2 * smooth(cos(a) * .5 + .5) * v
    p = c + vec(r * sin(a), h - 1.0, r * cos(a))
    col = mix(GOLD_DEEP, GOLD, .4 + .45 * smooth(v) + .15 * cos(3 * a))
    surface(obj, p, col, 'Head', 'ink-prop', vec(10.0 + u * 0.3, v * 0.4), wrap=True)
    # Horizontal gold hairpin through crown
    tube(obj, [c + np.array([-6.8, 1.4, 0]), c + np.array([6.8, 1.4, 0])], .32, GOLD, 'Head', 'ink-prop', 10)
    for s in SIDES:
        tube(obj, [c + np.array([s * 6.5, 1.4, 0]), c + np.array([s * 7.4, 1.4, 0])], .68, GOLD_DEEP, 'Head', 'ink-prop', 10)


def orn_tram_ngoc(obj):
    """Jade hairpin piercing a high bun with dangling silk tassel."""
    p0 = np.array([-7.5, 176.2, -5.0])
    p1 = np.array([7.5, 179.4, -4.6])
    tube(obj, [p0, p1], .30, JADE, 'Head', 'ink-prop', 10)
    # Ornate jade flower head at right end
    tube(obj, [p1 - np.array([0.8, 0.2, 0]), p1 + np.array([0.8, 0.2, 0])], .95, JADE_DEEP, 'Head', 'ink-prop', 12)
    # Gold collar + dangling silk ribbon
    strip(obj, [p1, p1 + np.array([0.8, -5.5, -0.5]), p1 + np.array([1.2, -12.0, -1.0])],
          .55, (0, 0, 1), 'Head', RIBBON, RIBBON_DEEP, m=18, n=6, thick=.10)


def orn_tram_xuong(obj):
    """Carved bone hairpin spanning grand high bun with sculpted bone finials."""
    p0 = np.array([-10.2, 177.2, -4.8])
    p1 = np.array([10.2, 181.8, -4.2])
    tube(obj, [p0, p1], .42, BONE, 'Head', 'ink-prop', 10)
    tube(obj, [p1 - np.array([1.2, 0.3, 0]), p1 + np.array([1.4, 0.3, 0])], 1.35, BONE_DEEP, 'Head', 'ink-prop', 12)
    tube(obj, [p0 - np.array([0.8, 0.2, 0]), p0 + np.array([0.8, 0.2, 0])], .88, BONE_DEEP, 'Head', 'ink-prop', 10)


def orn_khan_dau(obj):
    """Cloth headscarf / kerchief tied around forehead & nape."""
    u, v = grid(48, 10)
    a = (u - .5) * TAU
    y_band = hairline(a) - 0.2 + 3.2 * v
    p = skull(a, y_band, gap=0.95)
    col = mix(IVORY, INK_LIGHT, 0.35 + 0.15 * sin(4 * a))
    surface(obj, p, col, 'Head', 'ink-cloth', vec(25 + u * 2, v * 0.4), wrap=True)
    # Two short knotted tails at the nape
    for s in SIDES:
        pts = [(s * 1.2, 154.0, -9.2), (s * 3.0, 149.0, -10.8), (s * 4.4, 143.0, -11.4)]
        strip(obj, pts, 1.35, (0, 0, -1), 'Head', IVORY, INK_LIGHT, m=16, n=6, thick=.12)


# --------------------------------------------------------------------------- 3D Facewear Masks (ink-mask-*)

def mask_bit_mat(obj):
    """Single-eye eyepatch (left eye) with diagonal ink strap."""
    # Patch over left eye (x ~ +3.6, y ~ 160.3, z ~ 10.4)
    u, v = grid(20, 12)
    a = u * TAU
    r = v
    px = 3.55 + 2.35 * r * cos(a)
    py = 160.3 + 1.75 * r * sin(a)
    pz = 10.35 + 0.55 * (1 - r * r) - 0.18 * (px - 3.55) ** 2 * 0.15
    surface(obj, vec(px, py, pz), INK, 'Head', 'ink-cloth', vec(25 + u, v), wrap=True)
    # Strap wrapping around skull
    ts = np.linspace(0, 1, 36)
    ang = np.interp(ts, [0, 1], [0.35, 0.35 - TAU])
    yy = 160.3 + 2.4 * sin(ang)
    pts = on_skull(unit(skull(ang, yy) - HUB), 0.45)
    tube(obj, pts, .24, INK_LIGHT, 'Head', 'ink-cloth', 6)


def mask_khan_che(obj):
    """Half-face cloth veil / bandit mask covering nose bridge down to chin."""
    u, v = grid(36, 16)
    a = (u - 0.5) * 2.55   # wraps from left ear around front to right ear
    y_top = 158.2 - 1.2 * (a ** 2) * 0.25
    y_bot = 148.2 + 2.5 * (a ** 2) * 0.35
    y = y_bot + (y_top - y_bot) * v
    p = skull(a, y, gap=0.65 + 0.35 * smooth(1 - v))
    col = mix(INK, INK_LIGHT, 0.3 + 0.25 * v)
    surface(obj, p, col, 'Head', 'ink-cloth', vec(25 + u * 2, v * 0.6), wrap=False)
