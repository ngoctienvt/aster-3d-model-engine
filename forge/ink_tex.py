"""Turn the painted references in art/ink into engine maps (logs/ink-*.png)."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from ink_head import SECTION, FACE_PX, FACE_MID, CHIN_PX, CM_PX, SKIN
from shape import rgb, smooth

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT/'art/ink'
OUT = ROOT/'logs'
EYE = (446,584)
GROW = (1.03,1.10)          # Painted eyes are enlarged so they still read from the game camera.


def load(name):
    return np.asarray(Image.open(ART/name).convert('RGB')).astype(float)/255


def fill(img,hole,steps=(48,24,12,6,3)):
    """Smooth membrane fill of a masked area from its surroundings."""
    keep = 1.-hole.astype(float)
    out = img.copy()
    for s in steps:
        k = nd.gaussian_filter(keep,s)[...,None]
        blur = np.stack([nd.gaussian_filter(img[...,i]*keep,s) for i in range(3)],-1)
        out = np.where((hole[...,None])&(k>1e-3),blur/np.maximum(k,1e-3),out)
    return out


def warp(img):
    y,x = np.mgrid[0:FACE_PX,0:FACE_PX].astype(float)
    sx,sy = x.copy(),y.copy()
    for cx in (EYE[0],2*FACE_MID-EYE[0]):
        dx,dy = x-cx,y-EYE[1]
        f = np.exp(-((dx/205)**4+(dy/115)**4))
        sx -= dx*(1-1/GROW[0])*f
        sy -= dy*(1-1/GROW[1])*f
    return np.stack([nd.map_coordinates(img[...,i],[sy,sx],order=1,mode='nearest') for i in range(img.shape[2])],-1)


def stroke(shape,points,widths,scale=4):
    from scipy.interpolate import CubicSpline
    k = np.linspace(0,1,len(points)); t = np.linspace(0,1,240)
    q = CubicSpline(k,np.array(points,float))(t)*scale; w = np.interp(t,np.linspace(0,1,len(widths)),widths)*scale
    im = Image.new('L',(shape*scale,shape*scale)); d = ImageDraw.Draw(im)
    for (x,y),r in zip(q,w):
        d.ellipse((x-r,y-r,x+r,y+r),fill=255)
    return np.asarray(im.resize((shape,shape),Image.LANCZOS))/255.


def canonical(img):
    """Bring the painted face onto the grid of the skull: the eyes sit in its sockets and the chin on its chin."""
    y,x = np.mgrid[0:FACE_PX,0:FACE_PX].astype(float)
    sx,sy = 629+(x-FACE_MID)/.874,1211+(y-CHIN_PX)/.962
    return np.stack([nd.map_coordinates(img[...,i],[sy,sx],order=3,mode='nearest') for i in range(3)],-1).clip(0,1),sx,sy


def face():
    img,sx,sy = canonical(load('face-anime.png'))
    y,x = np.mgrid[0:FACE_PX,0:FACE_PX].astype(float)
    cm = 149+(CHIN_PX-y)*CM_PX
    half = SECTION(np.clip(cm,149,173.3))[...,0]
    inside = half-abs(x-FACE_MID)*CM_PX
    # Pull the reference skin to the character complexion.
    # Relax the brows: their inner ends rise and the outer ends settle, which turns the glare into a calm look.
    u = abs(x-FACE_MID); lift = np.interp(u,[55,75,130,250,350,400],[0,30,22,0,-12,0])*np.exp(-((y-500)/62)**4)
    img = np.stack([nd.map_coordinates(img[...,i],[y+lift,x],order=1,mode='nearest') for i in range(3)],-1)
    gain = rgb(SKIN)/np.median(img[260:400,560:700].reshape(-1,3),0)
    img = np.clip(img*gain,0,1)
    # The drawn jaw line, ears, neck and backdrop are replaced by continued cheek colour.
    drawn = np.interp(sy,[540,600,700,780,820,940,1040,1150,1200,1211],[432,424,386,366,350,298,214,66,2,0])
    low = sy>540
    img = fill(img,low&(abs(sx-629)>drawn))
    closed = img.copy()
    hole = np.zeros(img.shape[:2],bool); lash = np.zeros(img.shape[:2]); crease = lash.copy()
    for m in (1,-1):
        mx = lambda v: v if m==1 else 2*FACE_MID-v
        hole |= ((x-mx(414))/170)**4+((y-586)/80)**4<1
        lash = np.maximum(lash,stroke(FACE_PX,[(mx(a),b) for a,b in [(536,622),(495,636),(440,641),(380,630),(325,603),(276,566)]],[1.2,3.8,5.6,6.6,5.,.5]))
        crease = np.maximum(crease,stroke(FACE_PX,[(mx(a),b) for a,b in [(520,582),(450,566),(380,566),(330,574)]],[.5,1.6,1.8,.6]))
    closed = fill(closed,hole)
    closed = closed*(1-.32*crease[...,None])
    closed = closed*(1-lash[...,None])+rgb('201715')*lash[...,None]
    alpha = smooth(inside/.8)*smooth((cm-148.9)/.5)
    alpha = np.where(low,alpha,smooth(inside/1.4))
    for name,pic in (('open',img),('closed',closed)):
        pic = warp(pic)
        rgba = np.dstack([pic,alpha]).clip(0,1)
        Image.fromarray((rgba*255+.5).astype('uint8'),'RGBA').resize((2048,2048),Image.LANCZOS).save(OUT/f'ink-face-{name}.png')


def gray(img,w,h):
    return np.asarray(Image.fromarray((np.clip(img,0,1)*255).astype('uint8')).resize((w,h),Image.LANCZOS))/255.


def closed_strip(m,k):
    """Cross-fade the ends so the strip closes on itself around a hem."""
    f = smooth(np.linspace(0,1,k)); m = m.copy()
    m[:,:k] = m[:,:k]*f+m[:,-k:]*(1-f)
    return m[:,:-k]


def prints():
    """Repeating sheet: R ink mountains, G gold cloud hem, B damask. Single sheet: R bamboo and sprig, G six metal fittings."""
    m = 1-load('mount.png').min(-1)
    m = gray(closed_strip(gray(np.clip((m-.02)*1.5,0,1)[335:655],2048,512),160),2048,1024)
    b = load('gold-border.png').max(-1)
    rows = np.where((b>.25).mean(1)>.004)[0]; b = b[rows[0]:rows[-1]+1]
    hem = np.zeros((1024,2048)); hem[1024-600:1010] = gray(closed_strip(b,150),2048,586)
    d = load('gold-damask.png').max(-1)
    d = closed_strip(closed_strip(d,70).T,70).T
    Image.fromarray((np.dstack([m,hem,gray(d,2048,1024)])*255).astype('uint8')).save(OUT/'ink-mountain.png')
    sheet = np.zeros((2048,2048,3))
    sheet[:1536,:1024,0] = gray(load('gold-bamboo.png').max(-1),1024,1536)
    sheet[:1024,1024:,0] = gray(load('gold-sprig.png').max(-1),1024,1024)
    metal = load('gold-metal.png').max(-1); h,w = metal.shape
    for i in range(6):
        r,c = divmod(i,3)
        cell = metal[r*h//2:(r+1)*h//2,c*w//3:(c+1)*w//3]
        ys,xs = np.where(nd.binary_opening(cell>.13,iterations=2))
        cell = cell[ys.min():ys.max()+1,xs.min():xs.max()+1]
        x0,x1 = round(c*2048/3),round((c+1)*2048/3)
        sheet[r*1024:(r+1)*1024,x0:x1,1] = gray(cell,x1-x0,1024)
        solid = cell>.13
        # Outline of each fitting as (left..right) top and bottom, for the modelled plate.
        cols = np.linspace(0,cell.shape[1]-1,41).astype(int)
        top = np.array([np.argmax(solid[:,k]) for k in cols]); low = np.array([cell.shape[0]-1-np.argmax(solid[::-1,k]) for k in cols])
        np.save(OUT/f'ink-metal-{i}.npy',np.stack([top,low])/cell.shape[0])
    Image.fromarray((sheet*255).astype('uint8')).save(OUT/'ink-bamboo.png')


if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    face(); prints()
