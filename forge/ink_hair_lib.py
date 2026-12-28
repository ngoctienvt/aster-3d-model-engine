"""Modular Wave-1 ink-wash hair library: fringes (ink-fringe-*) and back hairs (ink-hair-*).

Every back hair covers the full scalp above `hairline(a)` via `cap()`, and every fringe anchors
slightly inside `hairline(a)` so all 8x12 combinations join seamlessly without gaps or scalp poke-through.
"""
import numpy as np
from shape import SIDES, TAU, pi, sin, cos, exp, vec, grid, mix, smooth, surface, unit, path, clip
from rig import NAMES
from ink_head import skull, hairline, SKIN
from ink_hair import DARK, LIGHT, HUB, on_skull, sway, leaf, lock, cap, combed

# --------------------------------------------------------------------------- helpers

def _drape_sway(p, y_top=160.0, span=38.0, strength=0.38):
    k = strength * smooth((y_top - p[:, 1]) / span)
    j = np.zeros((len(p), 4), np.uint8)
    w = np.zeros((len(p), 4), np.float32)
    j[:, 0], j[:, 1] = NAMES.index('Head'), NAMES.index('Mane')
    w[:, 0], w[:, 1] = 1.0 - k, k
    return j, w


def _crown_combed(obj, goal_pt, starts=None):
    """Comb overlapping hair locks from hairline to a gathering point (bun, topknot, or crown)."""
    goal = unit(np.asarray(goal_pt, float) - HUB)
    if starts is None:
        starts = [(.32, .58, 3.0), (.78, .72, 3.2), (1.18, .80, 2.9), (1.68, .75, 2.5), (2.20, .75, 3.0), (2.68, .70, 3.1)]
    for s in SIDES:
        for i, (a, gap, width) in enumerate(starts):
            begin = unit(skull(s * a, hairline(s * a) + .1) - HUB)
            t = np.linspace(0, 1, 9)[:, None]
            bend = np.array([s * .28 * (1 - a / 3.2), .10, 0])
            d = unit(begin * (1 - t) + goal * t + bend * sin(pi * t))
            line = on_skull(d, gap * (.35 + .75 * sin(pi * np.clip(t[:, 0] * .9 + .08, 0, 1))))
            lock(obj, line, width, .90, lambda q, _: q - HUB, tone=.05 * ((i % 2) * 2 - 1),
                 w=lambda u: (.25 + .75 * smooth(u / .3)) * (1 - .38 * u) * 1.05, n=12, m=24, ridge=.3 * s)


def _bun(obj, center, rx, ry, rz, tone=0.0):
    """Sculpted hair bun: inner core wrapped with layered coiled carved locks for crisp ink silhouettes."""
    c = np.asarray(center, float)
    u, v = grid(32, 16)
    a = u * TAU
    ph = (v - .5) * pi
    coil = 1.0 + .06 * sin(4 * a + 8 * v)
    p = c + vec(rx * .92 * cos(ph) * cos(a) * coil, ry * .92 * sin(ph) * coil, rz * .92 * cos(ph) * sin(a) * coil)
    col = mix(DARK, LIGHT, clip(.18 + tone + .22 * smooth(sin(ph) * .5 + .5), 0, 1))
    surface(obj, p, col, 'Head', 'ink-hair', vec(u * 4, v * 2), wrap=True)
    # Wrap 3 overlapping coiled hair bands around the bun so it reads as real layered hair, not a smooth sphere
    for band in range(3):
        ts = np.linspace(0, 1, 22)
        ang = ts * TAU * 1.15 + band * 2.1
        y_off = ry * (-0.38 + 0.38 * band + 0.22 * sin(ts * pi))
        rad_k = 0.88 + 0.14 * sin(ts * pi)
        pts = [c + np.array([rx * rad_k[i] * cos(ang[i]), y_off[i], rz * rad_k[i] * sin(ang[i])]) for i in range(len(ts))]
        out = lambda q, _, ctr=c: unit(q - ctr)
        lock(obj, pts, max(ry * 0.48, 1.35), max(rx * 0.28, 0.75), out, tone=tone + 0.06 * (band - 1),
             m=22, n=10, w=lambda t: 0.45 + 0.55 * sin(pi * t), ridge=.32)


def _flowing_back(obj, y_end=118.0, spread=1.0, messy=False, z_back=-10.0):
    """Full solid inner curtain + dense layered pointed locks hanging from crown/occiput down to y_end."""
    # Inner solid curtain so there are never see-through gaps from back or side views.
    u, v = grid(36, 26)
    ang = (u - 0.5) * 2.55  # wraps behind head from left temple to right temple
    y_top = 166.0 - 4.0 * (ang / 1.3) ** 2
    y_bot = y_end + 6.0 + 5.0 * abs(ang) + (3.5 * sin(7 * ang) if messy else 0.0)
    y = y_bot + (y_top - y_bot) * v
    t = 1.0 - v
    rx = 7.8 + t * (4.8 + 2.2 * spread)
    rz = 8.4 + t * (3.6 + (1.8 if messy else 0.0))
    px = rx * sin(ang)
    pz = -1.2 - rz * cos(ang * 0.62) - t * 2.8
    p_curtain = vec(px, y, pz)
    c_curtain = mix(DARK, LIGHT, clip(.16 + .20 * v + .08 * sin(6 * ang), 0, 1))
    bind_fn = lambda p: _drape_sway(p, 162.0, 42.0, 0.40)
    surface(obj, p_curtain, c_curtain, bind_fn, 'ink-hair', vec(u * 4.0, v), wrap=False)
    surface(obj, p_curtain + np.array([0, 0, 0.45]), DARK, bind_fn, 'ink-hair', vec(u * 4.0, v), wrap=False, flip=True)

    # Outer overlapping carved locks for dynamic ink-brush silhouette.
    n_locks = 13 if not messy else 15
    angles = np.linspace(-2.45, 2.45, n_locks)
    for i, a in enumerate(angles):
        jitter = (((i * 7) % 5) - 2) * (1.1 if messy else 0.30)
        y_tip = y_end + abs(a) * 4.0 + jitter * 2.2
        s = np.sign(a) if abs(a) > 0.05 else 0.0
        root = on_skull(unit(skull(a, hairline(a) + 2.8) - HUB), 0.75)
        x0, y0, z0 = root
        x_mid = x0 * (1.06 + 0.12 * spread) + (jitter * 0.55 if messy else 0.0)
        z_mid = min(z0 - 1.8, z_back - 1.2 * cos(a * 0.5)) - (1.4 if messy and i % 2 else 0.0)
        x_tip = x_mid * (1.12 + 0.12 * spread) + (jitter * 1.1 if messy else s * 0.6)
        z_tip = z_mid - 1.6 - (1.8 if messy and i % 3 == 0 else 0.0)
        pts = [
            (x0, min(y0 + 3.0, 172.0), z0),
            (x0 * 1.05, 162.0, z0 - 1.0),
            (x_mid, 148.0, z_mid),
            ((x_mid + x_tip) * 0.5, (148.0 + y_tip) * 0.5, (z_mid + z_tip) * 0.5),
            (x_tip, y_tip, z_tip),
        ]
        w = (4.4 if abs(a) < 1.5 else 3.4) * (0.90 if messy else 1.0)
        h = 1.45 if abs(a) < 1.5 else 1.15
        out = lambda q, _: unit(vec(q[:, 0] * 0.6, 0.15 + 0 * q[:, 0], q[:, 2] - 2.0))
        lock(obj, pts, w, h, out, bind=bind_fn,
             tone=.08 * ((i % 3) - 1), m=34, n=12,
             w=lambda t: leaf(t, .48 if not messy else .38, .62, 1.45), ridge=.32 * (1 if i % 2 else -1))


def _side_locks(obj, y_tip=140.0, width=0.72):
    """Two slim temple locks framing the cheeks in front of the ears."""
    for s in SIDES:
        x = 8.05
        pts = [(s * x, 163.8, 3.3), (s * (x + .55), 158.6, 3.6), (s * (x - .15), 152.0, 4.1),
               (s * (x - .95), (152.0 + y_tip) * 0.5, 5.0), (s * (x - 1.35), y_tip, 6.0)]
        lock(obj, pts, width, .44, (s * .8, 0, .6), tone=.05, m=28, n=10,
             w=lambda t: leaf(t, .3, .7, 1.7), ridge=.3 * s)


# --------------------------------------------------------------------------- Wave 1 Fringes

def fringe_mai_thua(obj):
    """Airy wispy bangs with delicate gaps across the forehead."""
    front = lambda q, _: unit(q - np.array([0, 160, -2]))
    xs = [-5.4, -3.4, -1.6, 0.2, 2.0, 3.8, 5.6]
    for i, x0 in enumerate(xs):
        dx = 0.35 * np.sign(x0)
        y_end = 162.4 + 0.18 * (x0 ** 2) * 0.12 + (0.6 if i % 2 else -0.3)
        pts = [(x0 * 0.72, 170.5, 6.5 - abs(x0) * 0.3),
               (x0 * 0.90, 168.4, 9.6 - abs(x0) * 0.35),
               (x0 + dx * 0.5, 165.4, 10.6 - abs(x0) * 0.38),
               (x0 + dx, y_end, 10.3 - abs(x0) * 0.42)]
        lock(obj, pts, 1.05 if abs(x0) < 4 else 1.25, .52, front, tone=.06 * ((i % 3) - 1),
             m=24, n=10, w=lambda t: leaf(t, .35, .55, 1.6), ridge=.25)
    _side_locks(obj, y_tip=143.0, width=0.68)


def fringe_mai_bang(obj):
    """Full straight blunt bangs across forehead + hime cheek locks."""
    front = lambda q, _: unit(q - np.array([0, 160, -2]))
    xs = np.linspace(-6.4, 6.4, 9)
    for i, x0 in enumerate(xs):
        z_curve = 10.5 - (x0 / 6.5) ** 2 * 3.4
        pts = [(x0 * 0.75, 171.2, z_curve - 3.2),
               (x0 * 0.92, 168.6, z_curve - 0.5),
               (x0, 165.2, z_curve + 0.3),
               (x0 * 1.02, 162.2, z_curve)]
        lock(obj, pts, 1.55, .68, front, tone=.05 * ((i % 2) * 2 - 1),
             m=22, n=10, w=lambda t: 0.75 + 0.25 * smooth(t / .25) - 0.15 * smooth((t - .85) / .15), ridge=.2)
    _side_locks(obj, y_tip=146.0, width=1.15)


def fringe_lech_trai(obj):
    """Asymmetric side-swept bangs parting from right to left across forehead."""
    front = lambda q, _: unit(q - np.array([0, 160, -2]))
    sweeps = [
        ([(3.2, 171.4, 6.0), (0.8, 170.2, 9.6), (-3.0, 167.2, 10.5), (-6.8, 163.2, 8.6), (-8.8, 158.0, 5.8)], 2.4, .95, .04),
        ([(3.6, 171.0, 6.8), (1.8, 169.4, 10.2), (-1.4, 166.0, 11.0), (-4.8, 162.8, 9.8), (-7.2, 159.2, 7.6)], 1.75, .82, .12),
        ([(4.2, 170.8, 5.6), (6.6, 168.2, 7.2), (8.6, 163.5, 6.2), (9.4, 158.0, 4.6)], 1.9, .80, -.06),
        ([(-2.8, 171.4, 5.4), (-6.2, 168.8, 6.8), (-8.8, 163.8, 5.4), (-9.6, 157.5, 3.6)], 2.0, .85, -.08),
    ]
    for pts, w, h, tone in sweeps:
        lock(obj, pts, w, h, front, tone=tone, m=30, n=12, w=lambda t: leaf(t, .40, .45, 1.5), ridge=.35)
    _side_locks(obj, y_tip=141.0, width=0.68)


def fringe_vuot_nguoc(obj):
    """Swept-back hairline framing the brow cleanly with sharp temple tapers."""
    for s in SIDES:
        pts_top = [(s * 1.4, 167.6, 7.4), (s * 2.6, 170.4, 7.2), (s * 4.0, 172.6, 4.2), (s * 4.4, 173.4, -0.5)]
        lock(obj, pts_top, 2.2, .75, lambda q, _: q - HUB, tone=.06 * s, m=22, n=10,
             w=lambda t: leaf(t, .35, .55, 1.3), ridge=.25 * s)
        pts_side = [(s * 5.6, 166.6, 5.6), (s * 7.6, 166.2, 3.2), (s * 8.4, 165.4, -0.8), (s * 7.8, 165.0, -5.0)]
        lock(obj, pts_side, 1.85, .70, lambda q, _: q - HUB, tone=-.05, m=22, n=10,
             w=lambda t: leaf(t, .35, .60, 1.4), ridge=.25 * s)
        # Clean masculine temple sideburn
        pts_burn = [(s * 7.6, 163.2, 2.6), (s * 7.9, 160.2, 2.2), (s * 7.7, 157.2, 1.9)]
        lock(obj, pts_burn, .85, .38, (s, 0, .2), tone=-.04, m=14, n=8, w=lambda t: leaf(t, .25, .8, 1.8))


def fringe_hai_loc_dai(obj):
    """Open forehead with two graceful face-framing locks curving naturally along the cheeks."""
    for s in SIDES:
        pts = [(s * 2.4, 169.4, 6.2), (s * 5.8, 167.2, 6.8), (s * 8.1, 161.6, 5.2),
               (s * 8.4, 154.0, 4.4), (s * 7.4, 145.5, 5.0), (s * 6.5, 136.5, 6.0)]
        lock(obj, pts, 1.45, .62, (s * .78, .08, .62), tone=.08 * s, m=36, n=12,
             w=lambda t: leaf(t, .32, .52, 1.45), ridge=.32 * s)
        pts2 = [(s * 4.4, 168.4, 4.8), (s * 7.6, 164.5, 4.4), (s * 8.7, 157.4, 3.6), (s * 8.2, 148.0, 4.2)]
        lock(obj, pts2, 1.05, .48, (s * .88, 0, .48), tone=-.06, m=26, n=10,
             w=lambda t: leaf(t, .35, .58, 1.5), ridge=.25 * s)


def fringe_ruoi_tre(obj):
    """Messy choppy stray bangs for youth/wild characters."""
    front = lambda q, _: unit(q - np.array([0, 160, -2]))
    specs = [
        (-6.2, 160.4, 1.35, -1.2), (-4.0, 162.8, 1.25, -0.5), (-1.8, 160.0, 1.40, 0.8),
        (0.5, 162.6, 1.20, -0.7), (2.6, 160.2, 1.35, 0.9), (4.8, 162.2, 1.25, 0.6), (6.5, 159.8, 1.30, 1.2),
    ]
    for i, (x0, y_end, w, swing) in enumerate(specs):
        z0 = 10.2 - (x0 / 7.0) ** 2 * 3.5
        pts = [(x0 * 0.72, 171.0, z0 - 3.0), (x0 * 0.92, 168.0, z0),
               (x0 + swing * 0.5, 164.6, z0 + 0.8), (x0 + swing, y_end, z0 + 0.4)]
        lock(obj, pts, w, .62, front, tone=.09 * ((i % 3) - 1), m=22, n=10,
             w=lambda t: leaf(t, .32, .55, 1.6), ridge=.35 * (1 if i % 2 else -1))


# --------------------------------------------------------------------------- Wave 1 Back Hairs

def back_xoa_dai(obj):
    """Long flowing straight hair down to mid-back."""
    cap(obj)
    _crown_combed(obj, (0, 170.5, -5.5))
    _flowing_back(obj, y_end=116.0, spread=1.0, messy=False)


def back_nua_bui(obj):
    """Half-up top bun with long flowing lower hair."""
    cap(obj)
    _crown_combed(obj, (0, 173.5, -5.0))
    _bun(obj, (0, 175.8, -5.2), 4.2, 3.6, 4.0, tone=.06)
    _flowing_back(obj, y_end=122.0, spread=0.95, messy=False)


def back_bui_doi(obj):
    """Twin high side buns with cute trailing wisps."""
    cap(obj)
    _crown_combed(obj, (0, 172.0, -3.5))
    for s in SIDES:
        _bun(obj, (s * 7.8, 174.5, -3.2), 3.8, 3.8, 3.6, tone=.05 * s)
        pts = [(s * 8.0, 172.0, -4.2), (s * 9.6, 165.0, -5.2), (s * 10.2, 156.5, -5.8), (s * 9.5, 149.0, -5.6)]
        lock(obj, pts, 1.75, .85, (s * .8, 0, -.6), bind=sway, tone=.04, m=24, n=10, w=lambda t: leaf(t, .4, .5, 1.5))


def back_bui_cao_tram(obj):
    """Tall regal palace chignon bun (sculpted grand double-tier for elders like Cot Nuong and Han Nguyet)."""
    cap(obj)
    _crown_combed(obj, (0, 174.5, -4.2))
    _bun(obj, (0, 179.2, -4.4), 6.2, 6.4, 5.4, tone=.08)
    _bun(obj, (0, 175.2, -6.2), 6.4, 3.6, 4.8, tone=-.04)


def back_tet_lech(obj):
    """Long braided plait draped over the left shoulder."""
    cap(obj)
    _crown_combed(obj, (3.2, 156.0, -8.5))
    # Braided chain of alternating puffed segments going over left shoulder (+X)
    chain = path(np.array([
        (2.4, 158.0, -8.8), (6.5, 152.5, -6.5), (9.8, 146.0, -1.0),
        (10.6, 138.0, 4.5), (9.8, 129.0, 7.2), (8.6, 120.0, 8.2), (7.8, 113.0, 8.5)
    ], float), 14)
    for k in range(len(chain) - 1):
        p0, p1 = chain[k], chain[k + 1]
        mid = 0.5 * (p0 + p1)
        r = 2.15 * (1.0 - 0.35 * (k / len(chain)))
        s = 1 if k % 2 == 0 else -1
        _bun(obj, mid + np.array([s * 0.55, 0, 0.35]), r, r * 1.15, r * 0.9, tone=0.06 * s)
    # Tapered brush tip at end of braid
    lock(obj, [chain[-2], chain[-1], chain[-1] + np.array([-0.5, -8.0, 0.5])], 1.7, .9, (0, 0, 1),
         bind='Chest', tone=.04, m=16, n=10, w=lambda t: leaf(t, .2, .85, 1.5))


def back_quan_xoa(obj):
    """Male Daoist crown topknot with long flowing back hair."""
    cap(obj)
    _crown_combed(obj, (0, 174.8, -3.2))
    _bun(obj, (0, 176.8, -3.4), 3.4, 3.8, 3.4, tone=.06)
    _flowing_back(obj, y_end=120.0, spread=1.05, messy=False)


def back_bui_nho(obj):
    """Neat compact male cultivator topknot, clean nape."""
    cap(obj)
    _crown_combed(obj, (0, 174.2, -3.8))
    _bun(obj, (0, 176.4, -4.0), 3.1, 3.3, 3.1, tone=.05)


def back_duoi_ngua_nam(obj):
    """Low sleek male ponytail tied at the occiput."""
    cap(obj)
    _crown_combed(obj, (0, 159.5, -9.8))
    pts_core = [(0, 159.5, -10.0), (0, 151.0, -12.8), (0, 140.0, -13.6), (0, 128.0, -13.0), (0, 118.0, -12.2)]
    for i, dx in enumerate((-2.4, -1.2, 0.0, 1.2, 2.4)):
        pts = [(x + dx * (0.3 + 0.7 * j / 4.0), y, z - abs(dx) * 0.25) for j, (x, y, z) in enumerate(pts_core)]
        lock(obj, pts, 2.6, 1.25, (dx * 0.2, 0.1, -1.0), bind=sway, tone=.06 * ((i % 2) * 2 - 1),
             m=30, n=12, w=lambda t: leaf(t, .45, .45, 1.5), ridge=.3 * (1 if i % 2 else -1))


def back_xoa_roi(obj):
    """Wild windswept tousled long hair with jagged pointed tips."""
    cap(obj)
    _crown_combed(obj, (0, 171.0, -4.5))
    _flowing_back(obj, y_end=115.0, spread=1.35, messy=True, z_back=-11.5)
    # Wild flaring shoulder spikes
    for s in SIDES:
        pts = [(s * 7.2, 165.0, -2.5), (s * 11.2, 158.0, -4.5), (s * 13.8, 149.0, -3.5), (s * 15.2, 141.0, -1.5)]
        lock(obj, pts, 2.2, 1.0, (s, 0.2, -0.3), bind=sway, tone=.08 * s, m=24, n=10, w=lambda t: leaf(t, .35, .55, 1.6))


def back_ngan_ram(obj):
    """Short thick layered masculine crop with clean tapered nape."""
    cap(obj)
    starts = [(.30, .85, 3.2), (.75, .95, 3.4), (1.20, 1.0, 3.1), (1.70, .95, 2.8), (2.25, .90, 3.2), (2.75, .85, 3.2)]
    for s in SIDES:
        for i, (a, gap, width) in enumerate(starts):
            p0 = on_skull(unit(skull(s * a, 171.5) - HUB), gap)
            p1 = on_skull(unit(skull(s * a, 165.5) - HUB), gap * 1.1)
            p2 = on_skull(unit(skull(s * a, hairline(s * a) - 0.8) - HUB), gap * 0.75)
            lock(obj, [p0, p1, p2], width, .95, lambda q, _: q - HUB, tone=.06 * ((i % 2) * 2 - 1),
                 m=18, n=10, w=lambda t: leaf(t, .40, .65, 1.5), ridge=.28 * s)


def back_troc(obj):
    """Bald skin scalp cap covering the dark hairline paint on ink-head."""
    u, v = grid(64, 24)
    a = (u - .5) * TAU
    low = hairline(a) - 0.6
    p = skull(a, low + (174.6 - low) * v, gap=0.34 * smooth(v / .12) + .05)   # Clear of the scalp paint below.
    p[..., 1] += 1.1 * smooth((v - .55) / .45)                  # The crown of the head below is flat; stay above it.
    uv = np.full((*p.shape[:2], 2), .002)
    surface(obj, p, SKIN, 'Head', 'ink-skin', uv, wrap=True)
    b = np.linspace(0, 1, 5)[:, None, None]                    # Close the crown.
    top = p[-1][None] * (1 - b) + (p[-1].mean(0) + np.array([0, .25, 0])) * b
    surface(obj, top, SKIN, 'Head', 'ink-skin', np.full((*top.shape[:2], 2), .002), wrap=True)
