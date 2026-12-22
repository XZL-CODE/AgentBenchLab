// Simplex-free dive: per-order adaptive price updates, smoothed ownership, progressive fixing.
#pragma once
#include "bound.h"
#include "sa.h"
struct LdP { int warm = 60, total = 160; double alpha = 0.15, thr = 0.9, st0 = 12, up = 1.2, dn = 0.5, stMin = 0.5, stMax = 30; int every = 4; double lam0 = 0.35; double minFrac = 0.02; };
struct LagDive {
    long dps = 0; vector<unique_ptr<Dp>> dp;
    void prep(const Inst& in) { dp.clear(); for (int s = 0; s < in.S; s++) { dp.push_back(make_unique<Dp>()); dp[s]->prep(in, s); } }
    int run(const Inst& in, const LdP& P, Rng& g, Routes& out, vector<double>* lamIO = nullptr) {
        const int n = in.n, S = in.S; vector<double> lam(n), st(n, P.st0); vector<int> last(n, 0), owner(n, -1); vector<vector<double>> y(S, vector<double>(n, 0));
        for (int k = 0; k < n; k++) lam[k] = P.lam0 * in.rew[k]; if (lamIO && !lamIO->empty()) lam = *lamIO;
        vector<double> w(n); vector<vector<int>> path(S); vector<int> cnt(n); int bestV = 0; Routes bestR(S); 
        for (int it = 0; it < P.total; it++) {
            fill(cnt.begin(), cnt.end(), 0);
            for (int s = 0; s < S; s++) {
                for (int k = 0; k < n; k++) w[k] = owner[k] < 0 ? lam[k] : owner[k] == s ? 0 : 1e6;
                dp[s]->solve(w); dps++; dp[s]->path(path[s]);
                for (int k = 0; k < n; k++) y[s][k] *= 1 - P.alpha;
                for (int k : path[s]) { cnt[k]++; y[s][k] += P.alpha; }
            }
            // primal repair: drop duplicates (keep first owner by smoothed weight)
            { vector<char> u(n, 0); Routes R(S); vector<int> perm(S); iota(perm.begin(), perm.end(), 0); vector<int> who(n, -1);
              for (int s = 0; s < S; s++) for (int k : path[s]) if (who[k] < 0 || y[s][k] > y[who[k]][k]) who[k] = s;
              for (int s = 0; s < S; s++) for (int k : path[s]) if (who[k] == s && !u[k]) { u[k] = 1; R[s].push_back(k); }
              int v = evaluate(in, R); if (v > bestV) { bestV = v; bestR = R; } }
            for (int k = 0; k < n; k++) if (owner[k] < 0) {
                int sg = cnt[k] > 1 ? 1 : cnt[k] == 0 && lam[k] > 0 ? -1 : 0;
                if (sg == 0) { continue; }
                if (last[k] * sg > 0) st[k] = min(P.stMax, st[k] * P.up); else if (last[k] * sg < 0) st[k] = max(P.stMin, st[k] * P.dn);
                last[k] = sg; lam[k] = max(0.0, lam[k] + sg * st[k]);
            }
            if (it >= P.warm && (it - P.warm) % P.every == 0) {
                double by = -1; int bs = -1, bk = -1; int fx = 0;
                for (int k = 0; k < n; k++) if (owner[k] < 0) { int a = 0; double tot = 0; for (int s = 0; s < S; s++) { tot += y[s][k]; if (y[s][k] > y[a][k]) a = s; }
                    if (y[a][k] >= P.thr && tot - y[a][k] < 1 - P.thr + 0.05) { owner[k] = a; fx++; }
                    else if (y[a][k] > by) { by = y[a][k]; bs = a; bk = k; } }
                double left = double(P.total - 5 - it) / max(1, P.total - 5 - P.warm);
                // keep the number of open contested orders on schedule
                vector<pair<double, pair<int,int>>> open; for (int k = 0; k < n; k++) if (owner[k] < 0) { int a = 0; double tot = 0; for (int s = 0; s < S; s++) { tot += y[s][k]; if (y[s][k] > y[a][k]) a = s; } if (tot > 0.02) open.push_back({y[a][k], {a, k}}); }
                sort(open.rbegin(), open.rend()); int target = int(max(0.0, left) * 70); 
                for (size_t i = 0; i < open.size() && (int)open.size() - (int)i > target; i++) owner[open[i].second.second] = open[i].second.first;
                (void)bs; (void)bk;
            }
        }
        out = bestR; if (lamIO) *lamIO = lam; return bestV;
    }
};
