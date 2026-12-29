// Local research only. Measure isolated shader terms, never export model or texture data.
import {readFile, readdir} from 'node:fs/promises'
import {createHash} from 'node:crypto'
import {chromium} from 'playwright-core'
const root = new URL('../.build/Three-js-Anime-Shader/', import.meta.url)
const dir = new URL('assets/models/textures/Shorekeeper/',root)
const src = await readFile(new URL('shaders/fragmentShader.glsl',root),'utf8')
const hash = x => createHash('sha256').update(x).digest('hex')
const start = src.indexOf('float highlight;',src.indexOf('vec3 hm = texture2D(hairHm'))
const branch = src.slice(start,src.indexOf('#elif defined(IS_BODY)',start))
const ease = src.match(/float smootherstep\([^;{]*\)\s*\{[^}]+\}/)?.[0]
if (!ease || start<0 || !branch.includes('lightIntensity = 1.0 - shadow') || branch.includes('#')) throw Error('Recheck shader source')
const names = await readdir(dir)
const browser=await chromium.launch({channel:'chrome',headless:true,chromiumSandbox:true})
try {
  const page=await browser.newPage({offline:true})
  for(const part of ['Bangs','Hair']){
    const files=names.filter(x=>x.endsWith(part+'_HM.png'))
    if(files.length!==1) throw Error('Expected one HM map')
    const data=await readFile(new URL(files[0],dir))
    const result=await page.evaluate(async ({source,url,ramp})=>{
      const gl=document.createElement('canvas').getContext('webgl2',{antialias:false})
      const img=new Image()
      img.src=url
      await img.decode()
      gl.canvas.width=img.width
      gl.canvas.height=img.height
      gl.viewport(0,0,img.width,img.height)
      const program=gl.createProgram()
      function compile(type,s){
        const shader=gl.createShader(type)
        gl.shaderSource(shader,'#version 300 es\n'+s)
        gl.compileShader(shader)
        if(!gl.getShaderParameter(shader,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(shader))
        gl.attachShader(program,shader)
      }
      compile(gl.VERTEX_SHADER,'void main(){gl_Position=vec4(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.,0.,1.);}')
      compile(gl.FRAGMENT_SHADER, `precision highp float;
        uniform int variant;
        uniform sampler2D inputHm;
        uniform float light;
        out vec4 result;
        ${source.ease}
        void main(){
          vec3 hm=texelFetch(inputHm,ivec2(gl_FragCoord.xy),0).rgb;
          if(variant==2) hm.r=0.;
          if(variant==3) hm.g=0.;
          bool disableHairHighlights=variant==1;
          bool hasRamp=${ramp},hasBands=false,useMainTexA=false;
          float hairHalfNdotL=light, NdotV=.85, shadow=0., lightIntensity=0.;
          vec4 baseTex=vec4(1.);
          vec3 hairOffset=vec3(.15,1.,1.),hairShadow=vec3(.60,.03,.40);
          vec2 hairSolid=vec2(1.);
          ${source.branch}
          result=vec4(disableHairHighlights?0.:highlight,lightIntensity,0.,1.);
        }`)
      gl.linkProgram(program)
      if(!gl.getProgramParameter(program,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program))
      gl.useProgram(program)
      gl.bindTexture(gl.TEXTURE_2D,gl.createTexture())
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST)
      gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE)
      gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,img)
      gl.disable(gl.DITHER)
      const n=img.width*img.height, pixels=new Uint8Array(n*4)
      const read=mode=>{
        gl.uniform1i(gl.getUniformLocation(program,'variant'),mode)
        gl.drawArrays(gl.TRIANGLES,0,3)
        gl.readPixels(0,0,img.width,img.height,gl.RGBA,gl.UNSIGNED_BYTE,pixels)
        if(gl.getError()!==gl.NO_ERROR) throw Error('Pixel readback failed')
        return pixels
      }
      const rows=[]
      for(const light of [.03,.1]){
        gl.uniform1f(gl.getUniformLocation(program,'light'),light)
        const base=read(0).slice()
        const delta=mode=>{
          const frame=read(mode)
          let highlight=0, shading=0
          for(let i=0;i<frame.length;i+=4){
            highlight+=Math.abs(frame[i]-base[i])
            shading+=Math.abs(frame[i+1]-base[i+1])
          }
          return [highlight/n,shading/n]
        }
        const control=delta(0),off=delta(1),red=delta(2),green=delta(3),restore=delta(0)
        if([...control,...restore].some(Boolean)) throw Error('Unstable control')
        rows.push({light,control,off,red,green,restore})
      }
      return {pixels:n,rows}
    },{source:{branch,ease},url:'data:image/png;base64,'+data.toString('base64'),ramp:part==='Bangs'})
    console.log(JSON.stringify({part,shader:hash(src),hm:hash(data),...result}))
  }
} finally { await browser.close() }
