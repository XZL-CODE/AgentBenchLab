import { describe, expect, it } from 'vitest';
import { mergeDraft, sameBag } from '../../src/core/merge.ts';
import type { Matter } from '../../src/core/types.ts';

const draft = (blocks: [string, string][], text = '标题'): Matter => ({ id: 'm', text, created: 1, updated: 1, done: 0, no: [], blocks: blocks.map(([id, t]) => ({ id, k: 'mine', text: t })) });
const texts = (m: Matter) => m.blocks.map((b) => b.text);

describe('两个标签页写同一份草稿', () => {
  it('各写各的段落，都留住', () => {
    const theirs = draft([['a', '甲写的'], ['b', '旧二']]);
    const ours = draft([['a', '旧一'], ['b', '乙写的']]);
    expect(texts(mergeDraft(theirs, ours, new Map([['b', '旧二']])))).toEqual(['甲写的', '乙写的']);
  });
  it('写了同一段，两份都留，不覆盖', () => {
    const m = mergeDraft(draft([['a', '开头。甲接着写']]), draft([['a', '开头。乙接着写']]), new Map([['a', '开头。']]));
    expect(texts(m)).toEqual(['开头。乙接着写', '开头。甲接着写']);
    // 再合一次不会越合越多
    expect(texts(mergeDraft(m, draft([['a', '开头。乙接着写，又一句']]), new Map([['a', '开头。乙接着写']])))).toEqual(['开头。乙接着写，又一句', '开头。甲接着写']);
  });
  it('只有自己在写时，就是普通保存', () => {
    expect(texts(mergeDraft(draft([['a', '一']]), draft([['a', '一二三']]), new Map([['a', '一']])))).toEqual(['一二三']);
  });
  it('新加的段落插在原来的位置', () => {
    expect(texts(mergeDraft(draft([['a', '一'], ['c', '三']]), draft([['a', '一'], ['b', '二'], ['c', '三']]), new Map([['b', '']])))).toEqual(['一', '二', '三']);
  });
});

it('标题相同、网址不同的书签是两条；同一段话补上链接是同一条', () => {
  expect(sameBag({ text: '首页', url: 'https://a.com/' }, { text: '首页', url: 'https://b.com/' })).toBe(false);
  expect(sameBag({ text: '一段话', url: '' }, { text: '一段话', url: 'https://b.com/' })).toBe(true);
});
