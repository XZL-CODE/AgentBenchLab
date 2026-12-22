/**
 * 看懂"什么时候拆"里的时间。
 *
 * 只处理说得清的时间：具体日期、相对日期、星期、月份、季节、节日。
 * 看不懂就返回 null，按"处境"对待，交给手头的事去匹配。绝不猜。
 */
import { addDays, daysBetween, fromDay, sayDate, toDay, WEEK, type Day } from './day.ts';

export type Timing =
  /** 某一天，只来一次 */
  | { kind: 'on'; day: Day; said: string }
  /**
   * 每逢，如周一、月底、冬天、春节前后。
   * always：写了"每"字，次次都来；没写的，只是挑这样的日子来，间隔照样越拉越长
   */
  | { kind: 'every'; rule: string; said: string; always?: true };

const DIGIT: Record<string, number> = { 〇: 0, 零: 0, 一: 1, 二: 2, 两: 2, 三: 3, 四: 4, 五: 5, 六: 6, 七: 7, 八: 8, 九: 9 };

/** 识别 1–99 的阿拉伯或中文数字 */
export function num(s: string): number {
  if (/^\d+$/.test(s)) return Number(s);
  if (s === '半') return 0.5;
  if (s === '几') return 3;
  const t = s.indexOf('十');
  if (t < 0) return s.length === 1 ? (DIGIT[s] ?? NaN) : NaN;
  const hi = t === 0 ? 1 : (DIGIT[s.slice(0, t)] ?? NaN);
  const lo = t === s.length - 1 ? 0 : (DIGIT[s.slice(t + 1)] ?? NaN);
  return hi * 10 + lo;
}

const N = '(\\d{1,3}|[一二两三四五六七八九]?十[一二三四五六七八九]?|[一二两三四五六七八九])';
const WD: Record<string, number> = { 一: 1, 二: 2, 三: 3, 四: 4, 五: 5, 六: 6, 日: 0, 天: 0, 末: 6, 1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 6, 7: 0 };
const WEEKWORD = '(?:周|星期|礼拜)';
/** "每周三次"里的"三"是次数，不是星期三 */
const ONCE = '(?!次|回|遍|顿|趟|天|场|节课|小时|个)';

const valid = (y: number, m: number, d: number): Day | null => {
  const t = new Date(y, m - 1, d, 12);
  return t.getMonth() === m - 1 && t.getDate() === d ? toDay(t) : null;
};

/** 节日：公历写死，农历交给浏览器内置的历法换算 */
const FESTIVALS: [RegExp, string][] = [
  [/除夕|年夜饭|年三十/, 'eve'],
  [/春节|过年(?!轻|代|级|龄|纪)|拜年|大年(?!龄|纪|级|轻)/, 'lunar:1-1'],
  [/元宵/, 'lunar:1-15'],
  [/端午/, 'lunar:5-5'],
  [/七夕/, 'lunar:7-7'],
  [/中秋/, 'lunar:8-15'],
  [/重阳/, 'lunar:9-9'],
  [/元旦|跨年|新年第一天/, 'solar:1-1'],
  [/情人节/, 'solar:2-14'],
  [/妇女节|三八节/, 'solar:3-8'],
  [/(?<![脑头眼心神政目])清明/, 'solar:4-5'],
  [/劳动节|五一(?:假期|长假|节|出游|的时候|时|$)/, 'solar:5-1'],
  [/青年节/, 'solar:5-4'],
  [/儿童节|六一/, 'solar:6-1'],
  [/教师节/, 'solar:9-10'],
  [/国庆|十一(?:假期|长假|黄金周|出游)/, 'solar:10-1'],
  [/双十一/, 'solar:11-11'],
  [/平安夜|圣诞/, 'solar:12-25'],
];

const SIMPLE: Record<string, string> = { 週: '周', 號: '号', 節: '节', 個: '个', 後: '后', 過: '过', 國: '国', 慶: '庆', 兒: '儿', 勞: '劳', 動: '动', 陽: '阳', 聖: '圣', 誕: '诞', 禮: '礼', 〇: '零' };

/** 某个月的月底：倒数第三天，留两天余地 */
const monthEnd = (y: number, m: number): Day => addDays(toDay(new Date(y, m, 0, 12)), -2);

export function readWhen(label: string, today: Day): Timing | null {
  const s = label.replace(/\s+/g, '').replace(/[週號節個後過國慶兒勞動陽聖誕禮]/g, (c) => SIMPLE[c]!);
  if (!s) return null;
  const t = fromDay(today);
  const y = t.getFullYear();
  let m: RegExpMatchArray | null;
  const on = (day: Day | null, said: string): Timing | null => (day && day >= today ? { kind: 'on', day, said } : null);

  // 每天、每周五、每个月 5 号、每年 3 月 8 日
  if (/每/.test(s)) {
    const every = (rule: string, said: string): Timing => ({ kind: 'every', rule, said, always: true });
    if ((m = s.match(new RegExp(`每年${N}月${N}[号日]`))) && valid(2028, num(m[1]!), num(m[2]!))) return every(`solar:${num(m[1]!)}-${num(m[2]!)}`, m[0]);
    if ((m = s.match(new RegExp(`每个?月(?:的)?${N}[号日]`))) && num(m[1]!) >= 1 && num(m[1]!) <= 31) return every(`date:${num(m[1]!)}`, m[0]);
    if ((m = s.match(/每个?月(?:的)?(?:月)?[底末]/))) return every('monthend', m[0]);
    if ((m = s.match(/每个?月(?:的)?(?:月)?初/))) return every('monthstart', m[0]);
    if ((m = s.match(/每(?:个|逢)?(?:周末|双休)/))) return every('week:6,0', m[0]);
    if ((m = s.match(/每(?:个|逢)?工作日/))) return every('week:1,2,3,4,5', m[0]);
    if ((m = s.match(new RegExp(`每(?:个|逢)?${WEEKWORD}([一二三四五六日天])${ONCE}`)))) return every(`week:${WD[m[1]!]}`, m[0]);
    if ((m = s.match(new RegExp(`每(?:个|一)?${WEEKWORD}`)))) return every(`week:${t.getDay()}`, m[0]);
    if ((m = s.match(/每(?:一)?(?:天|日|晚|早)|天天/))) return every('day', m[0]);
    if ((m = s.match(/每个?月/))) return every(`date:${t.getDate()}`, m[0]);
  }

  // 完整日期
  if ((m = s.match(/(20\d{2})(?:年|[-/.])(\d{1,2})(?:月|[-/.])(\d{1,2})(?:日|号)?/))) {
    return on(valid(+m[1]!, +m[2]!, +m[3]!), m[0]);
  }
  if ((m = s.match(/(20\d{2})年(\d{1,2})月[底末]/)) && +m[2]! <= 12) return on(monthEnd(+m[1]!, +m[2]!), m[0]);
  if ((m = s.match(/(20\d{2})年(\d{1,2})月/))) return on(valid(+m[1]!, +m[2]!, 1), m[0]);

  // 相对日期
  if (/大后天/.test(s)) return on(addDays(today, 3), '大后天');
  // "后天努力""不想面对明天""昨天和今天没区别"里的都不是日程：只认写在最前面的
  if (/^(?:等到?|到|就)?后天(?!努力|形成|培养|养成|因素|学|的)/.test(s)) return on(addDays(today, 2), '后天');
  if ((m = s.match(/^(?:等到?|到|就)?(明天|明早|明晚)(?!的|再说|会更|又)/))) return on(addDays(today, 1), m[1]!);
  if ((m = s.match(/^(?:等到?|到|就)?(今晚|今天)(?!的|和|又|也|没|这)/))) return on(today, m[1]!);
  const span = new RegExp(`(?:过|再过)?(${N.slice(1, -1)}|半|几)(天|周|个?星期|个?礼拜|个?月|年)(?:以后|之后|后)(?!的(?!时候))`);
  if ((m = s.match(span)) || (m = s.match(new RegExp(`(?:再过|过)(${N.slice(1, -1)}|半|几)(天|周|个?星期|个?礼拜|个?月|年)`)))) {
    const k = num(m[1]!);
    if (k > 0) {
      const unit = m[2]!;
      if (/天/.test(unit)) return on(addDays(today, Math.round(k)), m[0]);
      if (/周|星期|礼拜/.test(unit)) return on(addDays(today, Math.round(k * 7)), m[0]);
      const months = unit === '年' ? k * 12 : k;
      if (months < 1) return on(addDays(today, 15), m[0]);
      const d = fromDay(today);
      const keep = d.getDate();
      d.setDate(1);
      d.setMonth(d.getMonth() + Math.round(months));
      d.setDate(Math.min(keep, new Date(d.getFullYear(), d.getMonth() + 1, 0).getDate()));
      return on(toDay(d), m[0]);
    }
  }

  // 下周三、这周五
  const monday = addDays(today, -((t.getDay() + 6) % 7));
  if ((m = s.match(new RegExp(`(下下|下个|下|这个|这|本)${WEEKWORD}([一二三四五六日天末1-7])`)))) {
    const jump = m[1] === '下下' ? 14 : m[1]!.startsWith('下') ? 7 : 0;
    const wd = WD[m[2]!]!;
    const day = addDays(monday, jump + ((wd + 6) % 7));
    return on(day, m[0]) ?? null;
  }
  if ((m = s.match(new RegExp(`(下下|下个|下)${WEEKWORD}`)))) return on(addDays(monday, m[1] === '下下' ? 14 : 7), m[0]);

  // 下个月、下个月 5 号、明年 3 月
  if ((m = s.match(new RegExp(`(?<!上)下个?月(?:月?([底末])|${N}[号日])?`)))) {
    const first = new Date(y, t.getMonth() + 1, 1, 12);
    if (m[1]) return on(monthEnd(first.getFullYear(), first.getMonth() + 1), m[0]);
    const d = m[2] ? num(m[2]) : 1;
    return on(valid(first.getFullYear(), first.getMonth() + 1, d), m[0]);
  }
  if ((m = s.match(new RegExp(`明年${N}月[底末]`))) && num(m[1]!) <= 12) return on(monthEnd(y + 1, num(m[1]!)), m[0]);
  if ((m = s.match(new RegExp(`明年(?:${N}月)?`)))) return on(valid(y + 1, m[1] ? num(m[1]) : 1, 1), m[0]);

  // 节日
  for (const [re, rule] of FESTIVALS) {
    const f = s.match(re);
    if (f) return { kind: 'every', rule, said: f[0].replace(/(的时候|时)$/, '') };
  }

  // 3 月 5 日 / 3 月
  if ((m = s.match(new RegExp(`${N}月${N}[号日]`)))) {
    const mo = num(m[1]!);
    const d = num(m[2]!);
    if (mo >= 1 && mo <= 12) {
      const day = valid(y, mo, d);
      if (day) return { kind: 'on', day: day >= today ? day : (valid(y + 1, mo, d) ?? day), said: m[0] };
    }
    return null;
  }
  if ((m = s.match(new RegExp(`(?<![个\\d])${N}月([底末])`))) && num(m[1]!) >= 1 && num(m[1]!) <= 12) {
    const mo = num(m[1]!);
    const day = monthEnd(y, mo);
    return { kind: 'on', day: day >= today ? day : monthEnd(y + 1, mo), said: m[0] };
  }
  if ((m = s.match(new RegExp(`(?<![个\\d])${N}月(中旬|中)(?!秋)`))) && num(m[1]!) >= 1 && num(m[1]!) <= 12) {
    const day = valid(y, num(m[1]!), 11)!;
    return { kind: 'on', day: day >= today ? day : valid(y + 1, num(m[1]!), 11)!, said: m[0] };
  }
  if ((m = s.match(new RegExp(`(?<![个\\d])${N}月(?:份|初)?`)))) {
    const mo = num(m[1]!);
    if (mo >= 1 && mo <= 12) return { kind: 'every', rule: `month:${mo}`, said: m[0] };
  }

  // 15 号交房租：下一个 15 号。"3 号线""5 号楼"不算
  if ((m = s.match(new RegExp(`(?<![\\d月第])${N}[号日](?![线楼院门店机厅馆文选床仓])`)))) {
    const d = num(m[1]!);
    if (d >= 1 && d <= 31) {
      for (let k = 0; k < 13; k++) {
        const first = new Date(y, t.getMonth() + k, 1, 12);
        const day = valid(first.getFullYear(), first.getMonth() + 1, d);
        if (day && day >= today) return { kind: 'on', day, said: m[0] };
      }
    }
  }

  // 每逢
  if ((m = s.match(/年底|年终|年末|岁末/))) return { kind: 'every', rule: 'month:12', said: m[0] };
  if ((m = s.match(/年初|开年/))) return { kind: 'every', rule: 'month:1', said: m[0] };
  if ((m = s.match(/月底|月末/))) return { kind: 'every', rule: 'monthend', said: m[0] };
  if ((m = s.match(/月初/))) return { kind: 'every', rule: 'monthstart', said: m[0] };
  if ((m = s.match(/周末|双休/))) return { kind: 'every', rule: 'week:6,0', said: m[0] };
  if ((m = s.match(/工作日/))) return { kind: 'every', rule: 'week:1,2,3,4,5', said: m[0] };
  if ((m = s.match(new RegExp(`(?<![上那一两二三四五六]|上个|那个)${WEEKWORD}([一二三四五六日天])${ONCE}`)))) return { kind: 'every', rule: `week:${WD[m[1]!]}`, said: m[0] };
  if ((m = s.match(/春天|春季|开春/))) return { kind: 'every', rule: 'month:3,4,5', said: m[0] };
  if ((m = s.match(/夏天|夏季|入夏/))) return { kind: 'every', rule: 'month:6,7,8', said: m[0] };
  if ((m = s.match(/秋天|秋季|入秋/))) return { kind: 'every', rule: 'month:9,10,11', said: m[0] };
  if ((m = s.match(/冬天|冬季|入冬/))) return { kind: 'every', rule: 'month:12,1,2', said: m[0] };
  return null;
}

/**
 * 正月初一的公历日期。浏览器自带的农历在 2027、2030 年各差一天
 * （朔日离午夜太近，近似算法会算错），过年又是最常写的时间，所以单独列表。
 */
const NEW_YEAR = [
  '2026-02-17', '2027-02-06', '2028-01-26', '2029-02-13', '2030-02-03',
  '2031-01-23', '2032-02-11', '2033-01-31', '2034-02-19', '2035-02-08',
  '2036-01-28', '2037-02-15', '2038-02-04', '2039-01-24', '2040-02-12',
];

const lunarFormat = (() => {
  try {
    return new Intl.DateTimeFormat('en-u-ca-chinese', { month: 'numeric', day: 'numeric' });
  } catch {
    return null;
  }
})();

function lunar(day: Day): string {
  const first = NEW_YEAR.find((x) => x.slice(0, 4) === day.slice(0, 4));
  if (first) {
    const n = daysBetween(first, day);
    if (n >= 0 && n < 29) return `1-${n + 1}`;
    if (n === -1 || n === 29) return '';
  }
  if (!lunarFormat) return '';
  const p = lunarFormat.formatToParts(fromDay(day));
  const mo = p.find((x) => x.type === 'month')?.value ?? '';
  const d = p.find((x) => x.type === 'day')?.value ?? '';
  return `${mo}-${d}`;
}

const isNewYear = (day: Day): boolean => lunar(day) === '1-1';

/** 节日算前三天到后一天，让它赶在用得上的时候到 */
const near = (day: Day, hit: (x: Day) => boolean): boolean => [0, 1, 2, 3, -1].some((k) => hit(addDays(day, k)));

const FESTIVE = /^(?:eve|solar|lunar)/;

/** 今天和"每逢"对上了，说清楚是正好那天，还是前后几天 */
export function sayMatch(t: { rule: string; said: string }, today: Day): string {
  const name = t.said.replace(/^每(?:个|逢|一)?(?:年)?/, '');
  const [kind, arg = ''] = t.rule.split(':') as [string, string?];
  if (kind === 'day') return '你要它每天都来';
  if (kind === 'week') return `今天是${WEEK[fromDay(today).getDay()]}`;
  if (kind === 'date') return `今天是 ${fromDay(today).getDate()} 号`;
  if (!FESTIVE.test(kind)) return `正是${name}`;
  const hit = (x: Day) => (kind === 'eve' ? isNewYear(addDays(x, 1)) : kind === 'lunar' ? lunar(x) === arg : `${fromDay(x).getMonth() + 1}-${fromDay(x).getDate()}` === arg);
  if (hit(today)) return `今天就是${name}`;
  return hit(addDays(today, -1)) ? `${name}刚过` : `快到${name}了`;
}

/** 这一天符不符合"每逢"的条件 */
export function fits(rule: string, day: Day): boolean {
  const [kind, arg = ''] = rule.split(':') as [string, string?];
  const d = fromDay(day);
  switch (kind) {
    case 'day':
      return true;
    case 'date': {
      // 没有 31 号的月份，算在最后一天
      const last = new Date(d.getFullYear(), d.getMonth() + 1, 0).getDate();
      return d.getDate() === Math.min(Number(arg), last);
    }
    case 'eve':
      return near(day, (x) => isNewYear(addDays(x, 1)));
    case 'week':
      return arg.split(',').includes(String(d.getDay()));
    case 'month':
      return arg.split(',').includes(String(d.getMonth() + 1));
    case 'monthend':
      return fromDay(addDays(day, 3)).getMonth() !== d.getMonth();
    case 'monthstart':
      return d.getDate() <= 3;
    case 'solar':
      return near(day, (x) => `${fromDay(x).getMonth() + 1}-${fromDay(x).getDate()}` === arg);
    case 'lunar':
      return near(day, (x) => lunar(x) === arg);
    default:
      return false;
  }
}

/** 从 day 起（含）往后找第一个符合条件的日子 */
export function snap(rule: string, day: Day): Day {
  for (let i = 0; i < 400; i++) {
    const x = addDays(day, i);
    if (fits(rule, x)) return x;
  }
  return day;
}

/** 把看懂的时间说给用户听，让他能核对 */
export function explainWhen(t: Timing, today: Day): string {
  const say = (day: Day) => `${sayDate(day, today)}（${WEEK[fromDay(day).getDay()]}）`;
  if (t.kind === 'on') return t.day === today ? '今天就可以拆' : `${say(t.day)}来找你`;
  const first = snap(t.rule, addDays(today, 1));
  // 写了"每"字的次次都来；没写的只是挑这样的日子，不能说成每次都来
  const how = FESTIVE.test(t.rule) ? (t.always ? `${t.said}前都来找你` : `会赶在${t.said}前来找你`) : t.always ? `${t.said}都来找你` : `会挑${t.said}来找你`;
  return `${how}，最近一次是 ${say(first)}`;
}
