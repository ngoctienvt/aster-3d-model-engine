"""Estimate visible silhouettes in interocular units without using file names or presets."""
import numpy as np


def crown(rgb,x,y,fg,hsv,pigment):
    # Avoid sampling skin or an eyebrow when the hairline sits above an exposed forehead.
    upper=fg&(abs(x)<.86)&(y> -1.66)&(y< -1.13)
    if upper.sum()<16:
        return None,False
    warm=upper&((hsv[:,:,0]<22)|(hsv[:,:,0]>165))&(hsv[:,:,1]<103)&(hsv[:,:,2]>159)
    pale=warm.sum()>.64*upper.sum()
    return pigment(rgb,upper,bright=.59),bool(pale)


def gathered(x,y,fg,scale,forehead,yaw,hood,pale):
    # A tall knot sits above the normal crown. Look for a lateral projection on the
    # same silhouette before proposing a transverse pin. The far side may be cropped.
    def width(a,b):
        band=fg&(y>a)&(y<b)&(abs(x)<4.6)
        if band.sum()<.031*scale**2:
            return 0.
        return float(np.ptp(np.percentile(x[band],[1.5,98.5])))
    upper=width(-3.46,-2.49)
    mid=width(-2.39,-1.32)
    brow=width(-1.24,-.65)
    tall=upper>.48 and mid>.96 and upper<4.55
    if hood or (forehead<.80 and not (tall and pale)):
        return {}
    # A large dark curtain beside a visible forehead is likely straight loose hair.
    if not tall and width(.21,.92)>2.32:
        return {}
    knot=round(float(np.clip(upper*.25+.13,.46,1.)),3) if tall else .1
    ornaments={}
    if tall and mid>max(upper+.9,brow+.19):
        ornaments['jewels']='ink-orn-tram-xuong' if pale else 'ink-orn-quan-vang'
    return {'hair':'anime-swept','knot':knot,'tendrils':.92 if tall and abs(yaw)>18 else .42 if tall else 0.,
            **ornaments}


def beard(x,y,fg,hsv,chin,scale):
    """Require a dark upper lip, a light cheek and a continuous dark tuft below the jaw."""
    value=hsv[:,:,2]
    def median(a,b,left,right):
        m=fg&(y>chin*a)&(y<chin*b)&(abs(x)>left)&(abs(x)<right)
        return float(np.median(value[m])) if m.sum()>.016*scale**2 else None
    cheek=median(.18,.35,.32,.69)
    lip=median(.5,.62,0,.31)
    below=[median(a,a+.18,0,.28) for a in (.94,1.13,1.32)]
    if None in (cheek,lip,*below):
        return ''
    if cheek>145 and lip<cheek*.6 and max(below)<min(121,cheek*.56):
        return 'ink-beard-ba-chom-dai'
    return ''


def garment(rgb,x,y,fg,hsv,pigment,silhouette):
    if silhouette!='lotus':
        return {},None
    length=float(np.percentile(y[fg],99.6))
    # Only suggest the wide-sleeved set if both sleeves flare beyond the hips.
    flanks=fg&(y>length*.23)&(y<length*.48)
    hips=fg&(y>length*.72)&(y<length*.85)
    if not flanks.any() or not hips.any():
        return {},None
    left,right=np.percentile(x[flanks],[4,96])
    hem=float(np.percentile(abs(x[hips]),91))
    if min(-left,right)<max(3.8,1.27*hem):
        return {},None
    outer=fg&(y>length*.13)&(y<length*.34)&(abs(x)>1.85)
    # Keep chromatic, shaded fabric, including desaturated green. Discard cream lining.
    swatch=outer&(hsv[:,:,1]>19)&(hsv[:,:,2]>43)&(hsv[:,:,2]<183)
    robe={'top':'ink-robe','arms':'ink-sleeves','skirt':'ink-gown','belt':'ink-sash',
          'boots':'ink-boots','shoulders':'ink-coat'}
    return robe,pigment(rgb,swatch,bright=.59)


def neckline(rgb,x,y,fg,hsv,pigment,cues):
    """Look for a narrow dark standing collar over a lighter cloth panel."""
    if cues['frame']!='bust':
        return
    hue,sat,val=hsv.transpose(2,0,1)
    collar=fg&(y>1.86)&(y<2.97)&(abs(x)<1.63)
    chest=fg&(y>3.25)&(y<5.8)&(abs(x)<2.5)
    dark=collar&(val<122)&(sat>34)
    light=chest&(val>158)&(sat<105)
    if dark.sum()<max(28,.18*collar.sum()) or light.sum()<max(42,.41*chest.sum()):
        return
    top=pigment(rgb,light,bright=.72)
    accent=pigment(rgb,dark,bright=.69)
    cues['colors'].update(fabric=top,gold=accent)
    cues.update(top='ink-top-suon-xam',arms='ink-arms-suon-xam')
    cues['uncertain'].extend(['waist','skirt','boots'])
