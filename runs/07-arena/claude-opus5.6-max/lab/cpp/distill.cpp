// 把大网络的局面价值（含势函数、双方视角取反对称平均）蒸馏到小网络。用法：distill 地图 大权重 输出 秒数 [种子] [初始小权重] [outcome权重]
#include "nets2.h"
#include "heur.h"
#include "raider.h"
#include "phi.h"
#include <chrono>
static double now() { return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
typedef Params<float> PB; typedef sml::Params<float> PS;
struct Seat { int kind; float temp; HP hp; RPar rp; }; struct Env { State s; Seat st[2]; };
struct Smp { State s; int8_t me; float y; };
int main(int argc, char** argv) {
  auto maps = load_maps(argv[1]); static PB big; { FILE* f = fopen(argv[2], "rb"); int h[4]; if (!f || fread(h, 4, 4, f) != 4 || h[1] != D || h[2] != L || fread(&big, sizeof big, 1, f) != 1) { fprintf(stderr, "load big fail\n"); return 1; } fclose(f); }
  double T = atof(argv[4]); Rng r(argc > 5 ? atoi(argv[5]) : 1); static PS net, g, mo, ve, ema; sml::init_params(net, 5 + (argc > 5 ? atoi(argv[5]) : 1)); if (argc > 6 && strcmp(argv[6], "-")) { FILE* f = fopen(argv[6], "rb"); int h[4]; if (fread(h, 4, 4, f) != 4 || fread(&net, sizeof net, 1, f) != 1) return 1; fclose(f); }
  static sml::Trans<float> tr; static sml::Cache<float> sc; static sml::Grads<float> gr; static Cache<float> bc; size_t np = sml::NP<float>(); memcpy(&ema, &net, sizeof net);
  auto rs = [&](Seat& q) { float u = r.uni(); q.kind = u < .55f ? 0 : u < .85f ? 1 : u < .97f ? 2 : 3; float t = r.uni(); q.temp = t < .3f ? 0 : t < .7f ? .5f : 1; q.hp = elite_hp(r); q.rp = r.uni() < .5f ? R_PARS[r.below(8)] : RPar{r.uni() * 1.1, r.uni() * 1.1, r.uni() * 4}; };
  std::vector<Env> env(64); for (auto& e : env) { e.s.reset(&maps[r.below(maps.size())]); rs(e.st[0]); rs(e.st[1]); }
  std::vector<Smp> buf; buf.reserve(300000); size_t wp = 0; double t0 = now(), tl = t0; long steps = 0, ad = 0; double ls = 0, var = 0, ln = 0, val = 0, vn = 0;
  while (now() - t0 < T) {
    int fresh = 0; while (fresh < 2048) for (auto& e : env) { float v[2]; Orders o[2]; for (int p = 0; p < 2; p++) { forward(big, e.s, p, bc); v[p] = bc.v + phi(e.s, p); Seat& q = e.st[p]; if (r.uni() < .04f) bot_sanbing(e.s, p, r, o[p]); else if (q.kind == 0) act(big, bc, e.s, p, q.temp, r, o[p], (Act*)nullptr); else if (q.kind == 1) raider_policy(e.s, p, q.rp, nullptr, o[p]); else if (q.kind == 2) bot_smart(e.s, p, q.hp, r, o[p]); else bot_tanchi(e.s, p, o[p]); }
      float y = clipf(0.5f * (v[0] - v[1]), 1.05f); int me = r.below(2); Smp m{e.s, (int8_t)me, me ? -y : y}; if (buf.size() < 300000) buf.push_back(m); else { buf[wp] = m; wp = (wp + 1) % buf.size(); } fresh++;
      sml::forward(net, e.s, me, sc); val += (sc.v - m.y) * (sc.v - m.y); vn++;
      step(e.s, o[0], o[1]); if (e.s.winner != -2) { e.s.reset(&maps[r.below(maps.size())]); rs(e.st[0]); rs(e.st[1]); } }
    double pr = (now() - t0) / T; float lr = 1.5e-3f * std::max(0.05, 1 - pr);
    for (int b = 0; b < 8; b++) { memset(&g, 0, sizeof g); tr.set(net); const int B = 1024; for (int k = 0; k < B; k++) { const Smp& m = buf[r.below(buf.size())]; sml::forward(net, m.s, m.me, sc); float d = sc.v - m.y; ls += d * d; var += m.y * m.y; ln++; gr.zero(); gr.dv = 2 * d / B; sml::backward(net, tr, sc, gr, g); }
      ad++; float *P = (float*)&net, *G = (float*)&g, *M = (float*)&mo, *V = (float*)&ve, *A = (float*)&ema; float c1 = 1 - std::pow(.9f, (float)ad), c2 = 1 - std::pow(.999f, (float)ad), d = std::min(.995f, 1 - 1.f / (ad + 1)); for (size_t k = 0; k < np; k++) { M[k] = .9f * M[k] + .1f * G[k]; V[k] = .999f * V[k] + .001f * G[k] * G[k]; P[k] -= lr * (M[k] / c1) / (std::sqrt(V[k] / c2) + 1e-7f); A[k] = d * A[k] + (1 - d) * P[k]; } steps += B; }
    if (now() - tl > T / 4) { tl = now(); printf("%.0fs 训练%.2fM 训练误差%.4f 新样本误差%.4f (目标均方%.3f)\n", tl - t0, steps / 1e6, ls / ln, val / vn, var / ln); fflush(stdout); ls = var = ln = val = vn = 0; }
  }
  FILE* f = fopen(argv[3], "wb"); int h[4] = {sml::F, sml::D, sml::L, sml::Z}; fwrite(h, 4, 4, f); fwrite(&ema, sizeof ema, 1, f); fclose(f); printf("%s 新样本误差 %.4f\n", argv[3], val / std::max(1.0, vn));
}
