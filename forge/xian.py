"""Chibi Xianxia character wardrobe: porcelain chibi head, silver-bang topknot, layered Hanfu, and ornaments."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from shape import (
    SIDES, TAU, pi, sin, cos, exp, clip, vec, grid, mix, smooth,
    surface, oval, tube, path, loft, ramp, rz, unit
)
from rig import CORE, HAIR, limb, weights, NAMES
from jacket import fit
from armour import wrap, ARMS, LEGS, section
from lotus import drape_weights
from ornament import blade

# Palette (sRGB hex)
SKIN_BASE = 'fde0cd'
SKIN_EAR = 'f6cbb6'
SKIN_CONCHA = 'df9d8f'
LASH_DARK = '241315'
CRIMSON_WING = 'be2925'
HAIR_DARK = '1c1d28'
HAIR_DEEP = '11121a'
HAIR_SILVER = 'f0f3fa'
HAIR_SILVER_SHADE = 'c4cbe0'
NAVY_MAIN = '1d2e56'
NAVY_DEEP = '131f3d'
CREAM_SILK = 'f4ecdd'
CREAM_SHADE = 'dfd4bf'
CRIMSON_SASH = 'c62d25'
CRIMSON_DEEP = '921b18'
GOLD_MAIN = 'f3c563'
GOLD_DEEP = 'c78f34'
PEARL_WHITE = 'fbf6ec'
JADE_MAIN = '46bd8e'
JADE_DEEP = '247d5c'
SOLE_DARK = '1a1a26'

# Chibi skull profile: y (cm), half-width, front z, back z
# Crown peaks at exact 173.3 cm so skull_error_mm == 0.0 under Stature scaling.
CHIBI_SKULL = np.array([
    [149.0, 0.16, 6.20, 5.85],
    [149.4, 2.25, 7.65, 3.30],
    [150.4, 4.75, 8.65, -0.50],
    [152.0, 6.95, 9.45, -4.40],
    [154.0, 8.55, 9.95, -7.20],
    [156.2, 9.40, 10.15, -8.85],
    [158.4, 9.75, 10.15, -9.85],
    [160.6, 9.85, 10.10, -10.35],
    [163.0, 9.80, 10.15, -10.55],
    [165.5, 9.45, 9.75, -10.30],
    [168.0, 8.55, 8.60, -9.40],
    [170.2, 6.95, 6.65, -7.65],
    [171.9, 4.65, 4.15, -5.20],
    [173.0, 2.05, 1.35, -2.40],
    [173.3, 0.15, -0.40, -0.75],
], dtype=float)
SK = PchipInterpolator(CHIBI_SKULL[:, 0], CHIBI_SKULL[:, 1:])


def _gauss(x, y, a, b, w, h):
    return exp(-((x - a) / w) ** 2 - ((y - b) / h) ** 2)


def chibi_relief(x, y):
    a = abs(x)
    # Plump cute chibi cheeks, tiny soft button nose, soft orbital recess, gentle smile cushion
    return (
        0.78 * _gauss(a, y, 4.95, 154.9, 2.45, 1.95)
        + 0.72 * _gauss(x, y, 0.0, 154.68, 0.82, 0.78)
        + 0.28 * _gauss(x, y, 0.0, 156.05, 0.65, 1.45)
        - 0.42 * _gauss(a, y, 3.85, 157.85, 2.45, 1.85)
        + 0.24 * _gauss(x, y, 0.0, 152.25, 1.65, 0.68)
        - 0.09 * _gauss(x, y, 0.0, 152.28, 1.40, 0.18)
        + 0.24 * _gauss(x, y, 0.0, 150.35, 1.85, 0.82)
    )


def chibi_face_z(x, y):
    w, f, b = np.moveaxis(SK(clip(y, 149.0, 173.3)), -1, 0)
    co = np.sqrt(clip(1.0 - (x / np.maximum(w, 1e-4)) ** 2, 0.0, 1.0))
    return 0.5 * (b + f) + 0.5 * (f - b) * co + chibi_relief(x, y) * co


def eyelid_delta(v, layer):
    """Smooth blink closure for large chibi eyes."""
    x, y, z = (100.0 * v).T
    u = clip((abs(x) - 1.48) / 4.74, 0.0, 1.0)
    base = 156.42 + 0.72 * ((u - 0.44) * 1.6) ** 2 + 0.42 * u
    if layer == 'lashes':
        centers = np.repeat(y.reshape(-1, 3)[:, 1], 3)
        base = base + (y - centers) * 0.84
    target = chibi_face_z(x, base) + (0.28 if layer == 'lashes' else 0.08)
    return vec(base - y, target - z) * 0.01


def _face_stroke(obj, keys, color, lift=0.22, steps=20, mat='lashes'):
    x, y, w = path(keys, steps).T
    y = y[:, None] + w[:, None] * np.array([-1.0, 0.0, 1.0])
    x = np.broadcast_to(x[:, None], y.shape)
    p = vec(x, y, chibi_face_z(x, y) + lift)
    surface(obj, p, color, 'Head', mat, flip=x[-1, 0] > x[0, 0])


def head(obj):
    """High-resolution porcelain chibi head with large expressive amber eyes and lotus huadian."""
    u, v = grid(116, 92)
    y = np.interp(v, [0.0, 0.14, 0.36, 0.62, 0.84, 1.0], [149.0, 152.2, 156.2, 161.2, 167.2, 173.3])
    a = (u - 0.5) * TAU
    a -= 0.52 * sin(a)
    w, f, b = np.moveaxis(SK(y), -1, 0)
    x = w * sin(a)
    z = 0.5 * (b + f) + 0.5 * (f - b) * cos(a) + chibi_relief(x, y) * np.maximum(0.0, cos(a))

    # Map frontal hemisphere cleanly onto xian-face.res; map back of skull to clean neutral skin corner
    front_mask = cos(a) > -0.05
    u_face = clip(x / 22.0 + 0.5, 0.004, 0.996)
    v_face = clip((y - 148.5) / 24.8, 0.004, 0.996)
    uv = vec(np.where(front_mask, u_face, 0.06), np.where(front_mask, v_face, 0.06))
    surface(obj, vec(x, y, z), SKIN_BASE, 'Head', 'porcelain', uv, wrap=True)

    # Cute chibi ears + large luminous eyes + lush lashes
    for s in SIDES:
        oval(obj, [s * 9.42, 156.55, -0.35], [1.28, 2.02, 0.94], SKIN_EAR, 'Head', 'chibi-skin', 18, 12, rz(-0.26 * s))
        oval(obj, [s * 9.72, 156.65, 0.25], [0.76, 1.24, 0.42], SKIN_CONCHA, 'Head', 'chibi-skin', 14, 9, rz(-0.26 * s))
        oval(obj, [s * 9.65, 156.15, 0.52], [0.46, 0.62, 0.28], SKIN_EAR, 'Head', 'chibi-skin', 12, 8)
        _chibi_eye(obj, s)


def _chibi_eye(obj, s):
    u, v = grid(44, 24)
    t = u * 2.0 - 1.0
    x = s * (3.85 + 2.38 * t)
    top = ramp(u, (0.0, 157.15), (0.14, 158.85), (0.44, 159.95), (0.76, 159.92), (1.0, 158.95))
    bottom = ramp(u, (0.0, 157.15), (0.18, 156.12), (0.46, 155.82), (0.75, 156.08), (0.92, 157.35), (1.0, 158.95))
    y = bottom + (top - bottom) * v
    # Smooth convex cornea dome nesting inside the chibi orbital socket
    depth = 0.14 + 0.44 * (1.0 - t * t) * sin(pi * v)
    # Huge luminous chibi iris filling ~76% of eye opening (sweeter, less exposed sclera!)
    dx = (abs(x) - 3.65) / 1.92
    dy = (y - 157.82) / 1.94
    uv = vec(dx * s * 0.5 + 0.5, 0.5 - dy * 0.5)
    surface(obj, vec(x, y, chibi_face_z(x, y) + depth), PEARL_WHITE, 'Head', 'chibi-eye', uv, flip=s < 0)

    def stroke(points, color=LASH_DARK, lift=0.28, mat='lashes'):
        _face_stroke(obj, [(s * px, py, pw) for px, py, pw in points], color, lift, 22, mat)

    # Thick arched upper eyelash with graceful fairy outer wing
    stroke([
        (1.42, 157.12, 0.015), (2.05, 158.78, 0.15), (3.15, 159.78, 0.25),
        (4.35, 160.05, 0.31), (5.55, 159.72, 0.32), (6.24, 159.05, 0.26),
        (6.72, 159.35, 0.12), (7.10, 159.72, 0.015),
    ], LASH_DARK, 0.31)
    # Delicate upturned outer lash feather wisps
    stroke([(5.65, 159.75, 0.02), (6.28, 159.65, 0.12), (6.88, 160.15, 0.015)], LASH_DARK, 0.33)
    # Fiery crimson outer wing accent sitting cleanly along outer lash edge
    stroke([(5.45, 159.10, 0.015), (6.22, 158.95, 0.14), (6.95, 159.55, 0.10), (7.45, 159.98, 0.012)], CRIMSON_WING, 0.29)
    # Subtle lower outer lash accent
    stroke([
        (3.85, 155.82, 0.012), (4.85, 155.98, 0.075), (5.72, 156.65, 0.115),
        (6.24, 158.05, 0.13), (6.58, 159.02, 0.03),
    ], LASH_DARK, 0.27)
    # Fine warm-crimson lower corner accent line
    stroke([(1.55, 157.10, 0.008), (2.15, 156.18, 0.055), (3.10, 155.86, 0.01)], '8a3c3a', 0.22)


def _hair_lock(obj, keys, up, color=HAIR_DARK, tip_color=None, bind='Head', m=26, n=10, flat=1.0):
    """Sculpted glossy chibi hair lock with clean strand UV and smooth taper."""
    pts = path(keys, m)
    pos, rx, ry = pts[:, :3], pts[:, 3], pts[:, 4] * flat
    tan = unit(np.gradient(pos, axis=0))
    ref = np.broadcast_to(np.asarray(up, float), tan.shape).copy()
    bad = abs((tan * ref).sum(-1)) > 0.96
    if np.any(bad):
        ref[bad] = (0.0, 0.0, 1.0)
    right = unit(np.cross(tan, ref))
    out = unit(np.cross(right, tan))
    a = np.linspace(0.0, TAU, n + 1)[None, :]
    # Subtle grooved cross-section for glossy sculpted hair highlights
    rib = 1.0 + 0.08 * cos(3.0 * a)
    radial = (
        (sin(a) * rx[:, None] * rib)[..., None] * right[:, None]
        + (cos(a) * ry[:, None] * rib)[..., None] * out[:, None]
    )
    p = pos[:, None] + radial
    v = np.linspace(0.0, 1.0, m + 1)[:, None]
    u = np.linspace(0.0, 1.0, n + 1)[None, :]
    if tip_color is None:
        tip_color = color
    c = mix(color, tip_color, smooth(v) * 0.55 + 0.25 * (1.0 - cos(a)))
    surface(obj, p, c, bind, 'tress', vec(u, v), wrap=True)


def hair(obj):
    """High smooth top bun, side braids, twin snow-white center-parted bangs, and lush flowing back hair."""
    # 1. Full smooth scalp dome hugging chibi skull with soft center part & deeper nape coverage
    u, v = grid(84, 44)
    a = (u - 0.5) * TAU
    front_cut = smooth((cos(a) - 0.08) / 0.85)
    part_dip = 0.095 * exp(-(sin(a) / 0.16) ** 2) * smooth(cos(a) * 3.0)
    theta_max = 2.66 - 1.56 * front_cut + part_dip
    theta = 0.002 + (1.0 - v) * theta_max
    rx = 10.65 + 0.45 * sin(theta)
    ry = 12.15 + 0.35 * v
    rz_s = 11.45 + 0.45 * sin(theta)
    part_groove = 0.36 * exp(-(sin(a) / 0.12) ** 2) * smooth(cos(a) + 0.35) * smooth((v - 0.15) / 0.45)
    p = vec(
        rx * sin(a) * sin(theta),
        162.15 + (ry - part_groove) * cos(theta),
        -0.55 + rz_s * cos(a) * sin(theta),
    )
    surface(obj, p, mix(HAIR_DEEP, HAIR_DARK, 0.35 + 0.55 * v), 'Head', 'tress', vec(u * 4.0, v), wrap=True)

    # 2. Smooth glossy sculpted top bun (compact & round so full bun + crown fit generously in frame!)
    bun_c = np.array([0.0, 175.8, -2.05])
    oval(obj, bun_c, [4.65, 3.55, 4.35], HAIR_DARK, 'Head', 'tress', 36, 22)
    # Soft glossy silk-hair wrap ridges (subtle natural sheen, zero harsh rings!)
    for i in range(6):
        u_b, t_b = grid(12, 26)
        ang = (t_b * 0.85 + i / 6.0) * TAU
        yy = (t_b * 2.0 - 1.0) * 3.35
        rad = np.sqrt(clip(1.0 - (yy / 3.65) ** 2, 0.05, 1.0)) * 4.68
        rib = 0.14 * (1.0 - 0.78 * (yy / 3.65) ** 4)
        px = (rad + cos(TAU * u_b) * rib) * sin(ang)
        pz = (rad * 0.94 + cos(TAU * u_b) * rib) * cos(ang)
        py = yy + sin(TAU * u_b) * 0.16 * (1.0 - 0.78 * (yy / 3.65) ** 4)
        p_coil = vec(bun_c[0] + px, bun_c[1] + py, bun_c[2] + pz)
        surface(obj, p_coil, mix(HAIR_DEEP, HAIR_DARK, 0.62 + 0.24 * cos(TAU * u_b)), 'Head', 'tress', vec(u_b, t_b), wrap=True)

    # Sleek base wrap anchoring the bun smoothly to the crown
    u_r, v_r = grid(36, 8)
    ang_r = (u_r - 0.5) * TAU
    p_ring = vec(
        (4.45 + 0.30 * sin(pi * v_r)) * sin(ang_r),
        172.2 + 1.35 * v_r,
        -1.90 + (4.15 + 0.30 * sin(pi * v_r)) * cos(ang_r),
    )
    surface(obj, p_ring, HAIR_DEEP, 'Head', 'tress', vec(u_r * 2.0, v_r), wrap=True)

    # 3. Twin symmetrical 3D side braids nestled directly ON the scalp surface (zero floating beads!)
    for s in SIDES:
        braid_path = path([
            (s * 7.4, 164.8, 6.2),
            (s * 9.8, 163.8, 2.2),
            (s * 9.9, 165.4, -2.6),
            (s * 8.1, 168.8, -6.6),
            (s * 4.2, 172.2, -6.2),
        ], 30)
        for k in range(len(braid_path) - 1):
            pt = braid_path[k]
            sign = 1.0 if k % 2 == 0 else -1.0
            off = np.array([s * 0.12, sign * 0.24, 0.08])
            oval(
                obj, pt + off, [0.58, 0.48, 0.84],
                HAIR_DARK if k % 2 == 0 else HAIR_DEEP,
                'Head', 'tress', 10, 7, rz(s * (0.48 if k % 2 == 0 else -0.48)),
            )

    # 4. SIGNATURE FEATURE: Twin symmetrical silky silver-white front bangs emerging seamlessly from center part!
    for s in SIDES:
        # Primary plump silver-white bang: tucked seamlessly at center part (r=0.14 -> 1.42 -> tapered tip!)
        _hair_lock(
            obj,
            [
                (s * 0.12, 169.4, 8.35, 0.16, 0.14),
                (s * 1.15, 168.8, 9.85, 1.05, 0.68),
                (s * 3.45, 167.8, 10.65, 1.48, 0.84),
                (s * 6.35, 165.0, 10.05, 1.52, 0.84),
                (s * 8.45, 160.4, 8.45, 1.24, 0.72),
                (s * 9.15, 155.4, 6.65, 0.78, 0.48),
                (s * 8.65, 151.2, 5.75, 0.10, 0.08),
            ],
            (s * 0.62, 0.24, 0.74),
            color='e3e8f2', tip_color='b7c0d4', bind='Head', m=34, n=12,
        )
        # Inner luminous silver-white ribbon adding crisp multi-strand flow
        _hair_lock(
            obj,
            [
                (s * 0.08, 168.6, 8.65, 0.12, 0.10),
                (s * 2.25, 167.0, 10.45, 0.72, 0.46),
                (s * 4.85, 164.2, 9.95, 0.68, 0.42),
                (s * 7.15, 160.0, 8.65, 0.46, 0.30),
                (s * 7.75, 155.8, 7.35, 0.08, 0.06),
            ],
            (s * 0.55, 0.22, 0.80),
            color='eef1f8', tip_color='cfd6e6', bind='Head', m=28, n=10,
        )

        # 5. Sweeping dark obsidian outer bangs tucked seamlessly into the center part (ZERO blunt cylinder caps!)
        _hair_lock(
            obj,
            [
                (s * 0.18, 170.6, 7.85, 0.18, 0.15),
                (s * 1.95, 170.4, 9.25, 1.38, 0.85),
                (s * 4.85, 169.0, 9.65, 1.95, 1.15),
                (s * 8.05, 165.6, 8.55, 2.08, 1.18),
                (s * 10.15, 160.2, 6.25, 1.72, 1.02),
                (s * 10.35, 153.8, 4.55, 1.12, 0.72),
                (s * 9.35, 148.0, 4.05, 0.14, 0.10),
            ],
            (s * 0.80, 0.18, 0.55),
            color=HAIR_DARK, tip_color=HAIR_DEEP, bind='Head', m=34, n=12,
        )
        # Plush curved side temple hair sweeping smoothly back above the ears (tucked cleanly into crown!)
        for j in range(3):
            y_off = j * 1.45
            _hair_lock(
                obj,
                [
                    (s * (0.45 + 0.3 * j), 171.4 - y_off * 0.3, 6.8 - j * 0.8, 0.20, 0.16),
                    (s * (4.2 + 0.6 * j), 170.2 - y_off * 0.4, 6.2 - j * 1.0, 1.42, 0.88),
                    (s * (8.4 + 0.4 * j), 167.2 - y_off * 0.5, 3.6 - j * 1.2, 1.75, 1.05),
                    (s * (10.2 + 0.1 * j), 162.4 - y_off * 0.5, -0.6 - j * 1.2, 1.55, 0.92),
                    (s * (8.8 - 0.4 * j), 156.8 - y_off * 0.3, -5.6 - j * 1.0, 1.12, 0.72),
                    (s * (6.8 - 0.4 * j), 151.6, -8.2 - j * 0.6, 0.22, 0.18),
                ],
                (s * 0.90, 0.15, -0.28),
                color=HAIR_DARK, tip_color=HAIR_DEEP, bind='Head', m=28, n=10,
            )
        # Soft dark cheek-framing side tresses curving gracefully down past the jaw
        _hair_lock(
            obj,
            [
                (s * 8.6, 162.4, 3.4, 0.32, 0.24),
                (s * 10.2, 155.8, 2.5, 1.28, 0.82),
                (s * 10.0, 149.4, 1.8, 1.02, 0.66),
                (s * 9.0, 144.2, 2.2, 0.12, 0.08),
            ],
            (s * 0.88, 0.0, 0.45),
            color=HAIR_DARK, tip_color=HAIR_DEEP, bind='Head', m=24, n=10,
        )

    # 6. Lush organic kink-free long flowing back hair (zero flat curtain! pure layered sculpted locks!)
    back_weights = [(110, 'Ends'), (134, 'Mane'), (164, 'Mane'), (170, 'Head')]

    # Inner deep-layer broad overlapping locks (fills volume naturally with staggered pointed U-tips!)
    n_inner = 13
    for i in range(n_inner):
        k = (i / (n_inner - 1)) * 2.0 - 1.0
        ang = k * 1.08
        sx = sin(ang)
        cz = cos(ang)
        u_len = 12.0 * (1.0 - 0.55 * (k * k)) + 2.5 * sin(i * 1.9)
        keys = [
            (sx * 7.2, 161.0, -5.8 - cz * 3.8, 0.95, 0.65),
            (sx * 10.2, 151.0, -7.2 - cz * 6.0, 2.75, 1.32),
            (sx * 13.6, 139.0, -8.5 - cz * 7.2, 3.05, 1.38),
            (sx * 16.4, 126.0 - u_len * 0.45, -9.2 - cz * 7.5, 2.65, 1.15),
            (sx * 18.2, 114.0 - u_len * 0.85, -8.8 - cz * 7.0, 1.55, 0.72),
            (sx * 19.2, 105.0 - u_len, -8.0 - cz * 6.4, 0.14, 0.08),
        ]
        _hair_lock(
            obj, keys, (sx * 0.55, 0.10, -cz),
            color=HAIR_DEEP, tip_color='0e0f18',
            bind=back_weights, m=30, n=10,
        )

    # Outer sculpted glossy wave locks draped seamlessly over the inner volume
    n_back = 18
    for i in range(n_back):
        k = (i / (n_back - 1)) * 2.0 - 1.0
        ang = k * 1.18
        sx = sin(ang)
        cz = cos(ang)
        wave = 2.4 * sin(i * 1.45)
        flare = 1.0 + 0.24 * abs(k)
        layer_z = -1.5 * (i % 2)
        len_var = 10.5 * (1.0 - 0.50 * (k * k)) + 3.0 * cos(i * 2.1)
        keys = [
            (sx * 7.8, 162.8, -6.2 - cz * 4.8, 0.55, 0.42),
            (sx * 10.8, 152.5, -8.0 - cz * 7.4 + layer_z * 0.3, 2.15, 1.12),
            (sx * 14.0 * flare + wave * 0.3, 141.0, -9.5 - cz * 8.8 + layer_z, 2.30, 1.15),
            (sx * 17.0 * flare + wave * 0.7, 129.0 - len_var * 0.4, -10.5 - cz * 9.4 + layer_z, 1.95, 0.98),
            (sx * 19.8 * flare + wave * 1.0, 118.0 - len_var * 0.8, -10.2 - cz * 9.0 + layer_z * 0.6, 1.20, 0.68),
            (sx * 21.5 * flare + wave * 1.2, 108.5 - len_var, -9.4 - cz * 8.2, 0.14, 0.08),
        ]
        _hair_lock(
            obj, keys, (sx * 0.62, 0.12, -cz),
            color=HAIR_DARK if i % 2 == 0 else '161722',
            tip_color=HAIR_DEEP,
            bind=back_weights, m=32, n=10,
        )

    # Graceful flowing outer silhouette waves visible behind the shoulders from front view
    for s in SIDES:
        for j in range(3):
            fk = j / 2.0
            keys = [
                (s * (8.4 - 0.6 * fk), 160.5 - 1.0 * fk, -5.8 - 1.8 * fk, 0.55, 0.42),
                (s * (12.4 + 1.0 * fk), 149.5 - 1.2 * fk, -7.8 - 1.8 * fk, 1.95, 1.05),
                (s * (16.8 + 1.8 * fk), 137.5 - 1.8 * fk, -9.6 - 1.5 * fk, 2.05, 1.08),
                (s * (21.2 + 2.5 * fk), 126.5 - 2.6 * fk, -10.4 - 1.0 * fk, 1.55, 0.88),
                (s * (24.4 + 3.0 * fk), 116.5 - 3.2 * fk, -9.4 - 0.6 * fk, 0.16, 0.10),
            ]
            _hair_lock(obj, keys, (s * 0.82, 0.14, -0.52), color=HAIR_DARK, tip_color=HAIR_DEEP, bind=back_weights, m=30, n=10)


def pins(obj):
    """Delicate filigree golden lotus tiara with emerald-jade cabochon, curved hairpin with pearl tassels, and earrings."""
    # 1. Delicate compact filigree golden lotus crown perched cleanly at front base of top bun
    cx, cy, cz = 0.0, 173.0, 2.05
    base_arc = path([
        (-4.2, 172.4, 0.2), (-2.4, 172.7, 1.85), (0.0, 172.9, 2.38),
        (2.4, 172.7, 1.85), (4.2, 172.4, 0.2),
    ], 22)
    tube(obj, base_arc, 0.26, GOLD_MAIN, 'Head', 'gold', 8)
    tube(obj, base_arc + np.array([0.0, 0.34, 0.08]), 0.15, GOLD_DEEP, 'Head', 'gold', 7)

    # Central emerald-jade oval cabochon set in ornate golden bezel + pointed lotus halo arch
    oval(obj, [cx, cy + 1.12, cz + 0.36], [0.98, 1.32, 0.52], GOLD_MAIN, 'Head', 'gold', 16, 12)
    oval(obj, [cx, cy + 1.12, cz + 0.54], [0.74, 1.08, 0.46], JADE_MAIN, 'Head', 'jade', 16, 12)

    # Central gothic-lotus filigree flame arch framing the jade cabochon (peaking cleanly at y = 176.2!)
    for s in SIDES:
        # Primary central lotus arch
        arch1 = path([
            (s * 0.95, 172.9, 2.35),
            (s * 1.48, 174.1, 2.38),
            (s * 1.15, 175.3, 2.30),
            (0.0, 176.25, 2.22),
        ], 18)
        tube(obj, arch1, 0.22, GOLD_MAIN, 'Head', 'gold', 7)
        # Inner filigree curl
        arch1_in = path([
            (s * 0.72, 173.0, 2.40),
            (s * 1.08, 174.0, 2.44),
            (s * 0.75, 174.9, 2.36),
            (0.0, 175.65, 2.30),
        ], 14)
        tube(obj, arch1_in, 0.14, GOLD_DEEP, 'Head', 'gold', 6)

        # Flanking flame-petal scroll arch (mid)
        arch2 = path([
            (s * 1.45, 172.8, 2.20),
            (s * 2.55, 173.9, 1.92),
            (s * 2.90, 175.0, 1.72),
            (s * 2.05, 175.4, 1.98),
            (s * 1.32, 174.4, 2.22),
        ], 18)
        tube(obj, arch2, 0.20, GOLD_MAIN, 'Head', 'gold', 7)
        # Outer sweeping cloud-wing scroll arch
        arch3 = path([
            (s * 2.65, 172.6, 1.65),
            (s * 3.85, 173.4, 1.05),
            (s * 4.35, 174.3, 0.62),
            (s * 3.45, 174.4, 1.15),
            (s * 2.55, 173.6, 1.72),
        ], 16)
        tube(obj, arch3, 0.18, GOLD_MAIN, 'Head', 'gold', 7)
        # Tiny golden pearl finials on the crown peaks
        oval(obj, [s * 2.90, 175.15, 1.72], [0.22, 0.22, 0.22], GOLD_MAIN, 'Head', 'gold', 8, 6)
        oval(obj, [s * 4.38, 174.40, 0.62], [0.19, 0.19, 0.19], GOLD_MAIN, 'Head', 'gold', 8, 6)
    oval(obj, [0.0, 176.42, 2.22], [0.26, 0.28, 0.26], GOLD_MAIN, 'Head', 'gold', 8, 6)

    # 2. Horizontal golden hairpin bar piercing cleanly through bun base with ornate scrolled finials
    pin_rod = path([(-10.4, 173.2, -1.2), (-5.0, 173.4, -1.3), (0.0, 173.4, -1.4), (5.0, 173.4, -1.3), (10.4, 173.2, -1.2)], 24)
    tube(obj, pin_rod, 0.20, GOLD_MAIN, 'Head', 'gold', 8)
    for s in SIDES:
        curl = path([
            (s * 9.8, 173.2, -1.2),
            (s * 11.2, 173.6, -1.1),
            (s * 11.8, 174.6, -1.0),
            (s * 11.0, 175.3, -1.0),
            (s * 10.3, 174.7, -1.05),
        ], 14)
        tube(obj, curl, 0.18, GOLD_MAIN, 'Head', 'gold', 7)
        oval(obj, [s * 10.6, 173.15, -1.2], [0.34, 0.34, 0.34], GOLD_MAIN, 'Head', 'gold', 8, 6)

        # Dangling jade & triple-pearl bead tassels
        ax, ay, az = s * 10.6, 172.85, -1.1
        tube(obj, path([(ax, ay, az), (ax, ay - 2.0, az)], 6), 0.085, GOLD_MAIN, 'Head', 'gold', 6)
        oval(obj, [ax, ay - 2.15, az], [0.58, 0.62, 0.58], JADE_MAIN, 'Head', 'jade', 12, 9)
        oval(obj, [ax, ay - 1.58, az], [0.29, 0.16, 0.29], GOLD_MAIN, 'Head', 'gold', 8, 6)
        oval(obj, [ax, ay - 2.72, az], [0.29, 0.16, 0.29], GOLD_MAIN, 'Head', 'gold', 8, 6)

        for dx, dz, length in [(-0.38, 0.24, 4.9), (0.0, 0.0, 5.8), (0.38, -0.22, 4.5)]:
            strand_pts = path([
                (ax + s * dx * 0.38, ay - 2.85, az + dz * 0.38),
                (ax + s * (dx * 1.2 + 0.30), ay - 2.85 - length * 0.5, az + dz * 1.0),
                (ax + s * (dx * 1.65 + 0.65), ay - 2.85 - length, az + dz * 1.3),
            ], 9)
            tube(obj, strand_pts, 0.055, GOLD_DEEP, 'Head', 'gold', 5)
            for pt in strand_pts[1:-1]:
                oval(obj, pt, [0.21, 0.22, 0.21], PEARL_WHITE, 'Head', 'gold', 7, 5)
            end = strand_pts[-1]
            oval(obj, end + np.array([0.0, 0.32, 0.0]), [0.21, 0.28, 0.21], JADE_MAIN, 'Head', 'jade', 7, 5)
            oval(obj, end - np.array([0.0, 0.38, 0.0]), [0.19, 0.48, 0.14], GOLD_MAIN, 'Head', 'gold', 7, 5)

        # 3. Matching small jade-and-pearl drop earrings under each chibi ear lobe
        ex, ey, ez = s * 9.55, 154.65, 0.35
        oval(obj, [ex, ey, ez], [0.22, 0.22, 0.22], GOLD_MAIN, 'Head', 'gold', 8, 6)
        tube(obj, path([(ex, ey, ez), (ex, ey - 2.45, ez)], 6), 0.07, GOLD_MAIN, 'Head', 'gold', 5)
        oval(obj, [ex, ey - 0.90, ez], [0.34, 0.42, 0.34], JADE_MAIN, 'Head', 'jade', 10, 8)
        oval(obj, [ex, ey - 2.25, ez], [0.40, 0.60, 0.40], PEARL_WHITE, 'Head', 'gold', 10, 8)


def top(obj):
    """Layered Xianxia Hanfu bodice: ivory cream cross-collar inner robe + embroidered midnight-navy outer robe."""
    # 1. Inner cream cross-collar zhongyi torso (Q4 ivory damask)
    u, v = grid(56, 34)
    a = (u - 0.5) * TAU
    y = 99.5 + 44.2 * v
    p_inner = fit(a, y, 0.88)
    # Map cleanly into Q4 [0.54..0.96, 0.54..0.96]
    uv_q4 = vec(0.54 + 0.42 * u, 0.54 + 0.42 * v)
    surface(obj, p_inner, mix(CREAM_SHADE, CREAM_SILK, 0.48 + 0.35 * v + 0.15 * cos(a)), CORE, 'brocade', uv_q4, wrap=True)

    # Cream right-over-left overlapping inner collar strips (V-neck cross-collar!)
    for s in SIDES:
        uc, vc = grid(12, 26)
        yc = 113.5 + 30.2 * vc
        # Diagonal V-neck crossover bands
        ac = s * (0.48 - 0.85 * vc + 0.12 * sin(pi * vc) + (uc - 0.5) * 0.28)
        gap = 1.25 + (0.28 if s > 0 else 0.0)
        pc = fit(ac, yc, gap)
        uv_c = vec(0.56 + 0.36 * uc, 0.56 + 0.36 * vc)
        surface(obj, pc, mix(CREAM_SHADE, CREAM_SILK, 0.68 + 0.25 * uc), CORE, 'brocade', uv_c, flip=s < 0)
        tube(obj, pc[:, 0], 0.11, GOLD_MAIN, CORE, 'gold', 6)
        tube(obj, pc[:, -1], 0.11, GOLD_MAIN, CORE, 'gold', 6)

    # 2. Outer midnight-navy embroidered Hanfu bodice opening in a deep V at front chest
    u, v = grid(68, 36)
    # Angle sweeps from front-right V-edge around the back to front-left V-edge
    v_open = 0.08 + 0.58 * (v ** 1.12)
    a_span = TAU - 2.0 * v_open
    a_outer = v_open + u * a_span
    # Normalize angle to [-pi, pi]
    a_outer = (a_outer + pi) % TAU - pi
    y_outer = 99.5 + 44.0 * v
    p_outer = fit(a_outer, y_outer, 1.48 + 0.22 * sin(pi * v))
    # Map upper bodice onto Q3 [0.04..0.46, 0.54..0.96] (shoulder filigree near top!)
    uv_q3 = vec(0.04 + 0.42 * u, 0.62 + 0.34 * v)
    c_navy = mix(NAVY_DEEP, NAVY_MAIN, 0.55 + 0.32 * v + 0.12 * cos(6.0 * a_outer))
    surface(obj, p_outer, c_navy, CORE, 'brocade', uv_q3)

    # Sculpted navy-and-gold outer lapel bands framing the V-opening cleanly
    for s in SIDES:
        ul, vl = grid(14, 30)
        yl = 104.5 + 39.2 * vl
        al = s * (0.06 + 0.56 * (vl ** 1.12) + (ul - 0.5) * 0.24)
        pl = fit(al, yl, 1.85 + (0.24 if s > 0 else 0.0))
        uv_l = vec(0.06 + 0.38 * ul, 0.56 + 0.38 * vl)
        surface(obj, pl, mix(NAVY_DEEP, NAVY_MAIN, 0.62 + 0.25 * ul), CORE, 'brocade', uv_l, flip=s < 0)
        # Double gleaming golden lapel borders
        tube(obj, pl[:, 0], 0.175, GOLD_MAIN, CORE, 'gold', 7)
        tube(obj, pl[:, -1], 0.145, GOLD_MAIN, CORE, 'gold', 6)

    # Neat navy collar back-rim piping
    back_u = np.linspace(-0.72, 0.72, 26)
    back_a = pi + back_u * pi * 0.62
    back_p = fit(back_a, np.full_like(back_a, 143.4), 1.65)
    tube(obj, back_p, 0.18, GOLD_MAIN, CORE, 'gold', 7)


def sleeves(obj):
    """Wide dramatic flared Xianxia Hanfu sleeves with ivory inner lining and vermilion+gold cuff embroidery."""
    for s in SIDES:
        bind = limb(s)
        u, v = grid(40, 24)
        a = (u - 0.5) * TAU
        # Wide lower bell drape hanging below forearm/wrist while keeping hands cleanly visible
        drop = (1.0 - cos(a)) * 0.5
        y_low = 89.2 - 19.5 * (drop ** 0.88)
        y = y_low + (142.2 - y_low) * v
        t = smooth((123.0 - y) / 34.0)
        pad = 1.05 + (1.0 + 0.14 * sin(8.0 * a)) * (t ** 1.15) * 5.65
        p = wrap(ARMS, s, a, clip(y, 85.5, 142.1), pad)
        p[:, :, 1] = y
        p[:, :, 0] += s * t * (2.35 + drop * 0.95)
        p[:, :, 2] -= drop * (3.5 + 12.5 * t) * smooth((142.0 - y) / 10.0)

        # Exterior navy brocade mapped to Q3 [0.03..0.47, 0.52..0.97] (cuff band at v=0 -> y=0.52!)
        uv_ext = vec(0.03 + 0.44 * u, 0.52 + 0.44 * v)
        c_ext = mix(NAVY_DEEP, NAVY_MAIN, clip(0.54 + 0.30 * v + 0.12 * cos(6.0 * a), 0.0, 1.0))
        surface(obj, p, c_ext, bind, 'brocade', uv_ext, wrap=True)

        # Warm ivory-cream inner cuff lining visible inside the wide flared bell opening
        p_in = p[:10].copy()
        # Slightly shrink inner lining radially inward toward sleeve center so zero Z-fighting
        center_line = p_in.mean(axis=1, keepdims=True)
        p_in = center_line + (p_in - center_line) * 0.94
        uv_in = vec(0.55 + 0.40 * u[:10], 0.55 + 0.40 * v[:10])
        surface(obj, p_in, mix(CREAM_SHADE, CREAM_SILK, 0.65), bind, 'brocade', uv_in, wrap=True, flip=True)

        # Sculpted golden piping along cuff rim & upper embroidered cuff border
        tube(obj, p[0], 0.24, GOLD_MAIN, bind, 'gold', 7, front=(0, 1, 0))
        tube(obj, p[5], 0.15, GOLD_MAIN, bind, 'gold', 6, front=(0, 1, 0))

        # Smooth shoulder cap closing the deltoid seam cleanly into the bodice
        u_cap, v_cap = grid(30, 8)
        a_cap = (u_cap - 0.5) * TAU
        q = wrap(ARMS, s, a_cap, 137.4 + v_cap * 4.8, 1.18 + 0.14 * sin(6.0 * a_cap))
        uv_cap = vec(0.05 + 0.38 * u_cap, 0.84 + 0.12 * v_cap)
        surface(obj, q, mix(NAVY_DEEP, NAVY_MAIN, 0.65 + 0.15 * v_cap), bind, 'brocade', uv_cap, wrap=True)
        b = np.linspace(0.0, 1.0, 6)[:, None, None]
        tip = np.array([s * 15.6, 142.8, 0.15])
        cap = q[-1][None] * (1.0 - b) + tip * b
        cap[:, :, 1] += 0.32 * sin(pi * b[:, :, 0])
        surface(obj, cap, NAVY_MAIN, bind, 'brocade', np.broadcast_to(vec(0.10, 0.90), (*cap.shape[:2], 2)), wrap=True)


def _chibi_drape(a, y, offset=0.0, flare=1.0):
    """Full cute A-line flared chibi Hanfu skirt silhouette."""
    a, y = np.broadcast_arrays(a, y)
    k = clip((105.0 - y) / 80.0, 0.0, 1.15)
    # Lush A-line flare that reads unmistakably chibi and graceful
    folds = (1.65 * sin(22.0 * a + 0.7 * k) + 0.42 * cos(44.0 * a)) * smooth(2.2 * k)
    radius = 15.2 + (30.5 * flare) * k - 3.6 * (k * k) + folds + offset
    depth = 11.4 + (27.5 * flare) * k - 2.4 * (k * k) + folds * 0.85 + offset
    return vec(radius * sin(a), y, depth * cos(a) - 1.8 * k)


def skirt(obj):
    """Layered chibi Hanfu skirt: pleated cream brocade underskirt + navy split panels + golden phoenix front tabard."""
    # 1. Full pleated ivory-cream brocade underskirt (Q4 damask, hovering cleanly above ankles)
    u, v = grid(132, 24)
    a = (u - 0.5) * TAU
    hem_y = 25.2 + 1.85 * cos(a) + 1.55 * sin(22.0 * a)
    y = hem_y + (104.5 - hem_y) * v
    p_under = _chibi_drape(a, y, offset=0.0, flare=1.02)
    uv_under = vec(0.53 + 0.44 * ((u * 2.0) % 1.0), 0.53 + 0.44 * v)
    pleat_shade = 0.58 + 0.34 * sin(22.0 * a + 0.7 * (1.0 - v))
    surface(obj, p_under, mix(CREAM_SHADE, CREAM_SILK, clip(pleat_shade, 0.0, 1.0)), drape_weights, 'brocade', uv_under, wrap=True)
    # Delicate gold trim around cream underskirt hem
    tube(obj, p_under[0], 0.16, GOLD_MAIN, drape_weights, 'gold', 6, front=(0, 1, 0))

    # 2. Outer midnight-navy split wrap panels (open in an inverted V at front, rich golden cloud-wave hem!)
    for s in SIDES:
        u, v = grid(64, 22)
        # Front inverted-V split opens from |a|=0.14 at waist to |a|=0.66 at lower hem, wraps all the way to back (pi)
        a_start = 0.14 + 0.54 * ((1.0 - v) ** 1.35)
        a_p = s * (a_start + u * (pi - a_start + 0.02))
        # Graceful scalloped curve along bottom hem (higher near front opening, sweeping smoothly around sides/back)
        low_y = 33.5 + 5.2 * exp(-(u / 0.24) ** 2) + 2.2 * cos(2.0 * a_p) + 0.75 * sin(22.0 * a_p)
        y_p = low_y + (104.8 - low_y) * v
        p_side = _chibi_drape(a_p, y_p, offset=2.05, flare=1.06)
        # Map to Q2 [0.52..0.98, 0.02..0.48] -> wave/cloud gold embroidery hugs bottom hem (v=0)!
        uv_q2 = vec(0.52 + 0.46 * u, 0.02 + 0.46 * v)
        c_side = mix(NAVY_DEEP, NAVY_MAIN, clip(0.56 + 0.26 * sin(22.0 * a_p) * 0.5 + 0.18 * v, 0.0, 1.0))
        surface(obj, p_side, c_side, drape_weights, 'brocade', uv_q2, flip=s < 0)
        # Gleaming gold edge piping along lower hem & front curved opening
        tube(obj, p_side[0], 0.25, GOLD_MAIN, drape_weights, 'gold', 7)
        tube(obj, p_side[:, 0], 0.22, GOLD_MAIN, drape_weights, 'gold', 7)

    # 3. Iconic front center navy tabard panel with pointed-arch lower tip & golden phoenix embroidery (Q1!)
    u, v = grid(34, 24)
    # Slightly narrower at waist, broadening gently then tapering to graceful pointed arch at bottom
    half_ang = 0.24 + 0.15 * sin(pi * (1.0 - v) * 0.72)
    a_tab = (u - 0.5) * 2.0 * half_ang
    # Pointed arch lower edge: lowest at center u=0.5 (y=29.5), rising smoothly to 39.0 at outer corners
    t_edge = abs(u - 0.5) * 2.0
    low_tab = 29.5 + 9.5 * (t_edge ** 1.65)
    y_tab = low_tab + (105.0 - low_tab) * v
    p_tab = _chibi_drape(a_tab, y_tab, offset=3.65, flare=1.09)
    # Map squarely to Q1 [0.02..0.48, 0.02..0.48] so golden rising phoenix shines right in the center!
    uv_q1 = vec(0.02 + 0.46 * u, 0.02 + 0.46 * v)
    c_tab = mix(NAVY_DEEP, NAVY_MAIN, 0.62 + 0.22 * cos(a_tab * 5.0) + 0.12 * v)
    surface(obj, p_tab, c_tab, drape_weights, 'brocade', uv_q1)
    # Double golden piping framing the entire front phoenix tabard
    tube(obj, p_tab[0], 0.27, GOLD_MAIN, drape_weights, 'gold', 7)
    tube(obj, p_tab[:, 0], 0.24, GOLD_MAIN, drape_weights, 'gold', 7)
    tube(obj, p_tab[:, -1], 0.24, GOLD_MAIN, drape_weights, 'gold', 7)


def _const_uv(p, u=-1.0, v=-1.0):
    return np.broadcast_to(np.array([u, v], dtype=float), (*p.shape[:2], 2))


def _satin_tube(obj, points, r, c, bind, n=8, front=(0, 0, 1), aspect=1.0):
    """Tube with negative UV so stylized brocade shader renders pure satin silk without atlas bleed."""
    line = np.asarray(points, dtype=float)
    tan = unit(np.gradient(line, axis=0))
    axis = np.broadcast_to(front, line.shape).copy().astype(float)
    bad = abs((tan * axis).sum(-1)) > 0.965
    if np.any(bad):
        axis[bad] = (0.0, 1.0, 0.0)
        if np.any(abs(tan[bad, 1]) > 0.99):
            axis[bad] = (1.0, 0.0, 0.0)
    right = unit(np.cross(tan, axis))
    toward = unit(np.cross(right, tan))
    a = np.linspace(0.0, TAU, n + 1)[None, :]
    radius = np.asarray(r).reshape(-1, 1)
    radial = (sin(a) * radius)[..., None] * right[:, None] + (cos(a) * radius * aspect)[..., None] * toward[:, None]
    p = line[:, None] + radial
    return surface(obj, p, c, bind, 'brocade', _const_uv(p), wrap=True)


def _satin_oval(obj, center, radii, c, bind, n=14, m=10):
    u, v = grid(n, m)
    a, b = TAU * u, pi * (v - 0.5)
    d = vec(sin(a) * cos(b), sin(b), cos(a) * cos(b))
    p = np.asarray(center) + d * radii
    return surface(obj, p, c, bind, 'brocade', _const_uv(p), wrap=True, norm=unit(d / radii))


def _satin_loft(obj, keys, c, bind, n=24, m=None):
    from shape import profile
    y = np.asarray(keys)[:, 0]
    if m:
        y = np.linspace(y[0], y[-1], m + 1)
    a = np.linspace(-pi, pi, n + 1)[None, :]
    y = y[:, None]
    rx, rzv, z, *x = profile(keys, y)
    p = vec((x[0] if x else 0.0) + rx * sin(a), y, z + rzv * cos(a))
    if callable(c):
        c = c(p, a, y)
    return surface(obj, p, c, bind, 'brocade', _const_uv(p), wrap=True)


def belt(obj):
    """Vivid crimson satin waist sash, sculpted golden lotus-cloud clasp, plump front bow, and hanging gold-trimmed ribbons."""
    # 1. Layered crimson waist sash wrapping snugly around waist (y = 100.8..109.6)
    u, v = grid(56, 14)
    a = (u - 0.5) * TAU
    y = 100.8 + 8.8 * v
    pleat = 0.26 * sin(v * 3.0 * TAU)
    p_sash = fit(a, y, 2.45 + pleat)
    c_sash = mix(CRIMSON_DEEP, CRIMSON_SASH, 0.55 + 0.35 * sin(v * 3.0 * TAU) + 0.15 * cos(a))
    surface(obj, p_sash, c_sash, CORE, 'brocade', _const_uv(p_sash), wrap=True)
    # Fine golden trim piping along top and bottom sash edges
    tube(obj, p_sash[0], 0.17, GOLD_MAIN, CORE, 'gold', 6, front=(0, 1, 0))
    tube(obj, p_sash[-1], 0.17, GOLD_MAIN, CORE, 'gold', 6, front=(0, 1, 0))

    # 2. Sculpted golden central lotus-cloud clasp buckle positioned cleanly above bow knot
    bx, by, bz = 0.0, 106.1, 12.15
    oval(obj, [bx, by, bz], [3.25, 2.30, 1.05], GOLD_MAIN, CORE, 'gold', 20, 12)
    oval(obj, [bx, by, bz + 0.52], [2.30, 1.55, 0.72], GOLD_DEEP, CORE, 'gold', 16, 10)
    oval(obj, [bx, by, bz + 0.86], [1.18, 0.88, 0.55], GOLD_MAIN, CORE, 'gold', 12, 8)
    clasp_rim = path([
        (0.0, by + 2.55, bz + 0.35), (2.85, by + 1.15, bz + 0.25), (3.55, by, bz + 0.05),
        (2.85, by - 1.15, bz + 0.25), (0.0, by - 2.55, bz + 0.35),
        (-2.85, by - 1.15, bz + 0.25), (-3.55, by, bz + 0.05), (-2.85, by + 1.15, bz + 0.25),
        (0.0, by + 2.55, bz + 0.35),
    ], 28)
    tube(obj, clasp_rim, 0.24, GOLD_MAIN, CORE, 'gold', 7)

    # 3. Perky plump 3D tied crimson front bow + graceful sweeping hanging ribbon tails
    _satin_oval(obj, [0.0, 102.6, 13.0], [1.95, 1.55, 1.35], CRIMSON_SASH, CORE, 14, 10)
    for s in SIDES:
        # Full sculptural flared bow loops framing the clasp cleanly
        bow_pts = path([
            (s * 0.9, 102.7, 13.1),
            (s * 5.2, 104.2, 14.3),
            (s * 9.4, 101.6, 13.8),
            (s * 8.6, 97.6, 13.4),
            (s * 4.4, 99.2, 13.1),
            (s * 1.0, 101.8, 12.9),
        ], 26)
        r_bow = np.interp(np.linspace(0, 1, len(bow_pts)), [0.0, 0.25, 0.50, 0.75, 1.0], [0.85, 2.05, 2.65, 1.95, 0.80])
        _satin_tube(obj, bow_pts, r_bow, CRIMSON_SASH, CORE, n=12, front=(0, 0, 1), aspect=0.40)
        tube(obj, bow_pts + np.array([0.0, 0.0, 0.52]), 0.14, GOLD_MAIN, CORE, 'gold', n=6)

        # Graceful flowing hanging crimson ribbon tail sweeping outward cleanly to reveal the golden phoenix!
        ur, vr = grid(12, 28)
        y_r = 56.5 + 45.8 * vr
        k_r = 1.0 - vr
        a_center = s * (0.08 + 0.42 * (k_r ** 0.86) + 0.06 * sin(pi * k_r * 1.4))
        w_half = 0.052 + 0.044 * (k_r ** 0.75) * (1.0 - 0.35 * smooth((k_r - 0.85) / 0.15))
        a_r = a_center + (ur - 0.5) * 2.0 * w_half
        p_rib = _chibi_drape(a_r, y_r, offset=5.45 + 0.55 * sin(pi * k_r), flare=1.10)
        c_rib = mix(CRIMSON_DEEP, CRIMSON_SASH, 0.55 + 0.35 * sin(pi * ur) + 0.10 * vr)
        surface(obj, p_rib, c_rib, drape_weights, 'brocade', _const_uv(p_rib), flip=s < 0)
        tube(obj, p_rib[:, 0], 0.13, GOLD_MAIN, drape_weights, 'gold', 6)
        tube(obj, p_rib[:, -1], 0.13, GOLD_MAIN, drape_weights, 'gold', 6)
        tube(obj, p_rib[0], 0.15, GOLD_MAIN, drape_weights, 'gold', 6)


def pendant(obj):
    """Detachable emerald-jade bi-disc pendant + crimson silk tassel anchored cleanly OUTSIDE the skirt flare."""
    # Compute all anchor coordinates directly from _chibi_drape(..., offset=6.2, flare=1.12) so ZERO skirt clipping!
    a_hip = 0.64  # Character's left front-side hip (viewer right, matching reference!)
    p_top = _chibi_drape(a_hip - 0.06, 102.5, offset=5.2, flare=1.10)
    p_bead1 = _chibi_drape(a_hip - 0.02, 95.8, offset=5.8, flare=1.11)
    p_ring = _chibi_drape(a_hip, 88.2, offset=6.4, flare=1.12)
    p_bead2 = _chibi_drape(a_hip + 0.02, 82.6, offset=6.8, flare=1.12)
    p_cap = _chibi_drape(a_hip + 0.03, 81.2, offset=6.9, flare=1.12)
    p_tas_end = _chibi_drape(a_hip + 0.06, 68.5, offset=7.2, flare=1.12)

    cord = path([p_top, p_bead1, p_ring + np.array([0.0, 3.3, 0.0])], 14)
    _satin_tube(obj, cord, 0.28, CRIMSON_SASH, drape_weights, n=7)
    oval(obj, p_bead1, [0.92, 0.96, 0.92], JADE_MAIN, drape_weights, 'jade', 12, 9)
    oval(obj, p_bead1 + np.array([0.0, 0.85, 0.0]), [0.50, 0.24, 0.50], GOLD_MAIN, drape_weights, 'gold', 8, 6)
    oval(obj, p_bead1 - np.array([0.0, 0.85, 0.0]), [0.50, 0.24, 0.50], GOLD_MAIN, drape_weights, 'gold', 8, 6)

    # Full glossy emerald-jade bi-disc torus hanging clearly outside the navy skirt panel
    u_t, v_t = grid(36, 18)
    phi = u_t * TAU
    theta = v_t * TAU
    R, r = 3.55, 1.32
    lx = (R + r * cos(theta)) * cos(phi)
    ly = (R + r * cos(theta)) * sin(phi)
    lz = r * 0.72 * sin(theta)
    rot_y = -0.58  # Tangential to left-front skirt flare
    px = p_ring[0] + lx * cos(rot_y) + lz * sin(rot_y)
    py = p_ring[1] + ly
    pz = p_ring[2] - lx * sin(rot_y) + lz * cos(rot_y)
    c_jade = mix(JADE_DEEP, JADE_MAIN, 0.58 + 0.35 * cos(theta))
    surface(obj, vec(px, py, pz), c_jade, drape_weights, 'jade', vec(u_t, v_t), wrap=True)

    # Lower jade bead + gold bell cap + lush flared crimson silk tassel
    oval(obj, p_bead2, [0.85, 0.88, 0.85], JADE_MAIN, drape_weights, 'jade', 12, 9)
    oval(obj, p_cap, [0.78, 0.52, 0.78], GOLD_MAIN, drape_weights, 'gold', 10, 7)

    ut, vt = grid(22, 14)
    at = ut * TAU
    rt = 0.62 + 1.65 * (1.0 - vt) ** 0.85 + 0.16 * sin(12.0 * at) * (1.0 - vt)
    cx_t = p_tas_end[0] + (p_cap[0] - p_tas_end[0]) * vt
    cy_t = p_tas_end[1] + (p_cap[1] - p_tas_end[1]) * vt
    cz_t = p_tas_end[2] + (p_cap[2] - p_tas_end[2]) * vt
    p_tas = vec(cx_t + rt * cos(at), cy_t, cz_t + rt * sin(at))
    surface(obj, p_tas, mix(CRIMSON_DEEP, CRIMSON_SASH, 0.55 + 0.35 * sin(12.0 * at) * 0.5 + 0.20 * vt), drape_weights, 'brocade', _const_uv(p_tas), wrap=True)


def boots(obj):
    """Cute embroidered midnight-navy Hanfu shoes/boots with exact y=0.00 cm sole contact and gold cloud trim."""
    for s in SIDES:
        foot = 'Foot' + ('L' if s == 1 else 'R')
        bind = limb(s, True)
        # Neat fitted ankle sock/boot upper (covered mostly by skirt, clean when walking)
        _satin_loft(obj, section(LEGS, 8.0, 26.0, 0.38, s, 14),
                    lambda p, a, y: mix(NAVY_DEEP, NAVY_MAIN, 0.58 + 0.25 * cos(a)),
                    bind, 24, 14)

        # Cute rounded navy cloth Hanfu shoe upper + flat sole resting at EXACT y = 0.00 cm!
        sole_keys = [
            (0.00, 2.75, 8.20, 4.72, s * 13.2),
            (0.65, 3.82, 9.45, 4.82, s * 13.2),
            (1.15, 3.92, 9.65, 4.80, s * 13.2),
        ]
        _satin_loft(obj, sole_keys, SOLE_DARK, foot, 22, 6)
        # Flat sole cap touching exact y = 0.00 cm (small inner radius avoids singular pole)
        u_s, v_s = grid(22, 6)
        a_s = u_s * TAU
        r_s = 0.02 + 0.98 * v_s
        p_cap = vec(s * 13.2 + 2.75 * r_s * sin(a_s), np.zeros_like(r_s), 4.72 + 8.20 * r_s * cos(a_s))
        surface(obj, p_cap, SOLE_DARK, foot, 'brocade', _const_uv(p_cap), wrap=True, flip=True)

        upper_keys = [
            (1.10, 3.96, 9.75, 4.80, s * 13.2),
            (3.25, 4.02, 9.85, 4.78, s * 13.2),
            (5.10, 3.65, 7.80, 3.32, s * 13.2),
            (6.80, 3.68, 5.82, 1.38, s * 13.2),
            (9.10, 3.48, 3.95, -0.25, s * 13.12),
            (10.80, 3.42, 3.85, -0.35, s * 13.08),
        ]
        _satin_loft(obj, upper_keys, lambda p, a, y: mix(NAVY_DEEP, NAVY_MAIN, 0.55 + 0.35 * cos(a)), foot, 24, 12)

        # Curved golden cloud-scroll piping hugging rounded toe vamp & ankle cuff cleanly
        toe_trim = path([
            (s * 13.2 - 3.6, 2.25, 7.6),
            (s * 13.2 - 2.6, 3.25, 11.4),
            (s * 13.2, 3.85, 14.2),
            (s * 13.2 + 2.6, 3.25, 11.4),
            (s * 13.2 + 3.6, 2.25, 7.6),
        ], 20)
        tube(obj, toe_trim, 0.18, GOLD_MAIN, foot, 'gold', 7)
        a_cuff = np.linspace(-pi, pi, 24)
        cuff = vec(s * 13.08 + 3.55 * sin(a_cuff), np.full_like(a_cuff, 10.75), -0.35 + 3.98 * cos(a_cuff))
        tube(obj, cuff, 0.19, GOLD_MAIN, foot, 'gold', 6, front=(0, 1, 0))
