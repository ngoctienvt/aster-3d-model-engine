"""Cultivation Together — Stylized Thanh Luc Pine Tree (1x1 tile, MultiMesh-ready).

Gnarled ink-wood trunk with 4 tiered sculpted mineral-teal canopy pads (ql_pine).
Budget: ~500-850 tris, solid geometry (no alpha overdraw at 64-tile zoom).
"""
import math

NAME = 'ct_tree_pine'
TEXTURE = 1024
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .050
AO_DISTANCE = .60
AO_STRENGTH = .44
FOOTPRINT = (1, 1)
TILE_SPAN = 1.5


def build(k):
    for index, alias in enumerate('abc'):
        k.begin(alias)
        crown(k, index)
    k.begin('stump')
    k.tube([(0,0,0),(0,0,.09),(.015,0,.32)],[.23,.17,.145],'ql_wood_dark',12,9,subdiv_hi=1)
    k.tube([(.015,0,.319),(.015,0,.33)],.127,'ql_wood_light',12,9)
    for angle in range(5):
        k.tube([(0,0,.13),(.29*math.cos(angle*1.26),.29*math.sin(angle*1.26),.034)],[.092,.031],'ql_wood_dark',6,5)


def crown(k, index):
    # Exposed root flare & gently curved shanshui pine trunk (height ~1.72m).
    k.tube([
        (0.0, 0.0, 0.0),
        (0, 0, 0.32),
        (-0.05, 0.04, 1.05),
        (0.04, 0.02, 1.89),
    ], [0.16, 0.11, 0.085, 0.055], 'ql_wood_dark', segs_hi=16, segs_lo=7, subdiv_hi=1)

    # Two asymmetric gnarled branches holding outer canopy pads.
    k.tube([(0.01, 0.0, 0.85), (0.36, -0.18, 1.08)], [0.065, 0.036], 'ql_wood_dark', segs_hi=10, segs_lo=5)
    k.tube([(-0.03, 0.03, 1.16), (-0.34, 0.22, 1.38)], [0.058, 0.032], 'ql_wood_dark', segs_hi=10, segs_lo=5)

    # 4 tiered shanshui pine canopy pads (Thanh Luc mineral-teal foliage clouds).
    k.pine_pad((0.29, -0.18, 1.04), 0.46, 0.36, 0.155, 'ql_pine', seed=11, sides=9, wobble=.003)
    k.pine_pad((-0.30, 0.20, 1.32), 0.45, 0.35, 0.145, 'ql_pine', seed=23, sides=9, wobble=.003)
    k.pine_pad((-0.14, -0.22, 1.56), 0.42, 0.32, 0.137, 'ql_pine', seed=37, sides=9, wobble=.003)
    k.pine_pad((0.05, 0.04, 1.76), 0.44, 0.35, 0.175, 'ql_pine', seed=51, sides=9, wobble=.003)

    if index:
        k.tube([(0,0,1.3),(.23,.26,1.48)],[.06,.03],'ql_wood_dark',8,5)
        k.pine_pad((.25,.28,1.45),.41,.33,.15,'ql_pine',67,9,.003)
    for side in range(3):
        yaw = side*2.08+index*.8
        k.pine_pad((.29*math.cos(yaw),.29*math.sin(yaw),1.69+.075*side),.30,.21,.112,'ql_pine',73+side,7,.002)
    for obj in k.parts[k.part]['objects']:
        for vert in obj.data.vertices:
            point = vert.co
            point.x = point.x*(1,.86,.8)[index] + (0,.10,-.15)[index]*max(0,point.z-.8)
            point.z *= (1,.84,1.21)[index]
