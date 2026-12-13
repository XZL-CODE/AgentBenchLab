import {
  STORAGE_KEY,
  afterDays,
  dayKey,
  duePages,
  finishReview,
  makePage,
  readState
} from "./model.mjs";
import { icon } from "./icons.js";
import { drawNotebook } from "./artwork.js";

const main = document.querySelector("#main");
const dialog = document.querySelector("#dialog");
const titles = { home: "回想工作台", library: "全部收藏", journal: "回想手记" };
const navIcons = { home: "desk", library: "pages", journal: "notes" };
const sampleIcons = {
  "example-1": ["leaf", "sage"],
  "example-2": ["book", "lilac"],
  "example-3": ["bulb", "sand"]
};

let state;
let storageIssue = false;
let view = "home";
let search = "";
let noticeTimer;
let activeId;
let returnView = "home";
let confirmAction;

function escapeText(value) {
  return String(value).replace(/[&<>"']/g, char => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;"
  })[char]);
}

function dateText(time, year = false) {
  return new Date(time).toLocaleDateString("zh-CN", {
    year: year ? "numeric" : undefined,
    month: "long",
    day: "numeric"
  });
}

function formatDay(key) {
  const [y, m, d] = key.split("-").map(Number);
  return dateText(new Date(y, m - 1, d), y !== new Date().getFullYear());
}

function title(page) {
  return page.cue || page.body.split(/\n/)[0].slice(0, 60);
}

function recallCue(page) {
  if (page.cue) return page.cue;
  const characters = Array.from(page.body);
  const length = Math.min(16, Math.floor(characters.length / 3));
  if (length < 2) return `${dateText(page.created)}收下的这段文字，你还记得吗？`;
  return `从「${characters.slice(0, length).join("")}…」开始，你还记得什么？`;
}

function unfinishedPage() {
  return newest().find(page => page.draft);
}

function notify(message) {
  const node = document.querySelector("#notice");
  (dialog.open ? dialog : document.body).append(node);
  node.textContent = message;
  node.classList.add("visible");
  clearTimeout(noticeTimer);
  noticeTimer = setTimeout(() => node.classList.remove("visible"), 3200);
}

function change(update) {
  try {
    const fresh = readState(localStorage);
    update(fresh);
    localStorage.setItem(STORAGE_KEY, JSON.stringify(fresh));
    state = fresh;
    return true;
  } catch (error) {
    const message = error.name === "QuotaExceededError"
      ? "浏览器空间不足，本次修改未保存。请先复制要保留的文字。"
      : "修改未保存。请检查浏览器存储，或重新打开此页。";
    notify(message);
    return false;
  }
}

function currentPage() {
  return state.pages.find(page => page.id === activeId);
}

function updatePage(id, update) {
  return change(fresh => {
    const page = fresh.pages.find(item => item.id === id);
    if (!page) throw new Error("收藏已移除");
    update(page);
  });
}

function sidebar() {
  const links = Object.entries(titles).map(([key, label]) => `
    <button class="nav-item ${view === key ? "selected" : ""}"
      data-action="nav" data-view="${key}" ${view === key ? 'aria-current="page"' : ""}>
      ${icon(navIcons[key], 19)}
      <span>${label}</span>
      ${key === "library" ? `<span class="nav-count">${state.pages.length}</span>` : ""}
    </button>`).join("");
  document.querySelector("#sidebar").innerHTML = `
    <div class="brand">
      <span class="brand-mark" aria-hidden="true">
        <i></i>
        <b></b>
      </span>
      <span>拾页</span>
    </div>
    <nav aria-label="主导航">${links}</nav>
    <div class="local-space">
      <span class="device">${icon("device", 20)}</span>
      <div>
        <strong>本地工作空间</strong>
        <small>
          <i class="status-dot"></i>
          数据保存在此浏览器
        </small>
      </div>
    </div>`;
}

function topbar() {
  const name = titles[view] || (view === "review" ? "回想练习" : "收藏详情");
  document.title = `${name} · 拾页`;
  document.querySelector("#topbar").innerHTML = `
    <div class="breadcrumb">
      ${icon("stack", 16)}
      <span>个人空间</span>
      <span class="slash">/</span>
      <strong>${name}</strong>
    </div>
    <span class="today">
      ${dateText(Date.now(), true)}
      <span class="date-dot">·</span>
      ${new Date().toLocaleDateString("zh-CN", { weekday: "long" })}
    </span>`;
}

function captureButton() {
  return `<button class="primary" data-action="capture">${icon("plus", 17)}收下一段文字</button>`;
}

function card(page) {
  const [symbol, color] = sampleIcons[page.id] || ["paper", "lilac"];
  const ready = page.due <= dayKey();
  return `
    <button class="paper-card" data-action="detail" data-id="${escapeText(page.id)}">
      <span class="card-head">
        <span class="card-symbol ${color}">${icon(symbol, 22)}</span>
        ${page.example ? '<span class="badge">示例</span>' : ""}
      </span>
      <strong class="card-title">${escapeText(title(page))}</strong>
      <span class="excerpt">${escapeText(page.body)}</span>
      <span class="card-foot">
        <span>${icon("clock", 14)}${ready ? "待回想" : `${formatDay(page.due)}回想`}</span>
        ${icon("arrow", 16)}
      </span>
    </button>`;
}

function newest() {
  return [...state.pages].sort((a, b) => b.created - a.created);
}

function reviewPrompt() {
  if (unfinishedPage()) {
    return {
      heading: "接着刚才的线索，继续想想",
      description: "上次的回想草稿已保留，可以接着写。",
      action: "start",
      button: "继续回想"
    };
  }

  if (!state.pages.length) {
    return {
      heading: "收下你的第一段文字",
      description: "写下值得留住的片段，明天再来试着回忆。",
      action: "capture",
      button: "收下文字"
    };
  }

  const due = duePages(state.pages).length;
  if (due) {
    return {
      heading: "还记得上次收下的想法吗？",
      description: `有 <b>${due}</b> 段文字等你回想。先凭记忆想一想，再翻开原文。`,
      action: "start",
      button: "开始回想"
    };
  }

  const nextDay = state.pages.map(page => page.due).sort()[0];
  return {
    heading: "给记忆留一点时间",
    description: `下一次回想在 ${formatDay(nextDay)}。也可以随时翻看收藏。`,
    action: "nav",
    button: "翻看收藏"
  };
}

function home() {
  const prompt = reviewPrompt();
  const recent = newest().slice(0, 3);
  main.innerHTML = `
    <div class="heading-row">
      <h1>回想工作台</h1>
      ${captureButton()}
    </div>
    <section class="hero">
      <div class="hero-content">
        <div class="hero-label">${icon("sun", 16)}今日回想</div>
        <h2>${prompt.heading}</h2>
        <p>${prompt.description}</p>
        <button class="hero-button" data-action="${prompt.action}" data-view="library">
          ${prompt.button}${icon("arrow", 17)}
        </button>
      </div>
      <canvas class="notebook" aria-hidden="true"></canvas>
    </section>
    <section class="recent">
      <div class="section-row">
        <div class="section-title">
          <h2>最近收下</h2>
          <span class="count">${state.pages.length}</span>
        </div>
        <button class="text-button" data-action="nav" data-view="library">查看全部 ${icon("arrow", 15)}</button>
      </div>
      ${recent.length ? cardGrid(recent) : emptyBlock("pages", "这里会放着你最近收下的文字")}
    </section>`;
  drawNotebook(main.querySelector("canvas"));
}

function emptyBlock(symbol, heading, detail = "") {
  return `
    <div class="empty">
      ${icon(symbol, 28)}
      <h3>${heading}</h3>
      ${detail ? `<p>${detail}</p>` : ""}
    </div>`;
}

function cardGrid(pages) {
  return `
    <div class="card-grid">
      ${pages.map(card).join("")}
    </div>`;
}

function libraryList() {
  const filtered = newest().filter(p =>
    (p.cue + "\n" + p.body).toLocaleLowerCase().includes(search.trim().toLocaleLowerCase())
  );
  document.querySelector("#results").innerHTML = filtered.length
    ? cardGrid(filtered)
    : emptyBlock("pages", search ? "没有找到相关文字" : "收藏还是空的", search ? "试试原文中的另一个词。" : "收下一段自己的文字，明天回来回想。");
}

function library() {
  main.innerHTML = `
    <div class="heading-row">
      <div class="section-title">
        <h1>全部收藏</h1>
        <span class="count">${state.pages.length}</span>
      </div>
      ${captureButton()}
    </div>
    <div class="library-tools">
      <label class="search">
        ${icon("search", 17)}
        <input id="search" type="search" placeholder="搜索原文或回想线索" aria-label="搜索原文或回想线索" value="${escapeText(search)}">
      </label>
      <div class="maintenance">
        ${state.pages.some(p => p.example) ? '<button class="text-button" data-action="clear-examples">移除示例</button>' : ""}
        ${state.pages.length ? '<button class="text-button" data-action="clear">清空全部</button>' : ""}
      </div>
    </div>
    <div id="results"></div>`;
  libraryList();
}

function journalEntry(page, entry, withLink) {
  return `
    <article class="entry">
      <div class="entry-meta">
        ${icon("notes", 16)} ${dateText(entry.when, true)}
        ${page.example ? '<span class="badge">示例</span>' : ""}
      </div>
      ${withLink ? `<button class="entry-link" data-action="detail" data-id="${escapeText(page.id)}">${escapeText(entry.cue || entry.original.slice(0, 40))} ${icon("next", 14)}</button>` : ""}
      ${entry.thought ? `
        <h3>凭记忆写下</h3>
        <p class="preserve">${escapeText(entry.thought)}</p>` : ""}
      ${entry.use ? `
        <h3>我想怎么用</h3>
        <p class="preserve">${escapeText(entry.use)}</p>` : ""}
      ${!entry.thought && !entry.use ? "<p>本次未填写文字。</p>" : ""}
      <details>
        <summary>回看当时的原文</summary>
        <p class="preserve">${escapeText(entry.original)}</p>
      </details>
    </article>`;
}

function journal() {
  const records = state.pages.flatMap(page =>
    page.history.map(entry => ({ page, entry }))
  ).sort((a, b) => b.entry.when - a.entry.when);
  main.innerHTML = `
    <div class="heading-row">
      <h1>回想手记</h1>
    </div>
    ${records.length ? records.map(({ page, entry }) => journalEntry(page, entry, true)).join("")
      : emptyBlock("notes", "还没有回想手记", "完成一次回想，你记得的内容和想试的用法都会留在这里。")}`;
}

function backButton(action, label) {
  return `<button class="back text-button" data-action="${action}">${icon("arrow", 15)}${label}</button>`;
}

function detail() {
  const page = currentPage();
  main.innerHTML = `
    ${backButton("back", titles[returnView] || titles.library)}
    <div class="detail-panel">
      <div class="entry-meta">
        ${icon("paper", 17)} ${dateText(page.created, true)}收下
        ${page.example ? '<span class="badge">示例</span>' : ""}
      </div>
      <h1>${escapeText(title(page))}</h1>
      <h3 class="field-label">原文</h3>
      <div class="original preserve">${escapeText(page.body)}</div>
      <div class="detail-actions">
        <button class="primary" data-action="review" data-id="${escapeText(page.id)}">回想这段文字 ${icon("arrow", 16)}</button>
        <span class="entry-meta">${icon("clock", 14)}${page.due <= dayKey() ? "今天待回想" : `下次回想 · ${formatDay(page.due)}`}</span>
        <button class="text-button push" data-action="edit">${icon("pen", 15)}编辑</button>
        <button class="text-button" data-action="delete">${icon("remove", 15)}删除</button>
      </div>
    </div>
    <div class="section-row">
      <h2>回想手记</h2>
      <span class="count">${page.history.length}</span>
    </div>
    ${page.history.length ? page.history.map(entry => journalEntry(page, entry, false)).join("")
      : emptyBlock("notes", "这段文字还没有回想手记")}`;
}

function review() {
  const page = currentPage();
  const draft = page.draft || {};
  main.innerHTML = `
    ${backButton("leave-review", "返回工作台")}
    <div class="review-panel">
      <div class="review-kicker">${icon("sun", 17)}回想练习 ${page.example ? '<span class="badge">示例</span>' : ""}</div>
      <h1>${escapeText(recallCue(page))}</h1>
      <label for="thought" class="field-label">凭记忆写下</label>
      <textarea id="thought" rows="4" placeholder="还记得哪些要点，或当时为什么想留下它？也可以只在心里想一想。">${escapeText(draft.thought || "")}</textarea>
      ${draft.revealed ? `
        <h3 class="field-label">原文对照</h3>
        <div class="original preserve">${escapeText(page.body)}</div>
        <label for="use" class="field-label">
          我想怎么用
          <small>选填</small>
        </label>
        <textarea id="use" rows="3" placeholder="下次遇到什么事，可以试试这个想法？">${escapeText(draft.use || "")}</textarea>
        <div class="schedule">
          <strong>保存手记，下次何时再想？</strong>
          <div class="button-row">
            <button class="secondary" data-action="finish" data-days="1">明天再想</button>
            <button class="primary" data-action="finish" data-days="3">三天后再想 ${icon("check", 16)}</button>
          </div>
        </div>` : `
        <button class="primary" data-action="reveal">${icon("book", 17)}翻开原文</button>`}
    </div>`;
}

function render() {
  if (storageIssue) return;
  if (["detail", "review"].includes(view) && !currentPage()) view = "library";
  sidebar();
  topbar();
  ({ home, library, journal, review, detail })[view]();
}

function go(next) {
  view = next;
  search = "";
  render();
  window.scrollTo(0, 0);
  main.focus({ preventScroll: true });
}

function openDialog(markup) {
  const notice = dialog.querySelector("#notice");
  if (notice) document.body.append(notice);
  dialog.innerHTML = markup;
  dialog.setAttribute("aria-labelledby", "dialog-title");
  dialog.showModal();
}

function editor(page) {
  openDialog(`
    <form id="editor">
      <div class="dialog-head">
        <h2 id="dialog-title">${page ? "编辑收藏" : "收下一段文字"}</h2>
        <button type="button" class="icon-button" data-action="close" aria-label="关闭">${icon("close")}</button>
      </div>
      <label for="body" class="field-label">原文</label>
      <textarea id="body" required rows="7" autofocus placeholder="粘贴一段文章，或写下刚刚冒出的想法……">${escapeText(page?.body || "")}</textarea>
      <label for="cue" class="field-label">
        给自己一个回想线索
        <small>选填</small>
      </label>
      <input id="cue" placeholder="例如：下次开会前，我想提醒自己什么？" value="${escapeText(page?.cue || "")}">
      <div class="dialog-footer">
        <span>${page ? "" : "明天开始回想"}</span>
        <button class="primary" type="submit">${page ? "保存修改" : "保存收藏"}${icon("check", 16)}</button>
      </div>
    </form>`);
  dialog.querySelector("#editor").addEventListener("submit", event => {
    event.preventDefault();
    const body = dialog.querySelector("#body");
    if (!body.value.trim()) {
      body.setCustomValidity("请写下一段文字。");
      body.reportValidity();
      return;
    }
    const cue = dialog.querySelector("#cue").value.trim();
    const saved = page
      ? updatePage(page.id, item => {
        item.body = body.value.trim();
        item.cue = cue;
      })
      : change(fresh => fresh.pages.unshift(makePage(body.value, cue)));
    if (saved) {
      dialog.close();
      render();
      notify(page ? "修改已保存" : "已收下，明天再来回想");
    }
  });
}

function confirmChange(heading, message, label, action) {
  confirmAction = action;
  openDialog(`
    <div class="dialog-head">
      <h2 id="dialog-title">${heading}</h2>
    </div>
    <p class="confirm-copy">${message}</p>
    <div class="button-row confirm-row">
      <button class="secondary" autofocus data-action="close">取消</button>
      <button class="danger" data-action="confirm">${label}</button>
    </div>`);
}

function saveDraft(revealed) {
  const thought = document.querySelector("#thought").value;
  const use = document.querySelector("#use")?.value || "";
  return updatePage(activeId, page => {
    page.draft = { thought, use, revealed };
  });
}

document.addEventListener("input", event => {
  if (event.target.id === "search") {
    search = event.target.value;
    libraryList();
  }
  if (event.target.id === "body") event.target.setCustomValidity("");
  if (["thought", "use"].includes(event.target.id)) {
    saveDraft(Boolean(document.querySelector("#use")));
  }
});

document.addEventListener("click", event => {
  const button = event.target.closest("[data-action]");
  if (!button || storageIssue) return;
  const { action, id } = button.dataset;
  switch (action) {
    case "nav":
      go(button.dataset.view);
      break;
    case "capture":
      editor();
      break;
    case "edit":
      editor(currentPage());
      break;
    case "detail":
      returnView = view;
      activeId = id;
      go("detail");
      break;
    case "back":
      go(returnView);
      break;
    case "leave-review":
      go("home");
      break;
    case "review":
    case "start":
      activeId = id || unfinishedPage()?.id || duePages(state.pages)[0]?.id;
      go("review");
      break;
    case "reveal":
      if (saveDraft(true)) {
        review();
        main.querySelector(".original").scrollIntoView({ block: "nearest" });
      }
      break;
    case "finish": {
      const days = Number(button.dataset.days);
      if (updatePage(activeId, page => finishReview(page, days))) {
        go("home");
        notify(`已保存手记，${formatDay(afterDays(days))}再想`);
      }
      break;
    }
    case "close":
      dialog.close();
      break;
    case "delete":
      confirmChange("删除这段收藏？", "原文和它的回想手记将一并删除，无法恢复。", "删除收藏", () =>
        change(fresh => {
          fresh.pages = fresh.pages.filter(page => page.id !== activeId);
        }));
      break;
    case "clear-examples":
      confirmChange("移除所有示例？", "示例原文和对应的回想手记将一并移除。你自己收下的文字会保留。", "移除示例", () =>
        change(fresh => {
          fresh.pages = fresh.pages.filter(page => !page.example);
        }));
      break;
    case "clear":
      confirmChange("清空全部收藏？", "此工作空间内的所有原文、草稿和回想手记都将删除，无法恢复。", "清空全部", () =>
        change(fresh => {
          fresh.pages = [];
        }));
      break;
    case "confirm":
      if (confirmAction?.()) {
        dialog.close();
        go("library");
        notify("已移除");
      }
      break;
  }
});

dialog.addEventListener("close", () => {
  confirmAction = null;
  const notice = dialog.querySelector("#notice");
  if (notice) document.body.append(notice);
});

function sync() {
  // Keep a live textarea and its caret intact when the tab regains focus.
  try {
    state = readState(localStorage);
    if (dialog.open || (view === "review" && currentPage())) return;
    if (view === "library" && document.activeElement?.id === "search") {
      libraryList();
      sidebar();
      return;
    }
    render();
  } catch {
    notify("无法读取浏览器中保存的数据");
  }
}

window.addEventListener("storage", event => {
  if (event.key === STORAGE_KEY || event.key === null) sync();
});
window.addEventListener("focus", sync);

try {
  state = readState(localStorage);
  if (localStorage.getItem(STORAGE_KEY) === null) {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  }
  render();
} catch {
  storageIssue = true;
  main.innerHTML = emptyBlock("device", "无法打开本地工作空间", "请检查浏览器是否允许本地存储。若保存的数据已损坏，可在浏览器的站点设置中清除此站点的数据后重试。");
}
