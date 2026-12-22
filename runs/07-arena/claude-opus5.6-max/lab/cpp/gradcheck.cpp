// 数值梯度校验（double），外加吞吐测试（float）
#define DD 16
#define LL 2
#include "nn.h"
#include <chrono>
int main(int argc, char** argv) {
  auto maps = load_maps(argv[1]); Rng rng(3);
  static Params<double> p, g; init_params(p, 7); static Trans<double> t; static Cache<double> c; static Grads<double> gr; static Dec<double> d;
  double* P = (double*)&p; double* G = (double*)&g; size_t np = NP<double>(); for (size_t i = 0; i < np; i++) if (P[i] != 0) P[i] *= 1.5;
  double worst = 0; int bad = 0, tested = 0;
  for (int rep = 0; rep < 12; rep++) {
    State s; s.reset(&maps[rng.below(maps.size())]); int n = s.mp->n;
    for (int i = 0; i < n; i++) { if (i != s.mp->base[0] && i != s.mp->base[1]) s.owner[i] = rng.below(3) - 1; s.troops[i] = rng.below(30); } s.turn = rng.below(100); s.points[0] = rng.below(200); s.points[1] = rng.below(200);
    int me = rng.below(2); Orders o; Act a; forward(p, s, me, c); act(p, c, s, me, 1.f, rng, o, &a);
    // 损失 = Σ 权重 * logp + 0.3 * 熵 + 1.7*v
    auto loss = [&](bool back) { forward(p, s, me, c); double ls = 1.7 * c.v; if (back) { gr.zero(); gr.dv = 1.7; }
      for (int i = 0; i < n; i++) for (int rd = 0; rd < 2; rd++) { int ch = rd ? a.c2[i] : a.c1[i]; if (ch < 0) continue; int r = s.troops[i], jp = -1, x = 0;
        if (rd) { decide(p, c, s, me, i, r, 0, -1, 0, d); jp = s.mp->adj[i][(a.c1[i] - 1) / K]; x = d.amt[a.c1[i]]; r -= x; }
        decide(p, c, s, me, i, r, rd, jp, x, d); double w = 0.5 + 0.1 * i, H = 0; for (int k = 0; k < d.m; k++) if (d.pr[k] > 0) H -= d.pr[k] * std::log(d.pr[k]);
        ls += w * std::log(d.pr[ch]) + 0.3 * H;
        if (back) { double dl[MAXD * K + 1]; for (int k = 0; k < d.m; k++) dl[k] = d.pr[k] > 0 ? w * ((k == ch) - d.pr[k]) - 0.3 * d.pr[k] * (std::log(d.pr[k]) + H) : 0; decide_back(p, *s.mp, d, dl, g, gr); } }
      if (back) backward(p, t, c, gr, g); return ls; };
    memset(&g, 0, sizeof g); t.set(p); loss(true);
    for (int q = 0; q < 400; q++) { size_t i = (rng.next() >> 20) % np; double old = P[i], h = 1e-6; P[i] = old + h; double a1 = loss(false); P[i] = old - h; double a2 = loss(false); P[i] = old; double num = (a1 - a2) / (2 * h), err = std::fabs(num - G[i]) / (1e-3 + std::fabs(num) + std::fabs(G[i])); tested++; if (err > 1e-3) { bad++; } worst = std::max(worst, err); }
  }
  printf("梯度校验：测试 %d 个参数，误差>1e-3 的 %d 个，最大相对误差 %.2e\n", tested, bad, worst);
}
