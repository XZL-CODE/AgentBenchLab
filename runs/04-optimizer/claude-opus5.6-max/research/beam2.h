// Beam search variant with soft expiry of unserved orders and coarser duplicate removal.
#pragma once
#include "cg.h"
struct BeamP { int B = 100; double maxRc = 60; int topM = 10; double soft = 0; double softPow = 1; int perTuple = 1000000; double geoW = 0; int tupleMode = 0; };
struct BSt { double sc, pr; array<short, MAXS> u, t; BS used; int par; short s, k; int tau; };
struct Beam2 {
    long expanded = 0, children = 0;
    int run(const Inst& in, const vector<double>& lam, vector<unique_ptr<Dp>>& dp, const BeamP& P, Routes& out) {
        const int H = Dp::TM; vector<BSt> all; vector<vector<int>> bucket(H + 2); all.reserve(1 << 16);
        BSt r; r.sc = 0; for (double l : lam) r.sc += l; r.u.fill(0); r.t.fill(H); for (int s = 0; s < in.S; s++) { r.u[s] = in.start[s]; r.t[s] = 0; r.sc += dp[s]->F[0][in.start[s]]; }
        r.par = -1; r.s = r.k = -1; r.tau = 0; r.pr = r.sc; all.push_back(r); bucket[0].push_back(0);
        vector<vector<int>> byL(H + 2); for (int k = 0; k < in.n; k++) byL[min(H, in.L[k])].push_back(k);
        double bestV = -1e18; int bestI = -1; vector<pair<double, int>> ch;
        for (int tau = 0; tau < H; tau++) {
            auto& b = bucket[tau]; if (b.empty()) continue; size_t done = 0;
            vector<pair<int, double>> softL; // orders about to expire and the share of value written off
            if (P.soft > 0) for (int k = 0; k < in.n; k++) if (lam[k] > 0 && in.L[k] >= tau && in.L[k] < tau + P.soft) softL.push_back({k, lam[k] * pow(1 - (in.L[k] - tau) / P.soft, P.softPow)});
            BS expd; for (int k = 0; k < in.n; k++) if (in.L[k] < tau) expd[k] = 1;
            for (int pass = 0; pass < in.S + 1 && done < b.size(); pass++) {
                vector<int> cand(b.begin() + done, b.end()); done = b.size();
                for (int i : cand) { double p = all[i].sc; for (auto& [k, w] : softL) if (!all[i].used[k]) p -= w; all[i].pr = p; }
                sort(cand.begin(), cand.end(), [&](int a, int c) { return all[a].pr > all[c].pr; });
                unordered_set<string> seen; unordered_map<string, int> tup; vector<int> c2;
                for (int i : cand) {
                    string key((char*)all[i].u.data(), sizeof(all[i].u)); key.append((char*)all[i].t.data(), sizeof(all[i].t));
                    if (P.perTuple < 1000000) { if (tup[key] >= P.perTuple) continue; }
                    string k2 = key; BS q = all[i].used & ~expd; k2.append((char*)&q, sizeof(q));
                    if (!seen.insert(k2).second) continue; tup[key]++; c2.push_back(i); if ((int)c2.size() >= P.B) break;
                }
                for (int i : c2) {
                    expanded++; int s = 0; for (int q = 1; q < in.S; q++) if (all[i].t[q] < all[i].t[s]) s = q;
                    int u = all[i].u[s], t = all[i].t[s]; double F0 = dp[s]->F[t][u]; const double c = in.cost[s];
                    ch.clear(); ch.push_back({F0, -1});
                    for (int k = 0; k < in.n; k++) if (in.mass[k] <= in.cap[s] && !all[i].used[k]) {
                        int e = in.D[u][in.o[k]], arr = t + e; if (arr > in.L[k]) continue; int fin = max(arr, in.ready[k]) + in.trip[k];
                        double rc = F0 - (in.rew[k] - lam[k] - c * (e + in.trip[k]) + dp[s]->F[fin][in.d[k]]); if (rc <= P.maxRc) ch.push_back({rc, k});
                    }
                    sort(ch.begin(), ch.end()); if ((int)ch.size() > P.topM) ch.resize(P.topM);
                    for (auto [rc, k] : ch) {
                        BSt n = all[i]; n.par = i; n.s = s; n.k = k; n.sc -= rc; children++;
                        if (k < 0) n.t[s] = H; else { int e = in.D[u][in.o[k]]; n.t[s] = max(t + e, in.ready[k]) + in.trip[k]; n.u[s] = in.d[k]; n.used[k] = 1; }
                        int nt = H; for (int q = 0; q < in.S; q++) nt = min<int>(nt, n.t[q]); n.tau = nt;
                        for (int l = tau; l < nt; l++) for (int q : byL[l]) if (!n.used[q]) n.sc -= lam[q];
                        if (nt >= H) { if (n.sc > bestV) { bestV = n.sc; all.push_back(n); bestI = (int)all.size() - 1; } }
                        else { all.push_back(n); bucket[nt].push_back((int)all.size() - 1); }
                    }
                }
            }
            b.clear(); b.shrink_to_fit();
        }
        out.assign(in.S, {}); for (int i = bestI; i >= 0; i = all[i].par) if (all[i].k >= 0) out[all[i].s].push_back(all[i].k);
        for (auto& q : out) reverse(q.begin(), q.end());
        return (int)llround(bestV);
    }
};
