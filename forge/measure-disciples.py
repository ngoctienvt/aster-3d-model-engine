import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'props'))
from judge.sheet import Sheet

def measure(source, folder, cuts, samples):
    image = Image.open(source).convert('RGB')
    rgb = np.asarray(image,dtype=float)
    ink = np.min(rgb,axis=2)<208
    boxes = []
    for left,right in zip(cuts,cuts[1:]):
        labels,count = ndimage.label(ndimage.binary_closing(ink[:,left:right],iterations=3))
        component = np.bincount(labels.ravel())[1:].argmax()+1
        rows,cols = np.where(labels==component)
        boxes.append([int(cols.min()+left)-6,int(rows.min())-6,int(cols.max()+left)+7,int(rows.max())+7])
    floor = max(box[3]-box[1] for box in boxes)-7
    canvas = Image.new('RGB',(sum(box[2]-box[0] for box in boxes),floor+8),'white')
    views = []
    offset = 0
    for name,box in zip(['front','side','back'],boxes):
        crop = image.crop(box)
        canvas.paste(crop,(offset,floor+7-crop.height))
        views.append(dict(name=name,span=[offset,offset+crop.width],centre=offset+crop.width//2,source_box=box))
        offset += crop.width
    folder.mkdir(parents=True,exist_ok=True)
    canvas.save(folder/'design.jpg',quality=98,subsampling=0)
    palette = {}
    for key,(col,row) in samples.items():
        shade=np.median(rgb[row-4:row+5,col-4:col+5],axis=(0,1))
        palette[key]='%02x%02x%02x'%tuple(shade.astype(int))
    data=dict(image='design.jpg',source_size=image.size,views=views,floor=floor,pixels_per_metre=(floor-6)/1.73,palette=palette,samples=samples)
    path=folder/'sheet.json'
    path.write_text(json.dumps(data,indent=2))
    sheet=Sheet(folder)
    for view in views:
        left,right=view['span']
        widths=[]
        for fraction in [.105,.215,.52,.68]:
            row=round(6+(floor-6)*fraction)
            line=np.flatnonzero(sheet.ink[row,left:right])
            widths.append(round(float(np.ptp(line)/data['pixels_per_metre']),4))
        view['widths']=widths
    path.write_text(json.dumps(data,indent=2))
    print(source.name,views,palette)

def measure_trades(concepts, work):
    charts = {
        'carpenter': ([0,575,942,1536], [(304,61),(300,106),(170,280),(234,569),(266,412),(238,804),(361,209),(316,731)]),
        'healer': ([0,571,936,1536], [(322,76),(322,140),(332,637),(277,684),(340,373),(313,938),(247,481),(324,408)]),
        'scholar': ([0,554,956,1536], [(308,67),(310,140),(388,700),(249,711),(288,354),(283,981),(395,201),(341,261)]),
        'smith': ([0,632,1145,1774], [(355,29),(357,98),(388,197),(341,554),(320,361),(241,670),(369,283),(334,186)])}
    for role, (cuts, points) in charts.items():
        name = 'disciple_' + role
        samples = dict(zip(['hair','skin','cloth','trim','belt','pants','leather','accent'],points))
        measure(concepts/(name+'.png'),work/name,cuts,samples)

if __name__=='__main__' and '--trades' in sys.argv:
    measure_trades(Path(sys.argv[1]),Path(sys.argv[2]))
elif __name__=='__main__':
    concepts,work=map(Path,sys.argv[1:])
    measure(concepts/'disciple_herbalist.png',work/'disciple_herbalist',[0,675,1090,1774],dict(hair=(385,42),skin=(383,112),cloth=(397,456),trim=(346,665),belt=(366,494),pants=(327,731),basket=(465,359)))
    measure(concepts/'disciple_swordsman.png',work/'disciple_swordsman',[0,550,970,1536],dict(hair=(301,57),skin=(304,125),cloth=(342,484),trim=(297, 279),gold=(404, 711),belt=(254,365),pants=(201,839),ridge=(356,668)))
