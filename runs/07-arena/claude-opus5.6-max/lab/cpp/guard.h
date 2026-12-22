// 安全层：1) 必能攻下对方大本营时直接攻下；2) 己方大本营按对方最坏来兵守住（守得住才改指令）
#pragma once
#include "sim.h"
inline int guard(const State& s, int me, Orders& o, int mode) {  // mode 位 1=必胜一击 2=守家
  const Map& mp = *s.mp; int op = 1 - me, B = mp.base[op], H = mp.base[me], fired = 0; uint32_t lock = 0;
  if (mode & 1) { int my = 0, en = s.troops[B]; for (int k = 0; k < mp.deg[B]; k++) { int j = mp.adj[B][k]; if (s.owner[j] == me) my += s.troops[j]; else if (s.owner[j] == op) en += s.troops[j]; }
    if (my > en) { fired |= 1; for (int k = 0; k < mp.deg[B]; k++) { int j = mp.adj[B][k]; if (s.owner[j] == me) lock |= 1u << j; } Orders q; for (int k = 0; k < o.k; k++) if (!(lock >> o.o[k].s & 1)) q.o[q.k++] = o.o[k]; for (uint32_t z = lock; z; z &= z - 1) q.add(__builtin_ctz(z), B, s.troops[__builtin_ctz(z)]); o = q; } }
  if (mode & 2) {
    int foe = 0; for (int k = 0; k < mp.deg[H]; k++) if (s.owner[mp.adj[H][k]] == op) foe += s.troops[mp.adj[H][k]]; if (!foe) return fired;
    auto risk = [&](const Orders& q) { int left = s.troops[H], in = 0, out[MAXN] = {}; for (int k = 0; k < q.k; k++) { if (q.o[k].s == H) { left -= q.o[k].n; out[q.o[k].d] += q.o[k].n; } if (q.o[k].d == H) in += q.o[k].n; } int a = 0; for (int k = 0; k < mp.deg[H]; k++) { int j = mp.adj[H][k]; if (s.owner[j] == op) a += std::max(0, s.troops[j] - out[j]); } return a - left - in; };
    int r = risk(o); if (r <= 0) return fired; Orders q = o;
    auto used = [&](int i) { int u = 0; for (int k = 0; k < q.k; k++) if (q.o[k].s == i) u += q.o[k].n; return u; };
    for (int k = 0; k < mp.deg[H] && r > 0; k++) { int i = mp.adj[H][k]; if (s.owner[i] != me || (lock >> i & 1)) continue; int x = std::min(r, s.troops[i] - used(i)); if (x > 0) { q.add(i, H, x); r = risk(q); } }
    // 收回大本营派出的兵：先收派往非敌方的，再收派往敌方的
    for (int pass = 0; pass < 2 && r > 0; pass++) for (int k = 0; k < q.k && r > 0; k++) if (q.o[k].s == H && ((s.owner[q.o[k].d] == op) == (pass == 1))) { int x = pass ? q.o[k].n : std::min(q.o[k].n, r); q.o[k].n -= x; if (!q.o[k].n) q.o[k--] = q.o[--q.k]; r = risk(q); }
    // 改派相邻己方据点已下令的兵
    for (int k = 0; k < q.k && r > 0; k++) { int i = q.o[k].s; if (i == H || q.o[k].d == H || (lock >> i & 1) || !(mp.nb[H] >> i & 1)) continue; int x = std::min(q.o[k].n, r); q.o[k].n -= x; q.add(i, H, x); if (!q.o[k].n) q.o[k--] = q.o[--q.k]; r = risk(q); }
    if (r <= 0) { o = q; fired |= 2; }
  }
  return fired;
}
