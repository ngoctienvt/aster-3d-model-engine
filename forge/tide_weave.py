"""Original woven wave, comet and lunar motifs in local panel coordinates."""
import numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import CubicSpline


def weave(dest):
    # Red and green are metal and pale inlays. Blue stores a low-contrast damask.
    size=1536
    maps=[Image.new('L',(size,size)) for _ in range(3)]
    pen=[ImageDraw.Draw(im) for im in maps]

    def points(coords):
        return [(round(x*size),round(y*size)) for x,y in coords]

    def arc(pts,w=.004,layer=0,tone=255):
        f=CubicSpline(np.linspace(0,1,len(pts)),pts,bc_type='natural')
        pen[layer].line(points(f(np.linspace(0,1,99))),fill=tone,width=max(1,round(w*size)),joint='curve')

    def gleam(x,y,w,h,layer=0):
        pen[layer].polygon(points([(x,y-h),(x+w*.22,y-.18*h),(x+w,y),(x+w*.2,y+h*.19),
                               (x,y+h),(x-w*.2,y+h*.19),(x-w,y),(x-w*.22,y-.18*h)]),255)
    for i in range(7):
        for j in range(9):
            x=i/6+(j%2)/12
            y=j/8
            for k in range(3):
                a=np.linspace(-1.37,1.37,14)
                r=.079-k*.011
                arc(np.column_stack((x+np.sin(a)*r,y+.72*np.cos(a)*r)),.0028,2,160-34*k)
            gleam(x,y+.024,.012,.017,2)
    # The hem and the collar keep a negative-space centre.
    for sign in [-1,1]:
        def mirror(coords):
            return [(.5+sign*x,y) for x,y in coords]
        for k in [0.,.017]:
            arc(mirror([(0,.045+k),(.112,.093+k),(.26,.069+k),(.49,.118+k)]),.004 if k else .009)
        arc(mirror([(.005,.15),(.17,.22),(.304,.185),(.429,.272),(.465,.493)]),.006)
        arc(mirror([(.092,.16),(.267,.164),(.393,.235),(.361,.311),(.309,.279),(.331,.264)]),.004,1)
        arc(mirror([(.073,.221),(.168,.29),(.301,.351),(.356,.461),(.282,.545)]),.007,1)
        arc(mirror([(.03,.253),(.196,.362),(.218,.48),(.13,.49),(.127,.435),(.16,.426)]),.004)
        arc(mirror([(.015,.245),(.19,.405),(.09,.61),(.033,.82)]),.004,1)
        arc(mirror([(.173,.794),(.284,.657),(.407,.6),(.469,.427)]),.004,0)
        for x,y,w in [(.27,.354,.022),(.398,.18,.014),(.117,.152,.016),(.391,.544,.019),(.092,.74,.013)]:
            gleam(.5+sign*x,y,w,w*1.4)
    gleam(.5,.177,.052,.088)
    gleam(.5,.45,.073,.176,1)
    gleam(.5,.46,.036,.101,0)
    for y in [.666,.725,.875]:
        gleam(.5,y,.009,.014)
    data=Image.merge('RGB',maps).resize((768,768),Image.Resampling.LANCZOS)
    data.save(dest/'tide-brocade.png')
