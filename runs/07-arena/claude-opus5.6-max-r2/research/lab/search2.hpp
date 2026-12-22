// 第二版搜索：在"策略计划"上做首次改进爬山。改动类型：强攻/压上/放弃某目标、增援某据点、单据点指令覆盖（全送某邻居/原地不动）。
#pragma once
#include "search.hpp"
struct S2Param {
    int H = 6, Hopen = 6, openT = 0, nopp = 2, budget = 150; double worst = 0, slack = 0.0;
    bool ov = true, half = false, prune = true, best = false; int minT = 1; double w0 = 1.0; int passes = 4; int bopen = 0; int aggr = 1;
};
struct Plan { Mod mod; signed char ov[MAXN]; signed char hf[MAXN]; Plan() { memset(ov, -2, sizeof ov); memset(hf, 0, sizeof hf); } };
struct PV { Plan pl; Orders o; double vs[6]; double val; };
inline void buildPlan(const GMap& m, const State& s, int p, const Theta& th, const Plan& pl, Orders& o) {
    policy(m, s, p, th, o, &pl.mod);
    bool any = false; for (int i = 0; i < m.n; i++) any |= pl.ov[i] != -2;
    if (!any) return;
    int k = 0; for (int a = 0; a < o.k; a++) if (pl.ov[o.o[a].s] == -2) o.o[k++] = o.o[a];
    o.k = k;
    for (int i = 0; i < m.n; i++) if (pl.ov[i] >= 0 && s.owner[i] == p && s.troops[i] > 0) { int c = pl.hf[i] ? (s.troops[i] + 1) / 2 : s.troops[i]; o.add(i, pl.ov[i], c); }
}
inline uint64_t hashOrders(const GMap& m, const Orders& o) {
    // 与书写顺序无关的指令集哈希
    static uint64_t Z[MAXN][MAXN]; static once_flag f; call_once(f, [] { mt19937_64 r(5); for (auto& a : Z) for (auto& b : a) b = r() | 1; });
    uint64_t h = 0; for (int k = 0; k < o.k; k++) h += Z[o.o[k].s][o.o[k].d] * (uint64_t)o.o[k].n; return h;
}
inline void search2Act(const GMap& m, const State& s, int p, const Theta& th, const EvalW& W, const S2Param& sp, Orders& out, SearchStat& st) {
    int q = 1 - p; st.calls++;
    int H = s.turn < sp.openT ? sp.Hopen : sp.H; H = min(H, TURNS - s.turn);
    long long limit = st.steps + (s.turn < sp.openT && sp.bopen ? sp.bopen : sp.budget);
    vector<Orders> O; vector<uint64_t> OH;
    auto addOpp = [&](const Theta& t, const Mod* md) { Orders o; policy(m, s, q, t, o, md); uint64_t h = hashOrders(m, o); for (auto x : OH) if (x == h) return; O.push_back(o); OH.push_back(h); };
    addOpp(th, nullptr);
    if (sp.nopp > 1) { Theta t2 = th; t2[HOLD_ATT] *= 0.3; t2[E_SUP] = 0; t2[HOLD_FLOW] *= 0.5; addOpp(t2, nullptr); }
    if (sp.nopp > 2) { Mod md; md.noAttackEnemy = true; addOpp(th, &md); }
    if (sp.nopp > 3) { Orders o; O.push_back(o); OH.push_back(0); }
    int J = O.size(); double wj[6]; double ws = 0; for (int j = 0; j < J; j++) { wj[j] = j == 0 ? sp.w0 : 1; ws += wj[j]; } for (int j = 0; j < J; j++) wj[j] /= ws;
    unordered_set<uint64_t> seen;
    PV cur;
    auto combine = [&](const double* v) { double a = 0, mn = 9; for (int j = 0; j < J; j++) { a += wj[j] * v[j]; mn = min(mn, v[j]); } return (1 - sp.worst) * a + sp.worst * mn; };
    buildPlan(m, s, p, th, cur.pl, cur.o); for (int j = 0; j < J; j++) cur.vs[j] = rollout(m, s, p, cur.o, O[j], H, th, th, W, st); cur.val = combine(cur.vs); seen.insert(hashOrders(m, cur.o));
    PV bestPV; bool improved = false;
    auto attempt = [&](const Plan& pl) -> bool {
        if (st.steps >= limit) return false;
        PV c; c.pl = pl; buildPlan(m, s, p, th, c.pl, c.o);
        if (!seen.insert(hashOrders(m, c.o)).second) return false;
        for (int j = 0; j < J; j++) c.vs[j] = cur.vs[j];
        for (int j = 0; j < J; j++) { c.vs[j] = rollout(m, s, p, c.o, O[j], H, th, th, W, st); if (sp.prune && j + 1 < J && combine(c.vs) + sp.slack < cur.val) return false; }
        c.val = combine(c.vs);
        if (c.val > cur.val + 1e-9) { if (sp.best) { if (!improved || c.val > bestPV.val) bestPV = c; improved = true; return false; } cur = c; improved = true; return true; }
        return false;
    };
    uint32_t mine = ownMask(m, s, p), foe = ownMask(m, s, q);
    // 目标按重要性排序：敌方据点优先（价值高、兵力大的先），再是中立
    vector<int> T; for (int t = 0; t < m.n; t++) if (!(mine >> t & 1) && (m.am[t] & mine)) T.push_back(t);
    auto imp = [&](int t) { return (foe >> t & 1 ? 100 : 0) + (t == m.bases[q] ? 1000 : 0) + m.value[t] * 10 - s.troops[t]; };
    stable_sort(T.begin(), T.end(), [&](int a, int b) { return imp(a) > imp(b); });
    vector<int> My; for (int i = 0; i < m.n; i++) if ((mine >> i & 1) && s.troops[i] >= sp.minT) My.push_back(i);
    stable_sort(My.begin(), My.end(), [&](int a, int b) { return s.troops[a] > s.troops[b]; });
    for (int pass = 0; pass < sp.passes && st.steps < limit; pass++) {
        improved = false;
        for (int t : T) {
            uint32_t b = 1u << t;
            { Plan c = cur.pl; c.mod.force |= b; c.mod.allin |= b; c.mod.ban &= ~b; attempt(c); }
            { bool att = false; for (int k = 0; k < cur.o.k; k++) att |= cur.o.o[k].d == t; if (att) { Plan c = cur.pl; c.mod.ban |= b; c.mod.force &= ~b; c.mod.allin &= ~b; attempt(c); } }
            { Plan c = cur.pl; c.mod.force |= b; c.mod.allin &= ~b; c.mod.ban &= ~b; attempt(c); }
        }
        for (int r : My) if (m.am[r] & foe) { Plan c = cur.pl; c.mod.reinf |= 1u << r; attempt(c); }
        for (int r = 0; r < m.n; r++) if ((mine >> r & 1) && s.troops[r] < sp.minT && (m.am[r] & foe)) { Plan c = cur.pl; c.mod.reinf |= 1u << r; attempt(c); }
        if (pass == 0) { Plan c; c.mod.noAttackEnemy = true; attempt(c); }
        if (sp.ov) for (int i : My) {
            { Plan c = cur.pl; c.ov[i] = -1; attempt(c); }
            for (int k = 0; k < m.deg[i]; k++) { Plan c = cur.pl; c.ov[i] = m.adj[i][k]; c.hf[i] = 0; attempt(c); if (sp.half && s.troops[i] >= 4) { c.hf[i] = 1; attempt(c); } }
        }
        if (sp.best && improved) cur = bestPV;
        if (!improved) break;
    }
    out = cur.o;
}
