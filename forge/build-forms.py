from pathlib import Path
import json, shutil, subprocess, sys

base = Path.cwd()
plan, work = [Path(arg).resolve() for arg in sys.argv[1:3]]
qa = work/'qa'
root = qa/'assets/cultivation-together'
chars = root/'characters'
game = plan.parents[1]/'game'
godot = next(Path.home().glob('Desktop/Godot_v4.8-stable_win64.exe/*console.exe'))
mono = next(Path.home().glob('Desktop/Godot_v4.8-stable_mono_win64/**/*console.exe'))


def execute(name,*args):
    log = work/(name+'.log')
    with log.open('wb') as stream:
        result = subprocess.run([sys.executable,plan/'build-slot.py','--',*args],stdout=stream,stderr=subprocess.STDOUT,timeout=300)
    text = log.read_text(errors='replace')
    print(name,result.returncode,text[:350],text[-150:])
    if result.returncode or 'ERROR:' in text: raise RuntimeError(log)


def render(script,folder,width):
    out = work/folder
    out.mkdir(exist_ok=True)
    execute(folder,godot,'--path',qa,'--audio-driver','Dummy','--resolution',width,'--script',script,'--',qa/'entries.json',out)
    report = json.loads((out/'report.json').read_text())
    print(len(report['assets']),len(report['frames']),report['issues'])
    assert not report['issues'] and len(report['assets'])==21


if __name__=='__main__':
    chars.mkdir(parents=True,exist_ok=True)
    if not (qa/'project.godot').exists(): shutil.copy(base/'_tmp/s55/project.godot',qa)
    for name in ['shared','npc_guard']:
        shutil.copytree(game/'assets/cultivation-together/characters'/name,chars/name,dirs_exist_ok=True)
    for name in ['ct_well','ct_stove','ct_store']:
        shutil.copy(next((game/'assets/cultivation-together').rglob(name+'.glb')),root)
    subprocess.run([sys.executable,'forge/measure-forms.py',plan/'concepts',chars],check=True)
    execute('build',godot,'--headless','--path',qa,'--script',base/'godot/tools/acs-forms.gd')
    if len(sys.argv)==3:
        render(base/'_tmp/s55/draft.gd','draft','1920x1080')
    else:
        dest = Path(sys.argv[3]).resolve()/'characters'
        for name in ['acs_puppet','acs_dragon_servants','acs_yaoguai','shared']:
            shutil.copytree(chars/name,dest/name,dirs_exist_ok=True,ignore=shutil.ignore_patterns('*.import','*.uid'))
        subprocess.run([sys.executable,'-X','utf8',plan/'check-asset-list.py','--root',dest.parent,'--only','acs_puppet,acs_dragon_servants,acs_yaoguai_heads'],check=True)
        live = work/'game'
        shutil.copytree(game,live,dirs_exist_ok=True,ignore=shutil.ignore_patterns('obj','shader_cache','editor','.git'))
        for name in ['acs_puppet','acs_dragon_servants','acs_yaoguai','preview']:
            shutil.copytree(chars/name,live/'assets/cultivation-together/characters'/name,dirs_exist_ok=True)
        execute('live',mono,'--path',live,'--resolution','1920x1080','--audio-driver','Dummy','--script',base/'godot/tools/forms-capture.gd','--',qa/'entries.json',work/'live.png')
        (work/'portraits').mkdir(exist_ok=True)
        execute('portraits',godot,'--path',qa,'--resolution','512x512','--audio-driver','Dummy','--script',base/'godot/tools/forms-portraits.gd','--',qa/'entries.json',work/'portraits')
        render(base/'godot/tools/cultivation-showcase.gd','show','2560x1440')
