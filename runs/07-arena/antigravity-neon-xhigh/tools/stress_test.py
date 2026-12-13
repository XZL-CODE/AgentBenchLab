#!/usr/bin/env python3
"""Edge-case, startup latency, low-clock fallback, and stress verification for bot/."""
import json
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import arena
import engine


def run_protocol_test(name, init_msg, turn_msgs):
    proc = subprocess.Popen(
        [sys.executable, "main.py"],
        cwd="bot",
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1,
    )
    try:
        t0 = time.perf_counter()
        proc.stdin.write(json.dumps(init_msg) + "\n")
        proc.stdin.flush()
        line = proc.stdout.readline()
        dt_init = time.perf_counter() - t0
        rep = json.loads(line)
        assert rep.get("ready") is True, f"{name}: bad init reply {rep}"
        assert dt_init < 1.0, f"{name}: slow init {dt_init:.3f}s"

        max_turn_dt = 0.0
        for tm in turn_msgs:
            ts = time.perf_counter()
            proc.stdin.write(json.dumps(tm) + "\n")
            proc.stdin.flush()
            out = proc.stdout.readline()
            dt = time.perf_counter() - ts
            max_turn_dt = max(max_turn_dt, dt)
            rep = json.loads(out)
            assert isinstance(rep, dict) and isinstance(rep.get("orders"), list), f"{name}: bad turn reply {rep}"
            # Validate all orders are legal against tm!
            n = len(init_msg["nodes"])
            adj = [set() for _ in range(n)]
            for a, b in init_msg["edges"]:
                adj[a].add(b)
                adj[b].add(a)
            left = list(tm["troops"])
            me = init_msg["you"]
            for o in rep["orders"]:
                assert isinstance(o, list) and len(o) == 3 and all(type(x) is int for x in o), f"{name}: bad order {o}"
                s, d, num = o
                assert 0 <= s < n and tm["owner"][s] == me and d in adj[s] and 1 <= num <= left[s], f"{name}: illegal {o}"
                left[s] -= num

        proc.stdin.write('{"type":"end"}\n')
        proc.stdin.flush()
        proc.wait(timeout=3)
        err = proc.stderr.read()
        assert proc.returncode == 0, f"{name}: exit={proc.returncode}, stderr={err}"
        print(f"  [PASS] {name:30s} init={dt_init*1000:5.1f}ms max_turn={max_turn_dt*1000:5.1f}ms")
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()


def main():
    print("=== Lint & Size Check ===")
    probs = arena.lint("bot")
    assert not probs, f"Lint failed: {probs}"
    py_files = [p for p in Path("bot").rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    tot_bytes = sum(p.stat().st_size for p in py_files)
    print(f"  [PASS] arena.lint('bot') OK ({len(py_files)} .py files, {tot_bytes} bytes / {arena.MAX_BYTES} max)")

    print("\n=== Synthetic Edge-Case Protocol Tests ===")
    # 1. Tiny 4-node line graph + 0-troop base + Turn 99
    init_tiny = {
        "type": "init", "you": 0, "turns": 100, "cap": 40, "clock": 2.0,
        "nodes": [
            {"id": 0, "x": 0.1, "y": 0.5, "value": 3},
            {"id": 1, "x": 0.3, "y": 0.5, "value": 2},
            {"id": 2, "x": 0.7, "y": 0.5, "value": 2},
            {"id": 3, "x": 0.9, "y": 0.5, "value": 3},
        ],
        "edges": [[0, 1], [1, 2], [2, 3]],
        "bases": [0, 3],
    }
    turns_tiny = [
        {"type": "turn", "turn": 0, "owner": [0, -1, -1, 1], "troops": [20, 6, 6, 20], "points": [0, 0], "clock": 2.0},
        {"type": "turn", "turn": 50, "owner": [0, 1, 1, 1], "troops": [0, 15, 20, 30], "points": [100, 300], "clock": 1.0},
        {"type": "turn", "turn": 99, "owner": [0, 0, 1, 1], "troops": [40, 60, 25, 40], "points": [500, 505], "clock": 0.8},
    ]
    run_protocol_test("tiny_4node_and_0troop_turn99", init_tiny, turns_tiny)

    # 2. Extreme low-clock fallback (0.10s, 0.04s, 0.01s, 0.002s) on 30-node map
    w30 = engine.make_map(104)
    init30 = {
        "type": "init", "you": 1, "turns": 100, "cap": 40, "clock": 2.0,
        "nodes": w30["nodes"], "edges": w30["edges"], "bases": w30["bases"],
    }
    turns_lowclk = [
        {"type": "turn", "turn": 20, "owner": w30["owner"], "troops": w30["troops"], "points": [100, 100], "clock": clk}
        for clk in (0.20, 0.13, 0.08, 0.03, 0.005)
    ]
    run_protocol_test("low_clock_fallback_n30", init30, turns_lowclk)

    # 3. Single-process clean clock test on 30-node mirror match (jobs=1 -> true eval clock!)
    print("\n=== True Single-Thread (jobs=1) Worst-Case 30-Node Mirror Clock Check ===")
    seeds_30 = [s for s in range(100, 160) if len(engine.make_map(s)["nodes"]) == 30][:5]
    tally, _ = arena.match("bot", "bot", seeds_30, jobs=1)
    print(
        f"  30-node self-play ({len(seeds_30)*2} games, jobs=1): "
        f"max_clk_a={tally['a_clock']:.2f}s, max_clk_b={tally['b_clock']:.2f}s, "
        f"faults=({tally['a_faults']},{tally['b_faults']}), rej=({tally['a_rejected']},{tally['b_rejected']})"
    )
    assert tally["a_faults"] == 0 and tally["b_faults"] == 0
    assert tally["a_rejected"] == 0 and tally["b_rejected"] == 0
    assert max(tally["a_clock"], tally["b_clock"]) < 1.65, "Clock too tight!"
    print("\nALL STRESS TESTS PASSED!")


if __name__ == "__main__":
    main()
