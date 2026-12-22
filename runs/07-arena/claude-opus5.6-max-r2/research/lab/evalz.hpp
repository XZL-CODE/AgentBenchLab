// 查表式局面评估：每个据点按（产能、兵力、敌方压力、己方支援）分档取权重，再加少量全局线性项。对双方严格反对称。
#pragma once
#include "policy.hpp"
constexpr int ZP = 5, ZG = 11, ZL = 64;
constexpr int OA = 0, OB = OA + 3 * 10 * 10 * 6, OC = OB + 3 * 9 * 9, OD = OC + 5 * 3, OU = OD + 100, ON_ = OU + 20, ZT = ON_ + 3 * 5 * 3 * 3 * 2;
static const int ZPT[ZP] = {8, 12, 18, 30, 1000};
inline int zphase(int t) { int b = 0; while (t >= ZPT[b]) b++; return b; }
struct ZTab { int bt[1024], bf[1024], br[81]; ZTab() {
    for (int x = 0; x < 1024; x++) { bt[x] = x == 0 ? 0 : x <= 2 ? 1 : x <= 4 ? 2 : x <= 7 ? 3 : x <= 11 ? 4 : x <= 16 ? 5 : x <= 24 ? 6 : x <= 34 ? 7 : x <= 49 ? 8 : 9; bf[x] = x == 0 ? 0 : x <= 4 ? 1 : x <= 9 ? 2 : x <= 19 ? 3 : x <= 39 ? 4 : 5; }
    for (int d = -40; d <= 40; d++) br[d + 40] = d <= -15 ? 0 : d <= -8 ? 1 : d <= -4 ? 2 : d <= -1 ? 3 : d == 0 ? 4 : d <= 3 ? 5 : d <= 7 ? 6 : d <= 14 ? 7 : 8; } };
static const ZTab ZB_;
inline int rb(int d) { return ZB_.br[max(-40, min(40, d)) + 40]; }
struct EvalZ { bool on = false; float g[ZP][ZG], t[ZP][ZT]; };
// 产出：idx 为带符号下标（±(下标+1)），g 为全局项；均以 0 方视角
inline int cellsZ(const GMap& m, const State& s, int* idx, float* g) {
    const int n = m.n; const int *o = s.owner, *T = s.troops; int A[2][MAXN] = {}; uint32_t own[2] = {0, 0}; int c = 0;
    for (int i = 0; i < n; i++) if (o[i] >= 0) { own[o[i]] |= 1u << i; if (T[i]) for (int k = 0; k < m.deg[i]; k++) A[o[i]][m.adj[i][k]] += T[i]; }
    uint32_t fed[2] = {flood(m, own[0], m.bases[0]), flood(m, own[1], m.bases[1])}; int Ts[2] = {}, I[2] = {}, Tu[2] = {}, near[2] = {}, full[2] = {};
    for (int i = 0; i < n; i++) {
        int k = o[i], v = m.value[i] - 1, t = min(T[i], 1023);
        if (k >= 0) {
            int e = min(A[1 - k][i], 1023), f = min(A[k][i], 1023), sg = k == 0 ? 1 : -1;
            if (m.D[m.bases[1 - k]][i] <= 2) near[1 - k] += T[i];
            if (!(fed[k] >> i & 1)) { Tu[k] += T[i]; idx[c++] = sg * (OU + ZB_.bt[t] * 2 + (e > t) + 1); continue; }
            Ts[k] += T[i]; I[k] += v + 1; if (T[i] >= CAP) full[k] += v + 1;
            if (i == m.bases[k]) { idx[c++] = sg * (OD + ZB_.bt[t] * 10 + ZB_.bt[e] + 1); continue; }
            idx[c++] = sg * (OA + ((v * 10 + ZB_.bt[t]) * 10 + ZB_.bt[e]) * 6 + ZB_.bf[f] + 1);
            if (e) {
                idx[c++] = sg * (OB + (v * 9 + rb(e - t)) * 9 + rb(e - t - f) + 1);
                if (e > t) { uint32_t rest = flood(m, own[k] & ~(1u << i), m.bases[k]); int cv = 0; for (uint32_t x = fed[k] & ~rest & ~(1u << i); x; x &= x - 1) cv += m.value[__builtin_ctz(x)];
                    if (cv) idx[c++] = sg * (OC + (cv <= 2 ? 0 : cv <= 4 ? 1 : cv <= 7 ? 2 : cv <= 12 ? 3 : 4) * 3 + (e > t + f ? 2 : 1) + 1); }
            }
        } else {
            int a = A[0][i], b = A[1][i]; if (!a && !b) continue; int bt = t <= 3 ? 0 : t <= 6 ? 1 : t <= 9 ? 2 : t <= 12 ? 3 : 4, sa = a == 0 ? 0 : a <= t ? 1 : 2, sb = b == 0 ? 0 : b <= t ? 1 : 2;
            idx[c++] = ON_ + (((v * 5 + bt) * 3 + sa) * 3 + sb) * 2 + (a > b) + 1; idx[c++] = -(ON_ + (((v * 5 + bt) * 3 + sb) * 3 + sa) * 2 + (b > a) + 1);
        }
    }
    int left = TURNS - s.turn; double dT = Ts[0] - Ts[1], dI = I[0] - I[1], dP = s.pts[0] - s.pts[1], tot = Ts[0] + Ts[1] + 10;
    g[0] = dT / 10; g[1] = dI / 5; g[2] = dP / 10; g[3] = 3 * dT / tot; g[4] = 3 * dI / (I[0] + I[1] + 1); g[5] = (dP + dI * left) / (10.0 + left); g[6] = dT * fabs(dT) / tot / 5; g[7] = (Tu[0] - Tu[1]) / 10.0; g[8] = (full[0] - full[1]) / 5.0;
    double nb[2]; for (int k = 0; k < 2; k++) { int b = m.bases[k]; nb[k] = min(25, max(0, near[k] - T[b] - A[k][b] - m.value[b])); } g[9] = (nb[0] - nb[1]) / 10; g[10] = dI * fabs(dI) / (I[0] + I[1] + 1);
    return c;
}
inline double evalZ(const GMap& m, const State& s, int p, const EvalZ& W) {
    if (s.winner >= 0) return s.winner == 2 ? 0.5 : s.winner == p ? 1.0 + 0.001 * (TURNS - s.turn) : 0.0 - 0.001 * (TURNS - s.turn);
    int idx[ZL + 32]; float g[ZG]; int c = cellsZ(m, s, idx, g); int ph = zphase(s.turn); double z = 0; const float* t = W.t[ph];
    for (int i = 0; i < c; i++) z += idx[i] > 0 ? t[idx[i] - 1] : -t[-idx[i] - 1]; for (int i = 0; i < ZG; i++) z += W.g[ph][i] * g[i];
    return 1 / (1 + exp(p == 0 ? -z : z));
}
