"""Village spirit-fruit market stall (Sạp trái cây).

Footprint: counter 3.80 x 1.85 m (collision radius 1.70 m), height ~2.90 m.
Distinguished by silhouette & goods: sloped striped cloth awning with bamboo rafters,
tilted fruit display rack, 5 varied woven bamboo baskets & crate overflowing with
peaches, persimmons, jade pears, and mountain plums, hanging scale/gourd, spare ground basket.
No text painted on sign. Front faces -Y (becomes +Z toward the camera in Godot).
"""
import math
from mathutils import Matrix, Vector

NAME = 'fruit_stall'
TEXTURE = 768
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .035
AO_DISTANCE = .55
AO_STRENGTH = .42

W, D, H = 3.68, 1.66, 0.96


def _counter(k):
    # Four corner stone footing blocks at Z=0 so legs blend into cobblestone.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.stone((sx * (W * 0.46), sy * (D * 0.44), 0.055), (0.24, 0.24, 0.11),
                    'ink_stone_dark', cuts=5, seed=int((sx + 2) * 7 + (sy + 2) * 13), wobble=.005)
    # Corner and middle timber legs.
    for sx in (-1, 0, 1):
        for sy in (-1, 1):
            if sx == 0 and sy == 1:
                continue
            x = sx * (W * 0.46)
            y = sy * (D * 0.44)
            k.slab((x, y, H * 0.5), (0.13, 0.13, H - 0.04), 'ink_wood', bevel=.008, wobble=.003)

    # Recessed wooden skirt panels around front, left, right, and back.
    k.slab((0.0, -D * 0.41, 0.52), (W - 0.18, 0.08, 0.78), 'ink_wood', bevel=.006, wobble=.003)
    k.slab((0.0, D * 0.41, 0.52), (W - 0.18, 0.08, 0.78), 'ink_wood', bevel=.006)
    for sx in (-1, 1):
        k.slab((sx * (W * 0.44), 0.0, 0.52), (0.08, D - 0.18, 0.78), 'ink_wood', bevel=.006)
    if k.hi:
        # Vertical wood plank battens baked onto front/side skirt.
        for i in range(11):
            bx = -W * 0.41 + i * (W * 0.82 / 10)
            k.slab((bx, -D * 0.45, 0.52), (0.045, 0.025, 0.74), 'ink_wood_x', bevel=.004, wobble=.002)
        for z in (0.18, 0.86):
            k.slab((0.0, -D * 0.455, z), (W - 0.08, 0.04, 0.065), 'ink_wood_x', bevel=.005)

    # Thick overhanging light-wood plank countertop (3.80 x 1.85 m).
    k.slab((0.0, 0.0, H + 0.045), (3.80, 1.84, 0.10), 'ink_wood_light', bevel=.010, wobble=.004)
    if k.hi:
        for i in range(5):
            y = -0.74 + i * 0.37
            k.slab((0.0, y, H + 0.095), (3.78, 0.34, 0.025), 'ink_wood_light', bevel=.005, wobble=.003)

    # Tilted wooden fruit display rack facing the camera (-Y) so goods sit sunlit in front of the awning!
    tilt = Matrix.Rotation(math.radians(-16), 4, 'X')
    k.slab((0.0, -0.44, H + 0.13), (3.58, 0.96, 0.055), 'ink_wood_light', bevel=.006, turn=tilt)
    # Front lip rail stopping baskets from sliding off.
    k.slab((0.0, -0.92, H + 0.06), (3.64, 0.07, 0.095), 'ink_wood', bevel=.006)


def _awning_frame(k):
    # Tall back poles (Z=2.84 m) and shorter front poles (Z=2.24 m), slightly organic cant.
    for sx in (-1, 1):
        px = sx * 1.68
        # Back post
        k.tube([(px, 0.58, 0.06), (px + sx * 0.02, 0.60, 1.50), (px + sx * 0.04, 0.62, 2.84)],
               [0.078, 0.072, 0.066], 'ink_wood', segs_hi=16, segs_lo=6, wobble=.004)
        # Front post rising from counter corners
        k.tube([(px, -0.58, H + 0.02), (px - sx * 0.01, -0.60, 1.65), (px, -0.62, 2.30)],
               [0.064, 0.058, 0.054], 'ink_wood', segs_hi=14, segs_lo=6, wobble=.003)
        # Sloping side bamboo rafter (tucked cleanly under the draped cloth awning)
        k.tube([(px, 0.72, 2.78), (px, -0.72, 2.20)], [0.044, 0.040], 'ink_wood_light', segs_hi=12, segs_lo=5)
        # Knee brace at front corner
        k.tube([(px, -0.60, 1.92), (px - sx * 0.34, -0.60, 2.22)], [0.036, 0.034], 'ink_wood', segs_hi=10, segs_lo=5)

    # Top back & front horizontal bamboo beams (sitting just below cloth underside).
    k.tube([(-1.90, 0.62, 2.74), (0.0, 0.62, 2.76), (1.90, 0.62, 2.74)],
           [0.050, 0.054, 0.050], 'ink_wood_light', segs_hi=14, segs_lo=6)
    k.tube([(-1.92, -0.62, 2.20), (0.0, -0.62, 2.21), (1.92, -0.62, 2.20)],
           [0.046, 0.050, 0.046], 'ink_wood_light', segs_hi=14, segs_lo=6)
    # Blank wooden hanging plaque on front-left eave (no text!).
    k.slab((-1.16, -0.70, 1.94), (0.58, 0.04, 0.24), 'ink_wood_light', bevel=.006,
           turn=Matrix.Rotation(math.radians(-4), 4, 'Y'))
    for dx in (-0.20, 0.20):
        k.tube([(-1.16 + dx, -0.70, 2.06), (-1.16 + dx, -0.64, 2.24)], 0.012, 'ink_rope', segs_hi=8, segs_lo=4)


def _striped_awning(k):
    # 7 broad woven cloth strips alternating muted cinnabar and warm cream linen.
    # Gently sags between bamboo rafters and stops cleanly above the front fruit baskets so goods stay sunlit!
    n_strips = 7
    total_w = 3.92
    sw = total_w / n_strips
    for i in range(n_strips):
        x0 = -total_w * 0.5 + i * sw
        x1 = x0 + sw + 0.004
        mat = 'ink_cloth_cinnabar' if i % 2 == 0 else 'ink_cloth_cream'

        def canopy_fn(u, v, xa=x0, xb=x1, idx=i):
            x = xa + (xb - xa) * u
            # v=0 is back ridge (+Y), v=0.80 is front eave (-Y), v=0.80..1.0 is hanging scalloped valance flap.
            if v <= 0.80:
                t = v / 0.80
                y = 0.80 - t * 1.56
                sag = -0.050 * math.sin(t * math.pi) * (0.65 + 0.35 * math.sin(u * math.pi))
                wave = 0.016 * math.sin((idx + u) * math.pi) * math.sin(t * math.pi)
                z = 2.89 - t * 0.62 + sag + wave
            else:
                vt = (v - 0.80) / 0.20
                y = -0.76 - 0.025 * math.sin(vt * math.pi)
                scallop = 0.040 * math.sin(u * math.pi) * vt
                z = 2.27 - vt * 0.21 - scallop
            return (x, y, z)

        k.cloth(canopy_fn, mat, nu_hi=10, nv_hi=22, nu_lo=3, nv_lo=5,
                thick=0.032, detail_ripple=.008)


def _fruit_pile(k, cx, cy, cz, radius, fruit_mat, count=7, seed=0, fruit_r=0.095, tall=1.0):
    """Sculpted cluster of plump stylized fruits + 2 tiny leaf accents peeking out."""
    for i in range(count):
        if i == 0:
            fx, fy, fz = cx, cy, cz + fruit_r * 1.35 * tall
        else:
            a = 2 * math.pi * (i - 1) / (count - 1) + seed * 0.47
            rr = radius * (0.52 + 0.14 * ((i + seed) % 2))
            fx = cx + rr * math.cos(a)
            fy = cy + rr * math.sin(a)
            fz = cz + fruit_r * (0.72 + 0.24 * ((i * 3 + seed) % 2)) * tall
        # Plump lathe fruit (pointed slightly at top for peaches/pears!).
        prof = [
            (0.0, -fruit_r * 0.85 * tall),
            (fruit_r * 0.96, -fruit_r * 0.25 * tall),
            (fruit_r * 0.86, fruit_r * 0.45 * tall),
            (0.0, fruit_r * 1.02 * tall),
        ]
        k.lathe(prof, fruit_mat, segs_hi=14, segs_lo=5, center=(fx, fy, fz),
                cap_bot=False, cap_top=False,
                turn=Matrix.Rotation(0.25 * math.sin(seed + i), 4, 'X'))
    # Small green leaf sprigs tucked along the basket edge.
    for j in range(2):
        la = seed * 1.3 + j * 2.4
        lx = cx + radius * 0.65 * math.cos(la)
        ly = cy + radius * 0.65 * math.sin(la)
        k.slab((lx, ly, cz + fruit_r * 1.1), (0.14, 0.06, 0.022), 'ink_leaf', bevel=.004,
               turn=Matrix.Rotation(la, 4, 'Z') @ Matrix.Rotation(0.35, 4, 'Y'))


def _basket(k, center, r_bot, r_top, h, turn=None):
    """Closed manifold woven bamboo basket."""
    prof = [(0.0, 0.0), (r_bot, 0.0), (r_top, h * 0.85), (r_top + 0.02, h),
            (r_top - 0.02, h), (r_bot - 0.02, 0.04), (0.0, 0.04)]
    k.lathe(prof, 'ink_wicker', segs_hi=24, segs_lo=10, center=center, turn=turn, cap_bot=False, cap_top=False)


def _fruit_displays(k):
    # 5 varied baskets/crates across the sunlit tilted front display rack (super readable at 28 m!).
    rack_z = H + 0.14
    tilt = Matrix.Rotation(math.radians(-16), 4, 'X')
    # 1. Far-left wide bamboo basket: Xianxia spirit peaches
    b1 = (-1.34, -0.52, rack_z)
    _basket(k, b1, 0.22, 0.34, 0.22, tilt)
    _fruit_pile(k, b1[0], b1[1], b1[2] + 0.11, 0.25, 'fruit_peach', count=7, seed=1, fruit_r=0.105, tall=1.08)

    # 2. Mid-left deep woven basket: Golden persimmons
    b2 = (-0.66, -0.50, rack_z)
    _basket(k, b2, 0.20, 0.30, 0.24, tilt)
    _fruit_pile(k, b2[0], b2[1], b2[2] + 0.13, 0.23, 'fruit_persimmon', count=7, seed=2, fruit_r=0.095, tall=0.88)

    # 3. Center tilted wooden crate: Large pale jade pears / spirit melons!
    b3 = (0.02, -0.48, rack_z + 0.02)
    k.slab((b3[0], b3[1], b3[2] + 0.09), (0.64, 0.56, 0.18), 'ink_wood_light', bevel=.006, turn=tilt)
    _fruit_pile(k, b3[0], b3[1], b3[2] + 0.15, 0.24, 'fruit_pear', count=6, seed=3, fruit_r=0.115, tall=1.12)

    # 4. Mid-right wide woven basket: Spirit peaches
    b4 = (0.70, -0.50, rack_z)
    _basket(k, b4, 0.21, 0.32, 0.22, tilt)
    _fruit_pile(k, b4[0], b4[1], b4[2] + 0.11, 0.24, 'fruit_peach', count=7, seed=4, fruit_r=0.10, tall=1.05)

    # 5. Far-right woven basket: Deep purple mountain plums
    b5 = (1.34, -0.52, rack_z)
    _basket(k, b5, 0.19, 0.29, 0.21, tilt)
    _fruit_pile(k, b5[0], b5[1], b5[2] + 0.11, 0.22, 'fruit_plum', count=8, seed=5, fruit_r=0.085, tall=0.95)

    # Back-counter rustic wooden weighing scale & brass pan on right (+X) side.
    k.slab((1.22, 0.42, H + 0.14), (0.34, 0.24, 0.08), 'ink_wood', bevel=.005)
    k.lathe([(0.0, 0.0), (0.15, 0.04), (0.16, 0.06), (0.14, 0.06), (0.0, 0.02)],
            'old_gold', segs_hi=18, segs_lo=8, center=(1.22, 0.42, H + 0.19), cap_bot=False, cap_top=False)

    # Ground-level woven spare fruit basket nestled beside the front-left corner (within 1.7 m collision!).
    gx, gy = -1.36, -1.06
    _basket(k, (gx, gy, 0.0), 0.24, 0.33, 0.40)
    _fruit_pile(k, gx, gy, 0.34, 0.23, 'fruit_persimmon', count=5, seed=9, fruit_r=0.10, tall=0.95)

    # Hanging dried fruit gourd on front-right corner post for iconic market silhouette.
    k.tube([(1.68, -0.72, 2.06), (1.76, -0.78, 1.88)], 0.012, 'ink_rope', segs_hi=8, segs_lo=4)
    gourd_prof = [(0.0, 0.0), (0.11, 0.06), (0.12, 0.14), (0.06, 0.22), (0.085, 0.29), (0.06, 0.36), (0.0, 0.40)]
    k.lathe(gourd_prof, 'old_gold', segs_hi=18, segs_lo=8, center=(1.76, -0.78, 1.48), cap_bot=False, cap_top=False)


def build(k):
    k.begin('fruit_stall')
    _counter(k)
    _awning_frame(k)
    _striped_awning(k)
    _fruit_displays(k)
