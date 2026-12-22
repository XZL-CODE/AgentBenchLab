// Pythonic prototype: heuristic DP pricing on station/time arrays, warm started simplex, pair dive.
#pragma once
#include "sa.h"
#include "espprc.h"
struct CgdP { int harvest = 8; double alpha = 0.5; int rootIt = 25, levIt = 2; double thr = 0.95; int split = 0; double lamA = 0.45; double eps = 0.5; int maxLev = 200; int idle = 25; double minRc = 1.0; double stopRc = 5; int fixMin = 1; };
struct CgdStat { long dp = 0, lab = 0, ordn = 0, piv = 0, scan = 0, upd = 0, lev = 0, rit = 0, rpiv = 0, rdp = 0, nzr = 0, nzd = 0, flop = 0, degen = 0; };
struct Pricer { // forward DP with labels per order piece; dominance on (time, value) only
    const Inst* I; struct Piece { int k, a, b; vector<int> pred; }; vector<Piece> pieces[MAXS];
    struct Lb { int p; double v; int k, from; BS vis; }; vector<Lb> pool; vector<vector<int>> lab; long visits = 0;
    void prep(const Inst& in, int split, int idle = 25, int waste = 1000) {
        I = &in;
        for (int s = 0; s < in.S; s++) { auto& P = pieces[s]; P.clear(); for (int k = 0; k < in.n; k++) if (in.mass[k] <= in.cap[s]) {
            int a = in.ready[k], b = in.L[k]; if (!split) P.push_back({k, a, b, {}}); else { int w = constW ? split : max(split, in.trip[k]); while (a <= b) { int e = min(b, a + w - 1); if (b - e < w / 3) e = b; P.push_back({k, a, e, {}}); a = e + 1; } } }
            if (constW) stable_sort(P.begin(), P.end(), [](const Piece& x, const Piece& y) { return x.a < y.a; }); else sort(P.begin(), P.end(), [](const Piece& x, const Piece& y) { return x.a + x.b < y.a + y.b; });
            fut[s].assign(P.size(), BS()); for (size_t i = 0; i < P.size(); i++) for (int k = 0; k < in.n; k++) if (in.mass[k] <= in.cap[s] && P[i].a + in.T[P[i].k][k] <= in.L[k]) fut[s][i][k] = 1;
            for (size_t i = 0; i < P.size(); i++) for (size_t j = 0; j < i; j++) if (P[j].k != P[i].k) { int t = in.T[P[j].k][P[i].k]; if (P[j].a + t <= P[i].b && P[i].a - (P[j].b + t) <= idle && in.E[P[j].k][P[i].k] + max(0, P[i].a - (P[j].b + t)) <= waste) P[i].pred.push_back((int)j); } }
    }
    bool constW = false, maskDom = false; int maxLab = 1000; double altGap = 100; long alts = 0; vector<BS> fut[MAXS]; long thinned = 0; double thinDelta = -1; vector<vector<int>> full[MAXS];
    void restore(int s) { drop[s].clear(); if (!full[s].empty()) for (size_t i = 0; i < pieces[s].size(); i++) pieces[s][i].pred = full[s][i]; }
    void thin(int s, const vector<double>& lam, const vector<char>& allow, double delta, CgdStat& st) {
        if (full[s].empty()) for (auto& p : pieces[s]) full[s].push_back(p.pred); else restore(s);
        vector<pair<double, vector<int>>> h; run(s, lam, allow, 1, 0, h, st, 0.0); const Inst& in = *I; const double c = in.cost[s]; auto& P = pieces[s];
        for (size_t i = 0; i < P.size(); i++) { auto& pc = P[i]; if (lab[i].empty()) { if (!allow[pc.k]) pc.pred.clear(); continue; } double w = in.rew[pc.k] - lam[pc.k] - c * in.trip[pc.k]; vector<int> keep;
            for (int j : pc.pred) { int a = P[j].k, t = in.T[a][pc.k]; double g = w - c * in.E[a][pc.k], gap = 1e18; for (int z : lab[j]) { const Lb& q = pool[z]; int arr = max(q.p + t, pc.a); if (arr > pc.b || q.vis[pc.k]) continue; double bv = -1e17; for (int y : lab[i]) if (pool[y].p <= arr) bv = pool[y].v; gap = min(gap, bv - (q.v + g)); } if (gap <= delta) keep.push_back(j); }
            thinned += pc.pred.size() - keep.size(); pc.pred.swap(keep); }
    }
    // reduced-cost thinning: forward labels, backward labels, keep arcs whose best full route is within dT of the optimum
    void thin2(int s, const vector<double>& lam, const vector<char>& allow, double dF, double dT, CgdStat& st) {
        thin(s, lam, allow, dF, st); const Inst& in = *I; const double c = in.cost[s]; auto& P = pieces[s]; const size_t m = P.size();
        vector<vector<pair<int, double>>> cand(m), B(m); double top = 0; for (auto& q : pool) top = max(top, q.v); vector<vector<int>> keep(m);
        for (size_t ii = m; ii-- > 0;) { auto& pc = P[ii]; if (lab[ii].empty()) continue; double w = in.rew[pc.k] - lam[pc.k] - c * in.trip[pc.k];
            auto& cd = cand[ii]; cd.push_back({pc.b, 0.0}); sort(cd.begin(), cd.end(), [](auto& x, auto& y) { return x.first != y.first ? x.first > y.first : x.second > y.second; }); double mv = -1e17; for (auto& q : cd) if (q.second > mv + 0.5) { mv = q.second; B[ii].push_back({q.first, q.second + w}); }
            for (int j : pc.pred) { int a = P[j].k, t = in.T[a][pc.k]; double g = -c * in.E[a][pc.k], th = -1e17; st.upd++;
                for (int z : lab[j]) { const Lb& q = pool[z]; int x = max(q.p + t, pc.a); if (x > pc.b) continue; for (auto& r : B[ii]) if (r.first >= x) th = max(th, q.v + g + r.second); }
                if (th >= top - dT) keep[ii].push_back(j);
                for (auto& r : B[ii]) { int y = min(P[j].b, r.first - t); if (y >= P[j].a) cand[j].push_back({y, r.second + g}); } }
        }
        double startBest = 0; (void)startBest; vector<char> useful(m, 0);
        for (size_t i = 0; i < m; i++) { P[i].pred.swap(keep[i]); double th = -1e17; for (int z : lab[i]) for (auto& r : B[i]) if (r.first >= pool[z].p) th = max(th, pool[z].v + r.second - (in.rew[P[i].k] - lam[P[i].k] - c * in.trip[P[i].k])); useful[i] = th >= top - dT; }
        drop[s].assign(m, 0); for (size_t i = 0; i < m; i++) drop[s][i] = !useful[i];
    }
    vector<char> drop[MAXS];
    double run(int s, const vector<double>& lam, const vector<char>& allow, int cap, double minv, vector<pair<double, vector<int>>>& out, CgdStat& st, double eps) {
        const Inst& in = *I; const double c = in.cost[s]; st.dp++; auto& P = pieces[s]; pool.clear(); lab.assign(P.size(), {}); vector<double> bv(in.n, 0); vector<int> bl(in.n, -1); vector<pair<pair<int, double>, int>> cd;
        for (size_t i = 0; i < P.size(); i++) { auto& pc = P[i]; int k = pc.k; if (!allow[k] || (!drop[s].empty() && drop[s][i])) continue; st.ordn++; double w = in.rew[k] - lam[k] - c * in.trip[k]; cd.clear(); double ba = -1e17; int bi = -1;
            int e0 = in.E[in.n + s][k]; if (e0 <= pc.b) { if (e0 <= pc.a) { ba = w - c * e0; bi = -1; } else cd.push_back({{e0, -(w - c * e0)}, -1}); }
            for (int j : pc.pred) { auto& lj = lab[j]; if (lj.empty()) continue; int a = P[j].k, t = in.T[a][k]; double g = w - c * in.E[a][k];
                for (int z = (int)lj.size() - 1; z >= 0; z--) { st.upd++; const Lb& q = pool[lj[z]]; int arr = q.p + t; if (arr > pc.b) continue; if (q.vis[k]) continue; if (arr <= pc.a) { if (q.v + g > ba) { ba = q.v + g; bi = lj[z]; } if (!maskDom) break; continue; } cd.push_back({{arr, -(q.v + g)}, lj[z]}); } }
            double mv = -1e17; auto push = [&](int p, double v, int from) { Lb L; L.p = p; L.v = v; L.k = k; L.from = from; if (from >= 0) L.vis = pool[from].vis; L.vis[k] = 1; lab[i].push_back((int)pool.size()); pool.push_back(L); st.lab++; mv = max(mv, v); if (v > bv[k]) { bv[k] = v; bl[k] = (int)pool.size() - 1; } };
            if (!maskDom) {
                if (ba > -1e16) push(pc.a, ba, bi);
                sort(cd.begin(), cd.end()); for (auto& q : cd) if (-q.first.second > mv + eps) push(q.first.first, -q.first.second, q.second);
            } else { // Pareto front on (time, value), plus for each label with relevant visited orders one conflict-free alternative
                cd.clear(); if (e0 <= pc.b) cd.push_back({{max(e0, pc.a), -(w - c * e0)}, -1});
                for (int j : pc.pred) { int a = P[j].k, t = in.T[a][k]; double g = w - c * in.E[a][k]; for (int z : lab[j]) { const Lb& q = pool[z]; int arr = q.p + t; if (arr > pc.b || q.vis[k]) continue; cd.push_back({{max(arr, pc.a), -(q.v + g)}, z}); } }
                sort(cd.begin(), cd.end()); const BS& F = fut[s][i]; vector<char> in_(cd.size(), 0); vector<int> front; double m2 = -1e17;
                for (size_t q = 0; q < cd.size(); q++) if (-cd[q].first.second > m2 + eps) { m2 = -cd[q].first.second; front.push_back((int)q); in_[q] = 1; }
                size_t nf = front.size(); for (size_t f = 0; f < nf; f++) { int A = front[f]; if (cd[A].second < 0) continue; BS RA = pool[cd[A].second].vis & F; if (RA.none()) continue; int bq = -1; for (size_t q = 0; q < cd.size() && cd[q].first.first <= cd[A].first.first; q++) { if (cd[q].second >= 0 && (pool[cd[q].second].vis & RA).any()) continue; if (bq < 0 || cd[q].first.second < cd[bq].first.second) bq = (int)q; } if (bq >= 0 && !in_[bq] && -cd[bq].first.second > -cd[A].first.second - altGap) { in_[bq] = 1; front.push_back(bq); alts++; } }
                sort(front.begin(), front.end(), [&](int x, int y) { return cd[x].first.second > cd[y].first.second; }); // ascending value
                for (int q : front) push(cd[q].first.first, -cd[q].first.second, cd[q].second);
            }
        }
        vector<pair<double, int>> o; for (int k = 0; k < in.n; k++) if (bl[k] >= 0 && bv[k] > minv) o.push_back({bv[k], bl[k]});
        sort(o.rbegin(), o.rend()); double best = o.empty() ? 0 : o[0].first; if ((int)o.size() > cap) o.resize(cap);
        out.clear(); for (auto& [v, l] : o) { vector<int> r; for (int q = l; q >= 0; q = pool[q].from) r.push_back(pool[q].k); reverse(r.begin(), r.end()); out.push_back({v, r}); }
        return max(best, 0.0);
    }
};
struct Lp { // primal simplex, columns can be disabled, basis is kept between calls
    int n, S, m; struct C { int s; double v; vector<int> r; bool dead; }; vector<C> cols; vector<vector<double>> Bi; vector<int> basis; vector<double> xb, y; vector<char> inB; set<pair<int, vector<int>>> seen; CgdStat* st;
    void init(const Inst& in, Rng& g, CgdStat* q) { n = in.n; S = in.S; m = n + S; st = q; Bi.assign(m, vector<double>(m, 0)); basis.resize(m); xb.resize(m); y.assign(m, 0); for (int i = 0; i < m; i++) { Bi[i][i] = 1; basis[i] = -1 - i; xb[i] = 1 + 1e-3 * g.unit(); } }
    static double val(const Inst& in, int s, const vector<int>& r) { double v = 0; int p = in.n + s; for (int k : r) { v += in.G[s][p][k]; p = k; } return v; }
    bool add(const Inst& in, int s, const vector<int>& r) { if (r.empty() || !seen.insert({s, r}).second) return false; cols.push_back({s, val(in, s, r), r, false}); inB.push_back(0); return true; }
    double cost(int b) const { return b < 0 ? 0 : cols[b].dead ? -1e4 : cols[b].v; }
    void duals() { fill(y.begin(), y.end(), 0); for (int i = 0; i < m; i++) if (basis[i] >= 0) { double cb = cost(basis[i]); for (int j = 0; j < m; j++) y[j] += cb * Bi[i][j]; } }
    double red(int c) const { double q = cost(c) - y[n + cols[c].s]; for (int k : cols[c].r) q -= y[k]; return q; }
    void solve(int maxPiv = 100000) {
        duals(); vector<double> d(m); vector<int> cand; int since = 0;
        for (int it = 0; it < maxPiv; it++) {
            int e = INT_MIN; double br = 1e-6;
            // partial pricing: keep the best 40 columns of the last full scan
            auto pick = [&]() { for (int j = 0; j < m; j++) if (-y[j] > br) { br = -y[j]; e = -1 - j; } for (int c : cand) if (!inB[c]) { double q = red(c); st->scan++; if (q > br) { br = q; e = c; } } };
            pick();
            if (e == INT_MIN || since > 25) { vector<pair<double, int>> z; for (size_t c = 0; c < cols.size(); c++) if (!inB[c] && !cols[c].dead) { double q = red((int)c); st->scan++; if (q > 1e-6) z.push_back({q, (int)c}); } sort(z.rbegin(), z.rend()); if (z.size() > 40) z.resize(40); cand.clear(); for (auto& q : z) cand.push_back(q.second); since = 0; e = INT_MIN; br = 1e-6; pick(); if (e == INT_MIN) break; }
            since++; st->piv++;
            if (e < 0) for (int i = 0; i < m; i++) d[i] = Bi[i][-1 - e]; else for (int i = 0; i < m; i++) { double t = Bi[i][n + cols[e].s]; for (int k : cols[e].r) t += Bi[i][k]; d[i] = t; }
            int l = -1; double th = 1e18; for (int i = 0; i < m; i++) if (d[i] > 1e-9) { double q = xb[i] / d[i]; if (q < th - 1e-12 || (q < th + 1e-12 && l >= 0 && d[i] > d[l])) { th = q; l = i; } }
            if (l < 0) break;
            { int nzr = 0, nzd = 0; for (int j = 0; j < m; j++) if (fabs(Bi[l][j]) > 1e-9) nzr++; for (int i = 0; i < m; i++) if (fabs(d[i]) > 1e-9) nzd++; st->nzr += nzr; st->nzd += nzd; st->flop += (long)nzr * nzd; if (th < 1e-2) st->degen++; }
            for (int i = 0; i < m; i++) if (i != l) xb[i] -= th * d[i]; xb[l] = th; double pv = 1 / d[l]; for (int j = 0; j < m; j++) Bi[l][j] *= pv;
            for (int i = 0; i < m; i++) if (i != l && fabs(d[i]) > 1e-12) { double f = d[i]; for (int j = 0; j < m; j++) Bi[i][j] -= f * Bi[l][j]; }
            if (basis[l] >= 0) inB[basis[l]] = 0; basis[l] = e; if (e >= 0) inB[e] = 1; for (int j = 0; j < m; j++) y[j] += br * Bi[l][j];
        }
        duals();
    }
};
inline int cgd(const Inst& in, const CgdP& P, Rng& g, Routes& out, CgdStat& st, double* rootLp = nullptr, const Routes* warm = nullptr, const vector<double>* lam0 = nullptr) {
    const int n = in.n, S = in.S; Pricer pr; pr.prep(in, P.split, P.idle); Lp M; M.init(in, g, &st); vector<vector<char>> allow(S, vector<char>(n, 0)); for (int s = 0; s < S; s++) for (int k = 0; k < n; k++) allow[s][k] = in.mass[k] <= in.cap[s];
    if (warm) for (int s = 0; s < S; s++) M.add(in, s, (*warm)[s]);
    vector<double> center(n), lam(n), dual(n); for (int k = 0; k < n; k++) center[k] = max(0.0, P.lamA * in.rew[k]); if (lam0) center = *lam0; vector<pair<double, vector<int>>> h; double bestUb = 1e18;
    auto cgIter = [&](double a) { // returns number of new columns
        double ub = 0; int add = 0; for (int k = 0; k < n; k++) { lam[k] = a * center[k] + (1 - a) * dual[k]; ub += lam[k]; }
        for (int s = 0; s < S; s++) { ub += pr.run(s, lam, allow[s], P.harvest, a > 0.99 ? 0 : 0.0, h, st, P.eps); for (auto& q : h) { double rc = Lp::val(in, s, q.second) - M.y[n + s]; for (int k : q.second) rc -= M.y[k]; if (rc > P.minRc && M.add(in, s, q.second)) add++; } }
        if (ub < bestUb) { bestUb = ub; center = lam; } return add; };
    for (int it = 0; it < P.rootIt; it++) { st.rit++; double a = it == 0 ? 1.0 : P.alpha; int add = cgIter(a); if (!add && a > 0) add = cgIter(0); if (!add) break; M.solve(); for (int k = 0; k < n; k++) dual[k] = max(0.0, M.y[k]); }
    double z = 0; for (int i = 0; i < M.m; i++) if (M.basis[i] >= 0) z += M.cols[M.basis[i]].v * M.xb[i]; if (rootLp) *rootLp = z; st.rpiv = st.piv; st.rdp = st.dp;
    vector<char> fixed(n, 0); Routes rt(S);
    for (int lev = 0; lev < P.maxLev; lev++) { st.lev++;
        vector<vector<double>> y(S, vector<double>(n, 0)); bool frac = false; for (auto& q : rt) q.clear();
        for (int i = 0; i < M.m; i++) if (M.basis[i] >= 0 && M.xb[i] > 1e-2) { auto& c = M.cols[M.basis[i]]; if (M.xb[i] < 0.97) frac = true; if (M.xb[i] > 0.5) rt[c.s] = c.r; for (int k : c.r) y[c.s][k] += M.xb[i]; }
        if (!frac) break;
        vector<tuple<double, int, int>> z; for (int s = 0; s < S; s++) for (int k = 0; k < n; k++) if (!fixed[k] && y[s][k] > 0.01) z.push_back({y[s][k], s, k}); if (z.empty()) break; sort(z.rbegin(), z.rend());
        int cnt = 0; for (auto& [v, s, k] : z) { if (v < P.thr && cnt >= P.fixMin) break; if (fixed[k]) continue; fixed[k] = 1; cnt++; for (int q = 0; q < S; q++) if (q != s) allow[q][k] = 0; }
        size_t nc = M.cols.size(); for (size_t c = 0; c < nc; c++) if (!M.cols[c].dead) { bool ok = true; for (int k : M.cols[c].r) if (!allow[M.cols[c].s][k]) { ok = false; break; } if (!ok) { M.cols[c].dead = true; vector<int> r; for (int k : M.cols[c].r) if (allow[M.cols[c].s][k]) r.push_back(k); int s = M.cols[c].s; if (M.inB[c] || M.red((int)c) > -20 || true) M.add(in, s, r); } }
        M.solve(); for (int k = 0; k < n; k++) dual[k] = max(0.0, M.y[k]);
        for (int it = 0; it < P.levIt; it++) { int add = cgIter(0); if (!add) break; M.solve(); for (int k = 0; k < n; k++) dual[k] = max(0.0, M.y[k]); }
    }
    // finish: resolve leftovers greedily by exact evaluation
    vector<char> u(n, 0); Routes R(S); vector<double> zero(n, 0);
    for (int s = 0; s < S; s++) { vector<char> al(n, 0); for (int k = 0; k < n; k++) { bool only = allow[s][k] && !u[k]; for (int q = 0; q < S && only; q++) if (q != s && allow[q][k] && fixed[k]) only = false; if (fixed[k]) al[k] = allow[s][k]; }
        for (int k : rt[s]) if (!fixed[k] && !u[k]) al[k] = 1;
        pr.run(s, zero, al, 1, 0, h, st, 0.5); if (!h.empty()) for (int k : h[0].second) if (!u[k]) { u[k] = 1; R[s].push_back(k); } }
    out = R; return evaluate(in, R);
}
