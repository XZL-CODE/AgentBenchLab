/**
 * 示例空间的内容：模拟一个人用了三周以后的样子。
 * 全部为本产品编写，不是真实引文；出处一律以"示例"开头。存放在单独的数据库里。
 */
import { addDays, dayOf, daysBetween } from './day.ts';
import { firstDue } from './schedule.ts';
import type { Bag, Later, Matter } from './types.ts';

const DAY = 86_400_000;

type Step =
  | [ago: number, k: 'open', ok: boolean, guess?: string]
  | [ago: number, k: 'note', text: string]
  | [ago: number, k: 'again' | 'rest'];

interface Seed {
  id: string;
  ago: number;
  text: string;
  when?: string;
  from?: string;
  url?: string;
  mark?: string;
  steps?: Step[];
  gap?: number;
  /** 距今天几天后来；不写则按规则算 */
  due?: number;
  rest?: true;
}

const SEEDS: Seed[] = [
  {
    id: 'demo-refuse',
    ago: 21,
    when: '下次要拒绝别人的时候',
    from: '示例 · 播客《把话说完》',
    text: '拒绝的时候别急着给理由。理由给得越细，对方越容易一条一条帮你解决掉，最后只剩下你不好意思。先说“这次我不参加”，停一下，等他开口。',
    mark: '理由给得越细，对方越容易一条一条帮你解决掉，最后只剩下你不好意思。',
    steps: [
      [20, 'open', true, '不要给太多理由'],
      [17, 'open', true],
      [17, 'note', '上周小周让我替他值班，我就是一条条解释，最后还是答应了。'],
    ],
    gap: 7,
    due: 0,
  },
  {
    id: 'demo-fire',
    ago: 19,
    when: '年底复盘的时候',
    from: '示例 · 一位运维同事的内部信',
    text: '总在救火的团队，往往不是缺人手，而是没有人被允许停下来修水管。每次复盘都写“加强沟通”，等于没写。真正该问的是：下一次起火前一天，我们能看到什么烟？',
    mark: '真正该问的是：下一次起火前一天，我们能看到什么烟？',
    steps: [[18, 'open', false], [16, 'open', true]],
    gap: 7,
    due: 9,
  },
  {
    id: 'demo-write',
    ago: 18,
    when: '写不出东西的时候',
    from: '示例 · 写作课笔记',
    text: '写作卡住，多半不是没想法，是同时在做两件事：一边写，一边当编辑。先允许自己写得很烂，把编辑关在门外，第二天早上再放他进来。',
    steps: [[17, 'open', false], [15, 'open', true, '先写烂稿'], [12, 'open', true]],
    gap: 17,
    due: 5,
  },
  {
    id: 'demo-pork',
    ago: 16,
    when: '周末想做红烧肉的时候',
    from: '示例 · 妈妈发来的语音，转成文字',
    text: '红烧肉不放水。五花肉焯完擦干，小火煎到四面金黄，把油倒掉一半再下冰糖。黄酒没过肉，盖上盖子四十分钟，中间别揭。',
    steps: [[11, 'open', false, '黄酒？冰糖先炒']],
    gap: 2,
  },
  {
    id: 'demo-homework',
    ago: 15,
    when: '陪孩子写作业想发火的时候',
    from: '示例 · 家长群里看到的',
    text: '孩子说“我不会”，常常是在问“我可以不会吗”。先别教，坐到旁边，说一句“这题看起来是挺烦的”。',
    steps: [[14, 'open', false]],
    gap: 2,
    due: 0,
  },
  {
    id: 'demo-stage',
    ago: 14,
    when: '要上台分享之前',
    from: '示例 · 读书笔记',
    text: '你以为大家都在盯着你看，心理学管这叫聚光灯效应。事实是，每个人都忙着担心别人在看自己。',
    steps: [[13, 'open', true]],
    gap: 7,
    due: 3,
  },
  {
    id: 'demo-tuesday',
    ago: 13,
    when: '又想辞职的时候',
    text: '决定要不要换工作，别拿现在最糟的一天，去比新公司的面试日。拿两边各自普通的一个星期二来比。',
    steps: [[12, 'open', true, '比普通的一天']],
    gap: 7,
    due: 2,
  },
  {
    id: 'demo-clock',
    ago: 12,
    when: '半夜醒了睡不着',
    from: '示例 · 朋友说的',
    text: '凌晨醒来别看钟。看一次，脑子就开始算还能睡几个小时，算完就真的醒了。把表扣过去，数呼气，数到十再从一开始。',
    steps: [[11, 'open', false]],
    gap: 2,
    due: 1,
  },
  {
    id: 'demo-sill',
    ago: 11,
    from: '示例 · 建筑散步手册',
    text: '老房子的窗台为什么都往外斜一点点？不是做歪了，是给雨水留的路。好的设计常常看起来像个失误。',
    due: 0,
  },
  {
    id: 'demo-meeting',
    ago: 10,
    when: '要拉人开会之前',
    text: '开会之前先写一行字：这个会开完，哪件事会变得不一样？写不出来，就改成发消息。',
    steps: [[9, 'open', true], [6, 'open', true, '写一行：会变得不一样的事']],
    gap: 7,
    due: 1,
  },
  {
    id: 'demo-father',
    ago: 9,
    when: '过年回家的时候',
    from: '示例 · 一篇写父亲的短文',
    text: '父亲年纪大了以后，我才发现他不是不会用手机，是不好意思问第二遍。后来我把步骤写成一张大字的纸，贴在冰箱上。他再也没有打电话来问，但会打电话来说：“今天又用上了。”',
  },
  {
    id: 'demo-saving',
    ago: 9,
    when: '月底对账',
    text: '存钱不是看月底剩下多少，是看发工资那天先转走多少。哪怕三百块，先转走的才算数。',
  },
  {
    id: 'demo-quarrel',
    ago: 8,
    when: '跟人吵起来的时候',
    from: '示例 · 调解员的一次讲座',
    text: '和人争执时，先把对方的意思用自己的话说一遍，说到他点头为止。很多架吵到这一步就吵不起来了。',
    steps: [[7, 'open', true]],
    gap: 7,
    due: 4,
  },
  {
    id: 'demo-sketch',
    ago: 6,
    from: '示例 · 公众号“图纸与铅笔”节选',
    text: '为什么开工之前一定要在纸上画草图？不是因为画出来好看，恰恰是因为草图难看。\n\n电脑里拉出来的方案，哪怕只想了五分钟，看上去也像已经定稿。别人不好意思提意见，自己也舍不得推翻。铅笔稿不一样，它一看就是没想完的东西，谁都敢伸手改两笔。\n\n所以我现在带新人，第一周不许开软件。每天画二十张，画完全部贴在墙上，下班前自己撕掉十五张。留下来的那五张，才值得打开电脑。\n\n撕掉的动作很重要。它让人明白，想法不值钱，挑选才值钱。',
    due: 0,
  },
  {
    id: 'demo-sale',
    ago: 5,
    text: '买东西前问一句：要是它今天不打折，我还会走进来吗？',
    due: 1,
  },
  {
    id: 'demo-photo',
    ago: 4,
    from: '示例 · 收藏的网页',
    url: 'https://example.com/quiet-photo',
    text: '怎样把一张照片拍出安静的感觉',
    due: 2,
  },
  {
    id: 'demo-run',
    ago: 17,
    text: '短跑的人看终点线，长跑的人看前面十米的路。',
    steps: [[16, 'open', true], [13, 'open', false], [13, 'rest']],
    rest: true,
  },
  {
    id: 'demo-fresh',
    ago: 0,
    when: '下次给新人讲东西的时候',
    text: '教别人时最容易漏掉的，是自己早就不觉得需要解释的那一步。',
  },
];

export function sampleData(now: number): { bags: Bag[]; matters: Matter[] } {
  const today = dayOf(now);
  const at = (ago: number, k = 0) => now - ago * DAY + k * 60_000;
  const bags = SEEDS.map((s, i): Bag => {
    const created = at(s.ago, i);
    const log = (s.steps ?? []).map((x, n): Later => {
      const t = at(x[0], n + 1);
      if (x[1] === 'open') return { t, k: 'open', ok: x[2], ...(x[3] ? { guess: x[3] } : {}) };
      if (x[1] === 'note') return { t, k: 'note', text: x[2] };
      return { t, k: x[1] };
    });
    const m = s.mark ? s.text.indexOf(s.mark) : -1;
    let due = s.due === undefined ? firstDue(s.when ?? '', addDays(today, -1)) : addDays(today, s.due);
    if (s.ago === 0 && s.due === undefined) due = addDays(today, 1);
    if (daysBetween(today, due) < 0) due = today;
    return {
      id: s.id,
      text: s.text,
      when: s.when ?? '',
      from: s.from ?? '',
      url: s.url ?? '',
      marks: m >= 0 ? [[m, m + s.mark!.length]] : [],
      created,
      updated: created,
      state: s.rest ? 'rest' : 'live',
      due,
      gap: s.gap ?? 1,
      skips: 0,
      log,
      sample: true,
    };
  });

  const fire = bags.find((b) => b.id === 'demo-fire')!;
  const write = bags.find((b) => b.id === 'demo-write')!;
  const q1 = '总在救火的团队，往往不是缺人手，而是没有人被允许停下来修水管。';
  const talk: Matter = {
    id: 'demo-talk',
    text: '年底要给团队做一次分享，想讲讲为什么我们总在救火，又不想讲成批斗会',
    created: at(5),
    updated: at(2),
    done: 0,
    blocks: [
      { id: 'demo-b1', k: 'mine', text: '开头先放今年 11 次告警的时间表，不点评，让大家自己看。' },
      { id: 'demo-b2', k: 'quote', text: q1, bag: fire.id, from: fire.from, url: '' },
      { id: 'demo-b3', k: 'mine', text: '接上我们自己的例子：三月那次扩容，其实两周前就有人在群里提过。不是没人看见，是没人有空停下来。' },
    ],
    no: [],
    sample: true,
  };
  fire.log.push({ t: at(4), k: 'use', matter: talk.id, title: talk.text, quote: q1 });

  const weekend: Matter = {
    id: 'demo-weekend',
    text: '老同学拉我入伙搞副业，我不想参加，怎么拒绝才不伤感情',
    created: at(1),
    updated: at(1),
    done: 0,
    blocks: [],
    no: [],
    sample: true,
  };

  const q2 = '先允许自己写得很烂，把编辑关在门外，第二天早上再放他进来。';
  const letter: Matter = {
    id: 'demo-letter',
    text: '给表妹写封信，她论文写不下去了',
    created: at(13),
    updated: at(11),
    done: at(11),
    blocks: [
      { id: 'demo-b4', k: 'mine', text: '你说每天坐在电脑前，写一句删一句。我以前也这样，后来看到一段话：' },
      { id: 'demo-b5', k: 'quote', text: q2, bag: write.id, from: write.from, url: '' },
      { id: 'demo-b6', k: 'mine', text: '今晚先写三百字最烂的，别改，发给我，我保证不看。' },
    ],
    no: [],
    sample: true,
  };
  write.log.push({ t: at(11), k: 'use', matter: letter.id, title: letter.text, quote: q2 });

  return { bags, matters: [talk, weekend, letter] };
}
