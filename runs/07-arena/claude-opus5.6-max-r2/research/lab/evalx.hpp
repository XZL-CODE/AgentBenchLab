// 扩展评估：更多局面特征，按局面所处回合分段的逻辑回归。
#pragma once
#include "policy.hpp"
constexpr int XF = 17, XB = 9;
static const int XT[XB] = {5, 8, 11, 15, 20, 27, 38, 60, 1000};  // 每段的上界（不含）
struct EvalX { double w[XB][XF]; bool on = false; double scale = 1; EvalX() { memset(w, 0, sizeof w); } };
inline int xbucket(int t) { int b = 0; while (t >= XT[b]) b++; return b; }
inline void featsX(const GMap& m, const State& s, int p, double* f) {
    const int n = m.n; const int *o = s.owner, *T = s.troops;
    int Ts[2] = {}, Tu[2] = {}, I[2] = {}, U[2] = {}, fr[2] = {}, mx[2] = {}, over[2] = {}, cnt[2] = {}, risk[2] = {}, dang[2] = {}; double siege[2] = {}, vor[2] = {}, vor2[2] = {};
    uint32_t own[2] = {0, 0}; int adjT[2][MAXN] = {};
    static const double SG[40] = {1, 1, 0.7, 0.45, 0.3, 0.2, 0.12, 0.08, 0.05, 0.03, 0.02};
    for (int i = 0; i < n; i++) if (o[i] >= 0) { own[o[i]] |= 1u << i; if (T[i]) for (int k = 0; k < m.deg[i]; k++) adjT[o[i]][m.adj[i][k]] += T[i]; }
    uint32_t fed[2] = {flood(m, own[0], m.bases[0]), flood(m, own[1], m.bases[1])};
    for (int i = 0; i < n; i++) {
        int k = o[i];
        if (k >= 0) {
            if (fed[k] >> i & 1) { Ts[k] += T[i]; I[k] += m.value[i]; } else { Tu[k] += T[i]; U[k] += m.value[i]; }
            if (m.am[i] & own[1 - k]) fr[k] += T[i];
            mx[k] = max(mx[k], T[i]); over[k] += max(0, T[i] - CAP); cnt[k]++;
            if (adjT[1 - k][i] > T[i]) risk[k] += m.value[i];
            siege[k] += T[i] * SG[min(39, m.D[i][m.bases[1 - k]])];
        } else {
            int d0 = 99, d1 = 99;
            // 中立据点离哪一方更近
            for (uint32_t x = own[0]; x; x &= x - 1) d0 = min(d0, m.D[i][__builtin_ctz(x)]);
            for (uint32_t x = own[1]; x; x &= x - 1) d1 = min(d1, m.D[i][__builtin_ctz(x)]);
            if (d0 != d1) { int c = d0 < d1 ? 0 : 1; vor[c] += m.value[i]; vor2[c] += m.value[i] / (1.0 + T[i]); }
        }
    }
    for (int k = 0; k < 2; k++) dang[k] = min(20, max(0, adjT[1 - k][m.bases[k]] - T[m.bases[k]]));
    int q = 1 - p, left = TURNS - s.turn;
    f[0] = Ts[p] - Ts[q]; f[1] = Tu[p] - Tu[q]; f[2] = I[p] - I[q]; f[3] = s.pts[p] - s.pts[q];
    f[4] = 10.0 * (Ts[p] - Ts[q]) / (Ts[p] + Ts[q] + 10); f[5] = 10.0 * (I[p] - I[q]) / (I[p] + I[q] + 1);
    f[6] = dang[q] - dang[p]; f[7] = (f[3] + f[2] * left) / (10.0 + left); f[8] = 10.0 * (fr[p] - fr[q]) / (fr[p] + fr[q] + 10);
    f[9] = risk[q] - risk[p]; f[10] = vor[p] - vor[q]; f[11] = U[p] - U[q]; f[12] = mx[p] - mx[q]; f[13] = over[p] - over[q]; f[14] = cnt[p] - cnt[q];
    f[15] = siege[p] - siege[q]; f[16] = 10 * (vor2[p] - vor2[q]);
}
inline double evalX(const GMap& m, const State& s, int p, const EvalX& W) {
    if (s.winner >= 0) return s.winner == 2 ? 0.5 : s.winner == p ? 1.0 + 0.001 * (TURNS - s.turn) : 0.0 - 0.001 * (TURNS - s.turn);
    double f[XF]; featsX(m, s, p, f); const double* w = W.w[xbucket(s.turn)]; double z = 0; for (int i = 0; i < XF; i++) z += w[i] * f[i];
    return 1 / (1 + exp(-z * W.scale));
}
