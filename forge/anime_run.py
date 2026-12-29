"""Validated file boundaries and Godot 4.8 CLI used during local character authoring."""
import json
import logging
import os
from pathlib import Path
import re
import subprocess
from anime_assets import ROOT, bake_assets
from anime_input import validate


def safe_name(value):
    if not re.fullmatch(r'[a-z][a-z0-9-]{0,47}',value) or re.fullmatch(r'aux|con|prn|nul|com[0-9]|lpt[0-9]',value):
        raise ValueError('Use a short lower-case character id')
    return value


def read_json(p):
    if not p.is_file() or p.stat().st_size>2_000_000:
        raise ValueError('Missing or oversized JSON '+p.name)
    return json.loads(p.read_text(encoding='utf-8-sig'))


def save_json(p,data):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf8')


def godot():
    path=Path(os.environ.get('GODOT_48',Path.home()/'Desktop'/'Godot_v4.8-stable_win64.exe'/'Godot_v4.8-stable_win64_console.exe'))
    if not path.is_absolute() or not path.is_file():
        raise ValueError("Set GODOT_48 to the full path of the Godot console binary")
    return path


class Session:
    def __init__(self,name):
        self.name=safe_name(name)
        self.source=ROOT/'characters'/name
        self.dest=ROOT/'results'/name
        self.log=ROOT/'logs'/'designs'/name
        self.briefs=ROOT/'plans'/'reports'/'briefs'/name
        self.cache={}
        self.deck=None
        self.baked=set()
        self.index=0
        for path in (self.source,self.dest,self.briefs,self.log):
            if path.exists() or not path.resolve().is_relative_to(ROOT):
                raise ValueError('Choose an unused character id: '+name)
        self.log.mkdir(parents=True)
        logging.basicConfig(level=logging.INFO,format='%(asctime)s %(levelname)s %(message)s',force=True,
                            handlers=[logging.FileHandler(self.log/'debug.log',encoding='utf8'),logging.StreamHandler()])
        self.setup()
        save_json(self.log/'catalog.json',self.catalog)

    def setup(self):
        self.binary=godot()
        version=self.run('version',['--version']).strip()
        if not version.startswith('4.8.'):
            raise ValueError('Requires Godot 4.8')
        self.catalog=json.loads(self.run('catalog',['--','--catalog']).strip().splitlines()[-1])

    def run(self,label,args,gpu=False,expected=None):
        self.index+=1
        logfile=self.log/f'{self.index:02d}-{label}.log'
        base=['--resolution','768x768','--audio-driver','Dummy','--disable-vsync'] if gpu else ['--headless']
        command=[self.binary,*base,'--path',ROOT/'godot','--log-file',logfile,'--quit-after','2000',*args]
        proc=subprocess.run(command,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                            timeout=240,encoding='utf8',errors='replace',check=False)
        output=proc.stdout
        logfile.with_suffix('.txt').write_text(output,encoding='utf8')
        errors=[line for line in output.splitlines() if ('ERROR:' in line or 'SCRIPT ERROR' in line)
                and 'Failed to read the root certificate store.' not in line]
        if proc.returncode!=0 or errors or (expected and expected not in output):
            raise RuntimeError(f'{label} exit={proc.returncode} inspect {logfile.name}: '+str(errors[:2]))
        logging.info('Godot %s %s',label,logfile.name)
        return output

    def recognize(self,flag,value):
        label=safe_name('src-'+self.name)
        qa=ROOT/'logs'/'qa'/label
        if qa.exists():
            raise ValueError('A QA case already exists for '+label)
        self.run('input',['--','--qa',label,flag,value],expected='QA {')
        report=read_json(qa/'report.json')
        if report['issues']:
            raise ValueError(report['issues'])
        return report['input']

    def build(self,jobs,draft=False,*,decks=None):
        pending={}
        for label,spec,cut,art,locks,seed,pattern in jobs:
            validate(spec)
            for slot,item in spec['outfit'].items():
                generated=self.catalog.get('generators',{}).get(slot,{})
                if item not in self.catalog['slots'].get(slot,[]) and item not in generated:
                    raise ValueError(f'Unknown choice {slot} {item}')
            folder=self.source/label
            deck=decks[label] if decks else self.deck
            details=bake_assets(spec,cut,pattern,art,locks,seed,folder,self.cache,deck)
            save_json(folder/'recipe.json',spec)
            save_json(folder/'geometry.json',details)
            for record in spec['design']['assets'].values():
                rev,name=record['rev'],record['id']
                if rev not in self.baked:
                    pending[rev]=name
        if pending and self.catalog.get('target')!='three':
            self.run('bake',['--script','res://tools/bake.gd','--','--design',
                             *[rev+':'+name for rev,name in pending.items()]],expected='DESIGN_BAKE_OK')
            self.baked.update(pending)
        self.capture([job[0] for job in jobs],draft)

    def capture(self,labels,draft=False):
        for gpu in (False,True):
            self.run('render' if gpu else 'measure',['--script','res://tools/design-review.gd','--',self.name,*labels],
                     gpu,expected='DESIGN_REVIEW_OK')
            for label in labels:
                d=self.dest/label
                data=read_json(d/('report.json' if gpu else 'headless.json'))
                summary=data['summary']
                if data['issues'] or summary['bones']!=80 or summary['samples']!=144:
                    raise ValueError('Technical check '+label+': '+str(data['issues']))
                if gpu and (summary['images']<(10 if draft else 26) or not all((d/im).is_file() for im in data['images'])):
                    raise RuntimeError('Incomplete capture: '+label)
                if not gpu and not draft and not (d/'character.tscn').is_file():
                    raise RuntimeError('Missing scene: '+label)
