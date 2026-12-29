import json
import sys
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from acs_sky import make
from acs_flight import animate
from creature_materials import paint


NAMES = ['acs_boss_long','acs_boss_feng','acs_boss_zhulong','MiniLong','MiniFeng']


def unit(vector):return vector/np.linalg.norm(vector)


def forge(name, out, far):
    mini, bird, sun = name.startswith('Mini'),name.endswith('feng') or name.endswith('Feng'),name.endswith('zhulong')
    folder = out/(name+'_lod_'+('far' if far else 'near'))
    folder.mkdir(exist_ok=True,parents=True)
    recipe = json.loads((out/(name+'_lod_near')/'recipe.json').read_text())
    joints = recipe['joints']
    paths = []
    scale = recipe['size']/4
    def point(key):return np.array(joints[key][1])
    def add(keys, centers, radii, color, kind, flat=1):
        paths.append((keys,np.array(centers),radii,color,kind,flat))
    if not bird:
        keys = [key for key in joints if key.startswith('coil')]
        centers = [point(key) for key in keys]
        centers.append(centers[-1]*2-centers[-2])
        radii = scale*((.82 if sun or mini else .63)*(1-np.linspace(0,1,len(centers))**1.6)+.09)
        add(keys+keys[-1:],centers,radii,'B94A3D' if sun else '288477','scale')
        for index in range(1,len(keys)-1):
            if index%3==0 or index<3:continue
            center,following = centers[index:index+2]
            height = radii[index]
            add(keys[index:index+2],[center+[0,.59*height,0],following+[0,1.69*height,-.22*height]],[.36*height,.022*height],'DCB568' if sun else 'B94A3D','plume',.46)
    else:
        shoulder = point('head')
        add(['body','body','head','head'],[shoulder+scale*np.array(delta) for delta in [(0,-.46,-1.36),(0,-.17,-.54),(0,.13,.04),(0,.31,.55)]],scale*np.array([.58,.62,.41,.25]),'B94A3D','plume')
    trains = {}
    seen = {}
    for key,color,verts,*_ in recipe['parts']:
        start,end = np.array(verts[0]),np.array(verts[-1])
        axis = unit(end-start)
        count = 5 if mini else 8
        ring = np.array(verts[1:1+count])
        radius = np.max(np.linalg.norm(ring-ring.mean(0),axis=1))
        ordinal = seen.get(key,0)
        seen[key] = ordinal+1
        if key.startswith('coil') and ordinal<2:continue
        if key.startswith('train'):
            if not ordinal:trains.setdefault(key[:-1],[]).append((key,point(key),end,radius,color))
            continue
        if key=='halo':continue
        round_part = len(verts)==(17 if mini else 34)
        plume = key.startswith(('wing','elbow','primary')) or (key.startswith('coil') and color in ('B94A3D','DCB568'))
        kind = 'eye' if key.startswith('eye') else 'plume' if plume else 'wash'
        if round_part:radius *= 1.28 if mini else 1.72
        bend = np.array([0.,-.12 if axis[2]>.65 else .16,0.])*np.linalg.norm(end-start)
        if round_part:bend *= .15
        if key.startswith('coil') and radius<.15*scale:bend[1]=.14*scale
        if plume and bird:bend[2] = -.13*np.linalg.norm(end-start)
        widths = [.24,1,.84,.2] if round_part else [.86,.92,.53,.065]
        if not bird and key=='head' and ordinal in (1,2):widths=[.88,1,.85,.68]
        if bird and key.startswith(('wing','elbow','primary')) and plume:
            bend[1] += .15*scale
            if ordinal>0:widths=[.63,1,.69,.04]
        if key=='head' and radius<.1*scale:widths=[.9,.87,.72,.28]
        if key.startswith('coil') and color in ('288477','285679','B94A3D') and radius<.33*scale:widths=[.9,1,.83,.6]
        add([key]*4,[start,start*.66+end*.34+bend*.85,start*.32+end*.68+bend,end],radius*np.array(widths),color,kind,.26 if plume and bird else .75 if plume else 1)
    for train in trains.values():
        add([row[0] for row in train]+[train[-1][0]],[row[1] for row in train]+[train[-1][2]],[row[3] for row in train]+[.018*scale],train[0][-1],'plume',.25)
    if sun:
        angles = np.linspace(0,2*np.pi-.015,33)
        add(['halo']*33,[point('halo')+scale*np.array([2.04*np.cos(angle),2.04*np.sin(angle),-.57*np.sin(angle)]) for angle in angles],[.09*scale]*33,'DCB568','halo')
    points,faces,weights,uv = loft(folder,paths,joints,scale,mini,far)
    factor = (1.2 if mini else 14 if bird or sun else 17)/np.ptp(points,axis=0)[0 if bird else 2]
    offset = (points.min(0)+points.max(0))/2
    offset[1] = points[:,1].min()
    points = (points-offset)*factor
    joints = {key:[parent,((point(key)-offset)*factor).tolist() if parent else [0,0,0]] for key,(parent,_) in joints.items()}
    motion = animate(joints,scale*factor,bird,sun,mini)
    if 'sweep' in motion['clips']:motion['markers']['sweep']={'impact':.8}
    print(folder.name,len(faces),flush=True)
    np.savez(folder/'source.npz',points=points[:,[0,2,1]],faces=faces)
    (folder/'loft.json').write_text(json.dumps(dict(points=points.tolist(),faces=faces,uv=np.array(uv).tolist(),weights=weights,joints=joints,**motion)))


def loft(folder,paths,joints,scale,mini,far,land=False,fauna=False):
    size = 1024 if mini else 2048
    boxes = paint(folder,[(path[3],path[4]) for path in paths],size)
    points,faces,weights,uv = [],[],[],[]
    budget = (1470 if far else 5500) if mini else (3490 if far else 13600)
    priority = np.array([32 if kind=='scale' else 8 if kind=='halo' or len(keys)>4 else 4 if index==0 else 1 for index,(keys,_,_,_,kind,_) in enumerate(paths)])
    if land:
        budget = (1580 if far else 5850) if mini else (3510 if far else 13200)
        priority = np.array([12 if index==0 else 3 if len(keys)>4 else 1 for index,(keys,*rest) in enumerate(paths)])
    if fauna and not far:budget = 5100
    for panel,(keys,centers,radii,color,kind,flat) in enumerate(paths):
        allot = budget*priority[panel]/sum(priority)
        sides = (8 if far else 18) if priority[panel]>1 else (3 if far and mini else 4 if far else 8)
        if land and priority[panel]==1:sides = (4 if far else 7) if mini else (5 if far else 9)
        rings = max(2,round(allot/(2*sides)))
        curve = CubicSpline(np.linspace(0,1,len(keys)),centers)
        width = CubicSpline(np.linspace(0,1,len(keys)),radii)
        origin = len(points)
        def vertex(position,ratio):
            points.append(position)
            coord = ratio*(len(keys)-1)
            labels = keys
            if not land and keys[0].startswith(('wing','elbow','primary')):
                suffix = keys[0][-1]
                labels = ['body','wing'+suffix,'elbow'+suffix,'primary'+suffix]
                coord = np.interp(abs(position[0])/scale,[0,.67,2.24,3.83],[0,1,2,3])
            low = min(int(coord),len(labels)-2)
            blend = coord-low
            pairs = [(list(joints).index(labels[low]),1-blend),(list(joints).index(labels[low+1]),blend)]
            weights.append([pairs[0][:1]+(1.,)] if pairs[0][0]==pairs[1][0] else pairs)
        vertex(centers[0],0)
        def face(indices,coords):
            faces.append(indices)
            uv.append(boxes[panel][:2]+np.array(coords)*boxes[panel][2:])
        for row,ratio in enumerate(np.linspace(.012,.988,rings)):
            tangent = unit(curve(ratio,1))
            normal = np.array([0.,-1.,0.]) if row==0 else normal
            if kind=='halo':normal=np.array([0.,.28,1.])
            if abs(tangent@normal)>.995:normal=np.array([1.,0.,0.])
            across = unit(np.cross(tangent,normal))
            normal = np.cross(across,tangent)
            for column in range(sides):
                angle = column*2*np.pi/sides
                vertex(curve(ratio)+max(width(ratio),.004*scale)*(normal*flat*np.cos(angle)+across*np.sin(angle)),ratio)
                first = origin+1+row*sides+column
                second = origin+1+row*sides+(column+1)%sides
                lower,upper = column/sides,(column+1)/sides
                along = (row+1)/(rings+1)
                prior = row/(rings+1)
                if not row:face([origin,second,first],[(0,(lower+upper)/2),(along,upper),(along,lower)])
                else:
                    face([first-sides,second-sides,second],[(prior,lower),(prior,upper),(along,upper)])
                    face([first-sides,second,first],[(prior,lower),(along,upper),(along,lower)])
                if row==rings-1:face([first,second,origin+1+rings*sides],[(along,lower),(along,upper),(1,(lower+upper)/2)])
        vertex(centers[-1],1)
    points = np.array(points)
    return points,faces,weights,uv


if __name__=='__main__':
    if '--fauna' in sys.argv:
        from fauna_lofts import build_all
        build_all(Path(sys.argv[1]),loft,forge)
        sys.exit()
    if '--guardians' in sys.argv:
        from guardian_lofts import build_all
        build_all(Path(sys.argv[1]),loft)
        sys.exit()
    for name in NAMES:
        make(name,False,Path(sys.argv[1]))
        for far in (False,True):forge(name,Path(sys.argv[1]),far)
