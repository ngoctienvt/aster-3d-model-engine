"""Sculpted 3D Billowing Snowdrift Bank with Embedded Slate Rocks (Đụn Tuyết 3D Chân Tường).

Eliminates hard 90-degree wall-meets-floor seams (Cithrel's Fall grounding technique).
Dimensions: ~4.4 m wide x 2.1 m deep x 0.95 m tall, flat bottom at Z = 0.
"""
NAME = 'ice_snowdrift_bank'
TEXTURE = 512
STYLIZED_PBR_MODE = True
SMOOTH_NORMALS = True
CAGE = .055
AO_STRENGTH = .22
AO_TINT = (.72, .80, .95)


def build(k):
    k.begin('snowbank')
    # Sweeping asymmetric 3D wind-carved snow mounds overlapping smoothly
    k.crag((0.0, 0.0, 0.0), (4.20, 1.95, 0.92), 'ice_snow', sides=8, tiers=3, seed=11,
           lean=(0.22, -0.18), tilt_top=0.14, wobble=.022)
    k.crag((-1.35, -0.15, 0.0), (2.10, 1.45, 0.64), 'ice_snow', sides=7, tiers=2, seed=23,
           lean=(-0.12, -0.12), tilt_top=0.12, wobble=.018)
    k.crag((1.45, -0.18, 0.0), (1.95, 1.35, 0.56), 'ice_snow', sides=7, tiers=2, seed=37,
           lean=(0.15, -0.10), tilt_top=0.12, wobble=.018)
    # Chunky frosted slate stones poking naturally out of the snow drift
    o1 = k.crag((-0.72, -0.58, 0.0), (0.92, 0.72, 0.52), 'ice_granite_dark', sides=6, tiers=2, seed=51, wobble=.015)
    o2 = k.crag((1.05, -0.52, 0.0), (0.76, 0.64, 0.44), 'ice_granite', sides=6, tiers=2, seed=67, wobble=.014)
    for o in (o1, o2):
        o.data.polygons.foreach_set('use_smooth', [False] * len(o.data.polygons))
