import json
import numpy as np
import acs_fauna as fauna
from acs_fauna_motion import animate
from acs_sky import make


def terrestrial(recipe, folder, name, far, loft):
    joints = recipe['joints']
    paths = []
    snake = name == 'Snake'
    kind = 'scale' if name in ('Snake','Turtle','LsXuanWu') else 'plume' if name=='Chicken' else 'wash' if name=='Frog' else 'fur'
    if snake:
        keys = [key for key in joints if key.startswith('coil')]+['head']
        centers = np.array([joints[key][1] for key in keys])
        radii = np.interp(np.linspace(0,1,len(keys)),[0,.23,.62,1],[.009,.075,.108,.102])
        paths.append((keys,centers,radii,fauna.jade,kind,.94))
    for index,(bone,color,verts,*rest) in enumerate(recipe['parts']):
        if bone.startswith('coil'):continue
        coords = np.array(verts)
        start,end = coords[0],coords[-1]
        rounded = len(coords)==34
        radius = np.linalg.norm(coords[3]-coords[7])/(1.12 if rounded else 2)
        flat = np.linalg.norm(coords[1]-coords[5])/((1.12 if rounded else 2)*radius)
        tip = np.linalg.norm(coords[-9]-coords[-5])/(2*radius*flat)
        keys = [bone]*5
        centers = np.linspace(start,end,5)
        widths = [.13,.86,1,.83,.11] if rounded else [1,1,.84,.52,tip] if tip<.23 else [1,1,.86,.75,tip]
        surface = kind
        if not snake and index==0:
            neck = np.array(recipe['parts'][1][2][-1])
            centers = np.array([start,centers[1],centers[2],centers[3],.4*centers[3]+.6*neck,neck])
            widths = [.14,.95,1.04,.99,.78,.54]
            keys = ['body']*4+['head']*2
        elif not snake and index==1:continue
        elif bone.startswith('leg') and not rounded:
            keys[0] = 'body'
            centers[2,2] += radius*(-.53 if bone.endswith('0') else .32)
            widths = [1,1.15,.83,.66,.7]
        elif bone=='tail' and not rounded:
            centers[1:4,0] += radius*np.array([.19,.32,.19])
            if tip>.8:keys[0]='body'
            if name in ('Tiger','Cat','Cattle','Boar','Fei'):
                centers[:,0] += .34*(centers[:,1]-joints['tail'][1][1])
                if tip<.25:centers[:,0] += np.linspace(0,.12,5)*recipe['size']
        elif bone=='head' and rounded and radius<.045 and color==fauna.paper:surface='eye'
        paths.append((keys,centers,radius*np.array(widths),color,surface,flat))
    points,faces,weights,uv = loft(folder,paths,joints,recipe['size'],True,far,True,fauna=True)
    return dict(points=points.tolist(),faces=faces,weights=weights,uv=np.array(uv).tolist(),joints=joints)


def build_all(out,loft,forge):
    for index,name in enumerate(fauna.species):
        if index<2:
            source = ['MiniLong','MiniFeng'][index]
            make(source,False,out/'sky')
        else:
            fauna.make(index,False,out)
            recipe = json.loads((out/(name+'_lod_near')/'recipe.json').read_text())
        for far in (False,True):
            suffix = '_lod_'+('far' if far else 'near')
            folder = out/(name+suffix)
            folder.mkdir(exist_ok=True,parents=True)
            if index<2:
                from shutil import copyfile
                forge(source,out/'sky',far)
                stage = out/'sky'/(source+suffix)
                data = json.loads((stage/'loft.json').read_text())
                for file in stage.glob('*.png'):copyfile(file,folder/file.name)
            else:data = terrestrial(recipe,folder,name,far,loft)
            points = np.array(data['points'])
            offset = (points.min(0)+points.max(0))/2
            offset[1] = points[:,1].min()
            factor = fauna.lengths[index]/np.ptp(points,axis=0).max()
            points = (points-offset)*factor
            data['points'] = points.tolist()
            for parent,pivot in data['joints'].values():
                if parent:pivot[:] = ((np.array(pivot)-offset)*factor).tolist()
            data.update(animate(data['joints'],np.ptp(points[:,1]),index<7))
            data['family'] = 'acs_lingshou' if index<7 else 'acs_wild_beasts'
            np.savez(folder/'source.npz',points=points[:,[0,2,1]],faces=data['faces'])
            (folder/'loft.json').write_text(json.dumps(data))
            print(folder.name,len(data['faces']),flush=True)
