import numpy as np
from PIL import Image


def paint(folder, panels, size):
    canvas = np.zeros((size, size, 3), dtype=np.uint8)
    masks = np.zeros_like(canvas)
    normals = np.zeros_like(canvas)
    grid = int(np.ceil(np.sqrt(len(panels)-1))) or 1
    boxes = []
    for index, (color, kind) in enumerate(panels):
        if not index:
            left, top, right, bottom = 0, 0, size, size//3
        else:
            row, col = divmod(index-1, grid)
            left, right = col*size//grid, (col+1)*size//grid
            top, bottom = [size//3+step*(size-size//3)//grid for step in (row,row+1)]
        boxes.append(np.array([left+3,top+3,right-left-6,bottom-top-6])/size)
        around, along = np.mgrid[top:bottom,left:right].astype(float)
        along = (along-left-3)/(right-left-6)
        around = (around-top-3)/(bottom-top-6)
        tint = np.array(list(bytes.fromhex(color)))
        grain = .04*np.sin(around*139+4*np.sin(along*11))+.018*np.sin(around*389+along*41)
        shade = .85+.15*np.sin(along*3.14)+grain
        relief = grain*.15
        ao = .69+.3*np.clip(along*4,0,1)
        if kind == 'scale':
            rows = around*18
            ridge = (along*38+.46*np.cos(np.pi*rows))%1
            seam = np.exp(-((ridge-.16)/.086)**2)
            belly = np.clip((np.cos(around*np.pi*2)-.14)*6,0,1)
            ivory = np.array([245,237,214])*(.84+.16*np.sin(along*184))[:,:,None]
            blue = np.array([40,86,121]) if color=='288477' else np.array([108,50,44])
            tint = blue+(tint-blue)*(.56+.43*np.sin(around*13))[:,:,None]+np.array([45,51,62])*ridge[:,:,None]**4
            tint = tint*(1-belly[:,:,None])+ivory*belly[:,:,None]
            shade += .25*ridge-.26*seam
            ao *= 1-.3*seam-.2*belly
            relief += .35*ridge
        if kind == 'plume':
            distance = abs(np.cos(around*np.pi*2))
            shaft = np.exp(-100*distance**2)
            fibers = np.sin(145*along-28*distance+2*np.sin(12*along))
            shade += .14*fibers-.22*distance+.29*shaft
            relief += .09*fibers+.33*shaft
            tint = tint+(np.array([220,151,79])-tint)*(.52*along**3+.36*shaft)[:,:,None]
        if kind in ('fur','coal'):
            strokes = np.sin(around*263+5*np.sin(around*29+along*8)+along*23)
            shade += .085*strokes+.055*np.sin(around*67+along*16)
            relief += .12*strokes
            ao *= .8+.2*np.sin(along*np.pi)
            if kind=='coal':
                crack = np.clip(1-abs(np.sin(along*17+.7*np.sin(around*32)+.21*np.sin(around*86)))*9,0,1)
                tint = tint+(np.array([212,76,42])-tint)*crack[:,:,None]
                relief -= .42*crack
        if kind in ('stone','antler'):
            vein = np.sin(along*13+around*9+1.7*np.sin(around*18+along*5)+grain*5)
            fleck = np.clip((vein-(.87 if kind=='antler' else .65))*7,0,1)
            hue = [220,181,104] if kind=='antler' else [120,150,92]
            tint = tint+(np.array(hue)-tint)*fleck[:,:,None]
            relief += .15*vein+.25*fleck
            shade += .08*vein
        if kind == 'eye':tint = np.array([245,208,116])
        region = np.s_[top:bottom,left:right]
        canvas[region] = np.clip(tint*shade[:,:,None],0,255)
        masks[region] = np.stack([ao*255,185+37*shade,np.full_like(ao,255 if kind=='eye' else 82 if kind=='halo' else 0)],axis=2)
        vertical,horizontal = np.gradient(relief)
        normals[region] = np.clip(np.stack([128-310*horizontal,128-310*vertical,np.full_like(ao,253)],axis=2),0,255)
    for label, pixels in zip(('paint','mask','normal'),(canvas,masks,normals)):
        Image.fromarray(pixels).save(folder/(label+'.png'),compress_level=2)
    return boxes
