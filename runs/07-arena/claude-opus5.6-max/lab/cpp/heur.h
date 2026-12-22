// 陪练用的启发式对手：两个示范 bot 的移植，加一个可随机化参数的战术 bot
#pragma once
#include "sim.h"
struct HP { float caution, reinf, baseguard, contest, enemyw, cutw, rush, commit, horizon, noise; };
inline HP rand_hp(Rng& r) { HP h; auto u = [&](float a, float b) { return a + (b - a) * r.uni(); };
  h.caution = u(0, 1.1f); h.reinf = u(0, 1.1f); h.baseguard = u(0.6f, 1.2f); h.contest = u(0, 1.1f); h.enemyw = u(0.6f, 3); h.cutw = u(0, 2); h.rush = r.uni() < 0.35f ? u(0.5f, 6) : 0; h.commit = r.uni(); h.horizon = u(10, 60); h.noise = r.uni() < 0.5f ? 0 : u(0, 0.4f); return h; }
inline HP def_hp() { return HP{0.6f, 0.5f, 1.0f, 0.5f, 1.6f, 1.0f, 0.5f, 0.6f, 30, 0}; }

// 由 tunehp 搜出来的强参数（激进、少留守、重视直取大本营），训练时加少量扰动
inline HP elite_hp(Rng& r) { static const HP e[] = {{0.02f,0.01f,0.92f,0.43f,2.43f,0.64f,5.18f,0.77f,45,0}, {0.13f,0.11f,0.82f,0.92f,2.25f,1.65f,4.93f,0.85f,18,0}, {0.04f,0.08f,0.60f,0.92f,2.25f,1.65f,3.56f,0.85f,19,0}, {0.10f,0.00f,1.43f,0.61f,2.73f,1.20f,0.90f,0.68f,31,0}, {0.10f,0.00f,0.79f,0.62f,2.07f,0.84f,4.58f,0.84f,52,0}, {0.12f,0.00f,0.96f,0.52f,2.07f,0.93f,3.39f,0.84f,52,0}};
  HP h = e[r.below(6)]; float* p = (float*)&h; for (int i = 0; i < 9; i++) p[i] *= 0.8f + 0.4f * r.uni(); return h; }

inline void bot_tanchi(const State& s, int me, Orders& o) {
  const Map& mp = *s.mp; int n = mp.n, st[MAXN]; for (int i = 0; i < n; i++) st[i] = 99;
  int q[MAXN], h = 0, t = 0; for (int i = 0; i < n; i++) if (s.owner[i] != me) { st[i] = 0; q[t++] = i; }
  while (h < t) { int u = q[h++]; for (int k = 0; k < mp.deg[u]; k++) { int v = mp.adj[u][k]; if (st[v] == 99) { st[v] = st[u] + 1; q[t++] = v; } } }
  for (int i = 0; i < n; i++) { if (s.owner[i] != me || !s.troops[i]) continue; int b = -1;
    for (int k = 0; k < mp.deg[i]; k++) { int v = mp.adj[i][k]; if (s.owner[v] == me) continue; if (b < 0 || s.troops[v] < s.troops[b] || (s.troops[v] == s.troops[b] && mp.value[v] > mp.value[b])) b = v; }
    if (b >= 0) { if (s.troops[i] > s.troops[b] + 1) o.add(i, b, s.troops[b] + 1); }
    else { b = mp.adj[i][0]; for (int k = 1; k < mp.deg[i]; k++) if (st[mp.adj[i][k]] < st[b]) b = mp.adj[i][k]; o.add(i, b, s.troops[i]); } }
}
inline void bot_sanbing(const State& s, int me, Rng& r, Orders& o) { const Map& mp = *s.mp; for (int i = 0; i < mp.n; i++) if (s.owner[i] == me && s.troops[i] >= 2 && r.uni() < 0.5f) o.add(i, mp.adj[i][r.below(mp.deg[i])], 1 + r.below(s.troops[i])); }

inline void bot_smart(const State& s, int me, const HP& h, Rng& rng, Orders& o) {
  const Map& mp = *s.mp; const int n = mp.n, op = 1 - me; int rem = TURNS - s.turn; float hz = std::min<float>(rem, h.horizon);
  int E[MAXN], M[MAXN], av[MAXN]; uint32_t mine = own_mask(s, me), foe = own_mask(s, op);
  uint32_t ff = flood(mp, 1u << mp.base[op], foe);
  for (int i = 0; i < n; i++) { E[i] = M[i] = 0; for (int k = 0; k < mp.deg[i]; k++) { int j = mp.adj[i][k]; if (s.owner[j] == op) E[i] += s.troops[j]; else if (s.owner[j] == me) M[i] += s.troops[j]; } }
  for (int i = 0; i < n; i++) { av[i] = 0; if (s.owner[i] != me) continue; float c = i == mp.base[me] ? h.baseguard : (rem <= 2 ? 0 : h.caution); int keep = (int)std::ceil(c * E[i]) - (c > 0 ? mp.value[i] * 0 : 0); if (i != mp.base[me] && keep > s.troops[i]) keep = h.caution > 0.8f ? 0 : s.troops[i] / 2; av[i] = std::max(0, s.troops[i] - std::max(0, keep)); }
  struct T { float sc; int j, need; } tg[MAXN]; int tk = 0;
  for (int j = 0; j < n; j++) { if (s.owner[j] == me || !(mp.nb[j] & mine)) continue; int need; float gain;
    if (s.owner[j] < 0) { need = std::max<int>(s.troops[j], (int)std::ceil(h.contest * E[j])) + 1; gain = mp.value[j] * hz; }
    else { need = s.troops[j] + (int)std::ceil(h.reinf * E[j]) + 1; gain = mp.value[j] * hz * h.enemyw; if (ff >> j & 1) gain += h.cutw * hz * sum_value(mp, ff & ~flood(mp, 1u << mp.base[op], foe & ~(1u << j)) & ~(1u << j)); if (j == mp.base[op]) gain += 1000; }
    gain += h.rush * hz / (1 + mp.dist[mp.base[op]][j]); if (h.noise > 0) gain *= 1 + h.noise * (rng.uni() * 2 - 1);
    tg[tk++] = {gain / (need + 3), j, need}; }
  std::sort(tg, tg + tk, [](const T& a, const T& b) { return a.sc > b.sc; });
  for (int q = 0; q < tk; q++) { int j = tg[q].j, sum = 0; int src[MAXD], sk = 0; for (int k = 0; k < mp.deg[j]; k++) { int i = mp.adj[j][k]; if (s.owner[i] == me && av[i] > 0) { sum += av[i]; src[sk++] = i; } }
    if (sum < tg[q].need) continue; std::sort(src, src + sk, [&](int a, int b) { return av[a] > av[b]; }); int left = tg[q].need; bool all = s.owner[j] == op && h.commit > 0.5f;
    for (int k = 0; k < sk; k++) { int x = all ? av[src[k]] : std::min(left, av[src[k]]); if (x <= 0) break; o.add(src[k], j, x); av[src[k]] -= x; left -= x; if (left <= 0 && !all) break; } }
  // 后方兵力向前线走
  float pot[MAXN]; for (int i = 0; i < n; i++) { pot[i] = 99; if (s.owner[i] != me) continue; for (int j = 0; j < n; j++) if (s.owner[j] != me) { float d = mp.dist[i][j] + (s.owner[j] == op ? 0.f : 1.5f) + 0.15f * mp.dist[mp.base[op]][j]; if (d < pot[i]) pot[i] = d; } }
  for (int i = 0; i < n; i++) { if (s.owner[i] != me || av[i] <= 0) continue; bool border = false; for (int k = 0; k < mp.deg[i]; k++) if (s.owner[mp.adj[i][k]] != me) border = true;
    if (border && E[i] > 0) continue; int b = -1; for (int k = 0; k < mp.deg[i]; k++) { int j = mp.adj[i][k]; if (s.owner[j] == me && pot[j] < pot[i] - 0.01f && (b < 0 || pot[j] < pot[b])) b = j; }
    if (b >= 0 && (!border || s.troops[i] > 15)) o.add(i, b, av[i]); }
}
