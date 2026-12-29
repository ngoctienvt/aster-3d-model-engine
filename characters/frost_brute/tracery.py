"""Pointed arches and dark undercut rims following the gauntlet's curved shell."""
import numpy as np


def closed(rings):
    faces=[]
    for low,high in zip(rings,rings[1:]):
        for i in range(len(low)):
            j=(i+1)%len(low)
            faces.extend([(low[i],low[j],high[j]),(low[i],high[j],high[i])])
    for i in range(1,len(rings[0])-1):
        faces.extend([(rings[0][0],rings[0][i+1],rings[0][i]),
                      (rings[-1][0],rings[-1][i],rings[-1][i+1])])
    faces=np.array(faces)
    a,b,c=faces.transpose(1,0,2)
    if np.einsum('ij,ij->',a,np.cross(b,c))<0:
        faces=faces[:,::-1].copy()
    return faces


def gauntlet(centre,radii):
    x,y,z=centre
    w,h,d=radii
    levels=[-1,-.92,-.79,-.38,.11,.54,.86,1]
    scale=[.92,1,1.005,.981,.922,.789,.54,.34]

    def point(a,t,offset=0):
        r=np.interp(t,levels,scale)+offset
        hem=(.25-.55*np.abs(np.cos(a+.45))**5)*((1-t)*.5)**2
        return (x+w*r*np.sin(a),y+h*(t+hem),z+d*r*np.cos(a))

    def band(rows):
        return closed([[point(a,t,k) for a in np.arange(32)*np.pi/16] for t,k in rows])

    yield 'hand.R',8,band([(t,0) for t in levels])
    yield 'hand.R',5,band([(-1.06,-.045),(-.996,.036),(-.849,.028),(-.814,-.018)])
    # Recessed stone-coloured reveal and a narrower frost highlight.
    shape=[(-1,-1),(-1,.04),(-.81,.47),(-.43,.79),(0,1),
           (.43,.79),(.81,.47),(1,.04),(1,-1)]
    for angle in [-2.78,-1.91,-1.07,-.23,.63,1.60,2.53]:
        def lancet(layers):
            return closed([[point(angle+.246*u*width,-.015+.525*v*height,offset)
                            for u,v in shape] for width,height,offset in layers])
        yield 'hand.R',6,lancet([(1.04,1.02,-.045),(1,1,.026),(.78,.91,.049)])
        yield 'hand.R',8,lancet([(.78,.91,.025),(.69,.82,.068)])

