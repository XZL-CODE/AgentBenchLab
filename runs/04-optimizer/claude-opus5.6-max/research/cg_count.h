// Column generation for the route-packing LP (dense primal simplex) + DFS over the column pool.
#pragma once
#include "sa.h"
#include "espprc.h"
struct Col { int s; double v; vector<int> r; BS b; };
inline atomic<long> g_piv{0}, g_dp{0}, g_nz{0}, g_q{0}, g_scan{0};
struct Master {
    int n, S, m; vector<Col> cols; vector<vector<double>> Bi; vector<int> basis; vector<double> xb, y; set<pair<int, vector<int>>> seen; vector<char> inB;
    void init(const Inst& in, Rng& g) {
        n = in.n; S = in.S; m = n + S; Bi.assign(m, vector<double>(m, 0)); basis.resize(m); xb.resize(m); y.assign(m, 0);
        for (int i = 0; i < m; i++) { Bi[i][i] = 1; basis[i] = -1 - i; xb[i] = 1 + 1e-5 * g.unit(); }
    }
    bool add(const Inst& in, int s, const vector<int>& r) {
        if (r.empty() || !seen.insert({s, r}).second) return false;
        Col c; c.s = s; c.r = r; int prev = n + s; double v = 0;
        for (int k : r) { v += in.G[s][prev][k]; prev = k; c.b[k] = 1; }
        c.v = v; cols.push_back(c); inB.push_back(0); return true;
    }
    double red(const Col& c) const { double r = c.v - y[n + c.s]; for (int k : c.r) r -= y[k]; return r; }
    void duals() { fill(y.begin(), y.end(), 0); for (int i = 0; i < m; i++) if (basis[i] >= 0) { double cb = cols[basis[i]].v; for (int j = 0; j < m; j++) y[j] += cb * Bi[i][j]; } }
    double solve() {
        vector<double> d(m); long it = 0;
        while (++it < 200000) {
            int e = INT_MIN; double br = 1e-7;
            for (int j = 0; j < m; j++) if (-y[j] > br) { br = -y[j]; e = -1 - j; }        // slack entering
            for (size_t c = 0; c < cols.size(); c++) if (!inB[c]) { double r = red(cols[c]); if (r > br) { br = r; e = (int)c; } }
            if (e == INT_MIN) break;
            if (e < 0) { int j = -1 - e; for (int i = 0; i < m; i++) d[i] = Bi[i][j]; }
            else for (int i = 0; i < m; i++) { double t = Bi[i][n + cols[e].s]; for (int k : cols[e].r) t += Bi[i][k]; d[i] = t; }
            g_piv++; { int nz = 0, q = 0; for (int i = 0; i < m; i++) { if (fabs(d[i]) > 1e-9) nz++; if (basis[i] >= 0) q++; } g_nz += nz; g_q += q; g_scan += cols.size(); }
            int l = -1; double th = 1e18;
            for (int i = 0; i < m; i++) if (d[i] > 1e-9) { double q = xb[i] / d[i]; if (q < th - 1e-12 || (q < th + 1e-12 && l >= 0 && d[i] > d[l])) { th = q; l = i; } }
            if (l < 0) { fprintf(stderr, "unbounded\n"); break; }
            for (int i = 0; i < m; i++) if (i != l) xb[i] -= th * d[i];
            xb[l] = th; double pv = 1 / d[l]; for (int j = 0; j < m; j++) Bi[l][j] *= pv;
            for (int i = 0; i < m; i++) if (i != l && fabs(d[i]) > 1e-12) { double f = d[i]; for (int j = 0; j < m; j++) Bi[i][j] -= f * Bi[l][j]; }
            if (basis[l] >= 0) inB[basis[l]] = 0;
            basis[l] = e; if (e >= 0) inB[e] = 1;
            for (int j = 0; j < m; j++) y[j] += br * Bi[l][j]; // dual update
            if (it % 200 == 0) duals();
        }
        duals(); double z = 0; for (int i = 0; i < m; i++) if (basis[i] >= 0) z += cols[basis[i]].v * xb[i];
        return z;
    }
};
// all best-per-terminal routes from the last labelling run
inline void harvest(const Espprc& ep, vector<pair<double, vector<int>>>& out, size_t cap) {
    vector<tuple<double, int, int>> c;
    for (int k : ep.comp) { double b = 1e-6; int bi = -1; for (size_t z = 0; z < ep.lab[k].size(); z++) if (!ep.lab[k][z].dead && ep.lab[k][z].v > b) { b = ep.lab[k][z].v; bi = (int)z; } if (bi >= 0) c.push_back({b, k, bi}); }
    sort(c.rbegin(), c.rend()); if (c.size() > cap) c.resize(cap);
    for (auto [v, k, z] : c) { vector<int> r; int o = k, l = z; while (o >= 0) { r.push_back(o); const ELab& q = ep.lab[o][l]; o = q.po; l = q.pl; } reverse(r.begin(), r.end()); out.push_back({v, r}); }
}
struct CgResult { double ub, lp; int iters; vector<double> lam, mu; };
inline bool g_heur = false;
inline CgResult colgen(const Inst& in, Master& M, const vector<double>& lam0, double ub0, double tlimit) {
    auto t0 = chrono::steady_clock::now(); vector<unique_ptr<Espprc>> ep; for (int s = 0; s < in.S; s++) { ep.push_back(make_unique<Espprc>()); ep[s]->prep(in, s); ep[s]->heur = g_heur; }
    CgResult R; R.ub = ub0; R.lam = lam0; R.iters = 0; vector<double> center = lam0; double alpha = 0.6; double lp = 0;
    while (chrono::duration<double>(chrono::steady_clock::now() - t0).count() < tlimit) {
        lp = M.solve(); R.iters++; vector<double> dual(M.y.begin(), M.y.begin() + in.n); for (auto& x : dual) x = max(0.0, x);
        bool any = false;
        for (int att = 0; att < 2 && !any; att++) {
            vector<double> lam(in.n); double a = att == 0 ? alpha : 0; for (int k = 0; k < in.n; k++) lam[k] = a * center[k] + (1 - a) * dual[k];
            double ub = 0; for (double l : lam) ub += l;
            for (int s = 0; s < in.S; s++) {
                vector<int> r; g_dp++; ub += ep[s]->solve(lam, r); vector<pair<double, vector<int>>> h; harvest(*ep[s], h, 12);
                for (auto& q : h) { Col c; c.s = s; c.r = q.second; int prev = in.n + s; c.v = 0; for (int k : c.r) { c.v += in.G[s][prev][k]; prev = k; } if (M.red(c) > 1e-6 && M.add(in, s, c.r)) any = true; }
            }
            if (ub < R.ub) { R.ub = ub; R.lam = lam; center = lam; }
        }
        if (!any) break;
        if (R.ub - lp < 0.05) break;
    }
    R.lp = lp; R.mu.assign(M.y.begin() + in.n, M.y.end()); return R;
}
// exact search over the pool, pruning with reduced costs; returns best value found
struct PoolIp {
    const Inst& in; vector<vector<pair<double, int>>> by; const Master& M; double gapBase; double best; vector<int> pick, bestPick; long nodes = 0, lim; vector<double> lam;
    PoolIp(const Inst& i, const Master& m, double lb, long limit) : in(i), M(m), best(lb), lim(limit) {}
    void run(const vector<double>& l, double ubSum, const vector<double>& z) { // z: per ship max value under l (over pool)
        lam = l; by.assign(in.S, {}); gapBase = ubSum;
        for (size_t c = 0; c < M.cols.size(); c++) { double v = M.cols[c].v; for (int k : M.cols[c].r) v -= lam[k]; double def = z[M.cols[c].s] - v; if (gapBase - def > best) by[M.cols[c].s].push_back({def, (int)c}); }
        for (auto& b : by) sort(b.begin(), b.end());
        order.resize(in.S); iota(order.begin(), order.end(), 0); sort(order.begin(), order.end(), [&](int a, int b) { return by[a].size() < by[b].size(); });
        pick.assign(in.S, -1); rec(0, gapBase, BS());
    }
    vector<int> order;
    void rec(int d, double left, const BS& used) {
        if (++nodes > lim) return;
        if (d == in.S) { double v = 0; for (int c : pick) if (c >= 0) v += M.cols[c].v; if (v > best + 1e-6) { best = v; bestPick = pick; } return; }
        int s = order[d];
        for (auto& [def, c] : by[s]) { if (left - def <= best + 1e-6) break; if ((M.cols[c].b & used).any()) continue; pick[s] = c; rec(d + 1, left - def, used | M.cols[c].b); pick[s] = -1; if (nodes > lim) return; }
    }
};
