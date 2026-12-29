from pathlib import Path
from random import Random
from PIL import Image, ImageDraw
import numpy as np


def paint(folder):
    folder.mkdir(parents=True,exist_ok=True)
    (folder/'ground.gdshader').write_bytes(Path(__file__).with_name('ground.gdshader').read_bytes())
    colors = dict(soil='#ACB477',courtyard='#D4BD8B',forest='#78965C',fertile='#856C4A',field='#A88656',path='#C7A976')
    for seed, (name, color) in enumerate(colors.items()):
        rng = Random(44+seed)
        image = Image.new('RGB',(512,512),color)
        brush = ImageDraw.Draw(image,'RGBA')
        def stroke(points, ink, width):
            for east in (-512,0,512):
                for north in (-512,0,512):
                    brush.line([(pos+east,level+north) for pos,level in points],ink,width)
        if name == 'courtyard':
            for row in range(16):
                level = row*32
                for left in range(-32*(row%2),512-32*(row%2),64):
                    stroke([(left,level+30),(left,level+3),(left+4,level),(left+59,level)],(61,57,49,91),2)
                    stroke([(left+3,level+3),(left+40,level+3)],(255,248,219,103),2)
        if name == 'field':
            for pos in range(0,512,32):
                stroke([(pos,0),(pos,512)],(65,42,27,68),7)
                stroke([(pos+6,0),(pos+6,512)],(245,207,141,76),4)
        for mark in range(1800):
            pos, level = rng.randrange(512), rng.randrange(512)
            size = rng.randint(4,23)
            ink = rng.choice([(36,46,38,30),(252,238,200,38)])
            if name in ('forest','soil') and mark%3==0:
                stroke([(pos-4,level-6),(pos,level),(pos+3,level-9)],ink,2)
            else:
                stroke([(pos,level),(pos+size*.6,level-2),(pos+size,level-1)],ink,rng.randint(1,3))
        north,east = np.mgrid[:512,:512]*np.pi/256
        wash = sum(rng.uniform(1.5,4.5)*np.sin(rng.randint(1,5)*east+rng.randint(-4,4)*north+mark) for mark in range(7))
        pixels = np.asarray(image)+wash[:,:,None]
        Image.fromarray(pixels.clip(0,255).astype('uint8')).save(folder/(name+'.png'))


if __name__ == '__main__':
    import sys
    paint(Path(sys.argv[1]))
