"""Bind-space deformation fields. Adjacent garment surfaces follow the same body changes."""
import numpy as np
from shape import smooth
from sculpt import FIELDS, displace

HEADS = {'wolf','head','dahlia','mei','rhea','kestrel','soren','iris','orion','piper'}
HAIR = {'swept','coiled','glasses','bob','cascade','crop','ponytail','buns','pins','compass','circlet','visor','mask','hood','knight-helm'}
GEAR = {'saber','greatsword','staff','halberd','hammer','cutter','bow','dagger','shield','focus',
        'quiver','satchel','wings','fan','book','lance','knight-sword','knight-shield'}
GRIP = {'gauntlets','body','cloud','ember','bells','bracers','plate-arms','sleeves','gloves','knight-arms'}


def targets(name):
    if name in {'brush','scarf','mane'}:
        return []
    if name in HEADS:
        return ['Cheeks','Eyes','Jaw','Blink','BlinkEyes',*FIELDS]
    if name=='beard':
        return ['Cheeks','Jaw','Chin','Mouth','Smile']
    if name in {'cascade','ponytail'}:
        return ['Wings','Quiver']
    if name in {'wings','quiver'}:
        return ['Frame','Build','ManeRoom']
    if name in HAIR:
        return []
    if name in GEAR:
        return ['Frame','Build'] if name in {'satchel','quiver'} else ['Frame']
    return ['Frame','Build','Waist','Junior']+(['GripL','GripR','GripFan','GripPole'] if name in GRIP else [])


def deltas(name, p, j, w, material=None, fingers=()):
    x,y,z = p.T
    ax = abs(x)
    hands = {}
    for key in targets(name):
        if name=='wolf':
            from wolf import morph
            yield morph(key,p,material)
            continue
        d = np.zeros_like(p)
        if key=='Frame' and name in GEAR and name not in {'satchel','quiver','wings'}:
            d[:,0] = (.031 if name in {'shield','fan','book','knight-shield'} else -.031)
            d[:,2] = .0034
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
            elif name=='cascade':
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
        elif key in FIELDS:
            d = displace(key,p)
        elif key=='Cheeks':
            front = smooth((z-.01)/.055)
            jaw = smooth((1.616-y)/.064)*smooth((y-1.496)/.041)
            d[:,0] = x*(.113*jaw+.03*front)
            d[:,1] = front*.009*smooth((1.576-y)/.07)
            d[:,2] = -.0038*front*np.exp(-((y-1.562)/.014)**2-(x/.011)**2)
        elif key in ('Eyes','BlinkEyes'):
            if key=='BlinkEyes' and material not in ('eyes','lashes'):
                yield d
                continue
            mask = smooth((z-.028)/.033)*np.exp(-((y-1.596)/.026)**4)*smooth(ax/.018)
            d[:,0] = .105*np.sign(x)*(ax-.034)*mask
            d[:,1] = .22*(y-1.5955)*mask
            if key=='BlinkEyes':
                d[:,1] *= -1
                d[:,0] = 0
        elif key=='Blink':
            if material in ('eyes','lashes'):
                from portrait import eyelid_delta
                d[:,1:] = eyelid_delta(p,material)
        elif key=='Jaw':
            d[:,0] = x*.095*smooth((1.588-y)/.047)
            d[:,1] = -.009*smooth((1.566-y)/.052)*smooth(z/.07)
        elif key.startswith('Grip'):
            from grasp import deviation
            d = deviation(key,p,fingers)
            if key in ('GripR','GripL'):
                hands[key] = d
            else:
                d -= hands['GripR' if key=='GripPole' else 'GripL']
        yield d
