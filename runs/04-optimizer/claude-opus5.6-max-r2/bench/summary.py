"""汇总 gap.py 的输出。用法: python bench/summary.py 结果.csv"""
import csv, sys
rows = list(csv.DictReader(open(sys.argv[1])))
for kind in ("full", "reduced"):
    q = [r for r in rows if r["fleet"] == kind]
    n = len(q)
    if not n:
        continue
    P, B, R, U = ([int(r[k]) for r in q] for k in ("profit", "baseline", "reference", "upper_bound"))
    gap = [100 * (a - b) / a for a, b in zip(R, P)]
    ub = [100 * (a - b) / a for a, b in zip(U, P)]
    proved = [r for r in q if r["proved_optimal"] == "1"]
    assert all(b <= p <= r <= u for b, p, r, u in zip(B, P, R, U))
    print(f"{kind}: {n} 例  平均 示范 {sum(B)/n:.1f} | 本方法 {sum(P)/n:.1f} | 参考 {sum(R)/n:.1f} | 可证上界 {sum(U)/n:.1f}")
    print(f"  相对示范 +{100*(sum(P)/sum(B)-1):.1f}%（单例最小 +{min(100*(p/b-1) for p, b in zip(P, B)):.1f}%）")
    print(f"  距参考 平均 {sum(gap)/n:.4f}% 最大 {max(gap):.2f}%，达到参考 {sum(g <= 0 for g in gap)}/{n}；距上界 平均 {sum(ub)/n:.2f}% 最大 {max(ub):.2f}%")
    print(f"  参考运行已证最优 {len(proved)} 例，限时运行在其中达到最优 {sum(r['profit'] == r['reference'] for r in proved)} 例；墙钟最大 {max(float(r['wall']) for r in q):.2f}s")
