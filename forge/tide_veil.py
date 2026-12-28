"""Two asymmetrical folded panels sharing a crown seam and centre back."""
import numpy as np
from scipy.interpolate import CubicSpline
from shape import grid, surface, mix, vec, tube, smooth, sin, cos, pi, normals, unit
from tide_wings import butterflies
from ornament import star, stone

# Front edge, facing, temple, side fall, quarter back and centre seam.
# Curve stations are in centimetres, from the point over the part to the shoulders.
CROWN = [(2.55,174.65,6.),(2.43,175.04,4.63),(2.16,175.42,2.38),
         (1.58,175.64,-.12),(.65,175.29,-3.36),(0,174.61,-6.44)]
PEARL = [
    CROWN,
    [(2.23,172.18,10.),(1.05,173.49,8.8),(-1.55,174.4,6.36),(-3.76,174.91,.52),(-2.93,174.06,-6.18),(0,173.71,-8.72)],
    [(1.34,168.4,12.68),(-.56,170.68,11.82),(-4.4,172.26,8.5),(-7.11,172.51,.87),(-5.66,171.55,-8.74),(0,171.7,-10.67)],
    [(-.86,165.15,13.5),(-2.92,167.62,12.93),(-6.31,169.85,8.9),(-8.97,169.85,.49),(-7.64,169.04,-8.85),(0,168.21,-12.18)],
    [(-4.21,162.92,13.20),(-5.45,164.54,12.41),(-8.35,166.04,8.8),(-10.55,166.54,1.03),(-8.53,165.37,-9.09),(0,164.47,-13.34)],
    [(-7.61,161.29,11.68),(-8.91,162.30,10.24),(-10.09,162.79,7.31),(-11.36,162.29,1.16),(-9.41,161.95,-9.37),(0,160.69,-13.9)],
    [(-10.51,159.68,9.51),(-11.15,160.03,8.51),(-11.48,159.6,7.02),(-12.13,158.5,.52),(-10.08,158.1,-9.78),(0,156.47,-14.18)],
    [(-11.75,156.31,8.34),(-12.26,156.42,7.27),(-12.26,156.19,4.52),(-12.41,155.19,.13),(-10.85,154.62,-10.22),(0,153.12,-14.73)],
    [(-11.53,152.78,6.44),(-12.12,153.12,5.29),(-12.55,152.53,3.14),(-12.99,151.34,-1.81),(-11.49,150.92,-10.91),(0,149.64,-15.04)],
    [(-12.91,150.22,5.11),(-12.84,150.21,4.15),(-12.97,149.34,1.66),(-13.6,147.99,-3.09),(-11.73,147.39,-11.91),(0,146.11,-15.88)],
    [(-14.84,147.87,2.13),(-14.76,147.64,.36),(-15.03,146.53,-2.87),(-15.51,144.21,-7.21),(-13.16,143.8,-12.84),(0,142.12,-16.38)],
    [(-14.39,144.46,-3.2),(-14.52,143.98,-4.3),(-15.83,142.31,-6.33),(-16.,139.33,-10.),(-13.87,138.52,-15.84),(0,134.88,-18.)],
    [(-13.13,140.65,-8.61),(-14.28,139.33,-9.25),(-16.04,140.,-11.),(-16.86,136.29,-14.),(-13.31,133.14,-17.99),(0,129.,-19.01)]
]
INDIGO = [
    CROWN,
    [(2.93,172.24,9.79),(3.24,173.32,8.45),(3.93,174.1,6.12),(4.39,174.43,.53),(3.19,173.79,-6.27)],
    [(1.5,168.,12.65),(3.66,169.29,11.7),(5.64,171.34,8.5),(7.01,172.17,.98),(5.85,171.75,-8.26)],
    [(4.47,166.85,11.21),(4.71,168.03,11.86),(6.44,169.49,8.51),(8.72,170.25,.49),(7.31,169.18,-8.81)],
    [(3.68,166.04,11.65),(5.25,166.91,11.39),(7.84,167.13,8.49),(10.03,167.34,1.63),(8.68,165.55,-9.04)],
    [(7.68,163.41,10.21),(7.42,164.87,10.44),(8.84,164.99,7.87),(11.03,164.55,1.72),(9.61,162.22,-9.4)],
    [(6.07,162.07,9.65),(7.83,162.45,9.37),(9.28,162.53,7.68),(11.46,161.42,.51),(10.28,158.48,-9.52)],
    [(8.44,159.92,8.85),(9.14,160.52,8.29),(10.46,159.79,6.53),(11.85,158.61,.25),(10.97,154.89,-10.02)],
    [(8.65,157.24,8.27),(9.35,157.47,7.83),(11.04,156.88,6.23),(12.4,155.72,-.98),(11.57,151.17,-11.2)],
    [(11.27,155.38,6.87),(11.34,155.33,6.03),(12.41,154.47,4.84),(13.19,153.05,-1.65),(12.07,148.22,-12.74)],
    [(12.93,153.12,4.47),(13.51,152.85,3.34),(13.81,151.41,.24),(14.06,149.69,-6.47),(12.99,144.69,-13.27)],
    [(12.19,151.08,1.13),(12.72,150.61,-.24),(14.23,148.05,-3.65),(15.06,145.55,-9.54),(13.53,139.83,-15.65)],
    [(11.09,149.07,-1.18),(11.99,148.15,-2.72),(14.41,145.92,-6.53),(15.78,142.98,-12.34),(14.24,136.41,-17.85)]
]
BIND = [(133,'Chest'),(144,'Neck'),(151,'Head')]


def _panel_grid(left):
    guide = np.array(PEARL if left else [CROWN]+[a+[b[-1]] for a,b in zip(INDIGO[1:],PEARL[1:])])
    u,v = grid(24,40)
    first=CubicSpline(np.linspace(0,1,len(guide)),guide,bc_type='natural')(v[:,0])
    p=CubicSpline(np.linspace(0,1,6),first,axis=1,bc_type='natural')(u[0])
    wave=sin(u*25.+v*2.4)+.64*sin(u*42.5-v*3.29)+.31*sin(u*67.+v*1.3)
    weight=smooth(v*3)*sin(pi*u)
    fold=wave*weight*(.22+.49*v**3)
    side=-1 if left else 1
    p+=vec(side*sin(pi*u),-.19,cos(pi*u))*fold[...,None]
    return p,u,v,wave,weight


def panel(obj,left,p,u,v,wave,weight,norm):
    side=-1 if left else 1
    h,w=p.shape[:2]
    if left:
        brightness=.87-.55*smooth((v-.37)*2.4)+.064*wave*weight-.24*smooth((u-.55)*2.6)
        brightness-=.24*np.exp(-((u-.28-.07*cos(11*v))/.031)**2)*smooth(v*5)
        color=mix('586ca0','dfe9ff',np.clip(brightness,.05,1))
        # Soften the contrast approaching the centre-back seam so the rear dome reads cohesive.
        color=mix(color,'435b96',.34*smooth((u-.72)/.28)*smooth((v-.08)/.25))
    else:
        brightness=np.clip(1.-v*1.26+.153*wave*weight+.11*sin(u*4.)+.14*smooth((u-.62)/.38),0,1)
        color=mix('1b265c','4aabea',brightness)
        color=mix(color,'8ee4ff',.24*brightness**3)
    # Keep the inside dark and return the two faces around the front hem.
    surface(obj,p,color,BIND,'satin',vec(u,v),flip=not left,norm=norm)
    border=p[:,0]
    if left:
        tube(obj,border,.65,'495475',BIND,'filigree',7,aspect=.32)
        tube(obj,border+[0,0,.085],.547,'a6b8da',BIND,'filigree',7,aspect=.38)
        tube(obj,border+[0,0,.25],.195,'ddf6ff',BIND,'filigree',6,aspect=.56)
        tube(obj,border+[0,0,.352],.046,'faffff',BIND,'filigree',4)
    else:
        tube(obj,border,.142,'141743',BIND,'satin',6,aspect=.91)
        tube(obj,border+[0,0,.096],.061,'4172b3',BIND,'filigree',5)
    tube(obj,p[-1],.128,'a7c6ed',BIND,'filigree',5)
    tube(obj,p[-2],.041,'83b2e8',BIND,'filigree',4)
    # A broken arc of stitching on each side of the centre seam.
    for line in range(2):
        t=np.linspace(0.,1.,16)
        col=np.rint((.775+.20*t)*(w-1)).astype(int)
        row=np.rint((.79+.125*sin(.89*pi*t)-.03*line)*(h-1)).astype(int)
        # Every stitch follows an actual point on the drape.
        nodes=np.unique(np.column_stack((col,row)),axis=0)
        nodes=nodes[np.argsort(nodes[:,0],kind='stable')]
        stitch=p[nodes[:,1],nodes[:,0]]+[0.,.01,-.15]
        tube(obj,stitch,.064 if line else .088,'7cb1de' if left else 'b8e9ff',BIND,'filigree',4)
    for uf,vf,rad in [(.70,.72,.34),(.825,.79,.64),(.925,.85,.34)]:
        j,i=round(uf*(w-1)),round(vf*(h-1))
        star(obj,p[i,j]+[0.,0.,-.2],rad,BIND,(.44*side,0,-1),'dceeff')
    if left:
        # Run delicate tailored piping along the full centre-back spine from crown to hem.
        start=max(2,round(.06*(h-1)))
        tube(obj,p[start:,-1]+[0.,0.,-.095],.077,'99cff9',BIND,'filigree',5)
        stone(obj,p[round(.915*(h-1)),-1]+[0.,0.,-.19],[.94,1.69,.39],BIND,(0,0,-1),'afedff',4)


def veil(obj):
    pl,ul,vl,wl,wtl=_panel_grid(True)
    pr,ur,vr,wr,wtr=_panel_grid(False)
    # Compute smooth welded normals across the shared centre-back spine (u=1).
    nl=normals(pl,False)
    nr=normals(pr,False)
    # surface(..., flip=not left) negates nr, so outward back normals are nl and -nr.
    seam=unit(nl[:,-1]-nr[:,-1])
    blend=smooth((ul-.78)/.22)[...,None]
    nl=unit(nl*(1.-blend)+seam[:,None]*blend)
    nr=unit(nr*(1.-blend)-seam[:,None]*blend)
    panel(obj,True,pl,ul,vl,wl,wtl,nl)
    panel(obj,False,pr,ur,vr,wr,wtr,nr)
    butterflies(obj)
