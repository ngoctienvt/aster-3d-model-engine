import { Scene, WebGLRenderer, OrthographicCamera, PerspectiveCamera, Vector3, Quaternion, Euler, Box3 } from 'three'
import { loadCharacter } from './character.js'

const renderer = new WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
renderer.setSize(768,768)
const gl = renderer.getContext()
const timer = gl.getExtension('EXT_disjoint_timer_query_webgl2')
const extension = gl.getExtension('WEBGL_debug_renderer_info')
const gpu = gl.getParameter(extension ? extension.UNMASKED_RENDERER_WEBGL : gl.RENDERER)
const stage = new Scene()
const key = [-.34,.55,.86]
const radians = Math.PI / 180
let hero
let camera
let face
let costs

// Measure the character alone in a warmed viewport. A missing WebGL extension or
// a disjoint clock means GPU cost is unknown. Never substitute CPU wall time.
async function measuredFrame(name) {
  const cost = { draws:renderer.info.render.calls, triangles:renderer.info.render.triangles, gpu_ms:null }
  costs[name]=cost
  if (!timer) return
  const query=gl.createQuery()
  if (!query) return
  try {
    gl.beginQuery(timer.TIME_ELAPSED_EXT,query)
    renderer.render(stage,camera)
    gl.endQuery(timer.TIME_ELAPSED_EXT)
    gl.flush()
    for (let i=0;i<12;i++) {
      await new Promise(resolve=>requestAnimationFrame(resolve))
      if (gl.getParameter(timer.GPU_DISJOINT_EXT)) return
      if (gl.getQueryParameter(query,gl.QUERY_RESULT_AVAILABLE)) {
        cost.gpu_ms=gl.getQueryParameter(query,gl.QUERY_RESULT)/1e6
        return
      }
    }
  } finally { gl.deleteQuery(query) }
}

function portrait(yaw = 0, pitch = 0, roll = 0, reference) {
  const q = new Quaternion().setFromEuler(new Euler(pitch*radians,yaw*radians,roll*radians,'ZXY')).invert()
  const frame = reference?.camera
  const distance = frame?.perspective > .05 ? face.scale/frame.perspective : 3
  const [width,height] = reference?.size || [1,1]
  const span = (frame ? Math.max(width,height)/frame.pixels_m : .358)*face.scale
  const dx = frame ? (.5*width - frame.center[0])*span/Math.max(width,height) : 0
  const dy = frame ? (frame.center[1] - height*.5)*span/Math.max(width,height) : 0
  if (frame?.perspective > .05) {
    camera = new PerspectiveCamera(2*Math.atan(span/(2*distance))/radians,1,.015,24)
    camera.setViewOffset(1,1,dx/span,-dy/span,1,1)
  } else {
    camera = new OrthographicCamera(-span/2+dx,span/2+dx,span/2+dy,-span/2+dy,.01,10)
  }
  camera.quaternion.copy(q)
  camera.position.set(0,0,distance).applyQuaternion(q).add(face.aim)
}
function full(yaw=0) {
  const h = hero.info.centimetres*.01
  const span = h*.59
  camera = new OrthographicCamera(-span,span,span,-span,.01,10)
  camera.rotation.y = yaw*radians
  camera.position.set(0,0,3).applyQuaternion(camera.quaternion)
  camera.position.y = h*.508
}
async function shot(name, size=768) {
  hero.update()
  renderer.render(stage,camera)
  if (name==='front' || name==='face0') await measuredFrame(name)
  if (gl.getError() !== gl.NO_ERROR || gl.isContextLost()) throw new Error('WebGL failure on '+name)
  let canvas=renderer.domElement
  if (size!==768) {
    const reduced=document.createElement('canvas')
    reduced.width=reduced.height=size
    const ctx=reduced.getContext('2d')
    ctx.imageSmoothingQuality='high'
    ctx.drawImage(canvas,0,0,size,size)
    canvas=reduced
  }
  await window.capture(name,canvas.toDataURL('image/png').split(',')[1])
}
async function gallery(reference, draft) {
  renderer.setClearColor(0x192338)
  if (reference) {
    const {yaw,pitch,roll}=reference.camera
    portrait(yaw,pitch,roll,reference)
    hero.expression({Smile:reference.expression.Smile,blink:reference.expression.Blink,open:reference.expression.Open})
    await shot('matched')
    // A full-body view can give the detector only a few pixels per eye. Crop the
    // same projected camera around the head, retaining the exact pixel conversion.
    const span=reference.camera.pixels_m*.46
    if (Math.max(...reference.size)>1.5*span) {
      portrait(yaw,pitch,roll,{size:[span,span],camera:{...reference.camera,center:[span/2,span/2]}})
      await shot('detail')
    }
    hero.hairMask(true)
    await shot('hairmask')
    hero.hairMask(false)
    hero.expression()
  }
  const gear=['weapon','offhand'].map(k=>hero.parts.get(k)).filter(Boolean)
  for(const held of gear) held.visible=false
  for (const yaw of (draft ? [-35,0,35] : [-90,-60,-35,0,35,60,90])) {
    portrait(yaw)
    await shot('face'+yaw)
  }
  for(const held of gear) {
    held.visible=true
    if(!draft) {
      const yaw=held.userData.slot==='weapon'?60:-60
      portrait(yaw)
      await shot('equipped'+yaw)
    }
  }
  full()
  await shot('front')
  hero.skinMask(true)
  await shot('coverage')
  hero.skinMask(false)
  if (!draft) {
    await shot('game',158)
    if (hero.info.slots.hair==='anime-hairdeck' || hero.meshes.some(m=>m.material.name==='figure')) {
      const box = new Box3().setFromObject(hero.parts.get('hair'),true)
      box.expandByObject(hero.parts.get('head'),true)
      const center = box.getCenter(new Vector3()), size = box.getSize(new Vector3())
      const span = .55*Math.max(Math.hypot(size.x,size.z),size.y)
      for (const yaw of [0,35,90,180]) {
        camera = new OrthographicCamera(-span,span,span,-span,.01,10)
        camera.rotation.y = yaw*radians
        camera.position.set(0,0,3).applyQuaternion(camera.quaternion).add(center)
        await shot('hair'+yaw)
      }
      full()
    }
    if (hero.meshes.some(m=>m.material.name==='figure')) {
      full(45)
      await shot('turn')
      full(90)
      await shot('profile')
    }
    full(180)
    await shot('rear')
    portrait(0,-14)
    await shot('up')
    portrait()
    for (const [name,pose] of Object.entries({blink:{blink:1},smile:{Smile:.84,Brows:-.32,open:.36},speech:{open:.92}})) {
      hero.expression(pose)
      await shot(name)
    }
    hero.expression()
    for (const [name,light] of Object.entries({key,side:[.96,.29,.25],rim:[-.6,.45,-.86]})) {
      hero.light.set(...light).normalize()
      await shot(name)
    }
    hero.light.set(...key).normalize()
    for (const [name,clip] of hero.animations) {
      hero.play(name,0)
      hero.mixer.setTime(clip.duration*.29)
      full(-25)
      await shot(name.toLowerCase())
      if(name==='Walk') {
        hero.skinMask(true)
        await shot('stride')
        hero.skinMask(false)
      }
      hero.play(null)
    }
    portrait()
    await shot('neutral')
  }
  for(const held of gear) held.visible=false
  renderer.setClearColor(0)
  hero.eyeMask(true)
  for (const mode of ['full','bare']) {
    for (const slot of ['hair','fringe','jewels']) {
      const part=hero.parts.get(slot)
      if (part) part.visible=mode==='full'
    }
    for (const yaw of [-35,0,35]) {
      portrait(yaw)
      await shot(mode+yaw)
    }
  }
}

window.inspectCharacter=async (reference,draft) => {
  costs={}
  const file=document.querySelector('input').files[0]
  hero=await loadCharacter(await file.arrayBuffer())
  stage.add(hero.scene)
  try {
    hero.scene.updateMatrixWorld(true)
    const head=hero.bones.get('Head')
    face={aim:head.localToWorld(new Vector3(0,.085,.087)),scale:head.getWorldScale(new Vector3()).y}
    const tip=new Vector3()
    const foot=[]
    let high=-Infinity,triangles=0
    const sole=hero.parts.get('boots') || hero.parts.get('body')
    sole.traverse(node=>{
      if(hero.meshes.includes(node)) {
        const pos=node.geometry.attributes.position
        for(let i=0;i<pos.count;i++) if(pos.getY(i)<.009) foot.push([node,i])
      }
    })
    for(const mesh of hero.meshes) {
      triangles+=mesh.geometry.index.count/3
      if (mesh.material.name==='anime-skin') {
        for (let i=0;i<mesh.geometry.attributes.position.count;i++) high=Math.max(high,mesh.getVertexPosition(i,tip).y)
      }
    }
    const metrics={height_cm:hero.info.centimetres,skull_error_mm:Math.abs(high*1000-hero.info.centimetres*10),
      sole_vertices:foot.length,worst_foot_mm:0,frames:0,costs}
    if (!foot.length || !Number.isFinite(high)) throw new Error('Missing sole or head')
    for (const [name,clip] of hero.animations) {
      const heights=[]
      hero.play(name,0)
      for (let i=0;i<48;i++) {
        hero.mixer.setTime(i*clip.duration/48)
        hero.scene.updateMatrixWorld(true)
        let h=Infinity
        for (const [mesh,j] of foot) h=Math.min(h,mesh.getVertexPosition(j,tip).y)
        heights.push(h*1000)
      }
      hero.play(null)
      metrics.frames+=heights.length
      metrics[name]={min_mm:Math.min(...heights),max_mm:Math.max(...heights)}
      metrics.worst_foot_mm=Math.max(metrics.worst_foot_mm,...heights.map(Math.abs))
    }
    const headParts=hero.meshes.filter(m=>m.morphTargetDictionary?.Blink!=null)
    function points() {
      hero.scene.updateMatrixWorld(true)
      const out=[]
      for (const mesh of headParts) {
        for(let j=0;j<mesh.geometry.attributes.position.count;j++) {
          mesh.getVertexPosition(j,tip)
          out.push(tip.x,tip.y,tip.z)
        }
      }
      return out
    }
    const before=points()
    await gallery(reference,draft)
    const after=points()
    metrics.face_vertices=before.length/3
    metrics.neutral_error_mm=after.reduce((max,v,i)=>Math.max(max,Math.abs(v-before[i])*1000),0)
    return {gpu,metrics,triangles,bones:hero.bones.size,parts:hero.parts.size,commands:renderer.info.render.calls}
  } finally {
    hero.dispose()
    renderer.renderLists.dispose()
  }
}
