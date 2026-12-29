import json
import sys
from pathlib import Path
import cv2
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree


SPECIES = ['LsDragon','LsPhoenix','LsXuanWu','LsFox','LsPanda','LsDog']
DESIGNS = ['statue_sage_a','statue_sage_b','statue_sage_c','statue_lion']


def prepare(concepts, animals, destination):
    destination.mkdir(exist_ok=True,parents=True)
    for name in DESIGNS:
        image = cv2.imread(str(concepts/(name+'.png')))
        stats = cv2.connectedComponentsWithStats((image.min(2)<215).astype('uint8'))[2][1:]
        boxes = sorted(sorted(stats.tolist(),key=lambda row:-row[4])[:3])
        folder = destination/name
        folder.mkdir(exist_ok=True)
        tiles, views, cursor = [], [], 0
        for (left,top,width,height,area), label in zip(boxes,['front','side','back']):
            tile = image[top:top+height,left:left+width]
            tiles.append(cv2.copyMakeBorder(tile,900-height,0,0,0,cv2.BORDER_CONSTANT,value=(255,255,255)))
            views.append(dict(name=label,source_box=[left,top,left+width,top+height],span=[cursor,cursor+width],centre=cursor+width/2,height=height))
            cursor += width
        cv2.imwrite(str(folder/'design.jpg'),np.hstack(tiles),[cv2.IMWRITE_JPEG_QUALITY,98])
        (folder/'sheet.json').write_text(json.dumps(dict(image='design.jpg',floor=899,views=views),indent=2))
    for species in SPECIES:
        source = 'Panda' if species=='LsPanda' else species
        data = np.load(animals/(source+'_lod_far')/'game.npz')
        points = data['points'].copy()
        print(species,points[points[:,2]>.85*points[:,2].max(),1].mean())
        points[:,:2] -= (points[:,:2].max(0)+points[:,:2].min(0))/2
        points[:,:2] *= -1
        if species in ['LsDog','LsFox','LsPanda']:
            seat = np.clip(.5-points[:,1]/np.ptp(points[:,1]),0,1)
            points[:,2] *= 1-.82*np.clip((seat-.28)/.58,0,1)**1.7
            points[:,1] += .22*seat*(1-np.clip(points[:,2]/.49,0,1))
            points[:,1] *= .75
        points *= min(1.27/np.ptp(points[:,:2],axis=0).max(),1.65/points[:,2].max())
        points[:,2] += .362-points[:,2].min()
        folder = destination/species
        folder.mkdir(exist_ok=True)
        for filename in ['sheet.json','design.jpg']:
            (folder/filename).write_bytes((animals/source/filename).read_bytes())
        paint = cv2.imread(str(animals/(source+'_lod_far')/'paint.png'))
        uv = np.load(animals/(source+'_lod_far')/'uv.npy')
        np.savez(destination/(species+'.npz'),points=points,faces=data['faces'],paint=paint,uv=uv)


def palettes(folder):
    views = []
    design = cv2.imread(str(folder/'design.jpg'))
    for view in json.loads((folder/'sheet.json').read_text())['views']:
        left,right = view['span']
        tile = design[-view['height']:,left:right].copy()
        nearest = ndimage.distance_transform_edt(tile.min(2)>222,return_indices=True,return_distances=False)
        views.append(tile[tuple(nearest)])
    return views


def paint(folder, size, counts):
    source = folder.parent/'patterns'
    model = np.load(folder/'game.npz')
    triangles = model['points'][model['faces']]
    uv = np.load(folder/'uv.npy') * [size,-size]+[0,size]
    canvas = np.zeros((size,size,3),np.uint8)
    start = 0
    for index,count in enumerate(counts):
        images = palettes(source/DESIGNS[min(index,3)])
        group = triangles[start:start+count]
        extent = np.ptp(group,axis=(0,1))
        normals = np.cross(group[:,1]-group[:,0],group[:,2]-group[:,0])
        normals /= np.maximum(np.linalg.norm(normals,axis=1,keepdims=True),1e-9)
        if index>=4:
            animal = np.load(source/(SPECIES[index-4]+'.npz'))
            original = animal['points'][animal['faces']]
            tree = cKDTree(original.mean(1))
            artwork = cv2.cvtColor(animal['paint'],cv2.COLOR_BGR2GRAY)
            animal_uv = animal['uv']*len(artwork)-.5
            mineral = images[0].reshape(-1,3)
            dark,light = np.percentile(mineral,[8,88],axis=0)
        for points,coords,normal in zip(group,uv[start:start+count],normals):
            left,top,width,height = cv2.boundingRect(coords.astype('float32'))
            local = coords-[left,top]
            mask = np.zeros((height,width),np.uint8)
            cv2.fillConvexPoly(mask,np.rint(local).astype('int32'),1)
            rows,cols = np.nonzero(mask)
            view = 1 if abs(normal[0])>abs(normal[1])*1.25 else (0 if normal[1]>=0 else 2)
            if index<4 and abs(normal[0])<.92:
                view = 0 if points[:,1].mean()>=-.075 else 2
            tile = images[view]
            axis = 1 if view==1 else 0
            horizontal = .5+points[:,axis]*(1 if view==0 else -1)/extent[axis]
            vertical = 1-points[:,2]/extent[2]
            if index<3:
                vertical = 1-np.interp(points[:,2],[0,.34,1.07,1.60,extent[2]],
                                       [0,.17,[.51,.57,.60][index],[.832,.857,.855][index],1])
            if index>=4:
                vertical = 1-points[:,2]/1.95
            sample = np.column_stack((horizontal*(tile.shape[1]-1),vertical*(len(tile)-1)))
            is_animal = index>=4 and points[:,2].max()>.3681
            if is_animal:
                distance,face = tree.query(points.mean(0))
                if distance>.0001:
                    raise ValueError('Lost carving coordinates')
                order = np.linalg.norm(points[:,None]-original[face],axis=2).argmin(1)
                sample = animal_uv[face][order]
            matrix = cv2.getAffineTransform(local.astype('float32'),sample.astype('float32'))
            pixels = (matrix @ np.stack((cols+.5,rows+.5,np.ones(len(cols))))).round().astype(int)
            colors = tile[pixels[1].clip(0,len(tile)-1),pixels[0].clip(0,tile.shape[1]-1)].astype(float)
            if is_animal:
                luminance = artwork[pixels[1].clip(0,len(artwork)-1),pixels[0].clip(0,len(artwork)-1)]
                tint = np.clip(.11+.85*luminance.astype(float)/255+.045*sinusoid(points),0,1)
                colors = dark+(light-dark)*tint[:,None]
            canvas[top+rows,left+cols] = (colors*(.94+.06*normal[2])).clip(1,255)
        start += count
    assert start==len(triangles)
    for iteration in range(7):
        blank = canvas.max(2)==0
        canvas[blank] = cv2.dilate(canvas,None)[blank]
    cv2.imwrite(str(folder/'mineral.png'),canvas)


def sinusoid(points):
    return np.sin(points.mean(0) @ [45,18,23])


if __name__=='__main__':
    if sys.argv[1]=='prepare':
        prepare(*map(Path,sys.argv[2:]))
    else:
        paint(Path(sys.argv[1]),int(sys.argv[2]),list(map(int,sys.argv[3:])))
