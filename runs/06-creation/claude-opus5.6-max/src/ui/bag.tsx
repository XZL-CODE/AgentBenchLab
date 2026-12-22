/** 单只锦囊：原文、签、后来 */
import { useState } from 'preact/hooks';
import { safeUrl } from '../core/batch.ts';
import { tidy } from '../core/text.ts';
import { dayOf, sayDate } from '../core/day.ts';
import type { Bag, Later } from '../core/types.ts';
import { readWhen } from '../core/when.ts';
import { keep, useKept } from '../kept.ts';
import { byId, changeBag, deleteBag, matters, now, putBack, restBag, sayDue, setWhen, today, wakeBag } from '../state.ts';
import { Area, ask, Badge, copyText, Link, Source, toast } from './bits.tsx';
import { PickLine, WhenNote } from './capture.tsx';
import { UseMenu } from './matters.tsx';
import { CueText, quoteOf, SlipText } from './open.tsx';
import { Pouch } from './pouch.tsx';
import { go } from './router.ts';

export function WhenEdit({ b }: { b: Bag }) {
  const [v, setV] = useKept(`when:${b.id}`, b.when);
  const [plain, setPlain] = useState(!!b.plain);
  const dirty = v.trim() !== b.when;
  // 写完点别处就算写好了，不用专门去点按钮
  const save = () => {
    if (dirty) void setWhen(b.id, v, plain && !!v.trim()).then((ok) => ok && toast(v.trim() ? '签写好了' : '签去掉了'));
    keep(`when:${b.id}`, undefined);
  };
  // 字没动，只是说"这不是日子"：当场就算数
  const flip = (p: boolean) => {
    setPlain(p);
    if (!dirty) void setWhen(b.id, b.when, p).then((ok) => ok && toast(p ? '好，不当日子看了' : '好，按日子来'));
  };
  const base = dirty || b.plain ? today.value : (b.whenDay ?? dayOf(b.created));
  return (
    <div class="when-edit">
      <label class="note" for={`w-${b.id}`}>
        什么时候拆
      </label>
      <div class="row">
        <Area id={`w-${b.id}`} class="mine line" label="什么时候拆" placeholder="下次什么时候想看到它？" enter value={v} onValue={(x) => setV(x.replace(/\n/g, ''))} onSubmit={save} onBlur={save} />
        {dirty && (
          <button type="button" class="btn" onClick={save}>
            写上
          </button>
        )}
      </div>
      {v.trim() && (dirty || readWhen(v, base)) && <WhenNote when={v} base={base} plain={plain} onPlain={flip} />}
    </div>
  );
}

/** 改了原文以后，没被改到的重点句仍然标着 */
function follow(b: Bag, text: string): [number, number][] {
  const out: [number, number][] = [];
  for (const [s, e] of b.marks) {
    const line = b.text.slice(s, e);
    const at = text.indexOf(line);
    if (at >= 0) out.push([at, at + line.length]);
  }
  return out.sort((x, y) => x[0] - y[0]);
}

export function BagPage({ id }: { id: string }) {
  const b = byId.value.get(id);
  const [editing, setEditing] = useKept<{ text: string; from: string; url: string } | null>(`edit:${id}`, null);
  const [picking, setPicking] = useState(false);
  const [note, setNote] = useKept(`note:${id}`, '');
  if (!b) {
    return (
      <main id="main" tabIndex={-1} class="page narrow">
        <h1>这只锦囊不在了</h1>
        <Link to="/bags" class="btn main">
          看全部
        </Link>
      </main>
    );
  }
  const used = b.log.filter((x) => x.k === 'use').length;
  const remove = async () => {
    const v = await ask('删掉这只锦囊？', '原文和它的“后来”都会删掉。已经写进草稿的引文不受影响。只是不想再看到它的话，选“放下”就够了。', [{ name: '删掉', value: 'yes', look: 'danger' }]);
    if (v !== 'yes') return;
    const gone = await deleteBag(b.id);
    go('/bags');
    if (gone) toast('删掉了一只', { name: '撤销', run: () => putBack(gone) });
  };
  const save = () => {
    if (!editing) return;
    const text = tidy(editing.text);
    // 原文改过才留下"改过原文"的记录；重点句还在的话，跟着挪到新位置
    void changeBag(
      b.id,
      { text, from: editing.from.trim(), url: safeUrl(editing.url), ...(text === b.text ? {} : { marks: follow(b, text) }) },
      text === b.text ? [] : [{ t: now(), k: 'edit', was: b.text }],
    );
    setEditing(null);
  };
  const addNote = () => {
    if (!note.trim()) return;
    void changeBag(b.id, {}, [{ t: now(), k: 'note', text: note.trim() }]);
    setNote('');
  };
  return (
    <main id="main" tabIndex={-1} class="page bag-page">
      <h1 class="sr">
        锦囊：<CueText b={b} />
      </h1>
      <div>
        <article class="slip">
          {editing === null ? (
            <SlipText b={b} />
          ) : (
            <>
              <Area class="original" label="原文" value={editing.text} onValue={(text) => setEditing({ ...editing, text })} max={600} autofocus />
              <div class="field edit-field">
                <label for="edit-from">出处</label>
                <input id="edit-from" class="line" value={editing.from} placeholder="书名、作者、谁说的" onInput={(e) => setEditing({ ...editing, from: e.currentTarget.value })} />
                <label for="edit-url">链接</label>
                <div>
                  <input id="edit-url" class="line" value={editing.url} placeholder="https://" onInput={(e) => setEditing({ ...editing, url: e.currentTarget.value })} />
                  {editing.url.trim() && !safeUrl(editing.url) && <p class="note warn">这不是一个能打开的网址，要以 http 开头。</p>}
                </div>
              </div>
              <div class="row end">
                <button type="button" class="btn" onClick={() => setEditing(null)}>
                  不改了
                </button>
                <button type="button" class="btn main" disabled={!editing.text.trim() || (!!editing.url.trim() && !safeUrl(editing.url))} onClick={save}>
                  保存修改
                </button>
              </div>
            </>
          )}
          <footer>
            <Source from={b.from} url={b.url} />
            <span class="row tools">
              <button type="button" class="text" onClick={() => void copyText(b.text).then((ok) => toast(ok ? '原文复制好了' : '复制没成功，请手动选中复制'))}>
                复制
              </button>
              <button type="button" class="text" aria-expanded={picking} onClick={() => setPicking(!picking)}>
                {b.marks.length ? '改重点句' : '点出重点句'}
              </button>
              {editing === null && (
                <button type="button" class="text" onClick={() => setEditing({ text: b.text, from: b.from, url: b.url })}>
                  修改
                </button>
              )}
            </span>
          </footer>
        </article>
        {picking && <PickLine b={b} title="点一句，标成最打动你的；再点一下取消" />}
      </div>
      <aside class="after">
        <div class="after-head">
          <Pouch id={b.id} used={used} rest={b.state === 'rest'} />
          <p>
            <Badge b={b} />
            {b.state === 'rest' ? '已经放下，不再主动来。手头有相关的事时仍然找得到。' : `${sayDue(b)}。`}
          </p>
        </div>
        <WhenEdit key={b.when} b={b} />
        <UseMenu b={b} quote={quoteOf(b)} />
        <h2>后来</h2>
        <ol class="later">
          <li>
            <time>{sayDate(dayOf(b.created), today.value)}</time>
            <span>装进来</span>
          </li>
          {b.log.map((x, i) => (
            <li key={i}>
              <time>{sayDate(dayOf(x.t), today.value)}</time>
              <LaterLine x={x} />
            </li>
          ))}
        </ol>
        <div class="row">
          <Area class="mine line" label="添一句" placeholder="添一句现在的想法" enter value={note} onValue={(v) => setNote(v.replace(/\n/g, ''))} onSubmit={addNote} />
          {note.trim() && (
            <button type="button" class="btn" onClick={addNote}>
              记下
            </button>
          )}
        </div>
        <div class="row tools">
          <Link to={`/open/${b.id}`} class="text">
            现在拆一次
          </Link>
          {b.state === 'rest' ? (
            <button type="button" class="text" onClick={() => wakeBag(b.id)}>
              重新拿起
            </button>
          ) : (
            <button type="button" class="text" onClick={() => toast('放下了，不再主动来', { name: '撤销', run: restBag(b.id) })}>
              放下
            </button>
          )}
          <button type="button" class="text danger" onClick={() => void remove()}>
            删掉
          </button>
        </div>
      </aside>
    </main>
  );
}

function LaterLine({ x }: { x: Later }) {
  switch (x.k) {
    case 'open':
      return (
        <span>
          拆开，{x.ok ? '想起来了' : '没想起来'}
          {x.guess && (
            <>
              。当时想到的是<span class="mine">「{x.guess}」</span>
            </>
          )}
        </span>
      );
    case 'note':
      return <span class="mine">{x.text}</span>;
    case 'use': {
      const alive = matters.value.some((m) => m.id === x.matter);
      return (
        <span>
          <span class="stamp">用</span>
          {alive ? <Link to={`/m/${x.matter}`}>{x.title}</Link> : x.title}
        </span>
      );
    }
    case 'again':
      return <span>又遇见一次</span>;
    case 'when':
      return (
        <span>
          换了签，原来写的是<span class="mine">「{x.was}」</span>
        </span>
      );
    case 'edit':
      return x.was ? (
        <details class="before">
          <summary>改过原文，看原来的</summary>
          <p class="original">{x.was}</p>
        </details>
      ) : (
        <span>改过原文</span>
      );
    case 'rest':
      return <span>放下了</span>;
    case 'wake':
      return <span>重新拿起</span>;
  }
}
