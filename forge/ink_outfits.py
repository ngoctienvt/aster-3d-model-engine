"""Modular ink-wash outfits (Wave 1 + Wave 2): Daoist robe, sect uniform, martial tunic,
villager cloth, monk kasaya, demonic cultist, qipao, merchant, hunter, herbalist, assassin, light armor, noble.

All garments use the canonical `ink-cloth` vertex-color roles (IVORY, INK, RIBBON, GOLD) so
`InkRecipe.recolor_arrays` cleanly applies any of the 8 cloth palettes without rebuilding meshes.
"""
import numpy as np
from shape import SIDES, TAU, pi, sin, cos, exp, clip, vec, grid, mix, smooth, surface, unit, path, tube
from rig import CORE, limb, weights, NAMES
from armour import wrap, ARMS, LEGS
from ink_hair import strip, RIBBON, RIBBON_DEEP
from ink_robe import (
    IVORY, IVORY_SHADE, INK, INK_LIGHT, WASH, HEM, GOLD, GOLD_DEEP, LEATHER,
    fit, on_body, around, plain, hang, gown, piping, trousers, shoulder,
)
from ink_props import plate, BRONZE, BRONZE_DARK

# --------------------------------------------------------------------------- shared helpers

def _tunic(obj, y_bot=105.0, y_top=144.2, gap=1.15, c0=IVORY_SHADE, c1=IVORY, collar=True, trim=True, neck_dip=5.0, covered=None):
    u, v = grid(56, 30)
    a = (u - .5) * TAU
    top = y_top - neck_dip * exp(-(np.arctan2(sin(a), cos(a)) / .55) ** 2)
    p = fit(a, y_bot + (top - y_bot) * v, gap)
    surface(obj, p, mix(c0, c1, .55 + .35 * v + .1 * cos(a)), CORE, 'ink-cloth', plain(p), wrap=True)
    if collar:
        for s in (-1, 1):
            xs = np.array([4.8, 2.5, -.3, -3.5, -7.0, -9.8])
            ys = np.array([141.6, 139.6, 135.5, 128.0, 118.5, max(y_bot + 2.0, 108.5)])
            lift = np.full(len(xs), gap + (.35 if s > 0 else 0.1))
            if covered:                                    # Under an outer layer the lapel sinks into the tunic.
                xs, ys = np.interp(np.linspace(0, 5, 16), range(6), xs), np.interp(np.linspace(0, 5, 16), range(6), ys)
                lift = np.where((ys > covered[0]) & (ys < covered[1]), -1.1, lift[0])
            front = on_body(s * xs, ys, lift)
            neck = np.array([[0, 147.2, -5.8], [s * 3.5, 147.0, -4.4], [s * 5.2, 145.8, -1.0], [s * 5.8, 143.4, 3.1]])
            pts = np.vstack([neck, front])
            out = lambda q, t: unit(around(q) * .85 + np.array([0, .2, 0]))
            strip(obj, pts, 1.85, out, CORE, c1, c0, m=40, n=6, thick=.26, cut=0, bulge=.15)
            if trim:
                piping(obj, pts, 1.85, out, CORE, 40, .15, above=max(132.0 if s < 0 else 118.0, covered[1] if covered else 0))


def _sleeves(obj, y_low=92.0, flare=1.0, droop=12.0, c0=IVORY_SHADE, c1=IVORY, cuff_gold=True, rolled=False, bracer=False, bracer_ink=INK, cuff_band=None):
    for s in SIDES:
        bind = limb(s)
        u, v = grid(44, 28)
        a = (u - .5) * TAU
        out = .5 + .5 * cos(a - s * 2.15)
        low = y_low - droop * (out ** 1.25)
        y = low + (141.8 - low) * v
        t = smooth((128 - y) / max(128 - y_low, 12.0))
        pad = .75 + t * (flare * 4.8 + .4 * sin(3 * a))
        if bracer:
            pad = np.where(y < 106.0, .65 + .35 * smooth((106.0 - y) / 14.0), pad * 0.65)
        p = wrap(ARMS, s, a, clip(y, 84.0, 141.8), pad)
        p[..., 1] = y
        p[..., 0] += s * t * (1.8 * flare + 1.0 * out * flare)
        p[..., 2] -= t * 1.6 * out * flare
        rise = y - low
        c = mix(c0, c1, .55 + .35 * v)
        if cuff_band is not None:
            c = mix(c, cuff_band, 1 - smooth((rise - 3.5) / .6))
        if bracer:
            c = mix(c, bracer_ink, smooth((105.0 - y) / 3.0))
        uv = vec(u * 2., 1.03 - rise / 22.) if (cuff_gold and not rolled) else plain(p)
        surface(obj, p, c, bind, 'ink-cloth', uv, wrap=True)
        if cuff_gold:
            tube(obj, p[0], .28, GOLD, bind, 'ink-cloth', 6, front=(0, 1, 0))
        if rolled:
            tube(obj, p[0], .85, c0, bind, 'ink-cloth', 8, front=(0, 1, 0))
        # Inner dark lining inside cuff (matches Luc Thanh Ha ink_robe.py so cuffs never look paper-thin)
        rows = 9
        centre = p[:rows].mean(axis=1, keepdims=True)
        inner = centre + (p[:rows] - centre) * .92
        inner[0] = p[0]
        surface(obj, inner, mix(HEM, WASH, .25 + .2 * v[:rows]), bind, 'ink-cloth', plain(inner), wrap=True, flip=True)
        # Close shoulder cap
        b = np.linspace(0, 1, 5)[:, None, None]
        close = p[-1][None] * (1 - b) + np.array([s * 15.2, 142.6, .1]) * b
        surface(obj, close, c1, bind, 'ink-cloth', plain(close), wrap=True)


def _pants(obj, pad_hip=1.1, pad_ankle=0.55, c0=INK, c1=INK_LIGHT, wrap_shin=False):
    # Smooth fitted trouser seat following body anatomy cleanly (no boxy apron flap)
    u, v = grid(44, 16)
    a = (u - .5) * TAU
    y = 85.0 + 23.0 * v
    taper = 0.55 + 0.65 * smooth((y - 87.0) / 14.0)
    p = fit(a, y, taper)
    surface(obj, p, mix(c0, c1, .42 + .22 * v + .08 * cos(2 * a)), hang, 'ink-cloth', plain(p), wrap=True)
    for s in SIDES:
        u, v = grid(36, 30)
        a = (u - .5) * TAU
        y = 22.0 + 75.0 * v
        pad = pad_ankle + (pad_hip - pad_ankle) * smooth((y - 42.0) / 35.0)
        if wrap_shin:
            pad = np.where(y < 46.0, 0.35 + 0.15 * sin(y * 1.4), pad)
        p = wrap(LEGS, s, a, y, pad)
        c = mix(c0, c1, clip(.4 + .3 * cos(2 * a) + .2 * v, 0, 1))
        if wrap_shin:
            c = mix(c, IVORY_SHADE, smooth((46.0 - y) / 2.5) * 0.6)
        surface(obj, p, c, limb(s, True), 'ink-cloth', plain(p), wrap=True)


def _sash(obj, y_mid=105.0, half_h=3.6, c0=RIBBON_DEEP, c1=RIBBON, gold_trim=True, tails=True, buckle=True):
    u, v = grid(56, 12)
    a = (u - .5) * TAU
    y = (y_mid - half_h) + 2.0 * half_h * v
    p = fit(a, y, 2.65)
    surface(obj, p, mix(c0, c1, .5 + .35 * sin(pi * v)), CORE, 'ink-cloth', plain(p), wrap=True)
    if gold_trim:
        for row in (0, -1):
            tube(obj, p[row], .22, GOLD, CORE, 'ink-cloth', 6)
    if buckle:
        front_c = on_body(0.0, y_mid, 3.15)
        plate(obj, 4, front_c, [1, 0, 0], [0, 1, 0], 5.2, 4.4, 0.75, CORE)
    if tails:
        for s, y_end in ((1, 46.0), (-1, 54.0)):
            pts = [(s * 2.2, y_mid - 1.5, 13.5), (s * 4.5, y_mid - 16.0, 15.8),
                   (s * 6.0, (y_mid - 16.0 + y_end) * 0.5, 17.5), (s * 7.2, y_end, 19.0)]
            strip(obj, pts, 3.0, (s * .2, 0, 1.), hang, c1, c0, m=28, n=6, thick=.18, cut=1.8 * s,
                  hem=22.0 if gold_trim else None)


def _long_skirt(obj, y_low=17.5, flare=1.05, c0=IVORY_SHADE, c1=IVORY, slit=False, jagged=False, gold_hem=True):
    trousers(obj)
    u, v = grid(96, 32)
    a = (u - .5) * TAU
    low = y_low + 1.0 * cos(a)
    if jagged:
        low = y_low + 10.0 * np.abs(sin(3.5 * a)) + 4.0 * sin(7 * a)
    elif slit:
        # High side slits on both sides
        low = y_low + 36.0 * exp(-((np.abs(a) - pi / 2) / 0.22) ** 2)
    y = low + (109.0 - low) * v
    p = gown(a, y, gap=0.1, flare=flare, sway=0.85)
    rise = y - low
    c = mix(c0, c1, clip(.52 + .42 * v + .14 * sin(8 * a), 0, 1))
    uv = vec(u * 5., 1.03 - rise / 23.) if gold_hem else plain(p)
    surface(obj, p, c, hang, 'ink-cloth', uv, wrap=True)
    if gold_hem and not jagged:
        tube(obj, p[0], .28, GOLD, hang, 'ink-cloth', 6, front=(0, 1, 0))


# --------------------------------------------------------------------------- 1. dao-bao (Daoist wide-sleeve robe)

def top_dao_bao(obj):
    _tunic(obj, y_bot=104.0, gap=1.35, c0=IVORY_SHADE, c1=IVORY, collar=True, trim=True)
    # Outer open Daoist over-robe with wide cloud lapel
    u, v = grid(64, 30)
    y = 104.5 + 39.2 * v
    o = np.interp(y, [104, 120, 134, 144], [.22, .30, .44, .75])
    a = o + u * (TAU - 2 * o)
    p = fit(a, y, 2.45)
    c = mix(INK, INK_LIGHT, clip(.38 + .35 * v + .16 * cos(3 * a), 0, 1))
    surface(obj, p, c, shoulder, 'ink-cloth', plain(p))
    for edge in (0, -1):
        tube(obj, p[:, edge], .24, GOLD, shoulder, 'ink-cloth', 6)


def arms_dao_bao(obj):
    # Extra-wide dramatic Daoist sleeves hanging below waist
    _sleeves(obj, y_low=82.0, flare=1.65, droop=24.0, c0=IVORY_SHADE, c1=IVORY, cuff_gold=True)


def skirt_dao_bao(obj):
    _long_skirt(obj, y_low=16.5, flare=1.22, c0=IVORY_SHADE, c1=IVORY, gold_hem=True)
    # Outer dark ink split coat tails
    for s in SIDES:
        u, v = grid(28, 28)
        a = s * (0.28 + u * 2.55)
        low = 26.0 + 4.0 * u
        y = low + (107.0 - low) * v
        p = gown(a, y, gap=1.25, flare=1.24, sway=0.55)
        c = mix(INK, INK_LIGHT, clip(.35 + .45 * v, 0, 1))
        surface(obj, p, c, hang, 'ink-cloth', vec(u * 2.5, 1.03 - (y - low) / 24.), flip=s < 0)


def belt_dao_bao(obj):
    _sash(obj, y_mid=106.0, half_h=4.2, c0=RIBBON_DEEP, c1=RIBBON, gold_trim=True, tails=True)


# --------------------------------------------------------------------------- 2. tong-mon (Sect disciple uniform)

def top_tong_mon(obj):
    _tunic(obj, y_bot=104.0, gap=1.2, c0=IVORY_SHADE, c1=IVORY, collar=True, trim=True, covered=(131.0, 142.5))
    # Structured sect shoulder mantle
    u, v = grid(48, 12)
    a = (u - .5) * TAU
    y = 132.0 + 11.5 * v
    p = fit(a, y, 2.25)
    surface(obj, p, mix(INK, INK_LIGHT, .4 + .3 * v), shoulder, 'ink-cloth', plain(p), wrap=True)
    tube(obj, p[0], .22, GOLD, shoulder, 'ink-cloth', 6)


def arms_tong_mon(obj):
    _sleeves(obj, y_low=94.0, flare=0.65, droop=4.0, c0=IVORY_SHADE, c1=IVORY, cuff_gold=True, bracer=True)


def skirt_tong_mon(obj):
    _pants(obj, pad_hip=1.2, pad_ankle=0.55, c0=INK, c1=INK_LIGHT)
    # Front and back riding tabards
    for center_a in (0.0, pi):
        u, v = grid(24, 24)
        a = center_a + (u - .5) * 1.15
        y = 36.0 + 71.0 * v
        p = gown(a, y, gap=0.95, flare=0.85, sway=0.35)
        surface(obj, p, mix(IVORY_SHADE, IVORY, .5 + .4 * v), hang, 'ink-cloth', vec(u * 1.5, 1.03 - (y - 36.0) / 22.))
        tube(obj, p[0], .22, GOLD, hang, 'ink-cloth', 6)


def belt_tong_mon(obj):
    _sash(obj, y_mid=105.5, half_h=3.2, c0=RIBBON_DEEP, c1=RIBBON, gold_trim=True, tails=True)


# --------------------------------------------------------------------------- 3. vo-phuc (Martial artist short tunic + bound pants)

def top_vo_phuc(obj):
    _tunic(obj, y_bot=94.0, gap=1.08, c0=INK, c1=INK_LIGHT, collar=True, trim=True)
    # Layered martial chest vest with raised bronze-piped border & shoulder guards
    u, v = grid(56, 20)
    y = 104.0 + 38.0 * v
    o = np.interp(y, [104, 122, 136, 142], [.28, .35, .52, .78])
    a = o + u * (TAU - 2 * o)
    p = fit(a, y, 2.05)
    surface(obj, p, mix(INK, RIBBON_DEEP, .30 + .35 * v), shoulder, 'ink-cloth', plain(p))
    for edge in (0, -1):
        tube(obj, p[:, edge], .22, GOLD, shoulder, 'ink-cloth', 6)
    # Diagonal martial chest cord with carved bronze medallion
    chest_c = on_body(0.0, 127.0, 2.45)
    plate(obj, 5, chest_c, [1, 0, 0], [0, 1, 0], 4.6, 4.6, 0.7, CORE)


def arms_vo_phuc(obj):
    # The bracer must reach the wrist: the exporter drops the forearm skin under every long sleeve.
    _sleeves(obj, y_low=88.5, flare=0.35, droop=0.0, c0=INK, c1=INK_LIGHT, cuff_gold=True, bracer=True, bracer_ink=RIBBON_DEEP)
    # Sculpted leather-and-gold martial wrist bracer bands
    for s in SIDES:
        bind = limb(s)
        for y_ring in (91.5, 98.0, 105.0):
            ang = np.linspace(0, TAU, 24)
            p = wrap(ARMS, s, ang, np.full_like(ang, y_ring), 1.15)
            tube(obj, p, .34, GOLD_DEEP, bind, 'ink-prop', 6)


def skirt_vo_phuc(obj):
    _pants(obj, pad_hip=1.45, pad_ankle=0.45, c0=INK, c1=INK_LIGHT, wrap_shin=True)
    # Split coat tails on both hips keep the legs free and give the short uniform a robe outline.
    for s in SIDES:
        _tail(obj, s * .50, s * 2.72, lambda u: 58.0 + 5.0 * u, INK, INK_LIGHT)


def _tail(obj, a0, a1, low_of, c0, c1, gap=1.5, flare=.82, trim=True):
    """One hanging coat panel from the belt between two angles; `low_of(u)` is its hem height."""
    u, v = grid(34, 26)
    a = a0 + (a1 - a0) * u
    low = low_of(u)
    y = low + (101.5 - low) * v                            # Stops under the belt.
    p = gown(a, y, gap=gap, flare=flare, sway=.5)
    surface(obj, p, mix(c0, c1, clip(.30 + .45 * v + .1 * cos(6 * a), 0, 1)), hang, 'ink-cloth', vec(u * 2.2, 1.03 - (y - low) / 24.) if trim else plain(p), flip=a1 < a0)
    if trim:
        tube(obj, p[0], .22, GOLD, hang, 'ink-cloth', 6)


def skirt_sat_thu(obj):
    """Bound trousers and a torn half cape that hangs behind the legs."""
    _pants(obj, pad_hip=1.45, pad_ankle=0.45, c0=INK, c1=INK_LIGHT, wrap_shin=True)
    _tail(obj, 1.15, TAU - 1.15, lambda u: 34.0 + 11.0 * np.abs(sin(3.5 * TAU * u)) + 14.0 * (2 * u - 1) ** 2, INK, INK_LIGHT, gap=1.7, flare=.95, trim=False)
    _tail(obj, -.42, .42, lambda u: 52.0 + 9.0 * np.abs(2 * u - 1), RIBBON_DEEP, RIBBON, gap=1.3, flare=.7)


def skirt_tho_san(obj):
    """Bound trousers under a shaggy fur wrap, longer on the left hip."""
    _pants(obj, pad_hip=1.45, pad_ankle=0.45, c0=INK, c1=INK_LIGHT, wrap_shin=True)
    _tail(obj, -pi + .02, pi - .02, lambda u: 74.0 + 4.0 * np.abs(sin(9 * TAU * u)) - 9.0 * exp(-((u - .75) / .16) ** 2), LEATHER, INK_LIGHT, gap=1.8, flare=.72, trim=False)


def belt_vo_phuc(obj):
    _sash(obj, y_mid=104.0, half_h=4.0, c0=RIBBON_DEEP, c1=RIBBON, gold_trim=False, tails=False)


# --------------------------------------------------------------------------- 4. dan-lang (Villager coarse cloth, rolled sleeves)

def top_dan_lang(obj):
    _tunic(obj, y_bot=101.0, gap=1.55, c0=IVORY_SHADE, c1=IVORY, collar=True, trim=False)
    # Clean flared tunic skirt hem draping over trousers without intersection
    u, v = grid(48, 10)
    a = (u - .5) * TAU
    p = gown(a, 80.0 + 21.0 * v, gap=3.0, flare=0.74, sway=0.35)
    surface(obj, p, mix(IVORY_SHADE, IVORY, .45 + .4 * v), hang, 'ink-cloth', plain(p), wrap=True)


def arms_dan_lang(obj):
    # Rolled up above elbow
    _sleeves(obj, y_low=114.0, flare=0.45, droop=0.0, c0=IVORY_SHADE, c1=IVORY, cuff_gold=False, rolled=True)


def skirt_dan_lang(obj):
    _pants(obj, pad_hip=1.4, pad_ankle=0.85, c0=INK, c1=INK_LIGHT)


def belt_dan_lang(obj):
    _sash(obj, y_mid=103.5, half_h=3.2, c0=INK, c1=INK_LIGHT, gold_trim=False, tails=False)


# --------------------------------------------------------------------------- 5. ca-sa (Monk kasaya draped robe)

def top_ca_sa(obj):
    _tunic(obj, y_bot=104.0, gap=1.2, c0=IVORY_SHADE, c1=IVORY, collar=True, trim=False, covered=(98.0, 140.0))
    # Asymmetric multi-fold kasaya drape across left shoulder to right waist with gold border
    u, v = grid(56, 26)
    a = (u - .5) * TAU
    y_top = 138.0 + 5.5 * sin(a - 0.6)
    y_bot = 104.0 + 4.0 * sin(a + 0.8)
    y = y_bot + (y_top - y_bot) * v
    fold = 0.35 * sin(9 * v * pi + a)
    p = fit(a, y, 2.35 + fold)
    surface(obj, p, mix(RIBBON_DEEP, RIBBON, .45 + .4 * v + .08 * sin(9 * v * pi)), CORE, 'ink-cloth', plain(p), wrap=True)
    tube(obj, p[-1], .26, GOLD, CORE, 'ink-cloth', 6)
    tube(obj, p[0], .22, GOLD, CORE, 'ink-cloth', 6)
    # Traditional brass ring clasp on left chest holding kasaya fold
    clasp = on_body(8.5, 134.0, 2.95)
    plate(obj, 5, clasp, [1, 0, 0], [0, 1, 0], 4.2, 4.2, 0.75, CORE)


def arms_ca_sa(obj):
    _sleeves(obj, y_low=96.0, flare=0.95, droop=8.0, c0=IVORY_SHADE, c1=IVORY, cuff_gold=False)


def skirt_ca_sa(obj):
    _long_skirt(obj, y_low=20.0, flare=1.05, c0=RIBBON_DEEP, c1=RIBBON, gold_hem=False)


# --------------------------------------------------------------------------- 6. ma-giao (Demonic cultist asymmetric tattered coat)

def top_ma_giao(obj):
    # Crossed inner wrap covering body cleanly + dramatic multi-layered jagged demonic shoulder cloak
    _tunic(obj, y_bot=103.0, gap=1.25, c0=INK, c1=INK_LIGHT, collar=True, trim=False)
    # Layered jagged left shoulder pauldron-cloak draping down the back like Ta Vo Hoan's concept
    u2, v2 = grid(34, 24)
    a2 = 0.25 + u2 * 2.75
    y_bot = 46.0 + 52.0 * (1.0 - smooth((a2 - 1.2) / 1.5)) + 9.0 * np.abs(sin(5.5 * a2))
    y_top = 144.0 + 3.2 * sin(u2 * pi)
    y2 = y_bot + (y_top - y_bot) * v2
    gap2 = 2.6 + 2.0 * (1.0 - v2) + 1.2 * sin(u2 * pi) * v2
    p2 = fit(a2, np.clip(y2, 102.0, 148.0), gap2)
    # Below waist, flare smoothly outward with gown()
    low_mask = y2 < 104.0
    p_low = gown(a2, np.clip(y2, 42.0, 106.0), gap=1.8, flare=1.18, sway=0.6)
    p2 = np.where(low_mask[..., None], p_low, p2)
    surface(obj, p2, mix(RIBBON_DEEP, RIBBON, .35 + .45 * v2 + .1 * sin(6 * a2)), shoulder, 'ink-cloth', plain(p2))
    tube(obj, p2[-1], .24, GOLD, shoulder, 'ink-cloth', 6)


def arms_ma_giao(obj):
    _sleeves(obj, y_low=92.0, flare=0.75, droop=10.0, c0=INK, c1=INK_LIGHT, cuff_gold=False, bracer=True)
    # Thorny dark-crimson vine wraps coiled around both forearms
    for s in SIDES:
        bind = limb(s)
        ts = np.linspace(0, 1, 38)
        ang = ts * TAU * 3.5
        y = 95.0 + 34.0 * ts
        p = wrap(ARMS, s, ang, y, 1.35)
        tube(obj, p, .42, RIBBON_DEEP, bind, 'ink-cloth', 6)


def skirt_ma_giao(obj):
    _long_skirt(obj, y_low=24.0, flare=1.18, c0=INK, c1=INK_LIGHT, jagged=True, gold_hem=False)


def belt_ma_giao(obj):
    _sash(obj, y_mid=104.5, half_h=4.4, c0=RIBBON_DEEP, c1=RIBBON, gold_trim=True, tails=True)


# --------------------------------------------------------------------------- 7. suon-xam (High-collar slit qipao)

def top_suon_xam(obj):
    _tunic(obj, y_bot=102.0, y_top=146.5, gap=1.15, c0=INK, c1=INK_LIGHT, collar=False, trim=False, neck_dip=0.5)
    # Standing mandarin collar with gold trim & diagonal qipao lapel piping
    u, v = grid(36, 8)
    a = (u - .5) * TAU
    y = 144.8 + 3.8 * v
    p = fit(a, y, 1.25)
    surface(obj, p, mix(RIBBON_DEEP, RIBBON, .5 + .3 * v), CORE, 'ink-cloth', plain(p), wrap=True)
    tube(obj, p[-1], .20, GOLD, CORE, 'ink-cloth', 6)
    tube(obj, p[0], .18, GOLD, CORE, 'ink-cloth', 6)
    # Diagonal qipao front placket from collar to right armpit + gold frog-button clasps
    xs = np.array([0.0, 2.4, 5.4, 8.2, 10.6])
    ys = np.array([144.6, 143.6, 141.5, 138.2, 134.5])
    placket = on_body(xs, ys, 1.55)
    tube(obj, placket, .22, GOLD, CORE, 'ink-cloth', 6)
    for k in (1, 2, 3):
        c_pt = placket[k] + np.array([0, 0, 0.25])
        tube(obj, [c_pt - np.array([0.9, 0, 0]), c_pt + np.array([0.9, 0, 0])], .28, GOLD, CORE, 'ink-prop', 6)
    # Fitted waist sash with hanging front accent ribbon (matches Cot Nuong concept)
    _sash(obj, y_mid=106.5, half_h=3.4, c0=RIBBON_DEEP, c1=RIBBON, gold_trim=True, tails=True)


def arms_suon_xam(obj):
    _sleeves(obj, y_low=96.0, flare=0.45, droop=6.0, c0=INK, c1=INK_LIGHT, cuff_gold=True)


def skirt_suon_xam(obj):
    _long_skirt(obj, y_low=19.0, flare=0.82, c0=INK, c1=INK_LIGHT, slit=True, gold_hem=True)


# --------------------------------------------------------------------------- Wave 2 Outfits (Stage G + H)

def top_tho_san(obj):
    """Hunter rugged tunic with layered fur shoulder mantle and leather chest bandolier."""
    _tunic(obj, y_bot=102.0, gap=1.18, c0=IVORY_SHADE, c1=IVORY, collar=True, trim=False, covered=(122.0, 143.5))
    # Layered fur shoulder pelts
    u, v = grid(52, 16)
    a = (u - .5) * TAU
    y = 126.0 + 17.5 * v + 2.4 * sin(11 * a) * (1 - v)
    p = fit(a, y, 2.85 + 0.65 * sin(14 * a) * (1 - v * 0.5))
    surface(obj, p, mix(INK, INK_LIGHT, .32 + .42 * v + .12 * sin(14 * a)), shoulder, 'ink-cloth', plain(p), wrap=True)
    # Diagonal leather hunting strap across chest with bronze clasp
    xs = np.array([-11.5, -5.5, 0.0, 5.5, 11.0])
    ys = np.array([141.0, 132.0, 123.0, 114.0, 105.0])
    strap_pts = on_body(xs, ys, 3.05)
    strip(obj, strap_pts, 1.85, around, CORE, LEATHER, INK, m=32, n=6, thick=.26)
    plate(obj, 4, strap_pts[2] + np.array([0, 0, 0.35]), [1, 0, 0], [0, 1, 0], 4.4, 3.8, 0.7, CORE)


def top_sat_thu(obj):
    """Assassin fitted dark tunic with sculpted stealth cowl, shoulder mantle, and utility bandolier."""
    _tunic(obj, y_bot=101.0, y_top=146.5, gap=1.05, c0=INK, c1=INK_LIGHT, collar=False, trim=False, neck_dip=1.0)
    # Layered assassin shoulder cowl & high collar
    u, v = grid(48, 18)
    a = (u - .5) * TAU
    y = 128.0 + 18.5 * v - 3.5 * cos(a) * (1 - v)
    p = fit(a, y, 2.35 + 0.85 * (1 - v))
    surface(obj, p, mix(INK, INK_LIGHT, .28 + .32 * v), shoulder, 'ink-cloth', plain(p), wrap=True)
    tube(obj, p[0], .22, GOLD_DEEP, shoulder, 'ink-cloth', 6)
    # Diagonal stealth bandolier with dark metal clasp
    xs = np.array([11.0, 5.2, 0.0, -5.2, -10.8])
    ys = np.array([141.0, 132.0, 123.0, 114.0, 105.0])
    strap_pts = on_body(xs, ys, 2.75)
    strip(obj, strap_pts, 1.55, around, CORE, INK, INK_LIGHT, m=32, n=6, thick=.24)
    plate(obj, 4, strap_pts[2] + np.array([0, 0, 0.35]), [1, 0, 0], [0, 1, 0], 4.0, 3.4, 0.65, CORE)


def top_thuong_nhan(obj):
    """Merchant rich round-collar brocade coat with carved gold chest medallion."""
    _tunic(obj, y_bot=102.0, gap=1.85, c0=RIBBON_DEEP, c1=RIBBON, collar=True, trim=True)
    plate(obj, 5, on_body(0.0, 127.0, 2.4), [1, 0, 0], [0, 1, 0], 5.6, 5.6, 0.8, CORE)


def top_duoc_su(obj):
    """Herbalist practical tunic with gold-piped protective apron and waist medicine pouch."""
    _tunic(obj, y_bot=101.0, gap=1.25, c0=IVORY_SHADE, c1=IVORY, collar=True, trim=False, covered=(96.0, 138.0))
    u, v = grid(48, 10)
    a = (u - .5) * TAU
    p = gown(a, 80.0 + 21.0 * v, gap=3.6, flare=0.74, sway=0.3)          # Tunic hem, so the trousers never cut through it.
    surface(obj, p, mix(IVORY_SHADE, IVORY, .45 + .4 * v), hang, 'ink-cloth', plain(p), wrap=True)
    u, v = grid(24, 24)
    a = (u - .5) * 1.45
    y = 84.0 + 52.0 * v
    p = fit(a, np.clip(y, 100.0, 140.0), 2.5)
    p_low = gown(a, np.clip(y, 82.0, 104.0), gap=4.4, flare=0.74, sway=0.3)
    p = np.where((y < 102.0)[..., None], p_low, p)
    surface(obj, p, mix(RIBBON_DEEP, RIBBON, .45 + .35 * v), hang, 'ink-cloth', plain(p))
    for edge in (0, -1):
        tube(obj, p[:, edge], .18, GOLD, hang, 'ink-cloth', 6)
    tube(obj, p[0], .20, GOLD, hang, 'ink-cloth', 6)


def top_giap_nhe(obj):
    """Light lamellar chest armor over cloth tunic."""
    _tunic(obj, y_bot=101.0, gap=.75, c0=INK, c1=INK_LIGHT, collar=True, trim=False, covered=(106.0, 141.5))
    for y0 in (110.0, 118.0, 126.0, 134.0):
        u, v = grid(44, 6)
        a = (u - .5) * TAU
        y = y0 + 7.2 * v
        p = fit(a, y, 2.95 + 0.35 * (1 - v))
        surface(obj, p, mix(GOLD_DEEP, GOLD, .4 + .4 * v), CORE, 'ink-prop', plain(p), wrap=True)


def top_quy_toc(obj):
    """Noble layered brocade robe with draped capelet."""
    _tunic(obj, y_bot=104.0, gap=1.35, c0=IVORY_SHADE, c1=IVORY, collar=True, trim=True)
    u, v = grid(56, 20)
    a = (u - .5) * TAU
    y_bot = 114.0 + 14.0 * cos(a * 0.5) ** 2
    y = y_bot + (144.0 - y_bot) * v
    p = fit(a, y, 2.8 + 1.2 * (1 - v))
    surface(obj, p, mix(RIBBON_DEEP, RIBBON, .45 + .4 * v), shoulder, 'ink-cloth', plain(p), wrap=True)
    tube(obj, p[0], .26, GOLD, shoulder, 'ink-cloth', 6)
