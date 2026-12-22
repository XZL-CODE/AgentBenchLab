/** 拆一只：先看外面的签，想一想，再打开 */
import { useEffect, useMemo, useRef, useState } from 'preact/hooks';
import { cueOf } from '../core/batch.ts';
import { dayOf, sayAgo, sayAhead } from '../core/day.ts';
import { afterOpen, afterSkip, whyToday } from '../core/schedule.ts';
import type { Bag } from '../core/types.ts';
import { bookFor, byId, changeBag, lexicon, now, openBag, pickContext, restBag, shared, skipBag, today, todays } from '../state.ts';
import { keep, useKept } from '../kept.ts';
import { Area, Badge, composing, Link, Marked, Source, toast } from './bits.tsx';
import { UseMenu } from './matters.tsx';
import { Pouch } from './pouch.tsx';
import { glide, go, swap } from './router.ts';
import { WhenEdit } from './bag.tsx';

export function CueText({ b }: { b: Bag }) {
  const c = cueOf(b);
  if (c.kind === 'label') return <span class="mine">{c.text}</span>;
  if (c.kind === 'link') return <span class="cue-link">一个链接：{c.text}</span>;
  return (
    <span class="cue-head">
      开头是「<span class="original">{c.text}</span>……」
    </span>
  );
}

const nextOne = (id: string): string | null => {
  const t = todays.value;
  return t?.picks.find((x) => x !== id && !t.done.includes(x)) ?? null;
};

export function OpenPage({ id }: { id: string }) {
  const b = byId.value.get(id);
  const [stage, setStage] = useState<'shut' | 'open'>('shut');
  const [kept_, setKept] = useKept(`open:${id}`, { guess: '', note: '' });
  const { guess, note } = kept_;
  const setGuess = (v: string) => setKept({ guess: v, note });
  const setNote = (v: string) => setKept({ guess, note: v });
  // 打开的那一刻定格：后面的操作会改变它，但这一页要继续显示当时的样子
  const held = useRef<Bag | null>(null);
  if (stage === 'shut') held.current = b ?? null;
  const next = nextOne(id);
  // 写了感想却没点按钮就离开，也要替他留下
  const settled = useRef(false);
  const loose = useRef('');
  loose.current = settled.current ? '' : note.trim();
  useEffect(
    () => () => {
      if (loose.current) void changeBag(id, {}, [{ t: now(), k: 'note', text: loose.current }]);
      keep(`open:${id}`, undefined);
    },
    [id],
  );
  const both = useMemo(() => shared(guess, held.current?.text ?? ''), [guess, stage, lexicon.value]);

  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if (composing(e) || (e.target as HTMLElement).closest('input,textarea,button,a,dialog')) return;
      if (stage === 'shut' && (e.key === 'Enter' || e.key === ' ')) {
        e.preventDefault();
        reveal();
      }
    };
    addEventListener('keydown', key);
    return () => removeEventListener('keydown', key);
  });

  if (!b) {
    return (
      <main id="main" tabIndex={-1} class="page narrow">
        <h1>这只锦囊不在了</h1>
        <p>可能已经被删掉。</p>
        <Link to="/" class="btn main">
          回到今天
        </Link>
      </main>
    );
  }
  const reveal = () => glide(() => setStage('open'));
  /** 处理完去下一只，并留一个反悔的机会 */
  const leave = (said: string, settle: () => () => void) => {
    if (settled.current) return;
    // 感想已经随这次一起记下，离开时不要再记一遍
    settled.current = true;
    loose.current = '';
    const undo = settle();
    toast(said, {
      name: '撤销',
      run: () => {
        undo();
        go(`/open/${id}`);
      },
    });
    go(next ? `/open/${next}` : '/');
  };
  const finish = (ok: boolean) => {
    const due = (ok ? kept : lost).due;
    leave(`${ok ? '想起来了' : '没想起来也没关系'}，它${sayAhead(due, today.value)}再来`, () => openBag(b.id, ok, guess, note));
  };
  const t = todays.value;
  const place = t && t.picks.includes(id) ? `今天第 ${t.picks.indexOf(id) + 1} 只，共 ${t.picks.length} 只` : '多拆一只';
  const kept = afterOpen(b, true, today.value, bookFor(id));
  const lost = afterOpen(b, false, today.value, bookFor(id));

  if (stage === 'shut') {
    return (
      <main id="main" tabIndex={-1} class="ritual shut">
        <p class="place">{place}</p>
        <div class="hang big">
          <Pouch follow id={b.id} used={b.log.filter((x) => x.k === 'use').length} class="hero" />
        </div>
        <h1 class="cue">
          <CueText b={b} />
        </h1>
        <p class="note">
          <Badge b={b} />
          {sayAgo(dayOf(b.created), today.value)}装进来。{whyToday(b, pickContext.value)}。
        </p>
        <div class="recall">
          <Area
            class="mine"
            label="先想想里面写了什么"
            placeholder="先想想里面写了什么。记得几个字就写几个字，也可以只在心里想。"
            rows={2}
            max={200}
            enter
            autofocus={matchMedia('(pointer: fine)').matches}
            value={guess}
            onValue={setGuess}
            onSubmit={reveal}
          />
        </div>
        <div class="row center">
          {b.state === 'rest' ? (
            <Link to={`/b/${b.id}`} class="btn">
              先不拆
            </Link>
          ) : (
            <button type="button" class="btn" onClick={() => leave(`今天先不拆，它${sayAhead(afterSkip(b, today.value, bookFor(id)).due, today.value)}再来`, () => skipBag(b.id))}>
              今天先不拆
            </button>
          )}
          <button type="button" class="btn main" onClick={reveal}>
            拆开
          </button>
        </div>
      </main>
    );
  }

  const shown = held.current ?? b;
  return (
    <main id="main" tabIndex={-1} class="ritual opened">
      <h1 class="sr">
        拆开了：<CueText b={shown} />
      </h1>
      <p class="place">{place}</p>
      <div class="opened-grid">
        <Slip b={shown} words={both} />
        <aside class="after">
          {guess.trim() && (
            <div class="yours">
              <p class="note">你刚才想到的</p>
              <p class="mine">
                <Marked text={guess.trim()} words={both} />
              </p>
              <p class="note">{both.length ? `和原文对上的：${both.join('、')}` : '没找到和原文相同的词，对照着看看。'}</p>
            </div>
          )}
          <div class="after-head">
            <Pouch follow id={b.id} open used={b.log.filter((x) => x.k === 'use').length} />
            <p class="mine label">{b.when || <span class="note">还没写什么时候拆</span>}</p>
          </div>
          {!shown.when && <WhenEdit b={b} />}
          <Area
            class="mine"
            label="现在再看，想到什么"
            placeholder="现在再看，想到什么？可以不写"
            rows={2}
            max={240}
            value={note}
            onValue={setNote}
          />
          <p class="ask-line">刚才想起来了吗？</p>
          <div class="verdict">
            <button type="button" class="btn main" onClick={() => finish(true)}>
              想起来了<small>{sayAhead(kept.due, today.value)}再来</small>
            </button>
            <button type="button" class="btn main" onClick={() => finish(false)}>
              没想起来<small>{sayAhead(lost.due, today.value)}再来</small>
            </button>
            <button
              type="button"
              class="btn"
              onClick={() => leave('放下了，不再主动来', () => restBag(b.id, note.trim() ? [{ t: now(), k: 'note', text: note.trim() }] : []))}
            >
              放下<small>不再主动来</small>
            </button>
          </div>
          <UseMenu b={b} quote={quoteOf(shown)} />
          {!t?.picks.includes(id) && (
            <button type="button" class="text" onClick={() => swap(`/b/${b.id}`)}>
              不记这次，去看这只的详情
            </button>
          )}
        </aside>
      </div>
    </main>
  );
}

/** 默认拿哪句去用：点过的句子优先，否则整段；太长就取第一段 */
export function quoteOf(b: Bag): string {
  const m = b.marks[0];
  if (m) return b.text.slice(m[0], m[1]);
  if (b.text.length <= 160) return b.text;
  return b.text.split(/\n+/)[0]!;
}

/** 纸条：原文一字不改。你刚才想起的词，会在原文里标出来 */
function Slip({ b, words }: { b: Bag; words: string[] }) {
  return (
    <article class="slip">
      <SlipText b={b} words={words} />
      <footer>
        <Source from={b.from} url={b.url} />
        <span class="note">
          <Badge b={b} />
          {dayOf(b.created).replaceAll('-', '.')} 装进来
        </span>
      </footer>
    </article>
  );
}

export function SlipText({ b, words = [] }: { b: Bag; words?: string[] }) {
  const parts: { s: string; on: boolean }[] = [];
  let at = 0;
  for (const [s, e] of b.marks) {
    if (s < at) continue;
    if (s > at) parts.push({ s: b.text.slice(at, s), on: false });
    parts.push({ s: b.text.slice(s, e), on: true });
    at = e;
  }
  if (at < b.text.length) parts.push({ s: b.text.slice(at), on: false });
  const size = b.text.length < 60 ? 'short' : b.text.length > 20_000 ? 'long huge' : b.text.length > 400 ? 'long' : '';
  return (
    <p class={`original slip-text ${size}`}>
      {parts.map((p, i) => (p.on ? <span class="touched" key={i}><Marked text={p.s} words={words} /></span> : <Marked key={i} text={p.s} words={words} />))}
    </p>
  );
}
