"""Exercise the actual GLB renderer on fixed identities, outfits, random seeds and extremes."""
import argparse
from copy import deepcopy
from hashlib import sha256
import logging
from pathlib import Path

import numpy as np
from PIL import Image

from anime_assets import ROOT
from anime_input import describe, validate
from anime_options import initial, style, tips, PRESETS
from anime_run import read_json, save_json, safe_name
from anime_score import comparison
from three_session import ThreeSession
from verify import decode

STYLES=('anime-plait','anime-bob','anime-cascade','anime-buns','anime-mist')
BOUNDS={'Height':(60,225),'Frame':(-1,1),'Jaw':(-1,1),'Spacing':(-1,1)}


def seeds():
    base=describe('Anime, áo khoác bất đối xứng, váy xòe, trâm sao')
    for seed in range(100,120):
        spec=initial(base,None,seed)
        spec['outfit'].update(hair=STYLES[seed%5],train='anime-streamers' if seed%2 else '')
        if spec['outfit']['hair']=='anime-mist':
            spec['outfit']['jewels']='tide-veil'
        yield f'seed-{seed}',spec,seed
    for key,limits in BOUNDS.items():
        for v in limits:
            spec=initial(base,None,102)
            spec['proportions'][key]=v
            yield f'{key}-{v}',spec,102


def identity():
    base=initial(describe('Anime, tóc nâu, mắt xanh ngọc, áo khoác bất đối xứng, váy xòe'),None,328)
    for style_id in STYLES[:3]:
        for i in range(2):
            spec=deepcopy(base)
            spec['outfit'].update(PRESETS[i],hair=style_id)
            yield f'{style_id}-{i}',spec,328
    looks=[dict(PRESETS[0],train='anime-streamers',jewels='anime-pin'),
           dict(top='cuirass',arms='plate-arms',skirt='cuisses',boots='greaves',shoulders='aegis'),
           dict(PRESETS[2],train='tide-stream',neck='tide-collar'),
           dict(top='jabot',arms='bells',skirt='lotus',boots='slippers',belt='sash')]
    for i,look in enumerate(looks):
        spec=deepcopy(base)
        spec['outfit'].update(look,hair='anime-bob')
        yield 'ensemble-'+str(i+1),spec,328


def controls():
    for name in ('shorekeeper','anime-yen','anime-mai'):
        report=read_json(ROOT/'logs'/'qa'/('control-'+name)/'report.json')
        if report['issues']:
            raise ValueError('Run the preset QA first')
        for hair,pin in [('anime-bob',''),('anime-mist','tide-veil')]:
            src=report['input']
            spec={key:deepcopy(src[key]) for key in ('outfit','proportions','dyes')}
            spec['outfit']=describe()['outfit']
            spec['outfit'].update(hair=hair,jewels=pin)
            spec['dyes']={'iris':'7560c5','hair':'88ceff','skin':'ffe5ef','gold':'c4d9f9','fabric':'2e4373'}
            yield name+'-'+hair,spec,217


def matched_faces(names):
    """Remove the outfit and pigment cues, retaining each actual fitted face."""
    for name in names:
        path=ROOT/'characters'/name/'v1'/'recipe.json'
        if path.resolve()!=path:
            raise ValueError('Use an original local design')
        original=read_json(path)
        validate(original)
        spec=describe()
        spec['proportions']=deepcopy(original['proportions'])
        spec['dyes']={'iris':'7560c5','hair':'88ceff','skin':'ffe5ef','gold':'c4d9f9','fabric':'2e4373'}
        yield name,spec,217


def facial_digest(path):
    doc,arr=decode(path)
    face=next(m for m in doc['meshes'] if m['name']=='anime')
    digest=sha256()
    for prim in face['primitives']:
        for key in ('POSITION','NORMAL','JOINTS_0','WEIGHTS_0','TEXCOORD_0'):
            digest.update(arr(prim['attributes'][key]).tobytes())
        for morph in prim['targets']:
            digest.update(arr(morph['POSITION']).tobytes())
        if doc['materials'][prim['material']]['name']=='anime-eye':
            p=arr(prim['attributes']['POSITION'])
            delta=arr(prim['targets'][face['extras']['targetNames'].index('Blink')]['POSITION'])
            closed=(p+delta).reshape(2,13,-1,3)
            if np.ptp(closed,axis=1).max()>.000001:
                raise ValueError('Incomplete blink '+str(path))
    return digest.hexdigest()


def measure(suite,session,labels):
    rows={}
    failed=[]
    for label,title in labels.items():
        folder=session.dest/label
        m=comparison(folder,None,None)
        proof=read_json(folder/'report.json')
        spec=proof['input']
        with Image.open(folder/'face0.png') as first, Image.open(folder/'neutral.png') as last:
            diff=int(np.abs(np.array(first,dtype=int)-np.array(last,dtype=int)).max())
        row={'case':title,'summary':proof['summary'],'skull_mm':proof['metrics']['skull_error_mm'],
             'neutral_mm':proof['metrics']['neutral_error_mm'],'pixel_delta':diff,
             'face':facial_digest(folder/'character.glb'),'eyes':m['visibility'],'torso':m['coverage'],
             'sha256':read_json(folder/'manifest.json')['sha256'],'locks':spec['design']['locks'],
             'seed':spec['design']['seed'],'review':'pending'}
        alerts=[a for a,eye in row['eyes'].items() if eye['warning']]
        if alerts or diff>1 or any(t['warning'] for t in row['torso'].values()):
            failed.append(label)
        if suite=='matching':
            path=ROOT/'results'/title/'v1'/'character.glb'
            if path.resolve()!=path or path.stat().st_size>96*1024*1024:
                raise ValueError('Use an original local GLB')
            row['same_face']=facial_digest(path)==row['face']
            if not row['same_face']:
                failed.append(label)
        rows[label]=row
    distinct=len({row['face'] for row in rows.values()})
    report={'suite':suite,'cases':rows,'warnings':failed,'distinct_faces':distinct}
    save_json(session.dest/'checks.json',report)
    print('STUDY',suite,'cases',len(rows),'distinct faces',distinct,'warnings',failed,flush=True)
    if suite=='identity' and distinct!=1 or suite=='controls' and distinct!=3:
        raise ValueError('Unexpected identity change')
    if failed:
        raise ValueError('Review visibility or reset warnings in checks.json')


def run():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('suite',choices=['controls','identity','seeds','matching'])
    parser.add_argument('--name',type=safe_name,required=True)
    parser.add_argument('--people',type=safe_name,nargs='+')
    args=parser.parse_args()
    if args.suite=='matching':
        if not args.people or not 2<=len(args.people)<=12 or len(set(args.people))!=len(args.people):
            parser.error('Provide 2 to 12 different design ids in --people')
    elif args.people:
        parser.error('--people is for matching only')
    session=ThreeSession(args.name)
    session.preview=False
    labels={}
    jobs=[]
    source=matched_faces(args.people) if args.people else {'seeds':seeds,'identity':identity,'controls':controls}[args.suite]()
    for i,(title,spec,seed) in enumerate(source,1):
        cut,art=style(seed,None)
        art['tips']=tips(spec['dyes'])
        label='v'+str(i)
        labels[label]=title
        jobs.append((label,spec,cut,art,['face'],seed,seed))
    save_json(session.source/'cases.json',labels)
    session.build(jobs)
    measure(args.suite,session,labels)


if __name__=='__main__':
    try:
        run()
    except Exception:
        logging.exception('Web verification failed')
        raise
