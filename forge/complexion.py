"""Project a front portrait onto Lian's bind-space UV. All dimensions are pixels."""
import numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter
from scipy.interpolate import PchipInterpolator
from PIL import Image
from shape import smooth
from orbital import bounds


def albedo(rgb,anchors):
    h,w=rgb.shape[:2]
    # From chin to hairline: x of midline, y, apparent width of 1 cm.
    rows=np.asarray(anchors,dtype=float)
    if rows.shape!=(8,3) or not np.isfinite(rows).all():
        raise ValueError('Expected eight finite [center, row, pixels/cm] triples')
    cx,cy,scale=rows.T
    if min(scale)<=0 or not (np.diff(cy)<0).all() or min(cy)<0 or max(cy)>=h:
        raise ValueError('Landmarks must run up the face from chin to hairline')
    if min(cx)<0 or max(cx)>=w:
        raise ValueError('Landmark outside image')
    y,x=np.mgrid[0:1024,0:768]
    x=(x+.5)/768*18-9
    y=(y+.5)/1024*23+150
    heights=[149.8,153.62,155.69,156.38,159.0,159.54,161.26,165.25]
    table=PchipInterpolator(heights,rows)(np.clip(y[:,0],149.8,165.25))
    mid,row,px=[col[:,None] for col in table.T]
    def sample(offset):
        return np.stack([map_coordinates(channel,[np.broadcast_to(row,x.shape),mid+offset*px],
                         order=3,mode='nearest') for channel in rgb.transpose(2,0,1)],axis=-1)
    raw=sample(x)
    mirrored=sample(-x)
    # Remove low-frequency directional lighting while retaining small pigment differences.
    avg=gaussian_filter(raw,(18,18,0))
    sym=.5*(avg+avg[:,::-1])
    color=raw*np.clip((sym+.074)/(avg+.074),.77,1.3)
    color=.88*color+.12*mirrored
    # Remove the baked shadow at the silhouette and the hot spot on the nose.
    skin=np.array([.831,.663,.565])
    blurred=gaussian_filter(color,(42,42,0))
    correction=np.clip(skin/(blurred+.002),.86,1.34)
    color=color*(.4+.6*correction)*1.085+.018
    a=abs(x)
    # Exclude lids, sclera, brows, the hairline, and the edge of the jaw.
    limit=np.interp(y,[150,151,153,155,157,158.8,159.8,161,163,165.3],
                     [0,2.28,3.89,4.93,5.79,5.58,5.14,3.88,3.39,2.63])
    alpha=smooth((limit-a)/1.65)*smooth((y-150.23)/1.98)*smooth((165.24-y)/1.34)
    bottom,top=bounds(x)
    opening=smooth((a-1.14)/.41)*smooth((5.23-a)/.46)
    alpha*=1-.43*smooth((a-1.5)/1.36)*smooth((157.7-y)/1.7)
    alpha*=1-.32*smooth((a-1.6)/1.28)*smooth((y-159.2)/1.67)
    alpha*=1-opening*smooth((y-bottom+.26)/.24)*smooth((top+.31-y)/.24)
    alpha*=1-smooth((a-1.02)/.44)*smooth((y-160.53)/.53)*smooth((162.37-y)/.81)
    alpha*=smooth((mid-abs(x*px))/5)*smooth((w-1-mid-abs(x*px))/5)
    return np.dstack([color,alpha*.92]).clip(0,1)


if __name__=='__main__':
    import argparse,json
    from pathlib import Path
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('portrait',type=Path)
    parser.add_argument('landmarks',type=Path)
    args=parser.parse_args()
    if args.landmarks.stat().st_size>4096:
        parser.error('Oversized landmark file')
    with Image.open(args.portrait,formats=['PNG','JPEG','WEBP']) as source:
        if source.width*source.height>16000000:
            parser.error('Use a portrait under 16 megapixels')
        rgb=np.asarray(source.convert('RGB'),dtype=np.float32)/255.
    rgba=albedo(rgb,json.loads(args.landmarks.read_text(encoding='utf-8-sig')))
    target=Path(__file__).resolve().parent.parent/'logs'/'complexion.png'
    target.parent.mkdir(exist_ok=True)
    Image.fromarray(np.rint(rgba*255).astype(np.uint8)).save(target)
    print('COMPLEXION_OK',target)
