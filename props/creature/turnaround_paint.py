import json,cv2,numpy as np, math
from scipy import ndimage as ndi
from scipy.spatial.transform import Rotation

def fit_strikes(data):
    joints=data['joints']
    for time,pose in data['clips'].get('pounce',[]):
        phase=time/data['markers']['pounce']['impact']
        reach=np.interp(phase,[0,.42,.78,1,1.18,1.42],[0,-.13,.28,.36,.12,0])
        for side in ['.L','.R']:
            parent=Rotation.from_quat(pose['hips'][1])
            position=np.array(pose['hips'][0])
            for limb,angle in [('thigh',reach),('shin',reach*.37)]:
                key=limb+side
                local=np.subtract(joints[key][1],joints[joints[key][0]][1])
                position+=parent.apply(local)
                target=Rotation.from_rotvec([angle,0,0])
                pose[key]=[local.tolist(),(parent.inv()*target).as_quat().tolist()]
                parent=target
            foot='foot'+side
            position+=parent.apply(np.subtract(joints[foot][1],joints['shin'+side][1]))
            pose[foot]=[position.tolist(),parent.as_quat().tolist()]
    for time,pose in data['clips'].get('sweep',[]):
        if 'coil18' not in joints:continue
        phase=time/data['markers']['sweep']['impact']
        for index in range(19):
            key='coil'+str(index)
            fraction=index/18
            angle=np.interp(phase-.22*fraction,[0,.34,.52,.78,.96,1.3,1.78],[0,-.32,-.41,.63,.65,-.1,0])
            pivot=np.array([0.,0.,2.8])
            turn=Rotation.from_rotvec([0,angle*fraction,0])
            rest=np.array(joints[key][1])
            pose[key]=[(pivot+turn.apply(rest-pivot)-joints['body'][1]).tolist(),turn.as_quat().tolist()]

def finish(work,name,lod,rig_source):
    folder=work/name;info=json.loads((folder/'sheet.json').read_text());scale=info['pixels_per_metre'];floor=info['floor'];views=info['views'];image=cv2.imread(str(folder/'design.jpg'))
    model=np.load(folder/(lod+'.npz'));points=model['points'][:,[0,2,1]].copy();points[:,2]*=-1;normals=model['normals'][:,[0,2,1]].copy();normals[:,2]*=-1;faces=model['faces'];tri=points[faces];direction=normals[faces].mean(1)
    report={};maps=[]
    for index,view in enumerate(views):
        left,right=view['span'];tile=image[:,left:right];mask=tile.min(2)<226;mask=ndi.binary_fill_holes(ndi.binary_closing(mask,iterations=2));center=view['centre']-left
        coords=np.stack([center+scale*tri[:,:,[0,2,0][index]]*[1,-1,-1][index],floor-scale*tri[:,:,1]],axis=2);maps.append(coords)
        silhouette=np.zeros_like(mask,np.uint8)
        for polygon in np.rint(coords).astype(np.int32):cv2.fillConvexPoly(silhouette,polygon,1)
        report[view['name']]=round(float((mask & silhouette).sum()/(mask | silhouette).sum()),4)
        nearest=ndi.distance_transform_edt(tile.min(2)>222,return_distances=False,return_indices=True);tile[:]=tile[tuple(nearest)]
        if index==1:
            distance=ndi.distance_transform_edt(mask)
            sample=np.rint(coords).astype(int);xx=sample[:,:,0].clip(0,right-left-1);yy=sample[:,:,1].clip(0,len(mask)-1)
            inset=np.clip(25-distance[yy,xx],0,25)*np.clip(direction[:,1:2]*2,0,1)
            valid=mask[(yy+28).clip(0,len(mask)-1),xx]
            coords[:,:,1]+=inset*valid
        coords[:,:,0]+=left
    if info.get('compact'):
        blue,green,red=cv2.split(image.astype(float))
        cloak=(green>red*1.19)&(blue>red*1.12)&(green>54)
        cord=image[(red>green*1.55)&(red>blue*1.45)&(red>95)&(green<105)]
        if len(cord):
            pigment=np.median(cord,axis=0)
            image[cloak]=np.clip(pigment*(green[cloak,None]/110),0,255)
    image=cv2.bilateralFilter(image,11,58,7)
    edge=16 if lod=='near' else 8;count=math.ceil(math.sqrt(len(faces)));size=edge*count;atlas=np.zeros((size,size,3),np.uint8)
    rows,cols=np.indices((edge,edge));first=np.maximum(0,(cols-2)/(edge-5));second=np.maximum(0,(rows-2)/(edge-5));total=np.maximum(first+second,1);basis=np.array([1-(first+second)/total,first/total,second/total]).reshape(3,-1).T
    choice=np.where(abs(direction[:,2])>abs(direction[:,0])*2.5 + .26,np.where(direction[:,2]>0,0,2),1);uv=[]
    centers=tri.mean(1)*scale/(image.shape[1]/750)
    choice[:]=1
    if info['body']=='fan':
        choice[:]=np.where(direction[:,2]>=0,0,2)
    elif info.get('companion') and info['body']!='drake':
        side=views[1];left,top,right,bottom=side['source_box']
        along=(side['centre']-tri.mean(1)[:,2]*scale-left)/(right-left)
        choice[(along<.31)&(direction[:,2]>.38)]=0
        choice[(along>.76)&(direction[:,2]<-.56)]=2
        if info['body'] in ('squat','vulpine','hound'):
            choice[:]=1
            if info['body']=='hound':choice[(along<.25)&(direction[:,2]>.52)]=0
        if info['body']=='bear':choice[(along>.27)&(along<.8)]=1
        if info.get('wild'):
            choice[:]=1
            choice[(along<.21)&(direction[:,2]>.54)]=0
            if info['body'] in ('rooster','carapace','coiled','anuran'):
                choice[:]=1
                elevation=tri.mean(1)[:,1]*scale/(bottom-top)
                if info['body']=='coiled':
                    choice[(elevation<.19)&(direction[:,1]>.18)]=2
                if info['body']=='anuran':
                    choice[(along<.34)&(direction[:,2]>.24)&(elevation>.23)]=0
                if info['body']=='rooster':
                    choice[(elevation<.20)&(direction[:,2]>.3)]=0
            if info['body']=='tusked':
                tusks=(along<.145)&(abs(centers[:,0])>24)&(centers[:,1]>79)&(centers[:,1]<117)
                pigment=image[345:443,665:730].reshape(-1,3)
                ivory=pigment[(pigment.min(1)>149)&(pigment.max(1)<254)]
                if not len(ivory):raise ValueError("Missing tusk pigment")

    elif info['body']=='quadruped':
        choice[(centers[:,2]>90)&(direction[:,2]>.24)&(centers[:,1]>91)]=0
    else:
        choice[(centers[:,2]>130)&((direction[:,2]>.48)|(abs(centers[:,0])>26))&(centers[:,1]>115)]=0
    for index,view in enumerate(choice):
        pos=basis@maps[view][index];pixel=np.rint(pos).astype(int);origin=(index%count*edge,index//count*edge);col,row=origin
        atlas[row:row+edge,col:col+edge]=image[pixel[:,1].clip(0,len(image)-1),pixel[:,0].clip(0,image.shape[1]-1)].reshape(edge,edge,3)
        if info['body']=='tusked' and tusks[index]:atlas[row:row+edge,col:col+edge]=np.median(ivory,axis=0)
        uv.append(((np.array([[2,2],[edge-3,2],[2,edge-3]])+.5+origin)/size).tolist())
    if lod=='far' and (info.get('companion') or info['body'] in ('fan','drake')):
        size=512
        atlas=cv2.resize(atlas,(size,size))
    out=work/(name+'_lod_'+lod);out.mkdir(exist_ok=True);cv2.imwrite(str(out/'paint.png'),atlas)
    data=json.loads((rig_source/(name+'_lod_'+lod)/'skin.json').read_text());joints=list(data['joints']);weights=[]
    fit_strikes(data)
    for lateral,height,depth in points:
        side='.L' if lateral>0 else '.R';level=height*scale/699;forward=depth*scale/699
        if info['body'] in ('fan','drake'):
            from sky_profiles import sky_joint
            key=sky_joint(info,(lateral,height,depth),joints)
        elif info.get('companion'):
            from companion_profiles import joint
            key=joint(info,(lateral,height,depth),joints)
        elif info['body']=='serpent':
            key='head' if depth>3.4 and height>4.25 else 'coil'+str(int(np.clip(round((5.2-depth)/.8),0,18)))
        elif depth< -1.39 and abs(lateral)<.21 and height<1.35:
            key='tail1' if height>1 else 'tail2' if height>.44 else 'tail3'
        elif height<.96:
            key=(('hand' if depth>0 else 'foot') if height<.21 else ('fore' if depth>0 else 'shin') if height<.6 else ('arm' if depth>0 else 'thigh'))+side
        elif depth>.99:key='head' if height>1.34 else 'neck'
        elif depth>.32:key='chest'
        elif depth<-.32:key='hips'
        else:key='spine'
        weights.append([[joints.index(key),1.]])
    from scipy.sparse import csr_matrix
    links=np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]]);matrix=csr_matrix((np.ones(len(links)),links.T),shape=(len(points),len(points)));matrix=matrix+matrix.T
    influence=np.eye(len(joints))[[item[0][0] for item in weights]]
    for iteration in range(12 if lod=='near' else 5):
        influence=.4*influence+.6*(matrix@influence)/np.maximum(matrix.sum(1).A,1)
    weights=[]
    for row in influence:
        indices=row.argsort()[-4:];weights.append([[int(index),float(row[index]/row[indices].sum())] for index in indices if row[index]>0])
    data.pop('collar',None);data.update(points=points.tolist(),normals=normals.tolist(),faces=faces.tolist(),weights=weights,uv=uv)
    edges=np.sort(np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]]),axis=1);report['edge_issues']=int((np.unique(edges,axis=0,return_counts=True)[1]!=2).sum());report['triangles']=len(faces)
    report.update(open_edges=report['edge_issues'],texture=size)
    dense=np.load(folder/'dense.npz')
    np.savez(out/'source.npz',points=dense['v'],faces=dense['f'])
    np.savez(out/'game.npz',points=model['points'],faces=faces)
    np.save(out/'uv.npy',uv)
    (out/'skin.json').write_text(json.dumps(data));(out/'report.json').write_text(json.dumps(report));print(name,lod,report,flush=True)
