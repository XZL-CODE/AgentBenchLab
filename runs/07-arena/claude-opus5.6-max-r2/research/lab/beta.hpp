// 陪练 beta（子 Agent 独立写的 bot）的 C++ 移植，仅作大规模测试的外部对手。与 rivals/beta/main.py 逐行对应，忽略其时间限制。
#pragma once
#include "game.hpp"
namespace beta {
struct Par { double H = 22, rho = 0.55, contest = 0.7, unlock = 0.3, wait = 1.0, pmin = 0.45, foc = 0.5, dc = 6, nfront = 0.6, km = 2, hw = 0.9, nfe = 1, nfa = 1, cw = 0.7, fd = 0.8, fs = 12, eh = 14, c1 = 1, c2 = 0.2, wmin = 0.35, bq = 60, uf = 0.5, b2 = 1.5, dn = 8, cutw = 1; int tmax = 14, ht = 4, kt = 5, hc = 40; };
struct Mem { bool has = false; State last; Orders mine, reps[4]; double fit[4] = {0, 0, 0, 0}; };
struct Geo { int order[MAXN][MAXN]; vector<int> ring[2]; };
static const Geo& geo(const GMap& m) {
    static thread_local map<const GMap*, Geo> cache; auto it = cache.find(&m); if (it != cache.end()) return it->second;
    Geo g; for (int k = 0; k < m.n; k++) { iota(g.order[k], g.order[k] + m.n, 0); stable_sort(g.order[k], g.order[k] + m.n, [&](int a, int b) { return m.D[k][a] < m.D[k][b]; }); }
    for (int p = 0; p < 2; p++) for (int i = 0; i < m.n; i++) if (m.D[m.bases[p]][i] > 0 && m.D[m.bases[p]][i] <= 2) g.ring[p].push_back(i);
    return cache[&m] = g;
}
struct Flow { int k = 0; Ord o[256]; int at[MAXN][MAXN]; Flow() { memset(at, -1, sizeof at); } int& ref(int a, int b) { int& z = at[a][b]; if (z < 0) { z = k; o[k++] = {a, b, 0}; } return o[z].n; } };
struct PO { int k = 0; int v[MAXN], d[MAXN], nx[MAXN]; };
static void pathOrder(const GMap& m, int j, uint32_t own, PO& r) {
    r.k = 0; uint32_t seen = 1u << j; int q[MAXN + 1], dq[MAXN + 1], h = 0, t = 0; q[t] = j; dq[t++] = 0;
    while (h < t) { int u = q[h], d = dq[h++]; for (int z = 0; z < m.deg[u]; z++) { int v = m.adj[u][z]; if (!(seen >> v & 1) && (own >> v & 1)) { seen |= 1u << v; q[t] = v; dq[t++] = d + 1; r.v[r.k] = v; r.d[r.k] = d + 1; r.nx[r.k++] = u; } } }
}
static void cuts(const GMap& m, int base, uint32_t own, uint32_t fed, const int* T, int* cv, int* ct) {
    for (int i = 0; i < m.n; i++) { cv[i] = ct[i] = 0; if ((fed >> i & 1) && i != base) { uint32_t rest = flood(m, own & ~(1u << i), base), lost = fed & ~rest & ~(1u << i); for (; lost; lost &= lost - 1) { int x = __builtin_ctz(lost); cv[i] += m.value[x]; ct[i] += T[x]; } } }
}
static void inflow(const GMap& m, int target, const int* o, const int* T, int side, int* by) {
    const Geo& g = geo(m); int cost[MAXN] = {}; const int* d = m.D[target]; for (int i = 0; i < 12; i++) by[i] = 0;
    for (int z = 0; z < m.n; z++) { int i = g.order[target][z]; if (i != target) { int c = 1 << 20; for (int k = 0; k < m.deg[i]; k++) { int u = m.adj[i][k]; if (d[u] < d[i]) c = min(c, cost[u] + (o[u] == -1 && u != target ? T[u] : 0)); } cost[i] = c; }
        if (o[i] == side) { int x = T[i] - cost[i]; if (x > 0) by[min(d[i], 11)] += x; } }
}
struct NP { double be; int t, nd; };
static bool neutralPlan(const GMap& m, int j, const PO& od, const int* fr, const int* T, const int* en1, uint32_t fed, int left, const Par& P, NP& r) {
    int g = T[j], nd = g + 1 + (int)(P.contest * en1[j]), t = 1, tm = min(P.tmax, left);
    for (;; t++) { if (t > tm) return false; int F = 0; for (int z = 0; z < od.k; z++) { if (od.d[z] > t) break; F += fr[od.v[z]]; if (fed >> od.v[z] & 1) F += m.value[od.v[z]] * (t - od.d[z]); } if (F >= nd) break; }
    double u = 0; for (int z = 0; z < m.deg[j]; z++) { int k = m.adj[j][z]; u = max(u, m.value[k] / (T[k] + 4.0)); }
    r.be = t * P.wait + (g + 1) / (m.value[j] + P.unlock * u * 10); r.t = t; r.nd = nd; return true;
}
static void plan(const GMap& m, const State& s, int me, const Par& P, Orders& out) {
    const int n = m.n, opp = 1 - me; const int *o = s.owner, *T = s.troops; int left = TURNS - s.turn, base = m.bases[me], eb = m.bases[opp];
    out.k = 0; uint32_t own = ownMask(m, s, me), en = ownMask(m, s, opp); if (!own) return;
    uint32_t fed = flood(m, own, base), efed = flood(m, en, eb); int en1[MAXN] = {}, my1[MAXN] = {};
    for (int i = 0; i < n; i++) if (T[i] && o[i] >= 0) for (int k = 0; k < m.deg[i]; k++) (o[i] == opp ? en1 : my1)[m.adj[i][k]] += T[i];
    int cv[MAXN], ct[MAXN], ecv[MAXN], ect[MAXN]; cuts(m, base, own, fed, T, cv, ct); cuts(m, eb, en, efed, T, ecv, ect);
    double H = min(P.H, (double)left); static thread_local Flow fl; fl = Flow(); int av[MAXN]; for (int i = 0; i < n; i++) av[i] = o[i] == me ? T[i] : 0;
    auto send = [&](int a, int b, double kk) -> int { int k = (int)min(kk, (double)av[a]); if (k > 0) { av[a] -= k; fl.ref(a, b) += k; } return k; };
    auto finish = [&] { for (int z = 0; z < fl.k; z++) if (fl.o[z].n > 0) out.add(fl.o[z].s, fl.o[z].d, fl.o[z].n); };
    if (my1[eb] > T[eb] + en1[eb] && o[eb] == opp) { for (int k = 0; k < m.deg[eb]; k++) { int a = m.adj[eb][k]; if (o[a] == me) send(a, eb, av[a]); } finish(); return; }
    int ebin[12], myk[12], enk[12], myb[12]; inflow(m, base, o, T, opp, ebin); inflow(m, eb, o, T, me, myk); inflow(m, eb, o, T, opp, enk); inflow(m, base, o, T, me, myb);
    if (o[eb] == opp) { int a = 0, b = 0; for (int t = 0; t <= P.kt; t++) { a += myk[t]; b += enk[t];
        if (t && a > b + m.value[eb] * (t - 1) + P.km && a > 0) { int x = 0; bool ok = true; for (int u = 0; u <= t; u++) { x += ebin[u]; if (x > T[base] + m.value[base] * max(0, u - 1)) ok = false; }
            if (ok) { const int* de = m.D[eb]; for (int i = 0; i < n; i++) if (o[i] == me && de[i] > 0 && de[i] <= t && i != base) { int nx = -1, bk = 0; for (int z = 0; z < m.deg[i]; z++) { int k = m.adj[i][z]; if (de[k] >= de[i]) continue; int c = (o[k] != me ? T[k] : 0) * 64 + k; if (nx < 0 || c < bk) { nx = k; bk = c; } } send(i, nx, av[i]); } break; } } } }
    int need[MAXN] = {}; for (int i = 0; i < n; i++) if (o[i] == me) need[i] = min(T[i], (int)(en1[i] * P.nfa + 0.99));
    int b2 = 0, nbt = 0; for (int e = 0; e < n; e++) if (o[e] == opp && m.D[base][e] == 2) b2 += T[e]; for (int z = 0; z < m.deg[base]; z++) if (o[m.adj[base][z]] == me) nbt += T[m.adj[base][z]];
    need[base] = max(en1[base], en1[base] + b2 - nbt - m.value[base]); int d = need[base] - T[base];
    if (d > 0) { vector<int> hs; for (int z = 0; z < m.deg[base]; z++) { int k = m.adj[base][z]; if (o[k] == me && av[k] > 0) hs.push_back(k); }
        stable_sort(hs.begin(), hs.end(), [&](int a, int b) { double x = need[a] * 1.0 / av[a], y = need[b] * 1.0 / av[b]; return x != y ? x < y : av[a] > av[b]; }); for (int k : hs) { if (d <= 0) break; d -= send(k, base, min(d, av[k])); } need[base] = T[base]; }
    struct Att { double sc, p, gain; int j, F; }; vector<Att> att;
    for (int j = 0; j < n; j++) { if (o[j] != opp) continue; int D = T[j], R = en1[j], F = 0; bool any = false; for (int z = 0; z < m.deg[j]; z++) { int a = m.adj[j][z]; if (o[a] == me && av[a] > 0) { int nd = need[a] - D, f = av[a] - max(nd, 0); if (f > 0) { any = true; F += f; } } } if (!any) continue;
        double gain; if (j == eb) gain = 60.0 + 4 * H; else { gain = (2 * m.value[j] + P.cutw * ecv[j]) * H + 0.3 * ect[j]; if (!(efed >> j & 1)) gain = m.value[j] * H; }
        double p = F > D + R ? 1.0 : F > D ? (F - D) / (F - D + P.rho * R + 0.01) : 0.0; att.push_back({p * gain / (D + P.dc), p, gain, j, F}); }
    sort(att.begin(), att.end(), [](const Att& a, const Att& b) { return tie(a.sc, a.p, a.gain, a.j) > tie(b.sc, b.p, b.gain, b.j); }); uint32_t hit = 0;
    for (auto& A : att) { if (A.p < P.pmin) continue; int j = A.j, D = T[j], R = en1[j], F = 0; vector<pair<int, int>> src; for (int z = 0; z < m.deg[j]; z++) { int a = m.adj[j][z]; if (o[a] == me && av[a] > 0) { int nd = need[a] - D, f = av[a] - max(nd, 0); if (f > 0) { src.push_back({f, a}); F += f; } } }
        if (F <= D + R * P.rho * 0.5) continue; int want = min(F, D + R + 1 + m.value[j]); sort(src.rbegin(), src.rend()); for (auto& [f, a] : src) { int k = send(a, j, min(f, want)); need[a] = max(0, need[a] - D); want -= k; if (want <= 0) break; } hit |= 1u << j; }
    vector<int> mine; for (int i = 0; i < n; i++) if (o[i] == me) mine.push_back(i); vector<int> ms = mine; stable_sort(ms.begin(), ms.end(), [&](int a, int b) { return 2 * m.value[a] + cv[a] > 2 * m.value[b] + cv[b]; });
    for (int i : ms) { if (i == base || !en1[i]) continue; int th = en1[i]; for (int z = 0; z < m.deg[i]; z++) if (hit >> m.adj[i][z] & 1) th -= T[m.adj[i][z]]; int dd = th - av[i]; if (dd <= 0) continue;
        vector<pair<int, int>> hs; int sum = 0; for (int z = 0; z < m.deg[i]; z++) { int k = m.adj[i][z]; if (o[k] == me && av[k] > need[k]) { hs.push_back({av[k] - need[k], k}); sum += av[k] - need[k]; } } if (sum >= dd) { sort(hs.rbegin(), hs.rend()); for (auto& [h, k] : hs) { dd -= send(k, i, min(h, dd)); if (dd <= 0) break; } } }
    int fr[MAXN]; for (int i = 0; i < n; i++) fr[i] = o[i] == me ? max(0, av[i] - (i == base ? need[i] : (int)(P.nfe * need[i] + 0.99))) : 0;
    struct Cn { double be; int j; }; vector<Cn> cand; static thread_local PO od[MAXN];
    for (int j = 0; j < n; j++) { if (o[j] != -1 || !(m.am[j] & own)) continue; pathOrder(m, j, own, od[j]); NP r; if (neutralPlan(m, j, od[j], fr, T, en1, fed, left, P, r)) cand.push_back({r.be, j}); }
    stable_sort(cand.begin(), cand.end(), [](const Cn& a, const Cn& b) { return a.be < b.be; });
    for (auto& c : cand) { NP r; const PO& q = od[c.j]; if (!neutralPlan(m, c.j, q, fr, T, en1, fed, left, P, r)) continue; int nd = r.nd; for (int z = 0; z < q.k; z++) { if (nd <= 0) break; int a = q.v[z], dd = q.d[z]; if (dd > r.t || fr[a] <= 0) continue; int k = min(fr[a], nd); nd -= k; fr[a] -= k; if (dd > 1 || r.t == 1) send(a, q.nx[z], k); } }
    vector<pair<double, int>> goals; for (auto& A : att) { int sh = hit >> A.j & 1 ? 1 : max(1, T[A.j] + en1[A.j] + 1 - A.F); goals.push_back({A.gain / (sh + P.dn), A.j}); }
    for (int j = 0; j < n; j++) if (o[j] == -1 && (m.am[j] & own)) goals.push_back({P.nfront * m.value[j] * H / (T[j] + 8.0), j});
    if (!goals.empty()) { double bw[MAXN]; int bn[MAXN]; for (int i = 0; i < n; i++) { bw[i] = -1; bn[i] = -1; } PO q; for (auto& [g, j] : goals) { pathOrder(m, j, own, q); for (int z = 0; z < q.k; z++) { double w = g * pow(P.foc, q.d[z]); if (w > bw[q.v[z]]) { bw[q.v[z]] = w; bn[q.v[z]] = q.d[z] > 1 ? q.nx[z] : -1; } } } for (int a : mine) if (fr[a] > 0 && bn[a] >= 0) send(a, bn[a], fr[a]); }
    // guard_base
    const int* db = m.D[base]; const Geo& G = geo(m); int cum[12], x = 0; for (int t = 0; t < 12; t++) { x += ebin[t]; cum[t] = x; }
    for (int t = 1; t <= P.ht; t++) { double want = cum[t + 1] * (t <= 1 ? 1.0 : P.hw); if (want <= 0) continue; int have = 0; for (int i = 0; i < n; i++) if (db[i] <= t && o[i] == me) have += av[i]; for (int z = 0; z < fl.k; z++) if (db[fl.o[z].d] <= t) have += fl.o[z].n; have += m.value[base]; double lack = want - have; if (lack <= 0) continue;
        vector<Ord> sn(fl.o, fl.o + fl.k); stable_sort(sn.begin(), sn.end(), [&](const Ord& a, const Ord& b) { int x = db[a.d] - db[a.s] <= 0, y = db[b.d] - db[b.s] <= 0; return x != y ? x < y : a.n < b.n; });
        for (auto& e : sn) { if (lack <= 0) break; int a = e.s, b = e.d, k = e.n; if (db[b] <= t || k <= 0) continue; if (db[a] <= t) { int y = (int)min((double)k, lack + 0.999); fl.ref(a, b) -= y; av[a] += y; lack -= y; } else { int u = -1; for (int z = 0; z < m.deg[a]; z++) { int c = m.adj[a][z]; if (db[c] < db[a] && (own >> c & 1) && (u < 0 || db[c] < db[u])) u = c; } if (u >= 0 && db[a] == t + 1) { int y = (int)min((double)k, lack + 0.999); fl.ref(a, b) -= y; fl.ref(a, u) += y; lack -= y; } } }
        for (int z = 0; z < n; z++) { int a = G.order[base][z]; if (lack <= 0) break; if (o[a] == me && av[a] > 0 && db[a] > t) { int u = -1; for (int y = 0; y < m.deg[a] && u < 0; y++) { int c = m.adj[a][y]; if (db[c] < db[a] && (own >> c & 1)) u = c; } if (u >= 0) { int y = (int)min((double)av[a], lack + 0.999); av[a] -= y; fl.ref(a, u) += y; lack -= y; } } } }
    finish();
}
// 一回合战斗结算（补给之前）
static void sim(const GMap& m, const int* o0, const int* T0, int me, const Orders& mine, const Orders& foes, int* o, int* T) {
    int opp = 1 - me; static thread_local int f[2][MAXN][MAXN]; memcpy(o, o0, sizeof(int) * m.n); memcpy(T, T0, sizeof(int) * m.n); const Orders* os[2] = {&mine, &foes};
    for (int p = 0; p < 2; p++) for (int k = 0; k < os[p]->k; k++) { auto& e = os[p]->o[k]; T[e.s] -= e.n; f[p][e.s][e.d] += e.n; }
    for (int k = 0; k < mine.k; k++) { auto& e = mine.o[k]; int &a = f[0][e.s][e.d], &b = f[1][e.d][e.s]; int x = min(a, b); a -= x; b -= x; }
    int in[2][MAXN] = {}; for (int p = 0; p < 2; p++) for (int k = 0; k < os[p]->k; k++) { auto& e = os[p]->o[k]; int& x = f[p][e.s][e.d]; in[p][e.d] += x; x = 0; }
    for (int i = 0; i < m.n; i++) { int x = in[0][i], y = in[1][i], z = 0; if (!x && !y) continue; if (o[i] == me) x += T[i]; else if (o[i] == opp) y += T[i]; else z = T[i];
        if (x > y && x > z) { o[i] = me; T[i] = x - max(y, z); } else if (y > x && y > z) { o[i] = opp; T[i] = y - max(x, z); } else if (z > x && z > y) T[i] = z - max(x, y); else T[i] = 0; }
}
static double score(const GMap& m, const State& s, int me, const Orders& mine, const Orders& foes, const double* wm, const double* we, const Par& P) {
    int o[MAXN], T[MAXN], opp = 1 - me, n = m.n, base = m.bases[me], eb = m.bases[opp]; sim(m, s.owner, s.troops, me, mine, foes, o, T); bool la = o[base] == opp, lb = o[eb] == me;
    if (la || lb) { if (la && lb) return s.pts[me] > s.pts[opp] ? 5000 : -5000; return la ? -10000 : 10000; }
    uint32_t own = 0, en = 0; for (int i = 0; i < n; i++) { if (o[i] == me) own |= 1u << i; else if (o[i] == opp) en |= 1u << i; } uint32_t fed = flood(m, own, base), efed = flood(m, en, eb); int left = TURNS - s.turn - 1; double H = min(P.eh, (double)left), tw = min(1.0, left / 12.0), sc = 0; int near[MAXN] = {}, far[MAXN] = {};
    for (int i = 0; i < n; i++) { if (o[i] < 0) continue; bool mn = o[i] == me; double sg = mn ? 1 : -1; if ((mn ? fed : efed) >> i & 1) { sc += sg * (m.value[i] * (H + 1) + T[i] * tw); if (T[i] < 40) T[i] += m.value[i]; } else sc += sg * T[i] * tw * P.uf; for (int k = 0; k < m.deg[i]; k++) (mn ? near : far)[m.adj[i][k]] += T[i]; }
    for (int i = 0; i < n; i++) { if (o[i] == me) { int e = far[i]; if (e > T[i]) { double x = e > T[i] + near[i] ? P.c1 : P.c2; sc -= i == base ? P.bq * 4 * x : x * wm[i] * H; } } else if (o[i] == opp) { int e = near[i]; if (e > T[i]) { double x = e > T[i] + far[i] ? P.c1 : P.c2; sc += i == eb ? P.bq * 4 * x : x * we[i] * H; } }
        else { int x = near[i], y = far[i]; if (x > T[i] && x > y) sc += P.c2 * m.value[i] * H; else if (y > T[i] && y > x) sc -= P.c2 * m.value[i] * H; } }
    const Geo& g = geo(m); int x = 0, u = 0; for (int i : g.ring[me]) if (o[i] == opp) x += T[i]; for (int i : g.ring[opp]) if (o[i] == me) u += T[i];
    int y = T[base] + near[base] + m.value[base] - x; if (y < 0) sc += P.b2 * max(y, -25); int v = T[eb] + far[eb] + m.value[eb] - u; if (v < 0) sc -= P.b2 * max(v, -25); return sc;
}
static void act(const GMap& m, const State& s, int me, Mem& M, Orders& out) {
    static const Par P; int opp = 1 - me, n = m.n; double wm[MAXN], we[MAXN]; { uint32_t own = ownMask(m, s, me), en = ownMask(m, s, opp); int cv[MAXN], ct[MAXN], ce[MAXN]; cuts(m, m.bases[me], own, flood(m, own, m.bases[me]), s.troops, cv, ct); cuts(m, m.bases[opp], en, flood(m, en, m.bases[opp]), s.troops, ce, ct); for (int i = 0; i < n; i++) { wm[i] = m.value[i] + P.cw * cv[i]; we[i] = m.value[i] + P.cw * ce[i]; } }
    if (M.has) for (int x = 0; x < 4; x++) { int o1[MAXN], t1[MAXN]; sim(m, M.last.owner, M.last.troops, me, M.mine, M.reps[x], o1, t1); int e = 0; for (int i = 0; i < n; i++) { int f = o1[i] == me ? t1[i] : o1[i] >= 0 ? -t1[i] : 0, g = s.troops[i] ? s.troops[i] - m.value[i] : 0; g = s.owner[i] == me ? g : s.owner[i] >= 0 ? -g : 0; e += abs(f - g); } M.fit[x] = P.fd * M.fit[x] + e; }
    Orders* R = M.reps; { Par q = P; plan(m, s, opp, q, R[0]); q = P; q.pmin = 0.9; plan(m, s, opp, q, R[1]); q = P; q.nfa = q.nfe = 0; q.pmin = 0.1; q.ht = 0; plan(m, s, opp, q, R[2]); R[3].k = 0; }
    double lo = *min_element(M.fit, M.fit + 4), ws[4], tot = 0; for (int x = 0; x < 4; x++) { ws[x] = pow(2.0, -(M.fit[x] - lo) / P.fs) + 0.08; tot += ws[x]; } for (double& w : ws) w /= tot;
    auto val = [&](const Orders& c) { double a = 0, mn = 1e18; for (int x = 0; x < 4; x++) { double v = score(m, s, me, c, R[x], wm, we, P); a += v * ws[x]; mn = min(mn, v); } return (1 - P.wmin) * a + P.wmin * mn; };
    static const vector<Par> VS = [] { vector<Par> v(9); v[1].pmin = 0.9; v[2].pmin = 0.2; v[2].nfa = 0.5; v[3].nfe = 0; v[4].nfe = 0; v[4].pmin = 0.9; v[5].ht = 0; v[6].nfa = v[6].nfe = 0; v[6].pmin = 0.1; v[6].ht = 0; v[7].foc = 0.8; v[8].contest = 1.3; v[8].foc = 0.35; return v; }();
    Orders best, c; double z = -1e18; for (size_t i = 0; i <= VS.size(); i++) { if (i < VS.size()) plan(m, s, me, VS[i], c); else c.k = 0; double q = val(c); if (i == 0 || q > z + 1e-9) { z = q; best = c; } }
    // refine：逐据点修正
    int cur[MAXN][4][2], cn[MAXN] = {}; for (int k = 0; k < best.k; k++) { auto& e = best.o[k]; if (cn[e.s] < 4) { cur[e.s][cn[e.s]][0] = e.d; cur[e.s][cn[e.s]++][1] = e.n; } }
    int hot[MAXN] = {}; vector<int> nodes; for (int i = 0; i < n; i++) if (s.owner[i] == me && s.troops[i] > 0) { nodes.push_back(i); for (int k = 0; k < m.deg[i]; k++) if (s.owner[m.adj[i][k]] == opp) hot[i] += s.troops[m.adj[i][k]]; }
    stable_sort(nodes.begin(), nodes.end(), [&](int a, int b) { int x = hot[a] > 0, y = hot[b] > 0; return x != y ? x > y : s.troops[a] > s.troops[b]; }); int budget = P.hc;
    for (int a : nodes) { int on = cn[a], od[4][2]; memcpy(od, cur[a], sizeof od); vector<pair<int, int>> alts{{-1, 0}}; int Ta = s.troops[a]; for (int k = 0; k < m.deg[a]; k++) { int b = m.adj[a][k], Tb = s.troops[b]; alts.push_back({b, Ta}); if (hot[a] && s.owner[b] != me && Ta > Tb + 1) alts.push_back({b, Tb + 1 + (Ta - Tb - 1) / 2}); if (hot[a] && s.owner[b] == me && Ta > 3) alts.push_back({b, Ta / 2}); }
        int bi = -2; for (size_t q = 0; q < alts.size(); q++) { auto [b, k] = alts[q]; if ((b < 0 && on == 0) || (b >= 0 && on == 1 && od[0][0] == b && od[0][1] == k)) continue; if (budget <= 0) break; budget--; cn[a] = b < 0 ? 0 : 1; cur[a][0][0] = b; cur[a][0][1] = k; c.k = 0; for (int i = 0; i < n; i++) for (int y = 0; y < cn[i]; y++) if (cur[i][y][1] > 0) c.add(i, cur[i][y][0], cur[i][y][1]); double v = val(c); if (v > z + 0.5) { z = v; bi = q; } }
        if (bi >= 0) { cn[a] = alts[bi].first < 0 ? 0 : 1; cur[a][0][0] = alts[bi].first; cur[a][0][1] = alts[bi].second; } else { cn[a] = on; memcpy(cur[a], od, sizeof od); } if (budget <= 0) break; }
    out.k = 0; for (int i = 0; i < n; i++) for (int y = 0; y < cn[i]; y++) if (cur[i][y][1] > 0) out.add(i, cur[i][y][0], cur[i][y][1]);
    M.last = s; M.mine = out; M.has = true;
}
}  // namespace beta
