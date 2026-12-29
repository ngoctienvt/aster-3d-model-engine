"""Rebuild boss LODs from registered turnarounds and the original stag rig."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageFilter
import numpy as np
from scipy.sparse import csr_matrix

BASE = Path(__file__).resolve().parent
SOURCES = {'acs_boss_long':'s73','acs_boss_feng':'s74','acs_boss_zhulong':'s74',
           'boss_ember_tiger':'s73','boss_rain_crane':'s91','boss_stone_deer':'s89'}


def sculpt(name, data):
    points = np.array(data['points'])
    lateral, height, depth = points.copy().T
    faces = np.array(data['faces'])
    ramp = lambda values: np.clip(values, 0, 1)
    if name == 'acs_boss_long':
        points[:,0] += .55*np.sin(depth*.69)*ramp((7-abs(depth))/2)
        points[:,1] += .35*ramp((depth-2)/3)
    elif name == 'acs_boss_feng':
        points[:,2] -= .75*(abs(lateral)/6)**2 + .13*np.maximum(-depth-2,0)
        points[:,1] += .46*(abs(lateral)/6)**2
        points[:,0] += .48*np.sin(depth)*ramp((-depth-2)/3)
    elif name == 'acs_boss_zhulong':
        points[:,0] *= 1+.22*ramp((height-3)/2)
        points[:,1] += .48*ramp((height-3)/3)
    elif name == 'boss_rain_crane':
        neck = ramp((height-1.72)/1.1)
        points[:,1] += .38*neck
        points[:,2] += .39*neck-.14*np.sin(neck*np.pi*2)
        points[:,2] -= .17*ramp((-depth-.4)/.7)
    elif name == 'boss_ember_tiger':
        edges = np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]])
        matrix = csr_matrix((np.ones(len(edges)),edges.T),shape=(len(points),len(points)))
        weight = ramp((height-.83)/.4)*ramp((depth-.03)/.55)*ramp((1.8-depth)/.32)
        for iteration in range(4):
            points += .48*weight[:,None]*(matrix@points/np.maximum(matrix.sum(1).A,1)-points)
    triangles = points[faces]
    normals = np.zeros_like(points)
    cross = np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0])
    for corner in faces.T: np.add.at(normals,corner,cross)
    normals /= np.maximum(np.linalg.norm(normals,axis=1,keepdims=True),1e-9)
    if (normals*np.array(data['normals'])).sum()<0: normals *= -1
    data.update(points=points.tolist(),normals=normals.tolist())


def detail(name, data, target):
    image = Image.open(target).convert('RGB')
    pixels = np.asarray(image).copy()
    centers = np.array(data['points'])[np.array(data['faces'])].mean(axis=1)
    for center, corners in zip(centers,data['uv']):
        lateral,height,depth = center
        if name=='boss_rain_crane' and height>3.31 and depth<1.09:
            color = [226,39,21]
        elif name=='boss_rain_crane' and depth<-.82:
            color = [18,35,54]
        elif name=='acs_boss_zhulong' and height>5.7:
            color = [211,151,62]
        else: continue
        bounds = np.array(corners)*image.width
        left,top = np.maximum(0,bounds.min(0).astype(int)-1)
        right,bottom = bounds.max(0).astype(int)+2
        tile = pixels[top:bottom,left:right]
        tile[:] = .38*tile+.62*np.array(color)
    Image.fromarray(pixels).save(target)


def paint(name, source, target):
    original = Image.open(source).convert('RGB')
    image = np.asarray(original,dtype=np.float32)[:,:,::-1].copy()
    blue,green,red = image.copy().transpose(2,0,1)
    image += .52*(image-np.asarray(original.filter(ImageFilter.GaussianBlur(1.1)))[:,:,::-1])
    image = (image-115)*1.08+115
    if name == 'acs_boss_long':
        image[red>green*1.18] *= [.82,.89,1.24]
        image[blue>red*1.1] *= [1.12,1.05,.91]
    elif name in ('acs_boss_feng','boss_ember_tiger'):
        image[red>green*1.22] *= [.76,1.08,1.21]
    elif name == 'acs_boss_zhulong':
        image[red>blue*1.16] *= [.76,1.09,1.19]
        image[green>red] *= [1.12,1.17,.8]
    elif name == 'boss_rain_crane':
        image[red>green*1.24] *= [.62,.71,1.4]
        image[red<86] *= [.89,.81,.76]
    else:
        image[green>red*.98] *= [1.12,1.18,.78]
    Image.fromarray(np.clip(image[:,:,::-1],0,255).astype(np.uint8)).save(target)


def build(cache,work,game,godot):
    work.mkdir(parents=True,exist_ok=True)
    def run(label,*args):
        log = work/(label+'.log')
        with log.open('wb') as output:
            subprocess.run([godot,'--headless','--path',work,*args],stdout=output,stderr=subprocess.STDOUT,check=True,timeout=100)
        text = log.read_text(errors='replace')
        print(label,text[-350:],flush=True)
        if 'ERROR:' in text or 'WARNING:' in text: raise RuntimeError(log)
    for file in ('project.godot','toon.gdshader','ink-line.gdshader'): shutil.copy(cache/'s91'/file,work)
    for file in ('turnaround_pack.gd','sheet_pack.gd'): shutil.copy(BASE/file,work)
    for name,version in SOURCES.items():
        relative = Path('assets/cultivation-together/creatures')/name
        target = work/relative
        target.mkdir(parents=True,exist_ok=True)
        for path in (game/relative).glob('hide*.png.import'): shutil.copy(path,target)
        if name=='boss_stone_deer':
            for suffix in ('.json','_near.glb','_far.glb'): shutil.copy(cache/version/(name+suffix),work)
            for file in (game/relative).glob('hide*.png'):
                original = work/'originals'/file.name
                original.parent.mkdir(exist_ok=True)
                (original.parent/'.gdignore').touch()
                if not original.exists(): shutil.copy(file,original)
                paint(name,original,target/file.name)
            continue
        for lod in ('near','far'):
            folder = name+'_lod_'+lod
            source = cache/version/folder
            dest = work/folder
            dest.mkdir(exist_ok=True)
            (dest/'.gdignore').touch()
            data = json.loads((source/'skin.json').read_text())
            sculpt(name,data)
            (dest/'skin.json').write_text(json.dumps(data))
            paint(name,source/'paint.png',dest/'paint.png')
            if name in ('boss_rain_crane','acs_boss_zhulong'): detail(name,data,dest/'paint.png')
            hide = target/('hide_near.png' if lod=='near' else 'hide.png')
            shutil.copy(dest/'paint.png',hide)
    run('import','--import')
    run('pack','--script','res://turnaround_pack.gd','--quit-after','10','--',*list(SOURCES)[:-1])
    run('stag','--script','res://sheet_pack.gd','--quit-after','10','--','boss_stone_deer')


if __name__ == '__main__': build(*map(Path,sys.argv[1:]))
