// 供 Python 核对搜索组件：小价值网络、混合搜索的整回合决策
#include "nets2.h"
#include "hybrid.h"
static std::vector<Map> maps; static Params<float> P;
extern "C" int hl_init(const char* m, const char* big) { maps = load_maps(m); FILE* o = fopen(big, "rb"); int h[4]; bool ok = o && fread(h, 4, 4, o) == 4 && h[1] == D && h[2] == L && fread(&P, sizeof P, 1, o) == 1; if (o) fclose(o); return ok; }
static State mk(int idx, const int* ow, const int* tr, int p0, int p1, int turn) { State s; s.reset(&maps[idx]); for (int i = 0; i < s.mp->n; i++) { s.owner[i] = ow[i]; s.troops[i] = tr[i]; } s.points[0] = p0; s.points[1] = p1; s.turn = turn; return s; }
extern "C" float hl_value(int idx, const int* ow, const int* tr, int p0, int p1, int turn, int me) { State s = mk(idx, ow, tr, p0, p1, turn); static sml::Cache<float> c; sml::forward(*small_net(), s, me, c); return c.v; }
extern "C" int hl_act(int idx, const int* ow, const int* tr, int p0, int p1, int turn, int me, int nets, int heur, int depth, double prior, int opp, int* out) { State s = mk(idx, ow, tr, p0, p1, turn); HyCfg h; h.nets = nets; h.heur = heur; h.depth = depth; h.prior = prior; h.opp = opp; h.leaf = 3; Rng r(1); Orders o; hybrid_act(P, s, me, h, r, o); for (int k = 0; k < o.k; k++) { out[3*k] = o.o[k].s; out[3*k+1] = o.o[k].d; out[3*k+2] = o.o[k].n; } return o.k; }
