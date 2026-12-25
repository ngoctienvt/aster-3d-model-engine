import os, sys, time
os.environ['NUMBA_NUM_THREADS']='2'
import numpy as np
from PIL import Image
from scipy import ndimage
from multiprocessing import Pool
import field, tiger
tiger.JAW_OPEN=0.
T0,B0=tiger.tube,tiger.ball
X=None; REC=None; CUR=[0]
def take(n):
    k=CUR[0]; CUR[0]+=n; return X[k:k+n]
def tube(P,pts,*a,**k):
    p=np.array(pts,float)
    if REC is not None:
        for q in p:
            REC.extend([(0. if abs(q[0])<1e-6 else 1.),1.,1.,1. if q[3]>.006 else 0.])
    else:
        d=take(p.size).reshape(p.shape); p[:,:3]+=d[:,:3]; p[:,3]=np.maximum(p[:,3]*np.exp(d[:,3]*12),.0035)
    return T0(P,[tuple(q) for q in p],*a,**k)
def ball(P,c,r):
    c,r=np.array(c,float),np.array(r,float)
    if REC is not None: REC.extend([0. if abs(c[0])<1e-6 else 1.,1.,1.,1.,1.,1.])
    else:
        d=take(6); c=c+d[:3]; r=r*np.exp(d[3:]*8)
    return B0(P,c,r)
tiger.tube,tiger.ball=tube,ball
LO,HI=np.array([0,-.80,0.]),np.array([.44,.86,1.20])
def grid(cell):
    ax=[np.arange(LO[k],HI[k]+cell/2,cell) for k in range(3)]
    return ax,np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3).astype(np.float32)
def project(x,cell,cache={}):
    global X
    if cell not in cache: cache[cell]=grid(cell)
    ax,P=cache[cell]; X=x; CUR[0]=0
    d=tiger.shape(P).reshape([len(a) for a in ax])
    return d.min(1),d.min(0)          # front (x,z), side (y,z)
def target(path):
    im=np.asarray(Image.open(path).convert('RGB')).astype(float); bg=np.median(im[:20].reshape(-1,3),0)
    fg=ndimage.binary_fill_holes(ndimage.binary_opening(np.abs(im-bg).max(2)>14))
    lab,n=ndimage.label(fg); size=ndimage.sum(fg,lab,range(1,n+1)); fg=np.isin(lab,1+np.argsort(-size)[:3])
    return (ndimage.distance_transform_edt(~fg)-ndimage.distance_transform_edt(fg))/400
def look(T,cell):
    ax,_=grid(cell); f=lambda a,b,sx,u0:ndimage.map_coordinates(T,[608-400*b,u0+sx*400*a],order=1,mode='nearest')
    a,z=np.meshgrid(ax[0],ax[2],indexing='ij'); b,z2=np.meshgrid(ax[1],ax[2],indexing='ij')
    s=f(b,z2,1,690); s[(690+400*b)>985]=.05; s[(690+400*b)<415]=.05
    fr=f(a,z,-1,220); fr[(220-400*a)<60]=.05
    return fr,s,(z>=0)*1.,(z2>.27)*1.   # far legs are drawn staggered in the side view
def clip(d): return np.clip(d,-.015,.05)
def residual(x,cell,tg):
    a,b=project(x,cell); return np.concatenate([((clip(a)-clip(tg[0]))*tg[2]).ravel()*1.6,((clip(b)-clip(tg[1]))*tg[3]).ravel()])
def job(a):
    x,i,h,cell,tg=a; y=x.copy(); y[i]+=h; return residual(y,cell,tg)
def iou(x,T,cell=.006):
    a,b=project(x,cell); t=look(T,cell); r=[]
    for m,q,w in ((a,t[0],t[2]),(b,t[1],t[3])):
        A,B=(m<0)&(w>0),(q<0)&(w>0); r.append((A&B).sum()/(A|B).sum())
    return r,(a,b,t)
def picture(p,name):
    a,b,t=p; out=[]
    for m,q in ((a,t[0]),(b,t[1])):
        A,B=(m<0).T[::-1],(q<0).T[::-1]; o=np.full((*A.shape,3),255,np.uint8); o[A&B]=190; o[B&~A]=(220,60,60); o[A&~B]=(50,90,230); out.append(o)
    Image.fromarray(np.hstack(out)).resize((840,480),0).save(name)
if __name__=='__main__':
    t0=time.time(); T=target(sys.argv[1]); cell=.018
    REC=[]; tiger.shape(np.zeros((1,3),np.float32)); free=np.flatnonzero(REC); n=len(REC); REC=None
    x=np.zeros(n); tg=look(T,cell); r0,p=iou(x,T); picture(p,'../fit_before.png'); print('params',len(free),'IoU front/side before',np.round(r0,3),flush=True)
    s=time.time(); residual(x,cell,tg); s=time.time(); residual(x,cell,tg); print('one try %.3fs'%(time.time()-s),flush=True)
    with Pool(6) as pool:
        lam=.02; r=residual(x,cell,tg); best=(r@r)+lam*(x@x)
        for it in range(5):
            J=np.stack(pool.map(job,[(x,i,.004,cell,tg) for i in free],chunksize=8),1); J=(J-r[:,None])/.004
            H=J.T@J; g=J.T@r+lam*x[free]
            for mu in (.02,.1,.5,2.5):
                y=x.copy(); y[free]-=np.linalg.solve(H+(lam+mu)*np.eye(len(free)),g); q=residual(y,cell,tg); c=q@q+lam*(y@y)
                if c<best: x,r,best=y,q,c; break
            else: break
            print('round',it+1,'loss %.4f'%best,'IoU',np.round(iou(x,T)[0],3),'%.0fs'%(time.time()-t0),flush=True)
            if time.time()-t0>75: break
    r1,p=iou(x,T); picture(p,'../fit_after.png'); np.save('../fit_x.npy',x)
    m=np.abs(x[free]); print('after',np.round(r1,3),'move cm p50/p95/max',np.round(100*np.percentile(m,[50,95,100]),2))
