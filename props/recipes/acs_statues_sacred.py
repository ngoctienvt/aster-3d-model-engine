import os
import subprocess
from pathlib import Path
import numpy as np
from recipes.acs_ritual import STONE, ray, Matrix, tau, cos, sin

NAME = 'acs_statues_sacred'
INK_MODE = True
TEXTURE = 4096
FOOTPRINT = (1, 1)
UV_ANGLE = 20


def oval(kit, center, radii, sides=12, steps=7):
    lateral, forward, height = center
    width, radius, rise = radii
    rings = []
    for angle in np.linspace(-1.42, 1.42, steps):
        rings.append((height + rise*sin(angle), lateral, forward, width*cos(angle), radius*cos(angle)))
    kit.relief_loft(rings, STONE, sides)


def pedestal(kit, name, lotus=False):
    kit.begin(name, cull=False)
    if lotus:
        kit.relief_loft([(level,0,0,width,width*.85) for level,width in
                         [(0,.565),(.04,.58),(.075,.54),(.1,.53),(.27,.665),(.315,.66),(.34,.62)]], STONE, 32)
        for step in range(14):
            angle = tau*step/14
            petal = kit.relief_loft([(level,0,offset,width,radius) for level,offset,width,radius in
                                     [(.075,.516,.04,.022),(.14,.566,.116,.055),(.222,.605,.125,.055),(.29,.65,.08,.036),(.345,.672,.008,.009)]],STONE,8)
            petal.data.transform(Matrix.Diagonal((1,.85,1,1)) @ Matrix.Rotation(angle,4,'Z'))
    else:
        for bottom, width, thickness in [(0,1.4,.075),(.075,1.34,.04),(.115,1.26,.155),(.27,1.36,.07),(.34,1.32,.028)]:
            kit.slab((0,0,bottom+thickness/2),(width,width,thickness),STONE,bevel=0)
        for side in (-1,1):
            for step in range(3):
                arc = [(side*(.012+.19*step+.18*phase),.637,.19+.044*sin(tau*phase)) for phase in np.linspace(0,1,8)]
                ray(kit,arc,.013,STONE,5)


def sage(kit, index):
    pedestal(kit,'statue_'+str(index),True)
    kit.relief_loft([(level,0,offset,width,radius) for level,offset,width,radius in
                     [(.307,0,.59,.48),(.397,0,.65,.51),(.56,0,.64,.505),(.72,0,.49,.39),(.94,-.04,.395,.295),(1.20,-.038,.372,.278),(1.39,-.03,.31,.21),(1.49,0,.156,.15)]],STONE,36,9,.044)
    for side in (-1,1):
        oval(kit,(side*.31,.205,.553),(.32,.31,.189))
        kit.relief_loft([(level,side*offset,forward,width,radius) for level,offset,forward,width,radius in
                         [(.43,.56,.09,.087,.22),(.58,.535,.12,.15,.256),(.77,.421,.145,.185,.257),(.975,.319,.15,.172,.215),(1.15,.305,.022,.144,.174),(1.32,.242,0,.138,.157),(1.41,.197,0,.086,.096)]],STONE,22,5,.07)
        ray(kit,[(side*.56,.33,.44),(side*.535,.38,.644),(side*.31,.386,.817),(side*.23,.36,1.039),(side*.129,.39,1.08)], [.018,.035,.042,.061,.076],STONE,9)
        oval(kit,(side*(.16 if index==2 else .063),.395,1.05+side*(.068 if index!=2 else 0)),(.078,.075,.082),9,5)
        oval(kit,(side*.144,0,1.594),(.034,.045,.07),8,5)
    oval(kit,(0,0,1.602),(.157,.156,.206),20,10)
    oval(kit,(0,.154,1.59),(.025,.036,.043),8,5)
    if index==1:
        kit.relief_loft([(1.701,0,0,.12,.12),(1.872,0,0,.145,.115),(1.963,0,0,.068,.059)],STONE,18,6,.12)
        ray(kit,[(-.313,0,1.716),(0,0,1.733),(.313,0,1.716)],.017,STONE)
        ray(kit,[(0,.115,1.542),(.015,.23,1.412),(.042,.318,1.242),(.032,.353,1.095)],[.095,.112,.085,.014],STONE,14)
        ray(kit,[(.047,.475,.936),(-.123,.46,1.313)],.031,STONE)
        oval(kit,(-.136,.46,1.307),(.112,.043,.068))
    elif index==2:
        oval(kit,(0,-.012,1.766),(.177,.169,.132),16)
        ray(kit,[(0,.31,1.118),(0,.429,1.118)],.186,STONE,28)
        ray(kit,[(0,.132,1.528),(0,.18,1.396)],[.071,.009],STONE,10)
    else:
        oval(kit,(0,-.035,1.714),(.169,.155,.127),16)
        oval(kit,(0,-.044,1.866),(.083,.084,.072))
        ray(kit,[(-.161,-.04,1.822),(.161,-.04,1.822)],.012,STONE)
        kit.slab((0,.507,.701),(.082,.047,.741),STONE,bevel=0)
        ray(kit,[(0,.49,.987),(0,.49,1.33)],.036,STONE)
        ray(kit,[(-.121,.501,.991),(.121,.501,.991)],.032,STONE)


def lion(kit):
    pedestal(kit,'stone_lion')
    oval(kit,(0,-.092,.844),(.436,.46,.485),18)
    oval(kit,(0,.155,1.13),(.463,.379,.422),18)
    oval(kit,(0,.221,1.548),(.381,.352,.334),18)
    oval(kit,(0,.474,1.474),(.276,.169,.149),16)
    oval(kit,(0,.599,1.541),(.104,.057,.054))
    for side in (-1,1):
        oval(kit,(side*.321,-.19,.664),(.208,.293,.302))
        ray(kit,[(side*.318,.262,1.132),(side*.323,.373,.901),(side*.312,.414,.699 if side<0 else .471)],[.167,.131,.094],STONE,12)
        oval(kit,(side*.314,.45,.733 if side<0 else .448),(.159,.184,.092))
        ray(kit,[(side*.199,.285,1.712),(side*.30,.231,1.891)],[.098,.013],STONE,10)
        for step in range(6):
            angle = -.48+step*.375
            oval(kit,(side*.37*cos(angle),.089,1.52+.325*sin(angle)),(.139,.166,.132),10,6)
        for step in range(3):
            oval(kit,(side*.314+.08*(step-1),.592,.715 if side<0 else .444),(.047,.06,.062),8,5)
    oval(kit,(-.314,.433,.523),(.16,.161,.162))
    ray(kit,[(0,-.397,.515),(.097,-.538,.623),(-.049,-.555,.799),(.053,-.484,1.007)],[.113,.116,.089,.023],STONE,10)


def build(kit):
    for index in (1,2,3):
        sage(kit,index)
    lion(kit)
    for species in ('LsDragon','LsPhoenix','LsXuanWu','LsFox','LsPanda','LsDog'):
        pedestal(kit,species+'_Carve')
        data = np.load(Path(os.environ['CARVING_SOURCE']) / (species+'.npz'))
        kit.static(data['points'],data['faces'],STONE)


def paint_static(low, folder, size):
    counts = [len(obj.data.polygons) for obj in low.values()]
    subprocess.run([os.environ['CARVING_PYTHON'],str(Path(__file__).with_name('carving_paint.py')),str(folder),str(size),*map(str,counts)],check=True)
    return folder/'mineral.png'
