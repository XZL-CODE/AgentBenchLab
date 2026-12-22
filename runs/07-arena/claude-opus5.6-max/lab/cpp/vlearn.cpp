// 专家迭代：用"网络候选 + 启发式候选 + 浅推演 + 小价值网络"的搜索自我对弈，
// 搜索选中的方案教策略网络（交叉熵），TD(λ) 终局结果校准小价值网络。
// 本文件由 exit.cpp 改成只学价值：双方用最终的顺序搜索对弈，策略网络固定。
// 用法：vlearn 地图 策略权重 价值权重 输出目录 分钟 [线程] [种子] [策略lr] [价值lr]
#include "nets2.h"
#include "heur.h"
#include "raider.h"
#include "phi.h"
#include "guard.h"
#include "hybrid.h"
#include <thread>
#include <barrier>
#include <chrono>
#include <memory>
#include <atomic>
#include <sys/stat.h>
typedef Params<float> PB; typedef sml::Params<float> PS;
static double now() { return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
static std::vector<Map> maps; static PB big, gB, mB, vB, eB; static PS sm, gS, mS, vS, eS; static Trans<float> tB; static sml::Trans<float> tS; static std::vector<std::pair<std::shared_ptr<PB>, std::shared_ptr<PS>>> pool;
struct Smp { State s; Act a; float z; int8_t me; bool pol; };
struct Stat { double w[8] = {}, c[8] = {}, net = 0, heur = 0, dec = 0, len = 0, ng = 0, ce = 0, hit = 0, nd = 0, vl = 0, vv = 0, nv = 0; void add(const Stat& o) { double* a = (double*)this; const double* b = (const double*)&o; for (size_t i = 0; i < sizeof(Stat) / 8; i++) a[i] += b[i]; } };
static void to_act(const State& s, int me, const Orders& o, const Aux& ax, Act& a) {
  memset(a.c1, -1, sizeof a.c1); memset(a.c2, -1, sizeof a.c2); const Map& mp = *s.mp;
  for (int i = 0; i < mp.n; i++) { if (s.owner[i] != me || s.troops[i] <= 0) continue; int x[MAXD] = {}; for (int k = 0; k < o.k; k++) if (o.o[k].s == i) for (int q = 0; q < mp.deg[i]; q++) if (mp.adj[i][q] == o.o[k].d) x[q] += o.o[k].n;
    int q1 = -1, q2 = -1; for (int q = 0; q < mp.deg[i]; q++) if (x[q] > 0) { if (q1 < 0 || x[q] > x[q1]) { q2 = q1; q1 = q; } else if (q2 < 0 || x[q] > x[q2]) q2 = q; }
    auto best = [&](int q, int r) { int amt[K]; gen_opts(s, me, i, mp.adj[i][q], r, ax, amt); int b = 0; for (int k = 1; k < K; k++) if (amt[k] > 0 && std::abs(amt[k] - x[q]) < std::abs(amt[b] - x[q])) b = k; x[q] = amt[b]; return 1 + q * K + b; };
    if (q1 < 0) { a.c1[i] = 0; continue; } int r = s.troops[i]; a.c1[i] = best(q1, r); r -= x[q1]; if (r > 0) a.c2[i] = q2 < 0 ? 0 : best(q2, r); }
}
static double roll(const PS& v, State s, int me, const Orders& a, const Orders& b, const RPar& fp, int depth) {
  if (me) step(s, b, a); else step(s, a, b);
  for (int k = 1; k < depth && s.winner == -2; k++) { Orders x, y; raider_policy(s, me, R_PARS[0], nullptr, x); raider_policy(s, 1 - me, fp, nullptr, y); if (me) step(s, y, x); else step(s, x, y); }
  if (s.winner != -2) return s.winner < 0 ? 0 : s.winner == me ? 1 : -1; static thread_local sml::Cache<float> c; sml::forward(v, s, me, c); return clipf(c.v, 1);
}
struct Ex { int ns, nh, depth; float prior, eps; bool netopp; };
static uint64_t hsh(const Orders& o) { uint64_t h = 0; for (int k = 0; k < o.k; k++) { uint64_t x = (uint64_t)(o.o[k].s * 1000003 + o.o[k].d) * 7919 + o.o[k].n; h += x * 0x9E3779B97F4A7C15ull ^ (x << 21); } return h; }
static void expert(const PB& p, const PS& v, const State& s, int me, const Ex& ex, Rng& r, Orders& play, Act* tgt, float& val, Stat* st) {
  static thread_local Cache<float> c; Orders A[16], B[4]; int na = 0, nb = 0; uint64_t h[16]; forward(p, s, me, c); Aux ax = c.ax; bool isnet[16];
  auto put = [&](bool net) { guard(s, me, A[na], 3); h[na] = hsh(A[na]); for (int i = 0; i < na; i++) if (h[i] == h[na]) { A[na] = Orders(); return; } isnet[na++] = net; };
  for (int i = 0; i <= ex.ns; i++) { act(p, c, s, me, i ? 0.7f : 0.f, r, A[na], (Act*)nullptr); put(true); }
  static const int HP_[4] = {0, 5, 2, 1}; for (int i = 0; i < ex.nh; i++) { raider_policy(s, me, i < 4 ? R_PARS[HP_[i]] : RPar{r.uni(), r.uni(), r.uni() * 4}, nullptr, A[na]); put(false); }
  double w[4], ws = 0; auto rep = [&](double x) { w[nb++] = x; ws += x; }; RPar fp[4] = {R_OPARS[0], R_OPARS[0], R_OPARS[3], R_OPARS[2]}; RPar used[4];
  if (ex.netopp) { forward(p, s, 1 - me, c); act(p, c, s, 1 - me, r.uni() < .5f ? 0.f : .5f, r, B[nb], (Act*)nullptr); used[nb] = fp[0]; rep(1.0); } for (int q = 1; q < 4; q++) { raider_policy(s, 1 - me, fp[q], nullptr, B[nb]); used[nb] = fp[q]; rep(1.0); }
  double bs = -1e9, bv = 0; int bi = 0; for (int i = 0; i < na; i++) { double x = 0; for (int j = 0; j < nb; j++) x += w[j] * roll(v, s, me, A[i], B[j], used[j], ex.depth); x /= ws; double sc = x + (i == 0 ? ex.prior : 0); if (sc > bs) { bs = sc; bv = x; bi = i; } }
  val = bv; if (tgt) to_act(s, me, A[bi], ax, *tgt); if (st) { st->dec++; if (bi == 0) st->net++; if (!isnet[bi]) st->heur++; } play = A[r.uni() < ex.eps ? r.below(na) : bi];
}
struct Worker { Rng r{1}; std::vector<Smp> out; PB gb; PS gs; Stat st; };
static void selfplay(Worker& w, int games) {
  w.out.clear(); w.st = Stat(); Rng& r = w.r; static thread_local Cache<float> c;
  for (int g = 0; g < games; g++) { State s; s.reset(&maps[r.below(maps.size())]); float u = r.uni(); int kind = u < .50f ? 0 : u < .60f && !pool.empty() ? 1 : u < .74f ? 2 : u < .78f ? 3 : u < .83f ? 4 : u < .86f ? 5 : 6; float frac = r.uni() < .5f ? 1.f : .6f + .4f * r.uni(); int seat = r.below(2); HP hp = r.uni() < .7f ? elite_hp(r) : rand_hp(r); RPar rp = {r.uni() * 1.1, r.uni() * 1.1, r.uni() * 4}; static thread_local RaiderMem rm; rm.clear(); int tr = 1 + r.below(12); auto old = pool.empty() ? std::pair<std::shared_ptr<PB>, std::shared_ptr<PS>>() : pool[r.below(pool.size())];
    SeqCfg ex; ex.B = 12 + r.below(24); ex.depth = r.uni() < .8f ? 2 : 3; ex.sv = &eS; ex.nsp = 0.5; ex.nst = 1.0; ex.endx = 4; ex.adapt = 1; SeqCfg ox = ex; if (old.second) ox.sv = old.second.get(); SeqMem sm2[2]; float eps = r.uni() < .5f ? 0.f : 0.08f; struct Rec { size_t id; float v; }; std::vector<Rec> tj[2];
    while (s.winner == -2) { Orders o[2]; for (int p = 0; p < 2; p++) { if (kind == 0 || p == seat) { Smp m; m.s = s; m.me = p; m.pol = false; double v; seq_act(eB, s, p, ex, r, o[p], sm2[p], &v); w.st.dec++; if (r.uni() < eps) { o[p] = Orders(); if (r.uni() < .5f) raider_policy(s, p, RPar{r.uni(), r.uni(), r.uni() * 4}, nullptr, o[p]); else { forward(eB, s, p, c); act(eB, c, s, p, 1.f, r, o[p], (Act*)nullptr); } } tj[p].push_back({w.out.size(), (float)v}); w.out.push_back(m); } else if (kind == 1) seq_act(eB, s, p, ox, r, o[p], sm2[p]); else if (kind == 2) raider_choose(s, p, rm, tr, r, o[p]); else if (kind == 3) raider_policy(s, p, rp, nullptr, o[p]); else if (kind == 4) bot_smart(s, p, hp, r, o[p]); else if (kind == 6) bot_stream(s, p, o[p], frac); else { forward(eB, s, p, c); act(eB, c, s, p, 0.3f, r, o[p], (Act*)nullptr); guard(s, p, o[p], 3); } } step(s, o[0], o[1]); }
    for (int p = 0; p < 2; p++) { float G = s.winner < 0 ? 0 : s.winner == p ? 1 : -1; for (int k = (int)tj[p].size() - 1; k >= 0; k--) { Smp& m = w.out[tj[p][k].id]; m.z = G; G = 0.92f * G + 0.08f * clipf(tj[p][k].v, 1); } }
    w.st.c[kind]++; w.st.w[kind] += kind == 0 ? .5 : s.winner < 0 ? .5 : s.winner == seat; w.st.len += s.turn; w.st.ng++; }
}
static std::vector<Smp> buf; static size_t bufp = 0; constexpr size_t CAPB = 120000;
static void train_pol(Worker& w, int n, float scale) {
  static thread_local Cache<float> c; static thread_local Grads<float> gr; static thread_local Dec<float> d; memset(&w.gb, 0, sizeof w.gb);
  for (int q = 0; q < n; q++) { const Smp& m = buf[w.r.below(buf.size())]; const State& s = m.s; int me = m.me; forward(big, s, me, c); gr.zero(); float e = c.v + phi(s, me) - m.z; gr.dv = scale * 0.5f * e;
    for (uint32_t z = c.mine; z; z &= z - 1) { int i = __builtin_ctz(z), rr = s.troops[i], jp = -1, x = 0; for (int rd = 0; rd < 2; rd++) { int ch = rd ? m.a.c2[i] : m.a.c1[i]; if (ch < 0) break; decide(big, c, s, me, i, rr, rd, jp, x, d); if (ch >= d.m || (ch > 0 && d.amt[ch] <= 0)) break;
        float dl[MAXD * K + 1]; int top = 0; for (int k = 0; k < d.m; k++) { dl[k] = scale * 0.125f * (d.pr[k] - (k == ch)); if (d.pr[k] > d.pr[top]) top = k; } w.st.ce -= std::log(d.pr[ch] + 1e-9f); w.st.hit += top == ch; w.st.nd++; decide_back(big, *s.mp, d, dl, w.gb, gr);
        if (rd == 0 && ch > 0) { jp = s.mp->adj[i][(ch - 1) / K]; x = d.amt[ch]; rr -= x; } else break; } }
    backward(big, tB, c, gr, w.gb); }
}
static void train_val(Worker& w, int n, float scale) {
  static thread_local sml::Cache<float> c; static thread_local sml::Grads<float> gr; memset(&w.gs, 0, sizeof w.gs);
  for (int q = 0; q < n; q++) { const Smp& m = buf[w.r.below(buf.size())]; int me = m.me; float z = m.z; if (w.r.uni() < .5f) { me = 1 - me; z = -z; } sml::forward(sm, m.s, me, c); float e = c.v - z; gr.zero(); gr.dv = scale * 2 * e; sml::backward(sm, tS, c, gr, w.gs); w.st.vl += e * e; w.st.vv += z * z; w.st.nv++; }
}
template<class P> static void adam(P& p, P& g, P& m, P& v, P& e, long t, float lr) { size_t n = sizeof(P) / 4; float *A = (float*)&p, *G = (float*)&g, *M = (float*)&m, *V = (float*)&v, *E_ = (float*)&e; double nr = 0; for (size_t k = 0; k < n; k++) nr += (double)G[k] * G[k]; float cs = nr > 1 ? 1 / std::sqrt(nr) : 1, c1 = 1 - std::pow(.9f, (float)t), c2 = 1 - std::pow(.999f, (float)t), d = std::min(.995f, 1 - 1.f / (t + 1)); for (size_t k = 0; k < n; k++) { float x = G[k] * cs; M[k] = .9f * M[k] + .1f * x; V[k] = .999f * V[k] + .001f * x * x; A[k] -= lr * (M[k] / c1) / (std::sqrt(V[k] / c2) + 1e-7f); E_[k] = d * E_[k] + (1 - d) * A[k]; } }
template<class P> static bool rd(P& p, const char* f, int d, int l) { FILE* o = fopen(f, "rb"); int h[4]; bool ok = o && fread(h, 4, 4, o) == 4 && h[1] == d && h[2] == l && fread(&p, sizeof p, 1, o) == 1; if (o) fclose(o); return ok; }
template<class P> static void wr(const P& p, const std::string& f, int d, int l) { FILE* o = fopen((f + ".tmp").c_str(), "wb"); int h[4] = {F, d, l, Z}; fwrite(h, 4, 4, o); fwrite(&p, sizeof p, 1, o); fclose(o); rename((f + ".tmp").c_str(), f.c_str()); }
int main(int argc, char** argv) {
  maps = load_maps(argv[1]); if (!rd(big, argv[2], D, L) || !rd(sm, argv[3], sml::D, sml::L)) { fprintf(stderr, "load fail\n"); return 1; } eB = big; eS = sm; std::string out = argv[4]; mkdir(out.c_str(), 0755); double mins = atof(argv[5]); int NT = argc > 6 ? atoi(argv[6]) : 4; uint64_t seed = argc > 7 ? atoi(argv[7]) : 1; float lp = argc > 8 ? atof(argv[8]) : 2e-4f, lv = argc > 9 ? atof(argv[9]) : 5e-4f;
  std::vector<std::unique_ptr<Worker>> W; for (int i = 0; i < NT; i++) { W.push_back(std::make_unique<Worker>()); W[i]->r = Rng(seed * 977 + i); } std::barrier bar(NT + 1); std::atomic<int> cmd{0}; int nper = 0; float scale = 1; std::vector<std::thread> th;
  for (int i = 0; i < NT; i++) th.emplace_back([&, i] { while (true) { bar.arrive_and_wait(); int c = cmd; if (c == 9) return; if (c == 1) selfplay(*W[i], 6); else if (c == 2) train_pol(*W[i], nper, scale); else train_val(*W[i], nper, scale); bar.arrive_and_wait(); } }); auto run = [&](int c) { cmd = c; bar.arrive_and_wait(); bar.arrive_and_wait(); };
  double t0 = now(), tl = t0, ts = t0, tp = t0; long ab = 0, as = 0; double total = 0, games = 0; Stat acc; FILE* lg = fopen((out + "/log.txt").c_str(), "a"); size_t nb = sizeof(PB) / 4, nsm = sizeof(PS) / 4; double debtp = 0, debtv = 0;
  while (true) { double el = now() - t0, pr = el / (mins * 60); if (pr >= 1) break; run(1); size_t fresh = 0; for (auto& w : W) { for (auto& m : w->out) { if (buf.size() < CAPB) buf.push_back(m); else { buf[bufp] = m; bufp = (bufp + 1) % CAPB; } fresh++; } acc.add(w->st); w->st = Stat(); } total += fresh; if (buf.size() < 6000) continue;
    debtv += fresh * 8.0; float dk = std::max(0.1, 1 - pr);
    while (debtp >= 1024) { debtp -= 1024; nper = 1024 / NT; scale = 1.f / (nper * NT); tB.set(big); run(2); float* G = (float*)&gB; memcpy(G, &W[0]->gb, sizeof gB); for (int i = 1; i < NT; i++) for (size_t k = 0; k < nb; k++) G[k] += ((float*)&W[i]->gb)[k]; adam(big, gB, mB, vB, eB, ++ab, lp * dk); }
    while (debtv >= 2048) { debtv -= 2048; nper = 2048 / NT; scale = 1.f / (nper * NT); tS.set(sm); run(3); float* G = (float*)&gS; memcpy(G, &W[0]->gs, sizeof gS); for (int i = 1; i < NT; i++) for (size_t k = 0; k < nsm; k++) G[k] += ((float*)&W[i]->gs)[k]; adam(sm, gS, mS, vS, eS, ++as, lv * dk); }
    for (auto& w : W) { acc.add(w->st); w->st = Stat(); }
    if (now() - tp > 90) { tp = now(); pool.push_back({std::make_shared<PB>(eB), std::make_shared<PS>(eS)}); if (pool.size() > 12) pool.erase(pool.begin()); }
    if (now() - ts > 60) { ts = now(); wr(eB, out + "/p.bin", D, L); wr(eS, out + "/v.bin", sml::D, sml::L); char b[64]; snprintf(b, 64, "/%03d_", (int)((ts - t0) / 60 + .5)); wr(eB, out + b + "p.bin", D, L); wr(eS, out + b + "v.bin", sml::D, sml::L); }
    if (now() - tl > 20) { double dt = now() - tl; tl = now(); auto q = [&](int k) { return acc.c[k] ? 100 * acc.w[k] / acc.c[k] : -1; }; games += acc.ng; fprintf(lg, "%4.1f分 %.0f局(%.1f/s) %.2fM样本 | 选中网络首选%.0f%% 选中启发式%.0f%% | 策略交叉熵%.3f 命中%.0f%% 价值误差%.3f/%.3f | 局长%.0f | 对旧版%.0f%% 突袭推演%.0f%% 突袭%.0f%% 战术%.0f%% 纯网络%.0f%% 冲家%.0f%%\n", (tl - t0) / 60, games, acc.ng / dt, total / 1e6, 100 * acc.net / acc.dec, 100 * acc.heur / acc.dec, 0., 0., acc.vl / acc.nv, acc.vv / acc.nv, acc.len / acc.ng, q(1), q(2), q(3), q(4), q(5), q(6)); fflush(lg); acc = Stat(); } }
  wr(eB, out + "/p.bin", D, L); wr(eS, out + "/v.bin", sml::D, sml::L); cmd = 9; bar.arrive_and_wait(); for (auto& t : th) t.join(); fclose(lg);
}
