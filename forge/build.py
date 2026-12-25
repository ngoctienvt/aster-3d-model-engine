"""Assemble the original Aster wardrobe in shared bind coordinates."""
from pathlib import Path
import json
import logging
import time
from glb import Part
import armour
import mantle
import anatomy
import lotus
import chignon
import portrait
import identity
import expedition
import traveller
import styles
import weapons
import gear
import jacket
import ornament
import skirt
import tresses
import plume
import wolf
import nomad

ROOT = Path(__file__).resolve().parents[1]
PARTS = {
    'nomad': nomad.vest, 'hakama': nomad.trousers, 'paws': nomad.footwraps,
    'gauntlets': nomad.sleeves,
    'wolf': wolf.head, 'mane': wolf.mane,
    'body': anatomy.body, 'brush': plume.brush, 'scarf': plume.scarf,
    'swept': styles.swept, 'coiled': styles.swept, 'beard': styles.beard, 'glasses': styles.glasses,
    'smock': traveller.smock, 'sleeves': traveller.sleeves, 'slacks': traveller.slacks,
    'cuirass': expedition.coat, 'jerkin': expedition.coat, 'arcana': expedition.coat,
    'breeches': expedition.pants, 'cuisses': expedition.pants,
    'bracers': expedition.bracers, 'plate-arms': expedition.bracers,
    'saber': weapons.sword, 'greatsword': lambda p: weapons.sword(p,True),
    'dagger': lambda p: weapons.sword(p,knife=True), 'staff': weapons.pole,
    'halberd': lambda p: weapons.pole(p,"halberd"), 'bow': weapons.bow,
    'hammer': gear.hammer, 'shield': gear.shield, 'book': gear.book,
    'fan': gear.fan, 'wings': gear.wings, 'satchel': gear.bag, 'quiver': gear.quiver,
    'silk': lotus.top, 'bells': lotus.sleeves, 'lotus': lotus.skirt,
    'buns': chignon.buns, 'pins': chignon.pins,
    'greaves': armour.boots, 'riders': lambda p: armour.boots(p,True),
    'cloud': armour.sleeves, 'ember': lambda p: armour.sleeves(p,True),
    'aegis': mantle.mantle, 'garnet': lambda p: mantle.mantle(p,True),
    'tunic': jacket.bodice,
    'jabot': lambda p: jacket.bodice(p,True),
    'compass': ornament.ornaments,
    'pleats': skirt.skirt,
    'petals': lambda p: skirt.skirt(p,True),
    'belt': skirt.harness,
    'train': skirt.train,
    'head': portrait.head,
    **{key:identity.make for key in identity.SCULPTS},
    'crop': identity.cropped, 'ponytail': identity.ponytail,
    'cascade': tresses.hair,
    'bob': lambda p: tresses.hair(p,True)
}


def build(dest, selected=None):
    dest.mkdir(exist_ok=True,parents=True)
    manifest = {}
    for key, generator in PARTS.items():
        if selected and key not in selected:
            continue
        start = time.perf_counter()
        obj = Part(key)
        generator(obj)
        if any(m in obj.surfaces for m in ('fur','silk','denim','leather')):
            import occlusion
            average,minimum=occlusion.bake(obj)
            logging.info('%s occlusion mean=%.3f min=%.3f',key,average,minimum)
        info = obj.save(dest/(key+'.glb'))
        logging.info('%s %s %.2fs',key,info,time.perf_counter()-start)
        manifest[key] = info
    if not selected:
        (dest/'parts.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf8')
    return manifest


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only',nargs='+',choices=PARTS)
    args=parser.parse_args()
    (ROOT/'logs').mkdir(exist_ok=True)
    logging.basicConfig(level=logging.INFO,format='%(asctime)s %(levelname)s %(message)s',
                        handlers=[logging.FileHandler(ROOT/'logs/build.log'),logging.StreamHandler()])
    try:
        build(ROOT/'models',args.only)
    except Exception:
        logging.exception('Mesh build failed')
        raise
