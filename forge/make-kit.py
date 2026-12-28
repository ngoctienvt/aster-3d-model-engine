"""Assemble a reusable res://character tree and load its examples in an empty Godot project."""
import argparse
import json
import re
from pathlib import Path
import shutil
import tempfile
import zipfile
from rig import NAMES

ROOT=Path(__file__).resolve().parents[1]
SAMPLES=('soi-tuyet','ti-hon','hoc-viec','ve-binh','ong-lao','cung-thu','ngoc-lan','thien-su','anime-lan','anime-mai','anime-yen')


def personal_files(spec,character):
    """Package only personal resources actually referenced by an exported example."""
    for slot,row in spec.get('design',{}).get('assets',{}).items():
        rev,name=row['rev'],row['id']
        if not re.fullmatch('[a-f0-9]{24}',rev) or not re.fullmatch('[a-z][a-z0-9-]{0,47}',name):
            raise ValueError('Invalid personal asset')
        for suffix in (['.res','-shadow.res'] if slot=='hair' else ['.res']):
            path=character/'designs'/rev/(name+suffix)
            if not path.resolve().is_relative_to(character.resolve()) or not path.is_file():
                raise ValueError('Missing personal asset '+name)
            yield path


def assemble(external=None):
    release=ROOT/'release'
    release.mkdir(exist_ok=True)
    scratch=ROOT/'.build'
    scratch.mkdir(exist_ok=True)
    probe=Path(tempfile.mkdtemp(prefix='clean-godot-',dir=scratch))
    character=ROOT/'godot/character'
    archive=release/'Aster-Godot-4.8.zip'
    # Shipped examples share the exact same motion resource as the new export.
    animations=None
    if external is not None:
        standalone=json.loads((external/'recipe.json').read_text(encoding='utf8'))
        animations=standalone['animations']
        if not isinstance(animations,list) or not all(isinstance(k,str) for k in animations):
            raise ValueError('Invalid animation list')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as bundle:
        guide=(ROOT/'docs/agent-guide.md').read_text(encoding='utf8')
        section=guide.split('## 5. Đưa vào game',1)
        if len(section)!=2:
            raise ValueError('Missing Godot installation notes')
        note=re.sub(r'\[([^\]]+)\]\([^)]+\)',r'\1',section[1].split('Khi thiếu khả năng',1)[0].strip())
        bundle.writestr('ASTER-IMPORT.txt','Aster Atelier · Godot 4.8\n\n'+note+'\n')
        for path in sorted(character.rglob('*')):
            if path.relative_to(character).parts[0]=='designs':
                continue
            if path.is_file() and (path.name=='anime-licenses.txt' or path.suffix in {'.tscn','.gd','.gdshader','.gdshaderinc','.uid','.res'}):
                bundle.write(path,path.relative_to(character.parent).as_posix())
        resources=set()
        for name in SAMPLES:
            folder=ROOT/'results'/name
            spec=json.loads((folder/'recipe.json').read_text(encoding='utf8'))
            # Old examples predate the independent fringe slot. Match Slots.complete.
            spec['outfit'].setdefault('fringe','')
            if not 60<=spec['height_cm']<=225 or spec['bones']!=len(NAMES):
                raise ValueError(name)
            resources.update(personal_files(spec,character))
            bundle.write(folder/'character.tscn','aster-examples/'+name+'/character.tscn')
            if animations is not None:
                spec['animations']=animations
            bundle.writestr('aster-examples/'+name+'/recipe.json',json.dumps(spec,indent=2,ensure_ascii=False))
        for path in sorted(resources):
            bundle.write(path,path.relative_to(character.parent).as_posix())
    with zipfile.ZipFile(archive) as package:
        if package.testzip():
            raise ValueError('Invalid archive')
        package.extractall(probe)
    if external is not None:
        extra=probe/'aster-examples'/'standalone'
        extra.mkdir()
        for name in ['character.tscn','recipe.json']:
            shutil.copyfile(external/name,extra/name)
        for path in personal_files(standalone,character):
            dest=probe/path.relative_to(character.parent)
            dest.parent.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(path,dest)
    shutil.copyfile(ROOT/'godot/tests/kit-test.gd',probe/'probe.gd')
    (probe/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Aster Kit Test"\n',encoding='utf8')
    print(probe)


if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--standalone',type=Path)
    assemble(args.parse_args().standalone)
