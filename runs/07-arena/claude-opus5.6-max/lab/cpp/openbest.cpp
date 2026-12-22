// 开局上限估计：对手不动时，随机化启发式多次推演取最好，与默认启发式和网络比较（第 H 回合的折算积分）
#include "nn.h"
#include "heur.h"
static double metric(const State& s, int H) { int t = 0; for (int i = 0; i < s.mp->n; i++) if (s.owner[i] == 0) t += s.troops[i]; double pr = sum_value(*s.mp, supplied(s, 0)); return s.points[0] + 25 * pr + 2.5 * t; }
int main(int argc, char** argv) { auto maps = load_maps(argv[1]); int cnt = atoi(argv[2]), H = atoi(argv[4]); static Params<float> p; FILE* o = fopen(argv[3], "rb"); int h[4]; if (!o || fread(h, 4, 4, o) != 4 || fread(&p, sizeof p, 1, o) != 1) return 1; fclose(o);
  static Cache<float> c; Rng r(1); double net = 0, def = 0, b50 = 0, b300 = 0, b2000 = 0;
  for (int g = 0; g < cnt; g++) { Orders none; State s; s.reset(&maps[g]); for (int t = 0; t < H; t++) { Orders a; forward(p, s, 0, c); act(p, c, s, 0, 0.f, r, a, (Act*)nullptr); step(s, a, none); } net += metric(s, H);
    double best = -1e9; for (int k = 0; k < 2000; k++) { HP q = rand_hp(r); q.noise = 0.7f * r.uni(); q.caution = 0; if (!k) q = def_hp(); s.reset(&maps[g]); for (int t = 0; t < H; t++) { Orders a; bot_smart(s, 0, q, r, a); step(s, a, none); } double m = metric(s, H); if (!k) def += m; best = std::max(best, m); if (k == 49) b50 += best; if (k == 299) b300 += best; } b2000 += best; }
  printf("H=%d 折算积分 网络%.1f 默认启发式%.1f | 随机推演取最好 50次%.1f 300次%.1f 2000次%.1f\n", H, net / cnt, def / cnt, b50 / cnt, b300 / cnt, b2000 / cnt); }
