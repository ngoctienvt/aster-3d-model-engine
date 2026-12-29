"""Bind-space deformation fields. Adjacent garment surfaces follow the same body changes."""
import numpy as np
from shape import smooth
from sculpt import FIELDS, displace

HEADS = {'wolf','head','dahlia','mei','rhea','kestrel','soren','iris','orion','piper','xian','ink-head'}
HAIR = {
    'swept','coiled','glasses','bob','cascade','crop','ponytail','buns','pins','compass','circlet','visor','mask','hood','knight-helm','lotus-pin',
    'anime-cascade','anime-buns','anime-bob','anime-mist','anime-plait','anime-swept','anime-hairdeck','anime-pin','tide-veil',
    'ink-tail','ink-ribbon','ink-field-ties',
    'ink-fringe-re-ngoi','ink-fringe-mai-thua','ink-fringe-mai-bang','ink-fringe-lech-trai','ink-fringe-vuot-nguoc','ink-fringe-hai-loc-dai','ink-fringe-ruoi-tre',
    'ink-hair-duoi-ngua','ink-hair-xoa-dai','ink-hair-nua-bui','ink-hair-bui-doi','ink-hair-bui-cao-tram','ink-hair-tet-lech',
    'ink-hair-quan-xoa','ink-hair-bui-nho','ink-hair-duoi-ngua-nam','ink-hair-xoa-roi','ink-hair-ngan-ram','ink-hair-troc',
    'ink-beard-ria-mong','ink-beard-ba-chom-dai','ink-beard-quai-non','ink-beard-de',
    'ink-orn-quan-vang','ink-orn-tram-ngoc','ink-orn-tram-xuong','ink-orn-khan-dau',
    'ink-mask-bit-mat','ink-mask-khan-che',
    'ink-fringe-mai-cheo-che-mat','ink-fringe-mai-ngan-lom-chom',
    'ink-hair-bui-ban-nguyet','ink-hair-hai-duoi','ink-hair-tet-doi','ink-hair-bui-gia',
    'ink-hair-bac-dai','ink-hair-toc-xoan','ink-hair-cat-ngang-vai','ink-hair-bom-ngua',
    'ink-beard-bac-dai','ink-beard-lom-chom',
    'ink-orn-hoa-cai','ink-orn-vong-tran','ink-orn-sung-go',
    'ink-mask-mat-na-go','ink-mask-mat-na-ban','ink-mask-non-la','ink-mask-man-che',
}
GEAR = {'saber','greatsword','staff','halberd','hammer','cutter','bow','dagger','shield','focus',
        'quiver','satchel','wings','fan','book','lance','knight-sword','knight-shield','jade-pendant',
        'ink-gourd','ink-scabbard','ink-sheath','jian',
        'ink-wooden-sword','ink-dao','ink-spear','ink-staff','ink-fan','ink-umbrella','ink-chain','ink-herb-basket','ink-field-basket','ink-bow','ink-beads'}
GRIP = {'tide-sleeves','gauntlets','body','cloud','ember','bells','bracers','plate-arms','sleeves','gloves','knight-arms','drape',
        'ink-sleeves','ink-field-sleeves','ink-arms-dao-bao','ink-arms-tong-mon','ink-arms-vo-phuc','ink-arms-dan-lang','ink-arms-ca-sa','ink-arms-ma-giao','ink-arms-suon-xam'}


def targets(name):
    if name in {'brush','scarf','mane'}:
        return []
    if name=='anime':
        from anime_motion import EXTRA
        return targets('head')+EXTRA
    if name in HEADS or name=='lian':
        return ['Cheeks','Eyes','Jaw','Blink','BlinkEyes',*FIELDS]
    if name=='beard':
        return ['Cheeks','Jaw','Chin','Mouth','Smile']
    if name in {'cascade','anime-cascade','ponytail','silktail','topknot'}:
        return ['Wings','Quiver']
    if name in {'wings','quiver'}:
        return ['Frame','Build','ManeRoom']
    if name in HAIR:
        return []
    if name in GEAR:
        return ['Frame','Build'] if name in {'satchel','quiver','jade-pendant','ink-gourd','ink-scabbard','ink-sheath','ink-herb-basket','ink-field-basket','ink-beads'} else ['Frame']
    keys=['Frame','Build','Waist','Junior']
    if name in GRIP:
        keys+=['GripL','GripR','GripFan','GripPole']
    if name in {'body','tide-collar'}:
        keys.append('NeckWidth')
    return keys


def deltas(name, p, j, w, material=None, fingers=()):
    identity = p
    if name=='anime' and material in ('anime-eye','anime-lid'):
        from anime_motion import lid_anchors
        identity = lid_anchors(p)
    x,y,z = identity.T
    ax = abs(x)
    hands = {}
    for key in targets(name):
        if name=='anime' and key=='Brows' and material!='anime-brow':
            # The brow ribbon rotates independently. Moving the forehead pinches the nose bridge.
            yield np.zeros_like(p)
            continue
        if name=='anime' and key not in (*FIELDS,'Cheeks','Jaw','Taper'):
            from anime_motion import delta
            yield delta(key,p,material)
            continue
        if name=='wolf':
            from wolf import morph
            yield morph(key,p,material)
            continue
        d = np.zeros_like(p)
        if key=='Frame' and name in GEAR and name not in {'satchel','quiver','wings','jade-pendant','ink-gourd','ink-scabbard','ink-sheath','ink-herb-basket','ink-field-basket','ink-beads'}:
            d[:,0] = (.031 if name in {'shield','fan','book','knight-shield'} else -.031)
            d[:,2] = .0034
        elif key=='NeckWidth':
            influence=smooth((y-1.414)/.057)*(.235+.177*smooth((y-1.472)/.056))
            d[:,0]=x*influence
            d[:,2]=z*influence*.57
        elif key=='Frame':
            influence = smooth((1.475-y)/.115)*smooth((y-.135)/.67)
            d[:,0] = .118*x*influence
            d[:,2] = .097*z*influence
        elif key in ('Wings','Quiver'):
            # Gather only the locks behind the neck. Keep the fringe and side curls in place.
            mask = smooth((1.538-y)/.246)*smooth((-z-.021)/.054)
            if key=='Wings':
                d[:,0] = -.51*x*mask
                d[:,2] = .058*mask
                d[:,1] = .044*mask
            elif name in {'cascade','anime-cascade'}:
                d[:,0] = (.105-.35*x)*mask
                d[:,2] = .043*mask
                d[:,1] = .034*mask
            else:
                d[:,0] = .066*mask
                d[:,2] = .033*mask
        elif key=='ManeRoom':
            # Fixed shoulder ends, sliding outer bracket. Rigid gear stays rigid.
            d[:,2] = (-.075 if name=='wings' else -.053)*smooth((-z-.055)/.034)
        elif key=='Build' and name in {'wings','quiver'}:
            d[:,2] = -.014*smooth((-z-.055)/.034)
        elif key=='Build':
            # A broader shoulder girdle, flatter sternum and squarer waist.
            upper = smooth((y-.842)/.38)*smooth((1.52-y)/.092)
            mid = np.exp(-((y-1.08)/.091)**2)
            hips = np.exp(-((y-.918)/.103)**2)
            arm = smooth((ax-.132)/.058)*smooth((y-.955)/.38)*smooth((1.47-y)/.07)
            d[:,0] = x*((.195*upper+.135*mid-.06*hips)*(1.-arm)+.163*arm)
            d[:,2] = .094*z*upper-.021*np.exp(-((y-1.284)/.062)**2-((ax-.059)/.07)**2)*smooth(z/.095)
            d[:,1] = .012*upper*smooth(ax/.16)
        elif key=='Waist':
            taper = np.exp(-((y-1.081)/.111)**2)*(1.-smooth((ax-.155)/.051))
            d[:,0] = .14*x*taper
            d[:,2] = .13*z*taper
        elif key=='Junior':
            waist = np.exp(-((y-1.088)/.119)**2)
            upper = smooth((y-1.12)/.19)*smooth((1.46-y)/.076)
            d[:,0] = x*(.133*waist-.065*upper)*(1.-smooth((ax-.149)/.05))
            d[:,2] = .104*z*waist-.038*np.exp(-((y-1.281)/.073)**2-((ax-.057)/.086)**2)*smooth(z/.089)
            # Reduce the hip flare across the entire outfit, including the upper leg seams.
            d[:,0] -= .093*x*np.exp(-((y-.895)/.11)**2)*(1.-smooth((ax-.16)/.058))
        elif key in FIELDS or key=='Taper':
            d = displace(key,identity)
        elif key=='Cheeks':
            front = smooth((z-.01)/.055)
            jaw = smooth((1.616-y)/.064)*smooth((y-1.496)/.041)
            d[:,0] = x*(.113*jaw+.03*front)
            d[:,1] = front*.009*smooth((1.576-y)/.07)
            d[:,2] = -.0038*front*np.exp(-((y-1.562)/.014)**2-(x/.011)**2)
        elif key in ('Eyes','BlinkEyes'):
            if key=='BlinkEyes' and material not in ('eyes','lashes','lid','fringe','cornea','chibi-eye'):
                yield d
                continue
            mask = smooth((z-.028)/.033)*np.exp(-((y-1.596)/.026)**4)*smooth(ax/.018)
            d[:,0] = .105*np.sign(x)*(ax-.034)*mask
            d[:,1] = .22*(y-1.5955)*mask
            if key=='BlinkEyes':
                d[:,1] *= -1
                d[:,0] = 0
        elif key=='Blink':
            if name=='lian':
                from orbital import MOVING, blink
                if material in MOVING:
                    d[:,1:] = blink(p,material)
            elif name=='xian':
                if material in ('chibi-eye','lashes'):
                    from xian import eyelid_delta
                    d[:,1:] = eyelid_delta(p,material)
            elif material in ('eyes','lashes'):
                from portrait import eyelid_delta
                d[:,1:] = eyelid_delta(p,material)
        elif key=='Jaw':
            d[:,0] = x*.095*smooth((1.588-y)/.047)
            d[:,1] = -.009*smooth((1.566-y)/.052)*smooth(z/.07)
        elif key.startswith('Grip'):
            from grasp import deviation
            # Wide cuffs hang clear of the hand, so closing the fingers must not drag the cloth.
            d = np.zeros_like(p) if name.startswith('ink-') else deviation(key,p,fingers)
            if key in ('GripR','GripL'):
                hands[key] = d
            else:
                d -= hands['GripR' if key=='GripPole' else 'GripL']
        yield d
