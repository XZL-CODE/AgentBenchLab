/**
 * 词义近邻表：约 4.5 万个常用词，每个词带一个词频等级和两小段向量。
 *   意思：两个词能不能互相替换（推掉 ≈ 婉拒）
 *   话题：两个词会不会出现在同一段话里（失眠 ~ 熬夜、作息）
 * 它是一张静态的表，只能查"两个词近不近"，不会生成任何文字。
 *
 * 文件布局（小端）：
 *   0  'JNL3'            4 字节
 *   4  u32 词数 n，u32 意思维数 d1，u32 话题维数 d2，u32 词文本字节数 b
 *   20 词文本（UTF-8，换行分隔）   b 字节
 *   .. u8 词频等级 × n             round(-log10(p) * 25)
 *   .. u8 实词标记 × n             1 = 名词、动词、形容词、成语等
 *   .. i8 向量 × n × (d1 + d2)
 */

export interface Lexicon {
  size: number;
  /** 意思向量的维数 */
  dims: number;
  /** 话题向量的维数 */
  topics: number;
  words: string[];
  /** 词 → 序号 */
  id: Map<string, number>;
  /** 出现概率，越小越罕见 */
  prob: Float32Array;
  /** 归一化后的向量，按词连续存放 */
  vec: Float32Array;
  topic: Float32Array;
  /** 是不是实词 */
  real: Uint8Array;
  /** 以某个字开头的词最长有几个字，切分时不必试更长的 */
  reach: Map<string, number>;
}

export function parseLexicon(buffer: ArrayBuffer): Lexicon {
  const head = new DataView(buffer);
  if (buffer.byteLength < 20 || head.getUint32(0, false) !== 0x4a4e4c33) {
    throw new Error('词表文件损坏');
  }
  const n = head.getUint32(4, true);
  const d1 = head.getUint32(8, true);
  const d2 = head.getUint32(12, true);
  const b = head.getUint32(16, true);
  const d = d1 + d2;
  if (buffer.byteLength !== 20 + b + n * 2 + n * d) throw new Error('词表文件不完整');

  const words = new TextDecoder().decode(new Uint8Array(buffer, 20, b)).split('\n');
  const levels = new Uint8Array(buffer, 20 + b, n);
  const real = new Uint8Array(buffer, 20 + b + n, n).slice();
  const raw = new Int8Array(buffer, 20 + b + n * 2, n * d);

  const id = new Map<string, number>();
  const prob = new Float32Array(n);
  const vec = new Float32Array(n * d1);
  const topic = new Float32Array(n * d2);
  const reach = new Map<string, number>();
  const unit = (from: number, len: number, out: Float32Array, at: number) => {
    let sum = 0;
    for (let k = 0; k < len; k++) sum += raw[from + k]! * raw[from + k]!;
    const inv = sum > 0 ? 1 / Math.sqrt(sum) : 0;
    for (let k = 0; k < len; k++) out[at + k] = raw[from + k]! * inv;
  };
  for (let i = 0; i < n; i++) {
    const w = words[i]!;
    id.set(w, i);
    if (w.length > (reach.get(w[0]!) ?? 0)) reach.set(w[0]!, w.length);
    prob[i] = 10 ** (-levels[i]! / 25);
    unit(i * d, d1, vec, i * d1);
    unit(i * d + d1, d2, topic, i * d2);
  }
  return { size: n, dims: d1, topics: d2, words, id, prob, vec, topic, real, reach };
}

export function cosine(lex: Lexicon, a: number, b: number): number {
  if (a < 0 || b < 0) return 0;
  const d = lex.dims;
  const v = lex.vec;
  let s = 0;
  for (let k = 0, i = a * d, j = b * d; k < d; k++) s += v[i + k]! * v[j + k]!;
  return s;
}

export interface Token {
  /** 归一化后的词（小写） */
  w: string;
  /** 在原文里的位置 */
  at: number;
  /** 原文里的长度 */
  len: number;
  /** 词表序号，词表里没有则为 -1 */
  id: number;
}

const HAN = /[\u3400-\u4dbf\u4e00-\u9fff]/;
const RUN = /[\u3400-\u4dbf\u4e00-\u9fff]+|[A-Za-z][A-Za-z0-9+#.\-]*|\d+(?:\.\d+)?%?/g;

/**
 * 分词。中文用词频做最大概率切分；英文和数字整段作为一个词。
 * 不用浏览器自带的分词，是为了让同一段字在任何浏览器里都得到同样的结果。
 */
export function tokenize(lex: Lexicon, text: string): Token[] {
  const out: Token[] = [];
  for (const m of text.matchAll(RUN)) {
    const run = m[0];
    const base = m.index;
    if (!HAN.test(run[0]!)) {
      const w = run.toLowerCase().replace(/[.\-]+$/, '');
      if (w) out.push({ w, at: base, len: w.length, id: lex.id.get(w) ?? -1 });
      continue;
    }
    cut(lex, run, base, out);
  }
  return out;
}

const UNKNOWN = -9.5;

function cut(lex: Lexicon, run: string, base: number, out: Token[]): void {
  const n = run.length;
  const best = new Float64Array(n + 1);
  const next = new Int32Array(n + 1);
  for (let i = n - 1; i >= 0; i--) {
    let top = -Infinity;
    let to = i + 1;
    const lim = Math.min(lex.reach.get(run[i]!) ?? 1, n - i);
    for (let l = 1; l <= lim; l++) {
      const id = lex.id.get(run.slice(i, i + l));
      if (id === undefined && l > 1) continue;
      const s = (id === undefined ? UNKNOWN : Math.log10(lex.prob[id]!)) + best[i + l]!;
      if (s > top) {
        top = s;
        to = i + l;
      }
    }
    best[i] = top;
    next[i] = to;
  }
  for (let i = 0; i < n; i = next[i]!) {
    const w = run.slice(i, next[i]!);
    out.push({ w, at: base + i, len: w.length, id: lex.id.get(w) ?? -1 });
  }
}
