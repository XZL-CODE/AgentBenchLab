/**
 * 还没保存的字也不能丢。
 *
 * 随打随存到本机，每个标签页各存一份，互不覆盖。标签页关掉或崩溃以后，
 * 下次打开同一个输入框，会把没写完的接过来。
 */
import { useEffect, useRef, useState } from 'preact/hooks';

export const DEMO = new URLSearchParams(location.search).has('demo');
export const DB_MINE = 'jinnang';
export const DB_DEMO = 'jinnang-demo';
/** 示例和你的内容各用各的名字，数据库、草稿都不相干 */
export const NAME = DEMO ? DB_DEMO : DB_MINE;

export const newId = (): string => {
  if (typeof crypto.randomUUID === 'function') return crypto.randomUUID();
  const a = crypto.getRandomValues(new Uint8Array(16));
  return [...a].map((x) => x.toString(16).padStart(2, '0')).join('');
};

/* ---------- 认出是哪个标签页 ---------- */

let tab = '';
const sit = (id: string): void => {
  tab = id;
  try {
    sessionStorage.setItem('jinnang:tab', id);
  } catch {
    /* 存不了就只在这次有效 */
  }
};
try {
  tab = sessionStorage.getItem('jinnang:tab') ?? '';
} catch {
  /* 同上 */
}
if (!tab) sit(newId());

/** 占住一把锁，标签页一关浏览器就会自动放开，别的标签页据此知道它还在不在 */
const hold = (): void => {
  void navigator.locks
    ?.request(`jinnang-tab:${tab}`, { ifAvailable: true }, (lock) => {
      if (lock) return new Promise(() => {});
      // "复制标签页"会把编号也复制过去，换一个新的
      sit(newId());
      hold();
      return undefined;
    })
    .catch(() => {});
};
hold();

async function livingTabs(): Promise<Set<string>> {
  try {
    const { held = [] } = await navigator.locks.query();
    return new Set(held.flatMap((l) => (l.name?.startsWith('jinnang-tab:') ? [l.name.slice(12)] : [])));
  } catch {
    return new Set();
  }
}

/* ---------- 存取 ---------- */

const head = (name: string): string => `${NAME}:kept:${name}@`;

export function keep(name: string, value: unknown): void {
  try {
    if (value === undefined) localStorage.removeItem(head(name) + tab);
    else localStorage.setItem(head(name) + tab, JSON.stringify({ t: Date.now(), v: value }));
  } catch {
    /* 太长存不下时，也不能影响继续输入 */
  }
}

const read = <T,>(key: string): { t: number; v: T } | null => {
  try {
    const s = localStorage.getItem(key);
    return s ? (JSON.parse(s) as { t: number; v: T }) : null;
  } catch {
    return null;
  }
};

export const kept = <T,>(name: string): T | undefined => read<T>(head(name) + tab)?.v;

/** 已经关掉的标签页留下的，按时间从新到旧 */
export async function leftovers<T>(prefix: string): Promise<{ key: string; name: string; v: T }[]> {
  const start = `${NAME}:kept:${prefix}`;
  const keys = Object.keys(localStorage).filter((k) => k.startsWith(start));
  if (!keys.length) return [];
  const living = await livingTabs();
  return keys
    .map((key) => ({ key, name: key.slice(`${NAME}:kept:`.length, key.lastIndexOf('@')), who: key.slice(key.lastIndexOf('@') + 1), got: read<T>(key) }))
    .filter((x) => x.got && x.who !== tab && !living.has(x.who))
    .sort((a, b) => b.got!.t - a.got!.t)
    .map(({ key, name, got }) => ({ key, name, v: got!.v }));
}

const same = (a: unknown, b: unknown): boolean => JSON.stringify(a) === JSON.stringify(b);

/** 用法和 useState 一样，只是内容会留住。写成空白就等于清掉 */
export function useKept<T>(name: string, blank: T): [T, (v: T) => void] {
  const [v, set] = useState<T>(() => kept<T>(name) ?? blank);
  // 总是以最新值为准：连着改两栏时，不能让后一次把前一次冲掉
  const latest = useRef(v);
  const put = (next: T): void => {
    latest.current = next;
    set(next);
    keep(name, same(next, blank) ? undefined : next);
  };
  useEffect(() => {
    if (!same(latest.current, blank)) return;
    let gone = false;
    void leftovers<T>(`${name}@`).then(([last]) => {
      if (gone || !last || !same(latest.current, blank)) return;
      localStorage.removeItem(last.key);
      put(last.v);
    });
    return () => {
      gone = true;
    };
  }, [name]);
  return [v, put];
}
