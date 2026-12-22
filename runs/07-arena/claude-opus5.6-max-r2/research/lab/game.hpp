// 《断粮》规则的 C++ 复刻，仅用于研发阶段的大规模自对弈。与官方 engine.py 的一致性由 `lab verify` 逐步核对。
#pragma once
#include <bits/stdc++.h>
#include <thread>
#include <atomic>
#include <mutex>
using namespace std;
constexpr int MAXN = 30, TURNS = 100, CAP = 40;

struct GMap {
    int n = 0, seed = 0;
    int value[MAXN], owner0[MAXN], troops0[MAXN], bases[2];
    int deg[MAXN], adj[MAXN][MAXN], D[MAXN][MAXN];
    uint32_t am[MAXN];
};
struct State {
    int owner[MAXN], troops[MAXN], pts[2], turn, winner;  // winner: -1 未结束, 0/1, 2 平
};
struct Ord { int s, d, n; };
struct Orders {
    int k = 0;
    Ord o[200];
    void add(int s, int d, int n) { o[k++] = {s, d, n}; }
};

inline vector<GMap> loadMaps(const string& path) {
    ifstream f(path);
    if (!f) { fprintf(stderr, "cannot open %s\n", path.c_str()); exit(1); }
    int cnt; f >> cnt;
    vector<GMap> v(cnt);
    for (auto& m : v) {
        int e;
        f >> m.seed >> m.n >> e >> m.bases[0] >> m.bases[1];
        for (int i = 0; i < m.n; i++) { f >> m.value[i] >> m.owner0[i] >> m.troops0[i]; m.deg[i] = 0; m.am[i] = 0; }
        for (int k = 0; k < e; k++) {
            int a, b; f >> a >> b;
            m.adj[a][m.deg[a]++] = b; m.adj[b][m.deg[b]++] = a;
            m.am[a] |= 1u << b; m.am[b] |= 1u << a;
        }
        for (int s = 0; s < m.n; s++) {
            for (int i = 0; i < m.n; i++) m.D[s][i] = 99;
            m.D[s][s] = 0; int q[MAXN], h = 0, t = 0; q[t++] = s;
            while (h < t) { int u = q[h++]; for (int k = 0; k < m.deg[u]; k++) { int w = m.adj[u][k]; if (m.D[s][w] == 99) { m.D[s][w] = m.D[s][u] + 1; q[t++] = w; } } }
        }
    }
    return v;
}
inline State initial(const GMap& m) {
    State s;
    for (int i = 0; i < m.n; i++) { s.owner[i] = m.owner0[i]; s.troops[i] = m.troops0[i]; }
    s.pts[0] = s.pts[1] = 0; s.turn = 0; s.winner = -1;
    return s;
}
inline uint32_t flood(const GMap& m, uint32_t own, int b) {
    if (!(own >> b & 1)) return 0;
    uint32_t seen = 1u << b, fr = seen;
    while (fr) { int u = __builtin_ctz(fr); fr &= fr - 1; uint32_t nw = m.am[u] & own & ~seen; seen |= nw; fr |= nw; }
    return seen;
}
inline uint32_t ownMask(const GMap& m, const State& s, int p) {
    uint32_t o = 0;
    for (int i = 0; i < m.n; i++) if (s.owner[i] == p) o |= 1u << i;
    return o;
}
inline void step(const GMap& m, State& s, const Orders& a, const Orders& b) {
    static thread_local int fl[2][MAXN][MAXN];
    if (s.winner >= 0) return;
    const Orders* os[2] = {&a, &b};
    for (int p = 0; p < 2; p++) for (int k = 0; k < os[p]->k; k++) {
        const Ord& o = os[p]->o[k];
        s.troops[o.s] -= o.n; fl[p][o.s][o.d] += o.n;
    }
    int arr[2][MAXN] = {};
    for (int k = 0; k < a.k; k++) {
        int u = a.o[k].s, v = a.o[k].d; int& x = fl[0][u][v]; int& y = fl[1][v][u];
        if (x && y) { int d = min(x, y); x -= d; y -= d; }
    }
    for (int p = 0; p < 2; p++) for (int k = 0; k < os[p]->k; k++) {
        const Ord& o = os[p]->o[k]; int& x = fl[p][o.s][o.d]; arr[p][o.d] += x; x = 0;
    }
    for (int i = 0; i < m.n; i++) {
        if (!(arr[0][i] || arr[1][i])) continue;
        int f0 = arr[0][i], f1 = arr[1][i], fn = 0;
        if (s.owner[i] == 0) f0 += s.troops[i]; else if (s.owner[i] == 1) f1 += s.troops[i]; else fn += s.troops[i];
        int top = 0, most = f0;
        if (f1 > most) { top = 1; most = f1; }
        if (fn > most) { top = -1; most = fn; }
        int second = top == 0 ? max(f1, fn) : top == 1 ? max(f0, fn) : max(f0, f1);
        if (most == second) s.troops[i] = 0;
        else { s.troops[i] = most - second; s.owner[i] = top; }
    }
    bool l0 = s.owner[m.bases[0]] == 1, l1 = s.owner[m.bases[1]] == 0;
    s.turn++;
    if (l0 || l1) {
        if (l0 && l1) s.winner = s.pts[0] > s.pts[1] ? 0 : s.pts[1] > s.pts[0] ? 1 : 2;
        else s.winner = l0 ? 1 : 0;
        return;
    }
    uint32_t fed[2] = {flood(m, ownMask(m, s, 0), m.bases[0]), flood(m, ownMask(m, s, 1), m.bases[1])};
    for (int i = 0; i < m.n; i++) {
        int p = s.owner[i];
        if (p < 0) continue;
        if (fed[p] >> i & 1) {
            s.pts[p] += m.value[i];
            if (s.troops[i] < CAP) s.troops[i] = min(CAP, s.troops[i] + m.value[i]);
        } else {
            s.troops[i] -= (s.troops[i] + 4) / 5;
            if (s.troops[i] <= 0) { s.troops[i] = 0; s.owner[i] = -1; }
        }
    }
    if (s.turn >= TURNS) s.winner = s.pts[0] > s.pts[1] ? 0 : s.pts[1] > s.pts[0] ? 1 : 2;
}
