// 开局效率：比较策略自我对弈时，各方在若干回合时的供给产能、累计积分、总兵力
#include "nn.h"
#include "heur.h"
int main(int argc, char** argv) { auto maps = load_maps(argv[1]); int cnt = atoi(argv[2]); static Params<float> p; int kind = 0; if (!strcmp(argv[3], "smart")) kind = 1; else if (!strcmp(argv[3], "tanchi")) kind = 2; else { FILE* o = fopen(argv[3], "rb"); int h[4]; if (fread(h, 4, 4, o) != 4 || fread(&p, sizeof p, 1, o) != 1) return 1; fclose(o); }
  static Cache<float> c; Rng r(1); int at[] = {5, 10, 15, 20, 30}; double v[5] = {}, pt[5] = {}, tr[5] = {}; int k[5] = {};
  for (int g = 0; g < cnt; g++) { State s; s.reset(&maps[g]); while (s.winner == -2 && s.turn <= 30) { for (int q = 0; q < 5; q++) if (s.turn == at[q]) for (int pl = 0; pl < 2; pl++) { v[q] += sum_value(*s.mp, supplied(s, pl)); pt[q] += s.points[pl]; for (int i = 0; i < s.mp->n; i++) if (s.owner[i] == pl) tr[q] += s.troops[i]; k[q]++; } Orders o[2]; for (int pl = 0; pl < 2; pl++) if (kind == 0) { forward(p, s, pl, c); act(p, c, s, pl, 0.f, r, o[pl], (Act*)nullptr); } else if (kind == 1) bot_smart(s, pl, def_hp(), r, o[pl]); else bot_tanchi(s, pl, o[pl]); step(s, o[0], o[1]); } }
  printf("%-22s", argv[3]); for (int q = 0; q < 5; q++) if (k[q]) printf(" | T%d 产能%.2f 积分%.1f 兵%.1f", at[q], v[q] / k[q], pt[q] / k[q], tr[q] / k[q]); printf("\n"); }
