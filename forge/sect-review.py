"""Pair locally rendered Aster frames with the corresponding source joints."""
import json
import re
import subprocess
from html import escape
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'.build/sect'
poses = json.loads((OUT/'reference.json').read_text())
catalog = json.loads((OUT/'catalog.json').read_text())
log = (ROOT/'logs/sect-render.log').read_text(encoding='utf8')
counts = {k:int(n) for k,n in re.findall(r'SECT_RENDER (\w+) (\d+)',log)}
if poses.keys()!=counts.keys() or 'SECT_RENDER_OK' not in log:
    raise ValueError('Incomplete render')
font = ImageFont.truetype('segoeui.ttf',17)
small = ImageFont.truetype('segoeuib.ttf',14)
navy = '#0b1625'
white = '#e1efff'


def pair(key,i):
    row = catalog[key]
    n = counts[key]
    phase = i/n if n>3 else [.16,row['peak'],.81][i]
    p = np.array(poses[key][round(phase*(len(poses[key])-1))])
    x = p[:,0]*np.cos(.58)+p[:,2]*np.sin(.58)
    y = p[:,1]
    scale = min(142,280/max(np.ptp(x),.1),215/max(np.ptp(y),.1))
    joints = list(zip(160+(x-(x.min()+x.max())/2)*scale,275-(y-y.min())*scale))
    frame = Image.new('RGB',(800,360),navy)
    frame.paste(Image.open(OUT/f'{key}-{i:03}.jpg'),(320,0))
    draw = ImageDraw.Draw(frame)
    draw.line((32,281,288,281),'#3b536d',2)
    draw.text((22,16),'KHỚP THAM CHIẾU',font=small,fill='#9dacbf')
    draw.text((341,16),'ASTER    /    SÓI TUYẾT',font=small,fill=white)
    for chain,color in [([0,1,2,3,4],white),([2,5,6,7],'#55ddcf'),([0,11,12,13],'#55ddcf'),
                        ([2,8,9,10],'#f6bd74'),([0,14,15,16],'#f6bd74')]:
        draw.line([joints[j] for j in chain],color,5)
        for j in chain[1:]:
            a,b = joints[j]
            r = 11 if j==4 else 4
            draw.ellipse((a-r,b-r,a+r,b+r),color)
    draw.text((22,317),row['style']+'    /    '+row['name'],font=font,fill=white)
    draw.text((566,317),f"{row['preview_seconds']:.2f} s      ·      {phase:.0%}",font=font,fill='#55ddcf')
    return frame


def film():
    cmd = ['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','800x360',
           '-r','30','-i','-','-an','-c:v','libx264','-crf','17','-pix_fmt','yuv420p',
           '-movflags','+faststart',str(OUT/'review.mp4')]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as process:
        order = ['Stand','Walk','Attack','Spell']
        for k in sorted((k for k in counts if counts[k]>3),key=lambda k:order.index(catalog[k]['name'].split()[0])):
            for i in range(counts[k]):
                process.stdin.write(pair(k,i).tobytes())
        process.stdin.close()
        if process.wait():
            raise RuntimeError('Encoding failed')


def gallery():
    html = ['''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Aster · Võ phái</title><style>body{background:#0b1625;color:#dfecff;font:16px/1.5 Segoe UI,sans-serif;
margin:3vw}img{width:100%}a{color:#64e3ce}article{margin:2rem 0}video{max-width:100%}
h2{border-bottom:1px solid #345;padding:1rem 0}nav a{display:inline-block;padding:.5rem}</style>
<h1>Aster · Võ phái</h1><p>190 chuyển động · 19 bộ xương · 2 vóc dáng đã đo</p>
<video controls src="review.mp4"></video><p>Khớp tham chiếu được căn giữa theo từng hình. Xanh là bên trái,
cam là bên phải của nhân vật. Tốc độ tay đo so với hông trên mẫu đã chỉnh nhịp.
Đỉnh tốc độ chưa xác nhận thời điểm trúng đòn.</p><nav>''']
    styles = list(dict.fromkeys(r['style'] for r in catalog.values()))
    html.extend(f'<a href="#{s}">{s}</a>' for s in styles)
    html.append('</nav>')
    for style in styles:
        html.append(f'<h2 id="{style}">{style}</h2>')
        for k,r in catalog.items():
            if r['style']!=style or k not in counts:
                continue
            n = counts[k]
            indexes = [0,1,2] if n==3 else [min(n-1,round(n*t)) for t in [.16,r['peak'],.81]]
            strip = Image.new('RGB',(2400,360))
            for j,i in enumerate(indexes):
                strip.paste(pair(k,i),(800*j,0))
            strip.save(OUT/(k+'.jpg'),quality=91)
            html.append(f"""<article><b>{escape(r['name'])}</b> · {k} · {r['weapon'] or 'tay không'}
 · {r['seconds']} → {r['preview_seconds']} s · tay {r['wrist_m_s']} m/s tại {r['peak']:.0%}
 · khoảng cách hai cổ chân trung vị {r['stance_m']} m
 <a href="{k}.jpg"><img loading="lazy" src="{k}.jpg" alt="{k}"></a></article>""")
    (OUT/'index.html').write_text('\n'.join(html),encoding='utf8')


if __name__=='__main__':
    film()
    gallery()
    print('REVIEW_OK',len(counts))
