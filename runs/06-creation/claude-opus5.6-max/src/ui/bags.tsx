/** 全部锦囊：我收藏过，后来呢？ */
import { useEffect, useMemo, useRef, useState } from 'preact/hooks';
import { cueOf } from '../core/batch.ts';
import { dayOf, sayAgo } from '../core/day.ts';
import type { Bag } from '../core/types.ts';
import { bags, match, sayDue, today } from '../state.ts';
import { Badge, Link, Marked } from './bits.tsx';
import { why } from './matters.tsx';
import { Pouch } from './pouch.tsx';

type Filter = 'all' | 'used' | 'opened' | 'unopened' | 'rest';

const isUsed = (b: Bag): boolean => b.log.some((x) => x.k === 'use');
const isOpened = (b: Bag): boolean => b.log.some((x) => x.k === 'open');
const TEST: Record<Filter, (b: Bag) => boolean> = {
  all: () => true,
  used: isUsed,
  opened: (b) => isOpened(b),
  unopened: (b) => !isOpened(b) && !isUsed(b) && b.state === 'live',
  rest: (b) => b.state === 'rest',
};
const NAME: Record<Filter, string> = { all: '装过', used: '用上过', opened: '拆开想过', unopened: '还没拆过', rest: '放下了' };

const PAGE = 40;

export function BagsPage() {
  const [filter, setFilter] = useState<Filter>('all');
  const [q, setQ] = useState('');
  const [n, setN] = useState(PAGE);
  const end = useRef<HTMLDivElement>(null);
  const list = bags.value;
  const count = useMemo(() => Object.fromEntries((Object.keys(TEST) as Filter[]).map((k) => [k, list.filter(TEST[k]).length])) as Record<Filter, number>, [list]);

  const words = q.trim().toLowerCase().split(/\s+/).filter(Boolean);
  const shown = useMemo(() => {
    const base = list.filter(TEST[filter]);
    if (!words.length) return base.sort((a, b) => b.created - a.created).map((b) => ({ b, why: '', hit: [] as string[] }));
    const hay = (b: Bag) => `${b.when}\n${b.text}\n${b.from}\n${b.url}\n${b.log.map((x) => (x.k === 'note' ? x.text : '')).join('\n')}`.toLowerCase();
    const exact = base.filter((b) => words.every((w) => hay(b).includes(w))).sort((a, b) => b.created - a.created);
    const have = new Set(exact.map((b) => b.id));
    const ok = new Set(base.map((b) => b.id));
    const byId = new Map(base.map((b) => [b.id, b]));
    const near = match(q, have)
      .filter((h) => ok.has(h.id) && (h.level === 'sure' || (h.level === 'maybe' && !exact.length)))
      .slice(0, 6);
    return [...exact.map((b) => ({ b, why: '', hit: words })), ...near.map((h) => ({ b: byId.get(h.id)!, why: why(h, byId.get(h.id)!), hit: h.pairs.map((p) => p.theirs) }))];
  }, [list, filter, q]);

  useEffect(() => setN(PAGE), [filter, q]);
  useEffect(() => {
    if (!end.current) return;
    const io = new IntersectionObserver((es) => es.some((e) => e.isIntersecting) && setN((x) => x + PAGE), { rootMargin: '600px' });
    io.observe(end.current);
    return () => io.disconnect();
  }, [shown.length > n]);

  if (!list.length) {
    return (
      <main id="main" tabIndex={-1} class="page narrow">
        <h1>还没有锦囊</h1>
        <p class="lead">装进第一只，这里会记下它后来怎么样了。</p>
        <Link to="/add" class="btn main">
          装一只
        </Link>
      </main>
    );
  }
  const firstNear = shown.findIndex((x) => x.why);
  return (
    <main id="main" tabIndex={-1} class="page">
      <h1>我收藏过，后来呢？</h1>
      <div class="tally" role="group" aria-label="按后来筛选">
        {(Object.keys(TEST) as Filter[]).map((k) => (
          <button type="button" key={k} class={filter === k ? 'on' : ''} aria-pressed={filter === k} onClick={() => setFilter(k)}>
            <b>{count[k]}</b>
            <span>{NAME[k]}</span>
          </button>
        ))}
      </div>
      <input class="search" type="search" value={q} placeholder="还记得几个字，就写几个字" aria-label="找一只" onInput={(e) => setQ(e.currentTarget.value)} />
      {!shown.length && <p class="lead empty">{q ? '没有找到。换几个字，或者去“手头的事”里说说你要用它做什么。' : '这里还是空的。'}</p>}
      <ul class="bag-list">
        {shown.slice(0, n).map(({ b, why: reason, hit }, i) => (
          <li key={b.id}>
            {i === firstNear && <p class="note near-head">{firstNear ? '没写这几个字，但可能相关：' : '没有一字不差的，下面几只可能相关：'}</p>}
            <BagRow b={b} hit={hit} reason={reason} />
          </li>
        ))}
      </ul>
      {shown.length > n && <div ref={end} class="more" />}
    </main>
  );
}

function BagRow({ b, hit, reason }: { b: Bag; hit: string[]; reason: string }) {
  const flat = b.text.replace(/\s+/g, ' ');
  const at = hit.length ? Math.min(...hit.map((w) => flat.toLowerCase().indexOf(w)).filter((x) => x >= 0), Infinity) : 0;
  const from = Number.isFinite(at) && at > 60 ? at - 20 : 0;
  const cue = cueOf(b);
  return (
    <Link to={`/b/${b.id}`} class={`bag-row ${b.state === 'rest' ? 'is-rest' : ''}`}>
      <Pouch id={b.id} used={b.log.filter((x) => x.k === 'use').length} rest={b.state === 'rest'} />
      <span class="bag-main">
        {cue.kind === 'label' && (
          <span class="mine label">
            <Marked text={b.when} words={hit} />
          </span>
        )}
        <span class="original">
          {from ? '……' : ''}
          <Marked text={flat.slice(from, from + 150)} words={hit} />
        </span>
        {reason && <span class="note">{reason}</span>}
      </span>
      <span class="bag-side note">
        <Badge b={b} />
        <span>{sayAgo(dayOf(b.created), today.value)}装进来</span>
        <span>{b.state === 'rest' ? '放下了' : sayDue(b)}</span>
      </span>
    </Link>
  );
}
