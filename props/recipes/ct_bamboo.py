from nature_kit import cards, prepare_export
from math import cos, sin

NAME = 'ct_bamboo'
TEXTURE = 1024
INK_MODE = True
FOOTPRINT = (1, 1)
MAX_EAVE_OVERHANG = 0
CAGE = .018


def build(kit):
    for index, alias in enumerate('abc'):
        kit.begin(alias)
        clusters = []
        for stem in range(4):
            angle = (.78, 2.36, 3.92, 5.5)[stem] + index*.23
            height = (2.6, 2.07, 1.65, 2.35)[stem] * (1, .91, 1.11)[index]
            def point(level, spread=0, yaw=0):
                radius = .105 + level * ((.41,.09,.33,.14),(.08,.32,.12,.41),(.38,.29,.04,.19))[index][stem]
                return (radius*cos(angle)+spread*cos(yaw), radius*sin(angle)+spread*sin(yaw), height*level)
            culm = kit.tube([point(0),point(1)], [.045,.021], 'ql_bamboo', 5, 5)
            for vertex in culm.data.vertices:
                if vertex.co.z < .01:
                    vertex.co.z = 0
            for level in (.18,.36,.54,.72,.9):
                kit.tube([point(level),point(level+.012)], .053-.024*level, 'ql_wood_light', 5, 5)
            for tier, level in enumerate((.54,.72,.9)):
                yaw = angle + (1.42 if tier%2 else -1.42)
                tip = point(level+.095,.165,yaw)
                kit.tube([point(level),tip],[.021,.011],'ql_bamboo',4,4)
                clusters.append((tip,.52,6))
        cards(kit,alias,1,clusters,index+65)
