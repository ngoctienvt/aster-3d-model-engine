import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

forms = {
    'Puppet': ('acs_puppet', [129,230], [(81,110),(80,23),(62,123),(70,81),(73,65),(54,50)]),
    'JYLongpuNight': ('MiniLong',[86,311],[(57,85),(43,67)]),
    'JYLongpuDay': ('acs_boss_long',[65,340],[(38,97),(42,107)]),
    'JYZhuLongENian': ('acs_boss_zhulong',[78,322],[(43,76),(39,57)]),
    'JYZhuLongShanNian': ('MiniLong',[86,311],[(43,67),(57,85)]),
    'YGPanda': ('Panda',[105,286],[(58,31),(39,81)]),
    'YGRabbit': ('Rabbit',[110,275],[(67,77),(58,89)]),
    'YGChicken': ('Chicken',[120,285],[(60,99),(58,59)]),
    'YGWolf': ('beast_wolf',[95,301],[(41,47),(54,64)]),
    'YGSnake': ('Snake',[130,265],[(49,115),(66,68)]),
    'YGBoar': ('Boar',[105,293],[(60,64),(50,27)]),
    'YGBear': ('Bear',[106,294],[(51,22),(61,39)]),
    'YGTurtle': ('Turtle',[112,281],[(58,46),(55,79)]),
    'YGFrog': ('Frog',[128,264],[(57,28),(62,77)]),
    'YGCat': ('Cat',[116,283],[(66,42),(75,65)]),
    'YGCattle': ('Cattle',[98,299],[(38,62),(52,76)]),
    'YGTiger': ('Tiger',[77,311],[(39,25),(40,64)]),
    'YGTiger-white': ('Tiger',[77,311],[(40,64),(38,25)])}


def extract(source, output, cuts, points):
    image = Image.open(source).convert('RGB')
    pixels = np.asarray(image)
    scale = max(image.width/398, image.height/188)
    bounds = [0, *[round(value*scale) for value in cuts], image.width]
    views = []
    for name,left,right in zip(['front','side','back'],bounds,bounds[1:]):
        ink = pixels[:,left:right].min(axis=2)<203
        labels,_ = ndimage.label(ndimage.binary_dilation(ink,iterations=3))
        rows,cols = np.where((labels==np.bincount(labels.ravel())[1:].argmax()+1)&ink)
        box = [int(cols.min()+left),int(rows.min()),int(cols.max()+left+1),int(rows.max()+1)]
        views.append(dict(name=name,source_box=box,width=box[2]-box[0],height=box[3]-box[1]))
    floor = max(view['height'] for view in views)+5
    canvas = Image.new('RGB',(sum(view['width']+10 for view in views),floor+5),'white')
    offset = 5
    for view in views:
        canvas.paste(image.crop(view['source_box']),(offset,floor-view['height']))
        view.update(span=[offset,offset+view['width']],centre=offset+view['width']//2)
        offset += view['width']+10
    samples = {role:[round(col*scale),round(row*scale)] for role,(col,row) in zip(['coat','bib','cloth','sash','wood','dark'],points)}
    palette = {role:'%02x%02x%02x'%tuple(np.median(pixels[row-3:row+4,col-3:col+4],axis=(0,1)).astype(int)) for role,(col,row) in samples.items()}
    output.mkdir(parents=True,exist_ok=True)
    canvas.save(output/'design.jpg',quality=97,subsampling=0)
    data = dict(source=source.name,source_size=image.size,image='design.jpg',views=views,floor=floor,samples=samples,palette=palette)
    (output/'sheet.json').write_text(json.dumps(data,indent=2))
    return data


if __name__=='__main__':
    concepts,characters = map(Path,sys.argv[1:])
    for key,(name,cuts,points) in forms.items():
        folder = 'acs_puppet' if key=='Puppet' else ('acs_yaoguai/' if key.startswith('YG') else 'acs_dragon_servants/')+key
        data = extract(concepts/(name+'.png'),characters/folder,cuts,points)
        print(key,data['palette'],[view['width'] for view in data['views']])
