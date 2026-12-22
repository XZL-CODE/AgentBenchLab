// 陪练 alpha（子 Agent 独立写的搜索型 bot）的 C++ 移植，仅作大规模测试的外部对手。策略与推演逐行对应；随机搜索用固定迭代数代替时间限制。
#pragma once
#include "game.hpp"
namespace alpha {
typedef array<double, 12> Prm;
static const Prm DEF = {0.6, 0.5, 1.0, 0.72, 0.6, 1.5, 0.04, 3.0, 1.0, 12.0, 4.0, 1.0};
static Prm mk(double a, double b, double c, double d, double e) { Prm p = DEF; p[0] = a; p[1] = b; p[2] = c; p[3] = d; p[4] = e; return p; }
static const Prm MODELS[5] = {DEF, mk(0, 0, 1.6, 0.72, 0), mk(1, 1, 0.8, 0.72, 1), mk(0.3, 0.5, 3.0, 0.72, 0.6), mk(0.6, 0.5, 0.4, 0.72, 0.6)};
struct Mem { bool init = false, has = false; double W[MAXN]; Prm prm = DEF; double err[6] = {0, 0.04, 0.06, 0.08, 0.08, 0.12}; State prev; Orders mine, g[6]; mt19937 rng{1}; };
static void plan(const GMap& m, const State& s, int p, const double* W, const Prm& a, Orders& out) {
    const int n = m.n, q = 1 - p, base = m.bases[p], eb = m.bases[q]; const int *o = s.owner, *T = s.troops; out.k = 0;
    int thr[MAXN] = {}, fr[MAXN] = {}, js[MAXN], nj = 0; bool isj[MAXN] = {};
    for (int i = 0; i < n; i++) if (o[i] == p) { for (int k = 0; k < m.deg[i]; k++) { int j = m.adj[i][k]; if (o[j] != p) { if (o[j] == q) thr[i] += T[j]; if (!isj[j]) { isj[j] = true; js[nj++] = j; } } } fr[i] = T[i]; }
    if (!nj) return; double bh = 0; if (o[base] == p) { int far = 0; for (int j = 0; j < n; j++) if (m.D[base][j] == 2 && o[j] == q) far += T[j]; bh = thr[base] + far * a[4]; }
    struct C { double s; int j, need, tj; }; C c[MAXN]; pair<double, int> goal[MAXN];
    for (int z = 0; z < nj; z++) { int j = js[z], tj = T[j], v = m.value[j], r = 0; for (int k = 0; k < m.deg[j]; k++) if (o[m.adj[j][k]] == q) r += T[m.adj[j][k]]; int need; double sc;
        if (o[j] == q) { need = tj + 1 + (int)(r * a[1]); if (j == eb) { sc = 60; need = tj + 1 + r; } else sc = (2 * v + a[5]) * a[2]; sc *= W[j]; goal[z] = {sc * (1 + min(tj, 60) * a[6]), j}; c[z] = {sc / (need + a[7]), j, need, tj}; }
        else { need = tj + 1; if (r > tj) { need = max(r + 1, tj + r - v); need = min(need, tj + r); } sc = v * W[j]; goal[z] = {sc * a[9] / (need + a[10]), j}; c[z] = {sc / (need + a[8]), j, need, 0}; } }
    sort(c, c + nj, [](const C& x, const C& y) { return tie(x.s, x.j) > tie(y.s, y.j); });
    for (int z = 0; z < nj; z++) { int j = c[z].j, need = c[z].need, tj = c[z].tj, tot = 0; vector<pair<int, int>> got; for (int i = 0; i < n; i++) if (o[i] == p && (m.am[j] >> i & 1)) { int f = fr[i]; if (f <= 0) continue; double h = (i == base ? bh : thr[i]) - tj; if (h > 0) f -= i == base ? (int)h : (int)(h * a[0]); if (f > 0) { got.push_back({f, i}); tot += f; } }
        if (tot < need) continue; if (o[j] == q) { for (auto& [f, i] : got) { out.add(i, j, f); fr[i] -= f; } } else { sort(got.rbegin(), got.rend()); int rest = need; for (auto& [f, i] : got) { int x = min(f, rest); out.add(i, j, x); fr[i] -= x; rest -= x; if (rest <= 0) break; } } }
    double pw[MAXN + 1]; for (int d = 0; d <= MAXN; d++) pw[d] = pow(a[3], d);
    for (int i = 0; i < n; i++) { int f = fr[i]; if (o[i] != p || f <= 0) continue; double best = 0; int bj = -1; for (int z = 0; z < nj; z++) { double v = goal[z].first * pw[m.D[i][goal[z].second]]; if (v > best) { best = v; bj = goal[z].second; } } if (bj < 0 || m.D[i][bj] <= 1) continue;
        if (i == base) { int h = (int)bh; if (h > 0) f -= h; } else if (thr[i]) f -= (int)(thr[i] * a[0]); if (f <= 0) continue; const int* db = m.D[bj]; int cur = db[i], nk = -1; for (int k = 0; k < m.deg[i]; k++) { int x = m.adj[i][k]; if (db[x] < cur && o[x] == p) { nk = x; cur = db[x]; } } if (nk >= 0) out.add(i, nk, f); }
}
static double roll(const GMap& m, const State& s, int me, const Orders& first, const Orders& reply, const Prm& ep, const double* W, const Prm& prm) {
    static const double ones[MAXN] = {1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1}; int en = 1 - me, H = min(4, TURNS - s.turn); State x = s; Orders a = first, b = reply; double w = 3000;
    for (int h = 0; h < H; h++) { if (h) { plan(m, x, me, W, prm, a); plan(m, x, en, ones, ep, b); } step(m, x, me == 0 ? a : b, me == 0 ? b : a); if (x.winner >= 0 && (x.owner[m.bases[0]] == 1 || x.owner[m.bases[1]] == 0)) return x.winner == me ? w : -w; w *= 0.88; }
    double d = x.pts[me] - x.pts[en]; int rem = TURNS - s.turn - H; if (rem <= 0) return d + (d > 0 ? 2000 : d < 0 ? -2000 : 0); double A[2] = {}, I[2] = {}; for (int k = 0; k < 2; k++) { uint32_t fed = flood(m, ownMask(m, x, k), m.bases[k]); for (int i = 0; i < m.n; i++) if (x.owner[i] == k) { if (fed >> i & 1) { I[k] += m.value[i]; A[k] += x.troops[i]; } else A[k] += x.troops[i] * 0.4; } }
    int Tm = min(rem, 12); return d + Tm * (I[me] - I[en]) + (A[me] - A[en]) * Tm * 0.27;
}
static void act(const GMap& m, const State& s, int me, Mem& M, Orders& out, int itEarly, int itLate) {
    int en = 1 - me, n = m.n; double ones[MAXN]; for (double& x : ones) x = 1; if (!M.init) { for (double& x : M.W) x = 1; M.init = true; M.rng.seed(m.seed * 2 + me); } auto& rng = M.rng; auto uni = [&] { return (rng() & 0xffffff) / double(0x1000000); };
    if (M.has) { double tot = 1; for (int i = 0; i < n; i++) tot += s.troops[i]; for (int k = 0; k < 6; k++) { State x = M.prev; step(m, x, me == 0 ? M.mine : M.g[k], me == 0 ? M.g[k] : M.mine); double e = 0; for (int i = 0; i < n; i++) e += x.owner[i] == s.owner[i] ? abs(x.troops[i] - s.troops[i]) : x.troops[i] + s.troops[i]; if (x.winner >= 0) e += tot * 0.3; M.err[k] = 0.82 * M.err[k] + 0.18 * e / tot; } }
    for (int k = 0; k < 5; k++) plan(m, s, en, ones, MODELS[k], M.g[k]); M.g[5].k = 0; int gap = 9; for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) if (s.owner[i] == me && s.owner[j] == en) gap = min(gap, m.D[i][j]);
    int od[6]; iota(od, od + 6, 0); stable_sort(od, od + 6, [&](int a, int b) { return M.err[a] < M.err[b]; }); struct R { const Orders* g; Prm p; double e; }; vector<R> reps; vector<vector<array<int, 3>>> seen;
    for (int k : od) { vector<array<int, 3>> v; for (int z = 0; z < M.g[k].k; z++) v.push_back({M.g[k].o[z].s, M.g[k].o[z].d, M.g[k].o[z].n}); sort(v.begin(), v.end()); if (find(seen.begin(), seen.end(), v) != seen.end()) continue; seen.push_back(v); reps.push_back({&M.g[k], k < 5 ? MODELS[k] : DEF, M.err[k]}); if ((int)reps.size() >= (gap > 3 ? 1 : 3)) break; }
    int nr = reps.size(); double wt[3], tot = 0; for (int k = 0; k < nr; k++) { wt[k] = max(0.12, exp((reps[0].e - reps[k].e) / 0.06)); tot += wt[k]; } for (int k = 0; k < nr; k++) wt[k] /= tot; double ref[3] = {};
    auto score = [&](const Orders& f, const double* W, const Prm& p, bool keep, double* xs) { double z = 0, lo = 1e18, off = 0; for (int k = 0; k < nr; k++) { double x = roll(m, s, me, f, *reps[k].g, reps[k].p, W, p); xs[k] = x; z += x * wt[k]; lo = min(lo, x); if (!keep) { off += (x - ref[k]) * wt[k]; if (off < -40 && k + 1 < nr) return -1e18; } } return 0.75 * z + 0.25 * lo; };
    double W[MAXN]; memcpy(W, M.W, sizeof W); Prm prm = M.prm; Orders bf; plan(m, s, me, W, prm, bf); double best = score(bf, W, prm, true, ref); vector<int> pool, near, srcs; uint32_t mine = ownMask(m, s, me), nm = 0; for (int j = 0; j < n; j++) if (s.owner[j] != me && (m.am[j] & mine)) { near.push_back(j); nm |= 1u << j; } for (int k = 0; k < 3; k++) for (int j : near) pool.push_back(j); for (int j = 0; j < n; j++) if (s.owner[j] != me && !(nm >> j & 1) && (m.am[j] & nm)) pool.push_back(j); for (int i = 0; i < n; i++) if (s.owner[i] == me && s.troops[i] > 0) srcs.push_back(i);
    auto mutate = [&](Prm p) { static const double V[5][4] = {{0, 0.3, 0.6, 1}, {0, 0.3, 0.5, 1}, {0.5, 1, 1.6, 2.5}, {0.5, 0.6, 0.72, 0.85}, {0, 0.3, 0.6, 1}}; int k = rng() % 5; p[k] = V[k][rng() % 4]; return p; }; static const Prm ST[4] = {DEF, mk(0, 0.2, 1.6, 0.72, 0.3), mk(1, 1, 0.8, 0.72, 1), mk(0.3, 0.5, 1, 0.6, 0.6)}; int iters = s.turn < 35 ? itEarly : itLate;
    for (int it = 0; it < iters; it++) { double W2[MAXN]; memcpy(W2, W, sizeof W2); Prm p2 = prm; Orders f2; if (it < 4) { memcpy(W2, ones, sizeof W2); p2 = ST[it]; plan(m, s, me, W2, p2, f2); }
        else { double u = uni(); if (u < 0.55 && !pool.empty()) { static const int cnt[4] = {1, 1, 2, 3}; static const double wv[5] = {0.15, 0.4, 1, 2, 5}; for (int c = cnt[rng() % 4]; c--;) W2[pool[rng() % pool.size()]] = wv[rng() % 5]; if (uni() < 0.3) p2 = mutate(prm); plan(m, s, me, W2, p2, f2); } else if (u < 0.65) { p2 = mutate(prm); plan(m, s, me, W2, p2, f2); }
            else { if (srcs.empty()) continue; int i = srcs[rng() % srcs.size()], t = s.troops[i]; f2.k = 0; for (int k = 0; k < bf.k; k++) if (bf.o[k].s != i) f2.o[f2.k++] = bf.o[k]; double v = uni(); if (v < 0.25) { if (f2.k == bf.k) continue; } else { int j = m.adj[i][rng() % m.deg[i]]; if (v < 0.7) f2.add(i, j, t); else if (s.owner[j] != me) f2.add(i, j, s.troops[j] + 1 < t ? s.troops[j] + 1 : t); else { if (t / 2 <= 0) continue; f2.add(i, j, t / 2); } } } }
        double xs[3]; double v = score(f2, W2, p2, false, xs); if (v > best + 1e-6) { best = v; memcpy(ref, xs, sizeof(double) * nr); bf = f2; memcpy(W, W2, sizeof W); prm = p2; } }
    memcpy(M.W, W, sizeof W); M.prm = prm; M.prev = s; M.mine = bf; M.has = true; out = bf;
}
}  // namespace alpha
