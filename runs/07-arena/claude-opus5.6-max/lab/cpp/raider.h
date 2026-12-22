// 进攻型陪练（lab/rivals/raider）的 C++ 移植：策略函数逐条对应，外加同样结构的短推演选方案
#pragma once
#include "sim.h"
struct RPar { double rho, holdf, push; };
static const RPar R_PARS[8] = {{0.5, 0.7, 1.0}, {0.0, 0.4, 2.0}, {1.0, 0.7, 1.0}, {0.5, 0.0, 1.0}, {0.5, 1.0, 0.3}, {0.0, 0.0, 3.0}, {1.0, 1.0, 0.0}, {0.2, 0.3, 0.0}};
static const RPar R_OPARS[4] = {{0.5, 0.7, 1.0}, {0.0, 0.2, 1.0}, {1.0, 1.0, 0.5}, {0.0, 0.0, 4.0}};
inline void raider_policy(const State& S, int p, const RPar& par, const double* bias, Orders& O) {
  const Map& mp = *S.mp; const int N = mp.n, q = 1 - p, base = mp.base[p], eb = mp.base[q]; const int *db = mp.dist[base], *de = mp.dist[eb]; const int* tr = S.troops; const int8_t* own = S.owner;
  int left = TURNS - S.turn, H = std::min(left, 14); constexpr int MD = 40; int th[MAXN] = {}, mb[MD] = {}, fb[MD] = {}, av[MAXN], mine[MAXN], nm = 0;
  for (int i = 0; i < N; i++) { av[i] = tr[i]; if (own[i] == p) { mine[nm++] = i; mb[db[i]] += tr[i]; } else if (own[i] == q && tr[i]) { fb[db[i]] += tr[i]; for (int k = 0; k < mp.deg[i]; k++) th[mp.adj[i][k]] += tr[i]; } }
  int a1 = 0; for (int k = 0; k < mp.deg[eb]; k++) if (own[mp.adj[eb][k]] == p) a1 += tr[mp.adj[eb][k]];
  if (a1 > tr[eb] + th[eb]) for (int k = 0; k < mp.deg[eb]; k++) { int i = mp.adj[eb][k]; if (own[i] == p && tr[i]) { O.add(i, eb, tr[i]); av[i] = 0; } }
  int slack[MD]; for (int& x : slack) x = 999; int m = 0, f = fb[0];
  for (int k = 1; k < 5; k++) { m += mb[k - 1]; f += fb[k]; if (fb[k] || (k >= 2 && slack[k - 2] < 999)) slack[k - 1] = m + 3 * (k - 1) - f; }
  for (int d = 0; d < 4; d++) { int lack = -slack[d]; if (lack <= 0) continue; int back[MAXN], nb = 0; for (int x = 0; x < nm; x++) if (db[mine[x]] == d + 1 && av[mine[x]] > 0) back[nb++] = mine[x];
    std::stable_sort(back, back + nb, [&](int a, int b) { return av[a] > av[b]; });
    for (int x = 0; x < nb; x++) { int i = back[x], a = std::min(av[i], lack); for (int k = 0; k < mp.deg[i]; k++) { int j = mp.adj[i][k]; if (db[j] == d && own[j] == p) { O.add(i, j, a); av[i] -= a; lack -= a; break; } } if (lack <= 0) break; } slack[d] = 0; }
  uint32_t om = own_mask(S, p), oq = own_mask(S, q), fedq = flood(mp, 1u << eb, oq), fedp = flood(mp, 1u << base, om); int hold[MAXN] = {}, crit[MAXN] = {}, need[MAXN] = {}, pool[MAXN] = {}; double score[MAXN] = {};
  for (int x = 0; x < nm; x++) { int i = mine[x]; if (th[i] && i != base && (fedp >> i & 1)) { int c = 0; if (mp.deg[i] > 1) { c = sum_value(mp, fedp & ~flood(mp, 1u << base, om & ~(1u << i))) - mp.value[i]; crit[i] = c; } double w = par.holdf * (0.4 + 0.2 * mp.value[i] + 0.1 * c); hold[i] = (int)(th[i] * (w < 1.0 ? w : 1.0)); } }
  for (int x = 0; x < nm; x++) if (av[mine[x]] > 0) for (int k = 0; k < mp.deg[mine[x]]; k++) pool[mp.adj[mine[x]][k]] += av[mine[x]];
  struct C { double s; int j; } cand[MAXN]; int nc = 0;
  for (int j = 0; j < N; j++) { int o = own[j]; if (o == p) { if (th[j] > tr[j] && j != base) score[j] = 1.2 * (mp.value[j] + crit[j]) * H / (th[j] + 4); continue; }
    int g = tr[j], r = th[j], v = mp.value[j], nd; double sc;
    if (o == q) { nd = g + (int)(par.rho * r) + 1; double gain = (fedq >> j & 1) ? 2.0 * v * H : v * H; gain += 6;
      if (pool[j] > g && (fedq >> j & 1) && j != eb && mp.deg[j] > 1) { uint32_t cut = fedq & ~flood(mp, 1u << eb, oq & ~(1u << j)) & ~(1u << j); for (uint32_t z = cut; z; z &= z - 1) { int i = __builtin_ctz(z); gain += mp.value[i] * std::min(H, 7) + 0.35 * tr[i]; } }
      sc = gain * (1 + par.push / (1.0 + de[j])) / (nd + 3); if (j == eb) sc = 400.0 / (nd + 3);
    } else { nd = g + 1; if (r > 0) nd += (int)(par.rho * std::min(r, 12)); sc = (v * H * (r ? 1.25 : 1.0) - g) / (nd + 1.0); }
    if (bias) sc *= bias[j]; need[j] = nd; score[j] = sc > 0 ? sc : 0.0; if (pool[j] > g && sc > 0) cand[nc++] = {sc, j}; }
  std::sort(cand, cand + nc, [](const C& a, const C& b) { return a.s != b.s ? a.s > b.s : a.j > b.j; });
  int taken[MAXN], nt = 0; bool ist[MAXN] = {};
  for (int x = 0; x < nc; x++) { int j = cand[x].j, nd = need[j], g = tr[j], tot = 0, dbj = db[j], ns = 0; bool foe = own[j] == q; struct S2 { int a, i; } src[MAXD];
    for (int k = 0; k < mp.deg[j]; k++) { int i = mp.adj[j][k]; if (own[i] != p || av[i] <= 0) continue; int a = av[i]; if (hold[i]) { int h = hold[i] - (foe ? (int)(g * par.holdf) : 0); if (h > 0) a -= h; } if (dbj > db[i]) { int s = slack[db[i]] + (foe ? g : 0); if (a > s) a = s; } if (a > 0) { src[ns++] = {a, i}; tot += a; } }
    if (tot < nd) continue; std::sort(src, src + ns, [](const S2& a, const S2& b) { return a.a != b.a ? a.a > b.a : a.i > b.i; }); int want = foe ? tot : nd;
    for (int k = 0; k < ns; k++) { int a = std::min(src[k].a, want), i = src[k].i; O.add(i, j, a); av[i] -= a; want -= a; if (dbj > db[i] && slack[db[i]] < 999) slack[db[i]] -= a - (foe ? g : 0); if (want <= 0) break; }
    taken[nt++] = j; ist[j] = true; }
  double pot[MAXN]; memcpy(pot, score, sizeof pot); for (int x = 0; x < nt; x++) pot[taken[x]] = 0.1;
  for (int it = 0; it < 6; it++) { bool ch = false; for (int x = 0; x < nm + nt; x++) { int i = x < nm ? mine[x] : taken[x - nm]; double b = pot[i]; for (int k = 0; k < mp.deg[i]; k++) { double y = pot[mp.adj[i][k]] * 0.82; if (y > b) { b = y; ch = true; } } pot[i] = b; } if (!ch) break; }
  for (int x = 0; x < nm; x++) { int i = mine[x], a = av[i] - hold[i], bj = -1; if (a <= 0) continue; double b = 0; for (int k = 0; k < mp.deg[i]; k++) { int j = mp.adj[i][k]; if (pot[j] > b) { b = pot[j]; bj = j; } }
    if (bj < 0 || (own[bj] != p && !ist[bj]) || b * 0.82 <= score[i]) continue; if (db[bj] > db[i]) { int s = slack[db[i]]; if (a > s) a = s; if (a <= 0) continue; if (s < 999) slack[db[i]] -= a; } O.add(i, bj, a); av[i] -= a; }
}
inline double raider_value(const State& s, int me) {
  const Map& mp = *s.mp; int op = 1 - me, left = TURNS - s.turn; double base = s.points[me] - s.points[op]; if (left <= 0) return base + (base > 0 ? 3000 : base < 0 ? -3000 : 0);
  uint32_t fm = supplied(s, me), fo = supplied(s, op); int prod = sum_value(mp, fm) - sum_value(mp, fo); double mat = 0; for (int i = 0; i < mp.n; i++) { if (s.owner[i] == me) mat += (fm >> i & 1) ? s.troops[i] : 0.5 * s.troops[i]; else if (s.owner[i] == op) mat -= (fo >> i & 1) ? s.troops[i] : 0.5 * s.troops[i]; }
  double v = base + left * (prod + mat / 13);
  for (int w = 0; w < 2; w++) { int p = w ? op : me, q = 1 - p, sg = w ? 1 : -1, b = mp.base[p], g1 = s.troops[b], e1 = 0; for (int k = 0; k < mp.deg[b]; k++) { int i = mp.adj[b][k]; if (s.owner[i] == p) g1 += s.troops[i]; else if (s.owner[i] == q) e1 += s.troops[i]; }
    if (e1 > g1) v += sg * (600 + 20 * (e1 - g1)); else if (e1 > s.troops[b]) v += sg * 60; int e2 = e1; for (int i = 0; i < mp.n; i++) if (mp.dist[b][i] == 2 && s.owner[i] == q) e2 += s.troops[i]; if (e2 > g1 + 3) v += sg * std::min(400, 8 * (e2 - g1 - 3)); }
  return v;
}
struct RaiderMem { bool has = false, hasb = false, haslast = false; RPar par; double bias[MAXN]; double err[4] = {}; State last; Orders mine, pred[4]; void clear() { has = hasb = haslast = false; for (double& e : err) e = 0; } };
inline double raider_roll(State s, int me, const Orders& first, const Orders& ef, const RPar& par, const double* bias, const RPar& op, int depth) {
  for (int k = 0; k < depth; k++) { Orders a, b; const Orders *x = &first, *y = &ef; if (k) { raider_policy(s, me, par, bias, a); raider_policy(s, 1 - me, op, nullptr, b); x = &a; y = &b; } if (me) step(s, *y, *x); else step(s, *x, *y);
    if (s.winner != -2 && s.turn < TURNS) return s.winner < 0 ? 0 : s.by_base ? (s.winner == me ? 100000 - 500 * k : -(100000 - 500 * k)) : (s.winner == me ? 50000 : -50000); if (s.winner != -2) { if (s.by_base) return s.winner == me ? 100000 - 500 * k : -(100000 - 500 * k); break; } }
  return raider_value(s, me);
}
// trials：候选方案个数（原版在 2 秒时钟下每回合约 8~15 个）
inline void raider_choose(const State& s, int me, RaiderMem& M, int trials, Rng& r, Orders& out) {
  int op = 1 - me, N = s.mp->n; if (M.haslast) for (int z = 0; z < 4; z++) { State t = M.last; if (me) step(t, M.pred[z], M.mine); else step(t, M.mine, M.pred[z]); int e = 0; for (int i = 0; i < N; i++) e += std::abs((s.owner[i] == op ? s.troops[i] : 0) - (t.owner[i] == op ? t.troops[i] : 0)); M.err[z] = 0.8 * M.err[z] + std::min(e, 60); }
  int oz = 0; for (int z = 1; z < 4; z++) if (M.err[z] < M.err[oz]) oz = z; int oz2 = oz != 3 ? 3 : 0; for (int z = 0; z < 4; z++) { M.pred[z] = Orders(); raider_policy(s, op, R_OPARS[z], nullptr, M.pred[z]); }
  double bv = -1e18; RPar bp = R_OPARS[0]; bool bh = false; double bb[MAXN]; Orders bo;
  auto trial = [&](const RPar& par, const double* bias) { Orders f; raider_policy(s, me, par, bias, f); double v = raider_roll(s, me, f, M.pred[oz], par, bias, R_OPARS[oz], 7); if (v > bv) v = 0.6 * v + 0.4 * raider_roll(s, me, f, M.pred[oz2], par, bias, R_OPARS[oz2], 7); if (v > bv) { bv = v; bp = par; bh = bias; double t[MAXN]; if (bias) { memcpy(t, bias, sizeof t); memcpy(bb, t, sizeof t); } bo = f; } };
  if (M.has) trial(M.par, M.hasb ? M.bias : nullptr); else trial(R_PARS[0], nullptr);
  for (int z = 0; z < trials; z++) { if (z < 8) { double c[MAXN]; if (bh) memcpy(c, bb, sizeof c); trial(R_PARS[(z + s.turn) % 8], z % 2 && bh ? c : nullptr); } else { double c[MAXN]; for (int i = 0; i < N; i++) c[i] = bh ? bb[i] : 1.0; static const double W[6] = {0.0, 0.3, 0.6, 1.5, 2.5, 5.0}; int k = 1 + (r.uni() < 0.5f ? 0 : 1 + r.below(2)); while (k--) c[r.below(N)] = W[r.below(6)]; RPar q = bp; trial(q, c); } }
  M.has = true; M.par = bp; M.hasb = bh; if (bh) memcpy(M.bias, bb, sizeof bb); M.haslast = true; M.last = s; M.mine = bo; out = bo;
}
