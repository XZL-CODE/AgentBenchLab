/** 手头的事：说一件事，锦囊自己找上来；挑中的句子连同出处放进草稿，接着写 */
import { useEffect, useMemo, useRef, useState } from 'preact/hooks';
import { draftToMarkdown, draftToText } from '../core/backup.ts';
import { dayOf, daysBetween, sayAgo, sayDate } from '../core/day.ts';
import { likely, type Hit } from '../core/match.ts';
import { countChars, sentences } from '../core/text.ts';
import type { Bag, Block, Matter } from '../core/types.ts';
import {
  addMatter, bags, byId, changeMatter, deleteMatter, doneMatters, flushMatter, lexicon, lexiconFailed, match, matterQuery, matters,
  newId, now, openMatters, pickContext, putMatterBack, removeBlock, shortTitle, suggest, today, typeMatter, useQuote,
} from '../state.ts';
import { useKept } from '../kept.ts';
import { Area, ask, Badge, copyText, download, Link, Marked, Source, toast } from './bits.tsx';
import { Pouch } from './pouch.tsx';
import { go } from './router.ts';

const NONE: ReadonlySet<string> = new Set();

/* ---------- 找 ---------- */

export interface Finder {
  q: string;
  hits: Hit[];
  words: string[];
  plus: string[];
  toggle: (w: string) => void;
}

export function useFinder(text: string, skip: ReadonlySet<string> = NONE): Finder {
  const [q, setQ] = useState(text);
  const [plus, setPlus] = useState<string[]>([]);
  // 点词时说的是哪件事。换成另一件事以后，点过的词不能跟着过去
  const about = useRef('');
  useEffect(() => {
    const t = setTimeout(() => {
      if (!text.startsWith(about.current.slice(0, 6))) setPlus([]);
      setQ(text);
    }, 220);
    return () => clearTimeout(t);
  }, [text]);
  const key = [...skip].join();
  const hits = useMemo(() => match(q, skip, plus), [q, plus, key, bags.value, lexicon.value]);
  const words = useMemo(() => suggest(q, skip), [q, key, bags.value, lexicon.value]);
  return { q, hits, words, plus, toggle: (w) => {
      about.current = q;
      setPlus((p) => (p.includes(w) ? p.filter((x) => x !== w) : [...p, w]));
    } };
}

/** 为什么是它。只说看得见的事实，词在哪儿就说在哪儿，不评价有没有用 */
export function why(h: Hit, b: Bag): string {
  const spots: Record<string, string[]> = {};
  const inside = (s: string, w: string) => s.toLowerCase().includes(w);
  for (const { theirs: w } of h.pairs.filter((p) => p.same)) {
    const at = inside(b.text, w) ? '都提到' : inside(b.when, w) ? '签里写着' : inside(b.from, w) ? '出处里有' : '你后来添的话里有';
    (spots[at] ??= []).push(w);
  }
  const kin = h.pairs.filter((p) => p.kin).map((p) => `${p.mine} ≈ ${p.theirs}`);
  const near = h.pairs.filter((p) => !p.same && !p.kin).map((p) => `${p.mine} ≈ ${p.theirs}`);
  const bits = Object.entries(spots).map(([at, ws]) => `${at}：${ws.join('、')}`);
  if (kin.length) bits.push(`说的是一类事：${kin.join('，')}`);
  if (near.length) bits.push(`意思相近：${near.join('，')}`);
  return bits.join('；') || '说的事整体有点接近';
}

export function Results({ f, max, onUse, onNo }: { f: Finder; max: number; onUse: (b: Bag, quote: string) => void; onNo?: (b: Bag) => void }) {
  const [more, setMore] = useState(false);
  useEffect(() => setMore(false), [f.q]);
  if (lexiconFailed.value) return <p class="note warn">词表没有加载成功，暂时没法帮你找。刷新页面再试一次。</p>;
  if (!bags.value.length) return <p class="note">还没有锦囊。先装几只，再来说手头的事。</p>;
  if (!f.q.trim()) return null;
  if (!lexicon.value) return <p class="note">正在准备，稍等一两秒。</p>;
  const sure = f.hits.filter((h) => h.level === 'sure');
  const hint = sure.length ? [] : f.hits.filter(likely);
  // 点过词以后，确实和这个词有关的才算
  const picked = f.hits.filter((h) => h.pairs.some((p) => f.plus.includes(p.mine)));
  const main = f.plus.length ? picked : sure.length ? sure : hint;
  const side = f.hits.filter((h) => !main.includes(h)).slice(0, f.plus.length ? 3 : 6);
  const shown = main.slice(0, more ? 12 : max);
  // 对得上的不足三只时，把也许沾边的直接摆出来，免得要紧的那只藏在折叠里
  const extra = side.slice(0, more ? 6 : Math.max(0, 3 - shown.length));
  const hidden = main.length + side.length - shown.length - extra.length;
  const card = (h: Hit) => <HitCard key={h.id} h={h} onUse={onUse} {...(onNo ? { onNo } : {})} />;
  return (
    <div class="results">
      <p class="results-head" role="status">
        {f.plus.length
          ? `和「${f.plus.join('、')}」有关的`
          : sure.length
            ? `对得上的有 ${sure.length} 只`
            : hint.length
              ? `可能用得上的有 ${hint.length} 只，你看一眼`
              : side.length
                ? '没有明显对得上的。离得最近的是这几只，你看一眼'
                : '没有找到对得上的，不硬凑给你。换个说法，或者写具体一点再试。'}
      </p>
      {f.words.length + f.plus.length > 0 && (
        <div class="words">
          <span class="note">是不是在说</span>
          {[...new Set([...f.plus, ...f.words])].map((w) => (
            <button type="button" key={w} class={f.plus.includes(w) ? 'on' : ''} aria-pressed={f.plus.includes(w)} onClick={() => f.toggle(w)}>
              {w}
            </button>
          ))}
        </div>
      )}
      {shown.length > 0 && <ul class="hits">{shown.map(card)}</ul>}
      {extra.length > 0 && (
        <>
          {shown.length > 0 && <p class="note side-head">{extra.some((h) => h.level !== 'near') ? '也许沾边：' : '离得最近的，不一定有关：'}</p>}
          <ul class="hits faint">{extra.map(card)}</ul>
        </>
      )}
      {hidden > 0 && !more && (
        <button type="button" class="text" onClick={() => setMore(true)}>
          再看 {hidden} 只
        </button>
      )}
    </div>
  );
}

function HitCard({ h, onUse, onNo }: { h: Hit; onUse: (b: Bag, quote: string) => void; onNo?: (b: Bag) => void }) {
  const [all, setAll] = useState(false);
  const b = byId.value.get(h.id);
  if (!b) return null;
  const words = h.pairs.map((p) => p.theirs);
  const span = b.text.slice(h.span.start, h.span.end) || b.text.slice(0, 80);
  const whole = span.length >= b.text.trim().length;
  return (
    <li class="hit-card">
      <Link to={`/b/${b.id}`} class="hit-pouch" label="看这只锦囊">
        <Pouch id={b.id} used={b.log.filter((x) => x.k === 'use').length} />
      </Link>
      <div>
        {b.when && (
          <p class="mine label">
            <Marked text={b.when} words={words} />
          </p>
        )}
        {all ? (
          <p class="original pickable">
            {sentences(b.text).map((s, i, a) => (
              <span key={s.start}>
                {b.text.slice(i ? a[i - 1]!.end : 0, s.start).includes('\n') ? <br /> : b.text.slice(i ? a[i - 1]!.end : 0, s.start)}
                <button type="button" title="用这句" onClick={() => onUse(b, b.text.slice(s.start, s.end))}>
                  <Marked text={b.text.slice(s.start, s.end)} words={words} />
                </button>
              </span>
            ))}
          </p>
        ) : (
          <p class="original">
            {!whole && h.span.start > 0 && <span class="dots">…… </span>}
            <Marked text={span} words={words} />
            {!whole && h.span.end < b.text.length && <span class="dots"> ……</span>}
          </p>
        )}
        {(h.level !== 'near' || h.pairs.length > 0 || b.from || b.sample) && (
          <p class="note"><Badge b={b} />{[h.level === 'near' && !h.pairs.length ? '' : why(h, b), b.from && `出自 ${b.from}`].filter(Boolean).join('。')}</p>
        )}
        <div class="row tools">
          {all ? (
            <span class="note">点哪句，用哪句</span>
          ) : (
            <button type="button" class="btn small" onClick={() => onUse(b, span)}>
              用上这句
            </button>
          )}
          {!whole && (
            <button type="button" class="text" aria-expanded={all} onClick={() => setAll(!all)}>
              {all ? '收起' : '看全文'}
            </button>
          )}
          {onNo && (
            <button type="button" class="text" onClick={() => onNo(b)}>
              不相关
            </button>
          )}
        </div>
      </div>
    </li>
  );
}

const fileName = (m: Matter): string =>
  shortTitle(m, 20)
    .replace(/[\\/:*?"<>|…]/g, '')
    .replace(/^[.\s]+|[.\s]+$/g, '') || '草稿';

/** 说一件手头的事，边写边找 */
export function Need({ max = 3, autofocus = false }: { max?: number; autofocus?: boolean }) {
  const [text, setText] = useKept('need', '');
  const f = useFinder(text);
  const started = useRef(false);
  const start = (b?: Bag, quote?: string) => {
    if (!text.trim() || started.current) return;
    // 马上就要换页了，这一刻再点的不算
    started.current = true;
    const m = addMatter(text);
    if (b && quote) useQuote(m.id, b.id, quote);
    setText('');
    go(`/m/${m.id}`);
  };
  return (
    <div class="need">
      <Area
        class="mine"
        label="手头的事"
        placeholder="比如：同事总在下班前塞活给我，想推掉又怕伤和气"
        rows={3}
        max={260}
        value={text}
        onValue={setText}
        onSubmit={() => start()}
        autofocus={autofocus}
      />
      {text.trim() && (
        <>
          <Results f={f} max={max} onUse={start} />
          <div class="row end">
            <button type="button" class="btn" onClick={() => start()}>
              记成一件事，接着写
            </button>
          </div>
        </>
      )}
    </div>
  );
}

/* ---------- 列表 ---------- */

const quotes = (m: Matter): number => m.blocks.filter((b) => b.k === 'quote').length;
const written = (m: Matter): number => m.blocks.reduce((n, b) => n + (b.k === 'mine' ? countChars(b.text) : 0), 0);

export function MatterRow({ m }: { m: Matter }) {
  const using = new Set(m.blocks.flatMap((b) => (b.k === 'quote' ? [b.bag] : [])));
  const fresh = useMemo(
    () => (m.done ? 0 : match(matterQuery(m), new Set([...m.no, ...using])).filter((h) => h.level === 'sure').length),
    [m, bags.value, lexicon.value],
  );
  const idle = daysBetween(dayOf(m.updated), today.value);
  const bits = [!m.done && idle >= 14 ? `${idle} 天没动了，办完了就点“办完了”` : '', quotes(m) ? `用上了 ${quotes(m)} 句` : '', written(m) ? `写了 ${written(m)} 字` : '', fresh ? `还有 ${fresh} 只对得上` : ''].filter(Boolean);
  return (
    <Link to={`/m/${m.id}`} class="matter-row">
      <span class="mine">
        <Badge b={m} />
        {m.text.trim() || '（没写是什么事）'}
      </span>
      <span class="note">{m.done ? `${sayDate(dayOf(m.done), today.value)}办完` : ''}{m.done && bits.length ? '，' : ''}{bits.join('，') || (m.done ? '' : '还没动笔')}</span>
    </Link>
  );
}

export function MattersPage() {
  return (
    <main id="main" tabIndex={-1} class="page narrow">
      <h1>你手头有什么事？</h1>
      <p class="lead">写下正在忙的、正在想的，不用提炼关键词。用得上的锦囊会自己找上来。</p>
      <Need max={5} />
      {openMatters.value.length > 0 && (
        <section>
          <h2>还在办的</h2>
          {openMatters.value.map((m) => (
            <MatterRow m={m} key={m.id} />
          ))}
        </section>
      )}
      {doneMatters.value.length > 0 && (
        <details class="done-list">
          <summary>办完的 {doneMatters.value.length} 件</summary>
          {doneMatters.value.map((m) => (
            <MatterRow m={m} key={m.id} />
          ))}
        </details>
      )}
    </main>
  );
}

/* ---------- 一件事 ---------- */

export function MatterPage({ id }: { id: string }) {
  const m = matters.value.find((x) => x.id === id);
  const tail = m?.blocks[m.blocks.length - 1];
  const ghost = useMemo(() => newId(), [id, tail?.k === 'quote' ? tail.id : '']);
  const ends = useRef<HTMLTextAreaElement>(null);
  const using = m ? m.blocks.flatMap((b) => (b.k === 'quote' ? [b.bag] : [])) : [];
  const skip = new Set([...(m?.no ?? []), ...using]);
  const f = useFinder(m ? matterQuery(m) : '', skip);
  useEffect(() => () => flushMatter(), [id]);
  if (!m) {
    return (
      <main id="main" tabIndex={-1} class="page narrow">
        <h1>这件事不在了</h1>
        <Link to="/matters" class="btn main">
          看手头的事
        </Link>
      </main>
    );
  }
  const blocks: Block[] = !tail || tail.k === 'quote' ? [...m.blocks, { id: ghost, k: 'mine', text: '' }] : m.blocks;
  // 总是从最新的草稿出发，避免连续输入时用到上一次渲染的旧内容
  const current = (): Block[] => matters.value.find((x) => x.id === m.id)?.blocks ?? m.blocks;
  const write = (bid: string, text: string) => {
    const now_ = current();
    const has = now_.some((b) => b.id === bid);
    typeMatter(m.id, { blocks: has ? now_.map((b) => (b.id === bid && b.k === 'mine' ? { ...b, text } : b)) : [...now_, { id: bid, k: 'mine', text }] });
  };
  const move = (id_: string, by: number) =>
    changeMatter(m.id, (x) => {
      const next = [...x.blocks];
      const i = next.findIndex((b) => b.id === id_);
      if (i < 0) return {};
      const [b] = next.splice(i, 1);
      next.splice(i + by, 0, b!);
      return { blocks: next };
    });
  const put = (b: Bag, quote: string) => {
    useQuote(m.id, b.id, quote);
    setTimeout(() => ends.current?.focus(), 30);
  };
  const empty = !m.blocks.some((b) => b.k === 'quote' || b.text.trim());
  const finish = () => {
    flushMatter();
    changeMatter(m.id, { done: now() });
    const n = quotes(m);
    toast(n ? `办完了，用上了 ${n} 句以前的收藏` : '办完了', { name: '撤销', run: () => changeMatter(m.id, { done: 0 }) });
    go('/matters');
  };
  const remove = async () => {
    const v = await ask('删掉这件事？', '草稿会一起删掉。锦囊不受影响。', [{ name: '删掉', value: 'yes', look: 'danger' }]);
    if (v !== 'yes') return;
    const gone = deleteMatter(m.id);
    go('/matters');
    if (gone) toast('删掉了一件事', { name: '撤销', run: () => putMatterBack(gone) });
  };
  return (
    <main id="main" tabIndex={-1} class="page matter-page">
      <section class="desk">
        <h1 class="sr">手头的事：{shortTitle(m, 30)}</h1>
        <p class="note">
          <Badge b={m} />
          {m.done ? `${sayDate(dayOf(m.done), today.value)}办完` : `${sayAgo(dayOf(m.created), today.value)}记下的事`}
        </p>
        <Area class="mine title" label="这件事是什么" value={m.text} onValue={(text) => typeMatter(m.id, { text })} onBlur={flushMatter} />
        <div class="draft">
          {blocks.map((b, i) =>
            b.k === 'quote' ? (
              <figure class="quote" key={b.id}>
                <blockquote class="original">{b.text}</blockquote>
                <figcaption>
                  <Source from={b.from} url={b.url} />
                  <span class="row tools">
                    {byId.value.has(b.bag) && (
                      <Link to={`/b/${b.bag}`} class="text">
                        看原文
                      </Link>
                    )}
                    {i > 0 && (
                      <button type="button" class="text" onClick={() => move(b.id, -1)}>
                        上移
                      </button>
                    )}
                    {i < m.blocks.length - 1 && (
                      <button type="button" class="text" onClick={() => move(b.id, 1)}>
                        下移
                      </button>
                    )}
                    <button type="button" class="text" onClick={() => toast('拿掉了一句引文', { name: '撤销', run: removeBlock(m.id, b.id) })}>
                      拿掉
                    </button>
                  </span>
                </figcaption>
              </figure>
            ) : (
              <Area
                key={b.id}
                {...(i === blocks.length - 1 ? { inputRef: ends } : {})}
                class="mine words"
                label="你自己的话"
                placeholder={empty ? '从这里开始写。写着写着，找上来的锦囊会跟着换。' : blocks[i - 1]?.k === 'quote' ? '这句话放到这件事里，意味着什么？' : ''}
                value={b.text}
                onValue={(t) => write(b.id, t)}
                onBlur={() => {
                  flushMatter();
                  const left = current();
                  const at = left.findIndex((x) => x.id === b.id);
                  const cur = left[at];
                  if (cur?.k === 'mine' && !cur.text.trim() && at < left.length - 1) changeMatter(m.id, (x) => ({ blocks: x.blocks.filter((y) => y.id !== b.id || (y.k === 'mine' && !!y.text.trim())) }));
                }}
              />
            ),
          )}
        </div>
        <div class="row tools bottom">
          <button type="button" class="btn" disabled={empty} onClick={() => void copyText(draftToText(m)).then((ok) => toast(ok ? '草稿复制好了，引文带着出处' : '复制没成功，请手动选中复制'))}>
            复制草稿
          </button>
          <button type="button" class="btn" disabled={empty} onClick={() => download(`${fileName(m)}.md`, draftToMarkdown(m), 'text/markdown')}>
            存成文件
          </button>
          {m.done ? (
            <button type="button" class="btn" onClick={() => changeMatter(m.id, { done: 0 })}>
              重新打开
            </button>
          ) : (
            <button type="button" class="btn main" onClick={finish}>
              办完了
            </button>
          )}
          <button type="button" class="text danger" onClick={() => void remove()}>
            删掉
          </button>
        </div>
      </section>
      <aside class="found" aria-label="用得上的锦囊">
        <h2>找上来的锦囊</h2>
        <Results
          f={f}
          max={5}
          onUse={put}
          onNo={(b) => {
            changeMatter(m.id, (x) => ({ no: [...x.no, b.id] }));
            toast('这件事里不再出现它', { name: '撤销', run: () => changeMatter(m.id, (x) => ({ no: x.no.filter((y) => y !== b.id) })) });
          }}
        />
        {using.length > 0 && <p class="note">已经用上的 {new Set(using).size} 只不再重复列出。</p>}
      </aside>
    </main>
  );
}

/* ---------- 从一只锦囊出发 ---------- */

/** 放进某件手头的事。不离开当前页面 */
export function UseMenu({ b, quote }: { b: Bag; quote: string }) {
  const [text, setText] = useState('');
  const box = useRef<HTMLDetailsElement>(null);
  const near = pickContext.value.related.get(b.id);
  const list = openMatters.value.slice(0, 6);
  const put = (m: Matter) => {
    useQuote(m.id, b.id, quote);
    if (box.current) box.current.open = false;
    setText('');
    toast(`放进「${shortTitle(m)}」了`, { name: '去写', run: () => go(`/m/${m.id}`) });
  };
  const fresh = () => {
    if (text.trim()) put(addMatter(text));
  };
  return (
    <details class="use-menu" ref={box}>
      <summary>用到手头的事</summary>
      <p class="note">会放进草稿的是：「{quote.length > 60 ? `${quote.slice(0, 60)}……` : quote}」</p>
      {list.map((m) => (
        <button type="button" key={m.id} class="use-item" onClick={() => put(m)}>
          <span class="mine">{shortTitle(m, 24)}</span>
          {near?.id === m.id && <span class="note">对得上</span>}
        </button>
      ))}
      <div class="row">
        <Area class="mine line" label="新的一件事" placeholder={list.length ? '或者写一件新的事' : '写一件手头的事'} enter value={text} onValue={(v) => setText(v.replace(/\n/g, ''))} onSubmit={fresh} />
        <button type="button" class="btn" disabled={!text.trim()} onClick={fresh}>
          放进去
        </button>
      </div>
    </details>
  );
}
