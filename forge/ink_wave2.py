"""Wave-2 modular meshes: 2 fringes, 8 back hairs, 2 beards, 3 hair ornaments, 4 3D masks."""
import numpy as np
from shape import SIDES, TAU, pi, sin, cos, exp, vec, grid, mix, smooth, surface, unit, path, tube, clip
from ink_head import skull, hairline
from ink_hair import DARK, LIGHT, HUB, on_skull, sway, leaf, lock, cap, strip, RIBBON, RIBBON_DEEP
from ink_hair_lib import _crown_combed, _bun, _flowing_back, _side_locks
from ink_robe import GOLD, GOLD_DEEP, INK, INK_LIGHT, IVORY

WOOD = '7a5234'
WOOD_DARK = '472d1b'


# --------------------------------------------------------------------------- Wave 2 Fringes (2)

def fringe_mai_cheo_che_mat(obj):
    """Long dramatic diagonal bang sweeping over the left eye."""
    front = lambda q, _: unit(q - np.array([0, 160, -2]))
    sweeps = [
        ([(-2.2, 171.4, 6.2), (0.8, 169.2, 10.2), (4.2, 164.0, 11.2), (6.4, 158.0, 9.8), (6.8, 152.0, 8.2)], 2.8, 1.05, .08),
        ([(-1.0, 171.0, 7.0), (2.2, 168.0, 10.8), (5.4, 162.5, 11.4), (7.6, 156.5, 9.6)], 2.0, .90, -.04),
        ([(-3.4, 171.2, 5.4), (-6.8, 167.8, 7.0), (-8.8, 162.0, 5.8), (-9.4, 155.0, 4.2)], 2.0, .82, -.06),
    ]
    for pts, w, h, tone in sweeps:
        lock(obj, pts, w, h, front, tone=tone, m=30, n=12, w=lambda t: leaf(t, .40, .48, 1.5), ridge=.35)


def fringe_mai_ngan_lom_chom(obj):
    """Short jagged choppy fringe high above the eyebrows."""
    front = lambda q, _: unit(q - np.array([0, 160, -2]))
    for i, x0 in enumerate(np.linspace(-5.8, 5.8, 8)):
        z0 = 10.2 - (x0 / 6.8) ** 2 * 3.4
        y_end = 164.6 + (1.2 if i % 2 else -0.8)
        pts = [(x0 * 0.78, 170.8, z0 - 2.6), (x0 * 0.94, 168.4, z0 - 0.2), (x0, y_end, z0 + 0.3)]
        lock(obj, pts, 1.35, .58, front, tone=.08 * ((i % 3) - 1), m=16, n=8, w=lambda t: leaf(t, .3, .65, 1.7))


# --------------------------------------------------------------------------- Wave 2 Back Hairs (8)

def back_bui_ban_nguyet(obj):
    """Crescent half-moon palace bun with flowing lower veil."""
    cap(obj)
    _crown_combed(obj, (0, 174.0, -4.5))
    _bun(obj, (0, 177.2, -4.6), 7.8, 3.6, 3.4, tone=.06)
    _flowing_back(obj, y_end=132.0, spread=0.85, messy=False)


def back_hai_duoi(obj):
    """Twin long pigtails hanging behind both shoulders."""
    cap(obj)
    _crown_combed(obj, (0, 168.0, -6.5))
    for s in SIDES:
        _bun(obj, (s * 7.2, 169.5, -5.8), 2.4, 2.4, 2.4, tone=.04 * s)
        for j, dx in enumerate((-1.2, 0.0, 1.2)):
            pts = [(s * 7.2 + dx * 0.3, 169.0, -6.4), (s * 10.5 + dx * 0.6, 158.0, -9.2),
                   (s * 12.0 + dx * 0.8, 142.0, -10.4), (s * 11.4 + dx * 0.5, 124.0, -10.0)]
            lock(obj, pts, 2.5, 1.15, (s * .5, .1, -.85), bind=sway, tone=.06 * (j - 1), m=30, n=10,
                 w=lambda t: leaf(t, .45, .45, 1.5))


def back_tet_doi(obj):
    """Twin braided plaits hanging down the back."""
    cap(obj)
    _crown_combed(obj, (0, 164.0, -7.8))
    for s in SIDES:
        chain = path(np.array([
            (s * 5.2, 162.0, -8.8), (s * 7.8, 152.0, -11.0),
            (s * 8.6, 138.0, -11.8), (s * 8.2, 124.0, -11.4)
        ], float), 12)
        for k in range(len(chain) - 1):
            mid = 0.5 * (chain[k] + chain[k + 1])
            r = 1.85 * (1.0 - 0.35 * (k / len(chain)))
            _bun(obj, mid, r, r * 1.1, r * 0.9, tone=.05 * (1 if k % 2 else -1))


def back_bui_gia(obj):
    """Low modest elder woman's nape bun."""
    cap(obj)
    _crown_combed(obj, (0, 157.5, -9.6))
    _bun(obj, (0, 157.5, -10.8), 4.4, 3.6, 3.6, tone=.04)


def back_bac_dai(obj):
    """Long elder sage flowing hair down to lower back."""
    cap(obj)
    _crown_combed(obj, (0, 171.0, -5.5))
    _flowing_back(obj, y_end=108.0, spread=1.15, messy=False, z_back=-10.8)


def back_toc_xoan(obj):
    """Wavy/curly shoulder-length flowing hair."""
    cap(obj)
    _crown_combed(obj, (0, 170.5, -5.0))
    _flowing_back(obj, y_end=134.0, spread=1.25, messy=True, z_back=-10.2)


def back_cat_ngang_vai(obj):
    """Clean shoulder-length bob cut."""
    cap(obj)
    _crown_combed(obj, (0, 171.5, -4.5))
    _flowing_back(obj, y_end=142.0, spread=0.95, messy=False, z_back=-9.6)


def back_bom_ngua(obj):
    """Wild swept-up mane / warrior top-crest."""
    cap(obj)
    _crown_combed(obj, (0, 175.0, -6.0))
    for i, dx in enumerate((-3.2, -1.6, 0.0, 1.6, 3.2)):
        pts = [(dx * 0.5, 173.5, -2.0), (dx * 0.9, 178.5, -6.5), (dx * 1.2, 175.0, -13.5), (dx * 1.4, 164.0, -16.5)]
        lock(obj, pts, 3.2, 1.45, (dx * .15, .6, -.8), bind=sway, tone=.08 * ((i % 2) * 2 - 1),
             m=26, n=12, w=lambda t: leaf(t, .40, .55, 1.5))


# --------------------------------------------------------------------------- Wave 2 Beards (2)

def beard_bac_dai(obj):
    """Very long flowing immortal sage beard down to mid-chest."""
    for s in SIDES:
        pts = [(s * 0.4, 154.6, 10.1), (s * 2.2, 154.1, 9.9), (s * 4.0, 151.5, 9.1), (s * 4.8, 145.0, 8.6)]
        lock(obj, pts, .78, .38, (s * .3, .1, 1.0), tone=.06 * s, m=22, n=10, w=lambda t: leaf(t, .25, .65, 1.4))
    for i, dx in enumerate((-1.4, 0.0, 1.4)):
        pts = [(dx, 151.4, 9.5), (dx * 1.1, 144.0, 9.8), (dx * 0.8, 134.0, 10.0), (dx * 0.3, 121.0, 9.5)]
        lock(obj, pts, 1.55 if dx == 0 else 1.10, .62, (0, 0, 1), tone=.06 * (i - 1), m=30, n=10,
             w=lambda t: leaf(t, .32, .65, 1.35))


def beard_lom_chom(obj):
    """Short scruffy stubble/patchy chin beard."""
    for s in SIDES:
        pts = [(s * 0.5, 154.5, 10.0), (s * 1.8, 154.1, 9.8), (s * 2.7, 153.3, 9.2)]
        lock(obj, pts, .36, .20, (s * .2, .1, 1.0), tone=-.04, m=10, n=8)
    for dx in (-1.2, 0.0, 1.2):
        lock(obj, [(dx, 151.2, 9.5), (dx * 0.9, 149.4, 9.5)], .55, .28, (0, -.1, 1), tone=.0, m=10, n=8)


# --------------------------------------------------------------------------- Wave 2 Hair Ornaments (3)

def orn_hoa_cai(obj):
    """Decorative crimson-gold blossom hairpiece tucked on right temple."""
    c = np.array([7.6, 169.5, 2.2])
    for k in range(5):
        ang = TAU * k / 5.0
        p0 = c + np.array([0.8, 1.8 * sin(ang), 1.8 * cos(ang)])
        tube(obj, [c, p0], 1.15, RIBBON, 'Head', 'ink-cloth', 8)
    tube(obj, [c, c + np.array([1.2, 0, 0])], .85, GOLD, 'Head', 'ink-prop', 8)


def orn_vong_tran(obj):
    """Cultivator forehead headband / gold-accented circlet."""
    u, v = grid(48, 6)
    a = (u - .5) * TAU
    y = 165.4 + 1.8 * v
    p = skull(a, y, gap=0.75)
    surface(obj, p, mix(RIBBON_DEEP, RIBBON, .5 + .3 * v), 'Head', 'ink-cloth', vec(25 + u * 2, v), wrap=True)
    # Center forehead gold plaque
    tube(obj, [np.array([-1.4, 166.3, 10.4]), np.array([1.4, 166.3, 10.4])], .75, GOLD, 'Head', 'ink-prop', 8)


def orn_sung_go(obj):
    """Twin gnarled wooden spirit antlers/horns sprouting from temples."""
    for s in SIDES:
        pts = [(s * 5.2, 170.5, 2.5), (s * 8.2, 176.0, 1.5), (s * 10.5, 182.5, 0.0), (s * 9.8, 188.0, 1.2)]
        tube(obj, pts, .85, WOOD_DARK, 'Head', 'ink-prop', 10)
        pts_b = [(s * 8.2, 176.0, 1.5), (s * 12.2, 179.0, 2.8), (s * 13.8, 183.0, 3.6)]
        tube(obj, pts_b, .52, WOOD, 'Head', 'ink-prop', 8)


# --------------------------------------------------------------------------- Wave 2 3D Masks (4)

def mask_mat_na_go(obj):
    """Full carved wooden spirit mask."""
    u, v = grid(28, 22)
    a = (u - .5) * 1.85
    y = 149.2 + 18.2 * v
    p = skull(a, y, gap=1.05 + 0.35 * sin(pi * v))
    surface(obj, p, mix(WOOD_DARK, WOOD, .45 + .35 * v + .15 * cos(4 * a)), 'Head', 'ink-prop', vec(25 + u, v))


def mask_mat_na_ban(obj):
    """Upper-face half mask covering eyes and nose bridge."""
    u, v = grid(28, 12)
    a = (u - .5) * 1.85
    y = 156.5 + 9.2 * v
    p = skull(a, y, gap=0.95)
    surface(obj, p, mix(INK, GOLD_DEEP, .35 + .35 * v), 'Head', 'ink-prop', vec(25 + u, v))


def mask_non_la(obj):
    """Wide woven bamboo conical hat (nón lá / đấu lạp)."""
    c = np.array([0, 172.0, -0.5])
    u, v = grid(40, 14)
    a = u * TAU
    r = 28.0 * v
    h = 13.5 * (1.0 - v) ** 1.15
    p = c + vec(r * sin(a), h, r * cos(a))
    col = mix('8c7548', 'c9b07a', .45 + .3 * v + .12 * sin(24 * a))
    surface(obj, p, col, 'Head', 'ink-prop', vec(25 + u * 4, v * 2), wrap=True)
    surface(obj, p - np.array([0, 0.35, 0]), '6b5632', 'Head', 'ink-prop', vec(25 + u * 4, v * 2), wrap=True, flip=True)


def mask_man_che(obj):
    """Conical hat with hanging translucent-style silk veil curtain."""
    mask_non_la(obj)
    u, v = grid(40, 14)
    a = u * TAU
    r = 25.5 + 1.5 * (1 - v)
    y = 144.0 + 28.0 * v
    p = vec(r * sin(a), y, r * cos(a) - 0.5)
    surface(obj, p, mix(IVORY, INK_LIGHT, .25 + .25 * (1 - v)), 'Head', 'ink-cloth', vec(25 + u * 3, v), wrap=True)
