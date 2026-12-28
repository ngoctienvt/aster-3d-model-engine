import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { join, sep } from 'node:path'
import { readFile, realpath } from 'node:fs/promises'
import { pathToFileURL } from 'node:url'
import { chromium } from 'playwright-core'

const id=process.argv[2]
if(!/^[a-z][a-z0-9-]{0,41}$/.test(id??'')) throw new Error('Supply a local design id')
const root=await realpath('results')
const dir=await realpath(join(root,id))
if(!dir.startsWith(root+sep)) throw new Error('Invalid result path')
const browser=await chromium.launch({headless:true,channel:'chrome',chromiumSandbox:true})
try{
  const page=await browser.newPage({offline:true})
  page.setDefaultTimeout(10000)
  const issues=[]
  page.on('pageerror',error=>issues.push(error.message))
  page.on('console',msg=>{ if(msg.type()==='error') issues.push(msg.text()) })
  page.on('request',req=>{ if(/^https?:/.test(req.url())) issues.push(req.url()) })
  await page.goto(pathToFileURL(join(dir,'viewer.html')).href)
  await page.waitForFunction(()=>!document.querySelector('#save').disabled)
  const count=await page.locator('#looks button').count()
  assert.ok(count===1 || count===3)
  await page.click('#pause')
  for(const [width,height] of [[1440,900],[900,720],[375,812],[320,640],[844,390]]) {
    await page.setViewportSize({width,height})
    await page.waitForFunction(()=>document.querySelector('canvas').width>0)
    const checks=await page.evaluate(()=>{
      const controls=[...document.querySelectorAll('button, select')]
      const broken=controls.filter(n=>n.clientWidth+1<n.scrollWidth || n.offsetHeight<44)
      const overflow=document.documentElement.scrollWidth>innerWidth
      return {overflow,broken:broken.map(n=>n.id||n.innerText)}
    })
    assert.deepEqual(checks,{overflow:false,broken:[]})
    if([1440,375].includes(width)) await page.screenshot({path:join(dir,'viewer-'+width+'.png'),fullPage:true})
  }
  await page.setViewportSize({width:1280,height:840})
  for (let i=0;i<count;i++) {
    await page.locator('#looks button').nth(i).click()
    await page.waitForFunction(i=>document.querySelectorAll('#looks button')[i].getAttribute('aria-pressed')==='true' &&
      !document.querySelector('#save').disabled,i)
  }
  await page.click('#head')
  await page.selectOption('#face','smile')
  await page.selectOption('#light','side')
  await page.selectOption('#clip','Walk')
  await page.click('#pause')
  await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve()))))
  await page.screenshot({path:join(dir,'portrait-ui.png')})
  const [file]=await Promise.all([page.waitForEvent('download'),page.click('#save')])
  const hash=buffer=>createHash('sha256').update(buffer).digest('hex')
  assert.equal(hash(await readFile(await file.path())),hash(await readFile(join(dir,'v'+count,'character.glb'))))
  await page.click('#reset')
  await page.setInputFiles('#file',join(dir,'v1','character.glb'))
  await page.waitForFunction(()=>document.querySelector('#title').textContent==='character')
  assert.equal(await page.locator('#clip').inputValue(),'Idle')
  assert.equal(await page.locator('#face').inputValue(),'')
  assert.equal(await page.locator('#full').getAttribute('aria-pressed'),'true')
  assert.deepEqual(issues,[])
  console.log('VIEWER_OK',id,count,'variants, 5 viewports, offline capture, download and reload')
} catch(error) {
  console.error(error)
  process.exitCode=1
} finally { await browser.close() }
