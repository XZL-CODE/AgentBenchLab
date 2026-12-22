#include "nn.h"
#include <chrono>
static double now() { return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
int main(int argc, char** argv) {
  auto maps = load_maps(argv[1]); Rng rng(3); static Params<float> p, g; init_params(p, 7); static Trans<float> t; t.set(p); static Cache<float> c; static Grads<float> gr; static Dec<float> d;
  std::vector<State> ss(200); for (auto& s : ss) { s.reset(&maps[rng.below(maps.size())]); for (int i = 0; i < s.mp->n; i++) { if (i && i != s.mp->n - 1) s.owner[i] = rng.below(3) - 1; s.troops[i] = rng.below(30); } }
  auto tm = [&](const char* nm, auto f) { double a = now(); int k = 0; while (now() - a < 1.0) { for (auto& s : ss) f(s); k += ss.size(); } printf("%-10s %.1f us\n", nm, (now() - a) / k * 1e6); };
  tm("observe", [&](State& s) { observe(s, 0, c.X, c.ax); });
  tm("forward", [&](State& s) { forward(p, s, 0, c); });
  tm("act", [&](State& s) { forward(p, s, 0, c); Orders o; Act a; act(p, c, s, 0, 1.f, rng, o, &a); });
  tm("backward", [&](State& s) { forward(p, s, 0, c); gr.zero(); gr.dv = 1; for (int i = 0; i < s.mp->n; i++) for (int k = 0; k < Z; k++) gr.dP[i][k] = gr.dQ[i][k] = gr.dS[i][k] = .1f; backward(p, t, c, gr, g); });
}
