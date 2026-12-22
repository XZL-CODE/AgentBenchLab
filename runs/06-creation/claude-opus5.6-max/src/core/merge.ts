/** 同一条内容有两个版本时怎么合。原则只有一条：谁写的字都不丢。 */
import { dice } from './schedule.ts';
import type { Bag, Block, Later, Matter } from './types.ts';

const tag = (s: string): string => Math.floor(dice(s) * 2 ** 32).toString(36);

/**
 * 正在打字时，数据库里的草稿已经被另一个标签页改过。
 * mine 记着自己动过哪几段、动之前是什么样（'' 代表标题）：
 * 别人改的段落用别人的，自己动过的用自己的；两边动了同一段，两份都留。
 */
export function mergeDraft(theirs: Matter, ours: Matter, mine: ReadonlyMap<string, string>): Matter {
  const own = new Map(ours.blocks.filter((b) => mine.has(b.id)).map((b) => [b.id, b]));
  const there = new Set(theirs.blocks.map((b) => b.id));
  const blocks: Block[] = [];
  const spare = (from: string, text: string) => {
    const id = `${from}~${tag(text)}`;
    if (text.trim() && !there.has(id)) blocks.push({ id, k: 'mine', text });
  };
  for (const b of theirs.blocks) {
    const o = own.get(b.id);
    if (!o) {
      blocks.push(b);
      continue;
    }
    blocks.push(o);
    if (b.k === 'mine' && b.text !== mine.get(b.id) && !o.text.includes(b.text)) spare(b.id, b.text);
  }
  ours.blocks.forEach((b, i) => {
    if (!own.has(b.id) || there.has(b.id)) return;
    const before = ours.blocks[i - 1];
    const at = before ? blocks.findIndex((x) => x.id === before.id) : -1;
    blocks.splice(at < 0 ? blocks.length : at + 1, 0, b);
  });
  if (mine.has('') && theirs.text !== mine.get('') && !ours.text.includes(theirs.text)) spare('title', theirs.text);
  return { ...theirs, blocks, text: mine.has('') ? ours.text : theirs.text, updated: Math.max(theirs.updated, ours.updated) };
}

/** 两段文字是不是同一段。只忽略空白和换行的差别；差一个标点也算不同，宁可多存一只也不丢 */
export const identity = (text: string): string => text.replace(/\s+/g, ' ').trim();

export const sameBag = (a: { text: string; url: string }, b: { text: string; url: string }): boolean =>
  identity(a.text) === identity(b.text) && (!a.url || !b.url || a.url === b.url);

/** 同一段话从两处看到，两个出处都留 */
export const joinFrom = (a: string, b: string): string => (!b || a.includes(b) ? a : !a || b.includes(a) ? b : `${a}；${b}`);

/** 原文相同的两只合成一只：经历合在一起，其余以改动更晚的为准，被换掉的签也留个底 */
export function mergeBag(mine: Bag, theirs: Bag): Bag {
  const [late, early] = theirs.updated > mine.updated ? [theirs, mine] : [mine, theirs];
  const seen = new Set<string>();
  const log: Later[] = [];
  for (const x of [...mine.log, ...theirs.log]) {
    const key = JSON.stringify([x.t, x.k, x.k === 'note' ? x.text : x.k === 'use' ? x.quote : '']);
    if (!seen.has(key)) {
      seen.add(key);
      log.push(x);
    }
  }
  if (early.when && late.when && early.when !== late.when && !log.some((x) => x.k === 'when' && x.was === early.when)) log.push({ t: late.updated, k: 'when', was: early.when });
  log.sort((a, b) => a.t - b.t);
  // 签、写签的日子、"这不是日子"是一套，一起跟着留下的那行签走
  const { whenDay: _, plain: __, ...rest } = late;
  const signed = late.when ? late : early;
  return {
    ...rest,
    id: mine.id,
    created: Math.min(mine.created, theirs.created),
    when: signed.when,
    ...(signed.whenDay ? { whenDay: signed.whenDay } : {}),
    ...(signed.plain ? { plain: true as const } : {}),
    from: joinFrom(late.from, early.from),
    url: late.url || early.url,
    marks: late.marks.length ? late.marks : early.marks,
    log,
  };
}

/** 除了改动时间，两只的内容是否完全一样（不受字段先后影响） */
export const equalBag = (a: Bag, b: Bag): boolean => {
  const flat = (x: Bag) => JSON.stringify(Object.entries({ ...x, updated: 0 }).filter(([, v]) => v !== undefined).sort(([p], [q]) => (p < q ? -1 : 1)));
  return flat(a) === flat(b);
};

/** a 里是不是已经包含了 b 写过的每一段 */
export function covers(a: Matter, b: Matter): boolean {
  const all = [a.text, ...a.blocks.map((x) => x.text)];
  return [b.text, ...b.blocks.map((x) => x.text)].every((s) => !s.trim() || all.some((t) => t.includes(s.trim())));
}
