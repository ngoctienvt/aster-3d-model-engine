import sys,time,numpy as np,tiger
fit=__import__("fit-points-probe")
from multiprocessing import Pool
tiger.tube,tiger.ball=fit.T0,fit.B0
NAMES=['torso','front_leg','hind_leg','tail','ruff','upper','ears','cheeks','mane','jaw']
MID={'torso','tail','ruff','upper','mane','jaw'}
ORIG={n:getattr(tiger,n) for n in NAMES}
_,P=fit.grid(.03); C={}
for n in NAMES:
    q=P[ORIG[n](P)<.0]; C[n]=((q.min(0)+q.max(0))/2).astype(np.float32); 
    if n in MID: C[n][0]=0
FREE=[(i,k) for i,n in enumerate(NAMES) for k in range(6) if not(k==0 and n in MID)]
def install(x):
    full=np.zeros((len(NAMES),6)); 
    for v,(i,k) in zip(x,FREE): full[i,k]=v
    for i,n in enumerate(NAMES):
        def f(P,o=ORIG[n],c=C[n],t=full[i,:3].astype(np.float32),s=np.exp(full[i,3:]*3).astype(np.float32)):
            return o((P-c-t)/s+c)*s.min()
        setattr(tiger,n,f)
def project(x,cell):
    ax,P=fit.grid(cell); install(x); d=tiger.shape(P).reshape([len(a) for a in ax]); return d.min(1),d.min(0)
fit.project=project
def job(a): return fit.job(a)
if __name__=='__main__':
    t0=time.time(); T=fit.target(sys.argv[1]); cell=.018; tg=fit.look(T,cell); n=len(FREE); x=np.zeros(n)
    print('params',n,'before',np.round(fit.iou(x,T)[0],3))
    with Pool(6) as pool:
        lam=.5; r=fit.residual(x,cell,tg); best=r@r
        for it in range(6):
            J=np.stack(pool.map(job,[(x,i,.004,cell,tg) for i in range(n)],chunksize=4),1); J=(J-r[:,None])/.004
            for mu in (.05,.5,3):
                y=x-np.linalg.solve(J.T@J+(lam+mu)*np.eye(n),J.T@r+lam*x); q=fit.residual(y,cell,tg); c=q@q+lam*(y@y)
                if c<best: x,r,best=y,q,c; break
            else: break
            print('round',it+1,'IoU',np.round(fit.iou(x,T)[0],3),'%.0fs'%(time.time()-t0),flush=True)
    np.save('../parts_x.npy',x); fit.picture(fit.iou(x,T)[1],'../parts.png')
    from skimage.measure import marching_cubes; from peek import view; from PIL import Image; from scipy import ndimage
    rows=[]
    for z in (np.zeros(n),x):
        c=.008; ax,P=fit.grid(c); install(z); d=tiger.shape(P).reshape([len(a) for a in ax]); g=np.pad(np.concatenate([d[:0:-1],d],0),1,constant_values=.05)
        v,f,nn,_=marching_cubes(g,0.,spacing=(c,)*3); v=v+[-(len(ax[0])-1)*c-c,fit.LO[1]-c,-c]; print('pieces',ndimage.label(g<0)[1])
        if (nn*(v-v.mean(0))).sum()<0: nn=-nn
        rows.append(np.hstack([view(v.astype(float),f.astype(np.int64),nn.astype(float),np.full((len(v),3),.75),a,b,480,290,np.array([0,.03,.58])) for a,b in ((0,3),(-90,0),(-38,14),(-140,18))]))
    Image.fromarray((np.clip(np.vstack(rows),0,1)*255).astype(np.uint8)).save('../see2.png')
