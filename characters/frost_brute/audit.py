"""Evaluate the actual rigid attachments in bind space using Aster's mesh tests."""
import json
import sys
import numpy as np
from creature import OUT, HERE, ROOT, EYE, NAME, sculpt
sys.path.insert(0,str(ROOT/'props/judge'))
import judge, measure, compare
from glb import Glb
from sheet import Sheet


def placed(glb):
    nodes=glb.doc['nodes']
    pos={}
    for i,node in enumerate(nodes):
        pos[i]=pos.get(i,0)+np.array(node.get('translation',[0,0,0]))
        for child in node.get('children',[]):
            pos[child]=pos[i]
    pieces=glb.pieces()
    for i,node in enumerate(nodes):
        if 'mesh' in node:
            x,y,z=pos[i]
            pieces[node['mesh']]['v']+=[x,-z,y]
    return pieces


def fit_frame(pieces):
    # judge.measure.plane covers only 1.35 m. Preserve aspect and all three views.
    scale=1.29/max(p['v'][:,2].max() for p in pieces)
    return [dict(p,v=p['v']*scale) for p in pieces],scale


def audit():
    path=OUT/'game'/f'{NAME}.glb'
    glb=Glb(path)
    bind=placed(glb)
    # Broad gauntlet surfaces must interpolate light across each triangle.
    curved={}
    for i in (8,9):
        part=bind[i]
        vertices=part['v'][part['f']]
        a,b,c=vertices.transpose(1,0,2)
        area=np.linalg.norm(np.cross(b-a,c-a),axis=1)
        variation=np.ptp(part['n'][part['f']],axis=1)
        mask=np.linalg.norm(variation,axis=1)>.001
        curved[i]=round(float(area[mask].sum()/area.sum()),4)
        assert curved[i]>.70, (i,curved[i])
    pieces,scale=fit_frame(bind)
    sheet=Sheet(HERE)
    sheet.scale/=scale
    palette=dict(stone=np.array([61,65,77])/255,shade=np.array([169,182,198])/255,ice=np.array([230,235,240])/255,glow=np.array([201,168,255])/255)
    images=judge.pictures(glb)
    skin=[measure.shells(p) for p in bind]
    planned=[len(v) for v in sculpt().values()]
    eye=np.array([EYE[0],-EYE[2],EYE[1]])
    head=bind[0]
    rgb=images[0][(head['uv'][:,1]*images[0].shape[0]).astype(int),(head['uv'][:,0]*images[0].shape[1]).astype(int)]
    points=head['v'][(rgb[:,0]>.93)&(head['v'][:,0]>0)]
    gap=np.linalg.norm((points.min(0)+points.max(0))/2-eye)/.096
    facts=dict(outline={v:round(measure.outline(pieces,sheet,v)[0],4) for v in sheet.views},
        palette={v:measure.palette(pieces,images,sheet,v,palette) for v in sheet.views},
        sheet=sheet.consistency(),skin=skin[0],parts=planned[0]-1,eye_gap=float(gap),
        landmarks={},tips=dict(lost=[],buried=[],designed=0),thickness={},drawn_yaw={},
        budget=measure.budget(glb),shells=skin,interpolated_area=curved)
    cards=judge.faults(facts,sheet)
    other=Glb(compare.newest('ink_stone_giant')).pieces()
    similarity=compare.alike(pieces,fit_frame(other)[0])
    report=dict(character=NAME,facts=facts,cards=cards,verdict=judge.verdict(cards),
        overlap=similarity,mode='Mesh-mode bind space, normalized to Aster frame. No SDF thickness, fur, or positive yaw views.')
    (OUT/'report.json').write_text(json.dumps(report,indent=2))
    print(report['verdict'],facts['outline'],facts['budget'],similarity)
    for c in cards:
        print(c['severity'],c['id'],c['seen'])
    assert min(similarity.values())<compare.ALIKE
    assert facts['budget']['triangles']<=26000 and glb.bytes<=4000000
    for n,s in zip(planned,skin,strict=True):
        assert s==dict(pieces=n,open_edges=0,folded=0), (n,s)
    assert report['verdict']['passed']


if __name__=='__main__':
    audit()
