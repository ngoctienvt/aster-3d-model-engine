import json
import numpy as np
import reed_stone
import rain_ember_motion


def guardian(folder, recipe, name, far, loft):
    wolf = name == 'beast_wolf'
    deer = name == 'boss_stone_deer'
    bird = name == 'boss_rain_crane'
    tiger = name == 'boss_ember_tiger'
    size = recipe['size']
    joints = recipe['joints']
    paths = []
    def add(keys, centers, radii, color, kind, flat=1):
        paths.append((keys,np.array(centers)*size,np.array(radii)*size,color,kind,flat))
    if bird:
        add(['body','body','body','neck','neck','head'],[(0,1.65,-1),(0,1.64,-.42),(0,1.67,.18),(0,1.99,.54),(0,2.35,.52),(0,2.8,.69)],[.05,.39,.43,.21,.135,.09],'F5EDD6','plume',.84)
        for sign,suffix in [(1,'.L'),(-1,'.R')]:
            parent = 'wing'+suffix
            for label,span in [('elbow',1.03),('primary',1.79)]:
                key=label+suffix
                anchor=[sign*span,2.02,-.12]
                joints[key]=[parent,anchor]
                offset=(np.array(anchor)-joints[parent][1]).tolist()
                for frames in recipe['clips'].values():
                    for time,pose in frames:
                        angle=pose['wing'+suffix][1][2]*.29
                        pose[key]=[offset,[0,0,angle,float(np.sqrt(1-angle*angle))]]
                parent=key
    else:
        coat='40605D' if deer else '263334' if tiger else 'D4BD8B'
        width=.29 if deer else .325 if tiger else .235
        add(['hips','hips','spine','chest','neck','head'],[(0,.74,-.66),(0,.75,-.39),(0,.735,.01),(0,.754,.345),(0,.98,.55),(0,1.117,.743)],np.array([.12,.91,.84,1,.72,.41])*width,coat,'stone' if deer else 'coal' if tiger else 'fur',1.02)
        if not deer:
            add(['hips','tail1','tail2','tail3','tail3'],[(0,.78,-.49),(0,.7,-.68),(0,.56,-.91),(0,.43,-1.12),(.14,.55,-1.38) if tiger else (0,.342,-1.35)],[.071,.073,.068,.057,.035] if tiger else [.085,.131,.145,.113,.009],coat if tiger else '78965C','fur')
    mask_start=None
    seen={}
    for bone,color,verts,faces,mask in sorted(recipe['parts'],key=lambda part:part[4]):
        ordinal=seen.get(bone,0)
        seen[bone]=ordinal+1
        if bone in ('spine','chest','hips','body') and not ordinal:continue
        if bone.startswith('tail') and not deer and not ordinal:continue
        if bone=='neck' and not ordinal:continue
        if bird and bone=='body' and ordinal==5:continue
        coords=np.array(verts)/size
        start,end=coords[0],coords[-1]
        delta=end-start
        ring=coords[1:9]
        rounded=len(coords)==34
        radius=np.linalg.norm(ring[2]-ring[6])*.5/(.56 if rounded else 1)
        flat=np.linalg.norm(ring[0]-ring[4])*.5/((.56 if rounded else 1)*radius)
        tip=np.linalg.norm(coords[-9]-coords[-5])*.5/(radius*flat)
        widths=[.14,.98,.95,.12] if rounded else [1,.96,.68,.046] if tip<.22 else [1,.94,(1+tip)*.5,tip]
        keys=[bone]*4
        kind='wash' if bird else 'fur'
        bend=np.zeros(3)
        if bird and bone.startswith('wing'):
            kind='plume'
            suffix=bone[-2:]
            keys=[('wing' if span<1.03 else 'elbow' if span<1.79 else 'primary')+suffix for span in np.linspace(abs(start[0]),abs(end[0]),4)]
            bend[1]=.09
            if ordinal>=2:flat=.33
        if deer:kind='antler' if bone=='head' and color=='F5EDD6' else 'stone' if color in ('40605D','288477','72ADA4') else 'wash'
        if tiger and color=='E46A58':kind='halo'
        if color=='DCB568' and not deer:kind='eye'
        if kind=='antler':color='72ADA4'
        if tiger and kind=='halo':
            radius*=.57
            color='B94A3D'
        if wolf and bone=='neck' and not mask and ordinal>1:
            end[0]*=1.13
            end[2]-=.08
        if bird and kind=='plume' and ordinal>=2:
            bend[1]+=.055
            end[2]-=.12
        if mask:mask_start=len(paths)
        add(keys,[start,start+delta*.32+bend,start+delta*.69+bend,end],radius*np.array(widths),color,kind,flat)
    points,faces,weights,uv=loft(folder,paths,joints,size,wolf,far,True)
    points[:,1]-=points[:,1].min()
    markers=recipe.get('markers',{})
    if deer:markers.update(sweep={'impact':.8},charge={'launch':1.2,'end':1.6},stomp={'impact':1.4})
    data=dict(points=points.tolist(),faces=faces,weights=weights,uv=np.array(uv).tolist(),joints=joints,clips=recipe['clips'],markers=markers)
    if mask_start is not None:
        origin=faces[-1][-1]
        indices=set([origin])
        for face in reversed(faces):
            if not indices.intersection(face):break
            indices.update(face)
        data['collar']=min(indices)
    np.savez(folder/'source.npz',points=points[:,[0,2,1]],faces=faces)
    (folder/'loft.json').write_text(json.dumps(data))
    print(folder.name,len(faces),flush=True)


def build_all(out,loft):
    for name,builder,variant in [('beast_wolf',reed_stone,False),('boss_stone_deer',reed_stone,True),('boss_rain_crane',rain_ember_motion,True),('boss_ember_tiger',rain_ember_motion,False)]:
        builder.build(variant,False,out)
        for lod in ('near','far'):
            folder=out/(name+'_lod_'+lod)
            folder.mkdir(exist_ok=True)
            recipe=json.loads((out/(name+'_lod_near')/'recipe.json').read_text())
            guardian(folder,recipe,name,lod=='far',loft)
