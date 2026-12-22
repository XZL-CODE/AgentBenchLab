/**
 * 检验"手头的事 → 锦囊"对得准不准。
 * 用法： node test/bench/run.mjs <数据集.json> [词表.bin] [--show]
 *
 * dev.json 用来调参数；heldout.json 由另一方独立编写，定稿前没有看过，只用来报告结果。
 * 每套 100 条收藏、50 件事、14 件和收藏无关的事。相关与否由编写者一人标注，边界有主观性。
 */
import { readFileSync } from 'node:fs';
import { parseLexicon } from '../../src/core/lexicon.ts';
import { Matcher, TUNING } from '../../src/core/match.ts';

export function loadLexicon(file) {
  const b = readFileSync(file);
  return parseLexicon(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength));
}

export function evaluate(data, lex, tuning = TUNING, tap = true) {
  const m = new Matcher(lex, { ...TUNING, ...tuning });
  for (const it of data.items) m.put({ id: it.id, text: it.text, when: it.when ?? '', from: it.from ?? '', notes: [] });
  const rows = data.needs.map((n) => {
    const hits = m.query(n.text);
    const rel = new Set(n.relevant);
    const ok = new Set([...n.relevant, ...(n.partial ?? [])]);
    const first = hits.findIndex((h) => rel.has(h.id));
    const sure = hits.filter((h) => h.level === 'sure');
    return {
      n, hits, rank: first < 0 ? Infinity : first + 1,
      recall3: hits.slice(0, 3).filter((h) => rel.has(h.id)).length / rel.size,
      recall5: hits.slice(0, 5).filter((h) => rel.has(h.id)).length / rel.size,
      sure: sure.length, sureOk: sure.filter((h) => ok.has(h.id)).length,
      sureFound: sure.some((h) => rel.has(h.id)),
    };
  });
  // 模拟"点一个词"：只有当这个词真的写在对的那条里，才算人能认出来（偏乐观）
  const tapped = !tap ? [] : data.needs.map((n, i) => {
    const rel = new Set(n.relevant);
    let rank = rows[i].rank;
    for (const w of m.suggest(n.text)) {
      if (!data.items.some((it) => rel.has(it.id) && `${it.when ?? ''}${it.text}`.toLowerCase().includes(w))) continue;
      const k = m.query(n.text, new Set(), [w]).findIndex((h) => rel.has(h.id));
      if (k >= 0) rank = Math.min(rank, k + 1);
    }
    return rank;
  });
  const neg = (data.negatives ?? []).map((n) => ({ n, hits: m.query(n.text) }));
  const avg = (xs) => xs.reduce((a, b) => a + b, 0) / Math.max(1, xs.length);
  const summary = (r) => ({
    n: r.length,
    hit1: avg(r.map((x) => +(x.rank <= 1))), hit3: avg(r.map((x) => +(x.rank <= 3))), hit5: avg(r.map((x) => +(x.rank <= 5))),
    recall3: avg(r.map((x) => x.recall3)), recall5: avg(r.map((x) => x.recall5)), mrr: avg(r.map((x) => 1 / x.rank)),
    sureFound: avg(r.map((x) => +x.sureFound)), sureCount: avg(r.map((x) => x.sure)),
    surePrecision: r.reduce((a, x) => a + x.sureOk, 0) / Math.max(1, r.reduce((a, x) => a + x.sure, 0)),
  });
  const styles = {};
  for (const r of rows) (styles[r.n.style] ??= []).push(r);
  return {
    rows, neg, tapped: { hit1: avg(tapped.map((r) => +(r <= 1))), hit3: avg(tapped.map((r) => +(r <= 3))), hit5: avg(tapped.map((r) => +(r <= 5))) }, all: summary(rows),
    byStyle: Object.fromEntries(Object.entries(styles).map(([k, v]) => [k, summary(v)])),
    negatives: { n: neg.length, falseSure: avg(neg.map((x) => +x.hits.some((h) => h.level === 'sure'))), sureCount: avg(neg.map((x) => x.hits.filter((h) => h.level === 'sure').length)), anyCount: avg(neg.map((x) => x.hits.length)) },
  };
}

/** 收藏还不多的时候：每件事只放进相关的那几条，再随机凑够 size 条 */
export function early(data, lex, size) {
  let x = 20261222;
  const rnd = () => ((x = (x * 1103515245 + 12345) % 2147483648), x / 2147483648);
  const rows = [];
  const neg = [];
  data.needs.forEach((n, i) => {
    const keep = new Set(n.relevant);
    while (keep.size < size) keep.add(data.items[Math.floor(rnd() * data.items.length)].id);
    const partial = (n.partial ?? []).filter((p) => keep.has(p));
    const r = evaluate({ items: data.items.filter((it) => keep.has(it.id)), needs: [{ ...n, partial }], negatives: [data.negatives[i % data.negatives.length]] }, lex, TUNING, false);
    rows.push(r.rows[0]);
    neg.push(r.neg[0]);
  });
  const share = (a, f) => a.filter(f).length / a.length;
  const sure = rows.flatMap((r) => r.hits.filter((h) => h.level === 'sure').map((h) => r.n.relevant.includes(h.id) || r.n.partial.includes(h.id)));
  return { size, hit1: share(rows, (r) => r.rank <= 1), hit3: share(rows, (r) => r.rank <= 3), silent: share(rows, (r) => !r.hits.length), precise: share(sure, Boolean), falseSure: share(neg, (r) => r.hits.some((h) => h.level === 'sure')) };
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const [file, lexFile = new URL('../../public/lexicon.bin', import.meta.url).pathname] = process.argv.slice(2).filter((x) => !x.startsWith('--'));
  const data = JSON.parse(readFileSync(file, 'utf8'));
  const t = performance.now();
  const lex = loadLexicon(lexFile);
  const r = evaluate(data, lex);
  const ms = performance.now() - t;
  const pct = (x) => (x * 100).toFixed(0).padStart(4) + '%';
  console.log(`${file}：${data.items.length} 条收藏，${data.needs.length} 件事，${data.negatives.length} 件无关的事（${ms.toFixed(0)} ms）`);
  console.log('              件数  第1名  前3名  前5名  召回@3 召回@5  MRR   标"对得上"里命中 平均几条  其中靠谱');
  const line = (k, s) => console.log(k.padEnd(12), String(s.n).padStart(4), pct(s.hit1), ' ', pct(s.hit3), ' ', pct(s.hit5), ' ', pct(s.recall3), pct(s.recall5), ' ', s.mrr.toFixed(2), '     ', pct(s.sureFound), '       ', s.sureCount.toFixed(1), '     ', pct(s.surePrecision));
  line('全部', r.all);
  for (const [k, s] of Object.entries(r.byStyle)) line(k, s);
  console.log(`点选一个提示词之后（模拟，偏乐观）：第1名 ${pct(r.tapped.hit1).trim()}，前3名 ${pct(r.tapped.hit3).trim()}，前5名 ${pct(r.tapped.hit5).trim()}`);
  console.log(`本来就没有相关收藏的 ${r.negatives.n} 件事：误标"对得上"的占 ${pct(r.negatives.falseSure).trim()}，平均 ${r.negatives.sureCount.toFixed(1)} 条`);
  console.log('\n收藏还不多时（同一批事，收藏随机抽取）');
  for (const size of [10, 20, 40]) {
    const e = early(data, lex, size);
    console.log(`  ${size} 条收藏：排第 1 就对 ${pct(e.hit1).trim()}，前 3 条里有对的 ${pct(e.hit3).trim()}，一条都没给 ${pct(e.silent).trim()}；标为"对得上"的有 ${pct(e.precise).trim()} 确实相关或沾边；无关的事误标"对得上" ${pct(e.falseSure).trim()}`);
  }
  if (process.argv.includes('--show')) {
    const T = new Map(data.items.map((i) => [i.id, i]));
    for (const x of r.rows.filter((x) => x.rank > 3)) {
      console.log(`\n✗ [${x.n.style}] ${x.n.text}`);
      for (const id of x.n.relevant) { const h = x.hits.findIndex((h) => h.id === id); console.log(`   应有 #${h + 1 || '—'} ${id} ${T.get(id).when ? '〔' + T.get(id).when + '〕' : ''}${T.get(id).text.slice(0, 60)}`); }
      for (const h of x.hits.slice(0, 3)) console.log(`   给出 ${h.score.toFixed(2)} ${h.id} ${T.get(h.id).text.slice(0, 40)} ← ${h.pairs.map((p) => p.mine + (p.same ? '' : '≈' + p.theirs)).join(' ')}`);
    }
  }
}
