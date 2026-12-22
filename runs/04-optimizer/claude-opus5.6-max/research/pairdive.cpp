// Dive on (ship, order) assignments read from the LP solution instead of whole routes.
#include "cg_count.h"
static Inst restrictInst(const Inst& in, const vector<vector<char>>& allow, const vector<vector<char>>& must) {
    // forbid through load deadline: an order not allowed for ship s gets a hugely negative gain on s
    Inst J = in; for (int s = 0; s < in.S; s++) for (int k = 0; k < in.n; k++) { if (!allow[s][k]) for (int i = 0; i <= in.END; i++) J.G[s][i][k] = -100000; }
    return J;
}
struct PEsp { // exact elementary pricing on an allowed set with per ship order values
    static double solve(Espprc& e, const Inst& in, int s, const vector<double>& lam, const vector<char>& allow, vector<int>& r) {
        vector<int> keep; swap(keep, e.comp); for (int k : keep) if (allow[k]) e.comp.push_back(k);
        // reach sets must match the restricted order list
        static thread_local vector<vector<BS>> save; BS mask; for (int k : e.comp) mask[k] = 1; save = e.reach; for (auto& a : e.reach) for (auto& b : a) b &= mask;
        g_dp++; double z = e.solve(lam, r); e.reach = save; swap(keep, e.comp); return z;
    }
};
int main(int argc, char** argv) { // file from to thr minFix
    auto v = load(argv[1]); int A = atoi(argv[2]), N = min<int>(v.size(), atoi(argv[3])); double thr = atof(argv[4]); int maxCg = atoi(argv[5]); g_heur = argc > 6 && atoi(argv[6]);
    double sub = 0, sval = 0, slev = 0;
    #pragma omp parallel for schedule(dynamic)
    for (int x = A; x < N; x++) {
        const Inst& in = v[x]; Rng g(x + 7); Master R; R.init(in, g); auto L = lagrange(in, 9500 * (in.S == 6 ? 1 : 0.65), 200); auto C = colgen(in, R, L.lam, L.ub, 20);
        vector<unique_ptr<Espprc>> ep; for (int s = 0; s < in.S; s++) { ep.push_back(make_unique<Espprc>()); ep[s]->prep(in, s); ep[s]->heur = argc > 6 && atoi(argv[6]); }
        vector<vector<char>> allow(in.S, vector<char>(in.n, 0)); for (int s = 0; s < in.S; s++) for (int k = 0; k < in.n; k++) allow[s][k] = in.mass[k] <= in.cap[s];
        vector<char> fixed(in.n, 0); Master M; M.init(in, g); for (auto& c : R.cols) M.add(in, c.s, c.r); int lev = 0; double val = 0; Routes best;
        vector<double> lam;
        while (true) {
            lev++;
            for (int it = 0; it < maxCg; it++) {
                M.solve(); lam.assign(M.y.begin(), M.y.begin() + in.n); for (auto& q : lam) q = max(0.0, q); bool any = false;
                for (int s = 0; s < in.S; s++) { vector<int> r; PEsp::solve(*ep[s], in, s, lam, allow[s], r); vector<pair<double, vector<int>>> h; vector<int> kc; swap(kc, ep[s]->comp); for (int k : kc) if (allow[s][k]) ep[s]->comp.push_back(k); harvest(*ep[s], h, 8); swap(kc, ep[s]->comp);
                    for (auto& q : h) if (q.first > M.y[in.n + s] + 0.5 && M.add(in, s, q.second)) any = true; }
                if (!any) break;
            }
            M.solve();
            vector<vector<double>> y(in.S, vector<double>(in.n, 0)); bool frac = false; Routes rt(in.S); double z = 0;
            for (int i = 0; i < M.m; i++) if (M.basis[i] >= 0 && M.xb[i] > 1e-4) { auto& c = M.cols[M.basis[i]]; if (M.xb[i] < 0.99) frac = true; z += c.v * M.xb[i]; if (M.xb[i] > 0.5) rt[c.s] = c.r; for (int k : c.r) y[c.s][k] += M.xb[i]; }
            if (!frac) { val = evaluate(in, rt); best = rt; break; }
            int cnt = 0; double by = -1; int bs = -1, bk = -1;
            vector<pair<int,int>> fx; for (int s = 0; s < in.S; s++) for (int k = 0; k < in.n; k++) if (!fixed[k] && y[s][k] > 1e-6) { if (y[s][k] >= thr) fx.push_back({s, k}); if (y[s][k] > by) { by = y[s][k]; bs = s; bk = k; } }
            if (fx.empty() && bs >= 0) fx.push_back({bs, bk});
            if (bs < 0) { // every order has an owner, yet routes stay fractional: take each ship's best column
                for (int s = 0; s < in.S; s++) { double b = 0; rt[s].clear(); for (auto& c : M.cols) if (c.s == s && c.v > b) { bool ok = true; for (int k : c.r) if (!allow[s][k]) ok = false; if (ok) { b = c.v; rt[s] = c.r; } } }
                val = evaluate(in, rt); best = rt; break; }
            for (auto [s, k] : fx) { if (fixed[k]) continue; fixed[k] = 1; cnt++; for (int q = 0; q < in.S; q++) if (q != s) allow[q][k] = 0; }
            Master M2; M2.init(in, g); for (auto& c : M.cols) { bool ok = true; for (int k : c.r) if (!allow[c.s][k]) { ok = false; break; } if (ok) M2.add(in, c.s, c.r); else { vector<int> r; for (int k : c.r) if (allow[c.s][k]) r.push_back(k); M2.add(in, c.s, r); } }
            M = M2;
        }
        #pragma omp critical
        { printf("%d lp=%.0f dive=%.0f levels=%d\n", in.seed, C.lp, val, lev); fflush(stdout); sub += C.lp; sval += val; slev += lev; }
    }
    int K = N - A; printf("thr=%g ub=%.1f dive=%.1f gap=%.2f%% levels=%.1f dp=%.0f piv=%.0f\n", thr, sub / K, sval / K, 100 * (1 - sval / sub), slev / K, double(g_dp) / K, double(g_piv) / K);
}
