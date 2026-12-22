import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { parseLexicon, tokenize } from '../../src/core/lexicon.ts';
import { likely, Matcher } from '../../src/core/match.ts';
import { situationName, situations } from '../../src/core/sayings.ts';

const file = readFileSync(new URL('../../public/lexicon.bin', import.meta.url));
const lex = parseLexicon(file.buffer.slice(file.byteOffset, file.byteOffset + file.byteLength) as ArrayBuffer);
const DOCS: [string, string, string?][] = [
  ['no', '答应别人之前先停三秒。这三秒里你会发现，自己其实并不想去。', '下次不好意思拒绝的时候'],
  ['sleep', '凌晨醒了别看手机，屏幕一亮，脑子就上班了。'],
  ['plant', '绿萝叶子发黄，多半是浇水太勤，土干透了再浇。'],
  ['fish', '煎鱼之前把鱼身擦干，锅烧热再下油，就不会粘。'],
  ['money', '借出去的钱，数目要以不还也不心疼为准。'],
  ['write', '写不出开头，就先写结尾。'],
];
const make = () => {
  const m = new Matcher(lex);
  for (const [id, text, when = ''] of DOCS) m.put({ id, text, when, from: '', notes: [] });
  return m;
};

describe('词表', () => {
  it('分词稳定', () => expect(tokenize(lex, '同事想让我帮忙做PPT，不知道怎么推掉').map((t) => t.w)).toEqual(expect.arrayContaining(['同事', '帮忙', 'ppt', '推掉'])));
  it('分词不丢字，位置对得上原文', () => {
    const s = '今天ABC去了3.5公里外的“老地方”，囧。';
    for (const t of tokenize(lex, s)) expect(s.slice(t.at, t.at + t.len).toLowerCase()).toBe(t.w);
  });
  it('损坏的文件直接报错，不带病运行', () => {
    expect(() => parseLexicon(new ArrayBuffer(4))).toThrow();
    expect(() => parseLexicon((file.buffer as ArrayBuffer).slice(file.byteOffset, file.byteOffset + 9999))).toThrow();
  });
});

describe('手头的事对上锦囊', () => {
  it.each([
    ['小周又让我替他值班，我开不了口说不', 'no'],
    ['又是三点醒，再也睡不着', 'sleep'],
    ['阳台那盆绿植快被我养死了', 'plant'],
    ['鱼皮又粘在锅上', 'fish'],
    ['表弟找我周转两万块', 'money'],
    ['稿子卡在第一段，删了写写了删', 'write'],
  ])('%s → %s', (q, id) => expect(make().query(q)[0]?.id).toBe(id));

  it('说不出理由的只能算"离得最近"，而且只用来补足三只', () => {
    for (const q of ['小周又让我替他值班', '今天开会讨论预算', '周末想去爬山', '手机屏幕碎了']) {
      const hits = make().query(q);
      const near = hits.filter((h) => h.level === 'near');
      for (const h of hits) if (h.level === 'maybe') expect(h.pairs.length > 0 || h.margin > -0.41).toBe(true);
      if (near.length) expect(hits.length).toBeLessThanOrEqual(3);
      // 离得最近的永远排在有把握的后面
      expect(hits.slice(hits.length - near.length).every((h) => h.level === 'near')).toBe(true);
    }
  });
  it('理由里的词确实写在那只锦囊里', () => {
    for (const h of make().query('借钱给朋友，又不好意思催')) {
      const d = DOCS.find((x) => x[0] === h.id)!;
      for (const p of h.pairs) expect((d[1] + (d[2] ?? '')).toLowerCase()).toContain(p.theirs);
    }
  });
  it('原文里明明有的词，不会说成没有', () => {
    const m = new Matcher(lex);
    m.put({ id: 'night', text: '半夜想的事都先别当真，天亮再说。', when: '', from: '', notes: [] });
    m.put({ id: 'x', text: '修水管之前先找总阀门。', when: '搬家打包那天', from: '', notes: [] });
    const [h] = m.query('半夜总在想工作的事');
    expect(h?.id).toBe('night');
    expect(h!.pairs.map((p) => p.theirs)).toContain('半夜');
  });
  it('标成"对得上"的，至少有一条站得住的理由', () => {
    for (const q of ['合同到期想让公司多给点钱', '晨跑总是岔气', '腰椎疼了一周', '客户又改需求']) for (const h of make().query(q)) if (h.level === 'sure') expect(h.pairs.some((p) => p.gain >= 0.7)).toBe(true);
  });
  it.each([
    ['开不了口的时候', '先把那句最难的话写下来，念三遍。', '想让房东退押金，一直开不了口'],
    ['拉不下脸的时候', '面子是借来的，迟早要还。', '想找老同学帮忙，又拉不下脸'],
    ['下不来台的时候', '先笑一下，再说一句是我没讲清楚。', '当着全组的面被问住，下不来台'],
  ])('签和事里写了一样的口头话，就算“对得上”，理由写整句：%s', (when, text, q) => {
    const m = make();
    m.put({ id: 'it', text, when, from: '', notes: [] });
    const h = m.query(q)[0]!;
    expect([h.id, h.level]).toEqual(['it', 'sure']);
    expect(h.pairs[0]).toMatchObject({ theirs: when.replace('的时候', ''), same: true });
  });
  it('理由具体但把握不足的，只说“可能”；碰巧都有个常见词的，连“可能”也不说', () => {
    const m = make();
    m.put({ id: 'deal', text: '合同里最贵的四个字是“视情况而定”。凡是没写死的，将来都要靠吵架来定。', when: '', from: '', notes: [] });
    m.put({ id: 'check', text: '父母不肯体检，别讲道理。就说公司发了两张体检券，下个月过期。', when: '', from: '', notes: [] });
    const hit = m.query('下周签装修合同，不知道该注意什么')[0]!;
    expect([hit.id, hit.level, likely(hit)]).toEqual(['deal', 'maybe', true]);
    expect(m.query('公司年会要不要报名唱歌').some(likely)).toBe(false);
  });
  it.each(['先把这件事办完', '后来他就走了', '本来想好好说'])('“先”“后来”“本来”这种哪儿都有的词，不当理由：%s', (q) => {
    const m = make();
    m.put({ id: 'odd', text: '后来他先把话说完，本来以为没事了。', when: '', from: '', notes: [] });
    for (const h of m.query(q)) for (const p of h.pairs) expect(['先', '后来', '本来']).not.toContain(p.theirs);
  });
  it('一个字碰巧相同，不算数：蓝牙耳机和牙没有关系', () => {
    const m = make();
    m.put({ id: 'pack', text: '收行李从头到脚过一遍：头发、眼睛、牙、脸、脚。', when: '出差前一晚', from: '', notes: [] });
    expect(m.query('蓝牙耳机老断，怎么弄').filter((h) => h.id === 'pack' && h.level === 'sure')).toEqual([]);
  });
  it.each(['周末要把旧沙发送走', '同事走了以后，他的活全归我'])('不把日常的事扯到生离死别上：%s', (q) => {
    const m = make();
    m.put({ id: 'gone', text: '奶奶去世以后，最先忘掉的是声音，所以趁早录下来。', when: '', from: '', notes: [] });
    expect(m.query(q).filter((h) => h.id === 'gone' && h.level !== 'near')).toEqual([]);
  });
  it('给出的片段就在原文里', () => {
    const h = make().query('不好意思拒绝')[0]!;
    expect(DOCS[0]![1].slice(h.span.start, h.span.end).length).toBeGreaterThan(5);
  });
  it('毫不相干就空手而归', () => expect(make().query('报销系统登录不上').filter((h) => h.level === 'sure')).toEqual([]));
  it('没有实词时不硬找', () => expect(make().query('嗯嗯，那个，就是')).toEqual([]));
  it('跳过的不出现，删掉的找不到', () => {
    const m = make();
    expect(m.query('又睡不着', new Set(['sleep'])).some((h) => h.id === 'sleep')).toBe(false);
    m.drop('sleep');
    expect(m.query('又睡不着').some((h) => h.id === 'sleep')).toBe(false);
  });
  it('提示词都来自你自己的锦囊，点了就把那只提上来', () => {
    const m = make();
    const all = DOCS.map((d) => d[1] + (d[2] ?? '')).join();
    for (const w of m.suggest('天花板都看熟了，明天还有会')) expect(all).toContain(w);
    expect(m.query('天花板都看熟了', new Set(), ['凌晨'])[0]?.id).toBe('sleep');
  });
});

describe('说法对照表', () => {
  it('同一处境的不同说法归到一起', () => {
    const name = (s: string) => [...situations(s).keys()].map(situationName);
    expect(name('我不想去')).toContain('拒绝');
    expect(name('又在推掉一个饭局')).toContain('拒绝');
    expect(name('手心冒汗')).toContain('紧张');
  });
  it.each(['他提醒了我一句', '上台阶的时候慢一点', '出差订酒店', '她总结得很好'])('不会从词中间截出别的意思：%s', (s) => {
    const names = [...situations(s, tokenize(lex, s)).keys()].map(situationName);
    for (const wrong of ['失眠', '紧张', '咖啡']) expect(names).not.toContain(wrong);
  });
  it.each([
    ['昨晚又睁着眼到三点', '失眠'],
    ['我开不了口', '拒绝'],
    ['手心冒汗', '紧张'],
    ['又磨磨蹭蹭地写作业', '陪孩子写作业'],
  ])('正常说法照样认得：%s', (s, want) => expect([...situations(s, tokenize(lex, s)).keys()].map(situationName)).toContain(want));
  it('同一位置只认最长的说法', () => expect([...situations('睡不着').values()]).toEqual(['睡不着']));
});
