import { icon as i } from './icons.js';
import { day,plus,dateLabel,ago,arts,ratings,intervals,shorten,hint,createItem,fresh,get,lastReview,prepare,focusItem,review,tokens,matches,restore } from './core.js';

const KEY='huixiang.local.v1';
const $=s=>document.querySelector(s);
const main=$('#main'),modal=$('#modal'),notice=$('#notice');
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const button=(action,content,cls='plain',extra='')=>`<button type="button" class="${cls}" data-act="${action}" ${extra}>${content}</button>`;
const ib=(action,name,label,extra='')=>button(action,i(name,20),'icon-btn',`aria-label="${label}" title="${label}" ${extra}`);
const idOf=x=>`data-id="${x.id}"`;
const thumb=x=>`<img class="thumb" alt="" src="art/${x.art}.svg">`;
const badge=x=>x.sample?'<span class="badge">示例</span>':'';
const title=x=>esc(shorten(x.cue||x.text,32));
const shortcut=n=>`<kbd>${/Mac|iPhone|iPad/.test(navigator.platform)?'⌘':'Ctrl'} ${n}</kbd>`;
const nextDate=x=> x.due<day()?'已到期':x.due===day()?'今天回顾':x.due===plus(day(),1)?'明天回顾':`${dateLabel(x.due)}回顾`;
const reviewedToday=x=>lastReview(x)&&day(lastReview(x).at)===day();
const headings={today:'今日回顾',library:'收藏库',history:'回顾足迹'};
const parsePage=()=>Object.hasOwn(headings,location.hash.slice(1))?location.hash.slice(1):'today';
let page=parsePage(),db,stored,query='',filter='all',logFilter='all',limit=24,noticeTimer,conflict=false;
let dialogName='',detailId='',pendingImport=null,actionAfterNotice=null;

function toast(text,action='',fn=null) {
  clearTimeout(noticeTimer);
  actionAfterNotice=fn;
  notice.innerHTML=esc(text)+(action?button('toast-action',action):'');
  notice.classList.add('on');
  noticeTimer=setTimeout(()=>notice.classList.remove('on'),action?5500:3000);
}
function persist() {
  try {
    if(conflict||localStorage.getItem(KEY)!==stored) {
      conflict=true;
      toast('其他页面已更改收藏，本页更改未保存。请复制输入后刷新。','刷新',()=>location.reload());
      return false;
    }
    const data=JSON.stringify(db);
    if(data!==stored) {localStorage.setItem(KEY,data);stored=data;}
    return true;
  } catch {
    toast('写入失败，请检查浏览器存储空间或权限。本次更改未保存。');
    return false;
  }
}
function commit(change) {
  const backup=JSON.stringify(db);
  change();
  prepare(db);
  if(persist()) return true;
  db=JSON.parse(backup);
  return false;
}
function boot() {
  try {
    stored=localStorage.getItem(KEY);
    db=stored?restore(JSON.parse(stored)):fresh(true);
    render();
  } catch {
    main.innerHTML=`<div class="panel empty"><h2>无法加载本地收藏</h2><p>请允许浏览器使用本地存储，并检查数据格式。原有数据未被覆盖。</p>${stored?button('raw','下载原始数据','primary'):''}</div>`;
  }
}
function go(to) {
  modal.close();
  page=to;
  if(parsePage()!==to) history.pushState(null,'','#'+to);
  render(); window.scrollTo(0,0);
}
function header() {
  $('#header').innerHTML=`<div class="nav-wrap"><a class="brand" href="#today"><img src="art/mark.svg" width="39" height="39" alt="">回响</a>
  <nav>${Object.entries(headings).map(([key,name],n)=>`<a href="#${key}" ${key===page?'aria-current="page"':''}>${i(['sun','library','history'][n],19)}${name}</a>`).join('')}</nav>
  <div class="nav-tools">${button('search',i('search',17)+'<span>搜索</span>'+shortcut('K'),'search-trigger','aria-label="搜索收藏"')}
  ${button('add',i('plus',19)+'新建收藏','primary add-btn')}${ib('settings','settings','设置与数据')}</div></div>`;
}
function render() {
  const state=prepare(db);
  persist();
  document.title=`${headings[page]} · 回响`;
  header();
  const hasSamples=db.items.some(x=>x.sample),onlySamples=hasSamples&&db.items.every(x=>x.sample);
  const suffix=page==='today'?`<span class="date">${dateLabel(day())}<span>星期${'日一二三四五六'[new Date().getDay()]}</span></span>`:page==='library'?`<span class="count">${db.items.length}</span>`:'';
  const showSamples=hasSamples&&(onlySamples||page!=='today'||state.queue.some(x=>x.sample));
  main.innerHTML=`<div class="page-head"><div class="page-title"><h1>${headings[page]}</h1>${suffix}</div>
    ${showSamples?`<div class="examples">${i('info',16)}${onlySamples?'正在体验示例':'包含示例'}<span>·</span>${button('remove-samples','清除示例')}</div>`:''}</div>
    ${page==='today'?today(state):page==='library'?library():timeline()}`;
}
function today({queue,current,active,pending}) {
  const count=queue.filter(reviewedToday).length;
  const waiting=db.items.filter(x=>x.sample===(db.session.lane==='samples')&&x.due>day()).sort((a,b)=>a.due.localeCompare(b.due));
  return `<div class="dashboard"><div class="work">${active?reviewCard(active):complete(pending,waiting,count)}</div>
  <aside><section class="panel queue"><div class="row spread"><h2>今日队列</h2><span class="counter"><b>${count}</b> / ${queue.length}</span></div>
  <div class="progress" role="progressbar" aria-label="本组已回顾" aria-valuenow="${count}" aria-valuemax="${queue.length||1}"><div style="width:${count/(queue.length||1)*100}%"></div></div>
  <div class="queue-list">${queue.map(x=>{
    const isActive=x===active,done=x.due>day(),seen=reviewedToday(x);
    return button(done?'detail':'pick',thumb(x)+`<span class="row-info"><strong>${esc(shorten(hint(x),24))}</strong><small>${done?seen?'已回顾 · '+nextDate(x):'已推迟到明天':ago(x.at)+'收藏'}${db.session.lane==='mine'?badge(x):''}</small></span>`+
      (isActive?'<span class="playing" aria-label="回顾中"><b></b><b></b><b></b><b></b></span>':done?i(seen?'check':'clock'):i('right',16)),
      `queue-row ${isActive?'active':''} ${done?'finished':''}`,idOf(x)+(isActive?' aria-current="true"':''));
  }).join('')||`<div class="no-queue">${i('layers',30)}<p>${waiting.length?'今天没有到期的收藏':'还没有收藏'}</p><small>${waiting.length?'下次回顾：'+dateLabel(waiting[0].due):'新收藏会从这里开始回顾'}</small></div>`}</div>
  ${pending.length?`<small class="pending">还有 ${pending.length} 条待回顾，完成本组后可继续</small>`:''}</section>
  <section class="panel quick"><h2>${i('bolt',19)}快速收藏</h2><div class="quick-box"><textarea id="quick" aria-label="快速收藏原文" placeholder="粘贴一段摘录，或记下此刻的灵感…">${esc(db.quick)}</textarea><div class="row spread">${button('expand-add','补充线索或来源','link')}${button('quick',i('up',19),'send','aria-label="保存快速收藏" title="保存收藏（⌘ / Ctrl + 回车）"'+(!db.quick.trim()?' disabled':''))}</div></div></section>
  </aside></div>`;
}
function hero(x) {
  const prompt=hint(x);
  const last=lastReview(x);
  return `<div class="hero ${x.art} ${x.revealed?'compact':''}">
    <div class="cue-label">${i('spark',17)}${x.cue?'回忆线索':'原文开头'}${db.session.lane==='mine'?badge(x):''}</div>
    ${ib('menu','more','更多操作',idOf(x))}
    <h2 class="question ${Array.from(prompt).length>23?'long':''}">${esc(prompt)}</h2>
    <div class="hero-meta">${i('clock',15)}${ago(x.at)}收藏<span>·</span>${last?ago(last.at)+'回顾过':'首次回顾'}</div>
  </div>`;
}
function reviewCard(x) {
  const draft=`<textarea id="recall" data-id="${x.id}" aria-label="我的回想" placeholder="写下记得的要点，或只在心里想一想…">${esc(x.draft)}</textarea>`;
  if(!x.revealed) return `<article class="panel review">${hero(x)}<div class="review-body"><div class="row spread"><h2>${i('pencil',19)}你还记得什么？</h2><small id="saved">${x.draft?'草稿已保存':'选填'}</small></div>
  ${draft}<div class="row spread steps">${button('later',i('clock')+'明天再看','plain mute',idOf(x))}${button('reveal',i('eye',20)+'查看原文','primary reveal',idOf(x))}</div></div></article>`;
  const gaps=intervals(x.gap);
  return `<article class="panel review">${hero(x)}<div class="review-body compare">
    <div class="row spread"><h2>${i('book',20)}收藏原文</h2>${button('copy',i('copy',16)+'复制','plain mute',idOf(x))}</div>
    ${original(x)}
    <details ${x.draft?'open':''}><summary>我的回想${x.draft?'':'（可补写）'}</summary>${draft}</details>
    <div class="use-line">${button('use',i('pen')+'记下用法','link',idOf(x))}${x.notes.some(n=>n.type==='use')?button('detail','查看记录 '+i('right',14),'plain mute',idOf(x)):''}</div>
    <div class="rate"><div class="row spread"><h2>这次想起来了吗？</h2><small>选择下次回顾时间</small></div>
    <div class="options">${ratings.map((label,index)=>button('rate',`<strong>${label}</strong><span>${index===0?'明天':gaps[index]+' 天后'}</span>`,'option',idOf(x)+` data-index="${index}"`)).join('')}</div></div></div></article>`;
}
function complete(pending,waiting,count) {
  const empty=!db.items.length;
  return `<div class="panel finish"><div class="hero ridge"><div class="cue-label">${i(empty?'spark':'check')} ${empty?'从这里开始':'本组已结束'}</div><h2 class="question">${empty?'留住今天的灵感':count?'今天已回顾 '+count+' 条':'今天可以歇一歇了'}</h2><div class="hero-meta">${empty?'从一段值得记住的文字开始':pending.length?`还有 ${pending.length} 条等你回顾`:waiting.length?`下次回顾 · ${dateLabel(waiting[0].due)}`:'今天的队列已清空'}</div></div>
  <div class="review-body"><h2>${empty?'只需粘贴原文，无需整理':pending.length?'想继续吗？':'把回忆变成行动'}</h2>
  <p>${empty?'回响会用原文开头做线索。先试着回忆，再展开原文，按记忆程度安排下次见面。':pending.length?'每组最多再回顾 3 条。剩下的内容会留在队列里，随时可以回来。':'在收藏库里找到刚才的内容，记下一个具体的使用场景，或复制原文带到工作中去。'}</p>
  ${empty?button('add',i('plus')+'新建收藏','primary'):pending.length?button('continue','下一组 '+i('arrow'),'primary'):button('library',i('library')+'去收藏库','primary')}
  </div></div>`;
}
function original(x,q='') {
  const source= /^https?:\/\/[^\s]+$/i.test(x.source)?`<a href="${esc(x.source)}" target="_blank" rel="noopener noreferrer">${highlight(x.source,q)} ↗</a>`:highlight(x.source,q);
  return `<div class="original" tabindex="0">${highlight(x.text,q)}</div>${source?`<p class="source">来源 · ${source}</p>`:''}`;
}
function highlight(s,q) {
  const words=tokens(q);
  if(!words.length) return esc(s);
  const re=new RegExp('('+words.sort((a,b)=>b.length-a.length).map(w=>w.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('|')+')','giu');
  return s.split(re).map((part,n)=>n%2?`<mark>${esc(part)}</mark>`:esc(part)).join('');
}
function snippet(value) {
  const positions=tokens(query).map(w=>value.toLowerCase().indexOf(w)).filter(p=>p>=0);
  const start=positions.length?Math.max(0,Math.min(...positions)-20):0;
  return (start?'…':'')+highlight(shorten(value.slice(start),95),query);
}
function chips(opts,selected,action) {
  return `<div class="chips">${Object.entries(opts).map(([key,label])=>button(action,label,selected===key?'chip selected':'chip',`data-key="${key}" aria-pressed="${selected===key}"`)).join('')}</div>`;
}
function library() {
  return `<div class="controls"><label class="searchbar">${i('search',20)}<input id="search" type="search" maxlength="150" placeholder="搜索原文、线索、来源、回想或用法" aria-label="搜索收藏" value="${esc(query)}"></label>
  ${chips({all:'全部',due:'待回顾',used:'有用法',...(db.items.some(x=>x.sample)?{samples:'示例'}:{})},filter,'filter')}</div>
  <div id="results">${results()}</div>`;
}
function results() {
  const items=db.items.filter(x=>filter==='all'||(filter==='samples'&&x.sample)||(filter==='due'&&x.due<=day())||(filter==='used'&&x.notes.some(n=>n.type==='use')))
    .map(x=>({x,m:matches(x,query)})).filter(({m})=>m)
    .sort((a,b)=>b.m.score-a.m.score || a.x.sample-b.x.sample || b.x.at-a.x.at);
  if(!items.length) return `<section class="panel empty">${i('search',32)}<h2>${db.items.length?'没有符合条件的收藏':'还没有收藏'}</h2>${db.items.length?button('search','重置搜索条件','link'):button('add','新建收藏','primary')}</section>`;
  return `<div class="library-grid">${items.slice(0,limit).map(({x,m})=>`<article class="panel lib-card">
  <button class="open-item" data-act="detail" ${idOf(x)}><span class="row">${thumb(x)}<span class="row-info"><strong>${highlight(shorten(x.cue||x.text,32),query)}</strong><small>${ago(x.at)}收藏 ${badge(x)}${x.source?' · '+highlight(shorten(x.source,25),query):''}</small></span></span>
  <span class="preview">${m.field==='原文'?'':`<b>${m.field} · </b>`}${snippet(m.value)}</span></button>
  <div class="row spread card-bottom">${button('pick',i('calendar',16)+nextDate(x),'plain mute',idOf(x)+' title="现在回顾"')}<div class="row">${button('use',i('pen',16)+'记用法','link',idOf(x))}${ib('menu','more','更多操作',idOf(x))}</div></div></article>`).join('')}</div>
  ${items.length>limit?button('more-results',`加载更多（剩余 ${items.length-limit} 条）`,'secondary load'):''}`;
}
function time(at) {
  return dateLabel(day(at))+' '+new Date(at).toTimeString().slice(0,5);
}
function entry(n,q='') {
  return `<div class="log-entry"><div class="row spread"><b>${n.type==='use'?i('pen',16)+'用法':i('history',16)+'回顾 · '+ratings[n.rating]}</b><small>${time(n.at)}</small></div>
    ${n.type==='review'?`<small>当时的线索：${esc(n.cue)}</small>`:''}
    ${n.note?`<p>${highlight(n.note,q)}</p>`:''}</div>`;
}
function timeline() {
  const notes=db.items.flatMap(x=>x.notes.map(n=>({x,n}))).sort((a,b)=>b.n.at-a.n.at);
  const list=notes.filter(({n})=>logFilter==='all'||logFilter===n.type);
  return `<div class="controls">${chips({all:'全部记录',review:'回顾',use:'用法'},logFilter,'log-filter')}<span class="muted">共 ${list.length} 条</span></div>
  ${list.length?`<div class="feed">${list.slice(0,limit).map(({x,n})=>`<article class="panel log"><button class="row" data-act="detail" ${idOf(x)}>${thumb(x)}<strong>${title(x)}</strong>${badge(x)}${i('right',17)}</button>${entry(n)}</article>`).join('')}</div>
  ${list.length>limit?button('more-results','加载更多','secondary load'):''}`:`<div class="panel empty">${i('history',36)}<h2>这里会留下你的${logFilter==='use'?'用法':'回顾足迹'}</h2><p>完成回顾，或在收藏里记下一次用法，就能在这里找到。</p>${button('library','去收藏库','primary')}</div>`}`;
}
function show(name,label,html,extra='') {
  dialogName=name;
  modal.className=extra;
  modal.innerHTML=`<div class="modal-head"><h2 id="modal-title">${label}</h2>${ib('close','close','关闭')}</div><div class="modal-body">${html}</div>`;
  if(!modal.open) modal.showModal();
  modal.scrollTop=0;
  (modal.querySelector('[autofocus]')||modal.querySelector('.icon-btn')).focus({preventScroll:true});
}
function footer(confirm,action,cls='primary') {
  return `<div class="modal-foot">${button('close','取消','secondary')}${button(action,confirm,cls)}</div>`;
}
function edit(x,fromQuick=false) {
  show('edit',x?'编辑收藏':'新建收藏',`<form id="editor" ${x?idOf(x):''} data-quick="${fromQuick}">
    <label>原文 <span class="required">*</span><textarea name="text" required autofocus placeholder="粘贴文章片段、观点，或写下你的灵感…">${esc(x?.text??(fromQuick?db.quick:''))}</textarea></label>
    <label>回忆线索 <small>选填 · 留空时显示原文开头</small><textarea rows="2" name="cue" maxlength="65" placeholder="给未来的自己提个问题">${esc(x?.cue??'')}</textarea></label>
    <label>来源 <small>选填</small><input name="source" value="${esc(x?.source??'')}" placeholder="书名、作者、网址…"></label>
    ${x?`<p class="hint">${x.sample?'这是示例，清除示例时会一并删除。':''}修改原文不会改写以往的回想或重置日期。</p>`:'<p class="hint">保存后加入待回顾队列，仅存于此浏览器。</p>'}
    <div class="modal-foot">${button('close','取消','secondary')}<button class="primary" type="submit">${x?'保存修改':'保存收藏'}</button></div></form>`);
}
function menu(x) {
  show('menu',`收藏操作 ${badge(x)}`,`<div class="menu">${[['detail','book','查看详情'],['edit','pencil','编辑原文与线索'],['copy','copy','复制原文'],['delete','trash','删除收藏']].map(([a,ico,t])=>button(a,i(ico)+t,a==='delete'?'danger':'',idOf(x))).join('')}</div>`,'small-modal');
}
function detail(x) {
  detailId=x.id;
  const q=page==='library'?query:'';
  show('detail',`收藏详情 ${badge(x)}`,`<div class="row spread"><small>${time(x.at)} 收藏 · ${nextDate(x)}</small>${ib('menu','more','更多操作',idOf(x))}</div>
    <h3>${highlight(hint(x),q)}</h3>${original(x,q)}
    <div class="detail-actions">${button('copy',i('copy',16)+'复制原文','secondary',idOf(x))}${button('use',i('pen',16)+'记用法','secondary',idOf(x))}${button('pick','现在回顾','primary',idOf(x))}</div>
    ${x.draft?`<div class="log-entry"><b>回想草稿</b><p>${esc(x.draft)}</p></div>`:''}
    ${x.notes.map(n=>entry(n,q)).join('')}`,'wide');
}
function useNote(x) {
  const back=modal.open&&dialogName==='detail';
  show('use','记下用法',`<form id="usage" ${idOf(x)} data-back="${back}">${original(x)}
    <label>这条收藏能用在哪里？<textarea name="note" required autofocus placeholder="例如：下次周会讨论方案时，先问问这个决定能不能撤回。"></textarea></label>
    <p class="hint">单独收录在回顾足迹里，不改变回顾计划。${x.sample?'清除示例时，此记录也会删除。':''}</p>
    <div class="modal-foot">${button('close','取消','secondary')}<button class="primary">保存用法</button></div></form>`);
}
function settings() {
  show('settings','设置与数据',`<section class="settings"><h3>回顾规则</h3>
  <p>每天按到期先后取 3 条，完成后可以继续。不做的条目会留到下次。对照原文后，按记得多少选择间隔：没想起明天再看，有印象或记住了则逐步延长，最长 90 天。</p>
  <h3>本机数据</h3><p>${db.items.filter(x=>!x.sample).length} 条个人收藏，${db.items.filter(x=>x.sample).length} 条示例。数据只保存在当前浏览器，清理网站数据会丢失。建议定期导出备份。</p>
  ${button('export',i('download')+'导出备份（JSON）','secondary')}${button('import',i('upload')+'从备份恢复','secondary')}<input type="file" id="file" accept="application/json,.json" hidden>
  ${db.items.some(x=>x.sample)?button('remove-samples','清除示例','link'):''}${button('reset','清空所有数据','danger')}</section>`);
}
function ask(label,text,action,confirm) {
  show('confirm',label,`<p class="confirm-text">${esc(text)}</p>${footer(confirm,action,'destructive')}`,'small-modal');
}
function download(value) {
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([value],{type:'application/json'}));
  a.download=`回响-${day()}.json`;a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),3000);
}
function add(data,clearQuick) {
  const item=createItem({...data,art:arts[db.items.filter(x=>!x.sample).length%arts.length]});
  if(!commit(()=>{db.items.unshift(item);if(clearQuick)db.quick='';})) return;
  modal.close();query='';filter='all';render();
  const current=page==='today'&&db.session.focus===item.id;
  if(current) toast('已收藏，试着回想一下吧');
  else toast('已收藏，加入待回顾队列','现在回顾',()=>pick(item));
}
function pick(item) {
  const x=get(db,item.id);
  if(x&&commit(()=>focusItem(db,x))) go('today');
}
function resetView() {
  query='';filter=logFilter='all';limit=24;
  go('today');
}
function next(x,rating) {
  const before=structuredClone(x),oldQueue=structuredClone(db.session);
  if(!commit(()=>{
    if(rating===null) x.due=plus(day(),1);else review(x,rating);
  }))return;
  go('today');
  toast(rating===null?'已推迟到明天':'已回顾 · '+nextDate(x),'撤销',()=>{
    const obj=get(db,x.id);
    if(obj&&commit(()=>{
      Object.assign(obj,before);db.session=oldQueue;
    }))go('today');
  });
}
async function act(el) {
  const a=el.dataset.act,x=get(db,el.dataset.id);
  if(a==='toast-action') {notice.classList.remove('on');actionAfterNotice?.();return;}
  notice.classList.remove('on');
  switch(a) {
    case 'close':modal.close();break;
    case 'add':edit();break;
    case 'expand-add':edit(null,true);break;
    case 'quick':if(db.quick.trim())add({text:db.quick},true);break;
    case 'search':query='';filter='all';go('library');$('#search').focus();break;
    case 'library':query='';filter='all';go('library');break;
    case 'filter':filter=el.dataset.key;limit=24;render();break;
    case 'log-filter':logFilter=el.dataset.key;limit=24;render();break;
    case 'more-results':limit+=24;render();break;
    case 'settings':settings();break;
    case 'detail':detail(x);break;
    case 'edit':edit(x);break;
    case 'menu':menu(x);break;
    case 'use':useNote(x);break;
    case 'copy':
      try {await navigator.clipboard.writeText(x.text);modal.close();toast('已复制原文');}
      catch {show('copy','请手动复制原文',`<textarea readonly>${esc(x.text)}</textarea>`);modal.querySelector('textarea').select();}
      break;
    case 'pick':pick(x);break;
    case 'reveal':
      if(commit(()=>{x.revealed=true;})) {render();$('.compare').scrollIntoView({block:'nearest'});}
      break;
    case 'later':next(x,null);break;
    case 'rate':next(x,Number(el.dataset.index));break;
    case 'continue':
      if(commit(()=>{db.session=null;})) go('today');break;
    case 'delete':detailId=x.id;ask('删除这条收藏？','原文及关联的所有回想和用法都会被删除，无法撤销。','confirm-delete','确认删除');break;
    case 'confirm-delete':
      if(commit(()=>{db.items=db.items.filter(y=>y.id!==detailId);})) {modal.close();render();toast('已删除收藏');}break;
    case 'remove-samples':ask('清除所有示例？','示例及其回想、用法和编辑内容都会被移除。你的个人收藏不受影响。','confirm-samples','清除示例');break;
    case 'confirm-samples':
      if(commit(()=>{db.items=db.items.filter(y=>!y.sample);})) {modal.close();filter='all';render();toast('示例已清除');}break;
    case 'reset':ask('清空所有数据？','所有收藏、草稿和回顾足迹都将永久删除。此操作无法撤销，建议先导出备份。','confirm-reset','永久清空');break;
    case 'confirm-reset':if(commit(()=>{db=fresh();})) {resetView();toast('已清空所有数据');}break;
    case 'export':download(JSON.stringify(db,null,2));break;
    case 'raw':download(stored);break;
    case 'import':$('#file').click();break;
    case 'confirm-import':if(commit(()=>{db=pendingImport;})) {pendingImport=null;resetView();toast('已恢复备份');}break;
  }
}
document.addEventListener('click',e=>{
  const el=e.target.closest('[data-act]');
  if(el)act(el);
});
document.addEventListener('input',e=>{
  const el=e.target;
  if(el.id==='search') {query=el.value;limit=24;$('#results').innerHTML=results();}
  if(el.id==='quick') {
    db.quick=el.value;$('.send').disabled=!db.quick.trim();persist();
  }
  if(el.id==='recall') {
    get(db,el.dataset.id).draft=el.value;
    const saved=persist();
    if($('#saved'))$('#saved').textContent=!saved?'未保存':el.value?'草稿已保存':'选填';
  }
  if(el.hasAttribute('required'))el.setCustomValidity('');
});
modal.addEventListener('submit',e=>{
  e.preventDefault();
  const f=e.target,x=get(db,f.dataset.id);
  const data=Object.fromEntries(new FormData(f));
  const required=f.querySelector('[required]');
  if(!required.value.trim()) {required.setCustomValidity('请填写内容');required.reportValidity();return;}
  if(f.id==='editor') {
    if(!x)add(data,f.dataset.quick==='true');
    else if(commit(()=>{x.text=data.text.trim();x.cue=data.cue.trim();x.source=data.source.trim();})) {modal.close();render();toast('修改已保存');}
  } else if(commit(()=>{x.notes.unshift({at:Date.now(),type:'use',note:data.note.trim()});})) {
    modal.close();render();if(f.dataset.back==='true')detail(x);else toast('用法已保存到回顾足迹');
  }
});
modal.addEventListener('change',async e=>{
  if(e.target.id!=='file'||!e.target.files[0])return;
  try {
    pendingImport=restore(JSON.parse(await e.target.files[0].text()));
    ask('恢复备份？',`备份含 ${pendingImport.items.length} 条收藏，会替换当前全部数据。建议先导出当前备份。`,'confirm-import','替换并恢复');
  }catch {show('error','无法恢复','<p>不是有效的回响备份。当前数据未更改。</p>'+button('settings','返回设置','secondary'));}
});
document.addEventListener('keydown',e=>{
  if(e.isComposing||!(e.ctrlKey||e.metaKey))return;
  if(e.key.toLowerCase()==='k'&&!modal.open){e.preventDefault();$('.search-trigger').click();}
  if(e.key==='Enter'){
    if(modal.open&&modal.querySelector('form'))modal.querySelector('form').requestSubmit();
    else if(e.target.id==='quick')$('.send').click();
    else if(e.target.id==='recall')$('.reveal')?.click();
  }
});
window.addEventListener('hashchange',()=>{modal.close();page=parsePage();limit=24;render();window.scrollTo(0,0);});
window.addEventListener('storage',e=>{
  if(e.key!==KEY&&e.key!==null)return;
  if(modal.open||document.activeElement.matches('textarea,input')){conflict=true;persist();}
  else if(!conflict)boot();
});
function rollover() {
  if(!document.hidden&&!modal.open&&db?.session?.day!==day()&&!document.activeElement.matches('textarea,input'))render();
}
document.addEventListener('visibilitychange',rollover);
setInterval(rollover,30000);
boot();
