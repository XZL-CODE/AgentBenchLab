// 战术型静态评估：加入"下一回合会丢/能抢"的威胁特征，适合 1~3 回合的短推演。
#pragma once
#include "policy.hpp"
constexpr int YF = 26, YB = 6;
static const int YT[YB] = {7, 11, 16, 24, 45, 1000};
struct EvalY { double w[YB][YF]; bool on = false; EvalY() { memset(w, 0, sizeof w); } };
inline int ybucket(int t) { int b = 0; while (t >= YT[b]) b++; return b; }
inline void featsY(const GMap& m, const State& s, int p, double* f) {
    const int n = m.n; const int *o = s.owner, *T = s.troops; double F[2][13] = {}; int adjT[2][MAXN] = {}; uint32_t own[2] = {0, 0};
    for (int i = 0; i < n; i++) if (o[i] >= 0) { own[o[i]] |= 1u << i; if (T[i]) for (int k = 0; k < m.deg[i]; k++) adjT[o[i]][m.adj[i][k]] += T[i]; }
    uint32_t fed[2] = {flood(m, own[0], m.bases[0]), flood(m, own[1], m.bases[1])}; int Ts[2] = {}, I[2] = {};
    for (int i = 0; i < n; i++) {
        int k = o[i];
        if (k >= 0) {
            int q = 1 - k, e = adjT[q][i], fr = adjT[k][i]; bool sup = fed[k] >> i & 1; double v = m.value[i];
            if (sup) { Ts[k] += T[i]; I[k] += m.value[i]; } else { F[k][0] += T[i]; F[k][1] += v; }
            if (e > T[i]) {
                int c = 0; if (sup && i != m.bases[k]) { uint32_t rest = flood(m, own[k] & ~(1u << i), m.bases[k]); for (uint32_t x = fed[k] & ~rest & ~(1u << i); x; x &= x - 1) c += m.value[__builtin_ctz(x)]; }
                if (e > T[i] + fr) { F[k][2] += v; F[k][3] += c; } else { F[k][4] += v; F[k][5] += c; }
                if (i == m.bases[k]) F[k][6] += 1;
            }
            if (e) F[k][7] += min(T[i], e);   // 正在对峙的兵力
            if (T[i] >= CAP) F[k][8] += v;     // 满员浪费的产能
        } else {
            for (int z = 0; z < 2; z++) { int a = adjT[z][i], b = adjT[1 - z][i]; if (a > T[i] && a > b) F[z][9] += m.value[i]; if (a && !b) F[z][10] += m.value[i]; }
        }
    }
    for (int k = 0; k < 2; k++) { int b = m.bases[k], near = 0; for (int i = 0; i < n; i++) if (o[i] == 1 - k && m.D[b][i] <= 2) near += T[i]; F[k][11] = min(25, max(0, near - T[b] - adjT[k][b] - m.value[b])); int c = 0; for (int i = 0; i < n; i++) c += o[i] == k; F[k][12] = c; }
    int q = 1 - p, left = TURNS - s.turn; f[0] = Ts[p] - Ts[q]; f[1] = I[p] - I[q]; f[2] = s.pts[p] - s.pts[q]; f[3] = 10.0 * (Ts[p] - Ts[q]) / (Ts[p] + Ts[q] + 10); f[4] = 10.0 * (I[p] - I[q]) / (I[p] + I[q] + 1); f[5] = (f[2] + f[1] * left) / (10.0 + left);
    for (int j = 0; j < 13; j++) f[6 + j] = F[p][j] - F[q][j];
    // 兵力主导地位随总量放大的非线性项
    double tot = Ts[0] + Ts[1] + 10; f[19] = f[0] * abs(f[0]) / tot; f[20] = f[1] * abs(f[1]) / (I[0] + I[1] + 1.0); f[21] = (F[p][2] + F[p][3] - F[q][2] - F[q][3]) * 20.0 / tot; f[22] = f[0] * 20 / tot * 0 + (F[p][9] - F[q][9]) * 20.0 / tot; f[23] = f[24] = f[25] = 0;
}
inline double evalY(const GMap& m, const State& s, int p, const EvalY& W) {
    if (s.winner >= 0) return s.winner == 2 ? 0.5 : s.winner == p ? 1.0 + 0.001 * (TURNS - s.turn) : 0.0 - 0.001 * (TURNS - s.turn);
    double f[YF]; featsY(m, s, p, f); const double* w = W.w[ybucket(s.turn)]; double z = 0; for (int i = 0; i < YF; i++) z += w[i] * f[i]; return 1 / (1 + exp(-z));
}
