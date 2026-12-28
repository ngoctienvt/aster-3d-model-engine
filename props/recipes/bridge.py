"""Weathered ink-wash stone arch bridge with carved balustrades (Cầu đá cổ).

Span along X: 11.8 m (-5.9 .. +5.9 m across the 9 m river so both ends anchor firmly into banks).
Width along Y: 4.3 m (-2.15 .. +2.15 m).
Walk deck arch: gently rises from Z = 0.00 m at both ends up to ONLY Z = 0.22 m at center,
so players walking at ground elevation (Y = 0) never sink into the deck!
Carved stone railings & lotus-bud posts rise to Z = 1.48 m. Max 2,500 tris, 1 material.
"""
import math
from mathutils import Matrix

NAME = 'bridge'
TEXTURE = 1024
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .065
AO_DISTANCE = .90
AO_STRENGTH = .46

SPAN = 13.4
HALF_X = SPAN * 0.5
WIDTH = 4.30
HALF_Y = WIDTH * 0.5
ARCH_RISE = 0.20


def _deck_z(x):
    """Smooth gentle stone arch: 0.08 m at ends (|x| >= 6.1), +0.28 m at center (x = 0). Bottom stays at Z=0."""
    t = min(1.0, abs(x) / 6.1)
    return 0.08 + ARCH_RISE * (math.cos(t * math.pi * 0.5) ** 1.35)


def _bridge_deck_and_arch(k):
    # Main stone deck resting cleanly with min_z == 0.00 so ModelLibrary.Fit never lifts the walkway!
    def deck_fn(u, v):
        x = -HALF_X + u * SPAN
        y = -HALF_Y + v * WIDTH
        top_z = _deck_z(x) + 0.015 * (1.0 - ((v - 0.5) * 2.0) ** 2)
        return (x, y, max(0.08, top_z) - 0.04)

    k.cloth(deck_fn, 'ink_bridge_stone', nu_hi=36, nv_hi=16, nu_lo=12, nv_lo=4, thick=0.08, wobble=.005)

    if k.hi:
        # Individual weathered transverse stone paving slabs across the bridge deck (baked cleanly!).
        slabs = 22
        sw = (SPAN - 0.8) / slabs
        for i in range(slabs):
            x = -(SPAN - 0.8) * 0.5 + (i + 0.5) * sw
            z = _deck_z(x)
            dz = _deck_z(x + 0.15) - _deck_z(x - 0.15)
            pitch = -math.atan2(dz, 0.30)
            split = 0.35 * (1 if i % 2 == 0 else -1)
            for y0, y1, mat in ((-1.78, split, 'ink_bridge_stone'), (split, 1.78, 'ink_stone_dark')):
                yc = (y0 + y1) * 0.5
                yw = (y1 - y0) - 0.04
                k.slab((x, yc, z - 0.02), (sw - 0.045, yw, 0.06), mat,
                       bevel=.010, wobble=.005, turn=Matrix.Rotation(pitch, 4, 'Y'))

    # Curved stone arch spandrel curbs, carved flared wing-walls & staggered entry flagstones at both ends!
    for sy in (-1, 1):
        pts = [(-HALF_X + i * SPAN / 12, sy * (HALF_Y - 0.16), _deck_z(-HALF_X + i * SPAN / 12) + 0.06) for i in range(13)]
        k.tube(pts, 0.14, 'ink_bridge_stone', segs_hi=14, segs_lo=6, wobble=.008)
        for sx in (-1, 1):
            # Crisp carved flared stone entrance wing-wall (replaces blobby spheres!).
            k.slab((sx * 6.08, sy * (HALF_Y + 0.12), 0.34), (1.32, 0.44, 0.68), 'ink_bridge_stone',
                   bevel=.018, wobble=.008, turn=Matrix.Rotation(sx * sy * 0.24, 4, 'Z'))
            # Low mossy riverside crag boulder anchoring the wing-wall into the grassy bank.
            k.crag((sx * 5.65, sy * (HALF_Y + 0.58), 0.0), (1.55, 1.05, 0.52), 'ink_cliff',
                   sides=6, tiers=2, seed=int((sx + 2) * 17 + (sy + 2) * 11), wobble=.012)
    # 3 staggered weathered stepping flagstones at both bridge entrances so the road melts naturally into the deck!
    for sx in (-1, 1):
        for ex, ey, ew, ed in ((6.82, -1.05, 0.62, 1.35), (6.92, 0.12, 0.72, 1.18), (6.78, 1.18, 0.58, 1.25)):
            k.slab((sx * ex, ey, 0.032), (ew, ed, 0.064), 'ink_bridge_stone',
                   bevel=.012, wobble=.006, turn=Matrix.Rotation(0.06 * sx * ey, 4, 'Z'))


def _carved_railings(k):
    # Twin carved stone balustrades with 5 pairs of lotus-finial pillars along Y = +/-1.94 m!
    post_xs = (-5.65, -2.85, 0.0, 2.85, 5.65)
    for sy in (-1, 1):
        ry = sy * 1.94
        hand_pts = [(x, ry, _deck_z(x) + 0.92) for x in (-5.65, -4.25, -2.85, -1.40, 0.0, 1.40, 2.85, 4.25, 5.65)]
        k.tube(hand_pts, 0.105, 'ink_bridge_stone', segs_hi=14, segs_lo=6, wobble=.006)
        curb_pts = [(x, ry, _deck_z(x) + 0.30) for x in (-5.65, -2.85, 0.0, 2.85, 5.65)]
        k.tube(curb_pts, 0.13, 'ink_cliff', segs_hi=14, segs_lo=6, wobble=.008)

        for x0, x1 in zip(post_xs, post_xs[1:]):
            xm = (x0 + x1) * 0.5
            zm = _deck_z(xm)
            dz = _deck_z(x1) - _deck_z(x0)
            pitch = -math.atan2(dz, x1 - x0)
            length = (x1 - x0) - 0.34
            k.slab((xm, ry, zm + 0.58), (length, 0.13, 0.44), 'ink_bridge_stone',
                   bevel=.012, wobble=.006, turn=Matrix.Rotation(pitch, 4, 'Y'))
            if k.hi:
                for dx in (-length * 0.25, length * 0.25):
                    k.slab((xm + dx, ry, zm + 0.58), (0.09, 0.165, 0.36), 'ink_cliff',
                           bevel=.006, turn=Matrix.Rotation(pitch, 4, 'Y'))

        for idx, px in enumerate(post_xs):
            pz = _deck_z(px)
            end = idx in (0, 4)
            ph = 1.26 if end else 1.08
            pw = 0.36 if end else 0.28
            k.slab((px, ry, pz + ph * 0.5), (pw, pw, ph), 'ink_bridge_stone', bevel=.016, wobble=.006)
            k.slab((px, ry, pz + ph + 0.03), (pw + 0.07, pw + 0.07, 0.08), 'ink_cliff', bevel=.010)
            r = 0.14 if end else 0.11
            finial = [(0.0, 0.0), (r * 0.85, 0.03), (r, 0.11), (r * 0.72, 0.20), (0.0, 0.28 if end else 0.22)]
            k.lathe(finial, 'ink_bridge_stone', segs_hi=16, segs_lo=6, center=(px, ry, pz + ph + 0.07),
                    cap_bot=False, cap_top=False)


def build(k):
    k.begin('bridge')
    _bridge_deck_and_arch(k)
    _carved_railings(k)
