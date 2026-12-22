// C++ 内的快速对战：arena 地图 起始图序号 图数 A B [线程]。每张图换边各一局。
// 选手写法：ckpt路径[:温度]（温度 0 为取最大），或 tanchi / sanbing / smart / srand(随机参数战术)
#include "nets2.h"
#include "heur.h"
#include "phi.h"
#include "guard.h"
#include "raider.h"
#include "hybrid.h"
#include <thread>
#include <memory>
#include <atomic>
#include <mutex>
typedef Params<float> PF;
static bool load(PF& p, const char* f) { FILE* o = fopen(f, "rb"); if (!o) return false; int h[4]; bool ok = fread(h, 4, 4, o) == 4 && h[0] == F && h[1] == D && h[2] == L && h[3] == Z && fread(&p, sizeof p, 1, o) == 1; fclose(o); return ok; }
struct Bot { std::string nm; int kind = 0; std::shared_ptr<PF> p; float temp = 0; int M = 0, N = 0; float prior = 0; int g = 0, ok = 0; HyCfg hy; SeqCfg sq; };
static Bot mk(std::string a) { Bot b; b.nm = a; if (a == "tanchi") b.kind = 1; else if (a == "sanbing") b.kind = 2; else if (a == "smart") b.kind = 3; else if (a == "srand") b.kind = 4; else if (a == "elite") b.kind = 5; else if (a == "stream") b.kind = 9; else if (a.rfind("raider", 0) == 0) { b.kind = 6; b.M = a.size() > 7 ? atoi(a.c_str() + 7) : 0; } else if (a.find("+seq") != std::string::npos) { size_t c = a.find("+seq"); b.kind = 8; sscanf(a.c_str() + c + 4, ":%d:%d:%d:%d:%lf:%lf:%d:%d:%d:%d:%lf:%lf:%d:%d", &b.sq.B, &b.sq.depth, &b.sq.heur, &b.sq.reps, &b.sq.prior, &b.sq.margin, &b.sq.net, &b.sq.early, &b.sq.eB, &b.sq.netopp, &b.sq.nsp, &b.sq.nst, &b.sq.endx, &b.sq.adapt); size_t at = a.find('@'); b.sq.sv = load_small(a.c_str() + at + 1); a = a.substr(0, c); b.p = std::shared_ptr<PF>((PF*)aligned_alloc(64, (sizeof(PF) + 63) / 64 * 64), free); if (!load(*b.p, a.c_str())) { fprintf(stderr, "cannot load %s\n", a.c_str()); exit(1); } }
  else if (a.find("+hyb") != std::string::npos) { size_t c = a.find("+hyb"); b.kind = 7; sscanf(a.c_str() + c + 4, ":%d:%d:%d:%lf:%d:%lf:%d:%lf:%d:%d:%d:%d:%d", &b.hy.nets, &b.hy.heur, &b.hy.depth, &b.hy.prior, &b.hy.opp, &b.hy.temp, &b.hy.leaf, &b.hy.beta, &b.hy.rnd, &b.hy.eT, &b.hy.eD, &b.hy.eR, &b.hy.eOpp); { size_t at = a.find('@'); if (at != std::string::npos) b.hy.sv = load_small(a.c_str() + at + 1); } a = a.substr(0, c); b.p = std::shared_ptr<PF>((PF*)aligned_alloc(64, (sizeof(PF) + 63) / 64 * 64), free); if (!load(*b.p, a.c_str())) { fprintf(stderr, "cannot load %s\n", a.c_str()); exit(1); } }
  else { size_t c = a.find(':'); if (c != std::string::npos) { sscanf(a.c_str() + c + 1, "%f:%d:%d:%f:%d:%d", &b.temp, &b.M, &b.N, &b.prior, &b.g, &b.ok); a = a.substr(0, c); } b.p = std::shared_ptr<PF>((PF*)aligned_alloc(64, (sizeof(PF) + 63) / 64 * 64), free); if (!load(*b.p, a.c_str())) { fprintf(stderr, "cannot load %s\n", a.c_str()); exit(1); } } return b; }
// 一步前瞻：己方 M 个候选（取最大 + 采样）对 对手 N 个采样，用价值网络打分（上限实验）
static float valof(const PF& p, const State& s, int me, Cache<float>& c) { if (s.winner != -2) return s.winner < 0 ? 0 : s.winner == me ? 1 : -1; forward(p, s, me, c); float a = c.v + phi(s, me); forward(p, s, 1 - me, c); return 0.5f * (a - c.v - phi(s, 1 - me)); }
static void search_act(const Bot& B, const State& s, int me, Rng& r, Orders& best) {
  static thread_local Cache<float> c, d; const PF& p = *B.p; std::vector<Orders> A(B.M), O(B.N); std::vector<float> lp(B.M, 0.f); Act rec; forward(p, s, me, c); for (int i = 0; i < B.M; i++) { act(p, c, s, me, i ? 1.f : 0.f, r, A[i], &rec); for (int k = 0; k < s.mp->n; k++) { if (rec.c1[k] >= 0) lp[i] += rec.l1[k]; if (rec.c2[k] >= 0) lp[i] += rec.l2[k]; } }
  forward(p, s, 1 - me, c); for (int j = 0; j < B.N; j++) act(p, c, s, 1 - me, 1.f, r, O[j], (Act*)nullptr);
  float bv = -1e9; int bi = 0; for (int i = 0; i < B.M; i++) { float v = 0; for (int j = 0; j < B.N; j++) { State t = s; if (me == 0) step(t, A[i], O[j]); else step(t, O[j], A[i]); v += valof(p, t, me, d); } v = v / B.N + B.prior * lp[i]; if (v > bv) { bv = v; bi = i; } } best = A[bi];
}
// 双方据点的最近图距离
static int contact(const State& s) { int b = 99; for (int i = 0; i < s.mp->n; i++) if (s.owner[i] == 0) for (int j = 0; j < s.mp->n; j++) if (s.owner[j] == 1) b = std::min(b, s.mp->dist[i][j]); return b; }
int main(int argc, char** argv) {
  auto maps = load_maps(argv[1]); int lo = atoi(argv[2]), cnt = atoi(argv[3]); Bot b[2] = {mk(argv[4]), mk(argv[5])}; int nt = argc > 6 ? atoi(argv[6]) : 1;
  std::atomic<int> nx{0}; std::mutex mu; int win = 0, draw = 0, loss = 0, wb = 0, lb = 0; double len = 0; std::vector<std::thread> th;
  for (int t = 0; t < nt; t++) th.emplace_back([&] { static thread_local Cache<float> c; while (true) { int g = nx++; if (g >= cnt * 2) return; State s; s.reset(&maps[(lo + g / 2) % maps.size()]); int sw = g & 1; Rng r(g * 7919 + 13); HP hp[2]; for (int q = 0; q < 2; q++) hp[q] = b[q ^ sw].kind == 5 ? elite_hp(r) : rand_hp(r);
    static thread_local RaiderMem rm[2]; rm[0].clear(); rm[1].clear(); static thread_local HyMem hm[2]; hm[0].clear(); hm[1].clear(); SeqMem sm[2]; while (s.winner == -2) { Orders o[2]; for (int p = 0; p < 2; p++) { const Bot& B = b[p ^ sw]; if (B.ok && s.turn < B.ok && contact(s) > 2) { HP h = def_hp(); h.caution = 0; bot_smart(s, p, h, r, o[p]); } else if (B.kind == 0 && B.M > 0) search_act(B, s, p, r, o[p]); else if (B.kind == 0) { forward(*B.p, s, p, c); act(*B.p, c, s, p, B.temp, r, o[p], (Act*)nullptr); } else if (B.kind == 1) bot_tanchi(s, p, o[p]); else if (B.kind == 2) bot_sanbing(s, p, r, o[p]); else if (B.kind == 9) bot_stream(s, p, o[p]); else if (B.kind == 8) seq_act(*B.p, s, p, B.sq, r, o[p], sm[p]); else if (B.kind == 7) hybrid_act(*B.p, s, p, B.hy, r, o[p], &hm[p]); else if (B.kind == 6) { if (B.M) raider_choose(s, p, rm[p], B.M, r, o[p]); else raider_policy(s, p, R_PARS[0], nullptr, o[p]); } else bot_smart(s, p, B.kind == 3 ? def_hp() : hp[p], r, o[p]); if (B.g) guard(s, p, o[p], B.g); } step(s, o[0], o[1]); }
    std::lock_guard<std::mutex> l(mu); len += s.turn; if (s.winner < 0) draw++; else if ((s.winner ^ sw) == 0) { win++; wb += s.by_base; } else { loss++; lb += s.by_base; } } });
  for (auto& t : th) t.join(); int N = win + draw + loss; double wr = (win + 0.5 * draw) / N; printf("%s 对 %s: %d局 胜%d 平%d 负%d 胜率%.1f%% ±%.1f (攻陷%d 失守%d 平均%.0f回合)\n", b[0].nm.c_str(), b[1].nm.c_str(), N, win, draw, loss, 100 * wr, 196 * std::sqrt(wr * (1 - wr) / N), wb, lb, len / N);
}
