// 自我对弈 PPO 训练器。用法：train 地图 输出目录 分钟数 [线程] [初始权重] [lr] [起始熵] [种子]
#include "nets2.h"
#include "heur.h"
#include "phi.h"
#include "raider.h"
#include "hybrid.h"
#include <thread>
#include <barrier>
#include <chrono>
#include <memory>
#include <atomic>
#include <sys/stat.h>
typedef Params<float> PF;
static double now() { return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
struct Sample { State s; Act a; float v, rew, adv, ret; bool done; int8_t me; };
struct Env { State s; int kind, seat, snap, ht; float temp; HP hp; RPar rp; double bias[MAXN]; int trials; RaiderMem rm; SeqMem sq; SeqCfg sc; Rng r{1}; };
constexpr int T = 32, NENV = 96, MB = 8;
static std::vector<Map> maps; static PF net, grad, mom, vel, ema; static Trans<float> tr; static std::vector<std::unique_ptr<PF>> pool;
static float LR = 5e-4f, ENT = 0.01f, CLIP = 0.2f; static int NT = 4, EPOCHS = 2;
struct Stat { double w[9] = {}, c[9] = {}; double len = 0, ng = 0, bybase = 0, ent = 0, nd = 0, vl = 0, ns = 0, kl = 0, retvar = 0; void add(const Stat& o) { double* a = (double*)this; const double* b = (const double*)&o; for (size_t i = 0; i < sizeof(Stat) / 8; i++) a[i] += b[i]; } };
struct Worker { Rng rng{1}; std::vector<Env> env; std::vector<Sample> buf; std::vector<int> idx; PF g; Stat st; double am = 0, as = 0; };
static PF* segP = nullptr; static const sml::Params<float>* segV = nullptr;  // 搜索版陪练
static void reset_env(Env& e, Rng& r) {
  e.s.reset(&maps[r.below(maps.size())]); float u = r.uni(); e.seat = r.below(2); e.r = Rng(r.next()); e.snap = -1; e.ht = -1;
  if (u < 0.55f || (u < 0.72f && pool.empty())) e.kind = 0;
  else if (u < 0.72f) { e.kind = 1; float q = r.uni(); e.temp = q < 0.4f ? 0.f : q < 0.7f ? 0.4f : 1.f; int n = pool.size(); e.snap = r.uni() < 0.5f ? r.below(n) : std::max(0, n - 1 - r.below(std::min(n, 8))); }
  else { e.kind = 2; float q = r.uni(); e.ht = q < 0.04f ? 0 : q < 0.05f ? 1 : q < 0.20f ? 2 : q < 0.40f ? 3 : q < 0.70f || !segP ? 4 : 5; e.sq.has = false; e.sc = SeqCfg(); e.sc.B = 10 + r.below(16); e.sc.sv = segV; e.sc.nsp = 0.5; e.sc.nst = 1.0; float z = r.uni(); e.hp = z < 0.1f ? def_hp() : z < 0.6f ? elite_hp(r) : rand_hp(r);
    e.rp = r.uni() < 0.5f ? R_PARS[r.below(8)] : RPar{r.uni() * 1.1, r.uni() * 1.1, r.uni() * 4}; for (double& b : e.bias) b = 1.0; if (r.uni() < 0.5f) for (int k = 0; k < MAXN; k++) e.bias[k] = std::exp(0.6 * (r.uni() * 2 - 1)); e.trials = 1 + r.below(9); e.rm.clear(); }
}
static void rollout(Worker& w) {
  static thread_local Cache<float> c; w.buf.clear(); w.st = Stat();
  for (auto& e : w.env) {
    size_t tail[2][T + 1]; int cnt[2] = {0, 0}; int seats = e.kind == 0 ? 3 : 1 << e.seat; int kind0 = e.kind; (void)kind0;
    // 同一条轨迹内环境可能中途重置，seat 随之变化，所以逐步按 seat 记链
    std::vector<size_t> chain; std::vector<std::vector<size_t>> chains; int cid[2] = {-1, -1};
    auto open = [&]() { seats = e.kind == 0 ? 3 : 1 << e.seat; for (int p = 0; p < 2; p++) { cid[p] = -1; if (seats >> p & 1) { cid[p] = chains.size(); chains.emplace_back(); } } };
    open(); std::vector<float> boot;
    for (int t = 0; t < T; t++) {
      Orders o[2]; size_t id[2]; float ph[2];
      for (int p = 0; p < 2; p++) {
        if (seats >> p & 1) { forward(net, e.s, p, c); Sample sm; sm.s = e.s; sm.me = p; sm.v = c.v; sm.done = false; act(net, c, e.s, p, 1.f, w.rng, o[p], &sm.a); id[p] = w.buf.size(); w.buf.push_back(sm); chains[cid[p]].push_back(id[p]); ph[p] = phi(e.s, p); }
        else if (e.kind == 1) { forward(*pool[e.snap], e.s, p, c); act(*pool[e.snap], c, e.s, p, e.temp, w.rng, o[p], (Act*)nullptr); }
        else if (e.ht == 0) bot_tanchi(e.s, p, o[p]); else if (e.ht == 1) bot_sanbing(e.s, p, e.r, o[p]); else if (e.ht == 2) bot_smart(e.s, p, e.hp, e.r, o[p]); else if (e.ht == 3) raider_policy(e.s, p, e.rp, e.bias, o[p]); else if (e.ht == 4) raider_choose(e.s, p, e.rm, e.trials, e.r, o[p]); else seq_act(*segP, e.s, p, e.sc, e.r, o[p], e.sq);
      }
      step(e.s, o[0], o[1]); bool dn = e.s.winner != -2;
      for (int p = 0; p < 2; p++) if (seats >> p & 1) { Sample& sm = w.buf[id[p]]; sm.done = dn; sm.rew = phi(e.s, p) - ph[p]; if (dn) sm.rew += e.s.winner < 0 ? 0.f : e.s.winner == p ? 1.f : -1.f; }
      if (dn) {
        int k = e.kind == 0 ? 0 : e.kind == 1 ? 1 : 2 + e.ht; w.st.c[k]++; w.st.w[k] += e.kind == 0 ? 0.5 : e.s.winner < 0 ? 0.5 : e.s.winner == e.seat;
        w.st.len += e.s.turn; w.st.ng++; w.st.bybase += e.s.by_base; reset_env(e, w.rng); open();
      }
    }
    for (int p = 0; p < 2; p++) if (seats >> p & 1) { auto& ch = chains[cid[p]]; if (ch.empty()) continue; forward(net, e.s, p, c); float nv = c.v, a = 0; for (int q = (int)ch.size() - 1; q >= 0; q--) { Sample& m = w.buf[ch[q]]; float d = m.rew + nv - m.v; a = d + 0.95f * a; m.adv = a; m.ret = a + m.v; nv = m.v; } }
    for (auto& ch : chains) { if (ch.empty() || !w.buf[ch.back()].done) continue; float nv = 0, a = 0; for (int q = (int)ch.size() - 1; q >= 0; q--) { Sample& m = w.buf[ch[q]]; float d = m.rew + nv - m.v; a = d + 0.95f * a; m.adv = a; m.ret = a + m.v; nv = m.v; } }
    (void)tail; (void)cnt;
  }
  w.am = w.as = 0; for (auto& m : w.buf) { w.am += m.adv; w.as += (double)m.adv * m.adv; } w.idx.resize(w.buf.size()); for (size_t i = 0; i < w.idx.size(); i++) w.idx[i] = i;
}
static void grad_mb(Worker& w, int mb, float mean, float inv, float scale) {
  static thread_local Cache<float> c; static thread_local Grads<float> gr; static thread_local Dec<float> d; memset(&w.g, 0, sizeof w.g);
  size_t lo = w.idx.size() * mb / MB, hi = w.idx.size() * (mb + 1) / MB; const float wp = 0.125f;
  for (size_t q = lo; q < hi; q++) {
    const Sample& m = w.buf[w.idx[q]]; const State& s = m.s; int me = m.me; forward(net, s, me, c); gr.zero(); float A = (m.adv - mean) * inv; A = clipf(A, 5);
    float e = c.v - m.ret; gr.dv = scale * e; w.st.vl += e * e; w.st.retvar += m.ret * m.ret; w.st.ns++;
    for (uint32_t z = c.mine; z; z &= z - 1) { int i = __builtin_ctz(z), r = s.troops[i], jp = -1, x = 0;
      for (int rd = 0; rd < 2; rd++) { int ch = rd ? m.a.c2[i] : m.a.c1[i]; if (ch < 0) break; decide(net, c, s, me, i, r, rd, jp, x, d);
        float lp = std::log(d.pr[ch] + 1e-12f), old = rd ? m.a.l2[i] : m.a.l1[i], ratio = std::exp(clipf(lp - old, 3)), H = 0; for (int k = 0; k < d.m; k++) if (d.pr[k] > 1e-9f) H -= d.pr[k] * std::log(d.pr[k]);
        w.st.ent += H; w.st.nd++; w.st.kl += old - lp;
        float gp = -A * ratio; if ((A > 0 && ratio > 1 + CLIP) || (A < 0 && ratio < 1 - CLIP)) gp = 0;
        float dl[MAXD * K + 1]; for (int k = 0; k < d.m; k++) dl[k] = d.pr[k] > 1e-9f ? scale * wp * (gp * ((k == ch) - d.pr[k]) + ENT * d.pr[k] * (std::log(d.pr[k]) + H)) : 0.f;
        decide_back(net, *s.mp, d, dl, w.g, gr);
        if (rd == 0 && ch > 0) { jp = s.mp->adj[i][(ch - 1) / K]; x = d.amt[ch]; r -= x; } else break; } }
    backward(net, tr, c, gr, w.g);
  }
}
static void save(const PF& p, const std::string& f) { std::string t = f + ".tmp"; FILE* o = fopen(t.c_str(), "wb"); int h[4] = {F, D, L, Z}; fwrite(h, 4, 4, o); fwrite(&p, sizeof p, 1, o); fclose(o); rename(t.c_str(), f.c_str()); }
static bool load(PF& p, const char* f) { FILE* o = fopen(f, "rb"); if (!o) return false; int h[4]; bool ok = fread(h, 4, 4, o) == 4 && h[0] == F && h[1] == D && h[2] == L && h[3] == Z && fread(&p, sizeof p, 1, o) == 1; fclose(o); return ok; }
int main(int argc, char** argv) {
  maps = load_maps(argv[1]); std::string out = argv[2]; double mins = atof(argv[3]); if (argc > 4) NT = atoi(argv[4]); mkdir(out.c_str(), 0755);
  init_params(net, 11); if (argc > 5 && strcmp(argv[5], "-")) { if (!load(net, argv[5])) { fprintf(stderr, "load fail\n"); return 1; } }
  float lr0 = argc > 6 ? atof(argv[6]) : 6e-4f, ent0 = argc > 7 ? atof(argv[7]) : 0.02f; uint64_t seed = argc > 8 ? atoi(argv[8]) : 1;
  if (argc > 10) { static PF sp; if (!load(sp, argv[9])) return 1; segP = &sp; segV = load_small(argv[10]); }
  std::vector<std::unique_ptr<Worker>> W; for (int i = 0; i < NT; i++) { W.push_back(std::make_unique<Worker>()); W[i]->rng = Rng(seed * 1000 + i); W[i]->env.resize(NENV); for (auto& e : W[i]->env) { reset_env(e, W[i]->rng); } }
  // 打散初始回合：先各自随机快进若干步
  std::barrier bar(NT + 1); std::atomic<int> cmd{0}; int mbi = 0; float mean = 0, inv = 1, scale = 1; std::vector<std::thread> th;
  for (int i = 0; i < NT; i++) th.emplace_back([&, i] { while (true) { bar.arrive_and_wait(); int c = cmd; if (c == 9) return; if (c == 1) rollout(*W[i]); else if (c == 2) grad_mb(*W[i], mbi, mean, inv, scale); else if (c == 3) { auto& w = *W[i]; for (size_t a = w.idx.size(); a > 1; a--) std::swap(w.idx[a - 1], w.idx[w.rng.below(a)]); } bar.arrive_and_wait(); } });
  auto run = [&](int c) { cmd = c; bar.arrive_and_wait(); bar.arrive_and_wait(); };
  double t0 = now(), tl = t0, samples = 0, lastsave = t0; long adam = 0; Stat acc; int it = 0; size_t np = NP<float>(); double sl = 0; double nextsnap = 60;
  FILE* lg = fopen((out + "/log.txt").c_str(), "a"); int nsave = 0;
  while (true) {
    double el = now() - t0, pr = std::min(1.0, el / (mins * 60)); if (pr >= 1) break;
    LR = lr0 * std::max(0.08, 1 - pr); ENT = ent0 * (float)std::max(0.1, 1 - 1.2 * pr);
    run(1); double am = 0, as = 0, ns = 0; for (auto& w : W) { am += w->am; as += w->as; ns += w->buf.size(); } mean = am / ns; inv = 1 / (std::sqrt(as / ns - (double)mean * mean) + 1e-4f); samples += ns; sl += ns;
    for (int ep = 0; ep < EPOCHS; ep++) { run(3); for (mbi = 0; mbi < MB; mbi++) {
      tr.set(net); scale = MB / ns; run(2); float* G = (float*)&grad; memcpy(G, &W[0]->g, sizeof grad); for (int i = 1; i < NT; i++) { const float* g = (float*)&W[i]->g; for (size_t k = 0; k < np; k++) G[k] += g[k]; }
      double nr = 0; for (size_t k = 0; k < np; k++) nr += (double)G[k] * G[k]; nr = std::sqrt(nr); float cs = nr > 0.5 ? 0.5 / nr : 1; adam++; float b1 = 0.9f, b2 = 0.999f, c1 = 1 - std::pow(b1, (float)adam), c2 = 1 - std::pow(b2, (float)std::min(adam, 100000L));
      float *P = (float*)&net, *M = (float*)&mom, *Q = (float*)&vel; for (size_t k = 0; k < np; k++) { float g = G[k] * cs; M[k] = b1 * M[k] + (1 - b1) * g; Q[k] = b2 * Q[k] + (1 - b2) * g * g; P[k] -= LR * (M[k] / c1) / (std::sqrt(Q[k] / c2) + 1e-6f); } { float *A = (float*)&ema; float d = std::min(0.998f, 1 - 1.f / (adam + 1)); for (size_t k = 0; k < np; k++) A[k] = d * A[k] + (1 - d) * P[k]; } } }
    for (auto& w : W) acc.add(w->st); it++;
    if (el > nextsnap) { pool.push_back(std::make_unique<PF>(ema)); nextsnap = el < 600 ? el + 60 : el + 120; if (pool.size() > 40) pool.erase(pool.begin() + 1 + (it % 20)); }
    if (now() - lastsave > 120) { lastsave = now(); save(net, out + "/latest.bin"); char b[64]; snprintf(b, 64, "/m%03d.bin", (int)(el / 60 + 0.5)); save(ema, out + b); save(ema, out + "/ema.bin"); nsave++; }
    if (now() - tl > 20) { double dt = now() - tl; tl = now(); char b[512]; auto wr = [&](int k) { return acc.c[k] ? 100 * acc.w[k] / acc.c[k] : 0; };
      snprintf(b, 512, "%5.1f分 it%d %.1fM样本 %.0f/s lr%.1e | 熵%.3f kl%.4f v误差%.3f/%.3f | 局长%.0f 攻陷%.0f%% | 对快照%.0f%% 贪吃%.0f%% 战术%.0f%% 突袭%.0f%% 突袭推演%.0f%% 搜索版%.0f%%\n", el / 60, it, samples / 1e6, sl / dt, LR, acc.ent / acc.nd, acc.kl / acc.nd, acc.vl / acc.ns, acc.retvar / acc.ns, acc.len / acc.ng, 100 * acc.bybase / acc.ng, wr(1), wr(2), wr(4), wr(5), wr(6), wr(7));
      fputs(b, lg); fflush(lg); sl = 0; acc = Stat(); }
  }
  save(ema, out + "/final.bin"); save(ema, out + "/ema.bin"); save(net, out + "/latest.bin"); cmd = 9; bar.arrive_and_wait(); for (auto& t : th) t.join(); fclose(lg);
}
