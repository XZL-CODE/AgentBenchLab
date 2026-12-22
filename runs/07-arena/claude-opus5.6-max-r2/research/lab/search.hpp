// 前向搜索：候选指令集 × 对手应对，各推演若干回合后用局面评估打分。
#pragma once
#include "evalx.hpp"
#include "evaly.hpp"
#include "evalz.hpp"
constexpr int NF = 9, NB = 10;
struct EvalW { double scale = 1; double mix1 = 0, mix2 = 0, mix3 = 0, lam = 0, margin = 9; EvalX x; EvalY y; shared_ptr<EvalZ> z; double w[NB][NF + 1]; EvalW() { memset(w, 0, sizeof w); for (int b = 0; b < NB; b++) { w[b][0] = 0.02; w[b][1] = 0.005; w[b][2] = 0.1; w[b][3] = 0.002 * (1 + b); w[b][4] = 1; w[b][5] = 1; } } };

inline void feats(const GMap& m, const State& s, int p, double* f) {
    int q = 1 - p, Ts[2] = {0, 0}, Tu[2] = {0, 0}, I[2] = {0, 0}, en[2] = {0, 0}, fr[2] = {0, 0};
    uint32_t fed[2], own[2];
    for (int k = 0; k < 2; k++) { own[k] = ownMask(m, s, k); fed[k] = flood(m, own[k], m.bases[k]); }
    for (int i = 0; i < m.n; i++) {
        int o = s.owner[i]; if (o < 0) continue;
        if (fed[o] >> i & 1) { Ts[o] += s.troops[i]; I[o] += m.value[i]; } else Tu[o] += s.troops[i];
        if (m.am[i] & own[1 - o]) fr[o] += s.troops[i];
    }
    for (int k = 0; k < 2; k++) { int b = m.bases[k]; for (int j = 0; j < m.deg[b]; j++) if (s.owner[m.adj[b][j]] == 1 - k) en[k] += s.troops[m.adj[b][j]]; en[k] = max(0, en[k] - s.troops[b]); }
    int left = TURNS - s.turn;
    f[0] = Ts[p] - Ts[q]; f[1] = Tu[p] - Tu[q]; f[2] = I[p] - I[q]; f[3] = s.pts[p] - s.pts[q];
    f[4] = double(Ts[p] - Ts[q]) / (Ts[p] + Ts[q] + 10); f[5] = double(I[p] - I[q]) / (I[p] + I[q] + 1);
    f[6] = double(min(20, en[q]) - min(20, en[p])); f[7] = (f[3] + f[2] * left) / (10.0 + left); f[8] = double(fr[p] - fr[q]) / (fr[p] + fr[q] + 10);
}
inline double evalState(const GMap& m, const State& s, int p, const EvalW& W) {
    if (W.z) return evalZ(m, s, p, *W.z);
    if (W.y.on) return evalY(m, s, p, W.y);
    if (W.x.on) return evalX(m, s, p, W.x);
    if (s.winner >= 0) return s.winner == 2 ? 0.5 : s.winner == p ? 1.0 + 0.001 * (TURNS - s.turn) : 0.0 - 0.001 * (TURNS - s.turn);
    double f[NF]; feats(m, s, p, f);
    const double* w = W.w[min(NB - 1, s.turn * NB / TURNS)];
    double z = 0; for (int i = 0; i < NF; i++) z += w[i] * f[i];
    return 1 / (1 + exp(-z));
}
struct SParam {
    int H = 6, nopp = 1, rounds = 1, budget = 100000;
    double worst = 0.0;  // 混入最坏应对的比例
    bool ban = true, allin = true, reinf = true, hold = true;
};
struct Cand { Mod mod; Orders o; double val; double vs[4]; };
inline bool sameOrders(const Orders& a, const Orders& b) {
    if (a.k != b.k) return false;
    for (int i = 0; i < a.k; i++) if (a.o[i].s != b.o[i].s || a.o[i].d != b.o[i].d || a.o[i].n != b.o[i].n) return false;
    return true;
}
struct SearchStat { long long steps = 0, calls = 0; };
inline double rollout(const GMap& m, const State& s, int p, const Orders& mine, const Orders& foe, int H, const Theta& th, const Theta& thq, const EvalW& W, SearchStat& st, const Mod* pm = nullptr, const Mod* qm = nullptr, double need = -1e9) {
    State x = s; Orders a, b;
    step(m, x, p == 0 ? mine : foe, p == 0 ? foe : mine); st.steps++;
    double acc = 0, rest = 1, tot = 0, pw[16]; if (W.lam > 0) { double q = 1; for (int h = 1; h <= H; h++) { pw[h] = q; tot += q; q *= W.lam; } }
    for (int h = 1; h < H && x.winner < 0; h++) {
        double w = W.lam > 0 ? pw[h] / tot : h == H - 1 ? W.mix1 : h == H - 2 ? W.mix2 : h == H - 3 ? W.mix3 : 0;
        if (w > 0) { double v = evalState(m, x, p, W); acc += w * v; rest -= w; if (acc + rest * min(1.0, v + W.margin) < need) return acc + rest * v; }
        policy(m, x, p, th, a, pm); policy(m, x, 1 - p, thq, b, qm);
        step(m, x, p == 0 ? a : b, p == 0 ? b : a); st.steps++;
    }
    return acc + rest * evalState(m, x, p, W);
}
inline void searchAct(const GMap& m, const State& s, int p, const Theta& th, const EvalW& W, const SParam& sp, Orders& out, SearchStat& st) {
    int q = 1 - p; st.calls++;
    vector<Orders> O;
    { Orders o; policy(m, s, q, th, o); O.push_back(o); }
    if (sp.nopp > 1) { Theta t2 = th; t2[HOLD_ATT] *= 0.3; t2[E_SUP] = 0; t2[HOLD_FLOW] *= 0.5; Orders o; policy(m, s, q, t2, o); if (!sameOrders(o, O[0])) O.push_back(o); }
    if (sp.nopp > 2) { Mod md; md.noAttackEnemy = true; Orders o; policy(m, s, q, th, o, &md); bool dup = false; for (auto& x : O) dup |= sameOrders(o, x); if (!dup) O.push_back(o); }
    long long start = st.steps;
    auto value = [&](const Orders& o) {
        double sum = 0, mn = 9;
        for (auto& x : O) { double v = rollout(m, s, p, o, x, sp.H, th, th, W, st); sum += v; mn = min(mn, v); }
        return (1 - sp.worst) * sum / O.size() + sp.worst * mn;
    };
    vector<Cand> seen;
    auto tryMod = [&](const Mod& md, Cand& best) {
        if (st.steps - start >= sp.budget) return;
        Cand c; c.mod = md; policy(m, s, p, th, c.o, &md);
        for (auto& x : seen) if (sameOrders(x.o, c.o)) return;
        c.val = value(c.o); seen.push_back(c);
        if (c.val > best.val + 1e-9) best = c;
    };
    Cand best; best.mod = Mod(); policy(m, s, p, th, best.o); best.val = value(best.o); seen.push_back(best);
    uint32_t mine = ownMask(m, s, p), foe = ownMask(m, s, q);
    for (int r = 0; r < sp.rounds; r++) {
        Cand cur = best; double before = best.val;
        for (int t = 0; t < m.n; t++) {
            uint32_t b = 1u << t;
            if (!(mine & b)) {
                if (!(m.am[t] & mine)) continue;
                if (cur.mod.force & b) { if (sp.allin && !(cur.mod.allin & b)) { Mod md = cur.mod; md.allin |= b; tryMod(md, best); } continue; }
                { Mod md = cur.mod; md.force |= b; md.ban &= ~b; tryMod(md, best); if (sp.allin) { md.allin |= b; tryMod(md, best); } }
                if (sp.ban) { bool att = false; for (int k = 0; k < cur.o.k; k++) att |= cur.o.o[k].d == t; if (att) { Mod md = cur.mod; md.ban |= b; md.force &= ~b; md.allin &= ~b; tryMod(md, best); } }
            } else if (sp.reinf && (m.am[t] & foe) && (m.am[t] & mine) && !(cur.mod.reinf & b)) { Mod md = cur.mod; md.reinf |= b; tryMod(md, best); }
        }
        if (r == 0 && sp.hold) { Mod md; md.noAttackEnemy = true; tryMod(md, best); }
        if (best.val <= before + 1e-9) break;
    }
    out = best.o;
}
