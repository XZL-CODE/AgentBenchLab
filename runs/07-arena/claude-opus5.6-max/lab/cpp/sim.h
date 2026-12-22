// 《断粮》C++ 仿真器：与 engine.py 逐条对应，用于研发阶段的大规模对弈。
#pragma once
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <algorithm>
#include <string>
constexpr int MAXN = 30, MAXD = 12, TURNS = 100, CAP = 40;

struct Rng {  // xoshiro128+ 风格的小随机数
  uint64_t s;
  explicit Rng(uint64_t seed = 1) : s(seed * 0x9E3779B97F4A7C15ull + 0x1234567) { for (int i = 0; i < 4; i++) next(); }
  uint64_t next() { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return s * 0x2545F4914F6CDD1Dull; }
  int below(int n) { return (int)((next() >> 33) % (uint64_t)n); }
  float uni() { return (float)(next() >> 40) * (1.0f / 16777216.0f); }
};

struct Map {
  int seed, n, m, base[2];
  int value[MAXN], init_troops[MAXN], deg[MAXN], adj[MAXN][MAXD];
  uint32_t nb[MAXN], near2[MAXN];
  int dist[MAXN][MAXN];
};

struct Order { int s, d, n; };
struct Orders { int k = 0; Order o[256]; void add(int s, int d, int n) { if (n > 0 && k < 256) o[k++] = {s, d, n}; } };

struct State {
  const Map* mp;
  int8_t owner[MAXN];
  int troops[MAXN];
  int points[2];
  int turn;
  int winner;   // -2 进行中，-1 平，0/1 胜方
  bool by_base;
  void reset(const Map* m) {
    mp = m; turn = 0; winner = -2; by_base = false; points[0] = points[1] = 0;
    for (int i = 0; i < m->n; i++) { owner[i] = -1; troops[i] = m->init_troops[i]; }
    owner[m->base[0]] = 0; owner[m->base[1]] = 1;
  }
};

inline std::vector<Map> load_maps(const char* path) {
  FILE* f = fopen(path, "rb");
  if (!f) { fprintf(stderr, "no maps %s\n", path); exit(1); }
  auto rd = [&]() { int x; if (fread(&x, 4, 1, f) != 1) { fprintf(stderr, "bad map file\n"); exit(1); } return x; };
  int cnt = rd();
  std::vector<Map> maps(cnt);
  for (auto& m : maps) {
    memset(&m, 0, sizeof m);
    m.seed = rd(); m.n = rd(); m.m = rd(); m.base[0] = rd(); m.base[1] = rd();
    for (int i = 0; i < m.n; i++) m.value[i] = rd();
    for (int i = 0; i < m.n; i++) m.init_troops[i] = rd();
    for (int e = 0; e < m.m; e++) {
      int a = rd(), b = rd();
      if (m.deg[a] >= MAXD || m.deg[b] >= MAXD) { fprintf(stderr, "deg overflow\n"); exit(1); }
      m.adj[a][m.deg[a]++] = b; m.adj[b][m.deg[b]++] = a;
      m.nb[a] |= 1u << b; m.nb[b] |= 1u << a;
    }
    for (int s = 0; s < m.n; s++) {
      for (int i = 0; i < m.n; i++) m.dist[s][i] = 99;
      int q[MAXN], h = 0, t = 0; q[t++] = s; m.dist[s][s] = 0;
      while (h < t) { int u = q[h++]; for (int k = 0; k < m.deg[u]; k++) { int v = m.adj[u][k]; if (m.dist[s][v] == 99) { m.dist[s][v] = m.dist[s][u] + 1; q[t++] = v; } } }
      for (int i = 0; i < m.n; i++) if (i != s && m.dist[s][i] <= 2) m.near2[s] |= 1u << i;
    }
  }
  fclose(f);
  return maps;
}

inline uint32_t own_mask(const State& s, int p) { uint32_t m = 0; for (int i = 0; i < s.mp->n; i++) if (s.owner[i] == p) m |= 1u << i; return m; }
inline uint32_t flood(const Map& mp, uint32_t start, uint32_t allow) {
  uint32_t seen = start & allow, fr = seen;
  while (fr) { uint32_t nb = 0; while (fr) { int i = __builtin_ctz(fr); fr &= fr - 1; nb |= mp.nb[i]; } fr = nb & allow & ~seen; seen |= fr; }
  return seen;
}
inline uint32_t supplied(const State& s, int p) { return flood(*s.mp, 1u << s.mp->base[p], own_mask(s, p)); }
inline int sum_value(const Map& mp, uint32_t m) { int v = 0; while (m) { int i = __builtin_ctz(m); m &= m - 1; v += mp.value[i]; } return v; }

inline void step(State& s, const Orders& o0, const Orders& o1) {
  if (s.winner != -2) return;
  const Map& mp = *s.mp; const int n = mp.n;
  static thread_local int flow[2][MAXN][MAXN];
  static thread_local bool init = false;
  if (!init) { memset(flow, 0, sizeof flow); init = true; }
  int left[MAXN]; memcpy(left, s.troops, sizeof(int) * n);
  const Orders* od[2] = {&o0, &o1};
  int touched[2][256], tk[2] = {0, 0};
  int arrive[2][MAXN]; memset(arrive, 0, sizeof arrive);
  for (int p = 0; p < 2; p++) for (int k = 0; k < od[p]->k; k++) {
    const Order& o = od[p]->o[k];
    if (o.s < 0 || o.s >= n || o.d < 0 || o.d >= n || s.owner[o.s] != p || !(mp.nb[o.s] >> o.d & 1) || o.n < 1 || o.n > left[o.s]) continue;
    left[o.s] -= o.n;
    if (!flow[p][o.s][o.d]) touched[p][tk[p]++] = o.s * MAXN + o.d;
    flow[p][o.s][o.d] += o.n;
  }
  memcpy(s.troops, left, sizeof(int) * n);
  for (int k = 0; k < tk[0]; k++) {
    int a = touched[0][k] / MAXN, b = touched[0][k] % MAXN; int x = flow[0][a][b], y = flow[1][b][a];
    if (y) { flow[0][a][b] = std::max(x - y, 0); flow[1][b][a] = std::max(y - x, 0); }
  }
  uint32_t hit = 0;
  for (int p = 0; p < 2; p++) for (int k = 0; k < tk[p]; k++) {
    int a = touched[p][k] / MAXN, b = touched[p][k] % MAXN;
    if (flow[p][a][b]) { arrive[p][b] += flow[p][a][b]; hit |= 1u << b; }
    flow[p][a][b] = 0;
  }
  while (hit) {
    int i = __builtin_ctz(hit); hit &= hit - 1;
    int f[3] = {arrive[0][i], arrive[1][i], 0};
    f[s.owner[i] < 0 ? 2 : s.owner[i]] += s.troops[i];
    int top = 0; for (int q = 1; q < 3; q++) if (f[q] > f[top]) top = q;
    int sec = 0; for (int q = 0; q < 3; q++) if (q != top) sec = std::max(sec, f[q]);
    if (f[top] == sec) s.troops[i] = 0;
    else { s.troops[i] = f[top] - sec; s.owner[i] = top == 2 ? -1 : top; }
  }
  bool lost0 = s.owner[mp.base[0]] == 1, lost1 = s.owner[mp.base[1]] == 0;
  s.turn++;
  auto by_score = [&]() { s.winner = s.points[0] > s.points[1] ? 0 : s.points[1] > s.points[0] ? 1 : -1; };
  if (lost0 || lost1) { if (lost0 && lost1) by_score(); else { s.winner = lost0 ? 1 : 0; s.by_base = true; } return; }
  uint32_t fed[2] = {supplied(s, 0), supplied(s, 1)};
  for (int p = 0; p < 2; p++) s.points[p] += sum_value(mp, fed[p]);
  for (int i = 0; i < n; i++) {
    int p = s.owner[i]; if (p < 0) continue;
    if (fed[p] >> i & 1) { if (s.troops[i] < CAP) s.troops[i] = std::min(CAP, s.troops[i] + mp.value[i]); }
    else { s.troops[i] -= (s.troops[i] + 4) / 5; if (s.troops[i] <= 0) { s.troops[i] = 0; s.owner[i] = -1; } }
  }
  if (s.turn >= TURNS) by_score();
}
