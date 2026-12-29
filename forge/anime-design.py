"""Author three Aster outfits, or select and revise one version without modifying it."""
import argparse
from copy import deepcopy
from hashlib import sha256
import json
import logging
from pathlib import Path
import time

from anime_assets import ROOT, SLOTS, inherit
from anime_options import initial, style, tips, brief, propose, local_change, members
from anime_options import variation, restrict_reference
from anime_run import Session, read_json, save_json, safe_name
from anime_input import validate
from three_session import ThreeSession, catalog
from anime_score import comparison, loss, next_attempt
from anime_vision import read_image, inspect
from anime_features import refine, ease_lids
from hairdeck_author import add_options, check_options, apply_deck, apply_style, contact_sheet
from hairdeck_material import resolve_hair_material
from hairdeck_source import PIECE


def options():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--target',choices=['three','godot'],default='three')
    p.add_argument('--catalog',action='store_true',help='Print the offline Three.js catalog')
    p.add_argument('--name',type=safe_name)
    source=p.add_mutually_exclusive_group()
    source.add_argument('--image',type=Path)
    source.add_argument('--text')
    p.add_argument('--seed',type=int)
    p.add_argument('--from',dest='parent',type=safe_name,help='id of an existing design')
    p.add_argument('--pick',type=int,choices=(1,2,3),default=1)
    for flag in ('lock','unlock','redo'):
        p.add_argument('--'+flag,default='',help='comma-separated region names')
    p.add_argument('--set',dest='edits',action='append',default=[],help='one field=value inside --redo')
    add_options(p)
    args=p.parse_args()
    if args.catalog:
        print(json.dumps(catalog(),ensure_ascii=False))
        p.exit()
    if not args.name:
        p.error('Supply --name')
    for key in ('lock','unlock','redo'):
        val=sorted(set(filter(None,getattr(args,key).split(','))))
        members(val)
        setattr(args,key,val)
    if args.seed is not None and not 0<=args.seed<=2147483647:
        p.error('Seed outside 0..2147483647')
    if not args.parent and not (args.image or args.text):
        p.error('Supply --image or --text')
    if not args.parent and (args.unlock or args.redo or args.edits or args.pick!=1):
        p.error('Select an existing design using --from before changing a region')
    if members(args.unlock)&members(args.lock):
        p.error('Do not lock and unlock the same region')
    if args.parent and not args.redo and (args.image or args.text or args.edits or args.seed is not None):
        p.error('Use --redo to identify the region to replace')
    if args.text is not None and (len(args.text)>1000 or not args.text.strip() or '\x00' in args.text):
        p.error('Expected a nonempty description up to 1000 characters')
    if len(args.name)>42:
        p.error('Design id is limited to 42 characters')
    check_options(args,p)
    return args


def author(args):
    start=time.monotonic()
    parent=None
    previous={}
    if args.parent:
        directory=ROOT/'characters'/args.parent
        if not directory.resolve().is_relative_to(ROOT) or not directory.resolve().is_relative_to((ROOT/'characters').resolve()):
            raise ValueError("Parent path outside characters")
        recipe=directory/f'v{args.pick}'/'recipe.json'
        if not recipe.resolve().is_relative_to(directory.resolve()):
            raise ValueError('Invalid recipe path')
        parent=read_json(recipe)
        validate(parent)
        if args.target!='three' and parent['outfit']['hair']==PIECE:
            raise ValueError('Saved HairDeck designs require --target three')
        if 'design' not in parent:
            raise ValueError('Select an existing Aster design with personal assets')
        previous=parent['design']
    locks=sorted((set(previous.get('locks',[]))-set(args.unlock))|set(args.lock))
    if members(locks)&members(args.redo):
        raise ValueError('Unlock the requested region before changing it')
    seed=args.seed if args.seed is not None else previous.get('seed',1729)
    if args.parent and args.redo and not (args.edits or args.image or args.text) and args.seed is None:
        seed=(seed+1)%2147483648
    pattern=previous.get('pattern_seed',seed)
    session=(ThreeSession if args.target=='three' else Session)(args.name)
    if parent:
        meta=recipe.with_name('geometry.json')
        if meta.resolve().parent!=recipe.resolve().parent:
            raise ValueError('Invalid geometry path')
        session.deck=inherit(parent,recipe.parent,read_json(meta) if meta.exists() else {},session.cache)
    analysis=image=None
    if args.image:
        image=read_image(args.image)
        raw=session.recognize('--image',str(args.image.resolve()))
        lock_values={}
        if parent:
            replace=members(args.redo)
            lock_values={k:v for k,v in parent['proportions'].items() if k not in replace and k in members(['face'])}
        analysis=inspect(*image,locked=lock_values)
        if args.target=='three':
            refine(analysis,image[0],lock_values)
            logging.info('Portrait measurements %s | fitted %s',analysis.get('outline'),analysis['shape'])
        analysis['source_sha256']=sha256(args.image.read_bytes()).hexdigest()
        save_json(session.source/'landmarks.json',analysis)
        save_json(session.source/'view.json',{k:analysis[k] for k in ('camera','expression','size')})
    elif args.text:
        prompt=args.text if 'anime' in args.text.lower() else 'Anime, '+args.text
        raw=session.recognize('--text',prompt)
    else:
        raw=variation(parent,args.redo if not args.edits else [],seed)
    base=initial(raw,analysis,seed)
    cut,art=style(seed,analysis)
    art['tips']=tips(base['dyes'])
    frame=analysis['cues']['frame'] if analysis else 'text'
    if analysis:
        base['proportions'].update(analysis['shape'])
    if parent:
        if analysis:
            restrict_reference(base,parent,analysis,args.redo)
        base,cut,art=local_change(parent,base,args.redo,cut,art,locks,args.edits,
                                   bool(args.image or args.text or args.seed is not None or not (args.edits or args.hair_material)))
        if args.hair_material:
            if base['outfit']['hair']!=PIECE and not args.hairdeck and not args.hair_style:
                raise ValueError('--hair-material is only supported on anime-hairdeck hairstyles')
            base['hair_material']=resolve_hair_material(
                args.hair_material, dye=base['dyes'].get('hair'), recolor=cut['hair'].get('recolor',0)
            )
        if args.redo and not args.edits and not args.hairdeck and not args.hair_style and not args.hair_material and not any(base[k]!=parent[k] for k in ('dyes','proportions','outfit')):
            if art==previous['art'] and all(cut[k]==previous['cut'][k] for k,v in SLOTS.items() if base['outfit'][k] in v):
                raise ValueError('No visible change. Use --set inside the requested region or provide a new source.')
        if members(args.redo)&members(['face']):
            base['identity_seed']=seed
    if args.hairdeck:
        apply_deck(session,args,base,cut,art,locks,seed,pattern,image,analysis)
        if args.hair_material:
            base['hair_material']=resolve_hair_material(
                args.hair_material, dye=base['dyes'].get('hair'), recolor=cut['hair'].get('recolor',0)
            )
    elif args.hair_style:
        apply_style(session,args,base,cut)
        if args.hair_material:
            base['hair_material']=resolve_hair_material(
                args.hair_material, dye=base['dyes'].get('hair'), recolor=cut['hair'].get('recolor',0)
            )
        elif 'hair_material' not in base:
            base['hair_material']=resolve_hair_material('anime-silk', dye=base['dyes'].get('hair'))
    validate(base)
    save_json(session.source/'input.json',raw if args.text else {**base,'input':'image' if analysis else 'revision'})
    observed=deepcopy(analysis) if args.hairdeck else analysis
    if args.hairdeck and observed:
        observed['cues'].update(hair=PIECE,jewels=base['outfit']['jewels'])
    signs=brief(session.briefs,observed,base,args.text,bool(args.parent and args.image))
    best=None
    history=[]
    tried=set()
    current,settings=deepcopy(base),deepcopy(cut)
    if analysis and not parent:
        # A true first render, with the same hair/camera but neutral template.
        current['proportions']={k:v for k,v in base['proportions'].items() if k not in analysis['shape']}
    reason='first render'
    region='base'
    # One initial measurement, up to four targeted edits. Changes are never stacked on a rejected version.
    for index in range(5 if not parent else 0):
        label=f'try{index}'
        session.build([(label,current,settings,art,[],seed,pattern)],draft=True)
        metrics=comparison(session.dest/label,image,analysis)
        score=loss(metrics)
        accepted=best is None or score<best[0]-1.e-5
        if index==0 and analysis and (members(locks)&members(['face']) or not analysis['normalizer_px']):
            accepted=False
        history.append({'id':label,'region':region,'reason':reason,'metrics':metrics,'loss':score,'accepted':accepted,
                        'before':best[3] if best else None,'after':label+'/face0.png',
                        'parameters':current['proportions'],'cut':settings})
        save_json(session.dest/'history.json',history)
        logging.info('%s %s loss=%.5f nme=%s accepted=%s',label,region,score,metrics['nme'],accepted)
        if accepted:
            best=score,deepcopy(current),deepcopy(settings),label,metrics
        if index==0 and analysis:
            current,settings,region,reason=deepcopy(base),deepcopy(cut),'face','projected neutral morph basis'
            continue
        if index==4 or (not accepted and region=='hair' and any(m['warning'] for m in metrics['visibility'].values())):
            break
        if (index==1 and analysis and 'outline' in analysis and not accepted
                and not members(locks)&members(['eyes'])):
            current=deepcopy(base)
            current['proportions']=ease_lids(current['proportions'])
            settings=deepcopy(cut)
            region,reason='eyes','retry less compressed eyelids with the same jaw and lips'
            tried.add(region)
            continue
        if not accepted:
            _,current,settings,_,metrics=best
        change=next_attempt(current,settings,analysis,metrics,locks,tried)
        if not change:
            break
        current,settings,region,reason=change
        tried.add(region)
    if best:
        _,base,cut,selected,_=best
        base.pop('design',None)  # A new outfit receives its own manifest after the cut is baked.
    else:
        selected=f'{args.parent}/v{args.pick}'
    fit_report=None
    if (args.image and (args.hairdeck or args.hair_style) and not args.no_hair_fit
            and not members(locks)&members(['hair']) and not args.edits):
        from hairdeck_render_fit import fit_rendered
        fit_report=fit_rendered(session,args,base,cut,art,locks,seed,pattern,image,analysis)
    jobs=[]
    for i in range(1 if parent else 3):
        fixed=[k for k in base['outfit'] if analysis and analysis['cues'].get(k)]
        spec,settings=propose(base,cut,locks+raw.get('specified',[])+fixed,frame,i,seed)
        jobs.append((f'v{i+1}',spec,settings,art,locks,seed,pattern))
    session.build(jobs)
    results={}
    for label,spec,*_ in jobs:
        directory=session.dest/label
        measurements=comparison(directory,image,analysis)
        if spec['outfit']['hair']==PIECE:
            contact_sheet(directory,measurements,session.deck)
        report=read_json(directory/'report.json')
        warnings=[k for k,v in measurements['visibility'].items() if v['warning']]
        cover=[k for k,v in measurements['coverage'].items() if v['warning']]
        alerts=[]
        if warnings:
            alerts.append('Check fringe and headpiece over the near eye at '+', '.join(warnings)+' degrees')
        if cover:
            alerts.append('Check the chest and coat clearance in '+', '.join(cover))
        if measurements.get('unavailable'):
            alerts.append(measurements['unavailable'])
        if analysis and not parent and 'outline' in analysis and 'ChinPoint' not in spec['proportions']:
            alerts.append('Neutral face retained. Review the portrait fit before locking the face.')
        drift=[k for k,error in measurements['regions'].items() if error>.115]
        if drift and not parent:
            alerts.append('Inspect landmark mismatch in '+', '.join(drift))
        if spec['outfit']['jewels']=='anime-pin' and measurements.get('pin_distance') is not None and measurements['pin_distance']>.16:
            alerts.append('Check hairpin at the temple, adjust jewels.high or choose a closer shape')
        results[label]={'summary':report['summary'],'visibility_alerts':warnings,'measurements':measurements,
                        'review_alerts':alerts,
                        'decisions':{k:('generated' if k in SLOTS and name in SLOTS[k] else 'catalog')
                                     for k,name in spec['outfit'].items() if name},
                        'identity_review':'pending','finish_review':'pending'}
        save_json(directory/'evaluation.json',results[label])
    if history:
        last=history[-1]
        stopped='edit limit' if len(history)==5 else 'no improvement' if not last['accepted'] else 'no further eligible corrections'
    else:
        stopped='local revision'
    summary={'version':1,'target':args.target,'source':'revision' if parent else 'image' if analysis else 'text',
             'request':args.text,'parent':args.parent,'picked':args.pick if parent else None,'seed':seed,'locks':locks,'signs':signs,'selected':selected,
             'source_sha256':analysis['source_sha256'] if analysis else None,
             'stop_reason':stopped,'redo':args.redo,'edits':args.edits,'variants':results,'automatic_edits':max(0,len(history)-1),
             'seconds_to_export':round(time.monotonic()-start,2),'seconds_to_approval':None,
             'manual_edits':len(args.edits),'approved_first_attempt':None,
             'unobserved':analysis['cues']['uncertain'] if analysis else [],
             'shape_limits':analysis['at_limit'] if analysis else [],
             'final_limits':[k for k,v in base['proportions'].items() if analysis and k in analysis['shape']
                             and (abs(v)>.985 or (k=='Almond' and v<.01))],
             'fit_outcome':analysis['outcome'] if analysis else None,
             'unsupported':(['exact silhouette and accessories beyond the catalog'] if analysis else
                            ['Unparsed description details require comparison against the original request']),
             'requires_review':['face match','hair outline','occluded surfaces','cloth in motion','materials']}
    if base['outfit']['hair']==PIECE:
        summary['hairdeck']=session.deck.origin
    if fit_report:
        summary['hair_fit']=fit_report['status']
        if fit_report['status']=='verified':
            from hairdeck_render_fit import verify_exports
            summary['hair_exports']=verify_exports(session,results)
            if not all(row['passed'] for row in summary['hair_exports'].values()):
                summary['hair_fit']='needs_review'
        if any(r['visibility_alerts'] for r in results.values()):
            summary['hair_fit']='needs_review'
        fit_report['export_status']=summary['hair_fit']
        if summary['hair_fit']!='verified':
            fit_report['next_action']='Review exported hair and correct failed or missing measurements.'
        save_json(session.dest/'hair-fit.json',fit_report)
    save_json(session.dest/'report.json',summary)
    logging.info('DESIGN_COMPLETE %s variants=%d time=%.2fs',args.name,len(results),summary['seconds_to_export'])


if __name__=='__main__':
    try:
        author(options())
    except Exception:
        logging.exception('Character generation failed')
        raise
