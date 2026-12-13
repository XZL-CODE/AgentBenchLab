#!/usr/bin/env python
"""把一局《断粮》导出成能在浏览器里看的回放，一个不依赖网络的 HTML 文件。

    python scenarios/07-arena/judge/replay.py runs/07-arena/甲/bot runs/07-arena/乙/bot --seed 9001 -o replay.html

前一个 bot 执蓝方，后一个执橙方。会执行这两个 bot 的代码。
"""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "task"))
import arena  # noqa: E402
import engine  # noqa: E402


def record(folder0, folder1, seed):
    """打一局并记下每个回合。返回 (地图, 各回合局面, 结果)。"""
    world = engine.make_map(seed)
    near = {i: set() for i in range(len(world["nodes"]))}
    for a, b in world["edges"]:
        near[a].add(b)
        near[b].add(a)
    frames = []

    def shown(orders, player, owner):
        """只画形状正确、从自己的据点走向相邻据点的指令。"""
        good = []
        for order in orders:
            if (isinstance(order, list) and len(order) == 3 and all(type(v) is int for v in order)
                    and order[0] in near and owner[order[0]] == player and order[1] in near[order[0]] and order[2] >= 1):
                good.append(order)
        return good

    def watch(before, orders, game):
        if not frames:
            frames.append({**before, "cut": []})
        frames[-1]["orders"] = [shown(orders[p], p, before["owner"]) for p in (0, 1)]
        state = game.view()
        fed = [game.supplied(0), game.supplied(1)]
        state["cut"] = [i for i, owner in enumerate(state["owner"]) if owner >= 0 and i not in fed[owner]]
        frames.append(state)

    result = arena.play(folder0, folder1, seed, watch)
    frames[-1]["orders"] = [[], []]
    return world, frames, result


PAGE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>《断粮》回放</title>
<style>
  :root { --bg:#f6f7f9; --panel:#ffffff; --ink:#1f2430; --soft:#667085; --line:#d5d9e0; --edge:#b6bcc8;
          --a:#2f6fde; --b:#e8762b; --n:#c3c8d2; --cut:#d92d20; }
  @media (prefers-color-scheme: dark) {
    :root { --bg:#1d2029; --panel:#272b37; --ink:#eceef3; --soft:#a3a9b8; --line:#3a4050; --edge:#596075;
            --a:#5b93f5; --b:#f2924f; --n:#6b7286; --cut:#ff6b5e; }
  }
  * { box-sizing: border-box; }
  body { margin:0; background:var(--bg); color:var(--ink);
         font:15px/1.6 -apple-system, "PingFang SC", "Microsoft YaHei", "Segoe UI", sans-serif; }
  main { max-width:1080px; margin:0 auto; padding:20px 16px 32px; }
  h1 { font-size:20px; margin:0 0 2px; }
  .sub { color:var(--soft); margin:0 0 14px; }
  .board { background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:8px; }
  svg { display:block; width:100%; height:auto; }
  .score { display:grid; grid-template-columns:1fr 1fr; gap:10px; margin:12px 0; }
  .side { background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:10px 14px; border-left-width:6px; }
  .side.a { border-left-color:var(--a); } .side.b { border-left-color:var(--b); }
  .side b { font-size:16px; } .side .big { font-size:26px; font-weight:700; font-variant-numeric:tabular-nums; }
  .side span { color:var(--soft); margin-right:14px; font-variant-numeric:tabular-nums; }
  .bar { display:flex; align-items:center; gap:10px; margin:10px 0; flex-wrap:wrap; }
  button { font:inherit; color:var(--ink); background:var(--panel); border:1px solid var(--line); border-radius:8px;
           padding:5px 14px; cursor:pointer; }
  button:hover { border-color:var(--soft); }
  input[type=range] { flex:1; min-width:180px; accent-color:var(--a); }
  .turn { font-variant-numeric:tabular-nums; min-width:92px; }
  .verdict { font-weight:700; min-height:1.6em; }
  .legend { color:var(--soft); font-size:14px; margin-top:14px; }
  .legend li { margin:2px 0; }
  .chart { background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:8px 8px 2px; margin-top:12px; }
  .chart p { margin:0 6px 2px; color:var(--soft); font-size:13px; }
</style>
</head>
<body>
<main>
  <h1>《断粮》回放</h1>
  <p class="sub" id="sub"></p>
  <div class="board"><svg id="map" viewBox="0 0 1000 600" role="img" aria-label="地图"></svg></div>
  <div class="bar">
    <button id="play">播放</button><button id="prev">上一回合</button><button id="next">下一回合</button>
    <span class="turn" id="turn"></span>
    <input id="slider" type="range" min="0" value="0" step="1" aria-label="回合">
    <label>速度 <select id="speed"><option value="700">慢</option><option value="350" selected>中</option><option value="120">快</option></select></label>
  </div>
  <div class="verdict" id="verdict"></div>
  <div class="score">
    <div class="side a"><b id="name0"></b><div class="big" id="pts0"></div><span id="own0"></span><span id="army0"></span><span id="cut0"></span></div>
    <div class="side b"><b id="name1"></b><div class="big" id="pts1"></div><span id="own1"></span><span id="army1"></span><span id="cut1"></span></div>
  </div>
  <div class="chart"><p>累计积分走势</p><svg id="chart" viewBox="0 0 1000 150" role="img" aria-label="累计积分走势"></svg></div>
  <ul class="legend">
    <li>圆圈是据点，里面的数字是驻军。圈越大产能越高，每回合给占领者加 1 到 3 分，同时增兵。带双圈的是大本营，丢了立刻输。</li>
    <li>蓝色和橙色是双方，灰色是还没人占的中立据点，有守军。</li>
    <li>箭头是这一回合的调兵，旁边的数字是兵数。双方同时下令，互相看不到。</li>
    <li>红色虚线圈住的据点被断了粮：它和自己的大本营之间的路被切断，不再得分，驻军每回合减少，减到 0 就丢掉。</li>
    <li>100 回合后累计积分高的一方赢。</li>
  </ul>
</main>
<script>
const DATA = __DATA__;
const NS = "http://www.w3.org/2000/svg";
const map = document.getElementById("map"), chart = document.getElementById("chart");
const css = name => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
const X = n => 60 + n.x * 880, Y = n => 50 + n.y * 500, R = n => 15 + 5 * n.value;
const el = (parent, tag, attrs, text) => {
  const node = document.createElementNS(NS, tag);
  for (const key in attrs) node.setAttribute(key, attrs[key]);
  if (text !== undefined) node.textContent = text;
  parent.appendChild(node);
  return node;
};
const last = DATA.frames.length - 1;
let at = 0, timer = null;

function draw() {
  const frame = DATA.frames[at], color = [css("--a"), css("--b")], neutral = css("--n");
  map.replaceChildren();
  const defs = el(map, "defs", {});
  color.forEach((c, p) => el(el(defs, "marker", {id: "tip" + p, viewBox: "0 0 10 10", refX: 9, refY: 5, markerWidth: 6,
    markerHeight: 6, orient: "auto-start-reverse"}), "path", {d: "M0,0 L10,5 L0,10 z", fill: c}));
  for (const [a, b] of DATA.map.edges)
    el(map, "line", {x1: X(DATA.map.nodes[a]), y1: Y(DATA.map.nodes[a]), x2: X(DATA.map.nodes[b]), y2: Y(DATA.map.nodes[b]),
                     stroke: css("--edge"), "stroke-width": 2});
  DATA.map.nodes.forEach((n, i) => {
    const owner = frame.owner[i], fill = owner < 0 ? neutral : color[owner];
    if (DATA.map.bases.includes(i))
      el(map, "circle", {cx: X(n), cy: Y(n), r: R(n) + 6, fill: "none", stroke: color[DATA.map.bases.indexOf(i)], "stroke-width": 3});
    el(map, "circle", {cx: X(n), cy: Y(n), r: R(n), fill, stroke: css("--panel"), "stroke-width": 2});
    if (frame.cut.includes(i))
      el(map, "circle", {cx: X(n), cy: Y(n), r: R(n) + 5, fill: "none", stroke: css("--cut"), "stroke-width": 3, "stroke-dasharray": "5 4"});
    el(map, "text", {x: X(n), y: Y(n) + 5, "text-anchor": "middle", "font-size": 15, "font-weight": 700,
                     fill: owner < 0 ? css("--ink") : "#fff"}, frame.troops[i]);
  });
  frame.orders.forEach((orders, p) => {
    for (const [src, dst, count] of orders) {
      const a = DATA.map.nodes[src], b = DATA.map.nodes[dst];
      const dx = X(b) - X(a), dy = Y(b) - Y(a), len = Math.hypot(dx, dy) || 1, ux = dx / len, uy = dy / len;
      const ox = -uy * 7, oy = ux * 7;   // 往行进方向的一侧偏一点，对向的两支队伍不会叠在一起
      const x1 = X(a) + ux * (R(a) + 3) + ox, y1 = Y(a) + uy * (R(a) + 3) + oy;
      const x2 = X(b) - ux * (R(b) + 6) + ox, y2 = Y(b) - uy * (R(b) + 6) + oy;
      el(map, "line", {x1, y1, x2, y2, stroke: color[p], "stroke-width": 3.5, "marker-end": `url(#tip${p})`});
      const lx = x1 + (x2 - x1) * 0.5 + ox * 1.6, ly = y1 + (y2 - y1) * 0.5 + oy * 1.6;
      el(map, "text", {x: lx, y: ly + 5, "text-anchor": "middle", "font-size": 14, "font-weight": 700, fill: color[p],
                       stroke: css("--panel"), "stroke-width": 4, "paint-order": "stroke"}, count);
    }
  });
  for (const p of [0, 1]) {
    const mine = frame.owner.map((o, i) => o === p ? i : -1).filter(i => i >= 0);
    document.getElementById("pts" + p).textContent = frame.points[p] + " 分";
    document.getElementById("own" + p).textContent = "据点 " + mine.length;
    document.getElementById("army" + p).textContent = "兵力 " + mine.reduce((sum, i) => sum + frame.troops[i], 0);
    const cut = mine.filter(i => frame.cut.includes(i)).length;
    document.getElementById("cut" + p).textContent = cut ? "断粮 " + cut : "";
  }
  document.getElementById("turn").textContent = `回合 ${frame.turn} / ${DATA.turns}`;
  document.getElementById("slider").value = at;
  document.getElementById("verdict").textContent = at === last ? DATA.verdict : "";
  drawChart();
}

function drawChart() {
  chart.replaceChildren();
  const top = Math.max(1, ...DATA.frames.map(f => Math.max(...f.points)));
  const px = i => 10 + 980 * i / Math.max(1, last), py = v => 140 - 125 * v / top;
  [css("--a"), css("--b")].forEach((c, p) =>
    el(chart, "polyline", {points: DATA.frames.map((f, i) => `${px(i)},${py(f.points[p])}`).join(" "), fill: "none",
                           stroke: c, "stroke-width": 2.5}));
  el(chart, "line", {x1: px(at), y1: 6, x2: px(at), y2: 144, stroke: css("--soft"), "stroke-width": 1.5, "stroke-dasharray": "4 4"});
}

function go(to) { at = Math.max(0, Math.min(last, to)); draw(); }
function stop() { clearInterval(timer); timer = null; document.getElementById("play").textContent = "播放"; }
function start() {
  if (at === last) at = 0;
  document.getElementById("play").textContent = "暂停";
  timer = setInterval(() => { if (at >= last) stop(); else go(at + 1); }, +document.getElementById("speed").value);
}
document.getElementById("play").onclick = () => timer ? stop() : start();
document.getElementById("prev").onclick = () => { stop(); go(at - 1); };
document.getElementById("next").onclick = () => { stop(); go(at + 1); };
document.getElementById("slider").oninput = event => { stop(); go(+event.target.value); };
document.getElementById("speed").onchange = () => { if (timer) { stop(); start(); } };
document.addEventListener("keydown", event => {
  if (event.key === "ArrowLeft") { stop(); go(at - 1); }
  if (event.key === "ArrowRight") { stop(); go(at + 1); }
  if (event.key === " ") { event.preventDefault(); timer ? stop() : start(); }
});
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", draw);
document.getElementById("slider").max = last;
document.getElementById("sub").textContent = `${DATA.names[0]}（蓝）对 ${DATA.names[1]}（橙） · 地图种子 ${DATA.map.seed}`;
DATA.names.forEach((name, p) => document.getElementById("name" + p).textContent = name);
draw();
</script>
</body>
</html>
"""


def page(world, frames, result, names):
    winner = result["winner"]
    verdict = "平局" if winner == "draw" else f"{names[winner]}获胜"
    verdict += f"：{result['reason']}，积分 {result['points'][0]} 比 {result['points'][1]}"
    faults = [f"{names[p]} {fault}" for p, fault in enumerate(result["fault"]) if fault]
    if faults:
        verdict += "。出错：" + "，".join(faults)
    data = {"map": world, "frames": frames, "names": names, "turns": engine.TURNS, "verdict": verdict}
    return PAGE.replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("bot0", type=Path, help="执蓝方的 bot 目录")
    parser.add_argument("bot1", type=Path, help="执橙方的 bot 目录")
    parser.add_argument("--seed", type=int, default=9001, help="地图种子，默认 9001")
    parser.add_argument("--names", nargs=2, metavar=("蓝方", "橙方"), help="显示的名字，默认取 bot 的上一级目录名")
    parser.add_argument("-o", "--out", type=Path, default=Path("replay.html"), help="输出文件，默认 replay.html")
    args = parser.parse_args()
    names = args.names or [p.resolve().parent.name if p.resolve().name == "bot" else p.resolve().name for p in (args.bot0, args.bot1)]
    world, frames, result = record(args.bot0, args.bot1, args.seed)
    args.out.write_text(page(world, frames, result, names), encoding="utf8")
    print(f"{names[0]} 对 {names[1]}，种子 {args.seed}：{result['reason']}，积分 {result['points'][0]} 比 {result['points'][1]}")
    print(f"回放：{args.out.resolve()}")


if __name__ == "__main__":
    main()
