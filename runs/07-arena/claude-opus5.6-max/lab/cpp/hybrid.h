// 推理端混合搜索：网络给候选和对手预测，进攻型策略函数做快速推演，挑平均结果最好的候选
#pragma once
#include "nets2.h"
#include "guard.h"
#include "raider.h"
#include "phi.h"
// 小价值网络（直接输出胜负期望），由环境变量 SMALLV 指定权重文件；leaf=3 时使用
inline const sml::Params<float>* small_net() { static sml::Params<float>* p = [] { auto* q = (sml::Params<float>*)aligned_alloc(64, (sizeof(sml::Params<float>) + 63) / 64 * 64); const char* n = getenv("SMALLV"); FILE* f = n ? fopen(n, "rb") : nullptr; int h[4]; if (!f || fread(h, 4, 4, f) != 4 || h[1] != sml::D || h[2] != sml::L || fread(q, sizeof *q, 1, f) != 1) { fprintf(stderr, "SMALLV load fail\n"); exit(1); } fclose(f); return q; }(); return p; }
struct HyCfg { int nets = 3, heur = 2, depth = 6; double prior = 0.05, scale = 400; int opp = 3; double temp = 0.5; int leaf = 0; double beta = 0; int rnd = 0; int eT = 0, eD = 8, eR = 20, eOpp = 2; const sml::Params<float>* sv = nullptr; };
inline const sml::Params<float>* load_small(const char* n) { auto* q = (sml::Params<float>*)aligned_alloc(64, (sizeof(sml::Params<float>) + 63) / 64 * 64); FILE* f = fopen(n, "rb"); int h[4]; if (!f || fread(h, 4, 4, f) != 4 || h[1] != sml::D || h[2] != sml::L || fread(q, sizeof *q, 1, f) != 1) { fprintf(stderr, "small load fail %s\n", n); exit(1); } fclose(f); return q; }
struct HyMem { bool has = false; State last; Orders mine, pred[8]; double err[8]; void clear() { has = false; for (double& e : err) e = 0; } };
static const RPar HY_FOE[8] = {{0.5, 0.7, 1.0}, {0.5, 0.7, 1.0}, {0.5, 0.7, 1.0}, {0.0, 0.0, 4.0}, {1.0, 1.0, 0.5}, {0.5, 0.7, 1.0}, {0.0, 0.2, 1.0}, {0.5, 0.7, 1.0}};
inline void bot_stream(const State& s, int p, Orders& o, float frac = 1.f);
inline double hy_roll(const Params<float>* p, State s, int me, const Orders& a, const Orders& b, int depth, double scale, int leaf, const RPar& fp, const sml::Params<float>* sv = nullptr, bool soft = false) {
  if (me) step(s, b, a); else step(s, a, b);
  for (int k = 1; k < depth && s.winner == -2; k++) { Orders x, y; raider_policy(s, me, R_PARS[0], nullptr, x); if (fp.rho < 0) bot_stream(s, 1 - me, y); else raider_policy(s, 1 - me, fp, nullptr, y); if (me) step(s, y, x); else step(s, x, y); }
  if (soft && s.winner != -2 && !s.by_base) { double d = s.points[me] - s.points[1 - me]; return d > 0 ? 0.7 + 0.3 * std::min(1.0, d / 12) : d < 0 ? -0.7 - 0.3 * std::min(1.0, -d / 12) : 0; }  // 打满回合：按分差细分
  if (s.winner != -2) return s.winner < 0 ? 0 : s.winner == me ? 1 : -1;
  if (leaf == 3) { static thread_local sml::Cache<float> c; sml::forward(sv ? *sv : *small_net(), s, me, c); return c.v; }
  if (leaf) { static thread_local Cache<float> c; forward(*p, s, me, c); double v = c.v + phi(s, me); if (leaf == 2) return v; forward(*p, s, 1 - me, c); return 0.5 * (v - c.v - phi(s, 1 - me)); }
  return std::tanh(raider_value(s, me) / scale);
}
inline void hybrid_act(const Params<float>& p, const State& s, int me, const HyCfg& h0, Rng& r, Orders& out, HyMem* mem = nullptr) {
  HyCfg h = h0; if (s.turn < h.eT) { h.depth = h.eD; h.rnd = h.eR; h.opp = h.eOpp; }
  static thread_local Cache<float> c; Orders A[40], B[8]; int na = 0, nb = 0; forward(p, s, me, c);
  for (int i = 0; i < h.nets; i++) { act(p, c, s, me, i ? (float)h.temp : 0.f, r, A[na], (Act*)nullptr); guard(s, me, A[na++], 3); }
  // heur 个启发式候选；opp 是对手预测的位掩码：1 网络最大 2 突袭默认 4 网络采样 8 突袭激进 16 突袭保守 32 不动
  static const int HP_[8] = {0, 5, 2, 1, 3, 4, 6, 7}; for (int i = 0; i < h.heur; i++) { raider_policy(s, me, R_PARS[HP_[i]], nullptr, A[na]); guard(s, me, A[na++], 3); }
  // rnd 个随机扰动候选：给突袭型策略的目标打分乘上随机偏置
  static const double W_[6] = {0.0, 0.3, 0.6, 1.5, 2.5, 5.0}; for (int i = 0; i < h.rnd && na < 40; i++) { double bias[MAXN]; for (double& b : bias) b = 1; int k = 1 + r.below(3); while (k--) bias[r.below(s.mp->n)] = W_[r.below(6)]; raider_policy(s, me, R_PARS[r.below(8)], bias, A[na]); guard(s, me, A[na++], 3); }
  // 应手：每一位一个模型；id 与 HY_FOE 对齐（0 网络最大，1 突袭默认，2 网络采样，3 激进，4 保守，5 不动，6 激进留守少）
  double w[8], ws = 0; int id[8]; if (mem && mem->has && h.beta > 0) { int T = 5; for (int i = 0; i < s.mp->n; i++) if (s.owner[i] == 1 - me) T += s.troops[i];
    for (int z = 0; z < 7; z++) if (h.opp >> z & 1) { State t = mem->last; if (me) step(t, mem->pred[z], mem->mine); else step(t, mem->mine, mem->pred[z]); int e = 0; for (int i = 0; i < s.mp->n; i++) e += std::abs((s.owner[i] == 1 - me ? s.troops[i] : 0) - (t.owner[i] == 1 - me ? t.troops[i] : 0)); mem->err[z] = 0.75 * mem->err[z] + 0.25 * std::min(1.0, (double)e / T); } }
  if (h.opp & 5) forward(p, s, 1 - me, c); double me_ = 1e9; if (mem) for (int z = 0; z < 7; z++) if (h.opp >> z & 1) me_ = std::min(me_, mem->err[z]);
  for (int z = 0; z < 7; z++) if (h.opp >> z & 1) { if (z == 0 || z == 2) act(p, c, s, 1 - me, z ? 1.f : 0.f, r, B[nb], (Act*)nullptr); else if (z != 5) raider_policy(s, 1 - me, HY_FOE[z], nullptr, B[nb]); id[nb] = z; w[nb] = mem && h.beta > 0 ? std::exp(-h.beta * (mem->err[z] - me_)) + 0.05 : 1; if (mem) mem->pred[z] = B[nb]; ws += w[nb]; nb++; }
  double best = -1e9; int bi = 0; for (int i = 0; i < na; i++) { double v = 0; for (int j = 0; j < nb; j++) v += w[j] * hy_roll(&p, s, me, A[i], B[j], h.depth, h.scale, h.leaf, HY_FOE[id[j]], h.sv); v = v / ws + (i == 0 ? h.prior : i >= h.nets ? -h.prior : 0); if (v > best) { best = v; bi = i; } } out = A[bi]; if (mem) { mem->has = true; mem->last = s; mem->mine = out; }
}
// 顺序搜索：先评网络首选与启发式候选，再不断变异当前最好的启发式方案（目标偏置）；第一种应手下明显落后就提前淘汰。B 为推演次数预算
// 只为一个据点按网络分布采样指令
inline void act_node(const Params<float>& p, const Cache<float>& c, const State& s, int me, int i, float temp, Rng& r, Orders& o) {
  static thread_local Dec<float> d; int q = s.troops[i]; if (q <= 0) return; decide(p, c, s, me, i, q, 0, -1, 0, d); int a = pick(d, temp, r); if (!a) return; int j = s.mp->adj[i][(a - 1) / K], x = d.amt[a]; o.add(i, j, x); q -= x; if (q <= 0) return;
  decide(p, c, s, me, i, q, 1, j, x, d); a = pick(d, temp, r); if (a) o.add(i, s.mp->adj[i][(a - 1) / K], d.amt[a]); }
// 冲家流：每个据点把全部兵沿最短路推向对方大本营，挡路的打得动才打（与 lab/rivals/x_rush 相同）
inline void bot_stream(const State& s, int p, Orders& o, float frac) { const Map& mp = *s.mp; const int* d = mp.dist[mp.base[1 - p]]; for (int i = 0; i < mp.n; i++) if (s.owner[i] == p && s.troops[i]) { int b = -1; auto w = [&](int v) { return s.owner[v] == p ? 0 : s.troops[v]; }; for (int k = 0; k < mp.deg[i]; k++) { int v = mp.adj[i][k]; if (b < 0 || d[v] < d[b] || (d[v] == d[b] && w(v) < w(b))) b = v; } if (s.owner[b] == p || s.troops[i] > s.troops[b]) o.add(i, b, std::max(1, (int)std::ceil(frac * s.troops[i]))); } }
struct SeqMem { bool has = false; RPar par; double bias[MAXN]; bool last = false; State prev; Orders mine; double err[4] = {}; };
struct SeqCfg { int B = 25, depth = 2, heur = 4, reps = 3; double prior = 0.05, margin = 0.04; int net = 1; const sml::Params<float>* sv = nullptr; int early = 0, eB = 60; int netopp = 0; double nsp = 0, nst = 0.6; int endx = 0; int adapt = 0; };
inline void seq_act(const Params<float>& p, const State& s, int me, const SeqCfg& h, Rng& r, Orders& out, SeqMem& mem, double* val = nullptr) {
  static thread_local Cache<float> c; static const RPar F_[3] = {{0.5, 0.7, 1.0}, {0.0, 0.0, 4.0}, {1.0, 1.0, 0.5}}; Orders rep[4]; RPar fp[4]; int nr = 0;
  Orders A; bool hasnet = h.net; if (hasnet) { forward(p, s, me, c); act(p, c, s, me, 0.f, r, A, (Act*)nullptr); guard(s, me, A, 3); }
  if (h.netopp) { forward(p, s, 1 - me, c); act(p, c, s, 1 - me, 0.f, r, rep[nr], (Act*)nullptr); fp[nr++] = F_[0]; }
  for (int j = 0; j < h.reps; j++) { raider_policy(s, 1 - me, F_[j], nullptr, rep[nr]); fp[nr++] = F_[j]; }
  if (h.adapt) { // 用上回合真实结果检验四个模型；冲家流明显更准时，顶替最不准的那个，放到最前
    int op = 1 - me; if (mem.last) { int T = 5; for (int i = 0; i < s.mp->n; i++) if (s.owner[i] == op) T += s.troops[i]; for (int z = 0; z < 4; z++) { Orders q; if (z < 3) raider_policy(mem.prev, op, F_[z], nullptr, q); else bot_stream(mem.prev, op, q); State t = mem.prev; if (me) step(t, q, mem.mine); else step(t, mem.mine, q); int e = 0; for (int i = 0; i < s.mp->n; i++) e += std::abs((s.owner[i] == op ? s.troops[i] : 0) - (t.owner[i] == op ? t.troops[i] : 0)); mem.err[z] = 0.7 * mem.err[z] + 0.3 * std::min(1.0, (double)e / T); } }
    double lo = std::min({mem.err[0], mem.err[1], mem.err[2]}); if (mem.last && s.turn >= 3 && mem.err[3] < 0.6 * lo) { int w = 0; for (int z = 1; z < 3; z++) if (mem.err[z] > mem.err[w]) w = z; for (int z = w; z > 0; z--) { rep[z] = rep[z - 1]; fp[z] = fp[z - 1]; } rep[0] = Orders(); bot_stream(s, op, rep[0]); fp[0] = RPar{-1, 0, 0}; } }
  int used = 0, B = s.turn < h.early ? h.eB : h.B, rem = TURNS - s.turn, dep = rem <= h.endx ? rem : h.depth; double best = -1e9, part[4] = {-1e9, -1e9, -1e9, -1e9}, hb = -1e9; RPar bp = R_PARS[0]; double bb[MAXN]; for (double& x : bb) x = 1;
  auto evalc = [&](const Orders& a, double prior) { double sum = 0, pm[4]; for (int j = 0; j < nr; j++) { sum += hy_roll(&p, s, me, a, rep[j], dep, 400, 3, fp[j], h.sv, h.endx > 0); used++; pm[j] = sum / (j + 1) + prior; if (j + 1 < nr && pm[j] < part[j] - h.margin) return -1e8 + pm[j]; } if (pm[nr - 1] > best) { best = pm[nr - 1]; memcpy(part, pm, sizeof pm); out = a; } return pm[nr - 1]; };
  if (hasnet) evalc(A, h.prior);
  auto heur = [&](const RPar& q, const double* b) { Orders o; raider_policy(s, me, q, b, o); guard(s, me, o, 3); double v = evalc(o, 0); if (v > hb) { hb = v; bp = q; if (b != bb) { if (b) memcpy(bb, b, sizeof bb); else for (double& x : bb) x = 1; } } };
  if (mem.has) heur(mem.par, mem.bias); static const int HP_[8] = {0, 5, 2, 1, 3, 4, 6, 7}; for (int i = 0; i < h.heur && used < B; i++) heur(R_PARS[HP_[i]], nullptr);
  uint64_t keys[256]; int nkey = 0, dups = 0; static const double W_[6] = {0.0, 0.3, 0.6, 1.5, 2.5, 5.0}; while (used < B) { if (hasnet && h.nsp > 0 && r.uni() < h.nsp) { Orders o; if (h.nst > 0) act(p, c, s, me, (float)h.nst, r, o, (Act*)nullptr);
      else { int own_[MAXN], k = 0; for (int i = 0; i < s.mp->n; i++) if (s.owner[i] == me && s.troops[i] > 0) own_[k++] = i; if (!k) break; uint32_t ch = 0; int m = 1 + r.below(3); while (m--) ch |= 1u << own_[r.below(k)]; for (int q = 0; q < out.k; q++) if (!(ch >> out.o[q].s & 1)) o.o[o.k++] = out.o[q]; for (uint32_t z = ch; z; z &= z - 1) act_node(p, c, s, me, __builtin_ctz(z), (float)-h.nst, r, o); }
      guard(s, me, o, 3); uint64_t key = 0; for (int q = 0; q < o.k; q++) key += (uint64_t)(o.o[q].s * 1000003 + o.o[q].d) * 7919 + o.o[q].n * 0x9E3779B97F4A7C15ull; bool dup = false; for (int q = 0; q < nkey; q++) dup |= keys[q] == key; if (dup) { if (++dups > 200) break; continue; } if (nkey < 256) keys[nkey++] = key; evalc(o, 0); continue; } double b[MAXN]; memcpy(b, bb, sizeof b); int k = 1 + r.below(3); while (k--) b[r.below(s.mp->n)] = W_[r.below(6)]; RPar q = r.uni() < 0.6f ? bp : R_PARS[r.below(8)]; heur(q, b); }
  if (h.adapt) { mem.last = true; mem.prev = s; mem.mine = out; }
  if (val) *val = part[nr - 1]; mem.has = true; mem.par = bp; memcpy(mem.bias, bb, sizeof bb);
}
