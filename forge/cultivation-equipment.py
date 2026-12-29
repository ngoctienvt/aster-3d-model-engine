"""Run with the characters output directory and a QA scratch directory."""
from pathlib import Path
from collections import Counter
import sys, json, struct
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'props'))
from check import mesh_health, uv_health

out, work = map(Path,sys.argv[1:])
out.mkdir(exist_ok=True,parents=True)
work.mkdir(exist_ok=True,parents=True)
wood, ink, gold, linen, jade, iron, straw, blue, leaf, red = 'a26a43 263334 c9a35c f5edd6 288477 40605d d4bd8b 72ada4 78965c b9433d'.split()
parts = {}
report = {}

def item(name):
    global faces
    faces = parts[name] = []

def loft(color, rings):
    count = len(rings[0])
    for lower,upper in zip(rings,rings[1:]):
        for idx in range(count):
            faces.extend([(color,lower[idx-1],upper[idx-1],upper[idx]),(color,upper[idx],lower[idx],lower[idx-1])])
    for idx in range(2,count):
        faces.extend([(color,rings[0][0],rings[0][idx-1],rings[0][idx]),(color,rings[-1][0],rings[-1][idx],rings[-1][idx-1])])

def rod(color,start,end,radius,tip=None,sides=8,flat=1):
    axis=np.subtract(end,start); axis=axis/np.linalg.norm(axis)
    right=np.cross(axis,[0,0,1] if abs(axis[2])<.95 else [1,0,0]); right/=np.linalg.norm(right)
    depth=np.cross(right,axis)
    circle=[right*np.cos(angle)+depth*flat*np.sin(angle) for angle in np.arange(sides)*2*np.pi/sides]
    loft(color,[[center+size*point for point in circle] for center,size in [(start,radius),(end+axis*.00035,tip or radius)]])

def pole(color,low,high,radius,tip=None,sides=8,flat=1):
    rod(color,(0,low,0),(0,high,0),radius,tip,sides,flat)

def box(color,center,size):
    loft(color,[[center+np.multiply(size,[side,height,depth])*.5 for side,depth in [(-1,-1),(1,-1),(1,1),(-1,1)]] for height in [-1,1]])

def sweep(color,points,width,flat=1):
    for start,end in zip(points,points[1:]): rod(color,start,end,width,sides=6,flat=flat)

def export(group,limit):
    binary=bytearray(); views=[]; access=[]; nodes=[]; meshes=[]
    def field(data,kind):
        array=np.asarray(data,'<f4'); views.append(dict(buffer=0,byteOffset=len(binary),byteLength=array.nbytes));binary.extend(array.tobytes())
        access.append(dict(bufferView=len(views)-1,componentType=5126,count=len(array),type=kind,min=array.min(0).tolist(),max=array.max(0).tolist()))
        return len(access)-1
    for name,triangles in parts.items():
        points=np.array([face[1:] for face in triangles],dtype=np.float32); count=len(points)
        edges=Counter(tuple(sorted((tuple(start),tuple(end)))) for tri in points for start,end in zip(tri,np.roll(tri,1,0)))
        health,areas=mesh_health(points.reshape(-1,3),np.arange(count*3).reshape(-1,3))
        width=int(np.ceil(np.sqrt(count)))
        uv=(np.array([[idx%width,idx//width] for idx in range(count)])[:,None,:]+[[.06,.06],[.94,.06],[.06,.94]])/width
        health.update(uv_health(uv,areas,1024));health['open_edges']=sum(value!=2 for value in edges.values())
        issues=[key for key in ['zero_area','open_edges','uv_overlap_px'] if health[key]]
        if count>limit: issues.append('budget')
        report[name]=dict(triangles=count,issues=issues,**health)
        normals=np.cross(points[:,1]-points[:,0],points[:,2]-points[:,0]); normals/=np.linalg.norm(normals,axis=1)[:,None]
        rgb=np.array([list(bytes.fromhex(face[0])) for face in triangles])/255
        colors=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
        if group=='wear':
            (work/(name+'.json')).write_text(json.dumps([points.reshape(-1,3).tolist(),normals.repeat(3,0).tolist(),colors.repeat(3,0).tolist(),uv.reshape(-1,2).tolist()]))
            continue
        attrs=dict(POSITION=field(points.reshape(-1,3),'VEC3'),NORMAL=field(normals.repeat(3,0),'VEC3'),COLOR_0=field(colors.repeat(3,0),'VEC3'),TEXCOORD_0=field(uv.reshape(-1,2),'VEC2'))
        nodes.append(dict(name=name,mesh=len(meshes)));meshes.append(dict(name=name,primitives=[dict(attributes=attrs,material=0)]))
    parts.clear()
    if group=='wear': return
    doc=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=meshes,materials=[dict(name='mineral',pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.86))],buffers=[dict(byteLength=len(binary))],bufferViews=views,accessors=access)
    text=json.dumps(doc,separators=(',',':')).encode();text+=b' '*(-len(text)%4)
    (out/(group+'.glb')).write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(text)+len(binary),len(text),0x4e4f534a)+text+struct.pack('<I4s',len(binary),b'BIN\x00')+binary)

for name in ['axe','pickaxe','hammer','hoe','sickle','bucket','ladle','pestle']:
    item(name)
    if name=='bucket':
        pole(wood,-.45,-.16,.14,.18,12);pole(ink,-.42,-.39,.15,.154,12);pole(iron,-.19,-.155,.183,.187,12);pole(blue,-.155,-.15,.157,sides=12)
        sweep(ink,[(-.18,-.18,0),(-.14,-.03,0),(-.07,0,0),(.07,0,0),(.14,-.03,0),(.18,-.18,0)],.014);continue
    pole(wood,-.21,.47,.022,.026);pole(ink,-.11,.09,.026);pole(gold,.36,.395,.031)
    for height in [-.102,.066,.317]:
        pole(straw,height,height+.018,.028,sides=6)
    if name=='axe':
        rod(iron,(-.08,.44,0),(.16,.44,0),.055,.132,8,.36);rod(blue,(.16,.44,0),(.205,.44,0),.132,.14,8,.34)
    if name=='hammer':
        box(iron,(0,.45,0),(.32,.145,.135));box(gold,(0,.45,0),(.068,.152,.14))
        for side in [-1,1]: box(ink,(side*.153,.45,0),(.036,.155,.15))
    if name=='pickaxe':
        for side in [-1,1]: rod(iron,(0,.45,0),(side*.168,.425,0),.051,.035);rod(blue,(side*.168,.425,0),(side*.295,.346,0),.035,.004)
    if name=='hoe':
        rod(iron,(-.04,.45,0),(.14,.42,0),.038);box(iron,(.15,.345,0),(.044,.18,.175));box(blue,(.15,.25,0),(.038,.031,.19))
    if name=='sickle':
        arc=[(0,.43,0),(.11,.49,0),(.23,.45,0),(.29,.36,0),(.28,.26,0),(.19,.17,0)]
        rings=[]
        for index,center in enumerate(arc):
            tangent=np.subtract(arc[min(index+1,len(arc)-1)],arc[max(index-1,0)])
            normal=np.cross(tangent,[0,0,1]);normal/=np.linalg.norm(normal)
            width=[.033,.049,.053,.046,.032,.002][index]
            rings.append([center+normal*offset+[0,0,depth] for offset,depth in [(width,0),(0,.014),(-width,0),(0,-.014)]])
        loft(blue,rings)
    if name=='ladle':
        rod(wood,(0,.54,-.07),(0,.54,.025),.047,.112,12);rod(straw,(0,.54,.025),(0,.54,.032),.1,sides=12)
    if name=='pestle': pole(straw,.29,.51,.035,.084);pole(iron,.51,.56,.084,.064)
export('hand_tools',500)
for name in ['wood_sword','steel_sword','bell','bow','arrow','spear']:
    item(name)
    if name not in ['arrow','bell']:
        for height in [-.115,-.071,-.027,.017,.061]:
            pole(straw,height,height+.015,.033,sides=6)
    if 'sword' in name:
        pole(ink,-.16,.115,.027);pole(gold,-.18,-.145,.036);box(iron,(0,.12,0),(.24,.037,.058));pole(gold,.125,.17,.052,flat=.6)
        if name=='steel_sword':
            pole(blue,.166,.92,.064,.041,4,.31);pole(linen,.92,1.08,.041,.002,4,.31)
            box(gold,(0,.123,0),(.34,.021,.065))
        else:
            pole(wood,.166,.732,.056,.055,8,.46);pole(straw,.732,.783,.055,.032,8,.46)
        rod(red,(0,-.17,0),(.081,-.31,0),.01,.021)
    if name=='bell':
        pole(ink,-.16,.06,.022);pole(gold,-.46,-.36,.194,.143,12);pole(gold,-.36,-.165,.143,.097,12);pole(iron,-.44,-.411,.191,.18,12);pole(red,-.515,-.46,.039,.045);pole(jade,-.23,-.2,.119,.113,12)
    if name=='bow':
        for side in [-1,1]:
            sweep(wood,[(0,.065*side,0),(0,.15*side,0),(-.085,.41*side,0),(-.22,.63*side,0),(-.2,.72*side,0)],.026);rod(gold,(-.2,.72*side,0),(-.21,.68*side,0),.03)
        rod(linen,(-.2,-.72,0),(-.2,.72,0),.006,sides=5)
        pole(ink,-.138,.138,.031)
    if name in ['arrow','spear']:
        arrow=name=='arrow';end=.48 if arrow else 1.04;pole(wood,-.27 if arrow else -.64,end,.011 if arrow else .023);pole(gold,end-.06,end,.016 if arrow else .033);pole(blue,end,end+(.106 if arrow else .23),.034 if arrow else .064,.002,4,.48)
        if arrow: box(red,(0,-.19,0),(.071,.13,.008))
        else: rod(red,(0,.99,0),(.115,.79,0),.023,.047,7,.45)
export('hand_weapons',800)

for name in ['wood','stone','water','grain','herb','ore','crystal','ingot','crate']:
    item(name)
    if name=='wood':
        for pos,height in [(-.085,-.06),(.085,-.06),(0,.085)]:
            rod(wood,(-.39,height,pos),(.39,height,pos),.083);rod(straw,(.39,height,pos),(.396,height,pos),.069)
        for side in [-.21,.21]: rod(ink,(side,0,0),(side+.038,0,0),.175,sides=10)
    if name=='stone':
        pole(iron,-.117,.032,.154,.205,7);pole(blue,.032,.106,.205,.118,7)
    if name=='ore':
        pole(ink,-.129,.024,.181,.235,7);pole(iron,.024,.141,.235,.123,7)
        for offset in [-.112,.031,.127]:
            rod(gold,(offset,.034,.083),(offset,.153-abs(offset)*.37,.147),.069,.047,5)
    if name=='crystal':
        for side in [-1,0,1]:
            point=(side*.115,.36-abs(side)*.152,.042*side);base=(side*.083,-.119,0)
            rod(jade,base,point,.089,.071,5)
            rod(linen,point,(side*.154,point[1]+.13,point[2]),.071,.005,5)
    if name=='water':
        pole(blue,-.19,.083,.116,.181,12);pole(jade,.083,.17,.181,.078,12);pole(iron,.17,.23,.077,.079);pole(wood,.23,.265,.05);pole(straw,-.046,.003,.157,.169,12)
    if name=='grain':
        pole(straw,-.19,.035,.15,.204,10);pole(straw,.035,.191,.204,.073,10);pole(wood,.18,.222,.089);pole(linen,.222,.292,.063,.115,10);box(red,(0,.003,.189),(.116,.12,.021))
    if name=='herb':
        for idx in range(7):
            angle=idx*2*np.pi/7;point=np.array([np.cos(angle)*.152,.21+.062*(idx%2),np.sin(angle)*.149]);rod(leaf if idx%2 else jade,-point*.47,point,.012,.062,5,.55);rod(leaf,point,point*1.45,.062,.002,5,.55)
        pole(straw,-.052,.031,.084,.082)
    if name=='ingot':
        loft(blue,[[[side*length,height,depth*width] for side,depth in [(-1,-1),(1,-1),(1,1),(-1,1)]] for height,length,width in [(-.091,.242,.115),(.065,.191,.085),(.084,.172,.067)]])
        box(linen,(0,.085,0),(.31,.003,.097))
    if name=='ingot':
        rod(gold,(0,.084,0),(0,.097,0),.045,.039,4)
    if name=='crate':
        for side in [-1,1]:
            for height in [-.09,.09]:
                box(ink,(side*.222,height,0),(.008,.011,.363))
        box(wood,(0,0,0),(.44,.38,.39))
        for side in [-1,1]:
            for height in [-.16,.16]: box(straw,(0,height,side*.2),(.48,.045,.04))
            box(iron,(side*.15,0,0),(.047,.4,.412));rod(straw,(-.194,-.154,side*.212),(.194,.154,side*.212),.029,sides=4)
export('carry_goods',500)
for name in ['wear_warm_coat','wear_armor']:
    item(name)
    def band(color,*profile):
        loft(color,[[[np.cos(angle)*wide,height,np.sin(angle)*deep+.012] for angle in np.arange(16)*np.pi/8] for height,wide,deep in profile])
    coat=name.endswith('coat')
    band(wood if coat else iron,(.694 if coat else .921,.294,.284),(1.096,.239,.229),(1.32,.267,.235),(1.394,.255,.194),(1.446,.092,.089))
    band(ink,(1.02,.262,.257),(1.112,.25,.237))
    band(straw if coat else gold,(.69 if coat else .92,.299,.288),(.74 if coat else .96,.292,.279))
    for side in [-1,1]:
        for height in [1.129,1.196,1.263]:
            rod(straw if coat else gold,(side*.089,height,.178),(side*.089,height,.201),.017,.014,6)
    if coat:
        band(linen,(1.338,.273,.232),(1.407,.232,.189),(1.452,.133,.119))
        for side in [-1,1]:rod(straw,(side*.201,1.375,.158),(side*.034,1.23,.264),.051,.037)
    else:
        for idx in range(3):
            height=1.118+idx*.069
            band(ink,(height,.249+idx*.011,.244+idx*.006),(height+.049,.242+idx*.011,.239+idx*.006))
        for side in [-1,1]:
            rod(iron,(side*.174,1.414,0),(side*.293,1.317,0),.087,.105,8,1.19)
            rod(gold,(side*.28,1.329,0),(side*.298,1.313,0),.109,.11,8,1.2)
    for side in [-1,1]:
        rod(jade,(side*.13,1.398,.188),(side*.027,1.088,.28),.043,.038,4,.48)
        rod(jade,(side*.085,1.446,.058),(side*.236,1.401,.055),.046,.041,6,1.32)
    rod(gold,(0,1.24,.268),(0,1.24,.291),.056,.049,4)
    rod(ink,(0,1.24,.291),(0,1.24,.298),.031,sides=4)
export('wear',1500)
(work/'report.json').write_text(json.dumps(report,indent=2))
print({name:(row['triangles'],row['issues']) for name,row in report.items()})


