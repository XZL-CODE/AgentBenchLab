/** 以"本地的一天"为单位的日期运算。用 'YYYY-MM-DD' 字符串表示，避免时区和夏令时误差。 */

export type Day = string;

const pad = (n: number): string => (n < 10 ? '0' + n : String(n));

export const toDay = (d: Date): Day => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;

export const dayOf = (ms: number): Day => toDay(new Date(ms));

/** 取当天正午，加减天数时不会被夏令时推到隔壁一天 */
export function fromDay(day: Day): Date {
  const [y, m, d] = day.split('-').map(Number) as [number, number, number];
  return new Date(y, m - 1, d, 12);
}

export function addDays(day: Day, n: number): Day {
  const d = fromDay(day);
  d.setDate(d.getDate() + n);
  return toDay(d);
}

/** b 比 a 晚几天 */
export const daysBetween = (a: Day, b: Day): number =>
  Math.round((fromDay(b).getTime() - fromDay(a).getTime()) / 86_400_000);

export const isDay = (s: unknown): s is Day => {
  if (typeof s !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(s)) return false;
  return toDay(fromDay(s)) === s;
};

export const WEEK = ['周日', '周一', '周二', '周三', '周四', '周五', '周六'] as const;

/** "12 月 30 日"；跨年时带上年份 */
export function sayDate(day: Day, today: Day): string {
  const d = fromDay(day);
  const head = day.slice(0, 4) === today.slice(0, 4) ? '' : `${d.getFullYear()} 年 `;
  return `${head}${d.getMonth() + 1} 月 ${d.getDate()} 日`;
}

/** 离今天多久，给人看的说法。精确到天，不写"不久前"这种模糊话。 */
export function sayAgo(day: Day, today: Day): string {
  const n = daysBetween(day, today);
  if (n <= 0) return '今天';
  if (n === 1) return '昨天';
  if (n < 60) return `${n} 天前`;
  if (n < 365) return `${Math.floor(n / 30)} 个月前`;
  const y = Math.floor(n / 365);
  const m = Math.floor((n - y * 365) / 30);
  return m ? `${y} 年 ${m} 个月前` : `${y} 年前`;
}

export function sayAhead(day: Day, today: Day): string {
  const n = daysBetween(today, day);
  if (n <= 0) return '今天';
  if (n === 1) return '明天';
  if (n === 2) return '后天';
  if (n < 60) return `${n} 天后`;
  if (n < 365) return `约 ${Math.round(n / 30)} 个月后`;
  return '约一年后';
}
