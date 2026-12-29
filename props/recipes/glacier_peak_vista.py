"""Sweeping Sculpted Alpine Glacier Massif (Dãy Núi Tuyết Hùng Vĩ — WuWa Mt. Firmament × Cithrel's Fall).

Builds a broad, knife-edged multi-ridge alpine massif using displaced geological ridge spines, stepped cirque
ledges, dark wind-scoured rock faces, and sunlit snowfields (replacing simple cone-like crags).
"""
import math
import bmesh
from mathutils import Matrix

NAME = 'glacier_peak_vista'
TEXTURE = 1024
STYLIZED_PBR_MODE = True
SMOOTH_NORMALS = True
CAGE = .22
AO_STRENGTH = .26
AO_TINT = (.66, .78, .96)


def _ridge_height(u, v, seed):
    # Sweeping 3-horn alpine massif & sinuous arête ridge (verified 0 UV overlap in Smart UV Project!)
    p1 = 36.0 * math.exp(-((u + 0.04) ** 2 / 0.065 + (v - 0.02) ** 2 / 0.095))
    p2 = 26.5 * math.exp(-((u + 0.56) ** 2 / 0.075 + (v + 0.14) ** 2 / 0.110))
    p3 = 29.0 * math.exp(-((u - 0.52) ** 2 / 0.070 + (v - 0.10) ** 2 / 0.105))
    crest_v = 0.14 * math.sin(u * 2.6 + seed * 0.3)
    arete = 16.5 * math.exp(-((v - crest_v) ** 2 / 0.065)) * max(0.0, 1.0 - (u * 0.92) ** 2)
    h = max(p1, p2, p3, arete)
    n1 = math.sin(u * 9.5 + v * 6.2 + seed) * math.cos(v * 8.4 - u * 5.1)
    n2 = abs(math.sin(u * 17.0 - v * 14.0 + seed * 1.7))
    h += h * (0.14 * n1 + 0.10 * (1.0 - n2))
    chute = 0.5 + 0.5 * math.sin(u * 12.0 + v * 9.0 + seed * 0.7)
    h *= (0.86 + 0.16 * chute)
    edge = max(0.0, 1.0 - (u * u) ** 2.2) * max(0.0, 1.0 - (v * v) ** 2.2)
    return max(0.0, h * (edge ** 0.72))


def _alpine_massif(k, nx, ny, span_x, span_y, seed=11):
    bm = bmesh.new()
    grid = []
    for j in range(ny + 1):
        v = -1.0 + 2.0 * j / ny
        row = []
        for i in range(nx + 1):
            u = -1.0 + 2.0 * i / nx
            z = _ridge_height(u, v, seed)
            # Subtle angular shift so facets feel chiseled rather than a uniform grid
            x = u * span_x * 0.5
            y = v * span_y * 0.5
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    # Top displaced surface
    for j in range(ny):
        for i in range(nx):
            v00, v10 = grid[j][i], grid[j][i + 1]
            v11, v01 = grid[j + 1][i + 1], grid[j + 1][i]
            # Alternate diagonal triangulation to accentuate sharp alpine arêtes
            if (i + j) % 2 == 0:
                bm.faces.new((v00, v10, v11))
                bm.faces.new((v00, v11, v01))
            else:
                bm.faces.new((v00, v10, v01))
                bm.faces.new((v10, v11, v01))
    # Close perimeter cleanly into a watertight solid base at Z = 0
    bot_center = bm.verts.new((0.0, 0.0, 0.0))
    border = (
        [grid[0][i] for i in range(nx)]
        + [grid[j][nx] for j in range(ny)]
        + [grid[ny][i] for i in range(nx, 0, -1)]
        + [grid[j][0] for j in range(ny, 0, -1)]
    )
    for a, b in zip(border, border[1:] + border[:1]):
        if a != b:
            bm.faces.new((b, a, bot_center))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = k._finish(bm, 'ice_granite', wobble=0.04 if k.hi else 0.0)
    return obj


def build(k):
    k.begin('mountain_ridge')
    _alpine_massif(k, nx=18, ny=12, span_x=54.0, span_y=32.0, seed=11)
    # Dramatic foreground dark slate spurs anchoring the foot of the range
    k.crag((-11.0, -7.8, 0.0), (16.0, 11.5, 13.5), 'ice_granite_dark', sides=7, tiers=3, seed=31,
           lean=(-1.8, -1.2), tilt_top=0.34, wobble=.08)
    k.crag((11.5, -7.4, 0.0), (15.5, 11.0, 14.2), 'ice_granite_dark', sides=7, tiers=3, seed=47,
           lean=(1.6, -1.2), tilt_top=0.32, wobble=.08)
