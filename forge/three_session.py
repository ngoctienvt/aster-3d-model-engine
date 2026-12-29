"""Standalone web authoring. The game consumes the GLB and the Three.js module only."""
import logging
import shutil
import subprocess
from anime_assets import ROOT, LIMITS, DECK_LIMITS, PIECE
from anime_input import describe, library, validate, EXTRA, IMAGE_LABELS
from anime_options import LOCKS
from anime_run import Session, save_json, read_json
from hairdeck_library import library_catalog
from hairdeck_material import material_catalog
from three_glb import assemble


def catalog():
    data=library()
    terms={slot:{**data['terms'].get(slot,{}),**EXTRA.get(slot,{})}
           for slot in sorted(set(EXTRA)|set(data['terms']))}
    return {'target':'three','slots':{**data['slots'],'head':['anime']},'body_parameters':data['dimensions'],
            'animations':sorted(data['clips']),'image_labels':IMAGE_LABELS,'terms':terms,
            'locks':sorted(LOCKS),'cut':LIMITS,'colors':data['colors'],'remove':data['remove'],
            'generators':{'hair':{PIECE:{'flag':'--hairdeck','style_flag':'--hair-style','cut':DECK_LIMITS,
                                         'inputs':['image','cards.json','hair_style'],
                                         'auto_fit':{'input':'--image','opt_out':'--no-hair-fit',
                                                     'report':'hair-fit.json','max_render_trials':13},
                                         'hair_material':material_catalog(),'hair_library':library_catalog()}}},
            'hair_materials':material_catalog(),
            'hair_library':library_catalog(),
            'unit':'metres','orientation':'+Y up, +Z forward','output':'GLB 2.0'}


class ThreeSession(Session):
    preview=True

    def setup(self):
        self.catalog=catalog()
        self.binary=shutil.which('node')
        if not self.binary:
            raise ValueError('Install Node.js and run npm ci --prefix three')

    def recognize(self,flag,value):
        return describe(value if flag=='--text' else '')

    def web_command(self,script,labels,marker):
        self.index+=1
        log=self.log/f'{self.index:02d}-{script}.txt'
        command=[self.binary,ROOT/'three'/f'{script}.mjs',self.name,*labels]
        logging.info('Running %s %s',script,labels)
        with log.open('x',encoding='utf8') as stream:
            proc=subprocess.run(command,cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,timeout=300,check=False)
        if proc.returncode or marker not in log.read_text(encoding='utf8',errors='replace'):
            raise RuntimeError(f'Web {script} exit {proc.returncode}. Inspect {log}')

    def capture(self,labels,draft=False):
        for label in labels:
            spec=read_json(self.source/label/'recipe.json')
            validate(spec)
            dest=self.dest/label
            output=assemble(spec,dest/'character.glb')
            save_json(dest/'recipe.json',spec)
            save_json(dest/'manifest.json',output)
            logging.info('GLB %s %s',label,output['sha256'])
        self.web_command('review',labels,'THREE_REVIEW_OK')
        for label in labels:
            folder=self.dest/label
            report=read_json(folder/'report.json')
            if report['issues'] or len(report['images'])<(10 if draft else 27):
                raise ValueError('Failed technical checks for '+label)
            if not all((folder/im).is_file() for im in report['images']):
                raise RuntimeError('Missing images for '+label)
        if not draft and self.preview:
            self.web_command('preview',labels,'THREE_PREVIEW_OK')
