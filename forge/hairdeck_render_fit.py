"""Render and verify hair edits using the same camera and assets as export."""
from copy import deepcopy
import logging
import math

from anime_run import save_json
from anime_score import comparison
from hairdeck_eval import compare_identity, audit_hair_glb
from hairdeck_fit import auto_fit_hair, evaluate_render_folder, score_candidate
from check_hair_collision import audit_glb_collisions


def apply_controls(spec, cut, controls):
    if not controls:
        return
    changes = deepcopy(controls)
    clearance = changes.pop('cut_clearance', None)
    if clearance is not None:
        cut['hair']['clearance'] = max(clearance,cut['hair'].get('clearance',0.))
    original = spec.get('hair_controls', {})
    for key in ('regions', 'hairline', 'smooth', 'clump'):
        if isinstance(original.get(key), dict) and key in changes:
            merged = deepcopy(original[key])
            for k, val in changes[key].items():
                merged[k] = {**merged.get(k, {}), **val} if isinstance(val, dict) else val
            changes[key] = merged
    spec['hair_controls'] = {**original, **changes}


def inspect_fit(folder, reference, visibility, *, exported=False):
    path = folder/'character.glb'
    _, same = compare_identity(path, reference)
    if exported:
        same = {k:same.get(k,False) for k in ('anime','rig','animations')}
    mesh = audit_hair_glb(path)
    collisions = audit_glb_collisions(path, sample_frames=(0, 16, 32))
    hits = sum(row['body_intersections_total'] + row['face_intersections_total']
               for row in collisions['clips'].values())
    hits += sum(sum(row.values()) for row in collisions['synthetic_turns'].values())
    pupils = {str(k): v.get('near_pupil_pct') for k,v in visibility.items()}
    measured = all(isinstance(pupils.get(k), (int,float)) and math.isfinite(pupils[k])
                   for k in ('-35','0','35'))
    checked = bool(collisions['clips'] and collisions['targets_present'])
    return dict(visibility=visibility, mesh_audit=mesh, collision_hits=hits,
                locks_ok=bool(same) and all(same.values())), measured and checked


def fit_rendered(session, args, base, cut, art, locks, seed, pattern, image, analysis):
    trace = []
    reference = session.dest/'try9'/'character.glb'

    def render(ctrl):
        label = 'try' + str(9 + len(trace))
        spec, settings = deepcopy(base), deepcopy(cut)
        apply_controls(spec, settings, ctrl)
        session.build([(label,spec,settings,art,locks,seed,pattern)], draft=True)
        folder = session.dest/label
        vis = comparison(folder,image,analysis)['visibility']
        ev = evaluate_render_folder(folder, args.image, analysis={**analysis, 'measurable': True})
        ev = ev.get('primary',ev)
        gates, complete = inspect_fit(folder,reference,vis)
        sc = score_candidate(ev,hair_controls=ctrl,**gates)
        if not complete or sc['score'] is None:
            sc.update(feasible=False, score=-10.)
            sc['violations'].append('missing_measurement')
        trace.append(dict(label=label, controls=ctrl, pupils={k:v.get('near_pupil_pct') for k,v in vis.items()},
                          collisions=gates['collision_hits'], locks_ok=gates['locks_ok'], **sc))
        logging.info('Hair fit %s', trace[-1])
        return {'eval':ev, 'score':sc, 'gates_measured': complete}

    report = auto_fit_hair(session.deck,args.image,proportions=base['proportions'],
                           locks=(base.get('hair_controls') or {}).get('locks'),
                           eval_fn=render,seed=seed)
    report.setdefault('status','needs_review')
    report['trace'] = trace
    report['source_seed'] = session.deck.origin.get('seed')
    report['selected_label'] = next((row['label'] for row in trace if row['feasible']
                                      and row['controls']==report['controls']),None)
    report['sample_frames'] = [0,16,32]
    if report['status']=='verified':
        apply_controls(base,cut,report['controls'])
    save_json(session.dest/'hair-fit.json',report)
    return report


def verify_exports(session, results):
    """Outfit variants may change the body. Check the delivered meshes themselves."""
    from hairdeck_fit import check_hard_gates
    checks = {}
    for label, result in results.items():
        folder = session.dest/label
        gates, complete = inspect_fit(folder,session.dest/'try9'/'character.glb',
                                      result['measurements']['visibility'],exported=True)
        passed, errors = check_hard_gates(**gates)
        if not complete:
            errors.append('missing_measurement')
        checks[label] = {'passed':passed and complete,'errors':errors}
        save_json(folder/'hair-gates.json',checks[label])
    return checks
