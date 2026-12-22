/** 备份：JSON 用来原样搬家，Markdown 用来离开这个软件也能读。 */
import { addDays, dayOf, isDay, type Day } from './day.ts';
import { safeUrl } from './batch.ts';
import { covers, equalBag, identity, mergeBag, sameBag } from './merge.ts';
import type { Bag, Block, Later, Matter } from './types.ts';

export interface Backup {
  app: 'jinnang';
  version: 1;
  exportedAt: string;
  /** 每天最多来几只 */
  daily: number;
  bags: Bag[];
  matters: Matter[];
}

/** 示例是编写的，不进备份，免得以后混进你自己的内容里分不出来 */
export const toBackup = (bags: Bag[], matters: Matter[], now: number, daily = 3): Backup => ({
  app: 'jinnang',
  version: 1,
  exportedAt: new Date(now).toISOString(),
  daily,
  bags: bags.filter((b) => !b.sample),
  matters: matters.filter((m) => !m.sample),
});

/** 文字一律原样读回，不截断：备份里有多长就是多长 */
const str = (v: unknown): string => (typeof v === 'string' ? v : '');
/** 编号会出现在地址里，只收普通字符；奇怪的编号换一个新的 */
const id_ = (v: unknown): string => (typeof v === 'string' && /^[\w~-]{1,120}$/.test(v) ? v : '');
const int = (v: unknown, fallback: number, lo: number, hi: number): number =>
  typeof v === 'number' && Number.isFinite(v) ? Math.min(hi, Math.max(lo, Math.round(v))) : fallback;
const rec = (v: unknown): Record<string, unknown> => (v && typeof v === 'object' && !Array.isArray(v) ? (v as Record<string, unknown>) : {});
const list = (v: unknown): unknown[] => (Array.isArray(v) ? v : []);

const TIME_MAX = 8.64e15;

function readLater(v: unknown): Later | null {
  const o = rec(v);
  const t = int(o.t, 0, 0, TIME_MAX);
  if (!t) return null;
  switch (o.k) {
    case 'open':
      return { t, k: 'open', ok: o.ok === true, ...(str(o.guess) ? { guess: str(o.guess) } : {}), ...(typeof o.was === 'number' ? { was: int(o.was, 1, 1, 365) } : {}) };
    case 'note':
      return str(o.text) ? { t, k: 'note', text: str(o.text) } : null;
    case 'use': {
      const was = rec(o.was);
      return { t, k: 'use', matter: id_(o.matter), title: str(o.title), quote: str(o.quote), ...(isDay(was.due) ? { was: { due: was.due, gap: int(was.gap, 1, 1, 365), skips: int(was.skips, 0, 0, 99) } } : {}) };
    }
    case 'when':
      return str(o.was) ? { t, k: 'when', was: str(o.was) } : null;
    case 'edit':
      return { t, k: 'edit', ...(str(o.was) ? { was: str(o.was) } : {}) };
    case 'again':
    case 'rest':
    case 'wake':
      return { t, k: o.k };
    default:
      return null;
  }
}

function readBag(v: unknown, now: number, today: Day, newId: () => string): Bag | null {
  const o = rec(v);
  const id = id_(o.id) || (typeof o.id === 'string' && o.id ? newId() : '');
  const text = str(o.text);
  if (!id || !text.trim()) return null;
  const created = int(o.created, now, 0, TIME_MAX);
  const marks = list(o.marks)
    .map((m) => list(m))
    .filter((m): m is [number, number] => m.length === 2 && m.every(Number.isInteger) && (m[0] as number) >= 0 && (m[1] as number) > (m[0] as number) && (m[1] as number) <= text.length)
    .map((m): [number, number] => [m[0], m[1]]);
  return {
    id,
    text,
    when: str(o.when),
    ...(isDay(o.whenDay) ? { whenDay: o.whenDay } : {}),
    ...(o.plain === true ? { plain: true as const } : {}),
    from: str(o.from),
    url: safeUrl(str(o.url)),
    marks,
    created,
    updated: int(o.updated, created, 0, TIME_MAX),
    state: o.state === 'rest' ? 'rest' : 'live',
    due: isDay(o.due) ? o.due : addDays(today, 1),
    gap: int(o.gap, 1, 1, 365),
    skips: int(o.skips, 0, 0, 99),
    log: list(o.log).map(readLater).filter((x): x is Later => x !== null),
  };
}

function readBlock(v: unknown): Block | null {
  const o = rec(v);
  const id = id_(o.id);
  if (!id) return null;
  if (o.k === 'quote') return { id, k: 'quote', text: str(o.text), bag: id_(o.bag), from: str(o.from), url: safeUrl(str(o.url)) };
  return { id, k: 'mine', text: str(o.text) };
}

function readMatter(v: unknown, now: number, newId: () => string): Matter | null {
  const o = rec(v);
  const id = id_(o.id) || (typeof o.id === 'string' && o.id ? newId() : '');
  const text = str(o.text);
  const blocks = list(o.blocks).map(readBlock).filter((x): x is Block => x !== null);
  // 标题删空了，草稿还在，就不能当它不存在
  if (!id || !(text.trim() || blocks.some((b) => b.text.trim()))) return null;
  const created = int(o.created, now, 0, TIME_MAX);
  return {
    id,
    text,
    created,
    updated: int(o.updated, created, 0, TIME_MAX),
    done: int(o.done, 0, 0, TIME_MAX),
    blocks,
    no: list(o.no).map(id_).filter(Boolean),
  };
}

export interface Merge {
  /** 需要写入的锦囊和事 */
  bags: Bag[];
  matters: Matter[];
  /** 新加的 */
  fresh: number;
  /** 两边都有，把经历合在一起的 */
  joined: number;
  /** 编号相同但原文不同，两份都留的 */
  both: number;
  freshMatters: number;
  /** 两边的草稿各写各的，另存一份的 */
  bothMatters: number;
  /** 这里已经有了，不用动的 */
  same: number;
  broken: number;
  exportedAt: string;
  daily: number;
}

/**
 * 读备份并和现有内容合并。只返回需要写入的部分，不删、不盖本机的任何一个字：
 * 没有的加进来；原文相同的把经历合在一起；内容有出入的，两份都留。
 */
export function readBackup(json: string, bags: Bag[], matters: Matter[], now: number, newId: () => string): Merge {
  let data: Record<string, unknown>;
  try {
    data = rec(JSON.parse(json));
  } catch {
    throw new Error('这个文件不是有效的 JSON，可能没下载完整。');
  }
  if (data.app !== 'jinnang') throw new Error('这不是锦囊导出的备份。');
  if (Number(data.version) > 1) throw new Error('这份备份来自更新的版本，请先更新锦囊再导入。');
  const today = dayOf(now);
  const out: Merge = { bags: [], matters: [], fresh: 0, joined: 0, both: 0, freshMatters: 0, bothMatters: 0, same: 0, broken: 0, exportedAt: str(data.exportedAt), daily: int(data.daily, 3, 1, 9) };

  const have = new Map(bags.map((b) => [b.id, b]));
  const byText = new Map<string, Bag[]>();
  const index = (b: Bag) => byText.set(identity(b.text), [...(byText.get(identity(b.text)) ?? []), b]);
  bags.forEach(index);
  const bagsOut = new Map<string, Bag>();
  const take = (b: Bag) => {
    have.set(b.id, b);
    bagsOut.set(b.id, b);
  };
  for (const v of list(data.bags)) {
    const b = readBag(v, now, today, newId);
    if (!b) {
      out.broken++;
      continue;
    }
    const twin = have.get(b.id);
    // 编号不同但一字不差的，也是同一段话
    const mine = twin && identity(twin.text) === identity(b.text) ? twin : byText.get(identity(b.text))?.map((x) => have.get(x.id)!).find((x) => sameBag(x, b));
    if (mine) {
      const joined = mergeBag(mine, b);
      if (equalBag(joined, mine)) out.same++;
      else {
        out.joined++;
        take(joined);
      }
    } else if (twin) {
      const copy = { ...b, id: newId() };
      out.both++;
      take(copy);
      index(copy);
    } else {
      out.fresh++;
      take(b);
      index(b);
    }
  }
  const haveM = new Map(matters.map((m) => [m.id, m]));
  const mattersOut = new Map<string, Matter>();
  for (const v of list(data.matters)) {
    const m = readMatter(v, now, newId);
    if (!m) {
      out.broken++;
      continue;
    }
    const mine = haveM.get(m.id) ?? [...haveM.values()].find((x) => covers(x, m) && covers(m, x));
    if (mine && covers(mine, m)) {
      out.same++;
      continue;
    }
    const next = !mine ? m : covers(m, mine) ? { ...m, no: [...new Set([...mine.no, ...m.no])] } : { ...m, id: newId() };
    if (!mine) out.freshMatters++;
    else if (next.id !== m.id) out.bothMatters++;
    else out.joined++;
    haveM.set(next.id, next);
    mattersOut.set(next.id, next);
  }
  out.bags = [...bagsOut.values()];
  out.matters = [...mattersOut.values()];
  return out;
}

const quote = (s: string): string => s.split('\n').map((l) => `> ${l}`).join('\n');
const oneLine = (s: string): string => s.replace(/\s+/g, ' ').trim();

export function sayLater(x: Later): string {
  switch (x.k) {
    case 'open':
      return x.ok ? '拆开，想起来了' : '拆开，没想起来';
    case 'note':
      return `你写：${x.text}`;
    case 'use':
      return `用在「${oneLine(x.title)}」`;
    case 'again':
      return '又遇见一次（再次贴进来）';
    case 'when':
      return `换了签，原来写的是：${x.was}`;
    case 'edit':
      return x.was ? `改过原文，原来是：${x.was}` : '改过原文';
    case 'rest':
      return '放下了';
    case 'wake':
      return '重新拿起';
  }
}

export function toMarkdown(bags: Bag[], matters: Matter[], now: number): string {
  const out = [`# 锦囊`, '', `导出于 ${dayOf(now)}，共 ${bags.length} 只。`, ''];
  for (const b of [...bags].sort((a, z) => z.created - a.created)) {
    out.push(`## ${oneLine(b.when) || '（没写什么时候拆）'}`, '', quote(b.text), '');
    if (b.from) out.push(`出处：${b.from}`);
    if (b.url) out.push(`链接：${b.url}`);
    out.push(`装进来：${dayOf(b.created)}${b.state === 'rest' ? '，已放下' : ''}`, '');
    if (b.log.length) {
      out.push('后来：', '');
      for (const x of b.log) out.push(`- ${dayOf(x.t)} ${oneLine(sayLater(x))}`);
      out.push('');
    }
  }
  if (matters.length) {
    out.push('---', '', '# 手头的事', '');
    for (const m of matters) out.push(draftToMarkdown(m), '');
  }
  return out.join('\n').replace(/\n{3,}/g, '\n\n');
}

export function draftToMarkdown(m: Matter): string {
  const out = [`## ${oneLine(m.text) || '（没写是什么事）'}`, ''];
  for (const b of m.blocks) {
    if (b.k === 'mine') {
      if (b.text.trim()) out.push(b.text.trim(), '');
    } else {
      out.push(quote(b.text));
      const src = [b.from, b.url].filter(Boolean).join(' ');
      if (src) out.push('>', `> —— ${src}`);
      out.push('');
    }
  }
  return out.join('\n').trimEnd() + '\n';
}

/** 复制到别处用的纯文本：引文带引号和出处，自己的话原样 */
export function draftToText(m: Matter): string {
  return m.blocks
    .map((b) => {
      if (b.k === 'mine') return b.text.trim();
      const src = [b.from, b.url].filter(Boolean).join(' ');
      return `「${b.text}」${src ? `（${src}）` : ''}`;
    })
    .filter(Boolean)
    .join('\n\n');
}
