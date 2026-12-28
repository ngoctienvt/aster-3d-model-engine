"""Twin looped chignons, hairpins and temple chains for the silk set."""
from shape import vec, SIDES, grid, mix, path, tube, surface, oval, sin, cos, pi, TAU, rz
from palette import HAIR_BASE, HAIR_SHADE, GOLD, LIGHT, BRASS, PEARL, TEAL
from ornament import rosette, blade, stone
from tresses import hair, lock
from lotus import petals


def buns(obj,fringe=None):
    hair(obj,short=True,fringe=fringe)
    for s in SIDES:
        center = [s*7.84,171.37,-4.21]
        oval(obj,center,[4.41,4.68,4.05],HAIR_BASE,'Head','hair',23,14)
        for i in range(6):
            u,t = grid(9,24)
            a = (t*1.17+i*.192)*TAU
            y = (t*2-1)*4.31
            r = 4.78-(y/4.31)**2*3.96
            x = (r+cos(TAU*u)*.79)*sin(a)
            z = (r+cos(TAU*u)*.79)*cos(a)
            p = vec((7.89+x)*s,171.22+y+sin(TAU*u)*1.14*(1.-.94*(y/4.31)**4),-4.21+z)
            surface(obj,p,mix(HAIR_SHADE,HAIR_BASE,.67+.23*cos(TAU*u)),'Head','hair',
                    vec(sin(TAU*u),t),wrap=True,flip=s<0)
        lock(obj,[(7.71*s,161.24,-3,.78,.76),(9.43*s,151.17,-4.48,2.18,1.71),
                  (9.4*s,143.62,-8.47,2.12,1.22),(10.81*s,134,-9.71,1.47,.86),
                  (9.93*s,124.17,-12.11,.02,.01)],(.9*s,0,.67),[(132,'Chest'),(144,'Mane'),(155,'Head')],m=20)
        lock(obj,[(6.17*s,163.21,-2,.81,.76),(8.19*s,151.17,-6.77,2.01,1.71),
                  (8.6*s,142.62,-9.41,1.66,1.22),(6.81*s,134.79,-11.01,1.01,.86),
                  (7.66*s,126.27,-12.11,.02,.01)],(.9*s,0,.47),[(132,'Chest'),(144,'Mane'),(155,'Head')],m=18)


def pins(obj):
    import numpy as np
    for s in SIDES:
        anchor = np.array([8.24*s,168.1,5.92])
        for i in range(3):
            line = path([(s*7.64,166.16,5.76),(s*9.69,167.37+i,4.09),
                         (s*(12.36+i),169.47+i*2,1.81)],8)
            tube(obj,line,.151,GOLD,'Head','gold',7)
            oval(obj,line[-1],[.49,.52,.51],PEARL,'Head','gold',8,6)
        for j in range(3):
            pt = [s*(8.46+.84*j),166.41+.84*j,5.71-.84*j]
            line = path([pt,[s*(10.41+j*1.21),164.46,4.9-j*1.04],
                         [s*(10.88+j*1.27),157.21+j*1.86,4.99-j*1.19]],11)
            tube(obj,line,.078,GOLD,'Head','gold',6)
            for t in line[2::3]:
                oval(obj,t,[.28,.31,.28],LIGHT,'Head','gold',7,5)
            stone(obj,line[-1],[.45,1.12,.52],'Head',(s*.58,.12,1),TEAL,sides=4)
        petals(obj,anchor,2.74,'Head')
        rosette(obj,[9.88*s,167.14,5.18],1.98,'Head',(s*.62,.1,.88))
        p = path([(s*6.96,168.77,7.04),(s*4.32,171.87,6.89),
                  (s*2.98,174.16,5.98),(s*2.09,175.29,3.96)],15)
        tube(obj,p,.179,GOLD,'Head','gold',7)
        for t in p[2::3]:
            oval(obj,t,[.31,.36,.33],LIGHT,'Head','gold',7,5)
    rosette(obj,[0,173.62,6.13],2.52,'Head',(0,.28,.91))
