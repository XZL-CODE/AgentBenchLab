export const storageKey = "shiye.library.v1";

export function day(date = new Date(), offset = 0) {
  const target = new Date(date);
  target.setDate(target.getDate() + offset);
  return [
    target.getFullYear(),
    String(target.getMonth() + 1).padStart(2, "0"),
    String(target.getDate()).padStart(2, "0"),
  ].join("-");
}

export function createItem(text, question, source, example = false) {
  const now = new Date();
  return {
    id: crypto.randomUUID(),
    text,
    question,
    source,
    example,
    created: now.toISOString(),
    due: day(now),
    reviews: [],
  };
}

export function demo() {
  const items = [
    createItem(
      "写作前，先允许自己写得不好。\n第一稿只负责把想法倒出来，第二稿再站到读者的位置，删掉那些只有自己才懂的铺垫。",
      "写第一稿和改第二稿时，分别该关注什么？",
      "写作随笔",
      true,
    ),
    createItem(
      "散步时，给大脑留点空白\n下次遇到想不通的问题，试试不带耳机出门走一圈。让注意力从问题上移开，看看路边的树和光影。",
      "卡在一个问题上时，可以试试怎样散步？",
      "生活观察",
      true,
    ),
    createItem(
      "检验理解最好的办法，是讲给别人听。\n合上书，用自己的话解释刚读到的概念。讲到磕磕绊绊的地方，就是值得回头再读的地方。",
      "读完一章，怎样找到自己还没理解的地方？",
      "阅读笔记",
      true,
    ),
    createItem(
      "让一个新习惯搭上旧习惯的便车。\n把模糊的「每天多读书」改成「早上倒好第一杯咖啡后，读两页书」。现有的动作给了新习惯一个明确的开始信号，两页也足够容易做到。",
      "怎样让一个新习惯，\n更容易坚持下去？",
      "习惯养成笔记",
      true,
    ),
  ];
  return { items, current: items.at(-1).id };
}

// Examples never compete for a review slot with personal material.
export function schedule({ items, current }, today) {
  const personal = items.filter((item) => !item.example);
  const pool = personal.length ? personal : items;
  const sorted = [...pool].sort((a, b) => a.due.localeCompare(b.due));
  const ready = sorted.filter((item) => item.due <= today);
  const active = ready.find((item) => item.id === current) ?? ready[0];
  return { pool, ready, active, next: sorted[0]?.due };
}

export function interval(item) {
  const steps = [3, 7, 14, 30];
  let successes = 0;
  for (const review of item.reviews) {
    if (!review.recalled) break;
    successes += 1;
  }
  return steps[Math.min(successes, steps.length - 1)];
}

export function review(item, recalled, note, now = new Date()) {
  const due = day(now, recalled ? interval(item) : 1);
  const record = { at: now.toISOString(), recalled, note };
  return { ...item, due, reviews: [record, ...item.reviews] };
}

// All offsets refer to the original string. A clue is a literal quotation,
// including the exact punctuation on either side of the missing phrase.
const words = new Intl.Segmenter("zh", { granularity: "word" });
const graphemes = new Intl.Segmenter("zh", { granularity: "grapheme" });

function chooseAnswer(text, round) {
  const clauses = [];
  for (const match of text.matchAll(/[^，。；：！？、,;!?\r\n]+/gu)) {
    const value = match[0].trim();
    if (value.length < 4) continue;
    const start = match.index + match[0].indexOf(value);
    clauses.push({ start, value });
  }
  if (!clauses.length) {
    const value = text.trim();
    clauses.push({ start: text.indexOf(value), value });
  }

  // Rank explicit explanations ahead of arbitrary pieces of text, followed by
  // clauses that complete a contrast or condition. Keep source order in ties.
  const explanation =
    /(?:意味着|取决于|在于|称为|叫做|就是|而是|是|需要|应该|可以|才能|为了|要|靠)(?=.{2,14}$)/u;
  const ordered = [[], [], []];
  for (const clause of clauses) {
    const followsComma = /[，,：:；;]/u.test(text[clause.start - 1]);
    const rank = explanation.test(clause.value) ? 0 : followsComma ? 1 : 2;
    ordered[rank].push(clause);
  }
  const { start, value } = ordered.flat()[round % clauses.length];
  const end = start + value.length;
  const relation = explanation.exec(value);
  if (relation) return [start + relation.index + relation[0].length, end];
  if (
    start > 0 &&
    value.length <= 10 &&
    text.slice(0, start).trim().length >= 5
  ) {
    return [start, end];
  }

  // For a standalone idea, blank a phrase near the end, keeping whole words.
  const target = Math.min(12, Math.ceil(value.length * 0.42));
  const tokens = [];
  for (const word of words.segment(value)) {
    if (word.isWordLike) tokens.push(word);
    if (tokens.length === 18) break;
  }
  if (tokens.length > 1) {
    const last = tokens.at(-1);
    const right = last.index + last.segment.length;
    let left = last.index;
    for (let i = tokens.length - 2; i > 0; i--) {
      const candidate = tokens[i].index;
      if (
        Math.abs(right - candidate - target) > Math.abs(right - left - target)
      )
        break;
      left = candidate;
    }
    return [start + left, start + right];
  }
  const first = graphemes.segment(value).containing(0);
  const left = first.segment.length < value.length ? first.segment.length : 0;
  return [start + left, end];
}

function context(value, limit, backwards) {
  const segments = graphemes.segment(value);
  let index = backwards ? value.length : 0;
  for (let i = 0; i < limit; i++) {
    const part = segments.containing(backwards ? index - 1 : index);
    if (!part) break;
    index = backwards ? part.index : part.index + part.segment.length;
    if (i >= 5 && /[。！？\n]/u.test(part.segment)) {
      if (backwards) index += part.segment.length;
      break;
    }
  }
  if (backwards) {
    const cut = index && !/[。！？\n]/u.test(value[index - 1]);
    return (cut ? "…" : "") + value.slice(index);
  }
  const cut = index < value.length && !/[。！？\n]/u.test(value[index - 1]);
  return value.slice(0, index) + (cut ? "…" : "");
}

export function clue(item) {
  if (item.question) return { prompt: item.question };
  const round = item.reviews.filter((record) => record.recalled).length;
  const [left, right] = chooseAnswer(item.text, round);
  const before = item.text.slice(0, left);
  const after = item.text.slice(right);
  const prefix = context(before, 24, true);
  return {
    before,
    after,
    answer: item.text.slice(left, right),
    prefix,
    suffix: context(after, 36 - Math.min(24, prefix.length), false),
  };
}

export function fields(item) {
  return [
    item.text,
    item.source,
    item.question,
    ...item.reviews.map((record) => record.note),
  ];
}

export function matches(item, terms) {
  const haystack = fields(item).join("\n").toLowerCase();
  return terms.every((term) => haystack.includes(term.toLowerCase()));
}
