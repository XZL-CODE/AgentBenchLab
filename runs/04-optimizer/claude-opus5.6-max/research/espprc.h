// Exact elementary pricing (label setting with reachable-visited dominance) + Lagrangian bound.
#pragma once
#include "bound.h"
typedef bitset<MAXN> BS;
struct ELab { int p; double v; BS vis; int po, pl; bool dead; };
struct Espprc {
    const Inst* I; int s; vector<int> comp; vector<ELab> lab[MAXN]; long created = 0, runs = 0; bool heur = false;
    vector<vector<BS>> reach; // reach[u][t]: compatible orders still loadable from station u at time t
    void prep(const Inst& in, int ship) {
        I = &in; s = ship; comp.clear(); for (int k = 0; k < in.n; k++) if (in.mass[k] <= in.cap[s]) comp.push_back(k);
        reach.assign(16, vector<BS>(520));
        for (int u = 0; u < in.ns; u++) for (int t = 0; t < 520; t++) for (int k : comp) if (t + in.D[u][in.o[k]] <= in.L[k]) reach[u][t][k] = 1;
    }
    double solve(const vector<double>& lam, vector<int>& route) {
        const Inst& in = *I; const int c = in.cost[s], st = in.n + s; runs++;
        vector<vector<int>> bucket(420); // orders having labels loaded at time t
        for (int k : comp) lab[k].clear();
        double best = 0; int bo = -1, bl = -1;
        auto add = [&](int k, int p, double v, const BS& vis, int po, int pl) {
            int fin = p + in.trip[k]; const BS& R = reach[in.d[k]][fin]; BS nv = vis; nv[k] = 1; nv &= R;
            auto& L = lab[k];
            for (auto& q : L) if (!q.dead) {
                if (q.p <= p && q.v >= v - 1e-9 && (heur || ((q.vis & R) & ~nv).none())) return;
            }
            for (auto& q : L) if (!q.dead && p <= q.p && v >= q.v - 1e-9) {
                const BS& Rq = reach[in.d[k]][q.p + in.trip[k]];
                if (heur || ((nv & Rq) & ~q.vis).none()) q.dead = true;
            }
            L.push_back({p, v, nv, po, pl, false}); created++;
            bucket[p].push_back(k);
        };
        for (int k : comp) { int e = in.E[st][k]; if (e <= in.L[k]) add(k, max(e, in.ready[k]), in.rew[k] - lam[k] - c * (e + in.trip[k]), BS(), -1, -1); }
        for (int t = 0; t < 420; t++) {
            sort(bucket[t].begin(), bucket[t].end()); bucket[t].erase(unique(bucket[t].begin(), bucket[t].end()), bucket[t].end());
            for (int a : bucket[t]) for (size_t z = 0; z < lab[a].size(); z++) {
                if (lab[a][z].p != t || lab[a][z].dead) continue;
                double v = lab[a][z].v; if (v > best + 1e-9) { best = v; bo = a; bl = (int)z; }
                int fin = t + in.trip[a]; const BS& R = reach[in.d[a]][fin]; BS todo = R & ~lab[a][z].vis; todo[a] = 0;
                BS vis = lab[a][z].vis;
                for (int k = (int)todo._Find_first(); k < MAXN; k = (int)todo._Find_next(k)) {
                    int arr = t + in.T[a][k];
                    add(k, max(arr, in.ready[k]), v + in.rew[k] - lam[k] - c * (in.E[a][k] + in.trip[k]), vis, a, (int)z);
                }
            }
        }
        route.clear();
        while (bo >= 0) { route.push_back(bo); ELab& q = lab[bo][bl]; bo = q.po; bl = q.pl; }
        reverse(route.begin(), route.end());
        return best;
    }
};
// Lagrangian dual with elementary routes; the relaxed grid DP is used whenever its path is already elementary.
inline BoundResult lagrangeE(const Inst& in, double lb, int it1, int it2, double* first = nullptr) {
    BoundResult r = lagrange(in, lb, it1); if (first) *first = r.ub;
    vector<unique_ptr<Dp>> dp; vector<unique_ptr<Espprc>> ep;
    for (int s = 0; s < in.S; s++) { dp.push_back(make_unique<Dp>()); dp[s]->prep(in, s); ep.push_back(make_unique<Espprc>()); ep[s]->prep(in, s); }
    vector<double> lam = r.lam, bestLam = lam, dir(in.n, 0); double best = r.ub, theta = 0.7; int stall = 0; vector<int> cnt(in.n), path;
    for (int it = 0; it < it2; it++) {
        double ub = 0; for (double l : lam) ub += l; fill(cnt.begin(), cnt.end(), 0);
        for (int s = 0; s < in.S; s++) {
            double z = dp[s]->solve(lam); dp[s]->path(path);
            vector<int> srt = path; sort(srt.begin(), srt.end()); bool dup = adjacent_find(srt.begin(), srt.end()) != srt.end();
            if (dup) z = ep[s]->solve(lam, path);
            ub += z; for (int k : path) cnt[k]++;
        }
        if (ub < best - 1e-4) { best = ub; bestLam = lam; stall = 0; } else if (++stall >= 15) { stall = 0; theta *= 0.75; lam = bestLam; if (theta < 1e-4) break; continue; }
        double nn = 0; for (int k = 0; k < in.n; k++) { double g = 1 - cnt[k]; if (g > 0 && lam[k] <= 0) g = 0; dir[k] = g + 0.5 * dir[k]; if (dir[k] > 0 && lam[k] <= 0) dir[k] = 0; nn += dir[k] * dir[k]; }
        if (nn < 1e-9) break;
        double st = theta * max(1.0, ub - lb) / nn;
        for (int k = 0; k < in.n; k++) lam[k] = max(0.0, lam[k] - st * dir[k]);
    }
    return {best, bestLam};
}
