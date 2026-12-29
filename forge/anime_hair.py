"""Fringes built in the same bind space as the Aster head, with continuous strand UVs."""
from math import sqrt
from chignon import buns
from tresses import hair, lock

STYLES = ('anime-cascade','anime-buns','anime-bob','anime-mist','anime-plait','anime-swept')


def bang(obj, root, bend, cheek, tip, y, width, lift=0., shade=0.):
    """A raised root, rounded belly and a split, curved end on the forehead."""
    def key(x, height, z, radius, depth):
        return x,height,z*sqrt(max(.18,1-(x/9.65)**2))+lift,radius*width,depth*min(1.,width)
    control = [
        key(root*.7,174.47,2.14,.45,.48),
        key(root,172.01,7.14,.95,.87),
        key(bend,168.6,9.97,1.,.89),
        key(cheek,165.6,10.75,.84,.65),
        key(cheek*.64+tip*.36,y+(165.6-y)*.37,10.61,.43,.38),
        key(tip,y,10.19,.014,.014)]
    lock(obj,control,(1.,0.,-.105*cheek),m=23,n=12 if width>1. else 8,shade=shade)


def long_part(obj):
    # Off-centre sweep, the longer point curls back across the bridge.
    for keys in [
        (-1.3,-.4,1.1,3.43,161.2,2.38,-.14,.05),
        (-.65,2.51,4.21,5.83,160.2,1.76,-.01,.09),
        (-2.05,-3.07,-4.21,-6.,161.1,1.81,-.04,.08),
        (-1.75,-2.03,-2.68,-3.99,162.16,1.34,.19,.01),
        (-1.53,-.77,-.2,1.06,160.63,1.42,.77,-.02),
        (-1.11,.15,1.41,3.01,162.01,.54,1.06,.03),
        (-1.69,-1.03,-.71,-1.76,161.72,.47,.95,-.05),
        (-2.35,-2.64,-3.39,-4.47,163.24,.49,.92,.02),
        (-.59,1.73,3.79,6.35,162.47,.48,.97,-.07)]:
        bang(obj,*keys)
    lock(obj,[(-2.65,172.9,5.,.11,.08),(-1.54,170.7,9.46,.26,.18),
              (-1.34,166.15,11.97,.18,.135),(-.84,162.86,11.61,.14,.085),
              (.36,160.74,11.29,.08,.07),(1.35,160.23,10.62,.012,.012)],n=7)
    lock(obj,[(-2.81,173.61,2.,.42,.15),(-.91,175.65,4.1,.38,.28),
              (1.68,175.06,5.63,.21,.19),(3.55,173.,6.43,.013,.012)],(0,0,1),n=8)


def parted(obj):
    # Broad part below the central rosette. Paired tips frame the eyebrows.
    for s in [-1,1]:
        bang(obj,.8*s,2.19*s,3.55*s,6.26*s,160.8,2.26,.02,.1)
        bang(obj,.39*s,1.13*s,1.95*s,4.24*s,162.37+s*.32,1.5,.47,-.025)
        bang(obj,.68*s,1.83*s,3.67*s,5.18*s,161.78,.46,.97,-.015)
        bang(obj,.43*s,.53*s,1.32*s,2.85*s,162.87,.41,.86,.09)
    bang(obj,-.11,-.38,-.65,.49,161.31,.7,.83,-.06)
    bang(obj,.03,.28,.37,1.48,163.68,.24,1.18,.05)


def blunt(obj):
    # Short rounded bob. A broken arc instead of a straight cut.
    for i,(x,y,width) in enumerate([(-5.16,161.91,1.1),(-3.89,162.49,1.52),(-2.,162.85,1.39),
                                  (-.47,162.11,1.12),(1.16,162.68,1.4),(3.13,162.31,1.33),(4.87,161.82,1.35)]):
        bang(obj,x*.49,x*.89,x,x+.56,y,width,.15+.31*(i%2),.06*(i%2))
        bang(obj,x*.56,x*.93,x-.46,x-.36,y-.25,.26,.81+.12*(i%2),.04)
    lock(obj,[(.37,174.22,.3,.09,.09),(-1.4,176.42,2.11,.34,.21),(-3.06,176.46,3.5,.28,.22),
              (-4.22,174.13,4.38,.018,.01)],(0,0,1),n=8)


def temples(obj):
    bob = obj.name=='anime-bob'
    swept = obj.name=='anime-cascade'
    for s in [-1,1]:
        def strand(keys, width=.72, shade=.0, sides=11):
            lock(obj,[(s*x,y,z,w,d) for x,y,z,w,d in keys],(s*width,0,-1),m=23,n=sides,shade=shade)
        bang(obj,s*3.41,s*5.46,s*6.07,s*6.63,159.73,1.71,-.09,.08)
        strand([(2,174.03,1.16,.84,.73),(5.86,170.73,6.09,2.17,1.14),(7.73,165.94,5.41,2.21,1.26),
                (8.51,160.64,4.91,1.99,1.13),(8.41,155.77,5.21,1.73,.99),
                (7.14 if bob else 8.19,151.76,5.89,1.21,.7),(5.5 if bob else 9.41,150. if bob else 146.31,6.69,.012,.012)],shade=.13)
        tip = (5.27,152.91) if bob else ((6.78,146.32+1.94*s) if swept else (7.77,149.44))
        turn = (6.24,153.85) if bob else (tip[0]-.67,tip[1]+2.)
        strand([(4.04,171.39,6.22,.41,.44),(6.5,167.99,8.10,1.14,.81),
                (6.79,163.56,8.09,1.08,.63),(7.1,158.87,7.11,1.24,.74),
                (6.77,155.36,7.47,.91,.61),(*turn,7.81,.49,.28),(*tip,7.69,.012,.012)],1.16)
        strand([(4.61,170.19,7.1,.18,.15),(6.07,166.72,9.41,.63,.48),
                (6.27,163.02,9.31,.56,.31),(6.39,159.21,8.56,.41,.28),
                (5.92,157.33,8.68,.3,.16),(4.9 if swept else 5.67,156.91 if swept else 155.43,8.79,.012,.012)],1.39,-.02,8)
        strand([(5.,169.,7.1,.19,.11),(7.02,165.21,8.78,.22,.19),(7.78,161.58,7.67,.21,.13),
                (7.62,157.33,7.51,.16,.11),(6.14,153.4,8.63,.01,.01)],1.23,-.09,7)
        # A short secondary curl and a narrow loose strand break the hard edge by the ear.
        if swept:
            strand([(6.66,165.1,8.06,.33,.21),(6.9,161.15,8.49,.48,.25),
                    (6.86,158.04,8.17,.35,.21),(6.45,156.68,8.13,.23,.16),
                    (5.39,156.19,8.18,.015,.012)],1.25,-.03,8)
        strand([(4.92,172.51,4.73,.12,.1),(8.37,169.92,5.28,.17,.11),
                (9.47,166.12,4.51,.139,.089),(9.61,161.35,4.8,.11,.089),
                (8.96,157.27,5.6,.072,.053),(9.61,153.92,5.71,.008,.006)],.92,-.02,7)
        if bob:
            strand([(7.28,165.6,3.01,.52,.45),(9.1,160.02,3.54,1.46,.87),
                    (9.31,155.49,3.66,1.44,1.),(8.74,152.83,4.01,1.15,.61),(6.81,150.12,5.68,.02,.02)],.37)


def hair_rolls(obj,wrap,flow):
    from ink_hair import lock as comb, leaf
    if flow>.05:
        from ink_hair_lib import _drape_sway
        import numpy as np
        for i in range(-6,7):
            a=i*.235
            x,z=np.sin(a),np.cos(a)
            path=[(7*x,166.,-7.3*z),(8.1*x,159.,-9.5*z-.86),
                  (8.6*x,150.,-8.6*z-2.),(11.6*x,143.,-7.*z-6.3),
                  (13.8*x,133.,-6.*z-8.),(13*x,143.-31.*flow+abs(i)*1.9,-5.*z-10.)]
            comb(obj,path,2.38,1.18,(x,0.,-z),m=28,n=10,bind=_drape_sway,
                 tone=.045*(i%3-1),w=lambda t:leaf(t,.43,.57,1.37))
        for s in (-1,1):
            path=[(s*7.1,164.,3.),(s*7.15,159.,3.6),(s*7.4,150.,4.1),
                  (s*9.4,144.,5.1),(s*11.5,135.,8.2),(s*12.7,120.,10.4)]
            comb(obj,path,1.36,.66,(s*.56,0.,1.),m=34,n=12,w=lambda t:leaf(t,.46,.47,1.2))
    if abs(wrap)<.05:
        return
    # Overlapping rolled temple sections carried around the cap to the nape.
    for s in (1,-1):
        broad=s*wrap>0.
        start=-s*2.68 if broad else s*2.68
        for i in range(2):
            row=[(start,169.7+1.7*i,7.2-.7*i),(s*1.4 if broad else s*5.1,168.9+1.45*i,9.3 if broad else 7.5),
                 (s*6.,165.52+1.2*i,8.55),(s*8.55,162.1+1.36*i,5.85),
                 (s*9.48,159.85+1.42*i,.71),(s*8.43,160.4+1.62*i,-5.6),
                 (s*4.1,162.2,-9.12),(0.,165.,-9.67)]
            out=lambda p,_:p-[0,160,0]
            width=(2.95 if broad else 2.27)*(1.-.33*i)*abs(wrap)
            comb(obj,row,width,1.91-.25*i,out,m=36,n=14,tone=.04-.18*i,
                 w=lambda t:leaf(t,.39,.48,1.9),ridge=.29*s)


def gathered(obj, knot=.61, tendrils=0., forehead=.85, sweep=0., wrap=0., flow=0.):
    """Hairline follows the rounded forehead. The unseen nape can be revised separately."""
    from ink_hair import cap
    from ink_hair_lib import _crown_combed, _bun, _side_locks
    import numpy as np
    cap(obj)
    goal=(sweep*2., 168.7+5.8*knot, -8.1+3.7*knot)
    _crown_combed(obj,goal,starts=[(.11,.68,1.41),(.36,.73,1.65),(.66,.76,1.84),
        (.93,.8,1.77),(1.2,.72,1.9),(1.56,.82,2.68),(1.96,.7,2.6),(2.4,.65,2.9),(2.83,.79,2.66)])
    for vertices,*_ in obj.surfaces['ink-hair']:
        x,y,z=vertices.T
        # The anime skull extends farther back and has a shallower brow than the ink head.
        z-=.0068*np.clip(-z/.07,0,1)
        x*=1.+.035*np.clip((1.67-y)/.06,0,1)
        slope=np.clip((z-.035)/.047,0.,1.)*np.clip((1.713-y)/.043,0.,1.)
        y+=(forehead-.85)*.018*slope
        z+=(.85-forehead)*.009*slope
    radius=(3.03+3.71*knot)*(1.-.39*flow)
    _bun(obj,goal,radius,radius*.82,radius*.82,tone=-.03)
    if knot>.32:
        _bun(obj,(goal[0],goal[1]+.69*radius,goal[2]),radius*.91,radius*.92,radius*.87,tone=.065)
    if tendrils>.05:
        _side_locks(obj,153.-14.*tendrils+6.*abs(wrap),.31+.57*tendrils+.62*abs(wrap))
    hair_rolls(obj,wrap,flow)
    obj.surfaces['anime-hair']=obj.surfaces.pop('ink-hair')
    # Bring the original ink vertex tones into the linear anime hair ramp.
    for i,(_,normals,colors,uv,_,_,faces) in enumerate(obj.surfaces['anime-hair']):
        if i:
            # Ink's lens and coil grids wind opposite to its scalp. Anime uses hull outlines.
            normals*=-1.
            faces[:,[1,2]]=faces[:,[2,1]]
        else:
            uv[:,0]/=6.
        colors[:]=np.clip(colors*6.2+.12,.13,.78)


def make(obj):
    def fringe(part):
        {'anime-buns':parted,'anime-bob':blunt,'anime-cascade':long_part,'anime-plait':parted}[part.name](part)
        temples(part)
    if obj.name=='anime-swept':
        gathered(obj)
        return
    if obj.name=='anime-mist':
        from mist import mist
        mist(obj)
    elif obj.name=='anime-buns':
        buns(obj,fringe=fringe)
    else:
        hair(obj,short=obj.name in ('anime-bob','anime-plait'),fringe=fringe)
    obj.surfaces['anime-hair'] = obj.surfaces.pop('hair')
