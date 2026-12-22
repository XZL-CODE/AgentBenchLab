/** 安排每只锦囊哪天来找你。所有规则都在这里，没有隐藏的打分。 */
import { addDays, dayOf, daysBetween, type Day } from './day.ts';
import { fits, readWhen, sayMatch, snap, type Timing } from './when.ts';
import type { Bag, Later, Today } from './types.ts';

const LONGEST = 365;

const memo = new Map<string, Timing | null>();

/** 签上的时间，从写签那天算起。挑选时会反复用到，算过的记住 */
export function timingOf(bag: Bag): Timing | null {
  if (!bag.when || bag.plain) return null;
  const day = bag.whenDay ?? dayOf(bag.created);
  const key = `${day} ${bag.when}`;
  let t = memo.get(key);
  if (t === undefined) {
    t = readWhen(bag.when, day);
    if (memo.size > 5000) memo.clear();
    memo.set(key, t);
  }
  return t;
}

const isAlways = (bag: Bag): boolean => {
  const t = timingOf(bag);
  return t?.kind === 'every' && !!t.always;
};

const opens = (bag: Bag): Extract<Later, { k: 'open' }>[] => bag.log.filter((x) => x.k === 'open');

/** 签上写的具体日子还没过完：那天之后还没拆过。在这之前拆过几次、用过几次，都不算数 */
function appointed(bag: Bag): Day | null {
  const t = timingOf(bag);
  if (t?.kind !== 'on') return null;
  return opens(bag).some((x) => dayOf(x.t) >= t.day) ? null : t.day;
}

/** 预约簿：往后每一天已经答应了几只，一天最多答应几只 */
export interface Book {
  load: ReadonlyMap<Day, number>;
  daily: number;
}

/** 说好过日子的：拆过、跳过，或单独装进来时排定的。成批倒进来的没有约定，在后面排队 */
export const promised = (bag: Bag): boolean => bag.due > dayOf(bag.created);

/**
 * 真正会来的日子。写了"每逢"却错过的，等下一个对得上的日子，
 * 不会在九月里把"除夕"挂出来。
 */
export function dueOf(bag: Bag, today: Day): Day {
  if (bag.due > today) return bag.due;
  const t = timingOf(bag);
  return t?.kind === 'every' && !fits(t.rule, today) ? snap(t.rule, today) : bag.due;
}

/**
 * 只要还有没见过面的在排队，每天就给它们留一个位置，其余的才用来约定日子。
 * 不然攒了几百条的人，每天看到的都是同样那几十条。
 */
export function openBook(bags: readonly Bag[], today: Day, daily: number, except = ''): Book {
  const load = new Map<Day, number>();
  let queue = false;
  for (const b of bags) {
    if (b.state !== 'live' || b.id === except) continue;
    const due = dueOf(b, today);
    if (due > today) {
      // 你亲手定了日子的不占名额
      if (appointed(b) !== due && !isAlways(b)) load.set(due, (load.get(due) ?? 0) + 1);
    } else if (!promised(b)) queue = true;
  }
  return { load, daily: queue && daily > 1 ? daily - 1 : daily };
}

/**
 * 从 day 起找第一个排得下的日子，写了"每逢"的要同时符合条件。
 * 每天答应来的不超过设定的只数，所以说好哪天来，那天就真的会来。
 */
export function place(t: Timing | null, day: Day, book?: Book): Day {
  let x = day;
  for (let i = 0; i < 90; i++) {
    if (t?.kind === 'every') x = snap(t.rule, x);
    if (!book || (book.load.get(x) ?? 0) < book.daily) return x;
    x = addDays(x, 1);
  }
  return t?.kind === 'every' ? snap(t.rule, day) : day;
}

/** 第一次来找你：写了日期就按日期；没写就是明天，忘得最快的那一天 */
export function firstDue(when: string, today: Day, book?: Book, plain = false): Day {
  const t = plain ? null : readWhen(when, today);
  if (t?.kind === 'on') return t.day;
  if (t?.kind === 'every' && t.always) return snap(t.rule, addDays(today, 1));
  return place(t, addDays(today, 1), book);
}

/** 想起来了：间隔放大约 2.4 倍。1 → 3 → 7 → 17 → 41 → 98 → 235 → 365 */
export const gapIfKept = (gap: number): number => Math.min(LONGEST, Math.max(3, Math.round(gap * 2.4)));

/** 没想起来：过两三天再见一面，不从头来过 */
export const gapIfLost = (gap: number): number => Math.min(4, Math.max(2, Math.round(gap / 4)));

/** 过 wait 天再来。签上另有约定的，以签为准 */
function again(bag: Bag, wait: number, today: Day, book?: Book): Day {
  const fixed = appointed(bag);
  if (fixed && fixed > today) return fixed;
  const t = timingOf(bag);
  if (t?.kind === 'every' && t.always) return snap(t.rule, addDays(today, 1));
  const target = addDays(today, wait);
  // "年底谈涨薪"这类：再等就要等到明年了，那就赶在这一段过去之前再来一次
  if (t?.kind === 'every' && daysBetween(target, snap(t.rule, target)) > 45) {
    for (let k = wait - 1; k > 0; k--) if (fits(t.rule, addDays(today, k))) return place(t, addDays(today, k), book);
  }
  return place(t, target, book);
}

/** 今天已经拆过一次的话，返回那次的记录：同一天改答案，以最后一次为准，不重复累加 */
export function openedToday(bag: Bag, today: Day): Extract<Later, { k: 'open' }> | null {
  const last = opens(bag).at(-1);
  return last && dayOf(last.t) === today ? last : null;
}

export function afterOpen(bag: Bag, ok: boolean, today: Day, book?: Book): Pick<Bag, 'due' | 'gap' | 'skips'> {
  const base = openedToday(bag, today)?.was ?? bag.gap;
  const gap = ok ? gapIfKept(base) : gapIfLost(base);
  return { gap, skips: 0, due: again(bag, gap, today, book) };
}

/** 今天先不拆：2、4、8、16 天后再说。越不想看，来得越稀，不会堆着催你 */
export function afterSkip(bag: Bag, today: Day, book?: Book): Pick<Bag, 'due' | 'skips'> {
  const skips = bag.skips + 1;
  return { skips, due: again(bag, 2 ** Math.min(skips, 6), today, book) };
}

/** 刚在手头的事里用过，等于见过一面，至少一周内不必再来 */
export function afterUse(bag: Bag, today: Day, book?: Book): Pick<Bag, 'due' | 'gap' | 'skips'> {
  const gap = Math.max(7, bag.gap);
  const due = again(bag, gap, today, book);
  return { gap, skips: 0, due: bag.due > due ? bag.due : due };
}

/** 由字符串得到 0–1 的固定数，让同一天的挑选结果稳定、不同天又有变化 */
export function dice(s: string): number {
  let h = 2166136261;
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  h ^= h >>> 13;
  h = Math.imul(h, 0x5bd1e995);
  return ((h ^ (h >>> 15)) >>> 0) / 4294967296;
}

export interface PickContext {
  today: Day;
  daily: number;
  /** 和手头的事对得上的锦囊 → 是哪件事 */
  related: Map<string, { id: string; title: string }>;
}

/** 签上写了具体的日子，那天到了，而且还没拆过 */
const onItsDay = (bag: Bag, today: Day): boolean => {
  const day = appointed(bag);
  return !!day && day <= today;
};

/** 今天是按你亲手定的日子来的（拆没拆都算）：写了具体日期，或写了"每……" */
function byAppointment(bag: Bag, today: Day): boolean {
  const t = timingOf(bag);
  if (t?.kind === 'every') return !!t.always;
  return !!t && t.day <= today && !opens(bag).some((x) => dayOf(x.t) >= t.day && dayOf(x.t) < today);
}

/** 为什么是它、为什么是今天，直接显示给用户 */
export function whyToday(bag: Bag, ctx: PickContext): string {
  const now = openedToday(bag, ctx.today);
  if (now) return `今天拆过一次，${now.ok ? '想起来了' : '没想起来'}`;
  const t = timingOf(bag);
  if (t?.kind === 'on' && onItsDay(bag, ctx.today)) return `你写的「${t.said}」到了`;
  if (t?.kind === 'every' && fits(t.rule, ctx.today)) return sayMatch(t, ctx.today);
  const matter = ctx.related.get(bag.id);
  if (matter) return `和手头的「${matter.title}」对得上`;
  const last = opens(bag).at(-1);
  if (!last) return '装进去以后还没拆过';
  if (!last.ok) return '上次没想起来，再见一面';
  return `上次想起来了，隔了 ${Math.max(1, daysBetween(dayOf(last.t), ctx.today))} 天`;
}

export function weight(bag: Bag, ctx: PickContext): number {
  const t = timingOf(bag);
  let s = 0;
  if (onItsDay(bag, ctx.today)) s += 8;
  // 说好今天来的先兑现，剩下的位置才给别的
  if (promised(bag)) s += 6;
  if (t?.kind === 'every' && fits(t.rule, ctx.today)) s += 2.5;
  if (ctx.related.has(bag.id)) s += 2;
  s += Math.min(1.5, daysBetween(bag.due, ctx.today) / Math.max(1, bag.gap));
  if (!opens(bag).length) s += 0.4;
  if (bag.when) s += 0.3;
  s -= bag.skips * 0.4;
  return s + dice(ctx.today + bag.id) * 0.6;
}

/** 选出今天的几只。已经选定的保持不变，只在有空位时补上 */
export function pickToday(bags: Bag[], prev: Today | null, ctx: PickContext): Today {
  const byId = new Map(bags.map((b) => [b.id, b]));
  const same = prev?.day === ctx.today ? prev : { day: ctx.today, picks: [], done: [] };
  const done = same.done.filter((id) => byId.has(id));
  const picks = same.picks.filter((id) => done.includes(id) || byId.get(id)?.state === 'live');
  const waiting = bags.filter((b) => b.state === 'live' && !picks.includes(b.id) && dueOf(b, ctx.today) <= ctx.today);
  // 你亲手定了日子的一定来，不占每天的名额
  const fixed = waiting.filter((b) => byAppointment(b, ctx.today));
  const room = ctx.daily - picks.filter((id) => !byAppointment(byId.get(id)!, ctx.today)).length;
  if (room > 0) {
    const rest = waiting.filter((b) => !byAppointment(b, ctx.today)).map((b) => ({ id: b.id, w: weight(b, ctx) }));
    rest.sort((a, b) => b.w - a.w);
    picks.push(...rest.slice(0, room).map((b) => b.id));
  }
  const first = picks.filter((id) => done.includes(id));
  return { day: ctx.today, picks: [...first, ...fixed.map((b) => b.id), ...picks.filter((id) => !first.includes(id))], done };
}

/** 想多拆一只：先从到了时候的里挑，没有就挑最久没见面的 */
export function pickExtra(bags: Bag[], taken: string[], ctx: PickContext): Bag | null {
  const live = bags.filter((b) => b.state === 'live' && !taken.includes(b.id) && !openedToday(b, ctx.today));
  if (!live.length) return null;
  const due = live.filter((b) => dueOf(b, ctx.today) <= ctx.today);
  if (due.length) return due.reduce((a, b) => (weight(b, ctx) > weight(a, ctx) ? b : a));
  const seen = (b: Bag) => b.log.reduce((t, x) => (x.k === 'open' || x.k === 'use' ? Math.max(t, x.t) : t), b.created);
  return live.reduce((a, b) => (seen(b) < seen(a) ? b : a));
}
