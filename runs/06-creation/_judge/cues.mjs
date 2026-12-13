import fs from 'node:fs';
const C = JSON.parse(fs.readFileSync('/home/user/AgentBenchLab/scenarios/06-creation/judge/corpus.json', 'utf8'));
C.push({ id: 'own', text: '评审会上先让最资浅的人发言，再轮到负责人。否则大家只会附和。上次我先说了结论，结果没有人提反对意见。' });
const c63 = await import('./apps/codex-astra6.3-high/memory.mjs');
const f62 = await import('./apps/freehand-astra6.2-high/src/model.js');
const f63 = await import('./apps/freehand-astra6.3-high/core.js');
for (const r of C) {
  const a = c63.clue(c63.createItem(r.text, '', ''));
  const b = f62.titleOf({ text: r.text, cue: '' });
  const c = f63.hint(f63.createItem({ text: r.text }));
  console.log(`${r.id}\n  c63: ${JSON.stringify(a)}\n  f62: ${JSON.stringify(b)}\n  f63: ${JSON.stringify(c)}`);
}
