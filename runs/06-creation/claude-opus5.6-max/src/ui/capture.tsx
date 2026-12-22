/** 装一只：贴原文，写（或不写）什么时候拆 */
import { useMemo, useRef, useState } from 'preact/hooks';
import { MODE_NAME, onlyLink, plans, readSource, safeUrl, splitsByDefault, type SplitPlan } from '../core/batch.ts';
import { addDays, dayOf, daysBetween, sayAgo, sayAhead, sayDate, type Day } from '../core/day.ts';
import { countChars, sentences, tidy } from '../core/text.ts';
import { explainWhen, readWhen } from '../core/when.ts';
import type { Bag } from '../core/types.ts';
import { useKept } from '../kept.ts';
import { addBags, byId, changeBag, lexicon, match, pickContext, sayDue, setWhen, today, trouble, type Added } from '../state.ts';
import { Area, Badge, copyText, Link, submitKey, toast } from './bits.tsx';
import { Pouch } from './pouch.tsx';
import { hush } from './router.ts';

export interface Starter {
  text: string;
  when: string;
  from: string;
  url: string;
  /** 出处栏是用户自己写的，或从网页带来的，不再自动去认 */
  touched: boolean;
  /** 说过"这不是日子" */
  plain?: boolean;
}

const EMPTY: Starter = { text: '', when: '', from: '', url: '', touched: false };

/**
 * 要不要问一句"分开装吗"。明确用分隔线或序号隔开的才算；
 * 只有空行的，要每段都短才问，否则多半就是一篇文章，不打扰。
 */
function looksLikeMany(text: string): SplitPlan[] {
  if (text.length < 16) return [];
  return plans(text)
    .filter((p) => {
      if (p.mode === 'rule' || p.mode === 'kindle' || p.mode === 'weread' || p.mode === 'list') return true;
      const n = p.items.map((i) => countChars(i.text));
      return p.items.length >= 3 && Math.max(...n) <= 140 && n.reduce((a, b) => a + b, 0) / n.length <= 80;
    })
    .slice(0, 1);
}

/**
 * 写了时间就说清楚理解成了哪天，理解错了可以一点就改；写的是处境，就说明它怎么出来。
 * base：这行签是哪天写的，"下周三"要从那天算起
 */
export function WhenNote({ when, base = today.value, plain, onPlain }: { when: string; base?: Day; plain?: boolean; onPlain?: (v: boolean) => void }) {
  const t = readWhen(when, base);
  const flip = (v: boolean, name: string) =>
    onPlain && (
      <button type="button" class="text tiny" onMouseDown={(e) => e.preventDefault()} onClick={() => onPlain(v)}>
        {name}
      </button>
    );
  if (t && plain) return <p class="note">不当日子看。你说起手头类似的事时，它就会出来。{flip(false, '还是当日子')}</p>;
  if (t?.kind === 'on' && t.day < today.value) return <p class="note">你写的日子是 {sayDate(t.day, today.value)}，已经过了。</p>;
  if (t) return <p class="note good">看懂了时间：{explainWhen(t, today.value)}。{flip(true, '这不是日子')}</p>;
  if (when.trim()) return <p class="note">你说起手头类似的事时，它就会出来。</p>;
  return <p class="note">写你会用到它的那个处境，或者一个日子。也可以不写。</p>;
}

export function Capture({ slot = 'compose', big = false, autofocus = false, title, onAgain }: { slot?: string; big?: boolean; autofocus?: boolean; title?: string; onAgain?: () => void }) {
  const [d, setD] = useKept<Starter>(slot, EMPTY);
  const [split, setSplit] = useState<number | null>(null);
  const [done, setDone] = useState<Added | null>(null);
  const [busy, setBusy] = useState(false);
  const textRef = useRef<HTMLTextAreaElement>(null);
  const latest = useRef(d);
  latest.current = d;
  // 以最新值为底合并，不能用这次渲染时的旧值：连着改两栏时，后一次会把前一次冲掉
  const edit = (patch: Partial<Starter>) => {
    latest.current = { ...latest.current, ...patch };
    setD(latest.current);
  };
  const touched = d.touched;

  const found = useMemo(() => readSource(d.text), [d.text]);
  const ways = useMemo(() => looksLikeMany(d.text), [d.text]);
  const from = touched ? d.from : d.from || found.from;
  const url = touched ? d.url : d.url || found.url;
  const chosen = split ?? (splitsByDefault(ways[0]) ? 0 : -1);
  const way = chosen >= 0 ? ways[chosen] : undefined;

  // 界面要等下一次重绘才会变灰，同一刻连点两下得靠它挡住
  const saving = useRef(false);
  const save = async () => {
    if (saving.current) return;
    if (!d.text.trim() && !url) {
      textRef.current?.focus();
      return;
    }
    saving.current = true;
    setBusy(true);
    // 从正文里挪走的出处，必须确实落在了出处栏里；没接住就原样留在正文，宁可重复也不丢
    const caught = (found.from !== '' || found.url !== '') && from.includes(found.from) && (!found.url || url === found.url);
    const text = (caught ? found.text : tidy(d.text)) || url;
    const items = way
      ? way.items.map((it) => ({ text: it.text, from: it.from || (touched ? d.from : ''), url: it.url || (touched ? d.url : ''), when: d.when, plain: !!d.plain }))
      : [{ text, from: from.trim(), url: safeUrl(url), when: d.when, plain: !!d.plain }];
    const r = await addBags(items);
    saving.current = false;
    setBusy(false);
    if (!r.ok) return;
    setD(EMPTY);
    hush();
    setDone(r);
  };

  if (done) {
    return (
      <Packed
        result={done}
        onMore={() => {
          hush();
          setSplit(null);
          setDone(null);
          onAgain?.();
        }}
      />
    );
  }

  const link = onlyLink(d.text) || (!d.text.trim() && !!url);
  return (
    <form
      class={`capture ${big ? 'big' : ''}`}
      onSubmit={(e) => {
        e.preventDefault();
        void save();
      }}
    >
      {title && <h2>{title}</h2>}
      <Area
        inputRef={textRef}
        class="original"
        label="想留住的原文"
        placeholder="贴进一段想留住的话"
        rows={big ? 5 : 3}
        max={big ? 420 : 300}
        value={d.text}
        onValue={(text) => {
          setSplit(null);
          edit({ text });
        }}
        onSubmit={() => void save()}
        autofocus={autofocus}
      />
      {ways.length > 0 && (
        <fieldset class="ways">
          <legend class="sr">装成几只</legend>
          <label>
            <input type="radio" name="split" checked={chosen < 0} onChange={() => setSplit(-1)} />
            装成一只
          </label>
          {ways.map((w, i) => (
            <label key={w.mode}>
              <input type="radio" name="split" checked={chosen === i} onChange={() => setSplit(i)} />
              {MODE_NAME[w.mode]}分开，装成 {w.items.length} 只
            </label>
          ))}
        </fieldset>
      )}
      <div class="field">
        <label for={big ? 'when-big' : 'when'}>什么时候拆</label>
        <div>
          <Area
            id={big ? 'when-big' : 'when'}
            class="mine line"
            label="什么时候拆"
            placeholder="比如：下次要拒绝别人的时候"
            enter
            value={d.when}
            onValue={(v) => edit({ when: v.replace(/\n/g, ''), ...(v.trim() ? {} : { plain: false }) })}
            onSubmit={() => void save()}
          />
          <WhenNote when={d.when} plain={!!d.plain} onPlain={(plain) => edit({ plain })} />
        </div>
      </div>
      {(d.text.trim() || from || url) && !way && (
        <div class="field">
          <label for={big ? 'from-big' : 'from'}>出处</label>
          <div>
            <input
              id={big ? 'from-big' : 'from'}
              class="line"
              value={from}
              placeholder="书名、作者、谁说的（可以不写）"
              onInput={(e) => edit({ from: e.currentTarget.value, url, touched: true })}
            />
            {url && <p class="note link">链接：{url}</p>}
            {!touched && (found.from || found.url) && <p class="note">出处是从你贴的内容里认出来的，不对就改。</p>}
          </div>
        </div>
      )}
      {link && <p class="note warn">这里只有链接，没有正文。原网页以后可能打不开，最好再贴一句打动你的话。</p>}
      {trouble.value && (
        <p class="note warn" role="alert">
          没能存进浏览器：{trouble.value}。字还在上面，先复制一份，免得丢。
          <button type="button" class="text" onClick={() => void copyText(d.text).then((ok) => toast(ok ? '复制好了' : '复制没成功，请手动选中复制'))}>
            复制原文
          </button>
        </p>
      )}
      <div class="row end">
        <span class="hint">{submitKey}</span>
        <button type="submit" class="btn main" disabled={busy || (!d.text.trim() && !url)}>
          {way ? `装进 ${way.items.length} 只` : '装进去'}
        </button>
      </div>
    </form>
  );
}

/** 装好以后。东西已经存住了，下面的都可以不做 */
export function Packed({ result, onMore }: { result: Added; onMore: () => void }) {
  const all = [...result.added, ...result.again];
  if (all.length > 1 || result.twins) return <PackedMany result={result} onMore={onMore} />;
  const b = byId.value.get(all[0]?.id ?? '');
  if (!b) return null;
  return <PackedOne b={b} again={result.again.length > 0} onMore={onMore} />;
}

function PackedOne({ b, again, onMore }: { b: Bag; again: boolean; onMore: () => void }) {
  const [when, setW] = useState('');
  const [plain, setPlain] = useState(false);
  const sign = () => {
    if (when.trim()) void setWhen(b.id, when, plain);
  };
  const spans = useMemo(() => sentences(b.text), [b.text]);
  const long = spans.length >= 3 && countChars(b.text) >= 90;
  const echoes = useMemo(
    () => match(`${b.when}\n${b.text}`.slice(0, 800), new Set([b.id])).filter((h) => h.margin >= 0.4).slice(0, 2),
    [b.id, lexicon.value],
  );
  const matter = pickContext.value.related.get(b.id);
  const popup = window.opener !== null || window.name === 'jinnang';
  const first = daysBetween(dayOf(b.created), today.value);
  return (
    <div class="packed" role="status">
      <div class="packed-head">
        <Pouch id={b.id} class="settle" />
        <div>
          <h3>{again ? '又遇见一次' : '装好了'}</h3>
          <p>
            {again ? `这段话你${first > 0 ? sayAgo(dayOf(b.created), today.value) : '今天刚'}装过，没有重复装，只记了一笔。` : ''}
            {b.due > addDays(today.value, 2) ? `${sayDate(b.due, today.value)}来找你（${sayAhead(b.due, today.value)}）。` : `${sayDue(b)}。`}
          </p>
          {b.when && <p class="mine label">{b.when}</p>}
        </div>
      </div>
      {!b.when && (
        <div class="field">
          <label for="when-late">什么时候拆</label>
          <div>
            <div class="row">
              <Area id="when-late" class="mine line" label="什么时候拆" placeholder="想到了就写，想不到就算了" enter value={when} onValue={(v) => setW(v.replace(/\n/g, ''))} onSubmit={sign} onBlur={sign} />
              <button type="button" class="btn" disabled={!when.trim()} onClick={sign}>
                写上
              </button>
            </div>
            {when.trim() && <WhenNote when={when} plain={plain} onPlain={setPlain} />}
          </div>
        </div>
      )}
      {long && <PickLine b={b} />}
      {matter && (
        <p class="tip">
          和手头的「{matter.title}」对得上。<Link to={`/m/${matter.id}`}>去看看</Link>
        </p>
      )}
      {echoes.length > 0 && (
        <div class="echo">
          <p class="note">你以前装过相关的：</p>
          {echoes.map((h) => {
            const o = byId.value.get(h.id)!;
            return (
              <Link to={`/b/${o.id}`} class="echo-item" key={o.id}>
                <Pouch id={o.id} />
                <span>
                  <span class="original">{o.text.slice(h.span.start, h.span.end)}</span>
                  <span class="note">
                    <Badge b={o} />
                    {sayAgo(dayOf(o.created), today.value)}装进来
                  </span>
                </span>
              </Link>
            );
          })}
        </div>
      )}
      <div class="row end">
        {popup && (
          <button type="button" class="btn" onClick={() => window.close()}>
            关掉这个窗口
          </button>
        )}
        <button type="button" class="btn main" onClick={onMore}>
          再装一只
        </button>
      </div>
    </div>
  );
}

function PackedMany({ result, onMore }: { result: Added; onMore: () => void }) {
  return (
    <div class="packed" role="status">
      <div class="packed-row">
        {result.added.slice(0, 7).map((b) => (
          <Pouch id={b.id} key={b.id} class="settle" />
        ))}
      </div>
      <h3>装好了 {result.added.length} 只</h3>
      {result.again.length > 0 && <p>另有 {result.again.length} 条以前装过，没有重复装，只记了一笔“又遇见”。</p>}
      {result.twins > 0 && <p>有 {result.twins} 条和这一批里别的一模一样，只装了一只。</p>}
      <p>不用整理。它们排着队，每天来几只，不会一起涌上来。现在就能试试：说一件手头的事，看哪几只用得上。</p>
      <div class="row end">
        <button type="button" class="btn" onClick={onMore}>
          接着装
        </button>
        <Link to="/matters" class="btn main">
          说说手头的事
        </Link>
      </div>
    </div>
  );
}

/** 点一下最打动你的那句。原文不变，只记住位置 */
export function PickLine({ b, title = '哪一句最打动你？点一下，可以不点' }: { b: Bag; title?: string }) {
  const spans = useMemo(() => sentences(b.text), [b.text]);
  const on = (s: number, e: number) => b.marks.some((m) => m[0] === s && m[1] === e);
  return (
    <div class="pickline">
      <p class="note">{title}</p>
      <p class="original">
        {spans.map((s, i) => {
          const gap = b.text.slice(i ? spans[i - 1]!.end : 0, s.start);
          const cur = on(s.start, s.end);
          return (
            <span key={s.start}>
              {gap.includes('\n') ? <br /> : gap}
              <button
                type="button"
                class={cur ? 'on' : ''}
                aria-pressed={cur}
                onClick={() => void changeBag(b.id, { marks: cur ? b.marks.filter((m) => m[0] !== s.start) : [...b.marks, [s.start, s.end] as [number, number]].sort((x, y) => x[0] - y[0]) })}
              >
                {b.text.slice(s.start, s.end)}
              </button>
            </span>
          );
        })}
      </p>
    </div>
  );
}
