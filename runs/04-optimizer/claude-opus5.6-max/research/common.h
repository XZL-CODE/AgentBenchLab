// Shared instance model for the offline research tools (never shipped with solve.py).
#pragma once
#include <bits/stdc++.h>
using namespace std;

static const int MAXN = 150, MAXS = 6, MAXV = MAXN + MAXS + 1, INF = 1 << 28;

struct Inst {
    int seed, ns, S, n, END;
    int D[16][16];
    int start[MAXS], cap[MAXS], cost[MAXS];
    int o[MAXN], d[MAXN], mass[MAXN], ready[MAXV], due[MAXN], rew[MAXV], trip[MAXV], L[MAXV];
    int E[MAXV][MAXV];          // empty distance dest(i) -> origin(j)
    int T[MAXV][MAXV];          // load time of i -> arrival at origin(j)
    int G[MAXS][MAXV][MAXV];    // gain of serving j straight after i with ship s
};

inline vector<Inst> load(const char* path) {
    FILE* f = fopen(path, "r");
    if (!f) { perror(path); exit(1); }
    int cnt; if (fscanf(f, "%d", &cnt) != 1) exit(1);
    vector<Inst> v(cnt);
    for (auto& I : v) {
        if (fscanf(f, "%d %d %d %d", &I.seed, &I.ns, &I.S, &I.n) != 4) exit(1);
        vector<int> x(I.ns), y(I.ns);
        for (int i = 0; i < I.ns; i++) if (fscanf(f, "%d %d", &x[i], &y[i]) != 2) exit(1);
        for (int i = 0; i < I.ns; i++) for (int j = 0; j < I.ns; j++) I.D[i][j] = abs(x[i]-x[j]) + abs(y[i]-y[j]);
        for (int s = 0; s < I.S; s++) if (fscanf(f, "%d %d %d", &I.start[s], &I.cap[s], &I.cost[s]) != 3) exit(1);
        for (int k = 0; k < I.n; k++) {
            if (fscanf(f, "%d %d %d %d %d %d", &I.o[k], &I.d[k], &I.mass[k], &I.ready[k], &I.due[k], &I.rew[k]) != 6) exit(1);
            I.trip[k] = I.D[I.o[k]][I.d[k]]; I.L[k] = I.due[k] - I.trip[k];
        }
        I.END = I.n + I.S;
        for (int v = I.n; v <= I.END; v++) { I.ready[v] = 0; I.trip[v] = 0; I.rew[v] = 0; I.L[v] = v == I.END ? INF : 0; }
        for (int i = 0; i <= I.END; i++) for (int j = 0; j <= I.END; j++) {
            int e = 0;
            if (j < I.n && i != I.END) e = I.D[i < I.n ? I.d[i] : I.start[i - I.n]][I.o[j]];
            I.E[i][j] = e; I.T[i][j] = I.trip[i] + e;
            for (int s = 0; s < I.S; s++) I.G[s][i][j] = j < I.n ? I.rew[j] - I.cost[s] * (e + I.trip[j]) : 0;
        }
    }
    fclose(f);
    return v;
}

struct Rng { // xoshiro-ish small generator
    uint64_t s;
    explicit Rng(uint64_t x) : s(x * 0x9E3779B97F4A7C15ull + 0x1234567) {}
    uint64_t next() { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return s * 0x2545F4914F6CDD1Dull; }
    int below(int n) { return (int)(((next() >> 32) * (uint64_t)n) >> 32); }
    double unit() { return (next() >> 11) * (1.0 / 9007199254740992.0); }
};

typedef vector<vector<int>> Routes;

inline int evaluate(const Inst& I, const Routes& R) { // independent recomputation, -1 when illegal
    vector<char> used(I.n, 0); int tot = 0;
    for (int s = 0; s < I.S; s++) {
        int pos = I.start[s], t = 0;
        for (int k : R[s]) {
            if (used[k] || I.mass[k] > I.cap[s]) return -1;
            used[k] = 1;
            int e = I.D[pos][I.o[k]];
            t = max(t + e, I.ready[k]) + I.trip[k];
            if (t > I.due[k]) return -1;
            tot += I.rew[k] - I.cost[s] * (e + I.trip[k]); pos = I.d[k];
        }
    }
    return tot;
}
