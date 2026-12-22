/**
 * 把"手头的事"和锦囊对上。
 *
 * 看三样东西：共同出现的词、说的是不是同一种处境、词的意思近不近。
 * 有把握的才叫"对得上"，并给出理由；没有把握时只说"离得最近"，不替用户下结论。
 */
import { cosine, tokenize, type Lexicon, type Token } from './lexicon.ts';
import { situations } from './sayings.ts';
import { STOP } from './stopwords.ts';
import { passages, sentences, type Span } from './text.ts';

export type Field = 'when' | 'text' | 'note' | 'from' | 'whole';

export interface Doc {
  id: string;
  text: string;
  when: string;
  from: string;
  notes: string[];
}

export interface Pair {
  /** 你写的词 */
  mine: string;
  /** 锦囊里的词 */
  theirs: string;
  same: boolean;
  /** 两个说法在对照表里属于同一种处境 */
  kin?: true;
  /** 对总分的贡献，只用来排序 */
  gain: number;
}

export interface Hit {
  id: string;
  score: number;
  /** sure：对得上；maybe：也许沾边；near：谈不上对得上，只是现有的里面离得最近的 */
  level: 'sure' | 'maybe' | 'near';
  /** 超出"对得上"分数线多少。没人问就主动提起时，要求更高 */
  margin: number;
  /** 原文中对得最好的一段 */
  span: Span;
  field: Field;
  pairs: Pair[];
}

/**
 * 够不上"对得上"，但说得出具体理由、分数也只差一点的。
 * 在调参集上，收藏有相关内容时，这样的第一条约四分之三确实有关；完全无关的事里约五分之一也会碰上，所以只能说"可能"。
 */
export const likely = (h: Hit): boolean => h.level === 'maybe' && h.margin >= -0.3 && h.pairs.some((p) => p.gain >= 1);

export const TUNING = {
  /** 词义相近的起点，低于它的一律当作无关 */
  near: 0.5,
  /** 近义词最多抵多少个相同的词 */
  nearCap: 0.55,
  nearSlope: 1.5,
  /** 词的信息量 = -log10(出现概率) - idfBase，封顶 idfCap */
  idfBase: 2.2,
  idfCap: 4,
  single: 0.35,
  dense: 1,
  /** 整体话题接近的分量 */
  topic: 0.5,
  /** 说到同一种处境，抵多少信息量 */
  saying: 3.3,
  lexical: 1,
  cover: 0.3,
  /** 反过来看：锦囊里的词有多少和这件事有关 */
  back: 0.4,
  half: 6,
  /** 越长的文字越容易碰巧对上，按长度折算 */
  stretch: 0.3,
  whenBoost: 1.2,
  wholeBoost: 1.05,
  fromBoost: 0.75,
  second: 0.15,
  part: 0.92,
  /** 算作"对得上"的分数线；收藏越多，碰巧高分的越多，线也跟着抬高 */
  sure: 1.5,
  sureGrow: 0.3,
  /** 低于这个分数就不拿出来 */
  maybe: 1,
  /** 说不出具体理由的，离"对得上"最多差这么多才算沾边 */
  dim: 0.4,
  /** 不足三只时，用离得最近的补足，但再低就真的不相干了 */
  floor: 0.56,
  fill: 3,
};
export type Tuning = typeof TUNING;

interface Unit {
  field: Field;
  span: Span;
  terms: Int32Array;
  /** 每个词的信息量，及其总和 */
  weights: Float32Array;
  mass: number;
  vec: Float32Array;
  topic: Float32Array;
  /** 说到了哪些处境，用的什么说法 */
  sits: Map<number, string>;
}

interface Entry {
  doc: Doc;
  units: Unit[];
  /** 最能代表这只锦囊的几个词，供"是不是在说"挑选 */
  keys: string[];
  /** 整只锦囊说到过的处境 */
  sits: number[];
}

interface QueryPart {
  words: { w: string; id: number; weight: number }[];
  vec: Float32Array;
  topic: Float32Array;
  sits: Map<number, string>;
  total: number;
}

/** 时间和数量词不适合拿来问"是不是在说这个" */
const VAGUE =
  /^(?:周|星期|礼拜)[一二三四五六日天末]$|^第?[一二两三四五六七八九十百千万几半多数每]+(?:[个只天年月日周点分秒晚次遍句张本条件份块步层号岁米斤口杯碗家人位名组回趟段]?(?:钟|多|半|来|事)?|分钟|小时|星期|个月)$|^(?:上午|中午|下午|傍晚|早上|晚上|早晨|清晨|夜里|白天|当天|当晚|昨晚|今晚|前天|后天|那天|周末|月底|月初|前年|这阵子|那会儿|这会儿|一阵|老是|开个|做个|那家|这家|那边|这边|哪边|里头|往里|隔壁|手上|嘴边|嘴里|没人|有个|找个|拿到|走到|讲完|说完|做完|写完|还会|只想|正好|刚好|干嘛|听见|冒出来|就要|起码)$/;

/** "坐到、没想、停下来"这类词单独拿出来没有意思 */
const EMPTY = /^.(?:到|过|着|了|起|出|进|回|下|上|来|去|完|掉|住|给|成|在|得|开)$|^(?:没|别|不|还|只|再|又|就|很|太|想|要|能|会|多|老|全|正|刚).$|^.(?:下来|起来|出来|出去|过来|过去|回来|回去|不住|不到|不了|得到)$|^(?:有个|回家|脑子|脑子里|不好意思|当时|后来|时间表|例子|星期|难怪|吓了一跳|说不出来|往外|搞定|谢谢|块钱|听懂|出事|当年|一年|为止|群里)$/;

const dot = (a: Float32Array, b: Float32Array): number => {
  let s = 0;
  for (let i = 0; i < a.length; i++) s += a[i]! * b[i]!;
  return s;
};

/** 提示词至少要多接近才拿出来 */
const CHIP = 1.5;

export class Matcher {
  private entries = new Map<string, Entry>();
  private termId = new Map<string, number>();
  private terms: { w: string; id: number; weight: number }[] = [];
  private lex: Lexicon;
  tuning: Tuning;
  /** 每个词的信息量、以及在整体含义里占的比重，预先算好 */
  private gain: Float32Array;
  private pull: Float32Array;
  /** 每种处境在多少只锦囊里出现过 */
  private spread = new Map<number, number>();
  private widest = 0;
  private solids = new Map<string, boolean>();
  /** 查询词和库里各词的相似度，边写边找时反复用到 */
  private rows = new Map<string, Float32Array>();

  constructor(lex: Lexicon, tuning: Tuning = TUNING) {
    this.lex = lex;
    this.tuning = tuning;
    this.gain = new Float32Array(lex.size);
    this.pull = new Float32Array(lex.size);
    for (let id = 0; id < lex.size; id++) {
      const w = lex.words[id]!;
      const p = lex.prob[id]!;
      const stop = STOP.has(w);
      this.pull[id] = (stop ? 0.15 : 1) * (0.001 / (0.001 + p));
      if (stop) continue;
      const base = Math.max(0.15, Math.min(tuning.idfCap, -Math.log10(p) - tuning.idfBase));
      // 单字歧义大，时间和数量词说明不了什么，都少算一点
      this.gain[id] = base * (w.length === 1 && !/^[a-z]/.test(w) ? tuning.single : w.length <= 5 && VAGUE.test(w) ? 0.25 : 1);
    }
  }

  get size(): number {
    return this.entries.size;
  }

  /** 一个词有多少信息量：越罕见越高，常用虚词为 0 */
  weigh(t: { w: string; id: number }): number {
    if (t.id >= 0) return this.gain[t.id]!;
    if (STOP.has(t.w)) return 0;
    if (/^\d/.test(t.w)) return t.w.length >= 3 ? 1 : 0;
    return /^[a-z]/.test(t.w) ? (t.w.length >= 2 ? 2.4 : 0) : 0.8;
  }

  /** 按"越罕见越重要"加权平均，得到一段话整体在说什么 */
  private embed(tokens: Token[], table: Float32Array, d: number): Float32Array {
    const v = new Float32Array(d);
    for (const t of tokens) {
      if (t.id < 0) continue;
      const w = this.pull[t.id]!;
      const o = t.id * d;
      for (let k = 0; k < d; k++) v[k] = v[k]! + table[o + k]! * w;
    }
    let n = 0;
    for (let k = 0; k < d; k++) n += v[k]! * v[k]!;
    if (n > 0) {
      const inv = 1 / Math.sqrt(n);
      for (let k = 0; k < d; k++) v[k] = v[k]! * inv;
    }
    return v;
  }

  private meaning = (t: Token[]): Float32Array => this.embed(t, this.lex.vec, this.lex.dims);
  private about = (t: Token[]): Float32Array => this.embed(t, this.lex.topic, this.lex.topics);

  private unit(field: Field, span: Span, tokens: Token[], sits: Map<number, string>): Unit | null {
    const seen = new Set<number>();
    for (const t of tokens) {
      const weight = this.weigh(t);
      if (weight <= 0) continue;
      let i = this.termId.get(t.w);
      if (i === undefined) {
        i = this.terms.length;
        this.termId.set(t.w, i);
        this.terms.push({ w: t.w, id: t.id, weight });
      }
      seen.add(i);
    }
    if (!seen.size && !sits.size) return null;
    if (seen.size > this.widest) this.widest = seen.size;
    const terms = Int32Array.from(seen);
    const weights = new Float32Array(terms.length);
    let mass = 0;
    for (let i = 0; i < terms.length; i++) {
      weights[i] = this.terms[terms[i]!]!.weight;
      mass += weights[i]!;
    }
    return { field, span, terms, weights, mass, vec: this.meaning(tokens), topic: this.about(tokens), sits };
  }

  put(doc: Doc): void {
    this.drop(doc.id);
    const units: Unit[] = [];
    const all: Token[] = [];
    const every = new Map<number, string>();
    const add = (field: Field, text: string, span: Span) => {
      const body = text.slice(span.start, span.end);
      const tokens = tokenize(this.lex, body);
      const sits = situations(body, tokens);
      const u = this.unit(field, span, tokens, sits);
      if (u) units.push(u);
      if (field === 'from') return;
      for (const t of tokens) all.push(t);
      for (const [c, w] of sits) if ((every.get(c)?.length ?? 0) < w.length) every.set(c, w);
    };
    for (const p of passages(doc.text)) add('text', doc.text, p);
    if (doc.when) add('when', doc.when, { start: 0, end: doc.when.length });
    if (doc.from) add('from', doc.from, { start: 0, end: doc.from.length });
    for (const n of doc.notes) add('note', n, { start: 0, end: n.length });
    // 一件事的几个要点常常分散在不同的句子里，所以整只再合起来算一遍
    if (units.length > 1) {
      const u = this.unit('whole', { start: 0, end: 0 }, all, every);
      if (u) units.push(u);
    }
    const sits = [...every.keys()];
    for (const c of sits) this.spread.set(c, (this.spread.get(c) ?? 0) + 1);
    this.entries.set(doc.id, { doc, units, keys: this.keywords(all), sits });
  }

  private keywords(tokens: Token[], n = 6): string[] {
    const count = new Map<string, { t: Token; n: number }>();
    for (const t of tokens) {
      if (t.id < 0 || t.w.length < 2 || this.weigh(t) <= 0 || !this.lex.real[t.id] || VAGUE.test(t.w) || EMPTY.test(t.w)) continue;
      const c = count.get(t.w);
      if (c) c.n++;
      else count.set(t.w, { t, n: 1 });
    }
    return [...count.values()]
      .map(({ t, n: k }) => ({ w: t.w, s: (1 + Math.log(k)) * this.weigh(t) }))
      .sort((a, b) => b.s - a.s)
      .slice(0, n)
      .map((x) => x.w);
  }

  /**
   * 从你自己的锦囊里挑几个可能相关的词，让你点一下认出来的那个。
   * 换了说法、机器对不上的时候，人一眼就能认出来。每个词都确实写在某只锦囊里。
   */
  suggest(text: string, skip: ReadonlySet<string> = new Set(), n = 6, floor = CHIP): string[] {
    const tokens = tokenize(this.lex, text).filter((t) => t.id >= 0);
    const strong = tokens.filter((t) => this.weigh(t) > 0);
    if (!strong.length) return [];
    const { dims, topics, vec, topic } = this.lex;
    const mean = this.meaning(tokens);
    const about = this.about(tokens);
    const said = new Set(tokens.map((t) => t.w));
    const row = (table: Float32Array, id: number, d: number) => table.subarray(id * d, id * d + d);
    const pool = new Set<string>();
    for (const [id, e] of this.entries) if (!skip.has(id)) for (const w of e.keys) pool.add(w);
    const ranked = [...pool]
      .filter((w) => !said.has(w))
      .map((w) => {
        const id = this.lex.id.get(w)!;
        const v = row(vec, id, dims);
        const p = row(topic, id, topics);
        let near = 0;
        let link = 0;
        for (const t of strong) {
          const k = Math.min(1, this.weigh(t) / 2);
          near = Math.max(near, dot(v, row(vec, t.id, dims)) * k);
          link = Math.max(link, dot(p, row(topic, t.id, topics)) * k);
        }
        return { w, id, s: dot(v, mean) + dot(p, about) + 0.6 * (near + link) };
      })
      .sort((a, b) => b.s - a.s);
    const out: { w: string; id: number }[] = [];
    for (const c of ranked) {
      if (out.length >= n || c.s < floor) break;
      if (out.some((o) => o.w.includes(c.w) || c.w.includes(o.w) || cosine(this.lex, o.id, c.id) > 0.72)) continue;
      out.push(c);
    }
    return out.map((o) => o.w);
  }

  drop(id: string): void {
    const e = this.entries.get(id);
    if (!e) return;
    for (const c of e.sits) this.spread.set(c, this.spread.get(c)! - 1);
    this.entries.delete(id);
  }

  /** 拆成词以后还有没有分量。"睡不着"有；"开不了口"拆开全是虚字，得靠整个说法来认。一两个字的容易碰巧，不抬高 */
  private solid(phrase: string): boolean {
    if (phrase.length < 3) return true;
    let v = this.solids.get(phrase);
    if (v === undefined) this.solids.set(phrase, (v = tokenize(this.lex, phrase).reduce((n, t) => n + this.weigh(t), 0) >= 2));
    return v;
  }

  /** 一个查询词和库里每个词有多近。库里的词只增不减，所以算过的可以接着用 */
  private row(q: { w: string; id: number }): Float32Array {
    const old = this.rows.get(q.w);
    if (old && old.length === this.terms.length) return old;
    const T = this.tuning;
    const row = new Float32Array(this.terms.length);
    if (old) row.set(old);
    for (let i = old?.length ?? 0; i < row.length; i++) {
      const t = this.terms[i]!;
      if (t.w === q.w) row[i] = 1;
      else if (q.id >= 0 && t.id >= 0 && q.w.length > 1 && t.w.length > 1) {
        const c = cosine(this.lex, q.id, t.id);
        if (c > T.near) row[i] = Math.min(1, ((c - T.near) / (1 - T.near)) * T.nearSlope) * T.nearCap;
      }
    }
    if (this.rows.size > 500) this.rows.clear();
    this.rows.set(q.w, row);
    return row;
  }

  private part(text: string): QueryPart | null {
    const tokens = tokenize(this.lex, text);
    const sits = situations(text, tokens);
    const seen = new Map<string, { w: string; id: number; weight: number }>();
    for (const t of tokens) {
      const weight = this.weigh(t);
      if (weight > 0 && !seen.has(t.w)) seen.set(t.w, { w: t.w, id: t.id, weight });
    }
    if (!seen.size && !sits.size) return null;
    const words = [...seen.values()].sort((a, b) => b.weight - a.weight).slice(0, 32);
    return { words, vec: this.meaning(tokens), topic: this.about(tokens), sits, total: Math.max(1, words.reduce((s, x) => s + x.weight, 0)) };
  }

  /** 给定一件事的描述，返回对得上的锦囊，按把握从大到小排。plus 是用户点选、确认相关的词 */
  query(text: string, skip: ReadonlySet<string> = new Set(), plus: readonly string[] = []): Hit[] {
    const T = this.tuning;
    const parts: { p: QueryPart; k: number }[] = [];
    const whole = this.part(text);
    if (!whole) return [];
    parts.push({ p: whole, k: 1 });
    const spans = sentences(text);
    if (spans.length > 1) {
      for (const s of spans.slice(-12)) {
        const p = this.part(text.slice(s.start, s.end));
        if (p && p.words.length + p.sits.size >= 2) parts.push({ p, k: T.part });
      }
    }

    const table = new Map<string, Float32Array>();
    for (const { p } of parts) for (const q of p.words) if (!table.has(q.w)) table.set(q.w, this.row(q));

    const hits: Hit[] = [];
    const line = T.sure + T.sureGrow * Math.log10(Math.max(8, this.entries.size) / 8);
    // 在你的收藏里越常见的处境，越说明不了什么；一模一样的说法已经按词算过一遍，只补一点
    const saying = (c: number, mine: string, theirs: string): number =>
      (T.saying * (mine === theirs && this.solid(mine) ? 0.4 : 1)) / (1 + 0.35 * Math.log(Math.max(1, this.spread.get(c) ?? 1)));
    const back = new Float32Array(this.widest);
    for (const { doc, units } of this.entries.values()) {
      if (skip.has(doc.id)) continue;
      let best: { s: number; u: Unit; p: QueryPart } | null = null;
      let second = 0;
      for (const u of units) {
        let top = 0;
        let topPart: QueryPart | null = null;
        for (const { p, k } of parts) {
          let sum = 0;
          const n = u.terms.length;
          back.fill(0, 0, n);
          for (const q of p.words) {
            const row = table.get(q.w)!;
            let m = 0;
            for (let i = 0; i < n; i++) {
              const x = row[u.terms[i]!]!;
              if (x > m) m = x;
              if (x > back[i]!) back[i] = x;
            }
            sum += q.weight * m;
          }
          for (const [c, mine] of p.sits) {
            const theirs = u.sits.get(c);
            if (theirs) sum += saying(c, mine, theirs);
          }
          let rev = 0;
          for (let i = 0; i < n; i++) rev += u.weights[i]! * back[i]!;
          let s = T.dense * Math.max(0, dot(p.vec, u.vec)) + T.topic * Math.max(0, dot(p.topic, u.topic)) + (T.lexical * sum) / (sum + T.half * (1 - T.stretch + (T.stretch * n) / 14)) + T.cover * Math.min(1.2, sum / p.total) + (T.back * rev) / (u.mass + 3);
          s *= k * (u.field === 'when' ? T.whenBoost : u.field === 'whole' ? T.wholeBoost : u.field === 'from' ? T.fromBoost : 1);
          if (s > top) {
            top = s;
            topPart = p;
          }
        }
        if (!best || top > best.s) {
          if (best) second = Math.max(second, best.s);
          if (topPart) best = { s: top, u, p: topPart };
        } else if (top > second) second = top;
      }
      if (!best) continue;
      const picked = plus.length ? this.picked(units, plus) : [];
      const score = best.s + T.second * second + picked.reduce((a, p) => a + p.gain, 0);
      if (score < T.floor) continue;
      const why = this.explain(best.u, best.p, table, saying);
      const pairs = [...picked, ...why].filter((p, i, a) => a.findIndex((q) => q.theirs === p.theirs) === i).slice(0, 4);
      // 理由里至少有一条站得住，才敢说"对得上"
      const solid = picked.length > 0 || why.some((p) => p.gain >= 0.7);
      const level = score >= line && solid ? 'sure' : score >= T.maybe && (solid || score >= line - T.dim) ? 'maybe' : 'near';
      hits.push({
        id: doc.id,
        score,
        level,
        margin: score - line,
        field: best.u.field,
        span: this.showSpan(units, best.u, table, parts),
        pairs,
      });
    }
    hits.sort((a, b) => b.score - a.score);
    const firm = hits.filter((h) => h.level !== 'near');
    return [...firm, ...hits.filter((h) => h.level === 'near').slice(0, Math.max(0, T.fill - firm.length))];
  }

  /** 用户点选的词：写在里面就算数，意思很近也算一部分 */
  private picked(units: Unit[], plus: readonly string[]): Pair[] {
    const out: Pair[] = [];
    for (const w of plus) {
      const id = this.lex.id.get(w) ?? -1;
      let top = 0;
      let theirs = '';
      for (const u of units) {
        for (const i of u.terms) {
          const t = this.terms[i]!;
          const m = t.w === w ? 1 : id >= 0 && t.id >= 0 ? Math.max(0, cosine(this.lex, id, t.id) - 0.55) * 0.9 : 0;
          if (m > top) {
            top = m;
            theirs = t.w;
          }
        }
      }
      if (top > 0) out.push({ mine: w, theirs, same: top === 1, gain: top * 0.9 });
    }
    return out;
  }

  /** 命中的是标签或随手记时，仍然要给出原文里最接近的一段 */
  private showSpan(units: Unit[], best: Unit, table: Map<string, Float32Array>, parts: { p: QueryPart }[]): Span {
    if (best.field === 'text') return best.span;
    let pick: Unit | null = null;
    let top = -1;
    const p = parts[0]!.p;
    for (const u of units) {
      if (u.field !== 'text') continue;
      let s = 0;
      for (const q of p.words) {
        const row = table.get(q.w)!;
        let m = 0;
        for (const t of u.terms) m = Math.max(m, row[t]!);
        s += q.weight * m;
      }
      if (s > top) {
        top = s;
        pick = u;
      }
    }
    return pick?.span ?? { start: 0, end: 0 };
  }

  private explain(u: Unit, p: QueryPart, table: Map<string, Float32Array>, saying: (c: number, a: string, b: string) => number): Pair[] {
    const out: Pair[] = [];
    for (const [c, mine] of p.sits) {
      const theirs = u.sits.get(c);
      if (!theirs || (theirs === mine && this.solid(mine))) continue;
      out.push({ mine, theirs, same: theirs === mine, ...(theirs === mine ? {} : { kin: true as const }), gain: saying(c, mine, theirs) });
    }
    for (const q of p.words) {
      const row = table.get(q.w)!;
      let m = 0;
      let at = -1;
      for (const t of u.terms) {
        if (row[t]! > m) {
          m = row[t]!;
          at = t;
        }
      }
      if (at >= 0) out.push({ mine: q.w, theirs: this.terms[at]!.w, same: m === 1, gain: q.weight * m });
    }
    // 已经有一模一样的词了，就不必再说它和别的词相近
    const exact = new Set(out.filter((p) => p.same && p.gain >= 0.7).map((p) => p.mine));
    out.sort((a, b) => b.gain - a.gain);
    const good = out.filter((p) => (p.same ? p.gain >= 0.7 : p.gain >= 0.9 && !exact.has(p.mine) && !exact.has(p.theirs)));
    // 只剩分量轻的相同词时也照实列出来；"先""都"这种哪儿都有的字不算理由
    return (good.length ? good : out.filter((p) => p.same && p.gain >= 0.4)).slice(0, 4);
  }
}
