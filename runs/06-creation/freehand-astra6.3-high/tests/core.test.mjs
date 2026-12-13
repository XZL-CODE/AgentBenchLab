import test from 'node:test';
import assert from 'node:assert/strict';
import { day,plus,createItem,hint,intervals,review,prepare,matches,fresh,restore } from '../core.js';

test('按本地自然日跨月、闰日及跨年',()=>{
  assert.equal(plus('2024-02-28',1),'2024-02-29');
  assert.equal(plus('2026-12-31',1),'2027-01-01');
  assert.equal(plus('2027-03-01',-1),'2027-02-28');
});
test('线索不虚构原文，短文本不直接给出全部答案',()=>{
  for(const text of ['远行','🌲春山日暖','有些工作需要先退一步，才能看见真正的问题。']) {
    const h=hint(createItem({text}));
    assert.ok(h.endsWith('…')&&text.startsWith(h.slice(0,-1))&&h.slice(0,-1)!==text);
  }
  assert.equal(hint(createItem({text:'记录',cue:'我在哪里见过它？'})),'我在哪里见过它？');
});
test('个人队列与示例分离，每组 3 条；剩余条目和未完成草稿保留',()=>{
  const db=fresh(true);const samples=prepare(db).queue;
  assert.equal(samples.length,3);
  for(let n=1;n<=7;n++) db.items.push(createItem({text:'片段'+n,at:Date.now()+n}));
  const {queue,pending}=prepare(db);
  assert.ok(queue.every(x=>!x.sample));assert.equal(queue.length,3);assert.equal(pending.length,4);
  queue[1].draft='跨日草稿';review(queue[0],2);
  assert.equal(prepare(db).active,queue[1]);assert.equal(prepare(db,plus(day(),1)).active.draft,'跨日草稿');
});
test('记忆间隔按反馈增长、封顶，遗忘时回到一天',()=>{
  const x=createItem({text:'原文'});x.draft='我的联想';
  review(x,2);assert.equal(x.due,plus(day(),7));assert.equal(x.notes[0].note,'我的联想');
  review(x,2);assert.equal(x.gap,21);assert.equal(x.draft,'');
  assert.deepEqual(intervals(90),[1,30,90]);review(x,0);assert.equal(x.gap,1);
});
test('在长文末尾、来源和用法中查找，所有查询词均须匹配',()=>{
  const x=createItem({text:'长文。'.repeat(5000)+'夜航船',source:'古籍'});
  x.notes.push({type:'use',at:Date.now(),note:'讲座引言'});
  assert.equal(matches(x,'夜航船 古籍').field,'原文');assert.equal(matches(x,'引言').field,'用法');
  assert.equal(matches(x,'夜航船 西游记'),null);
});
test('备份完整往返并拒绝损坏的数据和重复标识',()=>{
  const db=fresh(true);prepare(db);review(db.items[0],1);db.quick='尚未提交';
  assert.deepEqual(restore(JSON.parse(JSON.stringify(db))),db);
  const broken=structuredClone(db);broken.items[0].due='2027-02-30';assert.throws(()=>restore(broken));
  db.items.push(db.items[0]);assert.throws(()=>restore(db));
});
