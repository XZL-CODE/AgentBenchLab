export const STORAGE_KEY = "shiye.workspace.v1";

export function dayKey(date = new Date()) {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

export function afterDays(days, from = new Date()) {
  const next = new Date(from);
  next.setDate(next.getDate() + days);
  return dayKey(next);
}

const examples = [
  [
    "散步时，为什么要留点空白？",
    "今天散步时没有戴耳机，才发现巷口的修鞋摊搬了位置。那些我以为每天都看见的东西，其实很久没有认真看过了。下次卡在一个问题上时，我想先出门走一小圈，把注意力还给路上。"
  ],
  [
    "怎样判断自己真的理解了？",
    "读完一段很有道理的话，先合上书，试着用自己的话讲给一个朋友听。讲到卡住的地方再翻回去看。那些说不清楚的连接，往往就是我还没弄明白的部分。"
  ],
  [
    "迟迟没有动手的时候呢？",
    "整理书桌这件事已经拖了两周。今晚只清出了一块能放下笔记本的地方，居然就愿意坐下来写东西了。也许下次面对一件一直拖延的事，可以先找出一个十分钟内能完成的动作。"
  ]
];

export function initialState(now = new Date()) {
  return {
    version: 1,
    pages: examples.map(([cue, body], index) => ({
      id: `example-${index + 1}`,
      cue,
      body,
      created: now.getTime(),
      due: dayKey(now),
      example: true,
      history: [],
      draft: null
    }))
  };
}

export function readState(storage) {
  const raw = storage.getItem(STORAGE_KEY);
  if (raw === null) return initialState();
  const state = JSON.parse(raw);
  if (state.version !== 1 || !Array.isArray(state.pages)) {
    throw new Error("无法读取此版本的收藏数据");
  }
  return state;
}

export function makePage(body, cue, now = new Date()) {
  return {
    id: crypto.randomUUID(),
    body: body.trim(),
    cue: cue.trim(),
    created: now.getTime(),
    due: afterDays(1, now),
    example: false,
    history: [],
    draft: null
  };
}

export function duePages(pages, today = dayKey()) {
  return pages
    .filter(page => page.due <= today)
    .sort((a, b) =>
      Number(a.example) - Number(b.example) ||
      a.due.localeCompare(b.due) ||
      a.created - b.created
    );
}

export function finishReview(page, days, now = new Date()) {
  const draft = page.draft;
  page.history.unshift({
    when: now.getTime(),
    thought: draft?.thought.trim() || "",
    use: draft?.use.trim() || "",
    original: page.body,
    cue: page.cue
  });
  page.due = afterDays(days, now);
  page.draft = null;
}
