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
SAMPLES=('soi-tuyet','ti-hon','hoc-viec','ve-binh','ong-lao','cung-thu','ngoc-lan','thien-su')


def assemble(external=None):
    release=ROOT/'release'
    release.mkdir(exist_ok=True)
    scratch=ROOT/'.build'
    scratch.mkdir(exist_ok=True)
    probe=Path(tempfile.mkdtemp(prefix='clean-godot-',dir=scratch))
    character=ROOT/'godot/character'
    archive=release/'Aster-Godot-4.8.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as bundle:
        guide=(ROOT/'docs/agent-guide.md').read_text(encoding='utf8')
        section=guide.split('## 5. Đưa vào game',1)
        if len(section)!=2:
            raise ValueError('Missing Godot installation notes')
        note=re.sub(r'\[([^\]]+)\]\([^)]+\)',r'\1',section[1].split('Khi thiếu khả năng',1)[0].strip())
        bundle.writestr('ASTER-IMPORT.txt','Aster Atelier · Godot 4.8\n\n'+note+'\n')
        for path in sorted(character.rglob('*')):
            if path.is_file() and path.suffix in {'.tscn','.gd','.gdshader','.uid','.res'}:
                bundle.write(path,path.relative_to(character.parent).as_posix())
        for name in SAMPLES:
            folder=ROOT/'results'/name
            spec=json.loads((folder/'recipe.json').read_text(encoding='utf8'))
            if not 60<=spec['height_cm']<=225 or spec['bones']!=len(NAMES):
                raise ValueError(name)
            for item in ['character.tscn','recipe.json']:
                bundle.write(folder/item,'aster-examples/'+name+'/'+item)
    with zipfile.ZipFile(archive) as package:
        if package.testzip():
            raise ValueError('Invalid archive')
        package.extractall(probe)
    if external is not None:
        extra=probe/'aster-examples'/'standalone'
        extra.mkdir()
        for name in ['character.tscn','recipe.json']:
            shutil.copyfile(external/name,extra/name)
    shutil.copyfile(ROOT/'godot/tests/kit-test.gd',probe/'probe.gd')
    (probe/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Aster Kit Test"\n',encoding='utf8')
    print(probe)


if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--standalone',type=Path)
    assemble(args.parse_args().standalone)
