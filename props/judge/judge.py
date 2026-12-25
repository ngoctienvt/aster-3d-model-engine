"""Measure a delivered model against its design sheet and list the faults: python props/judge/judge.py jade_tiger [MODEL.glb]

Writes report.json next to the model. Exit code 1 when something blocks delivery.
"""
import argparse
import json
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'props' / d) for d in ('creature', 'judge')]
import measure                                  # noqa: E402
from cards import card, ranked, verdict         # noqa: E402
from glb import Glb, with_closed_jaw            # noqa: E402
from load import CHARACTERS, load               # noqa: E402
import parts                                    # noqa: E402
from sheet import Sheet                         # noqa: E402

LIMITS = {'outline_goal': .93, 'outline_block': .80, 'landmark_fix': .02, 'landmark_block': .04, 'sheet_drift': .03,
          'yaw_drift': 12, 'triangles_block': 40000, 'folded_block': 8, 'thin_fix': .85, 'thin_block': .72, 'colour_fix': .08, 'colour_block': .15}


def pictures(glb):
    return {i: glb.image(i) for i in range(len(glb.doc.get('materials', [])))}


def facts(spec, sheet, glb, pieces=None, images=None):
    """All numbers of one model. Pieces and images can be passed in by tests that damage them on purpose."""
    pieces = pieces or with_closed_jaw(glb, np.array(spec.JAW), spec.JAW_OPEN * 1.09)
    images = images or pictures(glb)
    goals = measure.both_sides(spec.tips())
    eye = max((p for p in pieces[1:]), key=lambda p: len(p['f']), default=None)
    return {'outline': {n: round(measure.outline(pieces, sheet, n)[0], 3) for n in sheet.views},
            'landmarks': measure.landmarks(spec, sheet), 'eye_gap': eye_gap(spec, eye), 'tips': {'designed': len(goals), 'lost': measure.tips(pieces, goals), 'buried': measure.buried(spec, goals)},
            'thickness': measure.thinning(load(spec.NAME, False), spec.BONES, lambda a, b, t: measure.mesh_widths(pieces[0], a, b, t)),
            'parts': parts.count(spec), 'skin': measure.shells(glb.pieces()[0]), 'palette': {n: measure.palette(pieces, images, sheet, n, spec.COLORS) for n in sheet.views},
            'budget': measure.budget(glb), 'sheet': sheet.consistency(),
            'drawn_yaw': {n: measure.nearest_yaw(pieces, sheet, n) for n, v in sheet.views.items() if 0 < v['yaw'] <= 90}}


def eye_gap(spec, piece):
    """How far the built eyeball sits from its designed place, as a share of the eye's width."""
    if piece is None:
        return None
    c = np.array(spec.EYE['centre'])
    near = piece['v'][np.linalg.norm(piece['v'] - c, axis=1) < spec.EYE['wide'] * 1.6]
    return round(float(np.linalg.norm((near.min(0) + near.max(0)) / 2 - c) / spec.EYE['wide']), 3) if len(near) else 9.


def faults(f, sheet, limits=LIMITS):
    out = []
    add = lambda **k: out.append(card(**k))
    for n, x in f['outline'].items():
        if x < limits['outline_goal']:
            add(id=f'outline-{n}', where='silhouette', view=n, expect=f'>= {limits["outline_goal"]}', seen=str(x), measure={'overlap': x},
                severity='block' if x < limits['outline_block'] else 'fix', lever='props/fit/solve.py, then creature.py where fit.png stays red or blue')
    for k, x in f['landmarks'].items():
        if x > limits['landmark_fix']:
            view, part = k.split('.')
            add(id=f'landmark-{k}', where=part, view=view, expect=f'within {limits["landmark_fix"]:.0%} of body height', seen=f'{x:.1%} away', measure={'share': x},
                severity='block' if x > limits['landmark_block'] else 'fix', lever='props/fit/solve.py or EYE / NOSE in creature.py')
    if f['eye_gap'] is None or f['eye_gap'] > .25:
        add(id='eye-place', where='eye', view='front', expect='eyeball on its designed centre', seen=f'gap {f["eye_gap"]} eye widths', measure={'gap': f['eye_gap']},
            severity='block', lever='EYE in creature.py')
    for kind, why in (('lost', 'mesh does not reach the point'), ('buried', 'point is inside the body')):
        if f['tips'][kind]:
            add(id=f'tips-{kind}', where='fur points', view='all', expect=f'{f["tips"]["designed"]} points', seen=f'{len(f["tips"][kind])} {kind}: {why}',
                measure={'at': f['tips'][kind]}, severity='block', lever='tube rows in creature.py or the triangle count')
    worst = {}
    for place, both in f['thickness'].items():
        bone = place.split('@')[0]
        worst[bone] = min(worst.get(bone, (9., '')), (min(both), place))
    for bone, (x, place) in worst.items():
        if x < limits['thin_fix']:
            add(id=f'thin-{bone}', where=bone, view='all', expect='thickness of the design', seen=f'{x:.0%} of it at {place}', measure={'ratio': f['thickness'][place]},
                severity='block' if x < limits['thin_block'] else 'fix', lever='ROUND in props/fit/solve.py, or the tube radius in creature.py')
    if f['skin']['folded']:
        add(id='skin-folded', where='skin', view='close', expect='0 folded triangles', seen=f'{f["skin"]["folded"]}', measure=f['skin'], severity='block' if f['skin']['folded'] > limits['folded_block'] else 'fix',
            lever='FLOW lines in model.log, thin blades in creature.py, unfold in props/creature/finish.py')
    if (f['skin']['pieces'], f['skin']['open_edges']) != (1 + f['parts'], 0):
        add(id='skin-broken', where='skin', view='all', expect=f'{1 + f["parts"]} closed pieces, 0 open edges', seen=str(f['skin']), measure=f['skin'], severity='block', lever='blend sizes in creature.py')
    for n, rows in f['palette'].items():
        for name, s in rows.items():
            gap = s['built'] - s['drawn']
            if abs(gap) > limits['colour_fix']:
                add(id=f'colour-{n}-{name}', where=f'{name} areas', view=n, expect=f'{s["drawn"]:.0%} of the picture', seen=f'{s["built"]:.0%}', measure=s,
                    severity='block' if abs(gap) > limits['colour_block'] else 'fix', lever='paint() in creature.py')
    for k, x in f['sheet'].items():
        if x > limits['sheet_drift']:
            add(id=f'sheet-{k}', where=k, view='all', expect='same height in every drawing', seen=f'{x:.1%} apart', measure={'share': x}, severity='note', lever='redraw the design sheet')
    for n, y in f['drawn_yaw'].items():
        if abs(y['yaw'] - sheet.views[n]['yaw']) > limits['yaw_drift']:
            add(id=f'sheet-angle-{n}', where='design sheet', view=n, expect=f'{sheet.views[n]["yaw"]} degrees', seen=f'about {y["yaw"]} degrees', measure=y, severity='block',
                lever='correct yaw and centre in sheet.json, or redraw this view')
        elif sheet.views[n]['yaw'] < 80:
            add(id=f'sheet-angle-{n}', where='design sheet', view=n, expect='a true side view at 90 degrees', seen=f'{sheet.views[n]["yaw"]} degrees', measure=y, severity='note',
                lever='redraw this view; body depth is only partly pinned down')
    if f['budget']['triangles'] > limits['triangles_block']:
        add(id='triangles', where='mesh', view='all', expect=f'<= {limits["triangles_block"]} triangles', seen=str(f['budget']['triangles']), measure={'triangles': f['budget']['triangles']},
            severity='block', lever='TRIANGLES in creature.py; look for FLOW in model.log')
    if not f['budget']['maps']['normal']:
        add(id='maps-normal', where='skin material', view='close', expect='normal and roughness maps', seen='colour map only', measure=f['budget']['maps'], severity='note',
            lever='rebuild with props/make.py; older builds have none')
    return ranked(out)


def was_fitted(model):
    """rig.json next to the model says whether fit and strokes went into it; older models have none."""
    info = Path(model).parent / 'rig.json'
    return info.is_file() and json.loads(info.read_text(encoding='utf8')).get('fitted', False)


def report(name, model, fitted=None):
    fitted = was_fitted(model) if fitted is None else fitted
    spec, sheet, glb = load(name, fitted), Sheet(CHARACTERS / name), Glb(model)
    f = facts(spec, sheet, glb)
    cards = faults(f, sheet)
    return {'character': name, 'model': str(Path(model).name), 'verdict': verdict(cards), 'cards': cards, 'facts': f, 'limits': LIMITS}


def main():
    args = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    args.add_argument('name')
    args.add_argument('model', nargs='?')
    a = args.parse_args()
    model = Path(a.model) if a.model else ROOT / 'props' / 'out' / a.name / f'{a.name}.glb'
    r = report(a.name, model)
    (model.parent / 'report.json').write_text(json.dumps(r, indent=1, ensure_ascii=False) + '\n', encoding='utf8')
    print('JUDGE', a.name, json.dumps(r['verdict']), 'outline', r['facts']['outline'])
    for c in r['cards']:
        print(f'  {c["severity"]:5} {c["id"]}: expect {c["expect"]}, seen {c["seen"]}')
    sys.exit(0 if r['verdict']['passed'] else 1)


if __name__ == '__main__':
    main()
