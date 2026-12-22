// 供 Python 核对推理结果的接口
#include "nn.h"
static std::vector<Map> maps; static Params<float> P; static Cache<float> c;
extern "C" int nl_maps(const char* p) { maps = load_maps(p); return maps.size(); }
extern "C" int nl_load(const char* f) { FILE* o = fopen(f, "rb"); if (!o) return 0; int h[4]; bool ok = fread(h, 4, 4, o) == 4 && h[0] == F && h[1] == D && h[2] == L && h[3] == Z && fread(&P, sizeof P, 1, o) == 1; fclose(o); return ok; }
static State mk(int idx, const int* ow, const int* tr, int p0, int p1, int turn) { State s; s.reset(&maps[idx]); for (int i = 0; i < s.mp->n; i++) { s.owner[i] = ow[i]; s.troops[i] = tr[i]; } s.points[0] = p0; s.points[1] = p1; s.turn = turn; return s; }
// 输出：特征 n*F，价值，指令条数与指令（取最大概率）；stay/边 logits（第一轮）写入 lg，最大激活写入 mx
extern "C" int nl_eval(int idx, const int* ow, const int* tr, int p0, int p1, int turn, int me, float* X, float* val, int* ords, float* lg, float* mx) {
  State s = mk(idx, ow, tr, p0, p1, turn); forward(P, s, me, c); memcpy(X, c.X, sizeof(float) * F * s.mp->n); *val = c.v; Orders o; Rng r(1); act(P, c, s, me, 0.f, r, o, (Act*)nullptr);
  for (int k = 0; k < o.k; k++) { ords[3*k] = o.o[k].s; ords[3*k+1] = o.o[k].d; ords[3*k+2] = o.o[k].n; }
  Dec<float> d; for (int i = 0; i < s.mp->n; i++) for (int k = 0; k <= MAXD * K; k++) lg[i * (MAXD * K + 1) + k] = -1e9; for (int i = 0; i < s.mp->n; i++) if (s.owner[i] == me && s.troops[i] > 0) { decide(P, c, s, me, i, s.troops[i], 0, -1, 0, d); for (int k = 0; k < d.m; k++) if (k == 0 || d.amt[k] > 0) lg[i * (MAXD * K + 1) + k] = d.lg[k]; }
  float mh = 0, my = 0; for (int l = 0; l <= L; l++) for (int i = 0; i < c.n; i++) for (int k = 0; k < D; k++) { mh = std::max(mh, c.H[l][i][k]); if (l < L) my = std::max(my, std::fabs(c.Y[l][i][k])); } mx[0] = mh; mx[1] = my; return o.k;
}
extern "C" void nl_dims(int* d) { d[0] = F; d[1] = D; d[2] = L; d[3] = Z; d[4] = K; d[5] = E; d[6] = MAXD; d[7] = NP<float>(); }
