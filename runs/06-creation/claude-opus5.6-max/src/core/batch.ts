/** 把一大段贴进来的内容拆成一条条，并认出每条自带的出处。只切分和归位，不改写。 */
import { countChars, sentences, tidy } from './text.ts';

export interface Draft {
  text: string;
  from: string;
  url: string;
}

const URL_RE = /https?:\/\/[^\s<>"'，。；！？、）】》」』]+/i;
const RULE_LINE = /^\s*(?:[-=*_~#—·]\s*){3,}$/;
const LIST_HEAD = /^\s*(?:\d{1,3}\s*[.、)）．]\s*(?!\d)|[（(]\d{1,3}[)）]\s*|[-*•·●▪◦➤►]\s+|[一二三四五六七八九十]{1,3}、\s*|>\s+)/;

export const safeUrl = (s: string): string => {
  try {
    const u = new URL(s.trim());
    return u.protocol === 'http:' || u.protocol === 'https:' ? u.href : '';
  } catch {
    return '';
  }
};

/** 破折号后面的到底是署名，还是正文没说完的半句？拿不准就当正文，不挪 */
const isName = (s: string): boolean => {
  if (/《[^》]+》/.test(s)) return true;
  if ([...s].length <= 6) return !/[了吗呢吧啊着]$|[都也就还没不每要会是]/.test(s);
  return !/[了吗呢吧着就却又也都没不]|我们|他们|她们|然后|于是|但是|因为|所以/.test(s);
};

/** 从一段文字里把出处和链接挪到各自的位置 */
export function readSource(raw: string): Draft {
  let lines = raw.replace(/\r\n?/g, '\n').replace(/\u200b|\ufeff/g, '').split('\n');
  let from = '';
  let url = '';
  const trim = () => {
    while (lines.length && !lines[0]!.trim()) lines.shift();
    while (lines.length && !lines[lines.length - 1]!.trim()) lines.pop();
  };
  trim();

  // 末尾几行：链接、"——某某"、"来源：某某"
  for (let guard = 0; guard < 3 && lines.length > 1; guard++) {
    const last = lines[lines.length - 1]!.trim();
    const link = last.match(URL_RE);
    if (!url && link && last.replace(URL_RE, '').replace(/^(?:链接|原文|来源|出处|via|from)?\s*[:：]?/i, '').trim() === '') {
      url = safeUrl(link[0]);
      lines.pop();
      trim();
      continue;
    }
    // 两个减号开头的常是代码参数，后面空一格或跟着汉字才算署名
    const dash = last.match(/^(?:——|—|－－|──|--(?=\s|[\u4e00-\u9fff《]))\s*(.{1,60})$/);
    const by = (dash && isName(dash[1]!) ? dash : null) ?? last.match(/^(?:来源|出处|作者|摘自|来自|引自)\s*[:：]\s*(.{1,60})$/);
    if (!from && by) {
      from = by[1]!.trim();
      lines.pop();
      trim();
      continue;
    }
    break;
  }
  // 写在同一行末尾的 "——某某"
  if (!from && lines.length) {
    const i = lines.length - 1;
    const m = lines[i]!.match(/^(.*[。！？!?…”"」』；;])\s*(?:——|—|--(?=\s|[\u4e00-\u9fff《]))\s*([^。！？!?，,]{1,40})$/);
    if (m && isName(m[2]!)) {
      lines[i] = m[1]!;
      from = m[2]!.trim();
    }
  }
  // 开头单独一行的书名或文章名
  if (!from && lines.length > 1) {
    const m = lines[0]!.trim().match(/^(《[^》]{1,40}》[^。！？!?，,]{0,20})$/);
    if (m) {
      from = m[1]!;
      lines = lines.slice(1);
      trim();
    }
  }
  const text = tidy(lines.join('\n'));
  if (!url) {
    const only = text.match(URL_RE);
    if (only) url = safeUrl(only[0]);
  }
  return { text, from, url };
}

export type SplitMode = 'rule' | 'kindle' | 'weread' | 'list' | 'blank' | 'line' | 'whole';

export interface SplitPlan {
  mode: SplitMode;
  items: Draft[];
}

const clean = (blocks: string[]): Draft[] => blocks.map(readSource).filter((d) => countChars(d.text) >= 1);

function kindle(text: string): Draft[] | null {
  if (!/^={10}\s*$/m.test(text)) return null;
  const out: Draft[] = [];
  let marked = 0;
  for (const block of text.split(/^={10}\s*$/m)) {
    const lines = block.split('\n').map((l) => l.trim()).filter(Boolean);
    const at = lines.findIndex((l) => /^-\s*(?:您在|Your |在位置)/.test(l));
    if (at < 1) continue;
    marked++;
    const body = lines.slice(at + 1).join('\n');
    if (countChars(body) >= 1) out.push({ text: body, from: lines[at - 1]!.replace(/^\ufeff/, ''), url: '' });
  }
  return marked ? out : null;
}

/** 微信读书导出的笔记：书名、作者在开头，每条划线以 ◆ 开头 */
function weread(text: string): Draft[] | null {
  if (!/来自微信读书/.test(text) && !/^\s*◆/m.test(text)) return null;
  const lines = text.split('\n').map((l) => l.trim());
  const at = lines.findIndex((l) => l.startsWith('◆'));
  if (at < 0) return null;
  const top = lines.slice(0, at).filter((l) => l && !/^\d+\s*个笔记|^第.{1,9}[章节回篇]|^点评|来自微信读书/.test(l));
  const title = top[0] ? (/^《/.test(top[0]) ? top[0] : `《${top[0]}》`) : '';
  const from = [title, top[1] && [...top[1]].length <= 20 ? top[1] : ''].filter(Boolean).join(' ');
  const blocks: string[][] = [];
  let open = false;
  for (const l of lines) {
    if (l.startsWith('◆')) {
      blocks.push([l.replace(/^◆\s*/, '')]);
      open = true;
    } else if (!l) open = false;
    else if (open && !/来自微信读书/.test(l)) blocks[blocks.length - 1]!.push(l);
  }
  return blocks.map((b) => ({ text: b.join('\n').trim(), from, url: '' })).filter((d) => countChars(d.text) >= 1);
}

const isTail = (l: string): boolean => {
  const t = l.trim();
  return /^(?:——|—|－－|──|--(?=\s|[\u4e00-\u9fff《]))\s*\S/.test(t) || /^(?:来源|出处|作者|摘自|来自|引自|链接)\s*[:：]/.test(t) || /^https?:\/\/\S+$/i.test(t);
};

/** 每行一条，但"——某某"和单独一行的链接是上一条的尾巴，不另算一条 */
function byLine(lines: string[]): string[] {
  // 多数行都带序号时才去掉序号，不然"一、二、三，木头人"会被削掉一截
  const numbered = lines.filter((l) => LIST_HEAD.test(l)).length > lines.filter((l) => l.trim()).length / 2;
  const out: string[] = [];
  for (const l of lines) {
    if (!l.trim()) continue;
    if (out.length && isTail(l)) out[out.length - 1] += `\n${l}`;
    else out.push(numbered ? l.replace(LIST_HEAD, '') : l);
  }
  return out;
}

/** 列出可行的拆法，第一个是最有把握的 */
export function plans(raw: string): SplitPlan[] {
  const text = raw.replace(/\r\n?/g, '\n').replace(/\ufeff/g, '');
  const out: SplitPlan[] = [];
  const add = (mode: SplitMode, items: Draft[] | null) => {
    if (items && items.length >= 2 && !out.some((p) => p.items.length === items.length)) out.push({ mode, items });
  };
  add('kindle', kindle(text));
  add('weread', weread(text));
  const lines = text.split('\n');
  if (lines.some((l) => RULE_LINE.test(l))) {
    const blocks: string[][] = [[]];
    for (const l of lines) RULE_LINE.test(l) ? blocks.push([]) : blocks[blocks.length - 1]!.push(l);
    add('rule', clean(blocks.map((b) => b.join('\n'))));
  }
  const heads = lines.filter((l) => LIST_HEAD.test(l)).length;
  const filled = lines.filter((l) => l.trim()).length;
  if (heads >= 2 && heads >= filled * 0.5) {
    const blocks: string[][] = [];
    for (const l of lines) {
      if (LIST_HEAD.test(l) || !blocks.length) blocks.push([l.replace(LIST_HEAD, '')]);
      else blocks[blocks.length - 1]!.push(l);
    }
    add('list', clean(blocks.map((b) => b.join('\n'))));
  }
  if (/\n\s*\n/.test(text.trim())) add('blank', clean(text.split(/\n\s*\n+/)));
  if (filled >= 2) add('line', clean(byLine(lines)));
  return out;
}

/** 单次粘贴时，只有明确用分隔线隔开的几小段才默认拆开；文章里用来分节的不算 */
export const splitsByDefault = (p: SplitPlan | undefined): boolean =>
  p?.mode === 'kindle' || p?.mode === 'weread' || (p?.mode === 'rule' && p.items.reduce((n, i) => n + countChars(i.text), 0) / p.items.length <= 300);

export const MODE_NAME: Record<SplitMode, string> = {
  rule: '按分隔线',
  kindle: '按 Kindle 标注',
  weread: '按微信读书划线',
  list: '按序号',
  blank: '按空行',
  line: '按换行',
  whole: '不拆',
};

/** 浏览器导出的书签文件：只有标题和链接 */
export function readBookmarks(html: string): Draft[] {
  const out: Draft[] = [];
  const seen = new Set<string>();
  for (const m of html.matchAll(/<a\s[^>]*?href="([^"]+)"[^>]*>([\s\S]*?)<\/a>/gi)) {
    const url = safeUrl(decode(m[1]!));
    const text = decode(m[2]!.replace(/<[^>]+>/g, '')).replace(/\s+/g, ' ').trim();
    if (!url || !text || seen.has(url)) continue;
    seen.add(url);
    out.push({ text, from: new URL(url).hostname.replace(/^www\./, ''), url });
  }
  return out;
}

const char = (n: number): string => (n > 0 && n <= 0x10ffff ? String.fromCodePoint(n) : '');

const decode = (s: string): string =>
  s
    .replace(/&#(\d+);/g, (_, n: string) => char(Number(n)))
    .replace(/&#x([0-9a-f]+);/gi, (_, n: string) => char(parseInt(n, 16)))
    .replace(/&quot;/g, '"')
    .replace(/&#39;|&apos;/g, "'")
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&nbsp;/g, ' ')
    .replace(/&amp;/g, '&');

/** 只贴了一个链接，没有正文 */
export const onlyLink = (text: string): boolean => {
  const m = text.trim().match(URL_RE);
  return !!m && text.trim().replace(URL_RE, '').trim().length === 0;
};

export interface Cue {
  /** label：你写的签；head：原文开头；from：出处 */
  kind: 'label' | 'head' | 'link';
  text: string;
}

/**
 * 拆开之前给你看的线索。优先用你自己写的签；没写就露出原文开头几个字，
 * 只截取，不概括。短句只露一小半，免得线索就是答案。
 */
export function cueOf(b: { text: string; when: string; marks: [number, number][] }): Cue {
  if (b.when) return { kind: 'label', text: b.when };
  if (onlyLink(b.text)) return { kind: 'link', text: b.text.trim().replace(/^https?:\/\/(?:www\.)?/, '').slice(0, 40) };
  const mark = b.marks[0];
  const body = (mark ? b.text.slice(mark[0], mark[1]) : b.text).trim();
  // 第一句太短（"嗯。"）时带上下一句，否则等于没有线索
  const spans = sentences(body);
  const start = spans[0]?.start ?? 0;
  const long = spans.find((x) => x.end - start >= 6) ?? spans[spans.length - 1];
  const s = body.slice(start, long?.end ?? body.length).replace(/\s+/g, ' ');
  const total = countChars(body);
  const max = total <= 24 ? Math.max(2, Math.ceil(total * 0.4)) : 14;
  const chars = [...s];
  if (chars.length <= max && total > chars.length) return { kind: 'head', text: s.replace(/[。！？!?；;…，,、：:]+$/, '') };
  let cut = chars.slice(0, max).join('');
  const comma = cut.search(/[，,；;：:][^，,；;：:]*$/);
  if (comma >= 5) cut = cut.slice(0, comma);
  return { kind: 'head', text: cut.replace(/[。！？!?；;…，,、：:]+$/, '') };
}
