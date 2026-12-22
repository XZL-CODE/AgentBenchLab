// 随机搜索 + 局部扰动，找更强的启发式参数；对手是默认参数与随机参数的混合。用法：tunehp 地图 秒数 种子
#include "heur.h"
#include <chrono>
static double now() { return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
static std::vector<Map> maps;
static float play(const HP& a, const HP& b, int g, int sw, Rng& r) { State s; s.reset(&maps[g % maps.size()]); while (s.winner == -2) { Orders o[2]; bot_smart(s, sw, a, r, o[sw]); bot_smart(s, 1 - sw, b, r, o[1 - sw]); step(s, o[0], o[1]); } return s.winner < 0 ? .5f : s.winner == sw; }
int main(int argc, char** argv) { maps = load_maps(argv[1]); double T = atof(argv[2]), t0 = now(); Rng r(atoi(argv[3])); struct C { HP h; double w = 0, n = 0; double sc() const { return n ? w / n : 0; } }; std::vector<C> pop; std::vector<HP> foes = {def_hp()}; for (int i = 0; i < 20; i++) foes.push_back(rand_hp(r));
  auto eval = [&](C& c, int k) { for (int i = 0; i < k; i++) { int g = r.below(maps.size()); const HP& f = foes[r.below(foes.size())]; c.w += play(c.h, f, g, 0, r) + play(c.h, f, g, 1, r); c.n += 2; } };
  while (now() - t0 < T) { C c; if (pop.size() < 40 || r.uni() < .3f) { c.h = rand_hp(r); c.h.noise = 0; } else { c.h = pop[r.below(std::min<int>(8, pop.size()))].h; float* p = (float*)&c.h; for (int i = 0; i < 9; i++) if (r.uni() < .4f) p[i] = std::max(0.f, p[i] * (0.7f + 0.6f * r.uni()) + 0.1f * (r.uni() - .5f)); }
    eval(c, 40); if (pop.size() >= 8 && c.sc() < pop[7].sc()) { if (pop.size() < 40) pop.push_back(c); } else { eval(c, 160); pop.push_back(c); } std::sort(pop.begin(), pop.end(), [](const C& a, const C& b) { return a.sc() > b.sc(); }); if (pop.size() > 40) pop.pop_back();
    if (r.uni() < .1f) { foes.push_back(pop[0].h); eval(pop[0], 100); } }
  for (int i = 0; i < 4; i++) { eval(pop[i], 300); const HP& h = pop[i].h; printf("{%.2ff,%.2ff,%.2ff,%.2ff,%.2ff,%.2ff,%.2ff,%.2ff,%.0f,0}, // %.1f%% 局数%.0f\n", h.caution, h.reinf, h.baseguard, h.contest, h.enemyw, h.cutw, h.rush, h.commit, h.horizon, 100 * pop[i].sc(), pop[i].n); } }
