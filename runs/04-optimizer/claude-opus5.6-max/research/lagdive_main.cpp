#include "lagdive.h"
int main(int argc, char** argv) { // file from to ; stdin configs: warm total alpha thr st0 up dn every
    auto v = load(argv[1]); int A = atoi(argv[2]), N = min<int>(v.size(), atoi(argv[3])); vector<LdP> cf; LdP p; while (cin >> p.warm >> p.total >> p.alpha >> p.thr >> p.st0 >> p.up >> p.dn >> p.every) cf.push_back(p);
    vector<double> sum(cf.size(), 0);
    #pragma omp parallel for schedule(dynamic) collapse(2)
    for (int x = A; x < N; x++) for (size_t i = 0; i < cf.size(); i++) { LagDive d; d.prep(v[x]); Rng g(x); Routes R; int val = d.run(v[x], cf[i], g, R); if (evaluate(v[x], R) != val) printf("BAD\n");
        #pragma omp critical
        sum[i] += val; }
    for (size_t i = 0; i < cf.size(); i++) printf("warm=%d total=%d alpha=%g thr=%g st0=%g up=%g dn=%g every=%d mean=%.1f\n", cf[i].warm, cf[i].total, cf[i].alpha, cf[i].thr, cf[i].st0, cf[i].up, cf[i].dn, cf[i].every, sum[i] / (N - A));
}
