// Entropy-smoothed route LP solved by accelerated projected gradient on the column pool, plus pair dive.
#pragma once
#include "cgd.h"
struct SoftP { double tau = 4; int root = 12, gRoot = 40, gLev = 25, harvest = 4; double thr = 0.85; int fixMin = 1, dpEvery = 1; double lamA = 0.45; int split = 12, idle = 25; double step = 0.12; double tauEnd = 4; double keep = 60; int maxLev = 80; int waste = 1000; double eps = 0.5; int thinAt = -1, thinEvery = 1000; double thinD = 40; bool constW = false, maskDom = false; int maxLab = 1000; double thinT = -1; vector<int> thinIts; };
struct SoftStat { long cols = 0, its = 0, act = 0, lev = 0; CgdStat c; double rootDual = 0; };
struct Soft {
    const Inst& in; const SoftP& P; SoftStat& st; int n, S; struct C { int s; double v; vector<int> r; bool dead; }; vector<C> cols; set<pair<int, vector<int>>> seen; vector<double> lam, vel, load; vector<vector<double>> y; vector<double> val; double dualv = 0;
    Soft(const Inst& i, const SoftP& p, SoftStat& s) : in(i), P(p), st(s), n(i.n), S(i.S), lam(i.n), vel(i.n, 0), load(i.n), y(i.S, vector<double>(i.n)) {}
    bool add(int s, const vector<int>& r) { if (r.empty() || !seen.insert({s, r}).second) return false; cols.push_back({s, Lp::val(in, s, r), r, false}); return true; }
    void grad(double tau, const vector<double>& L) { // fills load, y, dualv
        val.assign(cols.size(), -1e18); vector<double> mx(S, 0), Z(S, 0); st.its++;
        for (size_t c = 0; c < cols.size(); c++) if (!cols[c].dead) { double q = cols[c].v; for (int k : cols[c].r) q -= L[k]; val[c] = q; mx[cols[c].s] = max(mx[cols[c].s], q); st.cols++; }
        for (int s = 0; s < S; s++) Z[s] = exp((0 - mx[s]) / tau); // empty route
        for (size_t c = 0; c < cols.size(); c++) if (val[c] > mx[cols[c].s] - 8 * tau) Z[cols[c].s] += exp((val[c] - mx[cols[c].s]) / tau);
        fill(load.begin(), load.end(), 0); for (auto& q : y) fill(q.begin(), q.end(), 0); dualv = 0; for (double l : L) dualv += l; for (int s = 0; s < S; s++) dualv += mx[s] + tau * log(Z[s]);
        for (size_t c = 0; c < cols.size(); c++) if (val[c] > mx[cols[c].s] - 8 * tau) { double p = exp((val[c] - mx[cols[c].s]) / tau) / Z[cols[c].s]; st.act++; for (int k : cols[c].r) { load[k] += p; y[cols[c].s][k] += p; } }
    }
    vector<double> center; double kap = 0;
    void optimise(double tau, int iters) { // accelerated projected gradient with restart, optional proximal centre
        vector<double> x = lam, z = lam, xo(n); double t = 1, prev = 1e18; double step = P.step * tau * 4; 
        for (int it = 0; it < iters; it++) { grad(tau, z); if (kap > 0) for (int k = 0; k < n; k++) dualv += 0.5 * kap * (z[k] - center[k]) * (z[k] - center[k]); if (dualv > prev + 1e-9) { t = 1; z = x; prev = 1e18; continue; } prev = dualv; xo = x; for (int k = 0; k < n; k++) x[k] = max(0.0, z[k] + step * (load[k] - 1) + (kap > 0 ? kap * step * (center[k] - z[k]) : 0)); double tn = (1 + sqrt(1 + 4 * t * t)) / 2, b = (t - 1) / tn; t = tn; for (int k = 0; k < n; k++) z[k] = max(0.0, x[k] + b * (x[k] - xo[k])); }
        lam = x; grad(tau, lam);
    }
};
inline int softRun(const Inst& in, const SoftP& P, Routes& out, SoftStat& st, const vector<double>* l0 = nullptr, vector<vector<double>>* rootY = nullptr) {
    const int n = in.n, S = in.S; Pricer pr; pr.prep(in, P.split, P.idle, P.waste); Soft M(in, P, st); for (int k = 0; k < n; k++) M.lam[k] = P.lamA * in.rew[k]; if (l0) M.lam = *l0;
    vector<vector<char>> allow(S, vector<char>(n, 0)); for (int s = 0; s < S; s++) for (int k = 0; k < n; k++) allow[s][k] = in.mass[k] <= in.cap[s];
    vector<pair<double, vector<int>>> h; vector<char> fixed(n, 0); vector<double> w(n);
    auto price = [&]() { int a = 0; for (int s = 0; s < S; s++) { pr.run(s, M.lam, allow[s], P.harvest, 0, h, st.c, P.eps); for (auto& q : h) a += M.add(s, q.second); } return a; };
    auto trim = [&](double keep) { vector<double> mx(S, 0); for (size_t c = 0; c < M.cols.size(); c++) if (!M.cols[c].dead) mx[M.cols[c].s] = max(mx[M.cols[c].s], M.val[c]); for (size_t c = 0; c < M.val.size(); c++) if (!M.cols[c].dead && M.val[c] < mx[M.cols[c].s] - keep) { M.cols[c].dead = true; M.seen.erase({M.cols[c].s, M.cols[c].r}); } };
    int sincethin = -1000000; auto maybeThin = [&](int it) { if (P.thinT > 0) { if (find(P.thinIts.begin(), P.thinIts.end(), it) != P.thinIts.end()) for (int s = 0; s < S; s++) pr.thin2(s, M.lam, allow[s], P.thinD, P.thinT, st.c); return; } if (P.thinAt >= 0 && (it == P.thinAt || (it > P.thinAt && (it - P.thinAt) % P.thinEvery == 0))) for (int s = 0; s < S; s++) pr.thin(s, M.lam, allow[s], P.thinD, st.c); }; (void)sincethin;
    for (int it = 0; it < P.root; it++) { maybeThin(it); price(); M.optimise(P.tau, P.gRoot); if (it > 3) trim(P.keep); }
    st.rootDual = M.dualv; if (rootY) { *rootY = M.y; M.grad(P.tau * 2, M.lam); for (int s = 0; s < S; s++) for (int k = 0; k < n; k++) (*rootY)[s][k] = max((*rootY)[s][k], M.y[s][k]); M.grad(P.tau, M.lam); }
    for (int lev = 0; lev < P.maxLev; lev++) { st.lev++; double tau = P.tau + (P.tauEnd - P.tau) * min(1.0, lev / 20.0);
        vector<tuple<double, int, int>> z; for (int s = 0; s < S; s++) for (int k = 0; k < n; k++) if (!fixed[k] && M.y[s][k] > 0.02) z.push_back({M.y[s][k], s, k}); if (z.empty()) break; sort(z.rbegin(), z.rend());
        int cnt = 0; for (auto& [v, s, k] : z) { if (v < P.thr && cnt >= P.fixMin) break; if (fixed[k]) continue; fixed[k] = 1; cnt++; for (int q = 0; q < S; q++) if (q != s) allow[q][k] = 0; M.lam[k] = 0; }
        size_t nc = M.cols.size(); for (size_t c = 0; c < nc; c++) if (!M.cols[c].dead) { bool ok = true; for (int k : M.cols[c].r) if (!allow[M.cols[c].s][k]) { ok = false; break; } if (!ok) { M.cols[c].dead = true; vector<int> r; int s = M.cols[c].s; for (int k : M.cols[c].r) if (allow[s][k]) r.push_back(k); M.add(s, r); } }
        maybeThin(P.root + lev); if (lev % P.dpEvery == 0) price(); M.optimise(tau, P.gLev); trim(P.keep);
    }
    vector<char> u(n, 0); Routes R(S); vector<double> zero(n, 0); vector<int> perm(S); iota(perm.begin(), perm.end(), 0);
    for (int s = 0; s < S; s++) pr.restore(s);
    for (int s : perm) { vector<char> al(n, 0); for (int k = 0; k < n; k++) al[k] = allow[s][k] && !u[k]; for (int k = 0; k < n; k++) if (!fixed[k]) al[k] = al[k] && true; pr.run(s, zero, al, 1, 0, h, st.c, 0.5); if (!h.empty()) for (int k : h[0].second) { u[k] = 1; R[s].push_back(k); } }
    out = R; return evaluate(in, R);
}
