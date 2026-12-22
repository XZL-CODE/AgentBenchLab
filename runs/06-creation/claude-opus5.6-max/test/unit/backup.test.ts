import { describe, expect, it } from 'vitest';
import { draftToMarkdown, draftToText, readBackup, toBackup, toMarkdown } from '../../src/core/backup.ts';
import type { Bag, Matter } from '../../src/core/types.ts';

let n = 0;
const id = () => `new${++n}`;
const NOW = new Date('2026-12-22T10:00:00').getTime();
const bag: Bag = { id: 'a', text: '原文一句。\n第二行。', when: '下次开会前', from: '某书', url: 'https://example.com/', marks: [[0, 5]], created: NOW - 9e8, updated: NOW - 5e8, state: 'live', due: '2026-12-25', gap: 7, skips: 1, log: [{ t: NOW - 6e8, k: 'open', ok: true, guess: '记得一点' }, { t: NOW - 5e8, k: 'use', matter: 'm', title: '开会', quote: '原文一句。' }] };
const matter: Matter = { id: 'm', text: '开会', created: 1, updated: 2, done: 0, no: [], blocks: [{ id: 'x', k: 'quote', text: '原文一句。', bag: 'a', from: '某书', url: '' }, { id: 'y', k: 'mine', text: '我的话' }] };
const json = (b: Bag[] = [bag], m: Matter[] = [matter]) => JSON.stringify(toBackup(b, m, NOW));

describe('备份', () => {
  it('导出再导入，一字不差', () => {
    const r = readBackup(json(), [], [], NOW, id);
    expect(r.bags).toEqual([bag]);
    expect(r.matters).toEqual([matter]);
    expect(r).toMatchObject({ fresh: 1, joined: 0, both: 0, same: 0, broken: 0 });
  });
  it('再导一次，什么都不变', () => {
    const r = readBackup(json(), [bag], [matter], NOW, id);
    expect(r).toMatchObject({ bags: [], matters: [], same: 2 });
  });
  it('两边都有的，经历合在一起，两边写的字都在', () => {
    const here: Bag = { ...bag, when: '这台电脑写的签', updated: NOW, log: [...bag.log, { t: NOW - 1000, k: 'note', text: '这台写的感想' }] };
    const there: Bag = { ...bag, when: '那台电脑写的签', updated: NOW - 100, log: [...bag.log, { t: NOW - 2000, k: 'note', text: '那台写的感想' }] };
    for (const [a, b] of [[here, there], [there, here]] as const) {
      const r = readBackup(json([b], []), [a], [], NOW, id);
      expect(r).toMatchObject({ joined: 1, fresh: 0, both: 0 });
      const all = JSON.stringify(r.bags[0]);
      for (const s of ['这台写的感想', '那台写的感想', '这台电脑写的签', '那台电脑写的签']) expect(all).toContain(s);
      expect(r.bags[0]!.when).toBe('这台电脑写的签');
    }
  });
  it('编号相同但原文改得不一样，两份都留', () => {
    const r = readBackup(json([{ ...bag, text: '那台电脑上改过的原文。', updated: NOW + 9 }], []), [bag], [], NOW, id);
    expect(r).toMatchObject({ both: 1, joined: 0 });
    expect(r.bags).toHaveLength(1);
    expect(r.bags[0]!.id).not.toBe(bag.id);
  });
  it('编号不同但一字不差的，不会变成两只', () => {
    const r = readBackup(json([{ ...bag, id: 'other' }], []), [bag], [], NOW, id);
    expect(r).toMatchObject({ fresh: 0, both: 0, same: 1 });
  });
  it('草稿各写各的，两份都留；一份包含另一份的，留全的那份', () => {
    const block = (text: string): Matter['blocks'] => [{ id: 'y', k: 'mine', text }];
    const more = { ...matter, blocks: block('先写了一句，后来又接着写。'), updated: NOW };
    const less = { ...matter, blocks: block('先写了一句'), updated: NOW + 5 };
    expect(readBackup(json([], [less]), [], [more], NOW, id)).toMatchObject({ matters: [], same: 1 });
    expect(readBackup(json([], [more]), [], [less], NOW, id).matters).toEqual([more]);
    const other = { ...matter, blocks: block('完全另写的一段'), updated: NOW + 5 };
    const r = readBackup(json([], [other]), [], [more], NOW, id);
    expect(r.bothMatters).toBe(1);
    expect(r.matters[0]!.id).not.toBe(matter.id);
  });
  it('再长也不截断', () => {
    const long: Bag = { ...bag, text: '长'.repeat(300_000), when: '签'.repeat(900), from: '源'.repeat(900), marks: [] };
    expect(readBackup(json([long], []), [], [], NOW, id).bags[0]).toEqual(long);
  });
  it('同一份备份里编号重复的，只算一只', () => {
    const r = readBackup(json([bag, bag], []), [], [], NOW, id);
    expect(r.bags).toHaveLength(1);
  });
  it('示例不进备份；每天几只、“这不是日子”都带得走', () => {
    const out = toBackup([bag, { ...bag, id: 's', sample: true }], [matter, { ...matter, id: 't', sample: true }], NOW, 5);
    expect([out.bags.map((b) => b.id), out.matters.map((m) => m.id)]).toEqual([['a'], ['m']]);
    expect(readBackup(JSON.stringify(out), [], [], NOW, id).daily).toBe(5);
    const plain: Bag = { ...bag, plain: true };
    expect(readBackup(json([plain], []), [], [], NOW, id).bags).toEqual([plain]);
  });
  it('合并时，“这不是日子”跟着它那行签走', () => {
    const signed: Bag = { ...bag, when: '周末聚会冷场的时候', whenDay: '2026-12-10', plain: true, updated: NOW - 100 };
    const { plain: _, whenDay: __, ...bare } = signed;
    const later: Bag = { ...bare, when: '', updated: NOW };
    // 本机这只没写签，备份里那只写过
    expect(readBackup(json([signed], []), [later], [], NOW, id).bags[0]).toMatchObject({ when: '周末聚会冷场的时候', whenDay: '2026-12-10', plain: true });
    // 反过来，本机的本来就全，什么都不用写
    expect(readBackup(json([later], []), [signed], [], NOW, id)).toMatchObject({ bags: [], same: 1 });
    const resigned: Bag = { ...bare, when: '下周三', whenDay: '2026-12-20', updated: NOW };
    const r = readBackup(json([resigned], []), [signed], [], NOW, id).bags[0]!;
    expect([r.when, r.whenDay, r.plain]).toEqual(['下周三', '2026-12-20', undefined]);
  });
  it('标题删空了、草稿还在的事，照样导得回来', () => {
    const m = { ...matter, text: '' };
    expect(readBackup(json([], [m]), [], [], NOW, id).matters).toEqual([m]);
  });
  it('编号被改坏的，换一个能用的，内容不丢', () => {
    const r = readBackup(json([{ ...bag, id: '../%E0%A4%A?x#y' }], []), [], [], NOW, id);
    expect(r.bags[0]!.text).toBe(bag.text);
    expect(r.bags[0]!.id).toMatch(/^[\w-]+$/);
  });
  it('坏文件给出能看懂的说明', () => {
    expect(() => readBackup('{', [], [], NOW, id)).toThrow('没下载完整');
    expect(() => readBackup('{"a":1}', [], [], NOW, id)).toThrow('不是锦囊导出的备份');
    expect(() => readBackup('{"app":"jinnang","version":"9"}', [], [], NOW, id)).toThrow('更新的版本');
  });
  it('缺字段、错类型、危险链接都能扛住', () => {
    const r = readBackup(JSON.stringify({ app: 'jinnang', version: 1, bags: [{ id: 'x', text: '只有这些', url: 'javascript:alert(1)', due: '不是日期', gap: -5, marks: [[0, 999], 'x'], log: [{ k: '未知' }, null] }, { id: 'y' }, 3, null] }), [], [], NOW, id);
    expect(r.broken).toBe(3);
    expect(r.bags[0]).toMatchObject({ text: '只有这些', url: '', due: '2026-12-23', gap: 1, marks: [], log: [], state: 'live' });
  });
});

describe('带走', () => {
  it('草稿里的引文总带着出处', () => {
    expect(draftToText(matter)).toBe('「原文一句。」（某书）\n\n我的话');
    expect(draftToMarkdown(matter)).toBe('## 开会\n\n> 原文一句。\n>\n> —— 某书\n\n我的话\n');
  });
  it('Markdown 里能看到原文和后来', () => {
    const md = toMarkdown([bag], [matter], NOW);
    for (const s of ['## 下次开会前', '> 原文一句。\n> 第二行。', '出处：某书', '拆开，想起来了', '用在「开会」']) expect(md).toContain(s);
  });
});
