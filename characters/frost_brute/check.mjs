import {createRequire} from 'node:module'
import {readFileSync,writeFileSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
const require=createRequire(new URL('../../three/package.json',import.meta.url))
const dir=fileURLToPath(new URL('../../props/out/frost_brute/next/game/',import.meta.url))
const bytes=readFileSync(dir+'frost_brute.glb')
const events=JSON.parse(readFileSync(dir+'frost_brute.clips.json'))
const validation=await require('gltf-validator').validateBytes(bytes)
writeFileSync(dir+'validation.json',JSON.stringify(validation,null,2))
assert.equal(validation.issues.numErrors,0)
const bundle=require('esbuild').buildSync({stdin:{contents:
  "import * as T from 'three';import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';Object.assign(window,{T,GLTFLoader})",
  resolveDir:fileURLToPath(new URL('../../three/',import.meta.url))},bundle:true,write:false})
const browser=await require('playwright-core').chromium.launch({channel:'chrome',headless:true,chromiumSandbox:true})
try{
 const page=await browser.newPage({offline:true})
 await page.addScriptTag({content:bundle.outputFiles[0].text})
 const {stats,images}=await page.evaluate(async ({data,events})=>{
  const {scene,animations}=await new GLTFLoader().parseAsync(Uint8Array.from(atob(data),c=>c.charCodeAt(0)).buffer,'')
  const get=n=>scene.getObjectByName(n)
  const world=n=>get(n).getWorldPosition(new T.Vector3())
  const mixer=new T.AnimationMixer(scene)
  const armor=Array.from({length:10},(_,i)=>get('armor_'+String(i+1).padStart(2,'0')))
  const result={clips:{},armor:armor.map(m=>[m.name,m.parent.name,m.parent.isBone,m.geometry.boundingBox.getCenter(new T.Vector3()).length()]),
    joints:get('stone').skeleton.bones.length,sockets:['glint','fist','chest'].map(n=>get('socket_'+n).parent.name)}
  const rest=new T.Box3().setFromObject(scene,true)
  result.bounds=[rest.min.toArray(),rest.max.toArray()]
  const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true})
  renderer.setSize(540,540)
  const stage=new T.Scene()
  stage.background=new T.Color(0xe4e2e2)
  stage.add(scene,new T.HemisphereLight(0xfffaff,0xadaecb,1.86))
  const key=new T.DirectionalLight(0xfffaff,2.04)
  key.position.set(-3,6,4)
  stage.add(key)
  const rim=new T.DirectionalLight(0xcddfff,1.35)
  rim.position.set(2,4,-4)
  stage.add(rim)
  const images={}
  function row(name,views,black=false){
   const c=document.createElement('canvas')
   c.width=540*views.length;c.height=540
   const ctx=c.getContext('2d')
   stage.overrideMaterial=black?new T.MeshBasicMaterial({color:0x12131c}):null
   for(const [i,[yaw,scale,y,label,pose,z=0]] of views.entries()){
    pose?.()
    const cam=name==='play-distance'?new T.PerspectiveCamera(360/7,1,.01,80):
       new T.OrthographicCamera(-scale,scale,scale,-scale,.01,80)
    cam.position.set(12*Math.sin(yaw),y+.36,z+12*Math.cos(yaw))
    if(name==='play-distance')cam.position.set(parseFloat(label)*Math.sin(yaw),1.7,parseFloat(label)*Math.cos(yaw))
    cam.lookAt(0,y,z)
    renderer.render(stage,cam)
    ctx.drawImage(renderer.domElement,i*540,0)
    ctx.fillStyle='#363845';ctx.font='bold 19px sans-serif'
    ctx.fillText(label,i*540+14,27)
   }
   images[name]=c.toDataURL().split(',')[1]
  }
  const views=[[0,'Front'],[-Math.PI/2,'Right'],[Math.PI,'Back']].map(([a,l])=>[a,1.69,1.32,l])
  row('armored',views)
  row('lighting',[[0,5,6,'Soft'],[-6,2,1,'Side'],[1,5,-6,'Back']].map(([x,y,z,label])=>
    [-.56,1.69,1.32,label,()=>key.position.set(x,y,z)]))
  key.position.set(-3,6,4)
  row('detail',[[-.55,1.52,1.4,''],[-1.32,1.53,1.37,'']])
  row('play-distance',[4,7,10].map(distance=>[-.34,distance*Math.tan(Math.PI/7),1.35,distance+' m']))
  armor.forEach(m=>m.visible=false)
  row('core',views)
  armor.forEach(m=>m.visible=true)
  function sample(name,t){
   mixer.stopAllAction()
   const action=mixer.clipAction(animations.find(a=>a.name===name))
   action.setLoop(T.LoopOnce,1);action.clampWhenFinished=true;action.play()
   mixer.setTime(t)
   scene.updateMatrixWorld(true)
  }
  const snapshot=()=>get('stone').skeleton.bones.flatMap(b=>b.matrixWorld.toArray())
  let jab
  for(const clip of animations){
   const n=clip.name,e=events[n],axis=n.startsWith('jab')?'z':'y'
   const stats={duration:clip.duration,slip:0,minFoot:1,peak:0,root:0}
   const start=['footR','footL'].map(k=>{sample(n,0);return world(k)})
   const first=snapshot()
   let best=-Infinity
   for(let f=0;f<=Math.ceil(clip.duration*120);f++){
    const t=Math.min(clip.duration,f/120)
    sample(n,t)
    for(const [i,k] of ['footR','footL'].entries()){
     const p=world(k)
     stats.minFoot=Math.min(stats.minFoot,p.y-.164)
     const groundSpeed=n==='walk'?.968:n==='rush'?2.8:0
     const phase=(t/clip.duration+(i?.5:0))%1
     if(groundSpeed && phase>.49999 || n==='rush_ready'&&!i || n==='stagger'&&!i)continue
     stats.slip=Math.max(stats.slip,Math.hypot(p.x-start[i].x,p.z-start[i].z+phase*clip.duration*groundSpeed-(i?.5*clip.duration*groundSpeed:0)))
    }
    stats.root=Math.max(stats.root,world('root').length())
    stats.peak=Math.max(stats.peak,world('hips').y-.94)
    if(e){
     const p=world(n==='jab'?'handL':'handR')
     const score=axis==='z'?p.z:-p.y
     if(score>best+.00001){best=score;stats.contact=t}
     if(Math.abs(t-e.contact)<.0001)stats.hand=p.toArray()
    }
   }
   if(n==='jab')jab=snapshot()
   if(n==='jab2')stats.join=Math.max(...first.map((x,i)=>Math.abs(x-jab[i])))
   result.clips[n]=stats
  }
  row('reactions',['rush_ready','rush','rush_end','parried','stagger','death'].map((n,i)=>
    [-.76,2.36,1.58,n,()=>sample(n,[.82,.25,.16,.29,1,1.6][i]),.12]))
  row('windup',Object.keys(events).map(n=>[-.59,2.17,1.65,n,()=>sample(n,events[n].load*.64)]),true)
  for(const [n,e] of Object.entries(events)){
   row(n,[-.14,-.067,0,.1,.3].map(dt=>{
    const t=Math.min(e.contact+dt,e.end)
    return [-1.01,n==='leap'?3.05:2.35,n==='leap'?2.75:1.73,n+'  '+t.toFixed(2)+' s',()=>sample(n,t),.12]
   }))
  }
  return {stats:result,images}
 },{data:bytes.toString('base64'),events})
 for(const [name,png] of Object.entries(images))writeFileSync(dir+name+'.png',Buffer.from(png,'base64'))
 writeFileSync(dir+'motion.json',JSON.stringify(stats,null,2))
 console.log(stats.bounds,Object.entries(stats.clips).map(([n,c])=>[n,c.slip,c.contact]))
 assert.ok(stats.joints<=30 && bytes.length<=4e6)
 assert.ok(Math.abs(stats.bounds[1][1]-2.7)<.002)
 for(const c of Object.values(stats.clips))assert.ok(c.slip<.0001 && c.minFoot>=-1e-5 && c.root<1e-6)
 assert.ok(Math.abs(stats.clips.leap.peak-2.5)<.01)
 assert.equal(Object.keys(stats.clips).length,13)
 assert.ok(stats.armor.every(([, ,bone,offset])=>bone&&offset<1e-5))
 assert.ok(stats.clips.jab2.join<.00001)
 for(const [n,e] of Object.entries(events))assert.ok(Math.abs(stats.clips[n].contact-e.contact)<=.03,n)
}finally{await browser.close()}
