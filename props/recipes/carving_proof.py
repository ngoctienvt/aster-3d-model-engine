import json
import os
import shutil
import struct
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


work = Path('_tmp/s82').resolve()
plan = Path('E:/CultivationTogether/plans/261229-1806-asset-production')
name = 'acs_statues_sacred'
output = work/name
stage = work/'studio'
assets = stage/'assets/cultivation-together'
assets.mkdir(exist_ok=True,parents=True)
previous = Path('_tmp/s84/studio')
references = ['ct_well','ct_stove','ct_store']
godot = next((Path.home()/'Desktop').glob('Godot_v4.8*mono*/*/*console.exe'))
python = sys.executable
slot = [python,plan/'build-slot.py','--']
os.environ.update(PROP_OUT=str(work),CARVING_PYTHON=python,CARVING_SOURCE=str(work/'patterns'))


def run(label,command):
    log = work/(label+'.log')
    with log.open('wb') as stream:
        result = subprocess.run(command,stdout=stream,stderr=subprocess.STDOUT,timeout=160)
    print(label,result.returncode,log.read_text(errors='replace')[-450:])
    result.check_returncode()


if 'build' in sys.argv:
    run('prepare',[python,'props/recipes/carving_paint.py','prepare',plan/'concepts','E:/ct-lanes/B/_tmp/s75',work/'patterns'])
    run('build',slot+['C:/Program Files/Blender Foundation/Blender 5.2/blender.exe','-b','--factory-startup','--python-exit-code','1','-P','props/forge.py','--',name])
    run('mesh',[python,'props/check.py',name])
report = json.loads((output/'report.json').read_text())
parts = report['parts']
glb = name+'.glb'
shutil.copy2(output/glb,assets/glb)
for ref in references:
    shutil.copy2(plan.parents[1]/'game/assets/cultivation-together'/(ref+'.glb'),assets/(ref+'.glb'))
for file in ['capture.gd','project.godot']:
    shutil.copy2(previous/file,stage/file)
with (output/glb).open('rb') as stream:
    stream.seek(12)
    length = struct.unpack('<I',stream.read(4))[0]
    stream.seek(20)
    data = json.loads(stream.read(length))
triangles = {mesh['name']:sum(data['accessors'][prim['indices']]['count']//3 for prim in mesh['primitives']) for mesh in data['meshes']}
print(triangles)
assert max(triangles.values())<=6000 and set(triangles)==set(parts)
jobs = [[part,glb,part] for part in parts]+[[ref,ref+'.glb',''] for ref in references]
(work/'jobs.json').write_text(json.dumps(jobs))
if 'capture' in sys.argv:
    run('studio',slot+[godot,'--path',stage,'--audio-driver','Dummy','--resolution','640x480','--script','res://capture.gd','--',work,'480'])
    pages = []
    for number in range(2):
        models = [dict(file=ref+'.glb',parts='',across=(idx-1)*5,depth=-5) for idx,ref in enumerate(references)]
        models += [dict(file=glb,parts=part,across=(idx-2)*3,depth=-.5) for idx,part in enumerate(parts[number*5:number*5+5])]
        pages.append(dict(name='game'+str(number),models=models))
    (work/'game-jobs.json').write_text(json.dumps(pages))
    run('game',slot+[godot,'--path',plan.parents[1]/'game','--audio-driver','Dummy','--resolution','1920x1080','--fixed-fps','60','--script',Path('props/viewer/ct-game-proof.gd').resolve(),'--',work])


def paste(board,image,box):
    image = image.convert('RGBA')
    image = image.crop(image.getbbox())
    left,top,width,height = box
    image.thumbnail((width,height),Image.Resampling.LANCZOS)
    board.paste(image,(left+(width-image.width)//2,top+(height-image.height)//2),image)


board = Image.new('RGB',(1100,760),'#e7e4d9')
for index,part in enumerate(parts):
    paste(board,Image.open(work/(part+'-225.png')),(index%5*220,index//5*215,215,210))
for page in range(2):
    image = Image.open(work/('game%d.png'%page))
    print(image.size)
    paste(board,image,(550*page,430,550,330))
board.save(work/'draft.jpg',quality=93)

if 'deliver' in sys.argv:
    delivery = Path('_tmp/deliver/S82').resolve()
    delivery.mkdir(exist_ok=True,parents=True)
    shutil.copy2(output/glb,delivery/glb)
    run('check-list',[python,'-X','utf8',plan/'check-asset-list.py','--root',delivery,'--only',name])
    run('showcase',[python,'godot/tools/cultivation-showcase.py','--plan',plan,'--godot',godot,'--root',delivery,'--out',work/'showcase','--only',name,'--reference',plan/'concepts/statue_lion.png'])
    print(json.loads((work/'showcase/report.json').read_text())['issues'])

if 'sheet' in sys.argv:
    sheet = Image.new('RGB',(2400,2020),'#f1eee6')
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',25)
    small = ImageFont.truetype('C:/Windows/Fonts/arial.ttf',19)
    names = ['statue_sage_a','statue_sage_b','statue_sage_c','statue_lion','LsDragon','LsPhoenix','LsXuanWu','LsFox','LsPanda','LsDog']
    for page in range(2):
        top = page*1010
        draw.rectangle((0,top,2400,top+57),fill='#183d43')
        draw.text((30,top+13),'S82   /   TAM THANH     +     LINH THÚ         •         225°    /    BẢN VẼ                  45°    /    135°    /    225°    /    315°',font=font,fill='white')
        for col in range(5):
            idx = page*5+col
            part = parts[idx]
            left = col*480
            draw.rectangle((left+6,top+68,left+473,top+493),fill='#fffefa')
            draw.text((left+20,top+76),part+'   •   '+str(triangles[part])+' tri',font=small,fill='#183d43')
            folder = work/'patterns'/names[idx]
            ref = Image.open(folder/'design.jpg')
            view = json.loads((folder/'sheet.json').read_text())['views'][0]
            start,end = view['span']
            ref = ref.crop((start,ref.height-view.get('height',ref.height),end,ref.height))
            paste(sheet,ref,(left+262,top+114,202,245))
            paste(sheet,Image.open(work/(part+'-225.png')),(left+12,top+108,248,254))
            for number,angle in enumerate([45,135,225,315]):
                paste(sheet,Image.open(work/(part+'-'+str(angle)+'.png')),(left+10+number*116,top+374,108,106))
        image = Image.open(work/('game%d.png'%page))
        center,mid = image.width//2,image.height//2
        crop = image.crop((center-485,mid-205,center+485,mid+107))
        sheet.paste(crop.resize((1455,468),Image.Resampling.LANCZOS),(25,top+512))
        draw.text((1510,top+528),'F6    /    45°    /    Zoom 32 ô    •    Godot 4.8',font=font,fill='#183d43')
        draw.text((1510,top+572),'Ba nhà mẫu   /   Giếng    •    Bếp    •    Kho',font=small,fill='#183d43')
        for number,ref in enumerate(references):
            paste(sheet,Image.open(work/(ref+'-45.png')),(1510+number*288,top+613,264,200))
        for number,part in enumerate(parts[page*5:page*5+5]):
            paste(sheet,Image.open(work/(part+'-45.png')),(1510+number*171,top+821,145,148))
    target = plan/'runs/S82/sheet.png'
    target.parent.mkdir(exist_ok=True)
    sheet.save(target)
    print(target)
