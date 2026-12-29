from pathlib import Path
import json, math, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps

work, target = map(Path,sys.argv[1:])
entries = json.loads((work/'qa/entries.json').read_text())[:18]
show = work/'show'
report = json.loads((show/'report.json').read_text())
assert len(report['frames'])==48 and not report['issues']
frames = {(zoom,yaw): Image.open(show/f'{zoom:02}-{yaw:03}.png').convert('RGB') for zoom,yaw in [(12,225),(32,45),(32,135),(32,225),(32,315)]}
canvas = Image.new('RGB',(2340,3080),'#f4f0e6')
draw = ImageDraw.Draw(canvas)
font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22)
heading = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',32)


def label(left,top,text,large=False):
    draw.text((left,top),text,font=heading if large else font,fill='#183d40')


def crop(entry,zoom,yaw,side):
    frame = frames[zoom,yaw]
    angle = math.radians(yaw)
    scale = frame.width/(zoom*1.5)
    horizontal = entry['x']*math.cos(angle)-entry['z']*math.sin(angle)
    depth = entry['x']*math.sin(angle)+entry['z']*math.cos(angle)
    col = round(frame.width/2+horizontal*1.5*scale)
    row = round(frame.height/2+(.62+depth*1.5)*scale/math.sqrt(2))
    return frame.crop((col-side//2,row-side//2,col+side//2,row+side//2))


label(30,14,'S86    /    HÓA HÌNH      •      225°   /   Mẫu gốc   /   45° · 32 ô',True)
for index,entry in enumerate(entries):
    left,top = 30+index%4*574,72+index//4*338
    key = entry['group']
    folder = 'acs_yaoguai/'+key if key.startswith('YG') else str(Path(entry['file']).parent.relative_to('characters'))
    source = work/'qa/assets/cultivation-together/characters'/folder
    metrics = json.loads((source/'sheet.json').read_text())
    design = Image.open(source/'design.jpg')
    start,end = metrics['views'][0]['span']
    ref = design.crop((start,0,end,design.height))
    label(left,top,key+'   /   '+metrics['source'].split('.')[0])
    canvas.paste(Image.open(work/'portraits'/(key+'.png')).resize((284,284),Image.Resampling.LANCZOS),(left,top+32))
    canvas.paste(ImageOps.pad(ref,(160,284),color='white'),(left+287,top+32))
    canvas.paste(crop(entry,32,45,106),(left+451,top+113))
label(1190,1430,'Nguồn đối chiếu',True)
label(1190,1490,'Yêu tộc: hình thú gốc   /   Long bộc: Long, MiniLong, Chúc Long')
label(1190,1530,'Khôi lỗi: bản vẽ ba góc   /   80 xương')
label(30,1770,'45°    /    32 ô    /    ct_well · ct_stove · ct_store',True)
label(1190,1770,'Trong game    /    main · F6    /    45° · 32 ô',True)
canvas.paste(frames[32,45].crop((381,40,1521,850)),(30,1825))
canvas.paste(Image.open(work/'live.png').crop((390,80,1530,890)),(1190,1825))
for index,yaw in enumerate([135,225,315]):
    label(30+index*766,2650,str(yaw)+'°')
    canvas.paste(frames[32,yaw].crop((326,155,1576,805)).resize((748,389),Image.Resampling.LANCZOS),(30+index*766,2684))
target.parent.mkdir(parents=True,exist_ok=True)
canvas.save(target)
canvas.thumbnail((1240,1650))
canvas.save(work/'inspect.jpg',quality=94)
