"""Learn shared visual features with independent softmax heads from actual Godot renders."""
import base64
import json
import os
from pathlib import Path

# Small dense batches are faster with a few workers and leave the desktop responsive.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "3")
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RNG = np.random.default_rng(18452)


def read():
    with (ROOT/'logs/dataset.ndjson').open(encoding='utf-8') as stream:
        meta = json.loads(next(stream))
        labels = meta['slots']
        n = meta['count']
        x = np.empty((n,1620),np.float32)
        y = np.empty((n,len(labels)),np.int32)
        count=0
        for i,line in enumerate(stream):
            row, tag = json.loads(line)
            x[i] = row
            y[i] = [labels[k].index(tag[k]) for k in labels]
            count += 1
    if count!=n or n<1000 or not np.isfinite(x).all():
        raise ValueError('Missing or invalid labelled frames from dataset.gd')
    return x,y,labels


def layers(sizes):
    params = []
    for a,b in zip(sizes,sizes[1:]):
        params.extend([RNG.normal(0.,np.sqrt(2./a),(a,b)).astype('f'),np.zeros(b,'f')])
    return params


def forward(x,weights,training=False):
    values = [x]
    masks = []
    for i in range(0,len(weights),2):
        a = values[-1]@weights[i]+weights[i+1]
        if i+2<len(weights):
            dropout = .16 if i==0 else .12
            mask = (a>0.).astype('f')
            if training:
                mask *= (RNG.random(a.shape,dtype='f')>=dropout)/(1.-dropout)
            a *= mask
            masks.append(mask)
        values.append(a)
    return values,masks


def scores(logits,y,groups):
    selected = np.stack([np.argmax(logits[:,sl],axis=1) for sl in groups],axis=1)
    correct = selected==y
    return correct.mean(0),float(correct.all(1).mean())


def optimize(x,y,groups,split,stop):
    weights = layers([x.shape[1],224,176,groups[-1].stop])
    m = [np.zeros_like(p) for p in weights]
    v = [np.zeros_like(p) for p in weights]
    step,chosen,best=0,0,-1.
    saved=None
    for epoch in range(62):
        permutation=RNG.permutation(split)
        rate=.00019+.0016*(1.+np.cos(np.pi*epoch/62.))*.5
        for i in range(0,split,128):
            batch=permutation[i:i+128]
            step+=1
            values,masks = forward(x[batch],weights,True)
            grad=values[-1]
            for target,sl in enumerate(groups):
                probs=grad[:,sl]
                probs -= probs.max(axis=1,keepdims=True)
                np.exp(probs,out=probs)
                probs /= probs.sum(axis=1,keepdims=True)
                probs[np.arange(len(batch)),y[batch,target]] -= 1.
            grad /= len(batch)
            for layer in range(len(weights)//2-1,-1,-1):
                idx=layer*2
                g=values[layer].T@grad
                b=grad.sum(0)
                if layer>0:
                    grad=(grad@weights[idx].T)*masks[layer-1]
                for j,d in [(idx,g),(idx+1,b)]:
                    m[j] *= .9
                    m[j] += .1*d
                    v[j] *= .999
                    v[j] += .001*d*d
                    weights[j] *= 1.-rate*.009
                    weights[j] -= rate*np.sqrt(1.-.999**step)/(1.-.9**step)*m[j]/(np.sqrt(v[j])+1.e-8)
        logits=forward(x[split:stop],weights)[0][-1]
        rates,exact=scores(logits,y[split:stop],groups)
        if epoch%5==0:
            print(f'epoch={epoch+1} validation mean={rates.mean():.4f} all={exact:.4f}',flush=True)
        if rates.mean()>best:
            best=float(rates.mean())
            chosen=epoch+1
            saved=[p.copy() for p in weights]
    return chosen,saved


def encode(a):
    return base64.b64encode(np.ascontiguousarray(a,dtype='<f4')).decode('ascii')


def train():
    x,y,labels = read()
    edges=np.cumsum([0]+[len(items) for items in labels.values()])
    groups=[slice(a,b) for a,b in zip(edges,edges[1:])]
    train_end,validation_end=int(.75*len(x)),int(.85*len(x))
    mean=x[:train_end].mean(0)
    scale=np.maximum(x[:train_end].std(0),.085)
    x=(x-mean)/scale
    epoch,weights=optimize(x,y,groups,train_end,validation_end)
    # Fold the input normalization into the first layer before shipping.
    test=x[validation_end:]
    pred=forward(test,weights)[0][-1]
    weights[0] /= scale[:,None]
    weights[1] -= mean@weights[0]
    check=forward(test*scale+mean,weights)[0][-1]
    np.testing.assert_allclose(check,pred,atol=2.e-4,rtol=2.e-4)
    accuracy,exact=scores(check,y[validation_end:],groups)
    report={'training':train_end,'validation':validation_end-train_end,
            'test':len(test),'epoch':epoch,'source':'synthetic Godot renders only',
            'accuracy':dict(zip(labels,accuracy.round(4).tolist())),
            'mean':round(float(accuracy.mean()),4),'exact':round(exact,4)}
    print(json.dumps(report,indent=2))
    (ROOT/'logs/metrics.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    model={'version':2,'input':x.shape[1],'labels':labels,'layers':[]}
    for w,b in zip(weights[::2],weights[1::2]):
        model['layers'].append({'bias':encode(b),'weights':encode(w.T)})
    (ROOT/'godot/agent/classifier.json').write_text(json.dumps(model,separators=(',',':'))+'\n',encoding='utf-8')


if __name__=='__main__':
    train()
