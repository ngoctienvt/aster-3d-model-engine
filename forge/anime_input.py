"""Local catalog and bounded descriptions for the standalone character pipeline."""
from functools import lru_cache
import gzip
import json
import math
from pathlib import Path
import re
import unicodedata

from anime_assets import verify_cut, SLOTS, PIECE
from anime_options import members
from anime_features import FIELDS
from hairdeck_material import resolve_hair_material

LIBRARY=Path(__file__).with_name('atelier-data.json.gz')
EXTRA={
    'hair':{'anime-plait':['toc tet','bim toc','braid','braids','braided','plaits'],
            'anime-swept':['toc vuot nguoc','bui cao','high bun','swept back'],
            'anime-mist':['toc suong','mist bob'],'anime-buns':['toc bui','buns'],
            'anime-bob':['toc ngan','toc bob','short hair','bob'],'anime-cascade':['toc dai','long hair']},
    'jewels':{'anime-pin':['tram sao','kep toc hinh sao','star pin','star clip'],
              'tide-veil':['mu trum','hood','hooded'],'pins':['tram ngoc','kep toc','pins']},
    'top':{'anime-coat':['ao khoac bat doi xung','ao vat lech','asymmetric coat','asymmetrical coat']},
    'train':{'anime-streamers':['dai vai dai','dai lua dai','long ribbon','streamers']},
    'skirt':{'anime-flare':['vay xoe','vay canh xoe','flared skirt']},
    'boots':{'greaves':['giay giap','greaves'],'riders':['ung','boots']},
    'belt':{'belt':['that lung','belt'],'sash':['dai lung','sash']},
    'neck':{'tide-collar':['vong bac','silver torc']},
}
IMAGE_LABELS={'head':['anime'],'hair':['anime-bob','anime-mist','anime-cascade','anime-swept'],
              'jewels':['','tide-veil','anime-pin','ink-orn-tram-xuong','ink-orn-quan-vang'],
              'skirt':['slacks','anime-flare','lotus','ink-gown','ink-skirt-suon-xam'],
              'top':['anime-coat','ink-robe','ink-top-suon-xam'],
              'facewear':['','ink-beard-ba-chom-dai'],'arms':['sleeves','ink-sleeves','ink-arms-suon-xam'],
              'shoulders':['','ink-coat'],'belt':['','ink-sash'],'boots':['riders','ink-boots']}


@lru_cache(maxsize=1)
def library():
    with gzip.open(LIBRARY,mode='rt',encoding='utf8') as f:
        data=json.load(f)
    if data['schema']!=1 or not all(set(v)<=set(data['slots'][k]) for k,v in IMAGE_LABELS.items()):
        raise ValueError('Studio library mismatch')
    data['dimensions'].extend(k for k in FIELDS if k not in data['dimensions'])
    return data


def validate(spec):
    data=library()
    if not isinstance(spec,dict) or not {'outfit','dyes','proportions'}<=spec.keys():
        raise ValueError('Incomplete character recipe')
    if 'identity_seed' in spec and (type(spec['identity_seed'])!=int or not 0<=spec['identity_seed']<=2147483647):
        raise ValueError('Invalid identity seed')
    shape=spec['proportions']
    outfit=spec['outfit']
    if not isinstance(outfit,dict) or set(outfit)!=set(data['slots']) or outfit['head']!='anime':
        raise ValueError('Expected all slots and an anime head')
    for slot,item in outfit.items():
        if not isinstance(item,str) or (item not in data['slots'][slot] and not (slot=='hair' and item==PIECE)):
            raise ValueError('Invalid item in '+slot)
    if not isinstance(shape,dict) or not isinstance(spec['dyes'],dict):
        raise ValueError('Invalid proportions or dyes')
    for key,v in shape.items():
        if key not in data['dimensions'] or type(v) not in (int,float) or not math.isfinite(v):
            raise ValueError('Invalid dimension '+key)
        if key=='Height':
            valid=60<=v<=225
        elif key in ('Junior','Elder'):
            valid=v in (0,1)
        else:
            valid=(0 if key=='Almond' else -1)<=v<=1
        if not valid:
            raise ValueError('Out of range '+key)
    if shape.get('Junior') and (shape.get('Elder') or any(outfit[k] not in v for k,v in data['child'].items())):
        raise ValueError('Incompatible proportions or clothing')
    for key,v in spec['dyes'].items():
        if key not in ('iris','skin','hair','fabric','gold') or not isinstance(v,str) or not re.fullmatch('#?[a-fA-F0-9]{6}',v):
            raise ValueError('Invalid dye '+key)
    if 'hair_material' in spec and spec['hair_material'] is not None:
        recolor = spec.get('design', {}).get('cut', {}).get('hair', {}).get('recolor', 0)
        resolve_hair_material(spec['hair_material'], dye=spec['dyes'].get('hair'), recolor=recolor)
    if 'hair_style' in spec and spec['hair_style'] is not None:
        hs = spec['hair_style']
        if not isinstance(hs, dict) or hs.get('version') != 1 or not isinstance(hs.get('template'), str):
            raise ValueError('Invalid hair_style contract in recipe')
    if 'design' in spec:
        design=spec['design']
        if (not isinstance(design,dict) or type(design.get('version'))!=int or design['version']!=1
                or not isinstance(design.get('art'),dict) or not isinstance(design.get('locks'),list)
                or not isinstance(design.get('assets'),dict)):
            raise ValueError('Unknown design version')
        members(design['locks'])
        verify_cut(design.get('cut'),outfit['hair'])
        expected={'face_sdf':'anime-sdf',**{k:outfit[k] for k,v in SLOTS.items() if outfit[k] in v}}
        if outfit['top'] in ('anime-coat','tide-silk') or 'skirt' in expected or 'train' in expected:
            expected['brocade']='brocade'
        if set(design['assets'])!=set(expected):
            raise ValueError('Incomplete asset list')
        for slot,record in design['assets'].items():
            if (not isinstance(record,dict) or record.get('id')!=expected[slot]
                    or not isinstance(record.get('rev'),str) or not re.fullmatch('[a-f0-9]{24}',record['rev'])
                    or (slot in SLOTS and slot not in design['cut'])):
                raise ValueError('Bad saved asset '+slot)
            if record['id']==PIECE and (not isinstance(record.get('cards_sha256'),str) or
                                         not re.fullmatch('[a-f0-9]{64}',record['cards_sha256'])):
                raise ValueError('Invalid HairDeck source digest')
        for name in ('seed','pattern_seed'):
            if type(design.get(name))!=int or not 0<=design[name]<=2147483647:
                raise ValueError('Invalid seed')
        for k,v in design['art'].items():
            if k=='tips' and isinstance(v,str) and re.fullmatch('[0-9a-fA-F]{6}',v):
                continue
            if k not in ('gloss','shine','iris') or type(v) not in (int,float) or not 0<=v<=1:
                raise ValueError('Invalid art field')


def normalize(text):
    text=unicodedata.normalize('NFC',text).lower()
    for word,replacement in [('dễ thương','cute'),('thường','usual'),('trường','school'),('đào','peach'),
                             ('đồ','outfit'),('ống','tube'),('đạo','path'),('bùa','talisman'),('cũng','too')]:
        text=re.sub(r'\b'+word+r'\b',replacement,text)
    text=text.lower().replace('trưởng thành','adult').replace('pháp trượng','staff').replace('cầm','hold')
    text=text.replace('đ','d').replace('cằm','chin').replace('thương','spear').replace('cùng','and')
    return ''.join(k for k in unicodedata.normalize('NFD',text) if not unicodedata.combining(k))


def dyes(text,data):
    subjects={word:kind for kind,words in data['subjects'].items() for word in words}
    subjects.update({'da':'skin','skin':'skin','dress':'fabric','cloak':'fabric','jacket':'fabric'})
    def pattern(terms):
        return r'\b(?:'+'|'.join(map(re.escape,sorted(terms,key=len,reverse=True)))+r')\b'
    feature=re.compile(pattern(subjects))
    color=re.compile(r'#[0-9a-f]{6}\b|'+pattern(data['colors']))
    result={}
    for clause in re.split(r'[,;.\n]',text):
        matches=list(feature.finditer(clause))
        for i,m in enumerate(matches):
            before=clause[matches[i-1].end() if i else 0:m.start()]
            after=clause[m.end():matches[i+1].start() if i+1<len(matches) else len(clause)]
            hit=color.search(after)
            if m.group() in ('hair','eyes','eye','outfit','dress','coat','skirt','trim','skin','jacket'):
                hits=list(color.finditer(before))
                if hits and not before[hits[-1].end():].strip():
                    hit=hits[-1]
            if hit:
                result[subjects[m.group()]]=data['colors'].get(hit.group(),hit.group().lstrip('#'))
    return result


def describe(prompt=''):
    data=library()
    text=normalize(prompt)
    words=' '+' '.join(re.findall('[a-z0-9]+',text))+' '
    gear_words=re.sub(r'\bgiao linh\b','',words)
    gear_words=re.sub(r'\b(no|without|khong) (\w+) (?:or|nor|hay|hoac) ',r'\1 \2 \1 ',gear_words)
    gear=dict.fromkeys(data['slots'],'')
    gear.update(body='body',head='anime',hair='anime-bob',top='anime-coat',skirt='anime-flare',
                arms='sleeves',boots='riders')
    specified=set()
    def has(w):
        return ' '+w+' ' in words
    for slot in sorted(set(EXTRA)|set(data['terms'])):
        choices={**data['terms'].get(slot,{}),**EXTRA.get(slot,{})}
        hits=[(len(w),item) for item,terms in choices.items() for w in terms
              if ' '+w+' ' in (gear_words if slot in ('weapon','offhand') else words)]
        if hits:
            gear[slot]=max(hits)[1]
            specified.add(slot)
    for slot,terms in data['remove'].items():
        prefixes=('khong','khong co','khong hold','khong mang','bo','thao','no','without','without a')
        if any(' '+prefix+' '+w+' ' in gear_words for w in terms for prefix in prefixes):
            gear[slot]=''
            specified.add(slot)
    if gear['jewels']=='tide-veil' and 'hair' not in specified:
        gear['hair']='anime-mist'
    height=re.search(r'(?<![\w.-])([0-9]+(?:\.[0-9]+)?)\s*cm\b',text)
    shape={'Height':float(height[1]) if height else 165.,'Frame':-.24,'Waist':-.12,'Cranium':.3,'NeckWidth':-.68,'NeckLength':-.38}
    if has('mat xech') or has('upturned eyes'):
        shape['EyeTilt']=.7
    elif has('mat ru') or has('drooping eyes'):
        shape['EyeTilt']=-.65
    # Preserve the distinction between “mặt tròn” and “mắt tròn”.
    phrase=' '+re.sub(r'[^\w]+',' ',unicodedata.normalize('NFC',prompt).lower())+' '
    if ' mặt tròn ' in phrase or has('round face'):
        shape.update(Cheeks=.38,Jaw=.21,Taper=-.12,Chin=-.31,ChinPoint=-.11,JawArc=.33,FaceLength=-.22)
    elif has('mat trai xoan') or has('oval face'):
        shape.update(Cheeks=-.1,Jaw=-.32,Taper=.1,Chin=.08,ChinPoint=.34,JawArc=.04,FaceLength=.12)
    elif has('ham vuong') or has('mat goc canh') or has('square jaw'):
        shape.update(Cheeks=-.11,Jaw=.59,Taper=-.18,Chin=.19,ChinPoint=.02,JawArc=.53,FaceLength=.33)
    if has('chin nhon') or has('cam nhon') or has('pointed chin'):
        shape.update(Jaw=-.55,ChinPoint=.82,JawArc=-.12,FaceLength=.16)
    if has('mat hep') or has('narrow eyes'):
        shape.update(Eyes=-.54,Almond=.66,IrisSize=-.56,LashWeight=-.69)
        shape.setdefault('EyeTilt',.05)
    elif ' mắt tròn ' in phrase or has('round eyes'):
        shape.update(Eyes=.58,Almond=.08,IrisSize=.42,LashWeight=.16)
    if has('long may ram') or has('thick brows'):
        shape.update(BrowHeight=-.25,BrowWeight=.84,Brows=.39)
    if has('song mui cao') or has('high nose bridge'):
        shape.update(Bridge=.73,NoseDrop=.37)
    if has('moi mong') or has('thin lips'):
        shape.update(LipVolume=-.51,LipHeight=.08)
    elif has('moi day') or has('full lips'):
        shape.update(LipVolume=.81,LipHeight=-.17)
    if has('moi sam') or has('son sam') or has('dark lipstick'):
        shape['LipShade']=.94
    result={'outfit':gear,'dyes':dyes(text,data),'proportions':shape,'specified':sorted(specified),
            'input':'text' if prompt else 'image','height_source':'text' if height else 'default'}
    validate(result)
    return result
