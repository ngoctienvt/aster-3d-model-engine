"""python props/ct-icons.py GAME_ASSETS PLAN GODOT OUTPUT WORK [--draft]"""
import json, shutil, subprocess, sys
from pathlib import Path
from PIL import Image, ImageFilter, ImageEnhance

assets, plan, godot, output, work = map(lambda value: Path(value).resolve(), sys.argv[1:6])
draft = '--draft' in sys.argv
work.mkdir(parents=True, exist_ok=True)
project = work/'studio'
source = project/'assets/cultivation-together'
shutil.copytree(assets, source, dirs_exist_ok=True, ignore=shutil.ignore_patterns('*.import','icons'))
(project/'project.godot').write_text('config_version=5\n')
shutil.copyfile(Path(__file__).with_suffix('.gd'), project/'capture.gd')
jobs = []
groups = {}
for key in 'wall door bed store well stove field forge lab cold seat focus gate tower hall pen core'.split():
    jobs.append([key, 'ct_wheat_crop.glb' if key=='field' else 'ct_'+key+'.glb', {'wall':'straight_full','field':'ripe'}.get(key,'')])
    groups[key]='buildings'
for folder in ['characters','creatures']:
    for scene in sorted((assets/folder).glob('*/near.scn')):
        key=scene.parent.name
        groups[key]='portraits'
        jobs.append([key,scene.relative_to(assets).as_posix(),''])
for key in 'soup salve wood_sword steel_sword coat armor bait silver seal_north seal_west seal_east secret_book'.split():
    groups[key]='items'
    if key.endswith('sword'): jobs.append([key,'characters/hand_weapons.glb',key])
    elif key in ('coat','armor'): jobs.append([key,'characters/wear_'+('warm_coat' if key=='coat' else key)+'/wear.scn',''])
    elif key in ('soup','salve','bait'): jobs.append([key,'ct_stock.glb',key+'_1'])
    else: jobs.append([key,'',''])
(work/'jobs.json').write_text(json.dumps(jobs))
with (work/'capture.log').open('wb') as log:
    result=subprocess.run([sys.executable,plan/'build-slot.py','--',godot,'--path',project,'--rendering-method','gl_compatibility','--audio-driver','Dummy','--resolution','320x180','--script','res://capture.gd','--',work, '224' if draft else '768'],stdout=log,stderr=subprocess.STDOUT,timeout=240)
print(result.returncode,(work/'capture.log').read_text(errors='replace')[-700:])
for file in (plan.parents[1]/'docs/cultivation-together/items').glob('*.png'):
    groups[file.stem]='items'
for key,group in groups.items():
    base=plan.parents[1]/'docs/cultivation-together/items'/(key+'.png')
    concept=plan/'concepts'/('icon-'+key+'.png')
    raw=work/(key+'-45.png')
    path=base if base.exists() else concept if concept.exists() else raw
    if not path.exists():
        print('missing',key)
        continue
    size=512 if group=='items' else 256
    image=Image.open(path).convert('RGBA')
    if path!=base:
        if path==concept and image.getextrema()[3][0]==255:
            image.putalpha(image.convert('L').point(lambda light:min(255,(255-light)*12)))
        crop=image.crop(image.getbbox())
        scale=size*.87/max(crop.size)
        crop=crop.resize(tuple(max(1,round(value*scale)) for value in crop.size),Image.Resampling.LANCZOS)
        image=Image.new('RGBA',(size,size))
        image.alpha_composite(crop,((size-crop.width)//2,(size-crop.height)//2))
        outline=Image.new('RGBA',image.size,'#263334')
        outline.putalpha(image.getchannel('A').filter(ImageFilter.MaxFilter(13 if size==512 else 5)))
        image=Image.alpha_composite(outline,ImageEnhance.Color(image).enhance(1.15))
    dest=output/'icons'/group/(key+'.png')
    dest.parent.mkdir(parents=True,exist_ok=True)
    image.resize((size,size),Image.Resampling.LANCZOS).save(dest)
result.check_returncode()
