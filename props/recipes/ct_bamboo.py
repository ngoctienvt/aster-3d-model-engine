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
            height = (3.12, 2.58, 2.01, 2.85)[stem] * (1, .91, 1.11)[index]
            def point(level, spread=0, yaw=0):
                radius = .105 + level * ((.41,.09,.33,.14),(.08,.32,.12,.41),(.38,.29,.04,.19))[index][stem]
                return (radius*cos(angle)+spread*cos(yaw), radius*sin(angle)+spread*sin(yaw), height*level)
            culm = kit.tube([point(0),point(1)], [.071,.039], 'ql_bamboo', 5, 5)
            for vertex in culm.data.vertices:
                if vertex.co.z < .01:
                    vertex.co.z = 0
            for level in (.18,.36,.54,.72,.9):
                kit.tube([point(level-.013),point(level+.016)], .092-.033*level, 'ql_bark_ink', 5, 5)
                kit.tube([point(level+.016),point(level+.032)], .082-.032*level, 'ql_wheat', 5, 4)
            for tier, level in enumerate((.54,.72,.9)):
                yaw = angle + (1.42 if tier%2 else -1.42)
                tip = point(level+.095,.165,yaw)
                kit.tube([point(level),tip],[.032,.016],'ql_bamboo',4,4)
                clusters.append(((tip,yaw),.67+.052*tier,0))
        cards(kit,alias,1,clusters,index+65)
