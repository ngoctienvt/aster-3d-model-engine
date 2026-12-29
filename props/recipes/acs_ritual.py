from math import sin, cos, tau
from mathutils import Matrix, Vector

STONE, DARK, JADE, GOLD, INK = 'ql_stone', 'ql_stone_dark', 'ql_jade', 'ql_gold', 'ql_iron'
RED, WHITE, WOOD, TEAL = 'ql_cinnabar', 'ql_plaster', 'ql_wood_dark', 'ql_tile'


def spin(angle):
    return Matrix.Rotation(angle, 4, 'Z')


def roundel(kit, center, radius, height, mat, count=16):
    kit.lathe([(radius*.91, 0), (radius, height*.28), (radius*.97, height*.8), (radius*.83, height)], mat, count, count, center=center)


def loop(kit, radius, level, width, mat, count=24, center=(0,0,0), turn=None):
    kit.lathe([(radius-width,level), (radius,level-width), (radius+width,level), (radius,level+width)], mat, count, count, center=center, closed=True, turn=turn)


def ray(kit, points, widths, mat, sides=7):
    kit.tube(points, widths, mat, segs_hi=sides, segs_lo=sides, subdiv_hi=1)


def compass(kit, radius, level, mat):
    for index in range(8):
        angle = index*tau/8
        for bit in range(3):
            distance = radius*(.76+.095*bit)
            broken = index & (1 << bit)
            for shift in ([-.12,.12] if broken else [0]):
                center = spin(angle) @ Vector((shift*radius,distance,level))
                kit.slab(center, (radius*(.18 if broken else .42),radius*.055,.022), mat, turn=spin(angle))


def vessel(kit, scale, lid):
    def profile(rows, material):
        kit.lathe([(radius*scale,height*scale) for radius,height in rows],material,24,24)
    for index in range(3):
        angle = index*tau/3
        ray(kit, [(sin(angle)*radius*scale,cos(angle)*radius*scale,height*scale) for radius,height in [(.55,0),(.55,.1),(.48,.26),(.57,.52)]], [scale*size for size in (.108,.092,.068,.14)], INK)
    profile([(.31,.24),(.59,.34),(.76,.58),(.77,.8),(.65,.98),(.63,1.09),(.72,1.14),(.71,1.22),(.59,1.22),(.55,1.04)], TEAL if lid else INK)
    for radius,level in [(.72,1.17),(.771,.75),(.616,.36)]:
        loop(kit,radius*scale,level*scale,.021*scale,GOLD)
    for side in (-1,1):
        ray(kit, [(side*radius*scale,0,height*scale) for radius,height in [(.68,.69),(.92,.85),(1.02,1.2),(.97,1.32),(.85,1.26),(.76,1.09)]], .052*scale, WOOD if lid else JADE)
    if lid:
        profile([(.72,1.22),(.76,1.26),(.61,1.33),(.49,1.47),(.18,1.55),(.1,1.75),(.17,1.83),(.04,1.99)],JADE)
        loop(kit,.48*scale,1.47*scale,.024*scale,GOLD)
    for index in range(8):
        angle = tau*index/8
        kit.slab((.764*scale*sin(angle),-.764*scale*cos(angle),.595*scale),(.134*scale,.045*scale,.134*scale),JADE,turn=spin(angle) @ Matrix.Rotation(.785,4,'Y'))
