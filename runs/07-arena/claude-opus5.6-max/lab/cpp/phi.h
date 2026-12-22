// 训练用的势函数（奖励塑形）；价值头学到的是"终局结果 - phi"
#pragma once
#include "sim.h"
static float phi(const State& s, int me) {
  if (s.winner != -2) return 0; int rem = TURNS - s.turn; int td = 0; for (int i = 0; i < s.mp->n; i++) if (s.owner[i] >= 0) td += s.owner[i] == me ? s.troops[i] : -s.troops[i];
  float pd = sum_value(*s.mp, supplied(s, me)) - sum_value(*s.mp, supplied(s, 1 - me)); float sd = s.points[me] - s.points[1 - me];
  return 0.4f * std::tanh((sd + 0.6f * rem * pd + 0.06f * rem * td) / (30.f + rem));
}
