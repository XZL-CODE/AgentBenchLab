// 诊断：混合搜索对突袭推演，按局长、地图最小割、大本营距离分组的胜率，以及开局效率
#include "nets2.h"
#include "heur.h"
#include "hybrid.h"
#include <map>
static bool load(Params<float>& p, const char* f) { FILE* o = fopen(f, "rb"); int h[4]; bool ok = o && fread(h, 4, 4, o) == 4 && fread(&p, sizeof p, 1, o) == 1; if (o) fclose(o); return ok; }
static int mincut(const Map& m) { // 点割：两家大本营之间最少要堵几个据点（最多数到 4）
  int s = m.base[0], t = m.base[1]; if (m.nb[s] >> t & 1) return 9; uint32_t all = (1u << m.n) - 1; auto sep = [&](uint32_t rm) { return !(flood(m, 1u << s, all & ~rm) >> t & 1); };
  for (int a = 0; a < m.n; a++) if (a != s && a != t && sep(1u << a)) return 1; for (int a = 0; a < m.n; a++) for (int b = a + 1; b < m.n; b++) if (a != s && a != t && b != s && b != t && sep(1u << a | 1u << b)) return 2; return 3; }
int main(int argc, char** argv) { auto maps = load_maps(argv[1]); int lo = atoi(argv[2]), cnt = atoi(argv[3]); static Params<float> P; if (!load(P, argv[4])) return 1; HyCfg h; h.nets = 1; h.heur = 4; h.depth = 2; h.opp = 26; h.leaf = 3; h.sv = load_small(argv[5]); if (argc > 6) sscanf(argv[6], "%d:%d:%d:%d:%d:%d:%d:%d", &h.nets, &h.heur, &h.depth, &h.opp, &h.eT, &h.eD, &h.eR, &h.eOpp);
  bool seq = argc > 7, self = argc > 8; SeqCfg sc; sc.sv = h.sv; sc.nsp = .5; sc.nst = 1.0; sc.endx = 4; sc.adapt = 1; if (seq) sc.B = atoi(argv[7]);
  struct A { double w = 0, n = 0; }; std::map<std::string, A> g; double pr[2][4] = {}, k[4] = {}; int at[4] = {5, 10, 15, 20};
  for (int i = 0; i < cnt * 2; i++) { const Map& m = maps[(lo + i / 2) % maps.size()]; State s; s.reset(&m); int me = i & 1; Rng r(i * 31 + 7); RaiderMem rm; HyMem hm; SeqMem sm_, so_;
    while (s.winner == -2) { for (int q = 0; q < 4; q++) if (s.turn == at[q]) { pr[0][q] += sum_value(m, supplied(s, me)); pr[1][q] += sum_value(m, supplied(s, 1 - me)); k[q]++; } Orders o[2]; if (seq) seq_act(P, s, me, sc, r, o[me], sm_); else hybrid_act(P, s, me, h, r, o[me], &hm); if (self) seq_act(P, s, 1 - me, sc, r, o[1 - me], so_); else raider_choose(s, 1 - me, rm, 10, r, o[1 - me]); step(s, o[0], o[1]); }
    double w = s.winner < 0 ? .5 : s.winner == me; auto put = [&](const std::string& key) { g[key].w += w; g[key].n++; }; put("全部"); put(s.turn >= 100 ? "局长 打满100" : s.turn > 50 ? "局长 51-99" : s.turn > 25 ? "局长 26-50" : "局长 1-25"); int c = mincut(m); put("最小割 " + std::to_string(c)); int d = m.dist[m.base[0]][m.base[1]]; put(d <= 6 ? "大本营距离 <=6" : d <= 8 ? "大本营距离 7-8" : "大本营距离 >=9"); put(m.n <= 20 ? "据点数 18-20" : m.n <= 26 ? "据点数 22-26" : "据点数 28-30"); }
  for (auto& [a, b] : g) printf("%-24s %4.0f局  胜率%.1f%%\n", a.c_str(), b.n, 100 * b.w / b.n); printf("产能 T5/10/15/20：我方"); for (int q = 0; q < 4; q++) printf(" %.1f", pr[0][q] / k[q]); printf("  对手"); for (int q = 0; q < 4; q++) printf(" %.1f", pr[1][q] / k[q]); printf("\n"); }
