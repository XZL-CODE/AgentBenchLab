// Node 24+ and Chrome, with no third-party modules. Use a disposable project-local profile.
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { mkdir,rm,writeFile,mkdtemp } from 'node:fs/promises';
import { resolve } from 'node:path';
import assert from 'node:assert/strict';
import { server } from '../server.mjs';

if (process.env.RUN_BROWSER_TEST !== 'yes') {
  console.log('未启动浏览器。此测试需要显式授权运行独立 Chrome 进程，详见 RUN.md。');
  process.exit(0);
}
const evidence='evidence';
await mkdir(evidence,{recursive:true});
const profile=await mkdtemp(resolve('.browser-'));
const executable=process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
server.on('request',req=>{if(process.env.DEBUG)console.log('http',req.url)});server.listen(0,'127.0.0.1');await once(server,'listening');
const base=`http://127.0.0.1:${server.address().port}/`;
const sleep=n=>new Promise(r=>setTimeout(r,n));
let chrome,cdp,session,seq=0,problems=[],log=[],requests=new Set();
const pass=s=>{console.log('PASS:',s);log.push(s)};
async function start() {
  chrome=spawn(executable,[`--user-data-dir=${profile}`,'--remote-debugging-pipe','--headless=new','--use-mock-keychain','--password-store=basic','--no-proxy-server','--disable-gpu','--enable-features=NetworkServiceInProcess','--disable-background-networking','--disable-extensions','--disable-sync','--disable-component-update','--no-first-run','--no-default-browser-check','--disable-features=Translate','--disable-breakpad','--disable-crash-reporter','about:blank'],{stdio:['ignore','ignore','pipe','pipe','pipe'],env:{...process.env,TMPDIR:profile,HOME:profile}});
  chrome.stderr.on('data',b=>{if(process.env.DEBUG)console.log(b.toString())});
  const callbacks=new Map();let partial='';
  chrome.stdio[4].setEncoding('utf8');
  chrome.stdio[4].on('data',s=>{
    const rows=(partial+s).split('\0');partial=rows.pop();
    for(const row of rows) {
      const m=JSON.parse(row);if(process.env.DEBUG)console.log('message',m.method||m.id,m.params?.request?.url||'');
      if(m.id) {const next=callbacks.get(m.id);callbacks.delete(m.id);next?.(m);}
      if(m.method==='Runtime.exceptionThrown')problems.push(m.params.exceptionDetails.exception?.description||'runtime error');
      if(m.method==='Network.requestWillBeSent') requests.add(m.params.request.url.replace(base,'/'));
      if(m.method==='Network.responseReceived'&&m.params.response.status>=400) problems.push(m.params.response.url);
    }
  });
  cdp=(method,params={},sid=session)=>new Promise((resolve,reject)=>{
    const id=++seq;const timeout=setTimeout(()=>reject(Error('Timed out: '+method)),12000);
    callbacks.set(id,m=>{clearTimeout(timeout); if(m.error)reject(Error(m.error.message));else resolve(m.result)});
    chrome.stdio[3].write(JSON.stringify({id,method,params,sessionId:sid})+'\0');
  });
  session=undefined;
  const {targetId}=await cdp('Target.createTarget',{url:'about:blank'});
  session=(await cdp('Target.attachToTarget',{targetId,flatten:true})).sessionId;
  for(const name of ['Runtime','Page','Network'])await cdp(name+'.enable');
  await resize(1440,900);
  console.log((await cdp('Browser.getVersion')).product);
  await cdp('Page.navigate',{url:base});
  await wait('document.querySelector(".dashboard")');
}
async function stop() {
  if(!chrome||chrome.exitCode!==null)return;
  const exit=once(chrome,'exit');
  await cdp('Browser.close',{},null??undefined).catch(()=>chrome.kill());await exit;
}
async function ev(expression) {
  const r=await cdp('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true,userGesture:true});
  if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);
  return r.result.value;
}
async function wait(expr) {
  for(let n=0;n<75;n++){if(await ev(`Boolean(${expr})`))return;await sleep(40)}
  throw Error('Missing: '+expr+'\n'+await ev('document.body.innerText')+'\n'+problems.join('\n'));
}
async function resize(width,height){await cdp('Emulation.setDeviceMetricsOverride',{width,height,mobile:false,deviceScaleFactor:1})}
async function snap(label) {
  await ev(`document.fonts.ready.then(()=>Promise.all([...document.images].map(x=>x.decode())))`);
  await sleep(220);
  const {data}=await cdp('Page.captureScreenshot',{format:'png'});
  await writeFile(`${evidence}/${label}.png`,Buffer.from(data,'base64'));
}
const q=s=>`document.querySelector(${JSON.stringify(s)})`;
const sel=s=>s.startsWith('@')?'[data-act="'+s.slice(1)+'"]':s;
async function click(s) {
  s=sel(s);await wait(q(s));
  const [x,y]=await ev(`(()=>{const el=${q(s)};el.scrollIntoView({block:'nearest'});const r=el.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()`);
  for(const type of ['mousePressed','mouseReleased']) await cdp('Input.dispatchMouseEvent',{type,x,y,button:'left',clickCount:1});
}
async function input(s,text){
  await wait(q(s));await ev(`${q(s)}.focus();${q(s)}.select()`);
  await cdp('Input.insertText',{text});
}
const state=()=>ev(`JSON.parse(localStorage.getItem('huixiang.local.v1'))`);
async function geometry(width,height) {
  await resize(width,height);await sleep(80);
  const metrics=await ev(`(()=>{const m={};for (const sel of ['.hero','.question','.review','.queue','.queue-row strong','.quick','.reveal']){const e=document.querySelector(sel);if(e){let {x,y,width,height}=e.getBoundingClientRect();m[sel]=[x,y,width,height,e.scrollWidth].map(Math.round)}}return {width:innerWidth,overflow:document.documentElement.scrollWidth-document.documentElement.clientWidth,m}})()`);
  console.log(metrics);assert.equal(metrics.overflow,0);return metrics;
}
const own='在梳理一份需求时，先请同事用自己的话复述一遍，再开始画图。\n小实验：如果两个人说的不一样，先找出对“完成”的不同理解。';
const other='镜头对焦前，先把眼镜摘下来。<img src=x onerror="alert(1)"> & 2 < 3';
const memo='做设计之前先复述需求。';
const use='周五的交接会，先确认验收条件。';
try {
  await start();
  assert.equal((await state()).items.length,3);
  await snap('01-today');
  const metrics=[];
  for(const pair of [[1440,900],[1280,800],[1024,768],[820,900],[390,844],[320,640]]) {
    metrics.push(await geometry(...pair));
    if(pair[0]===390)await snap('02-mobile');
  }
  await writeFile(`${evidence}/layout.json`,JSON.stringify(metrics,null,2));
  pass('首访 3 条示例；320–1440 六种宽度首页无横向页面溢出');
  await resize(1440,900);await click('.queue-row:nth-child(2)');
  await wait(q('.hero.tide'));await click('.queue-row:nth-child(3)');await wait(q('.hero.grove'));
  await click('@add');await input('[name=text]',own);await input('[name=cue]','画图之前，怎么判断需求理解一致？');await input('[name=source]','产品交接手记');await click('#editor .primary');
  await wait(q('.hero.ridge'));
  assert.equal((await state()).items.length,4);
  assert.equal((await state()).session.ids.length,1);
  assert.equal(await ev('document.body.innerText.includes("小实验")'),false);
  await input('#recall',memo);
  await input('#quick','灵感草稿');
  pass('自带内容与示例分队；未揭晓原文；写入回想和速记草稿');
  await stop();await start();
  assert.equal(await ev('document.querySelector("#recall").value'),memo);
  assert.equal(await ev('document.querySelector("#quick").value'),'灵感草稿');
  pass('退出 Chrome 进程并用相同配置重启，原收藏、队列与两份草稿恢复');
  await click('@reveal');await wait(q('.original'));assert.equal(await ev(`${q('.original')}.innerText`),own);
  await snap('03-compare');await click('@use');await input('[name=note]',use);await click('#usage .primary');
  await click('[data-index="1"]');
  let data=await state();
  assert.equal(data.items[0].gap,3);assert.equal(data.items[0].notes[0].note,memo);assert.equal(data.items[0].notes[1].note,use);
  await click('#notice button');await wait(q('.original'));
  await click('[data-index="1"]');
  pass('展开中文原文、保存用法、选择 3 天、撤销和再次评分');
  await input('#quick',other);await click('.send');
  await wait(q('.review'));assert.equal((await state()).items[0].text,other);
  await click('@later');assert.equal((await state()).items[0].due,new Date(Date.parse(data.session.day)+86400000).toISOString().slice(0,10));
  await click('@search');await input('#search','交接会');assert.equal(await ev('document.querySelectorAll(".lib-card").length'),1);
  await click('.open-item');await wait(q('dialog .log-entry mark'));await click('dialog .icon-btn');
  await input('#search','眼镜');await click('.open-item');
  assert.equal(await ev(`${q('dialog .original')}.innerText`),other);
  assert.equal(await ev(`${q('dialog .original img')}===null`),true);
  await click('dialog .icon-btn');await click('@remove-samples');await click('@confirm-samples');
  assert.equal((await state()).items.length,2);await input('#search','需求 产品');
  assert.equal(await ev('document.querySelectorAll(".lib-card").length'),1);
  pass('快速收藏和明天再看；用法检索、跨字段搜索、HTML 按纯文本显示、单独清除示例');
  await click('nav a[href="#history"]');await wait(q('.feed'));await sleep(200);
  assert.equal(await ev('document.querySelectorAll(".log").length'),2);
  await snap('04-history');
  const d=(await state()).session.day;
  const localTime=await ev(`+new Date('${d}T12:00:00')`);
  for(const offset of [1,3]) {
    await cdp('Page.addScriptToEvaluateOnNewDocument',{source:`{ const D=Date; const stamp=${localTime+offset*86400000};window.Date=class extends D{constructor(...a){super(...(a.length?a:[stamp]))}static now(){return stamp}}; }`});
    await cdp('Page.navigate',{url:base+'?day='+offset});await sleep(250);await wait(q('.review'));
    const db=await state();assert.equal(db.session.ids.length,offset===1?1:2);
    if(offset===1)assert.equal(db.session.focus,db.items[0].id);
    console.log('Simulated day',db.session.day,'queue length',db.session.ids.length);
  }
  pass('模拟第 1 天和第 3 天重新进入；延期条目到期、逾期保留、评分条目按期回到队列');
  await click('@menu');await click('dialog [data-act="edit"]');await input('[name=cue]','自定义新线索');await click('#editor .primary');
  assert.equal((await state()).items[0].cue,'自定义新线索');
  await click('@menu');await click('dialog [data-act="delete"]');await click('@confirm-delete');
  assert.equal((await state()).items.length,1);
  await click('@settings');await click('@reset');await click('@confirm-reset');
  assert.equal((await state()).items.length,0);await cdp('Page.reload');await sleep(350);await wait(q('.finish'));
  assert.equal((await state()).items.length,0);
  pass('编辑线索、删除单条、清空数据并刷新，示例不会重生');
  assert.deepEqual(problems,[]);assert.ok([...requests].every(x=>x.startsWith('/')));
  pass('无未捕获页面异常、失败资源或外部页面请求');
  await writeFile(`${evidence}/browser.json`,JSON.stringify({browser:(await cdp('Browser.getVersion')).product,checks:log,issues:problems,requests:[...requests]},null,2));
} finally {
  if(problems.length)console.error(problems);
  await stop();server.close();await rm(profile,{recursive:true,force:true,maxRetries:3});
}
