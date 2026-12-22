/** 一次倒进来：把以前攒的收藏拆成一只只 */
import { useMemo, useRef, useState } from 'preact/hooks';
import { MODE_NAME, plans, readBookmarks, readSource, type Draft } from '../core/batch.ts';
import { decodeText, notText } from '../core/decode.ts';
import { countChars } from '../core/text.ts';
import { useKept } from '../kept.ts';
import { addBags, type Added } from '../state.ts';
import { Area, Link, toast } from './bits.tsx';
import { Packed } from './capture.tsx';
import { go, hush } from './router.ts';

const MAX_BYTES = 8_000_000;

export function PourPage() {
  const [text, setText] = useKept('pour', '');
  const [links, setLinks] = useState<Draft[]>([]);
  const [mode, setMode] = useState(0);
  const [off, setOff] = useState<ReadonlySet<number>>(new Set());
  const [done, setDone] = useState<Added | null>(null);
  const [busy, setBusy] = useState(false);
  const saving = useRef(false);
  const [over, setOver] = useState(false);
  const ways = useMemo(() => plans(text), [text]);
  const items: Draft[] = links.length ? links : (ways[mode]?.items ?? (countChars(text) >= 2 ? [readSource(text)] : []));
  const on = items.filter((_, i) => !off.has(i));

  const read = async (files: FileList | null | undefined) => {
    const f = files?.[0];
    if (!f) return;
    if (f.size > MAX_BYTES) {
      toast('文件超过 8 MB，先拆小一点再试');
      return;
    }
    if (/\.json$/i.test(f.name)) {
      toast('JSON 备份请到“数据”里导入', { name: '去导入', run: () => go('/data') });
      return;
    }
    const buf = await f.arrayBuffer();
    const bad = notText(buf);
    const body = bad ? '' : decodeText(buf);
    if (bad || body.includes('\0')) {
      toast(bad || '这个文件里不是文字，读不出来');
      return;
    }
    if (!body.trim()) {
      toast('这个文件是空的');
      return;
    }
    // 已经贴了一些还没装，不能被文件悄悄盖掉
    const was = text;
    if (was.trim()) toast('换成了文件里的内容', { name: '换回刚才贴的', run: () => (setLinks([]), setMode(0), setOff(new Set()), setText(was)) });
    else if (files!.length > 1) toast(`一次收一个文件，先收了「${f.name}」`);
    setOff(new Set());
    setMode(0);
    if (/\.html?$/i.test(f.name) || /^\s*<!DOCTYPE NETSCAPE-Bookmark/i.test(body)) {
      const found = readBookmarks(body);
      if (!found.length) toast('这个网页文件里没有找到书签');
      setLinks(found);
      setText('');
    } else {
      setLinks([]);
      setText(body.trim());
    }
  };

  const pour = async () => {
    if (saving.current) return;
    saving.current = true;
    setBusy(true);
    const r = await addBags(on, true);
    saving.current = false;
    setBusy(false);
    if (!r.ok) {
      toast('没能存进浏览器，内容还在这一页');
      return;
    }
    hush();
    setText('');
    setLinks([]);
    setDone(r);
    scrollTo(0, 0);
  };

  if (done) {
    return (
      <main id="main" tabIndex={-1} class="page narrow">
        <Packed
          result={done}
          onMore={() => {
            setDone(null);
            setText('');
            setLinks([]);
            setOff(new Set());
          }}
        />
      </main>
    );
  }
  return (
    <main id="main" tabIndex={-1}
      class={`page narrow pour ${over ? 'is-over' : ''}`}
      onDragOver={(e) => {
        e.preventDefault();
        setOver(true);
      }}
      onDragLeave={() => setOver(false)}
      onDrop={(e) => {
        e.preventDefault();
        setOver(false);
        void read(e.dataTransfer?.files);
      }}
    >
      <h1>一次倒进来</h1>
      <p class="lead">把以前攒的收藏整段贴进来，自动拆成一条条。不用分类，也不用逐条起名字。</p>
      {!links.length && (
        <Area
          class="original"
          label="以前攒的收藏"
          placeholder={'一条一段，中间空一行；或者一行一条。\n\n带序号的清单、用 --- 隔开的笔记、Kindle 标注、微信读书的划线也认得。'}
          rows={8}
          max={360}
          value={text}
          onValue={(v) => {
            setText(v);
            setMode(0);
            setOff(new Set());
          }}
        />
      )}
      <p class="note">
        或者
        <label class="file">
          选一个文件
          <input type="file" accept=".txt,.md,.markdown,.html,.htm,.csv,text/plain,text/html" onChange={(e) => void read(e.currentTarget.files)} />
        </label>
        ：文本、Markdown，或浏览器导出的书签（书签里只有标题和链接，没有正文）。
      </p>
      {items.length > 0 && (
        <section class="preview">
          <div class="row between">
            <h2>
              会装成 {on.length} 只
              {on.length !== items.length && <span class="note">，去掉了 {items.length - on.length} 条</span>}
            </h2>
            {ways.length > 1 && !links.length && (
              <div class="seg" role="group" aria-label="怎么拆">
                {ways.map((w, i) => (
                  <button type="button" key={w.mode} class={mode === i ? 'on' : ''} aria-pressed={mode === i} onClick={() => (setMode(i), setOff(new Set()))}>
                    {MODE_NAME[w.mode]}，{w.items.length} 条
                  </button>
                ))}
              </div>
            )}
          </div>
          <ul>
            {items.slice(0, 300).map((it, i) => (
              <li key={i} class={off.has(i) ? 'off' : ''}>
                <label>
                  <input
                    type="checkbox"
                    checked={!off.has(i)}
                    onChange={() => {
                      const next = new Set(off);
                      next.has(i) ? next.delete(i) : next.add(i);
                      setOff(next);
                    }}
                  />
                  <span class="original">{it.text}</span>
                </label>
                {(it.from || it.url) && <span class="note">{it.from || it.url}</span>}
              </li>
            ))}
          </ul>
          {items.length > 300 && <p class="note">只预览前 300 条，后面 {items.length - 300} 条也会装进去。</p>}
          <div class="row end sticky">
            <Link to="/" class="btn">
              先不装
            </Link>
            <button
              type="button"
              class="btn main"
              disabled={!on.length || busy}
              onClick={() => void pour()}
            >
              装进 {on.length} 只
            </button>
          </div>
        </section>
      )}
    </main>
  );
}
