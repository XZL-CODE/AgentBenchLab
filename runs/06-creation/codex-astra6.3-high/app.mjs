import {
  storageKey,
  createItem,
  demo,
  schedule,
  interval,
  day,
  review,
  clue,
  fields,
  matches,
} from "./memory.mjs";
import { icon } from "./icons.mjs";

const $ = (selector) => document.querySelector(selector);
const panel = $("#panel");
const confirmPanel = $("#confirm");
const search = $(".search input");
const toast = $("#toast");
const sampleBadge = '<span class="sample">示例</span>';
let snapshot;
let state;
let toastTimer;
let openDay = day();
let shownItem;
let question;
let confirmAction;

function escape(text) {
  return String(text)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function notify(message) {
  clearTimeout(toastTimer);
  const host = confirmPanel.open
    ? confirmPanel
    : panel.open
      ? panel
      : document.body;
  host.append(toast);
  toast.textContent = message;
  toast.hidden = false;
  toastTimer = setTimeout(() => (toast.hidden = true), 3000);
}

function load() {
  try {
    snapshot = localStorage.getItem(storageKey);
    state = snapshot === null ? demo() : JSON.parse(snapshot);
    if (!Array.isArray(state.items)) throw new Error();
    return true;
  } catch {
    $("main").textContent =
      "无法读取本机收藏。请检查浏览器存储权限和数据后刷新。";
    $("#storage-status").textContent = "读取失败";
    $(".tools button").disabled = true;
    return false;
  }
}

function commit(next) {
  try {
    if (localStorage.getItem(storageKey) !== snapshot) {
      notify("其他页面已更新收藏。请保留你的输入，关闭弹窗后刷新。");
      return false;
    }
    const data = JSON.stringify(next);
    localStorage.setItem(storageKey, data);
    snapshot = data;
    state = next;
    return true;
  } catch {
    notify("保存失败，请检查本机存储空间和浏览器权限。");
    return false;
  }
}

function dateName(value) {
  const [year, month, date] = value.split("-").map(Number);
  return `${year === new Date().getFullYear() ? "" : year + "年"}${month}月${date}日`;
}

function button(action, label, symbol, style = "text-button", end = false) {
  const graphic = symbol ? icon(symbol) : "";
  return `<button type="button" class="${style}" data-action="${action}">
    ${end ? label + graphic : graphic + label}
  </button>`;
}

function iconButton(action, label, symbol) {
  return `<button type="button" class="icon-button" data-action="${action}"
    title="${label}" aria-label="${label}">
    ${icon(symbol)}
  </button>`;
}

function promptHtml(cue) {
  if (cue.prompt) return escape(cue.prompt);
  if (!(cue.prefix.trim() || cue.suffix.trim()))
    return "还记得这条收藏的内容吗？";
  return `${escape(cue.prefix)}<span class="blank" role="img" aria-label="空缺"></span>${escape(cue.suffix)}`;
}

function hero(active, ready, next) {
  let title, hint, actions, eyebrow;
  if (active) {
    question = clue(active);
    title = promptHtml(question);
    eyebrow = `${question.prompt ? "回想一下" : "补全原文"}
      ${active.example ? sampleBadge : ""}`;
    hint = question.prompt
      ? "先在心里回答，再对照原文。"
      : "试着想起空白处的内容，再对照原文。";
    actions = button("reveal", "查看原文", "arrow", "primary", true);
    if (ready.length > 1) actions += button("skip", "换一条", "cycle");
  } else if (next) {
    eyebrow = "今日已完成";
    title = "今天的回顾完成了";
    hint = `下一次回顾在 ${dateName(next)}，也可以去收藏库随时练习。`;
    actions = button("library", "打开收藏库", "arrow", "primary", true);
  } else {
    eyebrow = "开始使用";
    title = "留下一段想记住的话";
    hint = "粘贴一段原文，拾页会选取其中一句，留空给你回想。";
    actions = button("add", "添加第一条收藏", "plus", "primary");
  }

  return `<div class="feature">
    <div class="eyebrow">
      ${icon(active || !next ? "spark" : "check")}
      ${eyebrow}
    </div>
    <h2 class="prompt ${active && (!question.prompt || question.prompt.length > 22) ? "excerpt" : ""}">${title}</h2>
    <p class="hint">${escape(hint)}</p>
    <div class="hero-actions">${actions}</div>
  </div>`;
}

function heading(label, examples, all = false) {
  return `<div class="section-heading">
    <h2>${label}</h2>
    ${examples ? button("clear-demo", "清除示例", "trash", "text-button muted") : ""}
    ${all ? button("library", "查看全部", "right", "text-button more", true) : ""}
  </div>`;
}

function emphasize(value, terms) {
  if (!terms.length) return escape(value);
  const pattern = terms
    .map((term) => term.replace(/[.*+?^\${}()|[\]\\]/g, "\\$&"))
    .join("|");
  const re = new RegExp(`(${pattern})`, "giu");
  return value
    .split(re)
    .map((part, i) => (i % 2 ? `<mark>${escape(part)}</mark>` : escape(part)))
    .join("");
}

function excerpt(item, terms) {
  const [first, ...rest] = item.text.trim().split(/\r?\n+/);
  const chars = Array.from(first.trim());
  const delimiter = chars.findIndex(
    (c, i) => i >= 8 && /[，。？！；：]/u.test(c),
  );
  const limit =
    delimiter >= 8 && delimiter < 22 && chars.length > 22 ? delimiter + 1 : 22;
  const title =
    chars
      .slice(0, limit)
      .join("")
      .replace(/[，。；：]$/, "") +
    (limit === 22 && chars.length > 22 ? "…" : "");
  const remaining = [chars.slice(limit).join(""), ...rest].join(" ").trim();
  if (terms.length) {
    // The source already has its own line on every card.
    const [text, , question, ...notes] = fields(item);
    for (const [i, field] of [text, question, ...notes].entries()) {
      const lower = field.toLowerCase();
      const term = terms.find((value) => lower.includes(value.toLowerCase()));
      if (!term) continue;
      const start = Math.max(0, lower.indexOf(term.toLowerCase()) - 14);
      const label = ["", "问题 · "][i] ?? "笔记 · ";
      return {
        title,
        body: label + (start ? "…" : "") + field.slice(start, start + 120),
      };
    }
  }
  return {
    title,
    body: remaining.slice(0, 140) || item.question || item.source,
  };
}

function cards(items, terms = [], current = null) {
  return `<div class="cards">
    ${items
      .map((item, i) => {
        const hidden = current?.id === item.id;
        const { title, body } = hidden
          ? { title: "正在回顾这条收藏", body: "原文暂时隐藏，点击即可查看。" }
          : excerpt(item, terms);
        const status =
          item.due <= day() ? "待回顾" : dateName(item.due) + "回顾";
        return `<article class="card" data-id="${escape(item.id)}">
        <div class="card-top">
          <span class="mark mark-${i % 3}"></span>
          ${item.example ? sampleBadge : `<span>${dateName(day(item.created))}收藏</span>`}
          ${iconButton("copy", "复制原文", "copy")}
        </div>
        <h3>
          <button data-action="detail">${emphasize(title, terms)}</button>
        </h3>
        <p>${emphasize(body, terms)}</p>
        <div class="card-meta">
          <span>${icon("bookmark")}${item.source ? emphasize(item.source, terms) : "个人收藏"}</span>
          <span>${status}</span>
        </div>
      </article>`;
      })
      .join("")}
  </div>`;
}

function renderResults() {
  const terms = search.value.trim().split(/\s+/).filter(Boolean);
  const found = state.items.filter((item) => matches(item, terms));
  const personal = found.filter((item) => !item.example);
  const examples = found.filter((item) => item.example);
  let html = "";
  if (personal.length) {
    html += heading(`我的收藏 · ${personal.length}`) + cards(personal, terms);
  }
  if (examples.length) {
    html +=
      heading(`示例收藏 · ${examples.length}`, true) + cards(examples, terms);
  }
  if (!found.length) {
    html = `<p class="empty">${terms.length ? "没有找到匹配的收藏，换个词试试。" : "还没有收藏，点击「新增收藏」粘贴第一段文字。"}</p>`;
  }
  $("#results").innerHTML = html;
}

function render() {
  openDay = day();
  const library = location.hash === "#library";
  const name = library ? "收藏库" : "今日回顾";
  document.title = `拾页 · ${name}`;
  $("h1").textContent = name;
  $("#today").hidden = library;
  $("#library").hidden = !library;
  for (const link of document.querySelectorAll("nav a")) {
    if (link.hash === (library ? "#library" : "#today"))
      link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  if (library) {
    $("#subtitle").textContent = "";
    renderResults();
    return;
  }
  const { pool, ready, active, next } = schedule(state, openDay);
  shownItem = active;
  const weekday = new Date().toLocaleDateString("zh-CN", { weekday: "long" });
  $("#subtitle").textContent = `${dateName(openDay)}  ${weekday}`;
  $("#hero").innerHTML = hero(active, ready, next);
  if (ready.length) {
    $(".eyebrow").insertAdjacentHTML(
      "beforeend",
      `<span class="count">${ready.length} 条待回顾</span>`,
    );
  }
  const recent = pool.filter((item) => item !== active).slice(0, 3);
  if (recent.length < 3 && active) recent.push(active);
  $("#recent").innerHTML = pool.length
    ? heading("最近收藏", pool[0].example, true) + cards(recent, [], active)
    : "";
}

function openPanel(title, content) {
  panel.innerHTML = `<div class="panel-heading">
    <h2 id="panel-title">${title}</h2>
    ${iconButton("close", "关闭", "close")}
  </div>
  ${content}`;
  if (!panel.open) panel.showModal();
  panel.scrollTop = 0;
}

function editor(item) {
  openPanel(
    item ? "编辑收藏" : "新增收藏",
    `
    <form id="editor">
      <label>
        原文
        <textarea name="text" rows="7" placeholder="粘贴文章片段，或写下刚冒出的想法…" required autofocus></textarea>
      </label>
      <label>
        回顾问题 <span>选填 · 留空时自动从原文出填空题</span>
        <textarea name="question" rows="2" placeholder="过几天，你想问自己什么？"></textarea>
      </label>
      <label>
        来源 <span>选填</span>
        <input name="source" placeholder="书名、作者或原文链接">
      </label>
      <div class="actions">
        ${button("close", "取消")}
        <button class="primary">${item ? "保存修改" : "保存收藏"}</button>
      </div>
    </form>`,
  );
  const form = $("#editor");
  if (item) {
    for (const field of ["text", "question", "source"])
      form.elements[field].value = item[field];
  }
  form.elements.text.focus();
  form.onsubmit = (event) => {
    event.preventDefault();
    const text = form.elements.text.value;
    if (!text.trim()) {
      notify("请输入原文内容");
      form.elements.text.focus();
      return;
    }
    const question = form.elements.question.value.trim();
    const source = form.elements.source.value.trim();
    const saved = item
      ? { ...item, text, question, source }
      : createItem(text, question, source);
    const items = item
      ? state.items.map((entry) => (entry === item ? saved : entry))
      : [saved, ...state.items];
    if (!commit({ items, current: item ? state.current : saved.id })) return;
    panel.close();
    search.value = "";
    render();
    if (item) detail(saved);
    else if (location.hash === "#library") location.hash = "today";
    window.scrollTo(0, 0);
    notify(item ? "修改已保存" : "已保存到本机，今天就能回顾");
  };
}

function sourceHtml(item) {
  if (!item.source) return "";
  const value = escape(item.source);
  const source = /^https?:\/\/\S+$/i.test(item.source)
    ? `<a href="${value}" target="_blank" rel="noreferrer">${value} ↗</a>`
    : value;
  return `<p class="source">来源 · ${source}</p>`;
}

function original(item, cue) {
  const text = cue?.answer
    ? `${escape(cue.before)}<mark>${escape(cue.answer)}</mark>${escape(cue.after)}`
    : escape(item.text);
  return `<div class="original">
    <div class="original-heading">
      <strong>收藏原文</strong>
      ${item.example ? sampleBadge : ""}
      ${button("copy", "复制原文", "copy")}
    </div>
    <div class="full-text" tabindex="0">${text}</div>
    ${sourceHtml(item)}
  </div>`;
}

function historyHtml(item, showNotes = false) {
  if (!item.reviews.length) return "";
  return `<details${showNotes ? " open" : ""}>
    <summary>回顾记录与笔记（${item.reviews.length}）</summary>
    ${item.reviews
      .map(
        ({ at, recalled, note }) => `
      <div class="record">
        <span>${dateName(day(at))} · ${recalled ? "想起来了" : "没想起"}</span>
        ${note ? `<p>${escape(note)}</p>` : ""}
      </div>`,
      )
      .join("")}
  </details>`;
}

function detail(item) {
  shownItem = item;
  const terms = search.value.toLowerCase().split(/\s+/).filter(Boolean);
  const showNotes = item.reviews.some(({ note }) =>
    terms.some((term) => note.toLowerCase().includes(term)),
  );
  const due = item.due <= day() ? "待回顾" : `下次回顾 · ${dateName(item.due)}`;
  openPanel(
    "收藏详情",
    `
    <div class="meta">
      ${item.example ? "示例收藏" : dateName(day(item.created)) + "收藏"}
      <span>${due}</span>
    </div>
    ${item.question ? `<p class="question">${escape(item.question)}</p>` : ""}
    ${original(item)}
    ${historyHtml(item, showNotes)}
    <div class="actions">
      ${button("delete", "删除", "trash", "text-button danger")}
      ${item.example ? "" : button("edit", "编辑", "pencil")}
      ${button("practice", "现在回顾", "cycle", "primary")}
    </div>`,
  );
}

function practice(item) {
  shownItem = item;
  question = clue(item);
  openPanel(
    question.prompt ? "回想一下" : "补全原文",
    `
    <h3 class="practice">${promptHtml(question)}</h3>
    <div class="actions">
      ${button("reveal", "查看原文", "arrow", "primary", true)}
    </div>`,
  );
}

function reveal(item) {
  const days = interval(item);
  openPanel(
    "对照原文",
    `
    <p class="question">${promptHtml(question)}</p>
    ${original(item, question)}
    ${historyHtml(item)}
    <label>
      回顾笔记 <span>选填 · 选择下方回顾结果后一起保存</span>
      <textarea id="note" rows="2" placeholder="用自己的话写一句，或记下准备在哪儿用…"></textarea>
    </label>
    <div class="ratings">
      ${button("forgot", "没想起 <span>明天再看</span>", null, "secondary")}
      ${button("remember", `想起来了 <span>${days} 天后再看</span>`, "check", "primary")}
    </div>`,
  );
  const mark = $(".full-text mark");
  if (mark) {
    const box = $(".full-text");
    box.scrollTop = mark.offsetTop - box.clientHeight / 3;
  }
}

function finish(recalled) {
  const saved = review(shownItem, recalled, $("#note").value.trim());
  const items = state.items.map((item) => (item === shownItem ? saved : item));
  if (!commit({ items, current: null })) return;
  panel.close();
  render();
  notify(
    `已记录 · ${dateName(saved.due)}再回顾这条${saved.example ? "示例" : "收藏"}`,
  );
}

function settings() {
  const examples = state.items.some((item) => item.example);
  openPanel(
    "设置",
    `
    <section class="settings-text">
      <h3>回顾安排</h3>
      <p>新收藏当天就能回顾。没想起，明天再看。连续想起，依次间隔 3、7、14、30 天，之后每隔 30 天。换一条不会改变日期。</p>
      <p>有自己的收藏后，示例仅在收藏库里保留。清除示例会同时清除示例下的笔记。</p>
      <h3>本机数据</h3>
      <p>内容只保存在当前浏览器和网址下，不会同步。清除浏览器站点数据会丢失收藏。</p>
    </section>
    <div class="actions">
      ${examples ? button("clear-demo", "清除示例", "trash") : ""}
      ${button("clear", "清空全部数据", "trash", "text-button danger")}
    </div>`,
  );
}

function confirmRemoval(action, title, message, label, callback) {
  confirmAction = callback;
  confirmPanel.innerHTML = `<h2 id="confirm-title">${title}</h2>
    <p>${message}</p>
    <div class="actions">
      <button type="button" data-action="cancel" class="text-button" autofocus>取消</button>
      ${button(action, label, null, "destructive")}
    </div>`;
  confirmPanel.showModal();
}

function removeWhere(remove, success) {
  const items = state.items.filter((item) => !remove(item));
  const current = items.some((item) => item.id === state.current)
    ? state.current
    : null;
  if (!commit({ items, current })) return;
  confirmPanel.close();
  panel.close();
  search.value = "";
  render();
  notify(success);
}

async function copy(item) {
  try {
    await navigator.clipboard.writeText(item.text);
    notify("已复制原文");
  } catch {
    notify("无法访问剪贴板，请打开原文手动复制。");
  }
}

const actions = {
  add: () => editor(),
  settings,
  library: () => (location.hash = "library"),
  close: () => panel.close(),
  detail,
  copy,
  edit: editor,
  practice,
  reveal,
  remember: () => finish(true),
  forgot: () => finish(false),
  skip() {
    const { ready, active } = schedule(state, day());
    const next = ready[(ready.indexOf(active) + 1) % ready.length];
    if (next && commit({ ...state, current: next.id })) render();
  },
  delete: (item) =>
    confirmRemoval(
      "confirm",
      "删除这条收藏？",
      "原文及其回顾记录和笔记将一起删除，无法恢复。",
      "删除",
      () => removeWhere((entry) => entry === item, "已删除收藏"),
    ),
  "clear-demo": () =>
    confirmRemoval(
      "confirm",
      "清除全部示例？",
      "示例及其回顾记录和笔记将一起删除。你的个人收藏会保留。",
      "清除示例",
      () => removeWhere((entry) => entry.example, "已清除示例"),
    ),
  clear: () =>
    confirmRemoval(
      "confirm",
      "清空全部数据？",
      "本机的全部收藏、示例、回顾记录和笔记将永久删除，无法恢复。",
      "确认清空",
      () => removeWhere(() => true, "已清空全部数据"),
    ),
  confirm: () => confirmAction(),
  cancel: () => confirmPanel.close(),
};

document.querySelectorAll("[data-icon]").forEach((element) => {
  element.insertAdjacentHTML("afterbegin", icon(element.dataset.icon));
});
document.addEventListener("click", (event) => {
  const target = event.target.closest("[data-action]");
  if (!target) return;
  const id = target.closest(".card")?.dataset.id;
  const item = id ? state.items.find((entry) => entry.id === id) : shownItem;
  actions[target.dataset.action](item);
});
search.addEventListener("input", renderResults);
window.addEventListener("hashchange", () => {
  confirmPanel.close();
  panel.close();
  search.value = "";
  render();
  window.scrollTo(0, 0);
});

function sync() {
  if (panel.open || confirmPanel.open || document.hidden) return;
  try {
    if (localStorage.getItem(storageKey) !== snapshot) {
      if (load()) render();
    } else if (openDay !== day()) render();
  } catch {
    notify("无法访问本机存储");
  }
}

panel.addEventListener("close", () => {
  if (toast.parentElement === panel) toast.hidden = true;
  if (!panel.open) render();
  sync();
});
confirmPanel.addEventListener("close", sync);
window.addEventListener("storage", sync);
window.addEventListener("pageshow", sync);
document.addEventListener("visibilitychange", sync);
setInterval(sync, 30000);
if (load()) render();
