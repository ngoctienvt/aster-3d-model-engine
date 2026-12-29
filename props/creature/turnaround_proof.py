from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json
import sys
work,game,out=map(Path,sys.argv[1:4]);out.mkdir(exist_ok=True,parents=True)
canvas=Image.new('RGB',(1536,500*len(sys.argv[4:])+180),'#12252e');draw=ImageDraw.Draw(canvas);font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',20);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',16)
def put(image,left,top,width,height):
    image=image.convert('RGB');image.thumbnail((width,height),Image.Resampling.LANCZOS);canvas.paste(image,(left+(width-image.width)//2,top+(height-image.height)//2))
def shot(name):return Image.open(work/(name+'.png'))
for index,name in enumerate(sys.argv[4:]):
    top=index*500;folder=work/name;report=json.loads((work/(name+'_lod_near')/'report.json').read_text());info=json.loads((folder/'sheet.json').read_text());left,right=info['views'][1]['span'];ref=Image.open(folder/'design.jpg');draw.text((15,top+7),name+'    /    225 deg                                      CONCEPT                                  45 deg  /  32 tiles                              F6  /  MAIN',font=font,fill='#f5e6c4')
    put(shot(name+'225'),12,top+38,318,318);put(ref.crop((*info['views'][0]['span'][:1],0,info['views'][0]['span'][1],ref.height)) if info['body']=='fan' else ref.crop((left,0,right,ref.height)),338,top+38,316,318);put(shot(name+'zoom32').crop((142,153,626,637)),662,top+38,316,316);put(Image.open(game/('turnaround_'+name+'.png')).crop(((925,433,1215,603) if name.startswith('Mini') else (789,415,1131,615) if info.get('companion') else (380,80,1540,760))),986,top+38,540,316)
    for offset,angle in enumerate([135,225,315,45]):
        put(shot(name+str(angle)),12+offset*135,top+363,128,128);draw.text((15+offset*135,top+364),str(angle)+' deg',font=small,fill='#142636')
    put(ref,558,top+362,412,130);draw.text((990,top+384),'IoU   F  %.3f    S  %.3f    B  %.3f'%(report['front'],report['side'],report['back']),font=font,fill='white');draw.text((990,top+405),'Godot 4.8    /    near    /    review pending',font=small,fill='#add7ce')
    for frame in range(7):put(shot(name+'act'+str(frame)),988+frame*77,top+425,72,72)
for index,house in enumerate(['ct_well','ct_stove','ct_store']):
    put(shot(house+'45'),510+index*175,500*len(sys.argv[4:])+10,160,160)
canvas.save(out/'sheet.png')
