#include "beam2.h"
int main(int argc, char** argv) { // file from to lagIters ; configs from stdin: B maxRc topM soft softPow perTuple scale
    auto v = load(argv[1]); int A = atoi(argv[2]), N = min<int>(v.size(), atoi(argv[3])); int li = atoi(argv[4]);
    struct C { BeamP p; double sc; }; vector<C> cf; C c; while (cin >> c.p.B >> c.p.maxRc >> c.p.topM >> c.p.soft >> c.p.softPow >> c.p.perTuple >> c.sc) cf.push_back(c);
    vector<double> sum(cf.size(), 0); vector<long> ex(cf.size(), 0), chn(cf.size(), 0);
    #pragma omp parallel for schedule(dynamic)
    for (int x = A; x < N; x++) {
        const Inst& in = v[x]; auto L = lagrange(in, 9500 * (in.S == 6 ? 1 : 0.65), li);
        for (size_t i = 0; i < cf.size(); i++) { vector<double> lam = L.lam; for (double& l : lam) l *= cf[i].sc; vector<unique_ptr<Dp>> dp; for (int s = 0; s < in.S; s++) { dp.push_back(make_unique<Dp>()); dp[s]->prep(in, s); dp[s]->solve(lam); }
            Beam2 b; Routes R; int val = b.run(in, lam, dp, cf[i].p, R); int chk = evaluate(in, R); if (chk != val) printf("BAD %d %d\n", chk, val);
            #pragma omp critical
            { sum[i] += chk; ex[i] += b.expanded; chn[i] += b.children; } }
    }
    for (size_t i = 0; i < cf.size(); i++) printf("B=%d rc=%g M=%d soft=%g^%g tup=%d sc=%g mean=%.1f exp=%ld ch=%ld\n", cf[i].p.B, cf[i].p.maxRc, cf[i].p.topM, cf[i].p.soft, cf[i].p.softPow, cf[i].p.perTuple, cf[i].sc, sum[i] / (N - A), ex[i] / (N - A), chn[i] / (N - A));
}
