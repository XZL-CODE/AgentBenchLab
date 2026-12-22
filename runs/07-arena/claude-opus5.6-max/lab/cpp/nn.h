// 小型图网络：节点特征 -> L 层 (自身 + 邻居求和 + 全局均值) 残差 -> 每条有向边 K 种派兵量 + 原地不动；另有局面价值头。
// 可在不同命名空间里以不同 DD/LL 重复包含（见 nets2.h），所以不写 pragma once
#include "sim.h"
#include <immintrin.h>
#ifndef DD
#define DD 64
#endif
#ifndef LL
#define LL 4
#endif
constexpr int F = 32, D = DD, L = LL, Z = 32, K = 5, E = 4;
constexpr float NSC = 0.4f;  // 邻居求和的缩放

template<class R> struct alignas(64) Params {
  R Win[F][D], bin[D];
  R Ws[L][D][D], Wn[L][D][D], Wg[L][D][D], b[L][D];
  R A[D][Z], Q[D][Z], C[E][Z], bz[Z], U[K][Z], bu[K + 11];
  R As[D][Z], Cs[E][Z], bs[Z], Us[Z], bus[16];
  R V1[2 * D][Z], bv1[Z], V2[Z], bv2[16];
};
template<class R> constexpr size_t NP() { return sizeof(Params<R>) / sizeof(R); }

// C[m x W] += A[m x k] * B[k x W]，A(i,k)=a[i*rs+k*ks]
template<int W, class R> inline void gemm(R* C, int cs, const R* a, int rs, int ks, const R* B, int bs, int m, int kk) {
  for (int i = 0; i < m; i++) for (int k = 0; k < kk; k++) { R x = a[i * rs + k * ks]; if (x != 0) for (int w = 0; w < W; w++) C[i * cs + w] += x * B[k * bs + w]; }
}
template<int W, int MR> inline void ukr(float* C, int cs, const float* a, int rs, int ks, const float* B, int bs, int kk) {
  constexpr int V = W / 16; __m512 c[MR][V];
  for (int i = 0; i < MR; i++) for (int v = 0; v < V; v++) c[i][v] = _mm512_loadu_ps(C + i * cs + 16 * v);
  for (int k = 0; k < kk; k++) {
    __m512 b[V]; for (int v = 0; v < V; v++) b[v] = _mm512_loadu_ps(B + k * bs + 16 * v);
    for (int i = 0; i < MR; i++) { __m512 x = _mm512_set1_ps(a[i * rs + k * ks]); for (int v = 0; v < V; v++) c[i][v] = _mm512_fmadd_ps(x, b[v], c[i][v]); }
  }
  for (int i = 0; i < MR; i++) for (int v = 0; v < V; v++) _mm512_storeu_ps(C + i * cs + 16 * v, c[i][v]);
}
template<int W> inline void gemm(float* C, int cs, const float* a, int rs, int ks, const float* B, int bs, int m, int kk) {
  int i = 0;
  for (; i + 6 <= m; i += 6) ukr<W, 6>(C + i * cs, cs, a + i * rs, rs, ks, B, bs, kk);
  switch (m - i) {
    case 5: ukr<W, 5>(C + i * cs, cs, a + i * rs, rs, ks, B, bs, kk); break;
    case 4: ukr<W, 4>(C + i * cs, cs, a + i * rs, rs, ks, B, bs, kk); break;
    case 3: ukr<W, 3>(C + i * cs, cs, a + i * rs, rs, ks, B, bs, kk); break;
    case 2: ukr<W, 2>(C + i * cs, cs, a + i * rs, rs, ks, B, bs, kk); break;
    case 1: ukr<W, 1>(C + i * cs, cs, a + i * rs, rs, ks, B, bs, kk); break;
  }
}

// ---------- 特征 ----------
struct Aux { int enemy_adj[MAXN], my_adj[MAXN]; };
inline float clipf(float x, float a) { return x < -a ? -a : x > a ? a : x; }
template<class R> void observe(const State& s, int me, R (*X)[F], Aux& ax) {
  const Map& mp = *s.mp; const int n = mp.n, op = 1 - me;
  uint32_t mine = own_mask(s, me), foe = own_mask(s, op), all = (n == 32 ? 0xffffffffu : (1u << n) - 1);
  uint32_t fm = flood(mp, 1u << mp.base[me], mine), ff = flood(mp, 1u << mp.base[op], foe);
  int pm = sum_value(mp, fm), pf = sum_value(mp, ff), tm = 0, tf = 0;
  int de[MAXN], dn[MAXN];
  auto bfs = [&](uint32_t src, int* d) { for (int i = 0; i < n; i++) d[i] = 12; uint32_t seen = src, fr = src; int k = 0;
    while (fr) { uint32_t nb = 0; while (fr) { int i = __builtin_ctz(fr); fr &= fr - 1; d[i] = k; nb |= mp.nb[i]; } fr = nb & ~seen; seen |= fr; k++; } };
  bfs(foe, de); bfs(all & ~mine, dn);
  for (int i = 0; i < n; i++) { if (s.owner[i] == me) tm += s.troops[i]; else if (s.owner[i] == op) tf += s.troops[i]; }
  int rem = TURNS - s.turn;
  float sd = s.points[me] - s.points[op], pd = pm - pf;
  float g[7] = {s.turn / 100.f, rem < 10 ? (10 - rem) / 10.f : 0.f, clipf(sd / 100.f, 2), clipf(pd / 10.f, 3), clipf((tm - tf) / 50.f, 3), clipf((sd + rem * pd) / 200.f, 3), 1.f / rem};
  for (int i = 0; i < n; i++) {
    int t = s.troops[i], ea = 0, ma = 0, mx = 0, nn = 0; bool M = s.owner[i] == me, O = s.owner[i] == op;
    for (int k = 0; k < mp.deg[i]; k++) { int j = mp.adj[i][k]; if (s.owner[j] == op) { ea += s.troops[j]; mx = std::max(mx, s.troops[j]); } else if (s.owner[j] == me) ma += s.troops[j]; if (s.owner[j] != me) nn++; }
    ax.enemy_adj[i] = ea; ax.my_adj[i] = ma;
    int e2 = 0; for (uint32_t z = foe & mp.near2[i]; z; z &= z - 1) e2 += s.troops[__builtin_ctz(z)];
    R* x = X[i];
    x[0] = M; x[1] = O;
#ifdef PTFEAT   // 小价值网络专用：把冗余的"中立"标志换成 预计终局分差/剩余不确定性，终局前后分得清几分之差
    x[2] = clipf((sd + rem * pd) / (3 + 0.3f * rem), 4);
#else
    x[2] = !M && !O;
#endif
    x[3] = M ? t / 20.f : 0; x[4] = O ? t / 20.f : 0; x[5] = (!M && !O) ? t / 10.f : 0;
    x[6] = M && t + mp.value[i] > CAP; x[7] = mp.value[i] / 3.f; x[8] = mp.value[i] == 3;
    x[9] = i == mp.base[me]; x[10] = i == mp.base[op];
    x[11] = M && !(fm >> i & 1); x[12] = O && !(ff >> i & 1);
    x[13] = mp.dist[mp.base[me]][i] / 8.f; x[14] = mp.dist[mp.base[op]][i] / 8.f;
    x[15] = ea / 20.f; x[16] = ma / 20.f; x[17] = de[i] / 6.f; x[18] = dn[i] / 4.f;
    x[19] = x[20] = 0;
    if ((fm >> i & 1) && i != mp.base[me] && __builtin_popcount(mp.nb[i] & fm) > 1) x[19] = sum_value(mp, fm & ~flood(mp, 1u << mp.base[me], mine & ~(1u << i)) & ~(1u << i)) / 5.f;
    if ((ff >> i & 1) && i != mp.base[op] && __builtin_popcount(mp.nb[i] & ff) > 1) x[20] = sum_value(mp, ff & ~flood(mp, 1u << mp.base[op], foe & ~(1u << i)) & ~(1u << i)) / 5.f;
    x[21] = clipf((M ? t - ea : t - ma) / 20.f, 2);
    for (int k = 0; k < 7; k++) x[22 + k] = g[k];
    x[29] = mx / 20.f; x[30] = nn / 4.f; x[31] = e2 / 40.f;
  }
}

// ---------- 主干前向 ----------
template<class R> struct Cache {
  int n; const Map* mp; Aux ax;
  alignas(64) R X[MAXN][F]; R H[L + 1][MAXN][D]; R N[L][MAXN][D]; R G[L][D]; R Y[L][MAXN][D]; R Y0[MAXN][D];
  R P[MAXN][Z], Qm[MAXN][Z], S[MAXN][Z]; R g[2 * D]; R zv[Z]; R v; uint32_t mine;
};
template<class R> void forward(const Params<R>& p, const State& s, int me, Cache<R>& c) {
  const Map& mp = *s.mp; const int n = mp.n; c.n = n; c.mp = &mp; c.mine = own_mask(s, me);
  observe(s, me, c.X, c.ax);
  for (int i = 0; i < n; i++) memcpy(c.Y0[i], p.bin, sizeof p.bin);
  gemm<D>(&c.Y0[0][0], D, &c.X[0][0], F, 1, &p.Win[0][0], D, n, F);
  for (int i = 0; i < n; i++) for (int k = 0; k < D; k++) c.H[0][i][k] = c.Y0[i][k] > 0 ? c.Y0[i][k] : 0;
  for (int l = 0; l < L; l++) {
    R* G = c.G[l]; memset(G, 0, sizeof c.G[l]);
    for (int i = 0; i < n; i++) for (int k = 0; k < D; k++) G[k] += c.H[l][i][k];
    for (int k = 0; k < D; k++) G[k] *= R(1.0 / n);
    alignas(64) R gb[D]; memcpy(gb, p.b[l], sizeof gb);
    gemm<D>(gb, D, G, D, 1, &p.Wg[l][0][0], D, 1, D);
    for (int i = 0; i < n; i++) {
      R* N = c.N[l][i]; memset(N, 0, sizeof(R) * D);
      for (int q = 0; q < mp.deg[i]; q++) { const R* h = c.H[l][mp.adj[i][q]]; for (int k = 0; k < D; k++) N[k] += h[k]; }
      for (int k = 0; k < D; k++) N[k] *= R(NSC);
      memcpy(c.Y[l][i], gb, sizeof gb);
    }
    gemm<D>(&c.Y[l][0][0], D, &c.H[l][0][0], D, 1, &p.Ws[l][0][0], D, n, D);
    gemm<D>(&c.Y[l][0][0], D, &c.N[l][0][0], D, 1, &p.Wn[l][0][0], D, n, D);
    for (int i = 0; i < n; i++) for (int k = 0; k < D; k++) c.H[l + 1][i][k] = c.H[l][i][k] + (c.Y[l][i][k] > 0 ? c.Y[l][i][k] : 0);
  }
  for (int i = 0; i < n; i++) { memcpy(c.P[i], p.bz, sizeof p.bz); memset(c.Qm[i], 0, sizeof c.Qm[i]); memcpy(c.S[i], p.bs, sizeof p.bs); }
  gemm<Z>(&c.P[0][0], Z, &c.H[L][0][0], D, 1, &p.A[0][0], Z, n, D);
  gemm<Z>(&c.Qm[0][0], Z, &c.H[L][0][0], D, 1, &p.Q[0][0], Z, n, D);
  gemm<Z>(&c.S[0][0], Z, &c.H[L][0][0], D, 1, &p.As[0][0], Z, n, D);
  memset(c.g, 0, sizeof c.g);
  for (int i = 0; i < n; i++) { R* g = c.g + ((c.mine >> i & 1) ? 0 : D); for (int k = 0; k < D; k++) g[k] += c.H[L][i][k] * R(0.1); }
  memcpy(c.zv, p.bv1, sizeof p.bv1); gemm<Z>(c.zv, Z, c.g, 2 * D, 1, &p.V1[0][0], Z, 1, 2 * D);
  c.v = p.bv2[0]; for (int k = 0; k < Z; k++) if (c.zv[k] > 0) c.v += c.zv[k] * p.V2[k];
}

// ---------- 动作选项 ----------
inline void gen_opts(const State& s, int me, int i, int j, int r, const Aux& ax, int* a) {
  const Map& mp = *s.mp; int tj = s.troops[j]; a[0] = r; a[1] = a[2] = a[3] = a[4] = 0;
  if (s.owner[j] != me) {
    int need = tj + 1, Ej = ax.enemy_adj[j]; if (need < r) a[1] = need;
    int sure = s.owner[j] >= 0 ? tj + Ej + 1 : std::max(tj, Ej) + 1; if (sure > need && sure < r) a[2] = sure;
  } else {
    int d = ax.enemy_adj[j] - tj; if (d > 0 && d < r) a[1] = d;
    int o = r + mp.value[i] - CAP; if (o > 0 && o < r) a[2] = o;
  }
  int k = r - ax.enemy_adj[i]; if (k > 0 && k < r) a[3] = k;
  if (r >= 2) a[4] = (r + 1) / 2;
}
// 单个据点一次决策：0 = 不动，1 + slot*K + k = 向第 slot 个邻居派第 k 种兵量
template<class R> struct Dec {
  int m, r, i, round, jprev; int amt[MAXD * K + 1]; R lg[MAXD * K + 1], pr[MAXD * K + 1]; R z[MAXD][Z], e[MAXD][E], z0[Z], e0[E];
};
template<class R> void decide(const Params<R>& p, const Cache<R>& c, const State& s, int me, int i, int r, int round, int jprev, int sent, Dec<R>& d) {
  const Map& mp = *s.mp; d.i = i; d.r = r; d.round = round; d.jprev = jprev; d.m = 1 + mp.deg[i] * K;
  d.e0[0] = r / 20.f; d.e0[1] = round; d.e0[2] = sent / 20.f; d.e0[3] = 1;
  R x = p.bus[0];
  for (int k = 0; k < Z; k++) { R q = c.S[i][k]; for (int e = 0; e < E; e++) q += d.e0[e] * p.Cs[e][k]; d.z0[k] = q > 0 ? q : 0; }
  for (int k = 0; k < Z; k++) x += d.z0[k] * p.Us[k];
  d.lg[0] = x; d.amt[0] = 0;
  for (int q = 0; q < mp.deg[i]; q++) {
    int j = mp.adj[i][q]; int* a = d.amt + 1 + q * K;
    if (j == jprev) { for (int k = 0; k < K; k++) a[k] = 0, d.lg[1 + q * K + k] = 0; continue; }
    gen_opts(s, me, i, j, r, c.ax, a);
    R* e = d.e[q]; e[0] = r / 20.f; e[1] = s.owner[j] != me ? clipf((r - s.troops[j]) / 20.f, 1) : 0; e[2] = round; e[3] = s.owner[j] != me ? clipf((r - s.troops[j] - c.ax.enemy_adj[j]) / 20.f, 1) : clipf((s.troops[j] - c.ax.enemy_adj[j]) / 20.f, 1);
    R* z = d.z[q];
    for (int k = 0; k < Z; k++) { R y = c.P[i][k] + c.Qm[j][k]; for (int w = 0; w < E; w++) y += e[w] * p.C[w][k]; z[k] = y > 0 ? y : 0; }
    for (int k = 0; k < K; k++) { R y = p.bu[k]; for (int w = 0; w < Z; w++) y += z[w] * p.U[k][w]; d.lg[1 + q * K + k] = y; }
  }
  R mx = d.lg[0]; for (int k = 1; k < d.m; k++) if (d.amt[k] > 0 && d.lg[k] > mx) mx = d.lg[k];
  R sum = 0; for (int k = 0; k < d.m; k++) { d.pr[k] = (k == 0 || d.amt[k] > 0) ? std::exp(d.lg[k] - mx) : R(0); sum += d.pr[k]; }
  for (int k = 0; k < d.m; k++) d.pr[k] /= sum;
}
struct Act { int8_t c1[MAXN], c2[MAXN]; float l1[MAXN], l2[MAXN]; };
// temp<=0 取最大概率；否则按温度采样
template<class R> int pick(const Dec<R>& d, float temp, Rng& rng) {
  if (temp <= 0) { int b = 0; for (int k = 1; k < d.m; k++) if (d.pr[k] > d.pr[b]) b = k; return b; }
  float w[MAXD * K + 1], sum = 0; for (int k = 0; k < d.m; k++) { w[k] = temp == 1.f ? (float)d.pr[k] : (d.pr[k] > 0 ? std::pow((float)d.pr[k], 1 / temp) : 0.f); sum += w[k]; }
  float u = rng.uni() * sum; int last = 0; for (int k = 0; k < d.m; k++) if (w[k] > 0) { last = k; u -= w[k]; if (u < 0) return k; } return last;
}
template<class R> void act(const Params<R>& p, const Cache<R>& c, const State& s, int me, float temp, Rng& rng, Orders& o, Act* rec) {
  static thread_local Dec<R> d; if (rec) { memset(rec->c1, -1, sizeof rec->c1); memset(rec->c2, -1, sizeof rec->c2); }
  for (uint32_t m = c.mine; m; m &= m - 1) {
    int i = __builtin_ctz(m), r = s.troops[i]; if (r <= 0) continue;
    decide(p, c, s, me, i, r, 0, -1, 0, d); int a = pick(d, temp, rng);
    if (rec) { rec->c1[i] = a; rec->l1[i] = std::log((float)d.pr[a] + 1e-12f); }
    if (!a) continue;
    int j = s.mp->adj[i][(a - 1) / K], x = d.amt[a]; o.add(i, j, x); r -= x; if (r <= 0) continue;
    decide(p, c, s, me, i, r, 1, j, x, d); a = pick(d, temp, rng);
    if (rec) { rec->c2[i] = a; rec->l2[i] = std::log((float)d.pr[a] + 1e-12f); }
    if (a) o.add(i, s.mp->adj[i][(a - 1) / K], d.amt[a]);
  }
}

// ---------- 反向 ----------
template<class R> struct Trans { alignas(64) R Ws[L][D][D], Wn[L][D][D], Wg[L][D][D], A[Z][D], Q[Z][D], As[Z][D], V1[Z][2 * D];
  void set(const Params<R>& p) { for (int l = 0; l < L; l++) for (int a = 0; a < D; a++) for (int b = 0; b < D; b++) { Ws[l][b][a] = p.Ws[l][a][b]; Wn[l][b][a] = p.Wn[l][a][b]; Wg[l][b][a] = p.Wg[l][a][b]; }
    for (int a = 0; a < D; a++) for (int b = 0; b < Z; b++) { A[b][a] = p.A[a][b]; Q[b][a] = p.Q[a][b]; As[b][a] = p.As[a][b]; }
    for (int a = 0; a < 2 * D; a++) for (int b = 0; b < Z; b++) V1[b][a] = p.V1[a][b]; } };
template<class R> struct Grads { alignas(64) R dP[MAXN][Z], dQ[MAXN][Z], dS[MAXN][Z]; R dv; void zero() { memset(this, 0, sizeof *this); } };
// 把一次决策的 dlogits 累加到梯度
template<class R> void decide_back(const Params<R>& p, const Map& mp, const Dec<R>& d, const R* dl, Params<R>& g, Grads<R>& gr) {
  int i = d.i; if (dl[0] != 0) { g.bus[0] += dl[0]; for (int k = 0; k < Z; k++) { g.Us[k] += dl[0] * d.z0[k]; if (d.z0[k] > 0) { R y = dl[0] * p.Us[k]; gr.dS[i][k] += y; for (int e = 0; e < E; e++) g.Cs[e][k] += y * d.e0[e]; } } }
  for (int q = 0; q < mp.deg[i]; q++) {
    int j = mp.adj[i][q]; if (j == d.jprev) continue; const R* x = dl + 1 + q * K; R y[Z] = {}; bool any = false;
    for (int k = 0; k < K; k++) if (x[k] != 0) { any = true; g.bu[k] += x[k]; for (int w = 0; w < Z; w++) { g.U[k][w] += x[k] * d.z[q][w]; y[w] += x[k] * p.U[k][w]; } }
    if (!any) continue;
    for (int w = 0; w < Z; w++) { if (!(d.z[q][w] > 0)) y[w] = 0; gr.dP[i][w] += y[w]; gr.dQ[j][w] += y[w]; }
    for (int e = 0; e < E; e++) for (int w = 0; w < Z; w++) g.C[e][w] += y[w] * d.e[q][e];
  }
}
template<class R> void backward(const Params<R>& p, const Trans<R>& t, const Cache<R>& c, const Grads<R>& gr, Params<R>& g) {
  const Map& mp = *c.mp; const int n = c.n; alignas(64) static thread_local R dH[MAXN][D], dY[MAXN][D], dN[MAXN][D];
  memset(dH, 0, sizeof dH);
  for (int i = 0; i < n; i++) for (int k = 0; k < Z; k++) { g.bz[k] += gr.dP[i][k]; g.bs[k] += gr.dS[i][k]; }
  gemm<Z>(&g.A[0][0], Z, &c.H[L][0][0], 1, D, &gr.dP[0][0], Z, D, n); gemm<D>(&dH[0][0], D, &gr.dP[0][0], Z, 1, &t.A[0][0], D, n, Z);
  gemm<Z>(&g.Q[0][0], Z, &c.H[L][0][0], 1, D, &gr.dQ[0][0], Z, D, n); gemm<D>(&dH[0][0], D, &gr.dQ[0][0], Z, 1, &t.Q[0][0], D, n, Z);
  gemm<Z>(&g.As[0][0], Z, &c.H[L][0][0], 1, D, &gr.dS[0][0], Z, D, n); gemm<D>(&dH[0][0], D, &gr.dS[0][0], Z, 1, &t.As[0][0], D, n, Z);
  alignas(64) R dz[Z], dg[2 * D] = {}; g.bv2[0] += gr.dv;
  for (int k = 0; k < Z; k++) { dz[k] = 0; if (c.zv[k] > 0) { g.V2[k] += gr.dv * c.zv[k]; dz[k] = gr.dv * p.V2[k]; } g.bv1[k] += dz[k]; }
  gemm<Z>(&g.V1[0][0], Z, c.g, 1, 2 * D, dz, Z, 2 * D, 1); gemm<2 * D>(dg, 2 * D, dz, Z, 1, &t.V1[0][0], 2 * D, 1, Z);
  for (int i = 0; i < n; i++) { const R* q = dg + ((c.mine >> i & 1) ? 0 : D); for (int k = 0; k < D; k++) dH[i][k] += q[k] * R(0.1); }
  for (int l = L - 1; l >= 0; l--) {
    alignas(64) R sy[D] = {}, dG[D] = {};
    for (int i = 0; i < n; i++) for (int k = 0; k < D; k++) { dY[i][k] = c.Y[l][i][k] > 0 ? dH[i][k] : R(0); sy[k] += dY[i][k]; }
    for (int k = 0; k < D; k++) g.b[l][k] += sy[k];
    gemm<D>(&g.Ws[l][0][0], D, &c.H[l][0][0], 1, D, &dY[0][0], D, D, n); gemm<D>(&g.Wn[l][0][0], D, &c.N[l][0][0], 1, D, &dY[0][0], D, D, n);
    gemm<D>(&g.Wg[l][0][0], D, c.G[l], 1, D, sy, D, D, 1);
    gemm<D>(&dH[0][0], D, &dY[0][0], D, 1, &t.Ws[l][0][0], D, n, D);
    memset(dN, 0, sizeof dN); gemm<D>(&dN[0][0], D, &dY[0][0], D, 1, &t.Wn[l][0][0], D, n, D);
    gemm<D>(dG, D, sy, D, 1, &t.Wg[l][0][0], D, 1, D);
    for (int i = 0; i < n; i++) {
      for (int q = 0; q < mp.deg[i]; q++) { R* h = dH[mp.adj[i][q]]; for (int k = 0; k < D; k++) h[k] += dN[i][k] * R(NSC); }
    }
    for (int i = 0; i < n; i++) for (int k = 0; k < D; k++) dH[i][k] += dG[k] * R(1.0 / n);
  }
  for (int i = 0; i < n; i++) for (int k = 0; k < D; k++) { dY[i][k] = c.Y0[i][k] > 0 ? dH[i][k] : R(0); g.bin[k] += dY[i][k]; }
  gemm<D>(&g.Win[0][0], D, &c.X[0][0], 1, F, &dY[0][0], D, F, n);
}
inline float gauss(Rng& r) { float a = r.uni() + 1e-9f, b = r.uni(); return std::sqrt(-2 * std::log(a)) * std::cos(6.2831853f * b); }
template<class R> void init_params(Params<R>& p, uint64_t seed) {
  Rng r(seed); memset(&p, 0, sizeof p);
  auto fill = [&](R* w, int a, int b, float sc) { float s = sc / std::sqrt((float)a); for (int i = 0; i < a * b; i++) w[i] = s * gauss(r); };
  fill(&p.Win[0][0], F, D, 1.4f);
  for (int l = 0; l < L; l++) { fill(&p.Ws[l][0][0], D, D, 0.7f); fill(&p.Wn[l][0][0], D, D, 0.7f); fill(&p.Wg[l][0][0], D, D, 0.7f); }
  fill(&p.A[0][0], D, Z, 0.7f); fill(&p.Q[0][0], D, Z, 0.7f); fill(&p.As[0][0], D, Z, 0.7f); fill(&p.C[0][0], E, Z, 0.7f); fill(&p.Cs[0][0], E, Z, 0.7f);
  fill(&p.U[0][0], Z, K, 0.1f); fill(&p.Us[0], Z, 1, 0.1f); fill(&p.V1[0][0], 2 * D, Z, 0.7f); fill(&p.V2[0], Z, 1, 0.1f);
}
