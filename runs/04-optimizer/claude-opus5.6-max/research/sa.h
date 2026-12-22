// Simulated annealing over routes with O(1) feasibility via earliest/latest load times.
#pragma once
#include "common.h"

struct Params { double T0 = 40, T1 = 3; double ptail = 0.1; int mode = 0; double prem = 0.0; double pchain = 0.0; };

struct Sol {
    const Inst* I;
    int m[MAXS];
    int r[MAXS][MAXN], p[MAXS][MAXN], q[MAXS][MAXN], CR[MAXS][MAXN], CD[MAXS][MAXN], MM[MAXS][MAXN];
    int ship[MAXN], pos[MAXN];
    int profit;
    void init(const Inst& in) {
        I = &in; profit = 0; fill(ship, ship + MAXN, -1);
        for (int s = 0; s < in.S; s++) { m[s] = 0; r[s][0] = in.n + s; r[s][1] = in.END; rebuild(s); }
    }
    void rebuild(int s) {
        const Inst& in = *I; int M = m[s]; int* R = r[s];
        p[s][0] = 0; CR[s][0] = CD[s][0] = 0;
        for (int i = 1; i <= M; i++) {
            int a = R[i-1], b = R[i];
            p[s][i] = max(in.ready[b], p[s][i-1] + in.T[a][b]);
            CR[s][i] = CR[s][i-1] + in.rew[b]; CD[s][i] = CD[s][i-1] + in.E[a][b] + in.trip[b];
            ship[b] = s; pos[b] = i;
        }
        CR[s][M+1] = CR[s][M]; CD[s][M+1] = CD[s][M]; p[s][M+1] = INF;
        q[s][M+1] = INF; MM[s][M+1] = 0;
        for (int i = M; i >= 1; i--) {
            q[s][i] = min(in.L[R[i]], q[s][i+1] - in.T[R[i]][R[i+1]]);
            MM[s][i] = max(MM[s][i+1], in.mass[R[i]]);
        }
    }
    int gain(int s, int i, int k) const { return CR[s][k] - CR[s][i] - I->cost[s] * (CD[s][k] - CD[s][i]); }
    // best way to place j on ship s, returns delta and the surviving neighbours (i,k)
    int bestInsert(int s, int j, int& bi, int& bk) const {
        const Inst& in = *I; const int* R = r[s]; const int* P = p[s]; const int* Q = q[s];
        int Lj = in.L[j], best = -INF;
        int i = int(upper_bound(P, P + m[s] + 1, Lj) - P) - 1;
        for (; i >= 0; i--) {
            int arr = P[i] + in.T[R[i]][j];
            if (arr > Lj) continue;
            int pj = max(arr, in.ready[j]);
            int k = i + 1;
            while (pj + in.T[j][R[k]] > Q[k]) k++;
            int dl = in.G[s][R[i]][j] + in.G[s][j][R[k]] - gain(s, i, k);
            // when k == END the closing edge has zero gain
            if (dl > best) { best = dl; bi = i; bk = k; }
            if (arr <= in.ready[j]) break;
        }
        return best;
    }
    int removeDelta(int j) const {
        int s = ship[j], x = pos[j]; const int* R = r[s];
        return I->G[s][R[x-1]][R[x+1]] - I->G[s][R[x-1]][j] - I->G[s][j][R[x+1]];
    }
    void doRemove(int j) {
        int s = ship[j], x = pos[j];
        for (int i = x; i <= m[s]; i++) r[s][i] = r[s][i+1];
        m[s]--; ship[j] = -1; rebuild(s);
    }
    void doInsert(int s, int j, int i, int k) { // keep 0..i, j, keep k..
        int tmp[MAXN], c = 0;
        for (int x = i + 1; x < k; x++) ship[r[s][x]] = -1;
        for (int x = k; x <= m[s] + 1; x++) tmp[c++] = r[s][x];
        r[s][i+1] = j; for (int x = 0; x < c; x++) r[s][i+2+x] = tmp[x];
        m[s] = i + 1 + c - 1; rebuild(s);
    }
    Routes routes() const {
        Routes o(I->S);
        for (int s = 0; s < I->S; s++) for (int i = 1; i <= m[s]; i++) o[s].push_back(r[s][i]);
        return o;
    }
};

inline int saRun(const Inst& in, long iters, const Params& P, Rng& g, Sol& cur, Sol& best) {
    vector<vector<int>> comp(in.n);
    for (int j = 0; j < in.n; j++) for (int s = 0; s < in.S; s++) if (in.mass[j] <= in.cap[s]) comp[j].push_back(s);
    best = cur;
    double T = P.T0; const int BL = 100; double al = pow(P.T1 / P.T0, double(BL) / iters);
    int lastEj = -1;
    for (long it = 0; it < iters; it++) {
        if (it % BL == 0 && it) T *= al;
        if (P.ptail > 0 && g.unit() < P.ptail) {
            int a = g.below(in.S), b = g.below(in.S - 1); if (b >= a) b++;
            int tau = g.below(300);
            int x = int(upper_bound(cur.p[a], cur.p[a] + cur.m[a] + 1, tau) - cur.p[a]) - 1;
            int y = int(upper_bound(cur.p[b], cur.p[b] + cur.m[b] + 1, tau) - cur.p[b]) - 1;
            const int *A = cur.r[a], *B = cur.r[b];
            int x2 = x + 1, y2 = y + 1;
            while (cur.p[a][x] + in.T[A[x]][B[y2]] > cur.q[b][y2]) y2++;
            while (cur.p[b][y] + in.T[B[y]][A[x2]] > cur.q[a][x2]) x2++;
            if (cur.MM[b][y2] > in.cap[a] || cur.MM[a][x2] > in.cap[b]) continue;
            if (x == cur.m[a] && y == cur.m[b]) continue;
            // suffix values under the other ship's cost
            auto suf = [&](int s, int from, int c) { // value of edges after 'from' on route s with cost c
                return (cur.CR[s][cur.m[s]+1] - cur.CR[s][from]) - c * (cur.CD[s][cur.m[s]+1] - cur.CD[s][from]);
            };
            int newA = in.G[a][A[x]][B[y2]] + suf(b, y2, in.cost[a]);
            int newB = in.G[b][B[y]][A[x2]] + suf(a, x2, in.cost[b]);
            int old = suf(a, x, in.cost[a]) + suf(b, y, in.cost[b]);
            int dl = newA + newB - old;
            if (dl >= 0 || g.unit() < exp(dl / T)) {
                vector<int> sa(A + x2, A + cur.m[a] + 2), sb(B + y2, B + cur.m[b] + 2);
                for (int i = x + 1; i < x2; i++) cur.ship[A[i]] = -1;
                for (int i = y + 1; i < y2; i++) cur.ship[B[i]] = -1;
                copy(sb.begin(), sb.end(), cur.r[a] + x + 1); cur.m[a] = x + (int)sb.size() - 1;
                copy(sa.begin(), sa.end(), cur.r[b] + y + 1); cur.m[b] = y + (int)sa.size() - 1;
                cur.rebuild(a); cur.rebuild(b); cur.profit += dl;
                if (cur.profit > best.profit) best = cur;
            }
            continue;
        }
        int j = g.below(in.n);
        if (lastEj >= 0 && P.pchain > 0) { if (g.unit() < P.pchain) j = lastEj; lastEj = -1; }
        int from = cur.ship[j], rd = from >= 0 ? cur.removeDelta(j) : 0;
        if (from >= 0 && P.prem > 0 && g.unit() < P.prem) {
            if (rd >= 0 || g.unit() < exp(rd / T)) { cur.doRemove(j); cur.profit += rd; if (cur.profit > best.profit) best = cur; }
            continue;
        }
        int bs = -1, bi = 0, bk = 0, bd = -INF;
        if (P.mode == 0) {
            const auto& c = comp[j]; int s = c[g.below((int)c.size())];
            if (s == from) continue;
            bd = cur.bestInsert(s, j, bi, bk); bs = s;
        } else {
            for (int s : comp[j]) if (s != from) {
                int i, k, dl = cur.bestInsert(s, j, i, k);
                if (dl > bd) { bd = dl; bs = s; bi = i; bk = k; }
            }
        }
        if (bs < 0 || bd <= -INF) continue;
        int dl = bd + rd;
        if (dl >= 0 || g.unit() < exp(dl / T)) {
            if (from >= 0) cur.doRemove(j);
            if (bk - bi > 1) lastEj = cur.r[bs][bi + 1 + g.below(bk - bi - 1)];
            cur.doInsert(bs, j, bi, bk); cur.profit += dl;
            if (cur.profit > best.profit) best = cur;
        }
    }
    return best.profit;
}
