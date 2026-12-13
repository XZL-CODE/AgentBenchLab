#!/usr/bin/env python3
"""Gauntlet & Round-Robin benchmark harness using arena.py's exact subprocess protocol."""
import argparse
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import arena


def run_gauntlet(target, opponents, seeds, jobs):
    print(f"=== Gauntlet: {target} ({len(seeds)} seeds x 2 sides = {len(seeds)*2} games/opp) ===")
    probs = arena.lint(target)
    if probs:
        print(f"  [LINT FAIL] {probs}")
    tot_w = tot_d = tot_l = 0
    max_clk = 0.0
    tot_faults = tot_rej = 0
    for opp in opponents:
        t0 = time.perf_counter()
        tally, games = arena.match(target, opp, seeds, jobs=jobs)
        dt = time.perf_counter() - t0
        n_g = tally["win"] + tally["draw"] + tally["loss"]
        wr = (tally["win"] + 0.5 * tally["draw"]) / max(n_g, 1) * 100.0
        # Collect sample losing seeds
        losses = []
        for g in games:
            side = g["a_side"]
            if g["winner"] != "draw" and g["winner"] != side:
                losses.append((g["seed"], side, g["reason"], g["points"][side] - g["points"][1 - side]))
        loss_str = ""
        if losses:
            losses.sort(key=lambda x: x[3])
            sample = [f"s{s}(p{sd}:{rs[:2]}:{dp:+d})" for s, sd, rs, dp in losses[:4]]
            loss_str = "  worst: " + ", ".join(sample)
        print(
            f"  vs {opp:22s}: {tally['win']:3d}W {tally['draw']:2d}D {tally['loss']:3d}L "
            f"({wr:5.1f}%) base+{tally['by_base']:2d}/-{tally['lost_base']:2d} "
            f"clk={tally['a_clock']:.2f}s flt={tally['a_faults']} rej={tally['a_rejected']} "
            f"[{dt:.1f}s]{loss_str}"
        )
        tot_w += tally["win"]
        tot_d += tally["draw"]
        tot_l += tally["loss"]
        max_clk = max(max_clk, tally["a_clock"])
        tot_faults += tally["a_faults"]
        tot_rej += tally["a_rejected"]
    n_all = tot_w + tot_d + tot_l
    wr_all = (tot_w + 0.5 * tot_d) / max(n_all, 1) * 100.0
    print(
        f"  TOTAL: {tot_w}W {tot_d}D {tot_l}L ({wr_all:.1f}%) "
        f"max_clk={max_clk:.2f}s faults={tot_faults} rej={tot_rej}"
    )


def run_rr(bots, seeds, jobs):
    print(f"=== Round Robin ({len(seeds)} seeds x 2 sides = {len(seeds)*2} games/pair) ===")
    scores = {b: [0, 0, 0] for b in bots}
    for i in range(len(bots)):
        for j in range(i + 1, len(bots)):
            a, b = bots[i], bots[j]
            tally, _ = arena.match(a, b, seeds, jobs=jobs)
            scores[a][0] += tally["win"]
            scores[a][1] += tally["draw"]
            scores[a][2] += tally["loss"]
            scores[b][0] += tally["loss"]
            scores[b][1] += tally["draw"]
            scores[b][2] += tally["win"]
            print(
                f"  {a:20s} vs {b:20s}: "
                f"{tally['win']:2d}W-{tally['draw']:2d}D-{tally['loss']:2d}L "
                f"(base +{tally['by_base']}/-{tally['lost_base']}) "
                f"clk=({tally['a_clock']:.2f}s, {tally['b_clock']:.2f}s) "
                f"flt=({tally['a_faults']},{tally['b_faults']}) rej=({tally['a_rejected']},{tally['b_rejected']})"
            )
    print("\nStandings:")
    ranked = sorted(
        bots,
        key=lambda b: -(scores[b][0] + 0.5 * scores[b][1]),
    )
    for b in ranked:
        w, d, l = scores[b]
        tot = w + d + l
        print(f"  {b:22s}: {w:3d}W {d:2d}D {l:3d}L ({(w + 0.5*d)/max(tot,1)*100:5.1f}%)")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--rr", nargs="+", help="Round robin among these bots")
    p.add_argument("--target", help="Target bot for gauntlet")
    p.add_argument("--opps", nargs="+", help="Opponents for gauntlet")
    p.add_argument("--seeds", default="1-20")
    p.add_argument("--jobs", type=int, default=6)
    args = p.parse_args()
    seeds = arena.parse_seeds(args.seeds)
    if args.rr:
        run_rr(args.rr, seeds, args.jobs)
    elif args.target and args.opps:
        run_gauntlet(args.target, args.opps, seeds, args.jobs)
    else:
        p.error("Provide --rr or --target + --opps")


if __name__ == "__main__":
    main()
