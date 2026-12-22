/** 应用状态。内存里是一份完整的副本，每次改动立刻写进本机数据库。 */
import { batch, computed, signal } from '@preact/signals';
import { DB, type Op } from './core/db.ts';
import { addDays, dayOf, daysBetween, sayAhead, type Day } from './core/day.ts';
import { parseLexicon, tokenize, type Lexicon } from './core/lexicon.ts';
import { STOP } from './core/stopwords.ts';
import { Matcher, type Doc, type Hit } from './core/match.ts';
import { afterOpen, afterSkip, afterUse, dueOf, firstDue, openBook, openedToday, pickExtra, pickToday, type Book, type PickContext } from './core/schedule.ts';
import { DEFAULT_SETTINGS, type Bag, type Block, type Later, type Matter, type Settings, type Today } from './core/types.ts';
import { squash, tidy } from './core/text.ts';
import { identity, joinFrom, mergeDraft, sameBag } from './core/merge.ts';
import type { Merge } from './core/backup.ts';
import { DB_DEMO, DB_MINE, DEMO, keep, kept, leftovers, NAME, newId } from './kept.ts';

/** 示例和你的内容放在两个互不相干的数据库里，靠地址里的 ?demo 区分 */
export { DEMO, newId };

export const bags = signal<Bag[]>([]);
export const matters = signal<Matter[]>([]);
export const settings = signal<Settings>(DEFAULT_SETTINGS);
export const todays = signal<Today | null>(null);
export const phase = signal<'loading' | 'ready' | 'broken'>('loading');
export const fatal = signal('');
/** 写入失败时的说明；空字符串表示一切正常 */
export const trouble = signal('');
export const lexicon = signal<Lexicon | null>(null);
export const lexiconFailed = signal(false);
/** 距离上次来隔了几天；第一次来是 0 */
export const away = signal(0);

/** 示例空间可以把时间往后拨；你自己的空间永远是真实时间 */
const shift = signal(0);
const tick = signal(Date.now());
export const now = (): number => Date.now() + shift.value;
export const today = computed<Day>(() => dayOf(tick.value + shift.value));

export const byId = computed(() => new Map(bags.value.map((b) => [b.id, b])));
export const openMatters = computed(() => matters.value.filter((m) => !m.done).sort((a, b) => b.updated - a.updated));
export const doneMatters = computed(() => matters.value.filter((m) => m.done).sort((a, b) => b.done - a.done));

let db: DB;
let matcher: Matcher | null = null;
const channel = typeof BroadcastChannel === 'undefined' ? null : new BroadcastChannel(NAME);

const docOf = (b: Bag): Doc => ({
  id: b.id,
  text: b.text,
  when: b.when,
  from: b.from,
  notes: b.log.flatMap((x) => (x.k === 'note' ? [x.text] : [])),
});

export const shortTitle = (m: Pick<Matter, 'text'>, n = 16): string => {
  const s = squash(m.text);
  const c = [...s];
  return c.length > n ? c.slice(0, n).join('') + '…' : s || '没写标题的事';
};

/* ---------- 写入 ---------- */

/** 每条内容还有几次改动在写入途中 */
const flying = new Map<string, number>();

/**
 * 写库要几十毫秒，点完立刻关页面就会赶不上。所以先同步记一笔，写成功了再划掉；
 * 没划掉的，下次打开时补写进去。
 */
interface Journal {
  bags: Record<string, Bag>;
  matters: Record<string, Matter>;
}
const journal: Journal = { bags: {}, matters: {} };
const jot = (): void => keep('journal', Object.keys(journal.bags).length || Object.keys(journal.matters).length ? journal : undefined);

async function commit(ops: Op[]): Promise<boolean> {
  const edits = ops.filter((o) => o.do === 'edit');
  // 成批倒入时一次几百上千条，不逐条记，界面会等它写完
  const small = ops.length <= 30 ? ops : [];
  const keyOf = (o: Op): string => (o.do === 'put' && o.store !== 'meta' ? (o.value as { id: string }).id : (o.key ?? ''));
  for (const o of ops) if (o.store !== 'meta') flying.set(keyOf(o), (flying.get(keyOf(o)) ?? 0) + 1);
  for (const o of small) {
    if (o.store === 'bags') {
      const b = byId.value.get(keyOf(o));
      if (b && o.do !== 'del') journal.bags[b.id] = b;
      else delete journal.bags[keyOf(o)];
    } else if (o.store === 'matters') {
      const m = matters.value.find((x) => x.id === keyOf(o));
      if (m && o.do !== 'del') journal.matters[m.id] = m;
      else delete journal.matters[keyOf(o)];
    }
  }
  if (small.some((o) => o.store !== 'meta')) jot();
  const land = (saved: boolean) => {
    for (const o of ops) {
      if (o.store === 'meta') continue;
      const key = keyOf(o);
      const left = flying.get(key)! - 1;
      if (left) flying.set(key, left);
      else flying.delete(key);
      if (saved && !left && !(o.store === 'matters' && waiting === key)) delete journal[o.store][key];
    }
    if (small.some((o) => o.store !== 'meta')) jot();
  };
  try {
    const done = await db.write(ops);
    land(true);
    if (trouble.value) trouble.value = '';
    batch(() => {
      for (const o of edits) {
        // 后面还有改动没写完时先不动内存，免得把更新的样子又盖回去
        if (flying.get(o.key)) continue;
        const v = done.get(o.key);
        if (o.store === 'bags') {
          // 另一个标签页已经删掉的，这里也不再留着
          if (!v) dropBags([o.key]);
          else if (JSON.stringify(v) !== JSON.stringify(byId.value.get(o.key))) setBags([v as Bag]);
        } else if (v) takeMatter(v as Matter);
        else matters.value = matters.value.filter((m) => m.id !== o.key);
      }
    });
    channel?.postMessage(ops.map((o) => ({ store: o.store, key: keyOf(o) })));
    return true;
  } catch (e) {
    land(false);
    trouble.value = e instanceof Error && e.name === 'QuotaExceededError' ? '浏览器给的空间满了' : e instanceof Error ? e.message : String(e);
    return false;
  }
}

/** 同一处改动，先改内存里的让界面立刻有反应，再在事务里改数据库里最新的那份 */
const editBag = (id: string, change: (b: Bag) => Bag): Op => ({ do: 'edit', store: 'bags', key: id, change });
const editMatter = (id: string, change: (m: Matter) => Matter): Op => ({ do: 'edit', store: 'matters', key: id, change });
const putBag = (b: Bag): Op => ({ do: 'put', store: 'bags', value: b });
const putMatter = (m: Matter): Op => ({ do: 'put', store: 'matters', value: m });

function setBags(changed: Bag[]): void {
  const map = new Map(changed.map((b) => [b.id, b]));
  const seen = new Set<string>();
  const next = bags.value.map((b) => {
    const c = map.get(b.id);
    if (c) seen.add(b.id);
    return c ?? b;
  });
  for (const b of changed) if (!seen.has(b.id)) next.push(b);
  bags.value = next;
  if (matcher) for (const b of changed) matcher.put(docOf(b));
}

function dropBags(ids: string[]): void {
  const gone = new Set(ids);
  bags.value = bags.value.filter((b) => !gone.has(b.id));
  for (const id of ids) matcher?.drop(id);
}

function setMatter(m: Matter): void {
  const has = matters.value.some((x) => x.id === m.id);
  matters.value = has ? matters.value.map((x) => (x.id === m.id ? m : x)) : [...matters.value, m];
}

/* ---------- 锦囊 ---------- */

export interface NewBag {
  text: string;
  when?: string;
  from?: string;
  url?: string;
  /** 签里的字不当日期看 */
  plain?: boolean;
}

export interface Added {
  added: Bag[];
  /** 早就装过、这次又遇见的 */
  again: Bag[];
  /** 这一批里互相重复、只装了一只的条数 */
  twins: number;
  ok: boolean;
}

/** 装进去。同一段话不会装两遍，而是记一笔"又遇见一次" */
export async function addBags(items: NewBag[], old = false): Promise<Added> {
  const t = now();
  const seen = new Map<string, Bag[]>();
  const note = (b: Bag) => seen.set(identity(b.text), [...(seen.get(identity(b.text)) ?? []), b]);
  bags.value.forEach(note);
  const added = new Map<string, Bag>();
  const again = new Map<string, Bag>();
  let twins = 0;
  const book = bookFor();
  const load = new Map(book.load);
  const reserve = (when: string, plain = false): Day => {
    const day = firstDue(when, today.value, { ...book, load }, plain);
    load.set(day, (load.get(day) ?? 0) + 1);
    return day;
  };
  items.forEach((it, i) => {
    const text = tidy(it.text);
    if (!text.trim()) return;
    const plain = !!it.plain;
    const when = squash(it.when ?? '');
    const from = (it.from ?? '').trim();
    const url = it.url ?? '';
    const prev = seen.get(identity(text))?.find((b) => sameBag(b, { text, url }));
    // 同一批里又出现一次：只装一只，但出处不同的话都记上
    const twin = prev && (added.get(prev.id) ?? again.get(prev.id));
    if (twin) {
      twins++;
      twin.from = joinFrom(twin.from, from);
      return;
    }
    if (prev) {
      const fresh = !!when && when !== prev.when;
      const { plain: wasPlain, ...bare } = prev;
      again.set(prev.id, {
        ...bare,
        ...((fresh ? plain : wasPlain) ? { plain: true as const } : {}),
        ...(fresh ? { when, whenDay: today.value } : {}),
        from: joinFrom(prev.from, from),
        url: prev.url || url,
        state: 'live',
        // 这次写了新签就按新签；没写的话刚见过一面，最早明天再来，本来排得更晚的不动
        due: !fresh && prev.state === 'live' && prev.due > today.value ? prev.due : reserve(fresh ? when : prev.when, fresh ? plain : !!wasPlain),
        updated: t,
        log: [...prev.log, { t, k: 'again' }, ...(fresh && prev.when ? [{ t: t + 1, k: 'when' as const, was: prev.when }] : [])],
      });
      return;
    }
    const b: Bag = {
      id: newId(),
      text,
      when,
      ...(when && plain ? { plain: true as const } : {}),
      from,
      url,
      marks: [],
      created: t + i,
      updated: t + i,
      state: 'live',
      // 成批倒进来的是以前的收藏，今天就可以开始试着想；刚看到的，明天再来
      due: old && !when ? today.value : reserve(when, plain),
      gap: 1,
      skips: 0,
      log: [],
    };
    note(b);
    added.set(b.id, b);
  });
  const news = [...added.values()];
  const met = [...again.values()];
  const before = met.map((b) => byId.value.get(b.id)!);
  setBags([...news, ...met]);
  const ok = await commit([...news, ...met].map(putBag));
  if (!ok) {
    // 没写进去就退回原样，重试时才不会被当成"又遇见一次"
    dropBags(news.map((b) => b.id));
    setBags(before);
    return { added: [], again: [], twins: 0, ok };
  }
  refreshToday();
  if (!DEMO) void navigator.storage?.persist?.();
  return { added: news, again: met, twins, ok };
}

export function changeBag(id: string, patch: Partial<Bag>, log: Later[] = []): Promise<boolean> {
  const b = byId.value.get(id);
  if (!b) return Promise.resolve(false);
  const t = now();
  const gone = patch.log ? new Set(b.log.filter((x) => !patch.log!.includes(x)).map((x) => `${x.t}${x.k}`)) : null;
  const change = (x: Bag): Bag => ({ ...x, ...patch, updated: t, log: [...(gone ? x.log.filter((y) => !gone.has(`${y.t}${y.k}`)) : x.log), ...log] });
  setBags([change(b)]);
  return commit([editBag(id, change)]);
}

/** 往后每天已经答应了几只。算某一只的新日子时，它自己原来占的位置不算 */
export const bookFor = (except = ''): Book => openBook(bags.value, today.value, settings.value.daily, except);

/** 改"什么时候拆"。日期变了，来找你的日子也跟着变；放下的写了新签，就是想让它再来 */
export function setWhen(id: string, when: string, plain = false): Promise<boolean> {
  const b = byId.value.get(id);
  if (!b) return Promise.resolve(false);
  const w = squash(when);
  if (w === b.when && plain === !!b.plain) return Promise.resolve(true);
  const t = now();
  const log: Later[] = b.when && w !== b.when ? [{ t, k: 'when', was: b.when }] : [];
  if (w && b.state === 'rest') log.push({ t: t + 1, k: 'wake' });
  return changeBag(id, { when: w, whenDay: today.value, plain: plain ? true : undefined, ...(w ? { state: 'live', due: firstDue(w, today.value, bookFor(id), plain) } : {}) }, log);
}

function markDone(id: string): void {
  const t = todays.value;
  if (!t || !t.picks.includes(id) || t.done.includes(id)) return;
  saveToday({ ...t, done: [...t.done, id] });
}

/** 处理今天的一只。返回撤销函数，点错了可以整个退回去 */
function settleBag(id: string, change: (b: Bag) => Partial<Bag>, log: Later[] = []): () => void {
  const b = byId.value.get(id);
  const t = todays.value;
  if (!b) return () => {};
  batch(() => {
    markDone(id);
    void changeBag(id, change(b), log);
  });
  return () => {
    // 退回原样，但刚才写下的感想留着，不能跟着一起没了
    const back = { ...b, updated: now(), log: [...b.log, ...log.filter((x) => x.k === 'note')] };
    batch(() => {
      setBags([back]);
      if (t && t.day === todays.value?.day) saveToday({ ...todays.value, done: todays.value.done.filter((x) => x !== id || t.done.includes(x)) });
    });
    void commit([putBag(back)]);
  };
}

export function openBag(id: string, ok: boolean, guess: string, note: string): () => void {
  const b = byId.value.get(id);
  if (!b) return () => {};
  const t = now();
  // 同一天拆了又拆，以最后一次的答案为准
  const earlier = openedToday(b, today.value);
  const was = earlier?.was ?? b.gap;
  const log: Later[] = [{ t, k: 'open', ok, was, ...(guess.trim() ? { guess: guess.trim() } : {}) }];
  if (note.trim()) log.push({ t: t + 1, k: 'note', text: note.trim() });
  // 已经放下的，选了"想起来了"或"没想起来"就是要它再来，得先重新拿起
  if (b.state === 'rest') log.unshift({ t, k: 'wake' });
  return settleBag(id, () => ({ ...afterOpen(b, ok, today.value, bookFor(id)), state: 'live', ...(earlier ? { log: b.log.filter((x) => x !== earlier) } : {}) }), log);
}

export const skipBag = (id: string): (() => void) => settleBag(id, (b) => afterSkip(b, today.value, bookFor(id)));

export const restBag = (id: string, before: Later[] = []): (() => void) => settleBag(id, () => ({ state: 'rest', skips: 0 }), [...before, { t: now(), k: 'rest' }]);

export function wakeBag(id: string): void {
  void changeBag(id, { state: 'live', due: firstDue('', today.value, bookFor(id)), gap: 1 }, [{ t: now(), k: 'wake' }]);
}

export async function deleteBag(id: string): Promise<Bag | null> {
  const b = byId.value.get(id);
  if (!b) return null;
  dropBags([id]);
  await commit([{ do: 'del', store: 'bags', key: id }]);
  refreshToday();
  return b;
}

export function putBack(b: Bag): void {
  setBags([b]);
  void commit([putBag(b)]);
  refreshToday();
}

/* ---------- 手头的事 ---------- */

export function addMatter(text: string): Matter {
  const t = now();
  const m: Matter = { id: newId(), text: text.trim(), created: t, updated: t, done: 0, blocks: [], no: [] };
  setMatter(m);
  void commit([putMatter(m)]);
  return m;
}

export function changeMatter(id: string, change: Partial<Matter> | ((m: Matter) => Partial<Matter>)): void {
  flushMatter();
  const m = matters.value.find((x) => x.id === id);
  if (!m) return;
  const t = now();
  const apply = (x: Matter): Matter => ({ ...x, ...(typeof change === 'function' ? change(x) : change), updated: t });
  setMatter(apply(m));
  void commit([editMatter(id, apply)]);
}

let timer = 0;
let waiting: string | null = null;
/** 正在打、还没写进数据库的段落，以及动之前是什么样；'' 代表标题 */
const typing = new Map<string, string>();

/** 打字时用：先同步记一笔，停顿片刻再写进数据库 */
export function typeMatter(id: string, patch: Partial<Matter>): void {
  if (waiting && waiting !== id) flushMatter();
  const m = matters.value.find((x) => x.id === id);
  if (!m) return;
  const next = { ...m, ...patch, updated: now() };
  if (patch.text !== undefined && !typing.has('')) typing.set('', m.text);
  if (patch.blocks) {
    const old = new Map(m.blocks.map((b) => [b.id, b]));
    for (const b of patch.blocks) if (old.get(b.id) !== b && !typing.has(b.id)) typing.set(b.id, old.get(b.id)?.text ?? '');
  }
  setMatter(next);
  waiting = id;
  journal.matters[id] = next;
  jot();
  clearTimeout(timer);
  timer = window.setTimeout(flushMatter, 350);
}

export function flushMatter(): void {
  clearTimeout(timer);
  const id = waiting;
  const mine = new Map(typing);
  waiting = null;
  typing.clear();
  const m = id && matters.value.find((x) => x.id === id);
  if (!m) return;
  // 只把自己打的那几段并进数据库里最新的一份
  void commit([editMatter(m.id, (x) => mergeDraft(x, m, mine))]);
}

/** 收到数据库里的新版本。正在打字的话，自己手里的段落不动 */
function takeMatter(v: Matter): void {
  const ours = matters.value.find((x) => x.id === v.id);
  const next = waiting === v.id && ours ? mergeDraft(v, ours, typing) : v;
  if (JSON.stringify(next) !== JSON.stringify(ours)) setMatter(next);
}

/** 把原句放进草稿，并在锦囊的"后来"里记一笔 */
export function useQuote(matterId: string, bagId: string, text: string): void {
  flushMatter();
  const m = matters.value.find((x) => x.id === matterId);
  const b = byId.value.get(bagId);
  if (!m || !b || !text.trim()) return;
  const t = now();
  const quote: Block = { id: newId(), k: 'quote', text: text.trim(), bag: b.id, from: b.from, url: b.url };
  const after: Block = { id: newId(), k: 'mine', text: '' };
  const put = (x: Matter): Matter => ({ ...x, updated: t, blocks: [...x.blocks.filter((c, i) => !(c.k === 'mine' && !c.text.trim() && i === x.blocks.length - 1)), quote, after] });
  const book = bookFor(b.id);
  const note = (x: Bag): Bag => ({ ...x, ...afterUse(x, today.value, book), updated: t, log: [...x.log, { t, k: 'use', matter: m.id, title: squash(m.text), quote: text.trim(), was: { due: x.due, gap: x.gap, skips: x.skips } }] });
  batch(() => {
    setMatter(put(m));
    setBags([note(b)]);
  });
  void commit([editMatter(m.id, put), editBag(b.id, note)]);
}

/** 从草稿里拿掉引文时，"用过"的记录也一起撤销，不留下没发生过的事。返回撤销函数 */
export function removeBlock(matterId: string, blockId: string): () => void {
  flushMatter();
  const m = matters.value.find((x) => x.id === matterId);
  const at = m?.blocks.findIndex((x) => x.id === blockId) ?? -1;
  const block = m?.blocks[at];
  if (!m || !block) return () => {};
  const t = now();
  const drop = (x: Matter): Matter => ({ ...x, updated: t, blocks: x.blocks.filter((c) => c.id !== blockId) });
  const b = block.k === 'quote' ? byId.value.get(block.bag) : undefined;
  const same = (x: Later): boolean => x.k === 'use' && x.matter === m.id && block.k === 'quote' && x.quote === block.text;
  const gone = b?.log.findLast(same);
  const forget = (x: Bag): Bag => {
    const i = x.log.findLastIndex(same);
    if (i < 0) return x;
    const use = x.log[i] as Extract<Later, { k: 'use' }>;
    // 用过以后没再拆过，就连排定的日子也恢复原样
    const back = use.was && !x.log.slice(i + 1).some((y) => y.k === 'open' || y.k === 'use') ? use.was : {};
    return { ...x, ...back, updated: t, log: x.log.filter((_, k) => k !== i) };
  };
  const ops = [editMatter(m.id, drop)];
  batch(() => {
    setMatter(drop(m));
    if (b && gone) {
      setBags([forget(b)]);
      ops.push(editBag(b.id, forget));
    }
  });
  void commit(ops);
  return () => {
    const u = now();
    const back = (x: Matter): Matter => ({ ...x, updated: u, blocks: x.blocks.some((c) => c.id === blockId) ? x.blocks : [...x.blocks.slice(0, at), block, ...x.blocks.slice(at)] });
    const recall = (x: Bag): Bag => ({ ...x, ...(b ? { due: b.due, gap: b.gap, skips: b.skips } : {}), updated: u, log: [...x.log, gone!].sort((p, q) => p.t - q.t) });
    const cur = matters.value.find((x) => x.id === matterId);
    const bag = b && byId.value.get(b.id);
    const undo = [editMatter(matterId, back)];
    batch(() => {
      if (cur) setMatter(back(cur));
      if (bag && gone) {
        setBags([recall(bag)]);
        undo.push(editBag(bag.id, recall));
      }
    });
    void commit(undo);
  };
}

export function deleteMatter(id: string): Matter | null {
  flushMatter();
  const m = matters.value.find((x) => x.id === id) ?? null;
  matters.value = matters.value.filter((x) => x.id !== id);
  void commit([{ do: 'del', store: 'matters', key: id }]);
  return m;
}

export function putMatterBack(m: Matter): void {
  setMatter(m);
  void commit([putMatter(m)]);
}

/* ---------- 对得上的 ---------- */

/** 依赖锦囊和词表，任一变化后重新计算 */
export function match(text: string, skip?: ReadonlySet<string>, plus?: readonly string[]): Hit[] {
  void bags.value;
  if (!lexicon.value || !matcher || !text.trim()) return [];
  return matcher.query(text.slice(0, 4000), skip, plus);
}

/** "是不是在说"：从你自己的锦囊里挑几个可能相关的词 */
export function suggest(text: string, skip?: ReadonlySet<string>): string[] {
  void bags.value;
  if (!lexicon.value || !matcher || !text.trim()) return [];
  return matcher.suggest(text.slice(0, 4000), skip);
}

export const matterQuery = (m: Matter): string =>
  [m.text, ...m.blocks.flatMap((b) => (b.k === 'mine' && b.text.trim() ? [b.text] : []))].join('\n');

function context(): PickContext {
  const related: PickContext['related'] = new Map();
  const fortnight = now() - 14 * 86_400_000;
  // 两周没动过的事多半已经过去了；已经用上的也不必再提
  for (const m of openMatters.value.filter((x) => x.updated > fortnight).slice(0, 8)) {
    const used = m.blocks.flatMap((b) => (b.k === 'quote' ? [b.bag] : []));
    for (const h of match(matterQuery(m), new Set([...m.no, ...used]))) {
      if (h.level === 'sure' && !related.has(h.id)) related.set(h.id, { id: m.id, title: shortTitle(m) });
    }
  }
  return { today: today.value, daily: settings.value.daily, related };
}

export const pickContext = computed(context);

/* ---------- 今天 ---------- */

function saveToday(t: Today): void {
  todays.value = t;
  void commit([{ do: 'put', store: 'meta', key: 'today', value: t }]);
}

/** 这只什么时候来，照实说。到了时候但今天排不下的，不能说成"今天来" */
export function sayDue(b: Bag): string {
  if (b.state === 'rest') return '放下了，不再主动来';
  const due = dueOf(b, today.value);
  if (due > today.value) return `${sayAhead(due, today.value)}来找你`;
  const t = todays.value;
  if (t && t.day === today.value && t.picks.includes(b.id) && !t.done.includes(b.id)) return '今天来找你';
  return '排着队，轮到就来';
}

/** 今天的几只还没选好（刚打开、词义索引还在建） */
export const choosing = computed(() => todays.value?.day !== today.value);

export function refreshToday(): void {
  // 等索引建好再选，才知道哪几只和手头的事有关
  if (phase.value !== 'ready' || (!lexicon.value && !lexiconFailed.value)) return;
  const next = pickToday(bags.value, todays.value, pickContext.value);
  if (JSON.stringify(next) !== JSON.stringify(todays.value)) saveToday(next);
}

/** 想多拆一只 */
export function oneMore(): Bag | null {
  const t = todays.value;
  return pickExtra(bags.value, t?.picks ?? [], pickContext.value);
}

export function changeSettings(patch: Partial<Settings>): void {
  settings.value = { ...settings.value, ...patch };
  void commit([{ do: 'put', store: 'meta', key: 'settings', value: settings.value }]);
  refreshToday();
}

/* ---------- 备份与清空 ---------- */

export async function applyMerge(m: Merge): Promise<boolean> {
  // 往空的袋子里导，就连每天几只的设置也一起带来
  const blank = !bags.value.length && !matters.value.length;
  const ok = await commit([...m.bags.map(putBag), ...m.matters.map(putMatter)]);
  if (!ok) return false;
  if (blank && m.daily !== settings.value.daily) changeSettings({ daily: m.daily });
  batch(() => {
    setBags(m.bags);
    for (const x of m.matters) setMatter(x);
  });
  refreshToday();
  return true;
}

export async function wipe(): Promise<void> {
  clearTimeout(timer);
  waiting = null;
  await db.clear();
  for (const k of Object.keys(localStorage)) if (k.startsWith(`${NAME}:`)) localStorage.removeItem(k);
  channel?.postMessage('wiped');
  batch(() => {
    for (const b of bags.value) matcher?.drop(b.id);
    bags.value = [];
    matters.value = [];
    settings.value = DEFAULT_SETTINGS;
    todays.value = null;
  });
}

/** 离开示例空间：整库删除。自己在里面装的，可以先带回自己的空间 */
export async function leaveDemo(carry: boolean): Promise<void> {
  if (!DEMO) return;
  flushMatter();
  if (carry) {
    const mine = await DB.open(DB_MINE);
    // 示例里的时间可能往后拨过，带回去之前先拨回来
    const back = shift.value;
    const days = -Math.round(back / 86_400_000);
    const ops: Op[] = [
      ...bags.value
        .filter((b) => !b.sample)
        .map((b) =>
          putBag({
            ...b,
            created: b.created - back,
            updated: b.updated - back,
            due: addDays(b.due, days),
            ...(b.whenDay ? { whenDay: addDays(b.whenDay, days) } : {}),
            log: b.log.map((x): Later => (x.k === 'use' && x.was ? { ...x, t: x.t - back, was: { ...x.was, due: addDays(x.was.due, days) } } : { ...x, t: x.t - back })),
          }),
        ),
      ...matters.value.filter((m) => !m.sample).map((m) => putMatter({ ...m, created: m.created - back, updated: m.updated - back, done: m.done && m.done - back })),
    ];
    await mine.write(ops);
    mine.close();
  }
  channel?.close();
  db.close();
  await DB.remove(DB_DEMO);
  for (const k of Object.keys(localStorage)) if (k.startsWith(`${DB_DEMO}:`)) localStorage.removeItem(k);
  location.href = location.pathname;
}

export function fastForward(days: number): void {
  if (!DEMO) return;
  shift.value += days * 86_400_000;
  tick.value = Date.now();
  void commit([{ do: 'put', store: 'meta', key: 'shift', value: shift.value }]);
  refreshToday();
}

export const shiftedDays = computed(() => Math.round(shift.value / 86_400_000));

/* ---------- 启动 ---------- */

async function loadLexicon(): Promise<void> {
  try {
    const res = await fetch(new URL('lexicon.bin', document.baseURI));
    if (!res.ok) throw new Error(String(res.status));
    const lex = parseLexicon(await res.arrayBuffer());
    matcher = new Matcher(lex);
    // 收藏多的时候分批建索引，不让页面卡住。中途有改动，setBags 会放进最新的一版
    const ids = bags.value.map((b) => b.id);
    for (let i = 0; i < ids.length; i++) {
      const b = byId.value.get(ids[i]!);
      if (b) matcher.put(docOf(b));
      if (i % 60 === 59) await new Promise((r) => setTimeout(r));
    }
    lexicon.value = lex;
  } catch {
    lexiconFailed.value = true;
  }
}

/** 上次来是哪天。页面一直开着、隔天再看也算来过，不能说成"好几天没来" */
let seenOn = '';
function visit(): void {
  if (seenOn === today.value) return;
  away.value = seenOn ? Math.max(0, daysBetween(seenOn, today.value)) : 0;
  seenOn = today.value;
  void commit([{ do: 'put', store: 'meta', key: 'lastVisit', value: now() }]);
}

/** 上次没来得及写进数据库的，现在补上：点完就关、写着写着崩溃，都在这里接回来 */
async function recover(): Promise<void> {
  const own = kept<Journal>('journal');
  const rest = await leftovers<Journal>('journal@');
  const ops: Op[] = [];
  const have = new Map(matters.value.map((m) => [m.id, m]));
  for (const j of [...(own ? [own] : []), ...rest.map((x) => x.v)]) {
    for (const b of Object.values(j.bags ?? {})) {
      const cur = byId.value.get(b.id);
      if (cur && cur.updated >= b.updated) continue;
      setBags([b]);
      ops.push(putBag(b));
    }
    for (const m of Object.values(j.matters ?? {})) {
      const cur = have.get(m.id);
      if (cur && cur.updated >= m.updated) continue;
      have.set(m.id, m);
      setMatter(m);
      ops.push(putMatter(m));
    }
  }
  // 拆开以后写了感想，没点按钮就崩溃或刷新的，也替他记下
  for (const { key, name, v } of await leftovers<{ note?: string }>('open:')) {
    const b = byId.value.get(name.slice(5));
    if (b && v.note?.trim()) {
      const next = { ...b, updated: now(), log: [...b.log, { t: now(), k: 'note' as const, text: v.note.trim() }] };
      setBags([next]);
      ops.push(putBag(next));
    }
    localStorage.removeItem(key);
  }
  if (ops.length && !(await commit(ops))) return;
  keep('journal', undefined);
  for (const x of rest) localStorage.removeItem(x.key);
}

export async function boot(): Promise<void> {
  try {
    db = await DB.open(NAME);
    if (DEMO && !(await db.get('meta', 'seeded'))) {
      const { sampleData } = await import('./core/sample.ts');
      const s = sampleData(Date.now());
      await db.write([
        ...s.bags.map(putBag),
        ...s.matters.map(putMatter),
        { do: 'put', store: 'meta', key: 'seeded', value: true },
      ]);
    }
    const [b, m, s, t, last, sh] = await Promise.all([
      db.all<Bag>('bags'),
      db.all<Matter>('matters'),
      db.get<Settings>('meta', 'settings'),
      db.get<Today>('meta', 'today'),
      db.get<number>('meta', 'lastVisit'),
      db.get<number>('meta', 'shift'),
    ]);
    batch(() => {
      if (DEMO && sh) shift.value = sh;
      bags.value = b.sort((x, y) => x.created - y.created);
      matters.value = m;
      settings.value = { ...DEFAULT_SETTINGS, ...s };
      todays.value = t ?? null;
      seenOn = last ? dayOf(last) : '';
    });
    await recover();
  } catch (e) {
    fatal.value = e instanceof Error ? e.message : String(e);
    phase.value = 'broken';
    return;
  }
  phase.value = 'ready';
  visit();
  void loadLexicon().then(refreshToday);

  const wake = () => {
    if (document.visibilityState === 'hidden') {
      flushMatter();
      return;
    }
    const before = today.value;
    tick.value = Date.now();
    if (today.value !== before) refreshToday();
    visit();
  };
  document.addEventListener('visibilitychange', wake);
  addEventListener('pagehide', flushMatter);
  setInterval(wake, 30_000);

  if (channel) {
    channel.onmessage = async (e: MessageEvent) => {
      if (e.data === 'wiped') {
        location.reload();
        return;
      }
      for (const c of e.data as { store: string; key: string }[]) {
        if (c.store === 'bags') {
          const v = await db.get<Bag>('bags', c.key);
          if (v) setBags([v]);
          else dropBags([c.key]);
        } else if (c.store === 'matters') {
          const v = await db.get<Matter>('matters', c.key);
          if (v) takeMatter(v);
          else matters.value = matters.value.filter((x) => x.id !== c.key);
        } else if (c.key === 'today') todays.value = (await db.get<Today>('meta', 'today')) ?? null;
        else if (c.key === 'settings') settings.value = { ...DEFAULT_SETTINGS, ...(await db.get<Settings>('meta', 'settings')) };
      }
    };
  }
}

/** 你想起的话和原文共同的部分。只数真正写到的，不打分 */
export function shared(guess: string, text: string): string[] {
  const lex = lexicon.value;
  const body = text.toLowerCase();
  const out: string[] = [];
  if (lex) {
    const has = new Set(tokenize(lex, text).map((t) => t.w));
    for (const t of tokenize(lex, guess)) {
      if (STOP.has(t.w) || out.includes(t.w)) continue;
      // 单字容易碰巧相同，只留少见的字
      if (t.w.length === 1 && (lex.prob[t.id] ?? 0) >= 2e-4) continue;
      if (has.has(t.w) || (t.w.length >= 2 && body.includes(t.w))) out.push(t.w);
    }
  }
  if (out.length) return out.slice(0, 12);
  // 全是"不是不想，是不敢"这样的虚词时，改为找一样的片段，不能把一字不差的说成没有相同
  const parts = guess.toLowerCase().split(/[^\p{L}\p{N}]+/u).filter(Boolean);
  for (const p of parts) {
    for (let i = 0; i < p.length; ) {
      let n = p.length - i;
      while (n > 0 && !body.includes(p.slice(i, i + n))) n--;
      if (n >= Math.min(2, body.trim().length)) out.push(p.slice(i, i + n));
      i += Math.max(1, n);
    }
  }
  return [...new Set(out)].slice(0, 8);
}
