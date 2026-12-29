"""A versioned design keeps inferred choices separate from measured identity."""
from copy import deepcopy
import json
import random

from anime_fit import REGIONS
from anime_features import FEATURES
from anime_assets import verify_cut, PIECE, STYLES
from hairdeck_material import resolve_hair_material, parse_material_override

FACE=tuple(REGIONS)
GROUPS={**REGIONS,'mouth':('Mouth','Smile'),'body':('Height','Build','Frame','Cranium','Waist','Legs','NeckWidth','NeckLength','Junior','Elder'),
        'colors':('fabric','gold'),'equipment':('weapon','offhand'),'hair':('hair','fringe'),
        'outfit':('top','skirt','boots','belt','arms','train','neck','pouch','shoulders','back','tail','facewear')}
LOCKS=set(GROUPS)|{'face','fringe','jewels',*GROUPS['outfit'],'weapon','offhand'}
PRESETS=[{'top':'anime-coat','arms':'sleeves','skirt':'anime-flare','boots':'riders'},
         {'top':'silk','arms':'bells','skirt':'lotus','boots':'greaves','belt':'belt'},
         {'top':'tide-silk','arms':'tide-sleeves','skirt':'tide-hem','boots':'tide-shoes','belt':'tide-cinch'}]


def members(groups):
    fields=set()
    for group in groups:
        if not isinstance(group,str) or group not in LOCKS:
            raise ValueError('Unknown region '+str(group))
        if group=='face':
            fields.update(members(FACE)|{'head','skin','face'})
        else:
            fields.update(GROUPS.get(group,(group,)))
            fields.update(FEATURES.get(group,()))
        if group=='eyes':
            fields.add('iris')
    return fields


def initial(raw,analysis,seed):
    spec={k:deepcopy(raw[k]) for k in ('proportions','dyes','outfit')}
    outfit=spec['outfit']
    shape=spec['proportions']
    rng=random.Random(seed)
    if analysis:
        cues=analysis['cues']
        outfit.update({k:'' for k in outfit if k!='body'})
        outfit.update(PRESETS[0])
        outfit.update(head='anime')
        outfit.update({k:cues[k] for k in outfit if cues.get(k)})
        if outfit['top']=='ink-top-suon-xam':
            outfit.update(skirt='ink-skirt-suon-xam',boots='ink-boots')
        spec['dyes']={**cues['colors']}
        shape={'Height':165.,'Frame':-.24,'Waist':-.12,'Cranium':.30,'NeckWidth':-.68,'NeckLength':-.38}
        if cues['frame']=='full':
            # A single image establishes proportions, not absolute centimetres.
            h=cues.get('span_px') or analysis['size'][1]
            span=h/analysis['camera']['pixels_m']
            shape['Cranium']=round(min(.82,max(-.45,(1.50/max(.91,span-.223)-1.)/.39)),3)
        spec['proportions']=shape
    else:
        if outfit['head']!='anime':
            raise ValueError('This authoring tool needs an anime head')
        specified=raw.get('specified',[])
        for slot in ('offhand','weapon','jewels','facewear'):
            if slot not in specified and outfit[slot] in ('book','fan','staff','compass','glasses'):
                outfit[slot]=''
        for keys in REGIONS.values():
            for key in keys:
                if key not in shape:
                    shape[key]=round(rng.uniform(.08,.72) if key=='Almond' else rng.uniform(-.68,.68),3)
    spec['dyes'].setdefault('iris','517ea9')
    spec['dyes'].setdefault('hair','49375e')
    spec['dyes'].setdefault('fabric','425589')
    spec['dyes'].setdefault('gold','c4d9f9' if outfit.get('jewels')=='tide-veil' else 'f0ce83')
    return spec


def style(seed,analysis):
    rng=random.Random(seed)
    def choose(low,high):
        return round(rng.uniform(low,high),3)
    side=analysis['cues']['side'] if analysis else rng.choice([-1,1])
    sweep=choose(-.71,.71)
    cut={'hair':{'sweep':sweep,'clearance':.17,'plait':choose(41.,53.),'spread':choose(.44,1.01)},
         'jewels':{'side':side,'petals':5,'width':choose(2.81,3.67),'high':choose(-.15,1.)},
         'top':{'bias':choose(.52,.96)*side,'ease':choose(.88,1.17),'folds':rng.randint(4,7)},
         'skirt':{'length':choose(34.,43.),'bias':choose(.39,.81)*side,'folds':rng.randint(8,12)},
         'train':{'length':choose(54.,75.),'wave':choose(.52,1.33)}}
    if analysis and analysis['cues']['hair']!='anime-mist':
        cues=analysis['cues']
        if cues['hair']=='anime-swept':
            cut['hair'].update(knot=cues['knot'],tendrils=cues['tendrils'])
            cut['hair'].update({key:cues[key] for key in ('wrap','flow') if key in cues})
        cut['hair'].update(forehead=round(max(0.,min(1.,(cues['forehead']-.41)*1.62)),3),
                           sweep=round(max(-1.,min(1.,cues['asymmetry'])),3))
    art={'gloss':choose(.39,.69),'shine':choose(.39,.73),'iris':choose(.18,.96)}
    return cut,art


def tips(colors):
    hue=bytes.fromhex(colors['hair'].lstrip('#'))
    tint=bytes.fromhex(colors['iris'].lstrip('#'))
    return ''.join('%02x'%min(255,round(.72*h+.36*t+13)) for h,t in zip(hue,tint))


def variation(parent,groups,seed):
    """Seed a new fit only for the requested dimensions. Keep equipment opt-in."""
    from anime_assets import SLOTS
    raw=deepcopy(parent)
    raw['specified']=[s for s in raw['outfit'] if s not in ('head','body')]
    allowed=members(groups)
    rng=random.Random(seed)
    for field in allowed&members(['face']):
        raw['proportions'].pop(field,None)
    if 'body' in groups:
        raw['proportions'].update({k:round(rng.uniform(-.57,.57),3) for k in ('Frame','Build','Waist')})
    if 'colors' in groups:
        for key,values in [('fabric',['355889','81495c','236563','5d4893']),('gold',['eac077','c4d9f9','c8a094'])]:
            raw['dyes'][key]=rng.choice([v for v in values if v!=raw['dyes'].get(key)])
    # If a piece has a generator, style() varies its cut instead of replacing it.
    for slot in sorted(allowed&raw['outfit'].keys()):
        before=raw['outfit'][slot]
        if before in SLOTS.get(slot,()) and before!=PIECE:
            continue
        alternatives=[preset[slot] for preset in PRESETS if slot in preset and preset[slot]!=before]
        if slot=='hair':
            alternatives=list(STYLES)
        if slot in ('train','jewels') and slot in groups:
            alternatives=list(SLOTS[slot])
        if alternatives:
            raw['outfit'][slot]=rng.choice(alternatives)
    return raw


def restrict_reference(source,parent,info,groups):
    """Do not overwrite a known feature with a default from outside a second photo."""
    cues=info['cues']
    allowed=members(groups)
    if allowed&{'weapon','offhand'} or (cues['frame']=='portrait' and allowed&members(['outfit'])):
        raise ValueError('Reference does not show the requested region. Supply a clearer view or --set.')
    if 'jewels' in allowed and not cues.get('jewels'):
        raise ValueError('No confident ornament in the reference. Use --set jewels= to remove it.')
    for slot in source['outfit']:
        if slot not in cues or not cues[slot]:
            source['outfit'][slot]=parent['outfit'][slot]
    source['dyes']={**parent['dyes'],**cues['colors']}
    if 'body' in groups:
        if cues['frame']!='full':
            raise ValueError('Use a full-body reference for body proportions')
        source['proportions']={**parent['proportions'],**info['shape'],'Cranium':source['proportions']['Cranium']}


def local_change(base,source,groups,cut,art,locks,edits,regenerate=True):
    """Return a new copy, preserving every part outside the requested regions."""
    spec=deepcopy(base)
    saved=spec.pop('design')
    style_cut,style_art=deepcopy(saved['cut']),deepcopy(saved['art'])
    allowed=members(groups)
    if allowed&members(locks):
        raise ValueError('A requested change is locked. Explicitly unlock that region first.')
    for field in sorted(allowed) if regenerate else ():
        for section in ('proportions','dyes','outfit'):
            if field in source[section]:
                spec[section][field]=source[section][field]
        if field in cut:
            style_cut[field]=deepcopy(cut[field])
    if regenerate and 'hair' in groups:
        style_art['gloss']=art['gloss']
    if regenerate and 'iris' in allowed:
        style_art.update(iris=art['iris'],shine=art['shine'])
    if base['outfit']['hair']==PIECE and any(e.startswith('hair=') and e!='hair='+PIECE for e in edits):
        style_cut['hair']=deepcopy(cut['hair'])
        spec.pop('hair_material',None)
        spec.pop('hair_controls',None)
        spec.pop('hair_style',None)
    hm_edits={}
    hr_edits={}
    hs_edits={}
    for edit in edits:
        field,sep,value=edit.partition('=')
        root_key=field.split('.')[0]
        if not sep:
            raise ValueError('Edits must use field=value: '+edit)
        if root_key=='hair_style':
            if 'hair' not in allowed:
                raise ValueError('hair_style edits require --redo hair: '+edit)
            from hairdeck_library import parse_style_override
            if '.' not in field:
                hs_edits['template']=parse_style_override('template',value)
            else:
                _,key=field.split('.',1)
                hs_edits[key]=parse_style_override(key,value)
            continue
        if root_key=='hair_region':
            if 'hair' not in allowed:
                raise ValueError('hair_region edits require --redo hair: '+edit)
            parts=field.split('.')
            if len(parts)!=3:
                raise ValueError('Expected hair_region.<region>.<param>=<value>: '+edit)
            _,reg,param=parts
            hr_edits.setdefault(reg,{})[param]=json.loads(value)
            continue
        if root_key=='hair_material':
            if 'hair' not in allowed:
                raise ValueError('hair_material edits require --redo hair: '+edit)
            if '.' not in field:
                hm_edits['preset']=parse_material_override('preset',value)
            else:
                _,key=field.split('.',1)
                hm_edits[key]=parse_material_override(key,value)
            continue
        if root_key.removesuffix('_color') not in allowed:
            raise ValueError('Edits must stay inside --redo: '+edit)
        if '.' in field:
            slot,key=field.split('.',1)
            if slot not in style_cut:
                raise ValueError('Unknown pattern slot '+slot)
            style_cut[slot][key]=json.loads(value)
        elif field=='hair_color' and 'hair' in allowed:
            spec['dyes']['hair']=value
            if spec['outfit']['hair']==PIECE:
                style_cut['hair']['recolor']=1
                if 'hair_material' in spec and spec['hair_material'] is not None:
                    hm_edits.setdefault('colorMode','dye')
                    hm_edits.setdefault('baseColor',parse_material_override('baseColor',value))
        elif field in spec['outfit']:
            spec['outfit'][field]=value
        elif field in ('iris','skin','fabric','gold'):
            spec['dyes'][field]=value
        elif field in members((*FACE,'body')) and field!='iris':
            spec['proportions'][field]=float(value)
        else:
            raise ValueError('Unknown field '+field)
    if hm_edits:
        if spec['outfit']['hair']!=PIECE:
            raise ValueError('hair_material is only supported on anime-hairdeck hairstyles')
        if 'preset' in hm_edits:
            merged=dict(hm_edits)
        else:
            merged=dict(spec.get('hair_material') or {'preset':'anime-silk'})
            merged.update(hm_edits)
            if any(k in hm_edits for k in ('rootColor','baseColor','tipColor')) and 'colorMode' not in hm_edits:
                if merged.get('colorMode')=='source':
                    merged['colorMode']='gradient'
        spec['hair_material']=resolve_hair_material(
            merged, dye=spec['dyes'].get('hair'), recolor=style_cut['hair'].get('recolor',0)
        )
    if hs_edits:
        if spec['outfit']['hair']!=PIECE:
            raise ValueError('hair_style is only supported on anime-hairdeck hairstyles')
        from hairdeck_library import STYLE_FIELDS, resolve_hair_style, style_to_hair_controls
        cur=spec.get('hair_style') or {}
        merged={k:cur[k] for k in STYLE_FIELDS if k in cur}
        merged.update(hs_edits)
        resolved=resolve_hair_style(merged)
        spec['hair_style']=resolved
        spec['hair_controls']=style_to_hair_controls(resolved,spec.get('hair_controls'))
    if hr_edits:
        if spec['outfit']['hair']!=PIECE:
            raise ValueError('hair_region is only supported on anime-hairdeck hairstyles')
        from hairdeck_groups import validate_region_controls
        hc=deepcopy(spec.get('hair_controls') or {'version':1,'regions':{}})
        hc.setdefault('version',1)
        hc.setdefault('regions',{})
        for reg,vals in hr_edits.items():
            hc['regions'].setdefault(reg,{}).update(vals)
        hc['regions']=validate_region_controls(hc['regions'])
        spec['hair_controls']=hc
    if spec['dyes'].get('hair')!=base['dyes'].get('hair'):
        style_art['tips']=tips(spec['dyes'])
    verify_cut(style_cut,spec['outfit']['hair'])
    return spec,style_cut,style_art


def propose(spec,cut,locks,frame,ordinal,seed):
    """Keep the first proposal and count only distinct, permitted alternatives."""
    options=[(deepcopy(spec),deepcopy(cut))]
    if ordinal==0:
        return options[0]
    fixed=members(locks)
    if frame=='portrait':
        choices=PRESETS[1:]+[{'train':'anime-streamers'},{'train':'train'}]
    elif frame=='text':
        choices=[{'arms':'bells','shoulders':'','belt':'belt','train':'anime-streamers'},
                 {'arms':'sleeves','shoulders':'','belt':'sash','train':''},
                 {'arms':'bracers','shoulders':'','belt':'','train':'train'}]
    elif frame=='bust' and spec['outfit']['top']=='ink-top-suon-xam':
        choices=[{'skirt':'ink-gown','boots':'slippers'},{'skirt':'slacks','boots':'riders'}]
    else:
        choices=[{'train':'anime-streamers'},{'train':'train'},{'train':''}]
    for slot,items in [('belt',['belt','sash','']),('arms',['sleeves','bells','bracers']),
                       ('boots',['riders','greaves','slippers'])]:
        choices.extend({slot:item} for item in items)
    for change in choices:
        result=deepcopy(spec)
        for key,value in change.items():
            if key not in fixed:
                result['outfit'][key]=value
        if (result,cut) not in options:
            options.append((result,deepcopy(cut)))
        if ordinal<len(options):
            return options[ordinal]
    raise ValueError('Not enough distinct unlocked choices. Unlock a garment or select one version.')


def brief(folder,info,raw,text,reference):
    folder.mkdir(exist_ok=True,parents=True)
    if info:
        c=info['cues']
        cam=info['camera']
        eyes='cả hai mắt' if info['normalizer_px'] else 'thiếu góc rõ của hai mắt'
        camera=f"yaw {cam['yaw']}°, pitch {cam['pitch']}°, roll {cam['roll']}°. {eyes}."
        f=info['shape']
        signs=[f"Tóc #{c['colors']['hair']}, phom gần {c['hair']}.",
               f"Tròng #{c['colors'].get('iris','chưa thấy')}, độ xếch mắt {f['EyeTilt']:+.2f}.",
               f"Hàm {f['Jaw']:+.2f}, cằm {f['Chin']:+.2f}. Phụ kiện gần {c['jewels'] or 'chưa rõ'}. "
               f"Dáng áo {c.get('top','chưa rõ')}, râu {c.get('facewear') or 'chưa rõ'}."]
        if 'brow_strokes' in info:
            stroke=info['brow_strokes']
            form='rất ngắn' if stroke['span']<.18 else 'rộng và đậm' if stroke['weight']>.052 else 'mảnh, dài'
            signs[1]+=f' Chân mày {form}.'
        source=f"{c['frame']} · phát hiện mặt {info['detector_confidence']:.2f}. {camera}"
        note='Suy đoán hoặc chưa thấy — '+', '.join(c['uncertain'])+'.'
        if c['frame']=='portrait':
            note+=' Trang phục bên dưới do Aster đề xuất. Hai tay để trống.'
        else:
            note+=' Dáng áo và lớp bên trong là gợi ý. Đối chiếu lại tay áo, gấu và phụ kiện.'
        note+=' Phần chưa có mẫu khớp cần người thiết kế riêng.'
        label='Quan sát và ước lượng'
    else:
        gear=raw['outfit']
        extras=' / '.join(v for v in (gear['jewels'],gear['train'],gear['weapon']) if v) or 'chưa chỉ định'
        signs=[f"Tóc {gear['hair']}", f"Áo {gear['top']}, váy {gear['skirt']}", f"Phụ kiện / cầm tay: {extras}"]
        source='Yêu cầu người dùng — '+(text or 'chọn lại công thức đã lưu')
        note='Suy đoán — các chi tiết ngoài mô tả, tỷ lệ và mặt sau. Phần chưa hỗ trợ phải duyệt riêng.'
        label='Diễn giải, cần đối chiếu yêu cầu'
    lines=['# Ba dấu hiệu trước khi dựng','',source,'',*[f'{i}. {label} — {s}' for i,s in enumerate(signs,1)],
           '',note,'','Giữ nét ở 0° và ±35°, đọc phom toàn thân ở 158 px. Đối chiếu mái, đồng tử gần máy, mép váy và khớp vai.',
           'Độ giống và chất liệu được người xem duyệt riêng. Không dùng tên tệp để nhận diện.']
    if reference:
        lines.append('Ảnh bổ sung chỉ được áp dụng cho vùng yêu cầu làm lại.')
    (folder/'brief.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
    return signs
