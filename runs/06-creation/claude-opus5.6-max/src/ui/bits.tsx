/** 各页共用的小零件 */
import { signal } from '@preact/signals';
import type { ComponentChildren, Ref } from 'preact';
import { useEffect, useLayoutEffect, useRef } from 'preact/hooks';

/* ---------- 输入框 ---------- */

export interface AreaProps {
  value: string;
  onValue: (v: string) => void;
  /** Ctrl / ⌘ + 回车 */
  onSubmit?: () => void;
  onBlur?: () => void;
  placeholder?: string;
  label: string;
  class?: string;
  rows?: number;
  max?: number;
  autofocus?: boolean;
  inputRef?: Ref<HTMLTextAreaElement>;
  /** 单行用途：回车就提交 */
  enter?: boolean;
  id?: string;
}

/** 超过这么多字就算超长，排版改走省力的办法 */
const HUGE = 20_000;

/** 正在用输入法选词 */
export const composing = (e: KeyboardEvent): boolean => e.isComposing || e.keyCode === 229;

export function Area(p: AreaProps) {
  const own = useRef<HTMLTextAreaElement>(null);
  useLayoutEffect(() => {
    const el = own.current;
    if (!el) return;
    // 十几万字时，每敲一个字都量一遍高度会卡住好几秒，直接给到最高
    if (p.value.length > HUGE) {
      el.style.height = `${p.max ?? 420}px`;
      el.style.overflowY = 'auto';
      return;
    }
    el.style.height = 'auto';
    const h = el.scrollHeight + (el.offsetHeight - el.clientHeight);
    el.style.height = `${p.max ? Math.min(p.max, h) : h}px`;
    el.style.overflowY = p.max && h > p.max ? 'auto' : 'hidden';
  }, [p.value, p.max]);
  useEffect(() => {
    if (p.autofocus) own.current?.focus({ preventScroll: true });
  }, []);
  return (
    <textarea
      id={p.id}
      ref={(el) => {
        own.current = el;
        if (typeof p.inputRef === 'function') p.inputRef(el);
        else if (p.inputRef) p.inputRef.current = el;
      }}
      class={`${p.class ?? ''} ${p.value.length > HUGE ? 'huge' : ''}`}
      rows={p.rows ?? 1}
      value={p.value}
      placeholder={p.placeholder}
      aria-label={p.label}
      spellcheck={false}
      onInput={(e) => p.onValue(e.currentTarget.value)}
      onBlur={p.onBlur}
      onPaste={(e) => {
        // 赶在浏览器排版之前换成系统字体
        if ((e.clipboardData?.getData('text/plain').length ?? 0) > HUGE) e.currentTarget.classList.add('huge');
      }}
      onKeyDown={(e) => {
        if (e.key !== 'Enter' || composing(e) || !p.onSubmit) return;
        if (e.metaKey || e.ctrlKey || (p.enter && !e.shiftKey)) {
          e.preventDefault();
          p.onSubmit();
        }
      }}
    />
  );
}

export const isMac = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent);
export const submitKey = isMac ? '⌘ 回车' : 'Ctrl 回车';

/* ---------- 提示条 ---------- */

interface Toast {
  id: number;
  text: string;
  act?: { name: string; run: () => void };
}

const toasts = signal<Toast[]>([]);
let serial = 0;
/** 刚才是不是在用键盘。用键盘的人删掉一只，焦点直接落在"撤销"上，不用按几十下去找 */
let keyed = false;
addEventListener('keydown', () => (keyed = true), true);
addEventListener('pointerdown', () => (keyed = false), true);

export function toast(text: string, act?: Toast['act']): void {
  const id = ++serial;
  // 只留最新一条，连着处理几只时不会叠成一摞
  toasts.value = [{ id, text, ...(act ? { act } : {}) }];
  const later = () => {
    // 正停在上面，就再等等
    if (document.querySelector('.toast:hover, .toast:focus-within')) setTimeout(later, 2000);
    else drop(id);
  };
  setTimeout(later, act ? 9000 : 4200);
}

const drop = (id: number): void => {
  toasts.value = toasts.value.filter((t) => t.id !== id);
};

export function Toasts() {
  return (
    <div class="toasts" role="status" aria-live="polite">
      {toasts.value.map((t) => (
        <div class="toast" key={t.id}>
          <span>{t.text}</span>
          {t.act && (
            <button
              type="button"
              ref={(el) => {
                if (!keyed || !el) return;
                // 等按键松开再移过去，免得同一下回车又把刚做的撤销掉
                setTimeout(() => {
                  const at = document.activeElement;
                  if (el.isConnected && (!at || at === document.body || at.id === 'main')) el.focus();
                }, 450);
              }}
              onClick={() => {
                t.act!.run();
                drop(t.id);
              }}
            >
              {t.act.name}
            </button>
          )}
        </div>
      ))}
    </div>
  );
}

/* ---------- 确认框 ---------- */

interface Ask {
  title: string;
  body: ComponentChildren;
  choices: { name: string; value: string; look?: 'danger' | 'main' }[];
  done: (v: string) => void;
}

const asking = signal<Ask | null>(null);

export const ask = (title: string, body: ComponentChildren, choices: Ask['choices']): Promise<string> =>
  new Promise((resolve) => {
    asking.value = { title, body, choices, done: resolve };
  });

export function Asker() {
  const ref = useRef<HTMLDialogElement>(null);
  const a = asking.value;
  useEffect(() => {
    if (a && !ref.current?.open) ref.current?.showModal();
    if (!a) return;
    // 开着确认框就按了后退：当作没答应
    const leave = () => end('');
    addEventListener('hashchange', leave);
    return () => removeEventListener('hashchange', leave);
  }, [a]);
  function end(v: string): void {
    ref.current?.close();
    asking.value = null;
    a?.done(v);
  }
  if (!a) return null;
  return (
    <dialog
      ref={ref}
      class="ask"
      aria-labelledby="ask-title"
      onCancel={(e) => {
        e.preventDefault();
        end('');
      }}
    >
      <h2 id="ask-title">{a.title}</h2>
      <div class="ask-body">{a.body}</div>
      <div class="row end">
        <button type="button" class="btn" onClick={() => end('')}>
          先不
        </button>
        {a.choices.map((c) => (
          <button type="button" key={c.value} class={`btn ${c.look ?? ''}`} onClick={() => end(c.value)}>
            {c.name}
          </button>
        ))}
      </div>
    </dialog>
  );
}

/* ---------- 文字 ---------- */

/** 把原文里对得上的词标出来。只加底色，不改字 */
export function Marked({ text, words, class: cls = 'hit' }: { text: string; words: string[]; class?: string }) {
  const list = [...new Set(words.filter(Boolean))].sort((a, b) => b.length - a.length);
  if (!list.length) return <>{text}</>;
  const re = new RegExp(list.map((w) => w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|'), 'gi');
  const out: ComponentChildren[] = [];
  let at = 0;
  for (const m of text.matchAll(re)) {
    if (m.index > at) out.push(text.slice(at, m.index));
    out.push(
      <mark class={cls} key={m.index}>
        {m[0]}
      </mark>,
    );
    at = m.index + m[0].length;
  }
  out.push(text.slice(at));
  return <>{out}</>;
}

export const Link = ({ to, class: cls, children, label }: { to: string; class?: string; children: ComponentChildren; label?: string }) => (
  <a href={`#${to}`} class={cls} aria-label={label}>
    {children}
  </a>
);

/** 示例空间里自带的内容，走到哪儿都标着 */
export const Badge = ({ b }: { b: { sample?: true } }) => (b.sample ? <span class="badge">示例</span> : null);

/** 出处和链接 */
export function Source({ from, url }: { from: string; url: string }) {
  if (!from && !url) return null;
  let host = '';
  try {
    host = url ? new URL(url).hostname.replace(/^www\./, '') : '';
  } catch {
    /* 链接在保存时已经校验过 */
  }
  return (
    <span class="source">
      {from && <span>{from}</span>}
      {url && (
        <a href={url} target="_blank" rel="noopener noreferrer">
          {host || '原文链接'}
          <span class="sr">（在新标签页打开）</span>
        </a>
      )}
    </span>
  );
}

export async function copyText(text: string): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    const el = document.createElement('textarea');
    el.value = text;
    el.style.cssText = 'position:fixed;opacity:0';
    document.body.append(el);
    el.select();
    const ok = document.execCommand('copy');
    el.remove();
    return ok;
  }
}

export function download(name: string, body: string, type: string): void {
  const url = URL.createObjectURL(new Blob([body], { type }));
  const a = document.createElement('a');
  a.href = url;
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 10_000);
}
