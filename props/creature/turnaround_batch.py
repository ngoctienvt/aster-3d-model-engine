from pathlib import Path
import shutil,sys,subprocess,json
from concept_hull import register,sculpt
from turnaround_paint import finish
base=Path(__file__).resolve().parent
root=base.parents[1]
plan,work,dest,blender,godot=map(Path,sys.argv[1:6])
slot=[sys.executable,plan/'build-slot.py','--']
game=plan.parents[1]/'game/assets/cultivation-together'
assets=work/'assets/cultivation-together'
assets.mkdir(exist_ok=True,parents=True)
recipes={'boss_ember_tiger':('quadruped',[154,600],370,2.04,94,[(212,6),(240,32),(275,57),(340,83),(415,65),(479,51),(566,70),(622,51),(652,20),(757,21)],'guard61'),
         'acs_boss_long':('serpent',[125,636],385,6.78,75,[(178,6),(210,14),(240,29),(280,34),(346,31),(420,29),(531,23),(600,21),(664,14),(723,23),(810,5)],'sky60')}
if 'sky' in sys.argv:
    from sky_profiles import profiles
    recipes=profiles
sources={}
if 'companions' in sys.argv:
    from companion_profiles import profiles,sources
    recipes=profiles
if 'wild' in sys.argv:
    from wild_profiles import profiles
    recipes=profiles
    if 'pasture' in sys.argv:
        from wild_profiles import pasture
        recipes=pasture
    if 'wetland' in sys.argv:
        from wild_profiles import wetland
        recipes=wetland
names=list(recipes)
crests={
    'Cattle':[[(258,322,17,13),(264,343,45,10),(274,363,62,7),(289,368,65,4),(298,362,51,1.8)]],
    'Fei':[[(257,329,20,13),(256,353,55,12),(262,381,75,9),(279,394,81,6),(297,401,67,2)]],
    'Boar':[[(108,318,29,10),(115,306,44,8),(129,302,49,5),(147,310,47,1.8)]],
    'boss_ember_tiger':[
        [(226,277,0,43),(235,300,0,39)],
        [(243,286,29,14),(266,282,36,10),(272,285,37,6)],
        [(210,282,36,21),(188,295,48,13),(164,296,51,3)],
        [(197,310,42,24),(164,327,54,18),(142,321,56,4)]],
    'acs_boss_long':[
        [(220,227,0,14),(211,204,0,8),(207,190,0,5)],
        [(206,228,0,8),(201,210,0,5),(201,193,0,3)],
        [(212,204,7,4),(205,199,27,3),(200,199,49,2.7),(188,205,63,2.4),(168,210,66,2.2),(146,204,60,1.6)],
        [(226,239,11,9),(236,254,28,7),(241,275,47,4),(238,294,57,1.8)],
        [(223,238,12,8),(218,258,32,7),(211,278,46,3),(202,285,51,1.8)],
        [(231,239,9,7),(252,251,19,5),(266,271,26,4),(282,285,23,3),(301,292,29,1.8)],
        [(252,251,19,5),(263,253,38,3),(274,267,46,1.8)],
        [(231,255,18,7),(246,286,30,4),(255,311,43,2.2),(271,329,47,1.7)]]}
def run(label,args):
    with (work/(label+'.log')).open('w') as output:
        result=subprocess.run(args,stdout=output,stderr=subprocess.STDOUT)
    log=(work/(label+'.log')).read_text(errors='replace');print(label,result.returncode,log[-620:],flush=True)
    if result.returncode or 'SCRIPT ERROR' in log:raise RuntimeError(label)
if 'build' in sys.argv:
    for name,(body,cuts,center,height,radius,sections,rig) in recipes.items():
        folder=work/name
        info=register(plan/'concepts'/(sources.get(name,name)+'.png'),folder,cuts,center,height,body)
        info.update(radius=radius,sections=sections,crests=crests.get(name,[]))
        if 'wild' in sys.argv:info.update(companion=True,wild=True,limits=[5900,1460])
        if body in ('fan','drake'):
            info.update(young=name.startswith('Mini'),dimension=height,axis=2 if name.startswith('Mini') else 0 if body=='fan' else 1)
        if 'companions' in sys.argv:
            info.update(companion=True,source=sources.get(name,name),mantle=name.startswith('LsPanda'),compact=name=='LsPandaXiu',limits=[5900,1460] if name=='Panda' else [7900,1950])
            if body=='drake':info.update(far_depth_scale=0.33,limits=[7900,1998])
            if body in ('fan','drake'):info.update(young=True,axis=0 if body=='fan' else 1)
        (folder/'sheet.json').write_text(json.dumps(info,indent=2))
        sculpt(folder,info)
    run('reduce',slot+[blender,'-b','--factory-startup','--python-exit-code','1','-P',base/'turnaround_reduce.py','--',work])
if 'paint' in sys.argv:
    for name in names:
        for lod in ['near','far']:finish(work,name,lod,root/'_tmp'/recipes[name][-1])
for file in ['project.godot','toon.gdshader','ink-line.gdshader','cultivation-showcase.gd']:shutil.copy(root/'_tmp/s91'/file,work)
for file in ['turnaround_pack.gd','turnaround_angles.gd']:shutil.copy(base/file,work)
for house in ['ct_well','ct_stove','ct_store']:shutil.copy(game/(house+'.glb'),assets)
if 'pack' in sys.argv:
    packer=slot+[godot,'--headless','--path',work,'--script','res://turnaround_pack.gd','--']
    groups={}
    for name in names:
        group='acs_mini_beasts' if name.startswith('Mini') else name
        if 'companions' in sys.argv:group=('acs_wild_beasts/' if name=='Panda' else 'acs_lingshou/')+name
        if 'wild' in sys.argv:group='acs_wild_beasts/'+name
        groups[name]=group
        for lod in ('near','far'):
            (work/f'{name}_lod_{lod}'/'.gdignore').touch(exist_ok=True)
    entries=[f'{name}={group}' for name,group in groups.items()]
    run('prepare',packer+['--prepare',*entries])
    run('import',slot+[godot,'--headless','--path',work,'--import'])
    run('pack',packer+entries)
    ids=[]
    for name,group in groups.items():
        target=dest/'creatures'/group
        target.mkdir(exist_ok=True,parents=True)
        source=assets/'creatures'/name
        for scene in source.glob('*.scn'):
            shutil.copy(scene,target/(('MiniFeng_' if name=='MiniFeng' else '')+scene.name))
        for texture in (assets/'creatures'/group).glob(('MiniFeng_' if name=='MiniFeng' else '')+'hide*.png'):
            for suffix in ('','.import'):
                shutil.copy(str(texture)+suffix,target/(texture.name+suffix))
        if group not in ids:ids.append(group)
    if 'companions' in sys.argv:ids=['acs_lingshou']
    if 'wild' in sys.argv:ids=['acs_wild_beasts']
    run('check',[sys.executable,'-X','utf8',plan/'check-asset-list.py','--root',dest,'--only',','.join(ids)])
if 'angles' in sys.argv:run('angles',slot+[godot,'--path',work,'--resolution','768x768','--audio-driver','Dummy','--quit-after','1600','--script','res://turnaround_angles.gd','--',*names])
if 'game' in sys.argv:
    local=work.with_name(work.name+'game')
    shutil.copytree(game.parents[1],local,dirs_exist_ok=True,ignore=shutil.ignore_patterns('.git','*.csproj.user'))
    for name in names:shutil.copytree(assets/'creatures'/name,local/'assets/cultivation-together/creatures'/name,dirs_exist_ok=True)
    shutil.copy(base/'turnaround_game.gd',local)
    run('game',slot+[godot,'--path',local,'--disable-vsync','--resolution','1920x1080','--audio-driver','Dummy','--quit-after','500','--script','res://turnaround_game.gd','--',*names])
    run('proof',[sys.executable,base/'turnaround_proof.py',work,local,plan/'runs'/dest.name,*names])
if 'show' in sys.argv:
    entries=[dict(file=house+'.glb',group='building',x=offset*4,z=-5) for offset,house in enumerate(['ct_well','ct_stove','ct_store'],-1)]
    entries.extend(dict(file='creatures/'+name+'/near.scn',group='creature',x=offset*6-3,z=3) for offset,name in enumerate(names))
    (work/'entries.json').write_text(json.dumps(entries))
    show=work/'showcase';show.mkdir(exist_ok=True)
    run('showcase',slot+[godot,'--path',work,'--resolution','1280x720','--audio-driver','Dummy','--script','res://cultivation-showcase.gd','--','res://entries.json',show])
