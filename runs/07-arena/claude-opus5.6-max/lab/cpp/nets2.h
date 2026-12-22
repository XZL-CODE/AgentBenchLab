// 同时使用大网络（策略+价值）和小网络（只用价值头，给搜索叶子打分）
#pragma once
#include "sim.h"
#include <immintrin.h>
#ifndef BIGD
#define BIGD 64
#endif
#ifndef BIGL
#define BIGL 3
#endif
#ifndef SMD
#define SMD 32
#endif
#ifndef SML
#define SML 1
#endif
#undef DD
#undef LL
#define DD SMD
#define LL SML
#define PTFEAT
namespace sml {
#include "nn.h"
}
#undef PTFEAT
#undef DD
#undef LL
#define DD BIGD
#define LL BIGL
#include "nn.h"
