#include "sa.h"
int main(int argc, char** argv) {
    // file iters T0 T1 ptail mode prem pchain reps
    auto v = load(argv[1]); long iters = atol(argv[2]);
    Params P; P.T0 = atof(argv[3]); P.T1 = atof(argv[4]); P.ptail = atof(argv[5]); P.mode = atoi(argv[6]); P.prem = atof(argv[7]); P.pchain = atof(argv[8]);
    int reps = atoi(argv[9]);
    double sum = 0; int bad = 0; 
    vector<int> out(v.size() * reps);
    #pragma omp parallel for schedule(dynamic)
    for (int x = 0; x < (int)v.size() * reps; x++) {
        const Inst& in = v[x / reps]; Rng g(x + 1); auto cur = make_unique<Sol>(), best = make_unique<Sol>(); cur->init(in);
        int pr = saRun(in, iters, P, g, *cur, *best);
        if (evaluate(in, best->routes()) != pr) { 
            #pragma omp critical
            { bad++; fprintf(stderr, "mismatch seed %d: %d vs %d\n", in.seed, pr, evaluate(in, best->routes())); }
        }
        out[x] = pr;
    }
    for (int x : out) sum += x;
    printf("%s it=%ld T0=%g T1=%g tail=%g mode=%d prem=%g chain=%g mean=%.2f bad=%d\n", argv[1], iters, P.T0, P.T1, P.ptail, P.mode, P.prem, P.pchain, sum / out.size(), bad);
    if (argc > 10) { FILE* f = fopen(argv[10], "w"); for (size_t i = 0; i < v.size(); i++) { int b = 0; for (int r = 0; r < reps; r++) b = max(b, out[i * reps + r]); fprintf(f, "%d %d\n", v[i].seed, b); } fclose(f); }
}
