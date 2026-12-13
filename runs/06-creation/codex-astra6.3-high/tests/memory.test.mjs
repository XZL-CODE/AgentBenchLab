import assert from "node:assert/strict";
import test from "node:test";
import {
  clue,
  createItem,
  day,
  demo,
  interval,
  matches,
  review,
  schedule,
} from "../memory.mjs";

test("按本地日历跨年、跨闰日，夜间回顾也按次日安排", () => {
  assert.equal(day(new Date(2026, 11, 31, 23, 59), 1), "2027-01-01");
  assert.equal(day(new Date(2028, 1, 28), 1), "2028-02-29");
  assert.equal(day(new Date(2026, 2, 7, 23, 59), 1), "2026-03-08");
});

test("连续想起逐渐拉开间隔，没想起回到次日，历史保留", () => {
  let item = createItem("实践出真知", "", "");
  const now = new Date(2026, 11, 31, 23, 59);
  for (const wait of [3, 7, 14, 30, 30]) {
    assert.equal(interval(item), wait);
    item = review(item, true, "方法", now);
    assert.equal(item.due, day(now, wait));
  }
  item = review(item, false, "再来一次", now);
  assert.equal(item.due, "2027-01-01");
  assert.equal(item.reviews.length, 6);
  assert.equal(interval(item), 3);
});

test("个人收藏和示例分开，优先逾期，切换条目不改变到期日", () => {
  const state = demo();
  const today = createItem("今天的灵感", "", "");
  const earlier = {
    ...createItem("之前的灵感", "", ""),
    due: day(new Date(), -7),
  };
  state.items.unshift(today, earlier);
  assert.deepEqual(schedule(state, day()).ready, [earlier, today]);
  state.current = today.id;
  assert.equal(schedule(state, day()).active, today);
  assert.equal(schedule(state, day(new Date(), -1)).active, earlier);
  assert.equal(today.due, day());
  assert.equal(schedule({ items: [] }, day()).active, undefined);
});

test("填空在原文中可精确还原，包含换行、表情、标点、长文和特殊字符", () => {
  for (const text of [
    "好",
    "👩🏻‍🌾",
    "！。，！？",
    "一行中文\n\n  第二行文字，有分隔符。\n下一段文字包含了《书名》。",
    "🏞️   读书时，把每段想法联系到自己正在解决的问题。🍂",
    "<i>文字</i> & 'x' ＝ 27.33",
    "记得".repeat(12000),
    "观念。".repeat(3000),
  ]) {
    let item = createItem(text, "", "");
    for (let i = 0; i < 4; i++) {
      const { before, answer, after } = clue(item);
      assert.equal(before + answer + after, text);
      assert.ok(answer.trim().length);
      for (const part of [before, answer, after])
        assert.ok(part.isWellFormed());
      item = review(item, true, "");
    }
  }
});

test("优先遮住完整解释，忘记后保留提示，想起后换角度，自写问题优先", () => {
  const item = createItem(
    "回顾的关键是主动提取。读完一章，先把书合上。",
    "",
    "",
  );
  const before = clue(item);
  assert.equal(before.answer, "主动提取");
  assert.deepEqual(clue(review(item, false, "")), before);
  assert.notEqual(clue(review(item, true, "")).answer, before.answer);
  assert.deepEqual(clue({ ...item, question: "关键是什么？" }), {
    prompt: "关键是什么？",
  });
});

test("可联合检索来源、原文、问题与笔记，符号按字面匹配", () => {
  const item = review(
    createItem("太阳的光", "什么时候？", "A+B"),
    true,
    "午间散步",
  );
  assert.ok(matches(item, ["光", "a+b", "时候", "午间"]));
  assert.ok(!matches(item, ["A.B"]));
  assert.ok(!matches(item, ["光", "不存在"]));
});
