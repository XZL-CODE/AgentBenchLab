import { describe, expect, it } from 'vitest';
import { addDays, dayOf, daysBetween, sayAgo } from '../../src/core/day.ts';
import { afterOpen, afterSkip, afterUse, dueOf, firstDue, gapIfKept, openBook, pickExtra, pickToday, whyToday } from '../../src/core/schedule.ts';
import type { Bag } from '../../src/core/types.ts';

const TODAY = '2026-12-22';
const at = (day: string) => new Date(`${day}T10:00:00`).getTime();
const bag = (id: string, p: Partial<Bag> = {}): Bag => ({ id, text: id, when: '', from: '', url: '', marks: [], created: at('2026-12-01'), updated: 0, state: 'live', due: TODAY, gap: 1, skips: 0, log: [], ...p });
const ctx = (p = {}) => ({ today: TODAY, daily: 3, related: new Map<string, { id: string; title: string }>(), ...p });

describe('哪天来找你', () => {
  it('没写就是明天，写了日期就按日期，写了每逢就对齐', () => {
    expect(firstDue('', TODAY)).toBe('2026-12-23');
    expect(firstDue('下周三', TODAY)).toBe('2026-12-30');
    expect(firstDue('周末', TODAY)).toBe('2026-12-26');
  });

  it('说过“这不是日子”的，不再按日期来，也不拿日期当理由', () => {
    expect(firstDue('周末聚会冷场的时候', TODAY)).toBe('2026-12-26');
    expect(firstDue('周末聚会冷场的时候', TODAY, undefined, true)).toBe('2026-12-23');
    const b = bag('a', { when: '周二例会冷场的时候', plain: true });
    expect(whyToday(b, ctx())).toBe('装进去以后还没拆过');
    expect(whyToday({ ...b, plain: undefined }, ctx())).toBe('今天是周二');
    expect(afterOpen(b, true, TODAY).due).toBe('2026-12-25');
  });

  it('一直记得，间隔越来越长，最长一年', () => {
    const gaps = [1];
    while (gaps.length < 9) gaps.push(gapIfKept(gaps.at(-1)!));
    expect(gaps).toEqual([1, 3, 7, 17, 41, 98, 235, 365, 365]);
  });

  it('忘了就过两三天再来，不从头来过', () => {
    expect(afterOpen(bag('a', { gap: 41 }), false, TODAY)).toMatchObject({ gap: 4, due: '2026-12-26' });
    expect(afterOpen(bag('a', { gap: 1 }), false, TODAY)).toMatchObject({ gap: 2, due: '2026-12-24' });
  });

  it('跳过一次比一次来得稀', () => {
    let b = bag('a');
    const waits = [];
    for (let i = 0; i < 4; i++) {
      b = { ...b, ...afterSkip(b, TODAY) };
      waits.push(daysBetween(TODAY, b.due));
    }
    expect(waits).toEqual([2, 4, 8, 16]);
  });

  it('那天已经答应满了，就顺延到下一个空位，写了每逢的仍然对得上', () => {
    const book = { daily: 3, load: new Map([['2026-12-25', 3], ['2026-12-26', 3], ['2026-12-27', 2]]) };
    expect(afterOpen(bag('a'), true, TODAY, book).due).toBe('2026-12-27');
    expect(afterOpen(bag('a', { when: '周末' }), true, TODAY, { daily: 2, load: new Map([['2026-12-26', 2], ['2026-12-27', 2]]) }).due).toBe('2027-01-02');
    expect(firstDue('下周三', TODAY, { daily: 1, load: new Map([['2026-12-30', 9]]) })).toBe('2026-12-30');
  });

  it('刚用过的，一周内不再来；本来就更晚的不提前', () => {
    expect(afterUse(bag('a'), TODAY).due).toBe('2026-12-29');
    expect(afterUse(bag('a', { due: '2027-06-01' }), TODAY).due).toBe('2027-06-01');
  });
});

describe('今天来几只', () => {
  // 成批倒进来的：倒进来那天就算到期，没有约定过日子
  const many = Array.from({ length: 300 }, (_, i) => bag(`b${i}`, { due: addDays(TODAY, -(i % 40)), created: at(addDays(TODAY, -(i % 40))) }));

  it('积了再多，一天也只来设定的数', () => {
    expect(pickToday(many, null, ctx()).picks).toHaveLength(3);
    expect(pickToday(many, null, ctx({ daily: 1 })).picks).toHaveLength(1);
  });

  it('选定以后当天不变，处理完也不会又冒出新的', () => {
    const t = pickToday(many, null, ctx());
    const done = { ...t, done: [...t.picks] };
    expect(pickToday(many, done, ctx())).toEqual(done);
  });

  it('换了一天重新选', () => {
    const t = pickToday(many, null, ctx());
    const next = pickToday(many, t, ctx({ today: addDays(TODAY, 1) }));
    expect(next.day).toBe('2026-12-23');
    expect(next.done).toEqual([]);
  });

  it('日期到了的、和手头的事有关的排在前面', () => {
    const list = [...many, bag('dated', { when: '12月22日', created: at('2026-12-10') }), bag('needed', { created: at(TODAY) })];
    const { picks } = pickToday(list, null, ctx({ related: new Map([['needed', { id: 'm', title: '年底分享' }]]) }));
    expect(picks.slice(0, 2).sort()).toEqual(['dated', 'needed']);
    expect(whyToday(list.find((b) => b.id === 'dated')!, ctx())).toBe('你写的「12月22日」到了');
    expect(whyToday(list.find((b) => b.id === 'needed')!, ctx({ related: new Map([['needed', { id: 'm', title: '年底分享' }]]) }))).toBe('和手头的「年底分享」对得上');
  });

  it('说好今天来的，排在积压的和有关的前面', () => {
    const list = [...many, bag('agreed', { log: [{ t: at('2026-12-19'), k: 'open', ok: true }], gap: 3 }), bag('needed', { created: at(TODAY) })];
    expect(pickToday(list, null, ctx({ daily: 1, related: new Map([['needed', { id: 'm', title: '事' }]]) })).picks).toEqual(['agreed']);
  });

  it('自己写了日子的，名额满了也来', () => {
    const full = pickToday(many, null, ctx());
    const late = bag('tonight', { when: '今晚开家长会', created: at(TODAY) });
    expect(pickToday([...many, late], full, ctx()).picks).toEqual(['tonight', ...full.picks]);
  });

  it('连用 90 天：每次说好哪天再来，那天就真的来', () => {
    let list: Bag[] = Array.from({ length: 120 }, (_, i) => bag(`p${i}`, { due: TODAY, created: at(TODAY) }));
    const agreed = new Map<string, string>();
    let kept = 0;
    let day = TODAY;
    for (let n = 0; n < 90; n++, day = addDays(day, 1)) {
      const { picks } = pickToday(list, null, ctx({ today: day }));
      expect(picks.length).toBeLessThanOrEqual(3);
      for (const [id, d] of agreed) if (d === day) expect(picks, `${id} 说好 ${day} 来`).toContain(id);
      for (const id of picks) {
        if (agreed.get(id) === day) kept++;
        const b = list.find((x) => x.id === id)!;
        const ok = (n + id.length) % 4 !== 0;
        const next: Bag = { ...b, ...afterOpen(b, ok, day, openBook(list, day, 3, id)), log: [...b.log, { t: at(day), k: 'open', ok }] };
        agreed.set(id, next.due);
        list = list.map((x) => (x.id === id ? next : x));
      }
    }
    expect(kept).toBeGreaterThan(120);
    // 同时每天都有没见过面的露面，不会被见过的挤掉
    expect(list.filter((b) => b.log.length > 0).length).toBeGreaterThanOrEqual(90);
  });

  it('没到日子的、放下的不来', () => {
    const t = pickToday([bag('later', { due: '2026-12-23' }), bag('rest', { state: 'rest' })], null, ctx());
    expect(t.picks).toEqual([]);
  });

  it('想多拆一只时，没到期就挑最久没见的', () => {
    const list = [bag('new', { due: '2027-01-01', created: at('2026-12-20') }), bag('old', { due: '2027-01-01', created: at('2026-11-01') })];
    expect(pickExtra(list, [], ctx())?.id).toBe('old');
    expect(pickExtra(list, ['old', 'new'], ctx())).toBeNull();
  });
});

describe('签上写的日子一定算数', () => {
  const opened = (day: string, ok = true, was = 1) => ({ t: at(day), k: 'open' as const, ok, was });

  it('写了 12 月 30 日的，提前拆过、用过、跳过，30 日照样来', () => {
    const b = bag('x', { when: '下周三开工会之前', created: at(TODAY), due: '2026-12-30' });
    expect(afterOpen(b, true, TODAY).due).toBe('2026-12-30');
    expect(afterOpen(b, false, TODAY).due).toBe('2026-12-30');
    expect(afterUse(b, TODAY).due).toBe('2026-12-30');
    expect(afterSkip(b, TODAY).due).toBe('2026-12-30');
    const early = { ...b, log: [opened(TODAY)] };
    const day = ctx({ today: '2026-12-30' });
    expect(pickToday([early], null, day).picks).toEqual(['x']);
    expect(whyToday(early, day)).toBe('你写的「下周三」到了');
    // 到了那天拆过以后，才回到平常的间隔
    expect(afterOpen({ ...early, log: [...early.log] }, true, '2026-12-30').due).toBe('2027-01-02');
  });

  it('签是后来才写的，日子从写签那天算', () => {
    const b = bag('x', { when: '三天后', whenDay: TODAY, created: at('2026-12-01'), due: '2026-12-25' });
    expect(whyToday(b, ctx({ today: '2026-12-25' }))).toBe('你写的「三天后」到了');
  });

  it('写了“每周五”，次次周五都来，不会越来越稀，也不占名额', () => {
    let b = bag('x', { when: '每周五下班前', created: at(TODAY), due: '2026-12-25' });
    const came: string[] = [];
    let day = TODAY;
    for (let i = 0; i < 60; i++, day = addDays(day, 1)) {
      if (!pickToday([b], null, ctx({ today: day })).picks.length) continue;
      came.push(day);
      b = { ...b, ...afterOpen(b, true, day), log: [...b.log, opened(day)] };
    }
    expect(came).toEqual(['2026-12-25', '2027-01-01', '2027-01-08', '2027-01-15', '2027-01-22', '2027-01-29', '2027-02-05', '2027-02-12', '2027-02-19']);
    const others = Array.from({ length: 9 }, (_, i) => bag(`o${i}`, { created: at('2026-12-25'), due: '2026-12-25' }));
    expect(pickToday([...others, bag('fri', { when: '每周五', created: at(TODAY), due: '2026-12-25' })], null, ctx({ today: '2026-12-25' })).picks).toHaveLength(4);
  });

  it('没写“每”的“周五”，只在周五来，但间隔照样拉长', () => {
    const b = bag('x', { when: '周五下班的时候', created: at(TODAY), due: '2026-12-25' });
    expect(afterOpen(b, true, '2026-12-25').due).toBe('2027-01-01');
    expect(afterOpen({ ...b, gap: 17 }, true, '2026-12-25').due).toBe('2027-02-05');
  });

  it('错过了除夕，不会在九月里冒出来，等下一个除夕', () => {
    const b = bag('x', { when: '除夕', created: at(TODAY), due: '2027-02-02' });
    expect(pickToday([b], null, ctx({ today: '2027-02-05' })).picks).toEqual(['x']);
    expect(whyToday(b, ctx({ today: '2027-02-05' }))).toBe('今天就是除夕');
    expect(whyToday(b, ctx({ today: '2027-02-02' }))).toBe('快到除夕了');
    expect(whyToday(b, ctx({ today: '2027-02-06' }))).toBe('除夕刚过');
    expect(pickToday([b], null, ctx({ today: '2027-09-28' })).picks).toEqual([]);
    expect(dueOf(b, '2027-09-28')).toBe('2028-01-22');
  });

  it('“年底谈涨薪”，在年底过去之前还会再来，不会一下跳到明年', () => {
    let b = bag('x', { when: '年底跟老板谈涨工资的时候', created: at(TODAY), due: '2026-12-23' });
    const came: string[] = [];
    for (const day of ['2026-12-23', '2026-12-26', '2026-12-31']) {
      b = { ...b, ...afterOpen(b, true, day), log: [...b.log, opened(day)] };
      came.push(b.due);
    }
    expect(came).toEqual(['2026-12-26', '2026-12-31', '2027-12-01']);
  });

  it('同一天改答案，以最后一次为准，不重复累加', () => {
    const b = bag('x', { gap: 7, log: [opened('2026-12-19', true, 3)] });
    const first = { ...b, ...afterOpen(b, true, TODAY), log: [...b.log, opened(TODAY, true, 7)] };
    expect(first.gap).toBe(17);
    expect(afterOpen(first, true, TODAY).gap).toBe(17);
    expect(afterOpen(first, false, TODAY).gap).toBe(2);
    expect(whyToday(first, ctx())).toBe('今天拆过一次，想起来了');
  });
});

describe('日期', () => {
  it('跨夏令时、跨年都按本地的一天算', () => {
    expect(addDays('2026-12-31', 1)).toBe('2027-01-01');
    expect(addDays('2028-02-28', 1)).toBe('2028-02-29');
    expect(daysBetween('2026-03-01', '2026-04-01')).toBe(31);
    expect(dayOf(new Date(2026, 11, 22, 23, 59).getTime())).toBe('2026-12-22');
  });
  it('说法精确到天', () => expect(['2026-12-22', '2026-12-21', '2026-11-30', '2026-09-01', '2024-10-01'].map((d) => sayAgo(d, TODAY))).toEqual(['今天', '昨天', '22 天前', '3 个月前', '2 年 2 个月前']));
});
