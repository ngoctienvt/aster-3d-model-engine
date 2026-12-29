"""Rebuild personal pieces from bounded cut parameters and version them by content."""
from hashlib import sha256
import json
import logging
import re
import shutil
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import anime_atelier
import anime_maps
from anime_hair import STYLES
from hairdeck_source import PIECE, read_cards
from glb import Part
from verify import read

ROOT=Path(__file__).resolve().parents[1]
STAGE=ROOT/'.build'/'designs'
RUNTIME=ROOT/'godot'/'character'/'designs'
MAKERS={'anime-pin':anime_atelier.pin,'anime-flare':anime_atelier.flare,
        'anime-coat':anime_atelier.coat,'anime-streamers':anime_atelier.streamer,
        **dict.fromkeys(STYLES,anime_atelier.tailored_hair)}
SLOTS={'hair':(*STYLES,PIECE),'jewels':('anime-pin',),'top':('anime-coat',),
       'skirt':('anime-flare',),'train':('anime-streamers',)}
LIMITS={'hair':{'sweep':(-1.,1.),'clearance':(0.,2.6),'plait':(31.,58.),'spread':(.25,1.7),'forehead':(0.,1.),
                'knot':(0.,1.),'tendrils':(0.,1.),'wrap':(-1.,1.),'flow':(0.,1.)},
        'jewels':{'petals':(4,9),'width':(2.,4.4),'high':(-2.,3.),'side':(-1,1),'thickness':(.18,.73)},
        'top':{'bias':(-1.,1.),'ease':(.75,2.1),'folds':(3,9)},
        'skirt':{'bias':(-1.,1.),'ease':(.52,1.9),'folds':(7,13),'length':(31.,49.)},
        'train':{'length':(42.,80.),'wave':(.32,1.6)}}
DECK_LIMITS={'clearance':(0.,2.6),'length':(.5,1.5),'spread':(.5,1.7),'recolor':(0,1),
             'fringe_left':(.55,1.4),'fringe_right':(.55,1.4),'sidelocks':(.55,1.4)}


def verify_cut(cut, hair=None):
    if not isinstance(cut,dict):
        raise ValueError('Expected cut by slot')
    for slot,fields in cut.items():
        if slot not in LIMITS or not isinstance(fields,dict):
            raise ValueError('Invalid piece')
        limits=DECK_LIMITS if slot=='hair' and hair==PIECE else LIMITS[slot]
        for k,value in fields.items():
            if k not in limits or type(value) not in (int,float):
                raise ValueError(f'Invalid parameter {slot}.{k}')
            low,high=limits[k]
            if not low<=value<=high or (k in ('side','petals','folds','recolor') and type(value)!=int) or (k=='side' and not value):
                raise ValueError(f'Out of bounds {slot}.{k}')


def textile(dest,seed):
    # RGB stores gold thread, a contrasting motif, and a woven ground.
    rng=np.random.default_rng(seed)
    size=1536
    t=np.arange(size)*np.pi*2/size
    u,v=np.meshgrid(t,t)
    fabric=Image.fromarray(np.uint8((.52+.42*np.cos(12*u+1.27*np.sin(6*v))*np.cos(8*v))*255))
    layers=[Image.new('L',(size,size)) for _ in range(2)]
    gold,pale=map(ImageDraw.Draw,layers)
    petals=int(rng.integers(4,9))
    a=np.linspace(0,2*np.pi,125)
    phase=float(rng.uniform(0,1.1))
    for row in range(5):
        for col in range(3):
            x=(col+.5)*size/3
            y=(row+.5)*size/5
            for n,r,pen in [(0,111,gold),(1,76,pale),(2,36,gold)]:
                radius=r*(.73+.27*np.cos(petals*a+phase+row*.32))
                pen.line(list(zip(x+radius*np.cos(a),y+radius*np.sin(a))),fill=242,width=5+2*n)
            gold.polygon([(x-10,y),(x,y-23),(x+10,y),(x,y+23)],fill=255)
    for x in (8,25,size-25,size-8):
        gold.line((x,0,x,size),fill=226,width=7)
    Image.merge('RGB',(*layers,fabric)).resize((768,768),Image.Resampling.LANCZOS).save(dest/'brocade.png')


def silhouette(obj):
    # Inspect actual geometry before serializing. A flat or degenerate piece is rejected.
    items=[part for group in obj.surfaces.values() for part in group]
    points=np.vstack([v[0] for v in items])
    if not np.isfinite(points).all() or min(np.ptp(points,axis=0))<.002:
        raise ValueError('Invalid dimensions '+obj.name)
    span=np.ptp(points,axis=0)
    lo=points.min(axis=0)
    canvas=Image.new('L',(256,128))
    draw=ImageDraw.Draw(canvas)
    for xyz,n,c,uv,j,w,f in items:
        if not np.isfinite(uv).all() or len(uv)!=len(xyz) or not np.any(np.ptp(uv,axis=0)>0):
            raise ValueError('Invalid UV '+obj.name)
        for column,axis in enumerate((0,2)):
            p=(xyz-lo)*117./max(span[axis],span[1])
            projected=np.stack((p[:,axis]+5+128*column,122-p[:,1]),axis=-1)
            for tri in projected[f]:
                draw.polygon(tri.ravel().tolist(),fill=255)
    if np.count_nonzero(canvas)<180:
        raise ValueError('Insufficient silhouette '+obj.name)
    return canvas


def face_settings(spec):
    profile=spec['proportions']
    data={k:profile.get(k,0.) for k in ('Bridge','Sockets','Cheeks','Taper','Jaw','Chin','Spacing')}
    data.update({k:profile[k] for k in ('JawArc','ChinPoint','FaceLength','NoseDrop') if k in profile})
    return data


def publish(files,expected=None):
    digest=sha256(b'Aster personal mesh 1')
    for item in files:
        digest.update(item.read_bytes())
    rev=digest.hexdigest()[:24]
    if expected and rev!=expected:
        raise ValueError('Changed content in saved variant')
    output=STAGE/rev
    if not output.resolve().is_relative_to(ROOT) or output.is_symlink():
        raise ValueError('Unsafe staging directory')
    output.mkdir(exist_ok=True,parents=True)
    for item in files:
        path=output/item.name
        if path.is_symlink() or (path.exists() and path.read_bytes()!=item.read_bytes()):
            raise ValueError('Different content in versioned asset')
        if not path.exists():
            with path.open('xb') as out:
                out.write(item.read_bytes())
    return rev


def cache_key(name,settings,deck,dyes,hair_controls=None):
    key=[name,settings]
    if name==PIECE:
        if deck is None:
            raise ValueError('Supply HairDeck cards or a saved design with its source cards')
        key.extend([deck.origin['cards_sha256'],dyes.get('hair'),hair_controls])
    return json.dumps(key,sort_keys=True)


def inherit(parent,folder,metrics,cache):
    """Reuse the approved bytes when the personal cut and its dependencies did not change."""
    saved=parent['design']
    deck=None
    for slot,record in saved['assets'].items():
        name,rev=record['id'],record['rev']
        if not isinstance(rev,str) or not re.fullmatch('[0-9a-f]{24}',rev):
            raise ValueError('Invalid saved revision')
        if slot=='face_sdf' and name=='anime-sdf':
            settings=face_settings(parent)
            names=[name+'.png']
        elif slot=='brocade' and name=='brocade':
            settings=saved['pattern_seed']
            names=[name+'.png']
        elif slot in SLOTS and name in SLOTS[slot] and name==parent['outfit'][slot]:
            settings=saved['cut'][slot]
            names=[name+'.glb']+([name+'-shadow.png'] if slot=='hair' else [])
        else:
            raise ValueError('Bad saved garment specification')
        local=folder/'assets'/name
        src=local if all((local/k).is_file() for k in names) else STAGE/rev
        files=[src/k for k in names]
        if any(p.is_symlink() or not p.resolve().is_relative_to(folder.resolve() if src==local else STAGE.resolve())
               or not p.is_file() or p.stat().st_size>48*1024*1024 for p in files):
            raise ValueError('Unsafe asset path')
        publish(files,rev)
        if name==PIECE:
            cards=local/'cards.json'
            if not cards.resolve().is_relative_to(folder.resolve()):
                raise ValueError('HairDeck source outside saved design')
            deck=read_cards(cards)
            if deck.origin['cards_sha256']!=record.get('cards_sha256'):
                raise ValueError('Changed HairDeck source in saved design')
        cache[cache_key(name,settings,deck,parent['dyes'],parent.get('hair_controls') if name==PIECE else None)]=(record,metrics.get(slot,{}))
    return deck


def bake_assets(spec,cut,pattern_seed,art,locks,seed,stage,cache,deck=None):
    verify_cut(cut,spec['outfit']['hair'])
    target=stage/'assets'
    target.mkdir(exist_ok=True,parents=True)
    assets={}
    details={}
    def build(slot,name,settings):
        hc=spec.get('hair_controls') if name==PIECE else None
        key=cache_key(name,settings,deck,spec['dyes'],hc)
        if key not in cache:
            dest=target/name
            dest.mkdir(exist_ok=True)
            metrics={}
            if slot=='face_sdf':
                anime_maps.face(dest,settings)
                files=[dest/'anime-sdf.png']
            elif slot=='brocade':
                textile(dest,settings)
                files=[dest/'brocade.png']
            else:
                part=Part(name)
                if name==PIECE:
                    from hairdeck_mesh import make
                    active_deck=deck
                    gmap=None
                    if hc:
                        from hairdeck_groups import analyze_deck, apply_region_controls, save_group_map
                        gmap=analyze_deck(deck,proportions=spec.get('proportions'),
                                          locks=hc.get('locks'),overrides=hc.get('overrides'))
                        if hc.get('regions'):
                            active_deck=apply_region_controls(deck,gmap,hc['regions'],
                                                              proportions=spec.get('proportions'))
                        save_group_map(dest/'hair-groups.json',gmap)
                    make(part,active_deck,dye=spec['dyes'].get('hair','49375e'),
                         hair_controls=hc,group_map=gmap,**settings)
                else:
                    MAKERS[name](part,**settings)
                outline=silhouette(part)
                outline.save(dest/'outline.png')
                files=[dest/(name+'.glb')]
                metrics=part.save(files[0])
                read(files[0])
                if slot=='hair':
                    anime_maps.fringe(dest,part,exclude_scalp=bool(hc))
                    files.append(dest/(name+'-shadow.png'))
            rev=publish(files)
            record={'id':name,'rev':rev}
            if name==PIECE:
                record['cards_sha256']=deck.origin['cards_sha256']
            cache[key]=(record,metrics)
            logging.info('personal %s %s %s',slot,rev,metrics)
        assets[slot],details[slot]=cache[key]
        # A picked variant must remain portable after drafts and staging caches disappear.
        if not stage.name.startswith('try'):
            folder=target/name
            folder.mkdir(exist_ok=True)
            if name==PIECE:
                deck.save(folder)
            source=STAGE/assets[slot]['rev']
            suffixes=['.glb'] if slot in SLOTS else ['.png']
            if slot=='hair':
                suffixes.append('-shadow.png')
            for suffix in suffixes:
                item=source/(name+suffix)
                if item.is_file() and not (folder/item.name).exists():
                    shutil.copyfile(item,folder/item.name)
    for slot,names in SLOTS.items():
        name=spec['outfit'][slot]
        if name in names:
            build(slot,name,cut.get(slot,{}))
    facial=face_settings(spec)
    build('face_sdf','anime-sdf',facial)
    if spec['outfit']['top'] in ('anime-coat','tide-silk') or 'skirt' in assets or 'train' in assets:
        build('brocade','brocade',pattern_seed)
    spec['design']={'version':1,'assets':assets,'locks':locks,'art':art,'seed':seed,
                    'cut':cut,'pattern_seed':pattern_seed}
    spec.setdefault('identity_seed',seed)
    return details
