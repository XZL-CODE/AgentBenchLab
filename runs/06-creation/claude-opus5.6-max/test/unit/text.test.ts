import { describe, expect, it } from 'vitest';
import { cueOf, plans, readBookmarks, readSource, safeUrl, splitsByDefault } from '../../src/core/batch.ts';
import { decodeText, notText } from '../../src/core/decode.ts';
import { identity } from '../../src/core/merge.ts';
import { passages, sentences, tidy } from '../../src/core/text.ts';

const cut = (s: string, f = sentences) => f(s).map((x) => s.slice(x.start, x.end));

describe('断句', () => {
  it('引号跟着句子走，不丢字', () => {
    const s = '他说：“走吧。”我没动！真的？\n下一行……还有';
    expect(cut(s)).toEqual(['他说：“走吧。”', '我没动！', '真的？', '下一行……', '还有']);
    expect(cut(s).join('')).toBe(s.replace('\n', ''));
  });
  it('英文句号不切小数和缩写', () => expect(cut('Version 3.5 is out. Try it.')).toEqual(['Version 3.5 is out.', 'Try it.']));
  it('太短的句子并到旁边', () => expect(cut('嗯。后来我才明白，那天晚上他在门口站了很久。', passages)).toEqual(['嗯。后来我才明白，那天晚上他在门口站了很久。']));
});

describe('认出处，只挪位置不改字', () => {
  it.each([
    ['正文一句。\n——《书名》', { text: '正文一句。', from: '《书名》', url: '' }],
    ['少即是多。——某个设计师', { text: '少即是多。', from: '某个设计师', url: '' }],
    ['正文。\n来源：某公众号\nhttps://example.com/x', { text: '正文。', from: '某公众号', url: 'https://example.com/x' }],
    ['他说——我不想去，但还是去了。', { text: '他说——我不想去，但还是去了。', from: '', url: '' }],
    ['没有出处的一段话', { text: '没有出处的一段话', from: '', url: '' }],
    ['灯灭了。——然后转身走了', { text: '灯灭了。——然后转身走了', from: '', url: '' }],
    ['我站在门口。\n——而她还没有回来', { text: '我站在门口。\n——而她还没有回来', from: '', url: '' }],
    ['少说两句。\n——我妈', { text: '少说两句。', from: '我妈', url: '' }],
    ['人生没有白走的路。——每一步都算数', { text: '人生没有白走的路。——每一步都算数', from: '', url: '' }],
    ['npm run build\n--verbose', { text: 'npm run build\n--verbose', from: '', url: '' }],
    ['少说两句。\n—— 一位不愿具名的老师傅', { text: '少说两句。\n—— 一位不愿具名的老师傅', from: '', url: '' }],
  ])('%s', (s, want) => expect(readSource(s)).toEqual(want));
  it('首行缩进照原样留着，只去掉前后空行', () => {
    expect(tidy('\n  \n    def f():\n        return 1\n\n')).toBe('    def f():\n        return 1');
    expect(readSource('　　老房子的门是朝北开的。\n——《旧居》')).toEqual({ text: '　　老房子的门是朝北开的。', from: '《旧居》', url: '' });
  });
  it('危险链接不收', () => expect(['javascript:alert(1)', 'file:///etc/passwd', '不是链接'].map(safeUrl)).toEqual(['', '', '']));
});

describe('成批拆分', () => {
  const first = (s: string) => plans(s)[0];
  it('空行', () => expect(first('一一\n\n二二\n——某人\n\n三三')).toMatchObject({ mode: 'blank', items: [{ text: '一一' }, { text: '二二', from: '某人' }, { text: '三三' }] }));
  it('序号，续行归上一条', () => expect(first('1. 早起\n2. 喝水\n3. 走路\n还要带伞')?.items.map((i) => i.text)).toEqual(['早起', '喝水', '走路\n还要带伞']));
  it('小数不会被当成序号', () => expect(plans('3.5 是个好分数\n4.2 也不错').some((p) => p.mode === 'list')).toBe(false));
  it('分隔线', () => expect(first('第一\n---\n第二\n两行')).toMatchObject({ mode: 'rule', items: [{ text: '第一' }, { text: '第二\n两行' }] }));
  it('一个字也是一条，不会悄悄丢掉', () => expect(first('忍\n\n等一等再说\n\n静')?.items.map((i) => i.text)).toEqual(['忍', '等一等再说', '静']));
  it('正文里碰巧有“一、二、三”，不会被削掉一截', () =>
    expect(plans('一、二、三，木头人\n小时候在巷子口玩\n天黑了才回家').find((p) => p.mode === 'line')?.items[0]!.text).toBe('一、二、三，木头人'));
  it('文章里用来分节的横线，不会一贴就被拆开', () => {
    const part = '这一节讲的是怎样把一件很长的事说清楚。'.repeat(20);
    expect(splitsByDefault(first(`${part}\n---\n${part}`))).toBe(false);
    expect(splitsByDefault(first('第一条\n---\n第二条'))).toBe(true);
  });
  it('Kindle 标注', () =>
    expect(first('书名A (作者)\n- 您在位置 #12-15的标注 | 添加于 2023年1月1日\n\n划线内容\n==========\n书名B\n- 您在第 3 页的笔记 | 添加于 2023年1月2日\n\n想法内容\n==========\n')).toMatchObject({ mode: 'kindle', items: [{ text: '划线内容', from: '书名A (作者)' }, { text: '想法内容', from: '书名B' }] }));
  it('一行一条时，“——谁说的”跟着上一条，不另算', () =>
    expect(plans('少说两句。\n——外婆\n先擦干再下锅。\n别在气头上回消息。\n——《慢一点》\nhttps://example.com/a').find((p) => p.mode === 'line')?.items).toEqual([
      { text: '少说两句。', from: '外婆', url: '' },
      { text: '先擦干再下锅。', from: '', url: '' },
      { text: '别在气头上回消息。', from: '《慢一点》', url: 'https://example.com/a' },
    ]));
  it('微信读书划线：只要划线，书名作者归到出处', () =>
    expect(first('《慢一点》\n\n某作者\n3个笔记\n\n第一章 开始\n\n◆ 第一句划线。\n\n◆ 第二句划线，\n分成两行。\n\n第二章 之后\n\n◆ 第三句。\n\n-- 来自微信读书')).toEqual({
      mode: 'weread',
      items: [
        { text: '第一句划线。', from: '《慢一点》 某作者', url: '' },
        { text: '第二句划线，\n分成两行。', from: '《慢一点》 某作者', url: '' },
        { text: '第三句。', from: '《慢一点》 某作者', url: '' },
      ],
    }));
  it('书签文件', () =>
    expect(readBookmarks('<DL><DT><A HREF="https://www.example.com/a?x=1&amp;y=2" ADD_DATE="1">标题 &amp; 副题</A><DT><A HREF="javascript:1">坏的</A></DL>')).toEqual([{ text: '标题 & 副题', from: 'example.com', url: 'https://www.example.com/a?x=1&y=2' }]));
});

it('书签里有坏掉的字符编号，也不会整份读不出来', () =>
  expect(readBookmarks('<A HREF="https://example.com/">标题&#99999999;&#x110000;还在</A>')[0]!.text).toBe('标题还在'));

describe('拆开前的线索，不能就是答案', () => {
  const cue = (text: string, when = '') => cueOf({ text, when, marks: [] });
  it('优先用自己写的签', () => expect(cue('正文', '下次开会前')).toEqual({ kind: 'label', text: '下次开会前' }));
  it.each(['少即是多', '买东西前问一句：要是它今天不打折，我还会走进来吗？', '嗯。后来我才明白，那天晚上他在门口站了很久。', '真正的自由不是想做什么就做什么。'])('只露开头：%s', (s) => {
    const c = cue(s).text;
    expect(s.startsWith(c)).toBe(true);
    expect(c.length).toBeGreaterThan(1);
    expect(c.length).toBeLessThanOrEqual(Math.ceil(s.length * 0.65));
  });
});

describe('查重宁可多存，不可误丢', () => {
  it('只忽略空白和换行', () => expect(identity(' 同一段话，\n 换行不同。')).toBe(identity('同一段话， 换行不同。')));
  it.each([
    ['不，要放弃。', '不要放弃。'],
    ['体温 -5 度', '体温 5 度'],
    ['if (a > b) return a;', 'if (a < b) return a;'],
  ])('差一个标点意思就变了：%s / %s', (a, b) => expect(identity(a)).not.toBe(identity(b)));
});

describe('不是文本的文件，说清楚是什么、怎么办', () => {
  const buf = (...b: number[]) => Uint8Array.from(b).buffer;
  it.each([
    ['docx', buf(0x50, 0x4b, 3, 4, 20, 0), 'Word'],
    ['旧 doc', buf(0xd0, 0xcf, 0x11, 0xe0, 0xa1), 'Word'],
    ['pdf', new TextEncoder().encode('%PDF-1.7').buffer, 'PDF'],
    ['png', buf(0x89, 0x50, 0x4e, 0x47, 13, 10), '图片'],
    ['jpg', buf(0xff, 0xd8, 0xff, 0xe0), '图片'],
  ])('%s', (_, b, said) => expect(notText(b)).toContain(said));
  it('文字文件不受影响', () => expect(['慢慢来', '', 'PK 是对决的意思', '\ufeff带标记'].map((s) => notText(new TextEncoder().encode(s).buffer))).toEqual(['', '', '', '']));
});

describe('认出文件编码', () => {
  const S = '第一条：别急着反驳，先复述一遍。\n\n第二条：把最怕的那件事写下来。';
  // GBK、Big5 没有现成的编码器，用已知字节
  const gbk = Uint8Array.from([0xc2, 0xfd, 0xc2, 0xfd, 0xc0, 0xb4, 0xa3, 0xac, 0xb2, 0xbb, 0xd3, 0xc3, 0xbc, 0xb1, 0xa1, 0xa3]); // 慢慢来，不用急。
  const big5 = Uint8Array.from([0xba, 0x43, 0xba, 0x43, 0xa8, 0xd3, 0xa1, 0x41, 0xa4, 0xa3, 0xa5, 0xce, 0xab, 0xe6, 0xa1, 0x43]); // 慢慢來，不用急。
  const utf16 = (s: string, little: boolean, bom: boolean) => {
    const v = new DataView(new ArrayBuffer((s.length + (bom ? 1 : 0)) * 2));
    let k = 0;
    if (bom) v.setUint16(k++ * 2, 0xfeff, little);
    for (const c of s) v.setUint16(k++ * 2, c.charCodeAt(0), little);
    return v.buffer;
  };
  it('UTF-8，带不带标记都行，里面真有替换符也不误判', () => {
    expect(decodeText(new TextEncoder().encode(S).buffer)).toBe(S);
    expect(decodeText(new TextEncoder().encode('\ufeff' + S).buffer)).toBe(S);
    const odd = '原文里有坏字符：\ufffd\ufffd\ufffd\ufffd\ufffd，照样要在。';
    expect(decodeText(new TextEncoder().encode(odd).buffer)).toBe(odd);
  });
  it('GBK 和 Big5', () => {
    expect(decodeText(gbk.buffer)).toBe('慢慢来，不用急。');
    expect(decodeText(big5.buffer)).toBe('慢慢來，不用急。');
  });
  it('UTF-16', () => {
    expect(decodeText(utf16(S, true, true))).toBe(S);
    expect(decodeText(utf16(S, false, true))).toBe(S);
    expect(decodeText(utf16('Notes: first, second.\n' + S, true, false))).toContain('first, second');
  });
});
