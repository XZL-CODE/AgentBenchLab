// 给 Python 用的核对接口：把一局的指令序列喂进 C++ 仿真器，返回每回合状态
#include "sim.h"
static std::vector<Map> maps;
extern "C" int sl_load(const char* p) { maps = load_maps(p); return (int)maps.size(); }
static State st;
extern "C" void sl_reset(int idx) { st.reset(&maps[idx]); }
extern "C" void sl_step(const int* o0, int k0, const int* o1, int k1, int* out) {
  Orders a, b; for (int i = 0; i < k0; i++) a.o[a.k++] = {o0[3*i], o0[3*i+1], o0[3*i+2]}; for (int i = 0; i < k1; i++) b.o[b.k++] = {o1[3*i], o1[3*i+1], o1[3*i+2]};
  step(st, a, b);
  int n = st.mp->n; for (int i = 0; i < n; i++) { out[i] = st.owner[i]; out[n + i] = st.troops[i]; }
  out[2*n] = st.points[0]; out[2*n+1] = st.points[1]; out[2*n+2] = st.turn; out[2*n+3] = st.winner;
}
