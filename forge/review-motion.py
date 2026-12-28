"""Compare matching Godot motion audits, then build pose sheets for human review."""
import argparse
import json
import re
from pathlib import Path
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
QA=ROOT/'logs/qa'
COMMON=('Idle','Walk','Jog','Run','TurnLeft','TurnRight','Guard','Slash','Thrust','Combo',
        'HeavyCombo','Block','Dodge','Hit','Fall','GetUp','Charge','Cast','StaffGuard','Drink')


def read(label):
    if not re.fullmatch('[a-z][a-z0-9-]{0,47}',label):
        raise ValueError('Invalid audit id')
    doc=json.loads((QA/label/'motion.json').read_text(encoding='utf8'))
    if doc['failures'] or not doc['frames'] or not doc['presets']:
        raise ValueError('Incomplete audit')
    return doc


def compare(old,new):
    for key in ['hz','frames','clips']:
        if old[key]!=new[key]:
            raise ValueError('Incompatible '+key)
    if old['presets'].keys()!=new['presets'].keys():
        raise ValueError('Different characters')
    rows=[]
    for name,clips in new['presets'].items():
        before=old['presets'][name]
        if clips.keys()!=before.keys() or len(clips)!=new['clips']:
            raise ValueError('Different clip lists')
        for key,clip in clips.items():
            base=before[key]
            if base['frames']!=clip['frames']:
                raise ValueError('Duration changed '+key)
            issues=list(clip['issues'])
            for field,index,margin in [('peak',0,15),('rotation',2,5),('enter',0,20),('leave',0,20)]:
                if clip[field][index]>base[field][index]*1.15+margin:
                    issues.append('increased '+field)
            if issues:
                rows.append({'actor':name,'clip':key,'check':issues,'frame':clip['rotation_frame']
                             if 'rotation' in clip['issues'] else clip['peak_frame']})
    return sorted(rows,key=lambda row:row['clip'] not in COMMON)


def sheet(folder,keys,columns,width,dest):
    index=json.loads((folder/'index.json').read_text())
    height=round(width*.625)
    out=Image.new('RGB',(columns*width,((len(keys)+columns-1)//columns)*(height+19)),'#101928')
    draw=ImageDraw.Draw(out)
    for j,key in enumerate(keys):
        start,count=index[key]
        if not isinstance(start,int) or not isinstance(count,int) or count<1:
            raise ValueError('Invalid frame index')
        i=start+count//2
        with Image.open(folder/f'{i:04d}.jpg') as image:
            image=image.resize((width,height),Image.Resampling.LANCZOS)
            x,y=j%columns*width,j//columns*(height+19)
            out.paste(image,(x,y))
            draw.text((x+4,y+height+2),key,fill='#efe0c4')
    out.save(dest,quality=93)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('--sheets',action='store_true')
    args=parser.parse_args()
    old,new=read(args.before),read(args.after)
    rows=compare(old,new)
    dest=QA/args.after
    (dest/'review.json').write_text(json.dumps({'before':old['issues'],'after':new['issues'],
        'inspect':rows},indent=2),encoding='utf8')
    if args.sheets:
        keys=sorted(next(iter(new['presets'].values())))
        folder=ROOT/'.build/library'
        sheet(folder,keys,8,174,dest/'library.jpg')
        sheet(folder,COMMON,4,262,dest/'common.jpg')
    print('Comparison',old['issues'],'->',new['issues'],'review',len(rows))
    raise SystemExit(int(bool(rows)))
