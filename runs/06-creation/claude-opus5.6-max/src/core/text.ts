/** 与文字本身有关的处理：断句、取线索、拆分成批内容、认出处。全部只切分原文，不改写。 */

export interface Span {
  start: number;
  end: number;
}

const ENDERS = '。！？!?；;…';
const CLOSERS = '”’」』）)】》"\'';

/** 把文字切成句子，返回原文中的位置。换行也算断开。 */
export function sentences(text: string): Span[] {
  const out: Span[] = [];
  let start = 0;
  const push = (end: number) => {
    let a = start;
    let b = end;
    while (a < b && /\s/.test(text[a]!)) a++;
    while (b > a && /\s/.test(text[b - 1]!)) b--;
    if (b > a) out.push({ start: a, end: b });
    start = end;
  };
  for (let i = 0; i < text.length; i++) {
    const c = text[i]!;
    if (c === '\n') {
      push(i + 1);
      continue;
    }
    const dot = c === '.' && /[A-Za-z)]/.test(text[i - 1] ?? '') && /\s/.test(text[i + 1] ?? ' ') && !/\b[A-Z]$/.test(text.slice(Math.max(0, i - 2), i));
    if (ENDERS.includes(c) || dot) {
      let j = i + 1;
      while (j < text.length && (ENDERS.includes(text[j]!) || CLOSERS.includes(text[j]!))) j++;
      push(j);
      i = j - 1;
    }
  }
  push(text.length);
  return out;
}

/** 供匹配用的小段：太短的句子并到相邻的句子里，避免一个字的感叹也算一条证据。 */
export function passages(text: string, min = 14): Span[] {
  const out: Span[] = [];
  let hold: Span | null = null;
  for (const s of sentences(text)) {
    const cur: Span = hold ? { start: hold.start, end: s.end } : { ...s };
    const crossesLine = hold !== null && text.slice(hold.end, s.start).includes('\n\n');
    if (crossesLine && hold) {
      out.push(hold);
      hold = { ...s };
      if (s.end - s.start >= min) {
        out.push(hold);
        hold = null;
      }
      continue;
    }
    if (cur.end - cur.start < min) {
      hold = cur;
    } else {
      out.push(cur);
      hold = null;
    }
  }
  if (hold) {
    const last = out[out.length - 1];
    if (last && !text.slice(last.end, hold.start).includes('\n\n')) last.end = hold.end;
    else out.push(hold);
  }
  return out;
}

export const squash = (s: string): string => s.replace(/\s+/g, ' ').trim();

/** 去掉前后的空行和末尾空白，但留着首行缩进：原文怎么写的就怎么存 */
export const tidy = (s: string): string => s.replace(/^(?:[^\S\n]*\n)+/, '').trimEnd();

export const countChars = (s: string): number => [...s.replace(/\s+/g, '')].length;
