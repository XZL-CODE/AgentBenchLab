// All schedule keys are local calendar days, not UTC timestamps or 24-hour durations.
export function day(at = Date.now()) {
  const d = new Date(at);
  return [d.getFullYear(), String(d.getMonth()+1).padStart(2,'0'), String(d.getDate()).padStart(2,'0')].join('-');
}
export function plus(key, n) {
  const d = new Date(key+'T12:00:00');
  d.setDate(d.getDate()+n);
  return day(d);
}
export function dateLabel(key) {
  const [y,m,d] = key.split('-').map(Number);
  return `${y === new Date().getFullYear()?'':y+' 年 '}${m} 月 ${d} 日`;
}
export function ago(at, now=day()) {
  const days = Math.round((Date.parse(now)-Date.parse(day(at)))/86400000);
  return days===0?'今天':days===1?'昨天':days>1 && days<30?`${days} 天前`:dateLabel(day(at));
}
export const arts = ['ridge','tide','grove'];
export const ratings = ['没想起','有印象','记住了'];
export const intervals = gap => [1, Math.min(30, Math.max(3, Math.round(gap*1.5))), Math.min(90,Math.max(7,gap*3))];
export const shorten = (s,len) => {
  const chars=Array.from(s.trim().replace(/\s+/g,' '));
  return chars.slice(0,len).join('')+(chars.length>len?'…':'');
};
// Only quote actual contiguous text. No model, paraphrasing or inferred attribution.
export function hint(item) {
  if (item.cue) return item.cue;
  const text = item.text.replace(/\s+/g,' ');
  const chars = Array.from(text);
  if(chars.length < 2) return '这次收藏了哪个字或符号？';
  const len = Math.max(1, Math.min(29, Math.floor(chars.length*.52)));
  const prefix = chars.slice(0,len).join('');
  const clause = prefix.match(/^.{5,}[。！？，；：,;:!?]/u);
  return (clause?.[0] || prefix).trimEnd()+'…';
}
export function createItem({text,cue='',source='',art='ridge',at=Date.now(),sample=false}) {
  return {id:crypto.randomUUID(),text:text.trim(),cue:cue.trim(),source:source.trim(),art,at,sample,
    due:day(),gap:0,draft:'',revealed:false,notes:[]};
}
export function fresh(withExamples=false) {
  const items=withExamples?[
    ['为什么散步时，\n灵感更容易出现？','一直盯着问题时，我的思路常在同一个圈里打转。出去走走，把注意力分给树影、脚步声和迎面吹来的风，原本不相干的想法反而有机会碰到一起。\n\n下次写不下去，就带着一个具体的问题，出门走十五分钟。先不听播客，也不急着找答案。','散步随笔',3],
    ['如何做出更好的决策？','遇到犹豫不决的事，先问：这扇门能不能往回走？\n\n可逆的决定，可以先做一个成本很低的尝试，把结果当成信息。难以逆转的决定，才值得慢下来，多找几个反对的理由。','工作手记',5],
    ['怎样让新习惯坚持下去？','不要只给新习惯定一个目标，还要给它找一个已经存在的起点。\n\n比如，把“每天读书”换成“早上冲好第一杯咖啡，就在餐桌前读两页书”。旧动作结束，正好是新动作的开始。','日常观察',7]
  ].map(([cue,text,source,age],i)=>createItem({cue,text,source,art:arts[i],sample:true,at:+new Date(plus(day(),-age)+'T08:00:00')})):[];
  return {version:1,items,session:null,quick:''};
}
export const get = (db,id) => db.items.find(x=>x.id===id);
export const lastReview = (x) => x.notes.find(n=>n.type==='review');
export function prepare(db, now=day()) {
  const lane = db.items.some(x=>!x.sample)?'mine':'samples';
  if (db.session?.day!==now || db.session.lane!==lane) db.session={day:now, lane, ids:[],focus:null};
  const s=db.session;
  s.ids=s.ids.filter(id=>get(db,id));
  const pending=db.items.filter(x=>(x.sample===(lane==='samples')) && x.due<=now && !s.ids.includes(x.id))
    .sort((a,b)=>a.due.localeCompare(b.due) || Number(!!b.draft||b.revealed)-Number(!!a.draft||a.revealed) || (lane==='mine'?a.at-b.at:b.at-a.at));
  s.ids.push(...pending.splice(0,Math.max(0,3-s.ids.length)).map(x=>x.id));
  const queue=s.ids.map(id=>get(db,id));
  const current=queue.filter(x=>x.due<=now);
  if (!current.some(x=>x.id===s.focus)) s.focus=current[0]?.id??null;
  return {queue,current,active:get(db,s.focus),pending};
}
export function focusItem(db,x) {
  prepare(db);
  const s=db.session;
  // An intentional early review replaces the previous plan, only for this item.
  x.due=day();
  if (!s.ids.includes(x.id)) s.ids.push(x.id);
  s.focus=x.id;
}
export function review(x,rating,at=Date.now()) {
  const gap=intervals(x.gap)[rating];
  x.notes.unshift({type:'review',at,gap,rating,note:x.draft.trim(),cue:hint(x)});
  x.gap=gap;
  x.due=plus(day(at),gap);
  x.revealed=false;
  x.draft='';
}
export const tokens = (q) => [...new Set(q.trim().toLowerCase().split(/\s+/).filter(Boolean))];
export function matches(x,query) {
  const words=tokens(query);
  if (!words.length) return {score:0,field:'原文',value:x.text};
  const fields=[['原文',x.text],['线索',x.cue],['来源',x.source],...x.notes.map(n=>[n.type==='use'?'用法':'回想',n.note])];
  const found=new Set();
  let best={score:0};
  for(const [field,value] of fields) {
    const lowered=value.toLowerCase();
    const hits=words.filter(w=>lowered.includes(w));
    for(const w of hits) found.add(w);
    const score=hits.length*10 + Number(lowered.startsWith(words[0]));
    if(score>best.score) best={score,field,value};
  }
  return found.size===words.length?best:null;
}
// Validate imported data and rebuild the session instead of trusting arbitrary IDs in UI state.
export function restore(data) {
  if(data?.version!==1 || !Array.isArray(data.items) || typeof data.quick!=='string') throw Error();
  const seen=new Set();
  const time=t=>Number.isSafeInteger(t)&&t>0&&t<1e14;
  for (const x of data.items) {
    if(!/^[a-z0-9-]{1,64}$/i.test(x.id)||typeof x.id!=='string'||seen.has(x.id)||!arts.includes(x.art)||
      ![x.text,x.cue,x.source,x.draft,x.due].every(v=>typeof v==='string')||!x.text.trim()||
      typeof x.revealed!=='boolean'||typeof x.sample!=='boolean'||!time(x.at)||
      !/^\d{4}-\d{2}-\d{2}$/.test(x.due)||plus(x.due,0)!==x.due||
      !Number.isInteger(x.gap)||x.gap<0||x.gap>90||!Array.isArray(x.notes)) throw Error();
    seen.add(x.id);
    for(const n of x.notes) {
      if(!time(n.at)||typeof n.note!=='string'||!['review','use'].includes(n.type)||
        (n.type==='review'&&(![0,1,2].includes(n.rating)||typeof n.cue!=='string'||!Number.isInteger(n.gap)||n.gap<1||n.gap>90))) throw Error();
    }
  }
  const s=data.session;
  if(!s||!Array.isArray(s.ids)||s.ids.some(id=>!seen.has(id))||new Set(s.ids).size!==s.ids.length) data.session=null;
  return data;
}
