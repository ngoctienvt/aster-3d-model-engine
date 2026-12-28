import { Scene, PerspectiveCamera, WebGLRenderer, Vector3, Mesh, PlaneGeometry, MeshBasicMaterial, CanvasTexture } from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { loadCharacter } from './character.js'

const el = name => document.getElementById(name)
const assets = JSON.parse(el('designs').textContent)
el('designs').remove()
const reduced = matchMedia('(prefers-reduced-motion: reduce)')
const lights = { key:[-.34,.55,.86],side:[.96,.29,.25],rim:[-.6,.45,-.86] }
const poses = {smile:{Smile:.84,Brows:-.32,open:.32},wink:{left:1,Smile:.4},blink:{blink:1},joy:{Smile:.9,joy:1,open:.48}}
const camera = new PerspectiveCamera(27,1,.012,50)
const scene = new Scene()
const canvas = document.querySelector('canvas')
let hero, data, filename, renderer, controls, loading = false, elapsed = 0, close = false
let paused = reduced.matches

function shadow() {
  const c = document.createElement('canvas')
  c.width = c.height = 128
  const ctx = c.getContext('2d')
  const gradient = ctx.createRadialGradient(64,64,0,64,64,64)
  gradient.addColorStop(0,'rgba(7,12,21,.9)')
  gradient.addColorStop(1,'rgba(7,12,21,0)')
  ctx.fillStyle=gradient
  ctx.fillRect(0,0,128,128)
  const plane = new Mesh(new PlaneGeometry(1.2,.78),
    new MeshBasicMaterial({map:new CanvasTexture(c),transparent:true,depthWrite:false}))
  plane.rotation.x=-Math.PI/2
  plane.position.y=-.003
  return plane
}
function frame(head) {
  if (!hero) return
  close=head
  const h=hero.info.centimetres/100
  const skull=hero.bones.get('Head')
  const ratio=skull.getWorldScale(new Vector3()).y
  const aim=head ? skull.localToWorld(new Vector3(0,.08,.045)) : new Vector3(0,h*.51,0)
  const span=head ? .406*ratio : h*(hero.parts.has('weapon')?1.24:1.15)
  const distance=span/(2*Math.tan(camera.fov*Math.PI/360))*Math.max(1,(head ? .92 : .68)/camera.aspect)
  camera.position.copy(aim).add(new Vector3(0,head ? .01 : .04,distance))
  controls.target.copy(aim)
  controls.update()
  el('head').setAttribute('aria-pressed',head)
  el('full').setAttribute('aria-pressed',!head)
}
function pause(value) {
  paused=value
  el('pause').textContent=paused ? 'Tiếp tục' : 'Tạm dừng'
  el('pause').setAttribute('aria-pressed',paused)
}
function reset() {
  el('clip').value=reduced.matches?'':'Idle'
  el('light').value='key'
  el('face').value=''
  pause(reduced.matches)
  hero?.play(null)
  hero?.play(el('clip').value,0)
  hero?.update()
  frame(false)
}
async function loadChoice(entry) {
  if (loading) return
  loading=true
  el('message').textContent='Đang nạp nhân vật…'
  const actions=document.querySelectorAll('button, select')
  actions.forEach(node=>{node.disabled=true})
  try {
    let binary
    if(entry.file) {
      if(entry.file.size>96*1024*1024) throw new Error('GLB quá lớn')
      binary=await entry.file.arrayBuffer()
    } else {
      const bytes=Uint8Array.from(atob(entry.gzip),c=>c.charCodeAt(0))
      binary=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
    }
    const next=await loadCharacter(binary)
    hero?.dispose()
    data=binary
    hero=next
    filename=entry.name
    scene.add(hero.scene)
    el('title').textContent=entry.title
    el('spec').textContent=[hero.info.centimetres+' cm',hero.bones.size+' xương',hero.animations.size+' động tác'].join(' · ')
    ;[...el('looks').children].forEach((node,i)=>node.setAttribute('aria-pressed',assets[i]===entry))
    hero.play(el('clip').value,0)
    hero.update()
    frame(close)
    el('message').textContent=''
  } catch(error) {
    console.error(error)
    el('message').textContent='Không mở được mẫu này. Chọn tệp GLB do Aster xuất.'
  } finally {
    loading=false
    actions.forEach(node=>{node.disabled=!hero && node.id!=='open' && !el('looks').contains(node)})
  }
}

function start() {
  renderer=new WebGLRenderer({canvas,antialias:true,alpha:true})
  renderer.setPixelRatio(Math.min(devicePixelRatio,2))
  controls=new OrbitControls(camera,canvas)
  controls.minDistance=.19
  controls.maxDistance=10
  controls.minPolarAngle=.26
  controls.maxPolarAngle=2.6
  controls.enableDamping=!reduced.matches
  controls.listenToKeyEvents(canvas)
  scene.add(shadow())
  function resize() {
    const {clientWidth:w,clientHeight:h}=canvas
    if (!w || !h) return
    camera.aspect=w/h
    camera.updateProjectionMatrix()
    renderer.setSize(w,h,false)
    frame(close)
  }
  resize()
  new ResizeObserver(resize).observe(el('stage'))
  assets.forEach((entry,i)=>{
    const button=document.createElement('button')
    const image=document.createElement('img')
    image.src=entry.thumbnail
    image.alt=''
    button.append(image,'Mẫu '+(i+1))
    button.onclick=()=>loadChoice(entry)
    el('looks').append(button)
  })
  el('file').onchange=event=>{
    const file=event.target.files[0]
    if (file) loadChoice({file,name:file.name,title:file.name.replace(/\.glb$/i,'')})
    event.target.value=''
  }
  el('open').onclick=()=>el('file').click()
  el('save').onclick=()=>{
    const link=document.createElement('a')
    link.href=URL.createObjectURL(new Blob([data],{type:'model/gltf-binary'}))
    link.download=filename
    link.click()
    setTimeout(()=>URL.revokeObjectURL(link.href),5000)
  }
  el('head').onclick=()=>frame(true)
  el('full').onclick=()=>frame(false)
  el('reset').onclick=reset
  el('pause').onclick=()=>pause(!paused)
  el('clip').onchange=()=>{hero.play(el('clip').value,paused?0:.18);pause(false)}
  reset()
  loadChoice(assets[0])
  let last=performance.now()
  renderer.setAnimationLoop(time=>{
    const dt=paused?0:Math.max(0,Math.min((time-last)*.001,.075))
    last=time
    if (!hero || document.hidden) return
    elapsed+=dt
    const face=el('face').value
    const blink=Math.max(0,1-Math.abs(elapsed%4.7-3.1)*9)
    hero.expression(face==='speak'?{open:.48+.41*Math.sin(elapsed*12)}:poses[face]||{blink})
    hero.light.set(...lights[el('light').value]).normalize()
    hero.update(dt)
    controls.update()
    renderer.render(scene,camera)
  })
}
try { start() } catch(error) {
  console.error(error)
  el('message').textContent='Cần trình duyệt có WebGL 2 để xem nhân vật.'
}
