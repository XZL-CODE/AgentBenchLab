// Lagrangian relaxation of "each order at most once": exact time-expanded DP per ship.
#pragma once
#include "common.h"
struct Dp {
    static const int TM = 460;
    const Inst* I; int s;
    double F[TM + 64][16], H[TM + 64][16]; int bestOrd[TM + 64][16], bestSt[TM + 64][16]; // decisions
    vector<vector<int>> act; // orders loadable at time t
    void prep(const Inst& in, int ship) {
        I = &in; s = ship; act.assign(TM + 64, {});
        for (int k = 0; k < in.n; k++) if (in.mass[k] <= in.cap[s]) for (int t = in.ready[k]; t <= in.L[k]; t++) act[t].push_back(k);
    }
    double solve(const vector<double>& lam) {
        const Inst& in = *I; const double c = in.cost[s];
        for (int t = TM; t < TM + 64; t++) for (int u = 0; u < 16; u++) { F[t][u] = 0; H[t][u] = -1e18; bestOrd[t][u] = -1; bestSt[t][u] = -1; }
        for (int t = TM - 1; t >= 0; t--) {
            for (int u = 0; u < in.ns; u++) { H[t][u] = H[t+1][u]; bestOrd[t][u] = bestOrd[t+1][u] == -1 ? -1 : bestOrd[t+1][u]; }
            for (int k : act[t]) {
                double v = in.rew[k] - lam[k] - c * in.trip[k] + F[t + in.trip[k]][in.d[k]];
                if (v > H[t][in.o[k]]) { H[t][in.o[k]] = v; bestOrd[t][in.o[k]] = k; }
            }
            for (int u = 0; u < in.ns; u++) {
                double b = 0; int bs = -1;
                for (int o = 0; o < in.ns; o++) { double v = H[t + in.D[u][o]][o] - c * in.D[u][o]; if (v > b) { b = v; bs = o; } }
                F[t][u] = b; bestSt[t][u] = bs;
            }
        }
        return F[0][in.start[s]];
    }
    void path(vector<int>& out) const {
        const Inst& in = *I; int u = in.start[s], t = 0; out.clear();
        while (bestSt[t][u] >= 0) {
            int o = bestSt[t][u]; t += in.D[u][o]; int k = bestOrd[t][o];
            // wait until k becomes loadable, but respect the suffix max: move to first t' where H equals current value
            double v = H[t][o]; while (true) { bool here = false; if (t >= in.ready[k] && t <= in.L[k]) here = true; if (here) break; t++; }
            (void)v; out.push_back(k); t += in.trip[k]; u = in.d[k];
        }
    }
};

struct BoundResult { double ub; vector<double> lam; };
inline BoundResult lagrange(const Inst& in, double lb, int iters) {
    vector<unique_ptr<Dp>> dp; for (int s = 0; s < in.S; s++) { dp.push_back(make_unique<Dp>()); dp[s]->prep(in, s); }
    vector<double> lam(in.n, 0), bestLam; double best = 1e18, theta = 1.5; int stall = 0;
    // start: price = half the reward
    for (int k = 0; k < in.n; k++) lam[k] = 0.3 * in.rew[k];
    vector<int> cnt(in.n), path; vector<double> dir(in.n, 0);
    for (int it = 0; it < iters; it++) {
        double ub = 0; for (double l : lam) ub += l;
        fill(cnt.begin(), cnt.end(), 0);
        for (int s = 0; s < in.S; s++) { ub += dp[s]->solve(lam); dp[s]->path(path); for (int k : path) cnt[k]++; }
        if (ub < best - 1e-4) { best = ub; bestLam = lam; stall = 0; } else if (++stall >= 20) { stall = 0; theta *= 0.8; lam = bestLam; if (theta < 1e-5) break; continue; }
        double nn = 0; for (int k = 0; k < in.n; k++) { double g = 1 - cnt[k]; if (g > 0 && lam[k] <= 0) g = 0; dir[k] = g + 0.5 * dir[k]; if (dir[k] > 0 && lam[k] <= 0) dir[k] = 0; nn += dir[k] * dir[k]; }
        if (nn < 1e-9) break;
        double st = theta * max(1.0, ub - lb) / nn;
        for (int k = 0; k < in.n; k++) lam[k] = max(0.0, lam[k] - st * dir[k]);
    }
    return {best, bestLam};
}
