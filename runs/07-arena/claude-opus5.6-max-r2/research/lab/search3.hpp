// 第三版：双方交替求最佳应对（double oracle 的截断版）。先替对手搜索，得到更像强手的应对，再优化我方计划。
#pragma once
#include "search2.hpp"
struct S3Param {
    int H = 5, b1 = 60, b2 = 100, b3 = 0, b4 = 0, nopp = 3, minT = 1, passes = 3, best = 1, minOv = 3; double w0 = 1, w1 = 1, w2 = 1, w3 = 1, worst = 0; int openT = 0, Hopen = 5; int ov = 1; double bm = 1.0; int bT = 0; int ord = 0; int oracle = 0; int tw = 0, twR = 2, carry = 0, carryF = 0, topk = 2, sty = 0; double twHi = 5, twLo = 0.2; int fit = 0; double fd = 0.7, fs = 6, fmin = 0.05, aH = 0.6;
};
struct Ctx { const GMap& m; const State& s; const Theta& th; const EvalW& W; SearchStat& st; int H; };
struct OppSet { vector<Orders> o; vector<uint64_t> h; vector<double> w; vector<Mod> pm; };
struct S3Mem { bool has = false, hasF = false; Mod mine, foe; bool seen = false; State last; Orders myLast, pred[6]; int np = 0; double err[6] = {0, 0, 0, 0, 0, 0}; };
inline Mod persistOf(const Mod& m) { Mod r; r.hasTw = m.hasTw; memcpy(r.tw, m.tw, sizeof r.tw); return r; }
inline double evalPlan(Ctx& c, int p, const Orders& o, const OppSet& O, double worst, double* vs, const Mod* pm = nullptr) {
    double ws = 0, a = 0, mn = 9; for (double x : O.w) ws += x; double left = ws;
    for (size_t j = 0; j < O.o.size(); j++) { double v = rollout(c.m, c.s, p, o, O.o[j], c.H, c.th, c.th, c.W, c.st, pm, O.pm[j].hasTw ? &O.pm[j] : nullptr); vs[j] = v; a += O.w[j] * v; mn = min(mn, v); left -= O.w[j]; }
    return (1 - worst) * a / ws + worst * mn;
}
inline void improve(Ctx& c, int p, PV& cur, const OppSet& O, double worst, long long limit, const S3Param& sp, bool ovs) {
    const GMap& m = c.m; const State& s = c.s; int q = 1 - p, J = O.o.size();
    unordered_set<uint64_t> seen; Mod cpm = persistOf(cur.pl.mod); cur.val = evalPlan(c, p, cur.o, O, worst, cur.vs, cpm.hasTw ? &cpm : nullptr); auto keyOf = [&](const PV& x) { uint64_t h = hashOrders(m, x.o); if (x.pl.mod.hasTw) for (int i = 0; i < m.n; i++) h = h * 1000003 + (uint64_t)(x.pl.mod.tw[i] * 1000); return h; }; seen.insert(keyOf(cur));
    double ws = 0; for (double x : O.w) ws += x;
    PV bestPV; bool improved = false;
    auto combine = [&](const double* v) { double a = 0, mn = 9; for (int j = 0; j < J; j++) { a += O.w[j] / ws * v[j]; mn = min(mn, v[j]); } return (1 - worst) * a + worst * mn; };
    auto attempt = [&](const Plan& pl) {
        if (c.st.steps >= limit) return;
        PV n; n.pl = pl; buildPlan(m, s, p, c.th, n.pl, n.o);
        if (!seen.insert(keyOf(n)).second) return;
        Mod npm = persistOf(n.pl.mod); const Mod* np = npm.hasTw ? &npm : nullptr;
        double target = sp.best && improved ? bestPV.val : cur.val;
        for (int j = 0; j < J; j++) n.vs[j] = cur.vs[j];
        for (int j = 0; j < J; j++) { double nd = -1e9; if (c.W.margin < 5) { double a = 0; for (int k = 0; k < J; k++) if (k != j) a += O.w[k] / ws * n.vs[k]; nd = (target - a) / (O.w[j] / ws); } n.vs[j] = rollout(m, s, p, n.o, O.o[j], c.H, c.th, c.th, c.W, c.st, np, O.pm[j].hasTw ? &O.pm[j] : nullptr, nd); if (j + 1 < J && combine(n.vs) < (c.W.margin < 5 ? target : cur.val)) return; }
        n.val = combine(n.vs);
        if (n.val > target + 1e-9) { improved = true; if (sp.best) bestPV = n; else cur = n; }
    };
    uint32_t mine = ownMask(m, s, p), foe = ownMask(m, s, q);
    vector<int> T; for (int t = 0; t < m.n; t++) if (!(mine >> t & 1) && (m.am[t] & mine)) T.push_back(t);
    auto imp = [&](int t) { return (foe >> t & 1 ? 100 : 0) + (t == m.bases[q] ? 1000 : 0) + m.value[t] * 10 - s.troops[t]; };
    stable_sort(T.begin(), T.end(), [&](int a, int b) { return imp(a) > imp(b); });
    vector<int> My; for (int i = 0; i < m.n; i++) if ((mine >> i & 1) && s.troops[i] >= sp.minOv) My.push_back(i);
    stable_sort(My.begin(), My.end(), [&](int a, int b) { return s.troops[a] > s.troops[b]; });
    for (int pass = 0; pass < sp.passes && c.st.steps < limit; pass++) {
        improved = false;
        auto twPass = [&] {
        if (sp.tw) for (int t = 0; t < m.n; t++) { if (mine >> t & 1) continue; int d = 99; for (uint32_t z = mine; z; z &= z - 1) d = min(d, m.D[t][__builtin_ctz(z)]); if (d > sp.twR) continue; { Plan x = cur.pl; x.mod.hasTw = true; x.mod.tw[t] = min(50.0, x.mod.tw[t] * sp.twHi); attempt(x); } { Plan x = cur.pl; x.mod.hasTw = true; x.mod.tw[t] = max(0.01, x.mod.tw[t] * sp.twLo); attempt(x); } }
        };
        if (sp.ord == 1) twPass();
        for (int t : T) {
            uint32_t b = 1u << t;
            { Plan x = cur.pl; x.mod.force |= b; x.mod.allin |= b; x.mod.ban &= ~b; attempt(x); }
            { bool att = false; for (int k = 0; k < cur.o.k; k++) att |= cur.o.o[k].d == t; if (att) { Plan x = cur.pl; x.mod.ban |= b; x.mod.force &= ~b; x.mod.allin &= ~b; attempt(x); } }
            { Plan x = cur.pl; x.mod.force |= b; x.mod.allin &= ~b; x.mod.ban &= ~b; attempt(x); }
        }
        for (int r = 0; r < m.n; r++) if ((mine >> r & 1) && (m.am[r] & foe)) { Plan x = cur.pl; x.mod.reinf |= 1u << r; attempt(x); }
        if (pass == 0) { Plan x; x.mod.noAttackEnemy = true; attempt(x); }
        if (sp.ord == 0) twPass();
        if (ovs) for (int i : My) {
            { Plan x = cur.pl; x.ov[i] = -1; attempt(x); }
            for (int k = 0; k < m.deg[i]; k++) { Plan x = cur.pl; x.ov[i] = m.adj[i][k]; attempt(x); }
        }
        if (sp.best && improved) cur = bestPV;
        if (!improved) break;
    }
}
inline atomic<long long> STAT[40];
inline atomic<long long> ERRS[8], ERRN;
inline thread_local double g_lastval = 0, g_worst = 0;
inline void search3Act(const GMap& m, const State& s, int p, const Theta& th, const EvalW& W, const S3Param& sp, Orders& out, SearchStat& st, const Orders* truth = nullptr, S3Mem* mem = nullptr) {
    int q = 1 - p; st.calls++; double bm = s.turn < sp.bT ? sp.bm : 1.0;
    Ctx c{m, s, th, W, st, min(TURNS - s.turn, s.turn < sp.openT ? sp.Hopen : sp.H)};
    OppSet O, M;
    auto add = [&](OppSet& S, const Orders& o, double w, const Mod* md = nullptr) { uint64_t h = hashOrders(m, o); Mod pm; if (md) pm = persistOf(*md); if (pm.hasTw) for (int i = 0; i < m.n; i++) h = h * 1000003 + (uint64_t)(pm.tw[i] * 1000); for (size_t i = 0; i < S.h.size(); i++) if (S.h[i] == h) { S.w[i] += w; return; } S.o.push_back(o); S.h.push_back(h); S.w.push_back(w); S.pm.push_back(pm); };
    PV me, op; policy(m, s, p, th, me.o); policy(m, s, q, th, op.o);
    if (sp.fit && mem) {
        // 每个对手模型上一回合的预测与实际局面比误差，误差小的权重大
        if (mem->seen) for (int k = 0; k < mem->np; k++) { State x = mem->last; step(m, x, p == 0 ? mem->myLast : mem->pred[k], p == 0 ? mem->pred[k] : mem->myLast); double e = 0; for (int i = 0; i < m.n; i++) { int a = x.owner[i] == p ? x.troops[i] : x.owner[i] == q ? -x.troops[i] : 0, b = s.owner[i] == p ? s.troops[i] : s.owner[i] == q ? -s.troops[i] : 0; e += abs(a - b); } mem->err[k] = sp.fd * mem->err[k] + e; if (s.turn >= 5 && s.turn < 30) { ERRS[k] += (long long)e; if (k == 0) ERRN++; } }
        Orders R[4]; Mod RM[4]; R[0] = op.o; { Theta t2 = th; t2[HOLD_ATT] *= sp.aH; t2[E_OVER] = 1; policy(m, s, q, t2, R[1]); } { Mod md; md.noAttackEnemy = true; policy(m, s, q, th, R[2], &md); }
        PV base = op; if (sp.carryF && mem->hasF) { base.pl.mod = mem->foe; for (int i = 0; i < m.n; i++) base.pl.mod.tw[i] = s.owner[i] == q ? 1 : pow(base.pl.mod.tw[i], 0.8); buildPlan(m, s, q, th, base.pl, base.o); }
        add(M, me.o, 1); improve(c, q, base, M, 0, st.steps + (long long)(sp.b1 * bm), sp, false); R[3] = base.o; RM[3] = persistOf(base.pl.mod); mem->hasF = RM[3].hasTw; mem->foe = RM[3];
        double lo = 1e18; for (int k = 0; k < 4; k++) lo = min(lo, mem->err[k]); vector<pair<double, int>> w; for (int k = 0; k < 4; k++) w.push_back({pow(2.0, -(mem->err[k] - lo) / sp.fs) * (k == 0 ? sp.w0 : k == 1 ? sp.w1 : k == 2 ? sp.w2 : sp.w3) + sp.fmin, k});
        stable_sort(w.begin(), w.end(), [](auto& a, auto& b) { return a.first > b.first; }); for (int k = 0; k < min(4, sp.topk); k++) add(O, R[w[k].second], w[k].first, &RM[w[k].second]);
        mem->np = 4; for (int k = 0; k < 4; k++) mem->pred[k] = R[k];
    } else {
    add(O, op.o, sp.w0);
    if (sp.nopp > 1) { Theta t2 = th; t2[HOLD_ATT] *= 0.3; t2[E_SUP] = 0; t2[HOLD_FLOW] *= 0.5; if (sp.nopp >= 4) t2[E_OVER] = 1; Orders o; policy(m, s, q, t2, o); add(O, o, sp.w1); }
    if (sp.nopp == 3) { Mod md; md.noAttackEnemy = true; Orders o; policy(m, s, q, th, o, &md); add(O, o, sp.w2); }
    if (sp.b1 > 0) { if (sp.carryF && mem && mem->hasF) { op.pl.mod = mem->foe; for (int i = 0; i < m.n; i++) op.pl.mod.tw[i] = s.owner[i] == q ? 1 : pow(op.pl.mod.tw[i], 0.8); buildPlan(m, s, q, th, op.pl, op.o); }
        add(M, me.o, 1); improve(c, q, op, M, 0, st.steps + (long long)(sp.b1 * bm), sp, false); add(O, op.o, sp.w3, &op.pl.mod); if (mem) { mem->foe = persistOf(op.pl.mod); mem->hasF = op.pl.mod.hasTw; } }
    }
    if (truth && sp.oracle) { O = OppSet(); add(O, *truth, 1); if (sp.oracle > 1) add(O, op.o, 1); }
    if (sp.carry && mem && mem->has) { PV k; k.pl.mod = mem->mine; for (int i = 0; i < m.n; i++) { if (s.owner[i] == p) k.pl.mod.tw[i] = 1; else k.pl.mod.tw[i] = pow(k.pl.mod.tw[i], 0.8); } buildPlan(m, s, p, th, k.pl, k.o); Mod kp = persistOf(k.pl.mod); k.val = evalPlan(c, p, k.o, O, sp.worst, k.vs, &kp); me.val = evalPlan(c, p, me.o, O, sp.worst, me.vs); if (k.val > me.val) me = k; }
    improve(c, p, me, O, sp.worst, st.steps + (long long)(sp.b2 * bm), sp, sp.ov);
    if (mem) { mem->has = me.pl.mod.hasTw; mem->mine = persistOf(me.pl.mod); }
    if (sp.b3 > 0) {
        OppSet M2; add(M2, me.o, 1); PV op2 = op; improve(c, q, op2, M2, 0, st.steps + (long long)(sp.b3 * bm), sp, false);
        uint64_t h = hashOrders(m, op2.o); bool dup = false; for (auto x : O.h) dup |= x == h;
        if (!dup) { add(O, op2.o, sp.w3); improve(c, p, me, O, sp.worst, st.steps + (long long)(sp.b4 * bm), sp, sp.ov); }
    }
    if (getenv("MODSTAT")) {
        int ph = s.turn < 8 ? 0 : s.turn < 18 ? 1 : 2; auto inc = [&](int k) { STAT[ph * 12 + k]++; }; inc(0); const Mod& M2 = me.pl.mod; uint32_t foeM = ownMask(m, s, q);
        if (M2.allin & foeM) inc(1); if (M2.allin & ~foeM) inc(2); if (M2.force & ~M2.allin & foeM) inc(3); if (M2.force & ~M2.allin & ~foeM) inc(4); if (M2.ban & foeM) inc(5); if (M2.ban & ~foeM) inc(6); if (M2.reinf) inc(7);
        for (int i = 0; i < m.n; i++) { if (me.pl.ov[i] == -1) inc(8); if (me.pl.ov[i] >= 0) inc(s.owner[me.pl.ov[i]] == p ? 9 : 10); } if (M2.hasTw) inc(11); }
    g_lastval = me.val; g_worst = 9; for (size_t j = 0; j < O.o.size(); j++) g_worst = min(g_worst, me.vs[j]);
    out = me.o; if (mem) { mem->seen = true; mem->last = s; mem->myLast = out; }
}
