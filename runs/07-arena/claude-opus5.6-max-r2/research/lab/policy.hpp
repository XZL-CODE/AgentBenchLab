// 参数化启发式策略。既当独立 bot，也当搜索里的推演策略。Python 版逐行对应这里的逻辑。
#pragma once
#include "game.hpp"
#define PARAMS(X) \
 X(HOLD_ATT, 0.5) X(HOLD_FLOW, 0.8) X(HOLD_BASE, 1.0) X(BASE2, 0.3) \
 X(N_A, 1.0) X(N_B, 0.2) X(N_C, 1.0) X(N_CONT, 0.2) \
 X(E_A, 2.0) X(E_B, 0.5) X(E_CUT, 1.0) X(E_F, 2.0) X(E_SUP, 0.3) \
 X(FE, 1.0) X(FE_T, 0.3) X(GAMMA, 0.7) X(OWN_D, 1.0) X(OWN_CUT, 0.5) X(E_BASE, 5.0) X(HOLD_CUT, 0.0) \
 X(PUSH, 0.0) X(N_LATE, 1.0) X(LITE, 0.0) X(DEM_N, 1.0) X(DEM_E, 1.0) X(DEM_E0, 5.0) X(OWN_W, 0.0) X(OWN_F, 2.0) X(SAT, 0.1) X(REAR, 0.0) X(E_OVER, 0.0) X(N_OVER, 0.0)
enum Param {
#define X(a, b) a,
    PARAMS(X)
#undef X
    NP
};
static const char* PNAME[NP] = {
#define X(a, b) #a,
    PARAMS(X)
#undef X
};
static const double PDEF[NP] = {
#define X(a, b) b,
    PARAMS(X)
#undef X
};
struct Theta { double v[NP]; Theta() { memcpy(v, PDEF, sizeof v); } double operator[](int i) const { return v[i]; } double& operator[](int i) { return v[i]; } };

// 强制项：force>=0 时优先对该目标投入全部可用兵力；ban 里的目标不主动进攻。
struct Mod { uint32_t force = 0, allin = 0, ban = 0, reinf = 0; bool noAttackEnemy = false, hasTw = false; double tw[MAXN]; Mod() { for (double& x : tw) x = 1; } };

inline void policyLite(const GMap& m, const State& s, int p, const Theta& th, Orders& out, const Mod* mod);
inline void policy(const GMap& m, const State& s, int p, const Theta& th, Orders& out, const Mod* mod = nullptr) {
    if (th[LITE] > 0) return policyLite(m, s, p, th, out, mod);
    const int n = m.n, q = 1 - p;
    out.k = 0;
    int en[MAXN] = {}, mn[MAXN] = {}, rem[MAXN];
    const int *o = s.owner, *T = s.troops;
    uint32_t mine = 0, foe = 0;
    for (int i = 0; i < n; i++) {
        rem[i] = 0;
        if (o[i] == p) { mine |= 1u << i; rem[i] = T[i]; if (T[i]) for (int k = 0; k < m.deg[i]; k++) mn[m.adj[i][k]] += T[i]; }
        else if (o[i] == q) { foe |= 1u << i; if (T[i]) for (int k = 0; k < m.deg[i]; k++) en[m.adj[i][k]] += T[i]; }
    }
    const int mb = m.bases[p], eb = m.bases[q];
    uint32_t myFed = flood(m, mine, mb), foeFed = flood(m, foe, eb);
    int left = TURNS - s.turn;
    // 每个己方据点的留守量（按相邻敌军折算）
    double hold[MAXN]; double hf[MAXN];
    int cutMine[MAXN] = {};
    for (int i = 0; i < n; i++) {
        hold[i] = 0; hf[i] = 0;
        if (!(mine >> i & 1)) continue;
        if (en[i] || i == mb) {
            if (i == mb) {
                int e2 = 0;
                for (int j = 0; j < n; j++) if (o[j] == q && m.D[mb][j] == 2) e2 += T[j];
                hold[i] = th[HOLD_BASE] * en[i] + th[BASE2] * e2; hf[i] = th[HOLD_BASE];
            } else {
                uint32_t rest = flood(m, mine & ~(1u << i), mb);
                int c = 0; for (uint32_t x = myFed & ~rest & ~(1u << i); x; x &= x - 1) c += m.value[__builtin_ctz(x)];
                cutMine[i] = c;
                hf[i] = th[HOLD_ATT] + th[HOLD_CUT] * c; hold[i] = hf[i] * en[i];
            }
        }
    }
    // 进攻目标
    int tg[MAXN], nt = 0, need[MAXN]; double sc[MAXN], at[MAXN];
    for (int t = 0; t < n; t++) {
        if (o[t] == p) continue;
        if (o[t] < 0) {
            double base = (th[N_A] * m.value[t] + th[N_B]) / (T[t] + th[N_C]);
            if (T[t] >= left * m.value[t]) base *= th[N_LATE] * 0.2;
            need[t] = T[t] + 1 + (int)(th[N_CONT] * en[t]);
            sc[t] = base; at[t] = base;
        } else {
            int c = 0;
            if (mn[t] && (foeFed >> t & 1)) {
                uint32_t rest = flood(m, foe & ~(1u << t), eb);
                for (uint32_t x = foeFed & ~rest & ~(1u << t); x; x &= x - 1) c += m.value[__builtin_ctz(x)];
            }
            double g = th[E_A] * m.value[t] + th[E_B] + (t == eb ? th[E_BASE] : th[E_CUT] * c);
            need[t] = T[t] + 1 + (int)(th[E_SUP] * en[t]);
            if (t == eb) need[t] = T[t] + 1;
            sc[t] = g / (need[t] + th[E_F]);
            at[t] = th[FE] * g / (1.0 + th[E_F] + th[FE_T] * (T[t] + th[E_SUP] * en[t]));
            if (t == eb) sc[t] += 1000;
        }
        if (mn[t]) {
            if (mod) {
                if (mod->ban >> t & 1) continue;
                if (mod->noAttackEnemy && o[t] == q) continue;
                if (mod->force >> t & 1) sc[t] = 1e9 + sc[t];
            }
            tg[nt++] = t;
        }
    }
    for (int i = 1; i < nt; i++) { int x = tg[i], j = i - 1; while (j >= 0 && sc[tg[j]] < sc[x]) { tg[j + 1] = tg[j]; j--; } tg[j + 1] = x; }
    uint32_t taken = 0;
    if (mod) for (uint32_t rr = mod->reinf; rr; rr &= rr - 1) {
        int r = __builtin_ctz(rr);
        for (int k = 0; k < m.deg[r]; k++) { int i = m.adj[r][k]; if (o[i] == p && rem[i] > 0) { int a = rem[i] - (i == mb ? (int)ceil(hold[i]) : 0); if (a > 0) { out.add(i, r, a); rem[i] -= a; } } }
    }
    for (int z = 0; z < nt; z++) {
        int t = tg[z];
        bool forced = mod && (mod->force >> t & 1); bool allin = mod && (mod->allin >> t & 1);
        int av[MAXN], src[MAXN], ns = 0, tot = 0;
        for (int k = 0; k < m.deg[t]; k++) {
            int i = m.adj[t][k];
            if (o[i] != p || rem[i] <= 0) continue;
            double h = forced && i != mb ? 0 : hold[i];
            if (h > 0 && o[t] == q) h -= hf[i] * T[t];
            int a = h > 0 ? rem[i] - (int)ceil(h) : rem[i];
            if (t == eb && T[t] + 1 <= mn[t]) a = rem[i];
            if (a > 0) { av[i] = a; src[ns++] = i; tot += a; }
        }
        if (tot < need[t] && !(allin && tot > 0)) continue;
        int leftN = allin ? tot : need[t];
        // 可选去处少的据点先出兵，其次兵多的先出
        auto key = [&](int i) { int c = 0; for (int k = 0; k < m.deg[i]; k++) if (o[m.adj[i][k]] != p) c++; return c * 1000 - av[i]; };
        int kk[MAXN]; for (int a = 0; a < ns; a++) kk[src[a]] = key(src[a]);
        for (int a = 1; a < ns; a++) { int x = src[a], j = a - 1; while (j >= 0 && kk[src[j]] > kk[x]) { src[j + 1] = src[j]; j--; } src[j + 1] = x; }
        for (int a = 0; a < ns && leftN > 0; a++) { int i = src[a], x = min(av[i], leftN); out.add(i, t, x); rem[i] -= x; leftN -= x; }
        taken |= 1u << t;
    }
    // 剩余兵力流向：目标吸引力按距离衰减
    double G[100]; G[0] = 1; for (int d = 1; d < 40; d++) G[d] = G[d - 1] * th[GAMMA];
    double ownA[MAXN];
    for (int x = 0; x < n; x++) {
        ownA[x] = 0;
        if (o[x] == p && en[x] > T[x]) {
            double g = m.value[x] + th[OWN_CUT] * cutMine[x] + (x == mb ? 10 : 0);
            ownA[x] = th[OWN_D] * g / (en[x] - T[x] + th[E_F]);
        }
    }
    for (int i = 0; i < n; i++) {
        if (rem[i] <= 0) continue;
        int r = rem[i];
        if (hold[i] > 0) { double h = i == mb ? hold[i] : th[HOLD_FLOW] * en[i]; r -= (int)ceil(h); if (r <= 0) continue; }
        double bv = 0; int bx = -1;
        for (int x = 0; x < n; x++) {
            double a;
            if (o[x] == p) { if (ownA[x] <= 0) continue; a = ownA[x]; if (x == i) a *= 1.0; }
            else { if (taken >> x & 1) continue; a = at[x]; }
            a *= G[m.D[i][x]];
            if (a > bv) { bv = a; bx = x; }
        }
        if (bx < 0 || bx == i) continue;
        if (m.D[i][bx] == 1 && o[bx] != p) {
            // 相邻目标还打不动：留在原地攒兵
            continue;
        }
        int nh = -1, bt = -1;
        for (int k = 0; k < m.deg[i]; k++) {
            int j = m.adj[i][k];
            if (m.D[j][bx] != m.D[i][bx] - 1) continue;
            if (o[j] != p && !(taken >> j & 1)) continue;
            int w = o[j] == p ? T[j] + 1 : 0;
            if (w > bt) { bt = w; nh = j; }
        }
        if (nh < 0) continue;
        out.add(i, nh, r); rem[i] -= r;
    }
}


// 精简策略：去掉割点与己方缺口计算。Python 版 bot 与此逐行对应（LITE>0 时启用）。
inline void policyLite(const GMap& m, const State& s, int p, const Theta& th, Orders& out, const Mod* mod) {
    const int n = m.n, q = 1 - p; out.k = 0;
    const int *o = s.owner, *T = s.troops;
    int en[MAXN] = {}, mn[MAXN] = {}, rem[MAXN];
    for (int i = 0; i < n; i++) {
        rem[i] = 0; if (!T[i] || o[i] < 0) continue;
        if (o[i] == p) { rem[i] = T[i]; for (int k = 0; k < m.deg[i]; k++) mn[m.adj[i][k]] += T[i]; }
        else for (int k = 0; k < m.deg[i]; k++) en[m.adj[i][k]] += T[i];
    }
    const int mb = m.bases[p], eb = m.bases[q]; int left = TURNS - s.turn;
    if (mod) for (uint32_t rr = mod->reinf; rr; rr &= rr - 1) {
        int r = __builtin_ctz(rr);
        for (int k = 0; k < m.deg[r]; k++) { int i = m.adj[r][k]; if (o[i] == p && rem[i] > 0) { int a = rem[i]; if (i == mb) a -= (int)ceil(th[HOLD_BASE] * en[i]); if (a > 0) { out.add(i, r, a); rem[i] -= a; } } }
    }
    int tg[MAXN], nt = 0, need[MAXN]; double sc[MAXN], at[MAXN]; int fl[MAXN], nf = 0;
    for (int t = 0; t < n; t++) {
        if (o[t] == p) continue;
        fl[nf++] = t;
        if (o[t] < 0) {
            double b = (th[N_A] * m.value[t] + th[N_B]) / (T[t] + th[N_C]);
            if (T[t] >= left * m.value[t]) b *= 0.2;
            if (mod && mod->hasTw) b *= mod->tw[t];
            sc[t] = at[t] = b; need[t] = T[t] + 1 + (int)(th[N_CONT] * en[t]);
        } else {
            double g = th[E_A] * m.value[t] + th[E_B]; if (t == eb) g += th[E_BASE];
            if (mod && mod->hasTw) g *= mod->tw[t];
            need[t] = T[t] + 1 + (t == eb ? 0 : (int)(th[E_SUP] * en[t]));
            sc[t] = g / (need[t] + th[E_F]); at[t] = th[FE] * g / (1.0 + th[E_F] + th[FE_T] * T[t]);
            if (t == eb) sc[t] += 1000;
        }
        if (!mn[t]) continue;
        if (mod) { if (mod->ban >> t & 1) continue; if (mod->noAttackEnemy && o[t] == q) continue; if (mod->force >> t & 1) sc[t] += 1e6; }
        tg[nt++] = t;
    }
    for (int i = 1; i < nt; i++) { int x = tg[i], j = i - 1; while (j >= 0 && sc[tg[j]] < sc[x]) { tg[j + 1] = tg[j]; j--; } tg[j + 1] = x; }
    uint32_t taken = 0;
    for (int z = 0; z < nt; z++) {
        int t = tg[z]; bool forced = mod && (mod->force >> t & 1), allin = mod && (mod->allin >> t & 1);
        int av[MAXN], src[MAXN], ns = 0, tot = 0, sub = o[t] == q ? T[t] : 0;
        bool strike = t == eb && T[t] + 1 <= mn[t];
        for (int k = 0; k < m.deg[t]; k++) {
            int i = m.adj[t][k]; if (rem[i] <= 0) continue;
            int a = rem[i];
            if (!strike) { int e = en[i] - sub; if (e > 0) { if (i == mb) a -= (int)ceil(th[HOLD_BASE] * e); else if (!forced) a -= (int)ceil(th[HOLD_ATT] * e); } }
            if (a > 0) { av[i] = a; src[ns++] = i; tot += a; }
        }
        if (tot < need[t] && !(allin && tot > 0)) continue;
        int want = allin ? tot : need[t] + (int)((tot - need[t]) * (o[t] == q ? th[E_OVER] : en[t] > 0 ? th[N_OVER] : 0.0));
        if (want < tot) for (int a = 1; a < ns; a++) { int x = src[a], j = a - 1; while (j >= 0 && av[src[j]] < av[x]) { src[j + 1] = src[j]; j--; } src[j + 1] = x; }
        for (int a = 0; a < ns && want > 0; a++) { int i = src[a], x = min(av[i], want); out.add(i, t, x); rem[i] -= x; want -= x; }
        taken |= 1u << t;
    }
    double G[40]; G[0] = 1; for (int d = 1; d < 40; d++) G[d] = G[d - 1] * th[GAMMA];
    if (th[LITE] >= 2) {
        // 需求受限的后勤：每个目标只吸引"够用"的兵力，满足后吸引力乘 SAT，剩余兵力转向下一个目标
        double dem[MAXN]; int own2[MAXN], no = 0;
        for (int k = 0; k < nf; k++) { int x = fl[k]; if (taken >> x & 1) continue; dem[x] = o[x] < 0 ? th[DEM_N] * need[x] : th[DEM_E] * (T[x] + en[x]) + th[DEM_E0]; }
        if (th[OWN_W] > 0) for (int x = 0; x < n; x++) if (o[x] == p && en[x] > T[x]) { at[x] = th[OWN_W] * (m.value[x] + (x == mb ? 10 : 0)) / (en[x] - T[x] + th[OWN_F]); dem[x] = en[x] - T[x]; own2[no++] = x; }
        int nd[MAXN], c = 0, r[MAXN], bx[MAXN]; double bv[MAXN];
        auto pick = [&](int i) { bv[i] = 0; bx[i] = -1; const int* D = m.D[i];
            for (int k = 0; k < nf; k++) { int x = fl[k]; if (taken >> x & 1) continue; double a = at[x] * G[D[x]]; if (dem[x] <= 0) a *= th[SAT]; if (a > bv[i]) { bv[i] = a; bx[i] = x; } }
            for (int k = 0; k < no; k++) { int x = own2[k]; if (x == i) continue; double a = at[x] * G[D[x]]; if (dem[x] <= 0) a *= th[SAT]; if (a > bv[i]) { bv[i] = a; bx[i] = x; } } };
        for (int i = 0; i < n; i++) { r[i] = rem[i]; if (r[i] <= 0) continue; if (i == mb && en[i]) { r[i] -= (int)ceil(th[HOLD_BASE] * en[i]); if (r[i] <= 0) continue; } pick(i); if (bx[i] >= 0) nd[c++] = i; }
        for (int a = 1; a < c; a++) { int x = nd[a], j = a - 1; while (j >= 0 && bv[nd[j]] < bv[x]) { nd[j + 1] = nd[j]; j--; } nd[j + 1] = x; }
        for (int z = 0; z < c; z++) { int i = nd[z]; if (dem[bx[i]] <= 0) pick(i); int x = bx[i]; if (x < 0) continue; dem[x] -= r[i];
            if (m.D[i][x] == 1) { if (o[x] == p) out.add(i, x, r[i]); continue; }
            int nh = -1, bt = -1, dd = m.D[i][x] - 1;
            for (int k = 0; k < m.deg[i]; k++) { int j = m.adj[i][k]; if (m.D[j][x] != dd) continue; int w; if (o[j] == p) w = T[j] + 1; else if (taken >> j & 1) w = 0; else continue; if (w > bt) { bt = w; nh = j; } }
            if (nh >= 0) out.add(i, nh, r[i]); }
        return;
    }
    for (int i = 0; i < n; i++) {
        int r = rem[i]; if (r <= 0) continue;
        if (i == mb && en[i]) { r -= (int)ceil(th[HOLD_BASE] * en[i]); if (r <= 0) continue; }
        double bv = 0; int bx = -1;
        for (int k = 0; k < nf; k++) { int x = fl[k]; if (taken >> x & 1) continue; double a = at[x] * G[m.D[i][x]]; if (a > bv) { bv = a; bx = x; } }
        if (bx < 0 || m.D[i][bx] == 1) continue;
        int nh = -1, bt = -1, dd = m.D[i][bx] - 1;
        for (int k = 0; k < m.deg[i]; k++) { int j = m.adj[i][k]; if (m.D[j][bx] != dd) continue; int w; if (o[j] == p) w = T[j] + 1; else if (taken >> j & 1) w = 0; else continue; if (w > bt) { bt = w; nh = j; } }
        if (nh >= 0) out.add(i, nh, r);
    }
}

// 官方示范「贪吃」的复刻
inline void tanchi(const GMap& m, const State& s, int p, Orders& out) {
    out.k = 0; int st[MAXN], q[MAXN], h = 0, t = 0;
    for (int i = 0; i < m.n; i++) { st[i] = 99; if (s.owner[i] != p) { st[i] = 0; q[t++] = i; } }
    while (h < t) { int u = q[h++]; for (int k = 0; k < m.deg[u]; k++) { int v = m.adj[u][k]; if (st[v] == 99) { st[v] = st[u] + 1; q[t++] = v; } } }
    for (int i = 0; i < m.n; i++) {
        if (s.owner[i] != p || !s.troops[i]) continue;
        int b = -1;
        for (int k = 0; k < m.deg[i]; k++) { int v = m.adj[i][k]; if (s.owner[v] == p) continue; if (b < 0 || s.troops[v] < s.troops[b] || (s.troops[v] == s.troops[b] && m.value[v] > m.value[b])) b = v; }
        if (b >= 0) { if (s.troops[i] > s.troops[b] + 1) out.add(i, b, s.troops[b] + 1); }
        else { b = m.adj[i][0]; for (int k = 1; k < m.deg[i]; k++) if (st[m.adj[i][k]] < st[b]) b = m.adj[i][k]; out.add(i, b, s.troops[i]); }
    }
}
