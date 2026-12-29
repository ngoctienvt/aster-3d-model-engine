from math import cos, sin

TEXTURE = 1024
INK_MODE = True
FOOTPRINT = (1, 1)
CAGE = .021


def build(kit):
    for index, alias in enumerate('abc'):
        kit.begin(alias)
        for stem in range(3 + (index == 1)):
            angle = stem * 2.4 + index * 1.5
            height = (2.6, 2.07, 1.65, 2.35)[stem] * (1, .91, 1.11)[index]
            def point(level, spread=0, yaw=0):
                radius = .15 + level * (.09 + .08 * (stem % 2))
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
                for leaf in range(3):
                    direction = yaw + (leaf-1)*.88
                    east, north = .24*cos(direction), .24*sin(direction)
                    end = (tip[0]+east,tip[1]+north,tip[2]-.14+.06*leaf)
                    bend = (tip[0]+east*.42,tip[1]+north*.42,tip[2]+.018*leaf)
                    kit.tube([tip,bend,end],[.012,.058,.005], 'ql_pine' if leaf else 'ql_bamboo', 3, 3,subdiv_hi=1)
