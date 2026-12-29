import { Scene, PerspectiveCamera, WebGLRenderer, Vector3, Mesh, PlaneGeometry, MeshBasicMaterial, CanvasTexture, HemisphereLight, DirectionalLight } from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { loadCharacter } from './character.js'
import { createMotion } from './motion/index.js'

const el = name => document.getElementById(name)
const assets = JSON.parse(el('designs').textContent)
el('designs').remove()
const packed = JSON.parse(el('motion').textContent)
el('motion').remove()
const items = JSON.parse(el('assets').textContent)
el('assets').remove()
const keyLight = new DirectionalLight(0xfff4dc, 2.4)
const inflate = text => new Response(new Blob([Uint8Array.from(atob(text),c=>c.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
let motion = null
const reduced = matchMedia('(prefers-reduced-motion: reduce)')
const lights = { key:[-.34,.55,.86],side:[.96,.29,.25],rim:[-.6,.45,-.86] }
const poses = {smile:{Smile:.84,Brows:-.32,open:.32},wink:{left:1,Smile:.4},blink:{blink:1},joy:{Smile:.9,joy:1,open:.48}}
const camera = new PerspectiveCamera(27,1,.012,50)
const scene = new Scene()
const canvas = document.querySelector('canvas')
let hero, data, filename, renderer, controls, loading = false, elapsed = 0, close = false, rear = false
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
function frame(head, back=false) {
  if (!hero) return
  close=head
  rear=back
  const h=hero.info.centimetres/100
  const skull=hero.bones.get('Head')
  const ratio=skull.getWorldScale(new Vector3()).y
  const knot=hero.info.slots.hair==='anime-swept' && !!hero.info.slots.jewels
  const aim=head ? skull.localToWorld(new Vector3(0,knot ? .122 : .08,.045)) : new Vector3(0,h*.51,0)
  const equipped=hero.accessories.size>0
  const span=head ? (knot ? .488 : .406)*ratio : h*(equipped?1.32:hero.parts.has('weapon')?1.24:1.15)
  const distance=span/(2*Math.tan(camera.fov*Math.PI/360))*Math.max(1,(head ? .92 : equipped ? .84 : .68)/camera.aspect)
  camera.position.copy(aim).add(new Vector3(0,head ? .01 : .04,back ? -distance : distance))
  controls.target.copy(aim)
  controls.update()
  el('head').setAttribute('aria-pressed',head)
  el('rear').setAttribute('aria-pressed',back)
  el('full').setAttribute('aria-pressed',!head && !back)
  ;[...el('looks').querySelectorAll('img')].forEach((image,i)=>{
    image.src=back && assets[i].back ? assets[i].back : assets[i].thumbnail
  })
}
function pause(value) {
  paused=value
  el('pause').textContent=paused ? 'Tiếp tục' : 'Tạm dừng'
  el('pause').setAttribute('aria-pressed',paused)
}
function reset() {
  clearItem()
  elapsed=0
  el('clip').value=reduced.matches?'':'Idle'
  el('light').value='key'
  el('face').value=''
  pause(reduced.matches)
  if (hero) show(el('clip').value)
  hero?.update()
  frame(false)
}
/** The shared library in the clip menu, under the three that every character carries. */
function listMotion() {
  if (!motion || el('clip').querySelector('optgroup')) return
  const names={'Chạy và đi':['Walk_Loop','Jog_Fwd_Loop','Sprint_Loop'],'Đòn và phép':[...motion.book.acts.keys()],
    'Tham chiếu':[...motion.library.clips.keys()].filter(name=>!/^(Walk|Jog|Sprint)_/.test(name))}
  for(const [label,list] of Object.entries(names)) {
    const group=document.createElement('optgroup')
    group.label=label
    group.append(...list.map(name=>new Option(name.replaceAll('_',' '),name)))
    el('clip').append(group)
  }
}
function show(name,fade=0) {
  if (!motion) { hero.play(name,fade); return }
  const own={Idle:'Idle_Loop',Walk:'Walk_Loop',Salute:'show'}[name]??name
  if (!own) hero.drive(motion).stop(fade)
  else if (motion.book.acts.has(own)) hero.drive(motion).play(own,{fade})
  else hero.drive(motion).clip(own,{fade,hold:true})
}
function clearItem() {
  hero?.unmount('preview')
  el('item').value=''
  el('actions').hidden=true
  el('action').replaceChildren()
}
async function applyItem(preset) {
  const item=await hero.mount('preview',await inflate(preset.gzip),preset)
  el('item').value=preset.id
  el('action').replaceChildren(...Array.from(item.clips.keys(),name=>new Option(name,name)))
  el('actions').hidden=!item.clips.size
}
async function equip() {
  const preset=items.find(p=>p.id===el('item').value)
  if (!hero || loading) return
  if (!preset) {
    clearItem()
    frame(close,rear)
    return
  }
  loading=true
  const controls=document.querySelectorAll('button,select')
  controls.forEach(n=>{n.disabled=true})
  el('message').textContent='Đang lắp phụ kiện…'
  try {
    await applyItem(preset)
    frame(close,rear)
    el('message').textContent=''
  } catch (error) {
    clearItem()
    console.error(error)
    el('message').textContent='Không lắp được phụ kiện này.'
  } finally {
    loading=false
    controls.forEach(n=>{n.disabled=false})
  }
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
      binary=await inflate(entry.gzip)
    }
    const next=await loadCharacter(binary)
    if (packed && !motion) motion=createMotion(await inflate(packed))
    if (motion) next.drive(motion)
    listMotion()
    const initial=!hero && items.length
    clearItem()
    hero?.dispose()
    data=binary
    hero=next
    filename=entry.name
    scene.add(hero.scene)
    el('title').textContent=entry.title
    el('spec').textContent=[hero.info.centimetres+' cm',hero.bones.size+' xương',hero.animations.size+' động tác'].join(' · ')
    ;[...el('looks').children].forEach((node,i)=>node.setAttribute('aria-pressed',assets[i]===entry))
    show(el('clip').value)
    hero.update()
    el('message').textContent=''
    if (initial) {
      try { await applyItem(items[0]) }
      catch (error) {
        console.error(error)
        el('message').textContent='Không lắp được phụ kiện đầu tiên.'
      }
    }
    frame(close,rear)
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
  if (items.length) scene.add(keyLight,new HemisphereLight(0xfffaff,0xada8cd,1.8))
  el('items').hidden=!items.length
  el('item').append(...items.map(p=>new Option(p.label,p.id)))
  el('item').onchange=equip
  el('action').onchange=()=>{hero.accessories.get('preview')?.play(el('action').value);pause(false)}
  function resize() {
    const {clientWidth:w,clientHeight:h}=canvas
    if (!w || !h) return
    camera.aspect=w/h
    camera.updateProjectionMatrix()
    renderer.setSize(w,h,false)
    frame(close,rear)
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
  el('rear').onclick=()=>frame(false,true)
  el('reset').onclick=reset
  el('pause').onclick=()=>pause(!paused)
  el('clip').onchange=()=>{show(el('clip').value,.18);pause(false)}
  reset()
  loadChoice(assets[0])
  let last=performance.now()
  renderer.setAnimationLoop(time=>{
    const dt=paused?0:Math.max(0,Math.min((time-last)*.001,.075))
    last=time
    if (!hero || document.hidden) return
    elapsed+=dt
    const face=el('face').value
    const look=face==='speak'?{open:.48+.41*Math.sin(elapsed*12)}:poses[face]||{}
    motion ? hero.setFace(look) : hero.expression(look)
    hero.light.set(...lights[el('light').value]).normalize()
    keyLight.position.copy(hero.light)
    controls.update()
    hero.update(dt,camera,renderer.domElement.height)
    renderer.render(scene,camera)
  })
}
try { start() } catch(error) {
  console.error(error)
  el('message').textContent='Cần trình duyệt có WebGL 2 để xem nhân vật.'
}
