#include "search3.hpp"
#include "beta.hpp"
#include "alpha.hpp"
// 极端风格的压力测试对手
inline void rushBot(const GMap& m, const State& s, int p, Orders& out, int keep) {
    // 所有兵沿"守军最少"的路直扑对方大本营，只在自家大本营留 keep 个
    out.k = 0; int eb = m.bases[1 - p]; double d[MAXN]; for (int i = 0; i < m.n; i++) d[i] = 1e9; d[eb] = 0;
    for (int it = 0; it < m.n; it++) for (int i = 0; i < m.n; i++) for (int k = 0; k < m.deg[i]; k++) { int j = m.adj[i][k]; double c = 1 + (s.owner[j] != p ? s.troops[j] * 0.5 : 0); d[i] = min(d[i], d[j] + (j == eb ? 1 : c)); }
    for (int i = 0; i < m.n; i++) { if (s.owner[i] != p) continue; int a = s.troops[i] - (i == m.bases[p] ? keep : 0); if (a <= 0) continue; int b = m.adj[i][0]; for (int k = 0; k < m.deg[i]; k++) { int j = m.adj[i][k]; auto c = [&](int x) { return d[x] + (x != eb && s.owner[x] != p ? s.troops[x] * 0.5 : 0); }; if (c(j) < c(b)) b = j; } if (s.owner[b] != p && a <= s.troops[b]) continue; out.add(i, b, a); }
}
struct GameMem { beta::Mem beta; alpha::Mem alpha; S3Mem s3; };
struct Bot {
    enum Kind { POL, SEARCH, TANCHI, NONE, S2, S3, BETA, ALPHA, RUSH, TURTLE, BLOB } kind = POL; S2Param s2; S3Param s3;
    Theta th; EvalW W; SParam sp; string name;
};
static Theta readTheta(const string& path) {
    Theta t; if (path.empty() || path == "def") return t;
    ifstream f(path); if (!f) { fprintf(stderr, "no theta %s\n", path.c_str()); exit(1); }
    string k; double v; while (f >> k >> v) { bool ok = false; for (int i = 0; i < NP; i++) if (k == PNAME[i]) { t[i] = v; ok = true; } if (!ok) fprintf(stderr, "unknown param %s\n", k.c_str()); }
    return t;
}
static EvalW readEval(const string& path) {
    EvalW w; if (path.empty() || path == "def") return w;
    ifstream f(path); if (!f) { fprintf(stderr, "no eval %s\n", path.c_str()); exit(1); }
    if (path.size() > 6 && path.substr(path.size() - 6) == ".evalz") { w.z = make_shared<EvalZ>(); FILE* q = fopen(path.c_str(), "rb"); size_t a = fread(w.z->g, 4, ZP * ZG, q), b = fread(w.z->t, 4, ZP * ZT, q); if (a != ZP * ZG || b != ZP * ZT) { fprintf(stderr, "bad evalz\n"); exit(1); } fclose(q); return w; }
    if (path.size() > 6 && path.substr(path.size() - 6) == ".evaly") { w.y.on = true; for (int b = 0; b < YB; b++) for (int i = 0; i < YF; i++) f >> w.y.w[b][i]; return w; }
    if (path.size() > 6 && path.substr(path.size() - 6) == ".evalx") { w.x.on = true; for (int b = 0; b < XB; b++) for (int i = 0; i < XF; i++) f >> w.x.w[b][i]; return w; }
    for (int b = 0; b < NB; b++) for (int i = 0; i < NF; i++) f >> w.w[b][i];
    return w;
}
// 规格：tanchi | none | pol:theta | search:theta:eval:H=6,opp=1,rounds=1,budget=200,worst=0
static Bot parseBot(const string& spec) {
    Bot b; b.name = spec; vector<string> a; { stringstream ss(spec); string x; while (getline(ss, x, ':')) a.push_back(x); }
    if (a[0] == "tanchi") b.kind = Bot::TANCHI; else if (a[0] == "none") b.kind = Bot::NONE; else if (a[0] == "beta") b.kind = Bot::BETA; else if (a[0] == "rush") { b.kind = Bot::RUSH; b.s3.b1 = a.size() > 1 ? atoi(a[1].c_str()) : 0; } else if (a[0] == "turtle") { b.kind = Bot::TURTLE; b.th = readTheta(a[1]); } else if (a[0] == "blob") { b.kind = Bot::BLOB; b.th = readTheta(a[1]); b.th[E_OVER] = 1; b.th[HOLD_ATT] = 0; b.th[HOLD_BASE] = 0.5; b.th[GAMMA] = 0.9; b.th[DEM_E] = 50; b.th[DEM_N] = 5; } else if (a[0] == "alpha") { b.kind = Bot::ALPHA; b.s3.b1 = a.size() > 1 ? atoi(a[1].c_str()) : 28; }
    else if (a[0] == "pol") { b.kind = Bot::POL; b.th = readTheta(a.size() > 1 ? a[1] : ""); }
    else if (a[0] == "search") {
        b.kind = Bot::SEARCH; b.th = readTheta(a.size() > 1 ? a[1] : ""); b.W = readEval(a.size() > 2 ? a[2] : "");
        if (a.size() > 3) { stringstream ss(a[3]); string kv; while (getline(ss, kv, ',')) { auto e = kv.find('='); string k = kv.substr(0, e); double v = atof(kv.c_str() + e + 1);
            if (k == "H") b.sp.H = v; else if (k == "opp") b.sp.nopp = v; else if (k == "rounds") b.sp.rounds = v; else if (k == "budget") b.sp.budget = v; else if (k == "worst") b.sp.worst = v;
            else if (k == "ban") b.sp.ban = v; else if (k == "allin") b.sp.allin = v; else if (k == "reinf") b.sp.reinf = v; else if (k == "hold") b.sp.hold = v; else { fprintf(stderr, "bad key %s\n", k.c_str()); exit(1); } } }
    } else if (a[0] == "s2") {
        b.kind = Bot::S2; b.th = readTheta(a.size() > 1 ? a[1] : ""); b.W = readEval(a.size() > 2 ? a[2] : ""); S2Param& z = b.s2;
        if (a.size() > 3) { stringstream ss(a[3]); string kv; while (getline(ss, kv, ',')) { auto e = kv.find('='); string k = kv.substr(0, e); double v = atof(kv.c_str() + e + 1);
            if (k == "H") z.H = v; else if (k == "Ho") z.Hopen = v; else if (k == "ot") z.openT = v; else if (k == "opp") z.nopp = v; else if (k == "b") z.budget = v; else if (k == "bo") z.bopen = v; else if (k == "worst") z.worst = v; else if (k == "slack") z.slack = v;
            else if (k == "ov") z.ov = v; else if (k == "half") z.half = v; else if (k == "prune") z.prune = v; else if (k == "best") z.best = v; else if (k == "minT") z.minT = v; else if (k == "w0") z.w0 = v; else if (k == "passes") z.passes = v; else { fprintf(stderr, "bad key %s\n", k.c_str()); exit(1); } } }
    } else if (a[0] == "s3") {
        b.kind = Bot::S3; b.th = readTheta(a.size() > 1 ? a[1] : ""); b.W = readEval(a.size() > 2 ? a[2] : ""); S3Param& z = b.s3;
        if (a.size() > 3) { stringstream ss(a[3]); string kv; while (getline(ss, kv, ',')) { auto e = kv.find('='); string k = kv.substr(0, e); double v = atof(kv.c_str() + e + 1);
            map<string, function<void()>> S{{"H", [&] { z.H = v; }}, {"b1", [&] { z.b1 = v; }}, {"b2", [&] { z.b2 = v; }}, {"b3", [&] { z.b3 = v; }}, {"b4", [&] { z.b4 = v; }}, {"opp", [&] { z.nopp = v; }}, {"best", [&] { z.best = v; }}, {"minOv", [&] { z.minOv = v; }}, {"passes", [&] { z.passes = v; }},
                {"w0", [&] { z.w0 = v; }}, {"w1", [&] { z.w1 = v; }}, {"w2", [&] { z.w2 = v; }}, {"w3", [&] { z.w3 = v; }}, {"worst", [&] { z.worst = v; }}, {"ot", [&] { z.openT = v; }}, {"Ho", [&] { z.Hopen = v; }}, {"ov", [&] { z.ov = v; }}, {"bm", [&] { z.bm = v; }}, {"bT", [&] { z.bT = v; }}, {"ord", [&] { z.ord = v; }}, {"oracle", [&] { z.oracle = v; }}, {"tw", [&] { z.tw = v; }}, {"twR", [&] { z.twR = v; }}, {"twHi", [&] { z.twHi = v; }}, {"twLo", [&] { z.twLo = v; }}, {"carry", [&] { z.carry = v; }}, {"carryF", [&] { z.carryF = v; }}, {"topk", [&] { z.topk = v; }}, {"scale", [&] { b.W.x.scale = v; }}, {"fit", [&] { z.fit = v; }}, {"fd", [&] { z.fd = v; }}, {"fs", [&] { z.fs = v; }}, {"fmin", [&] { z.fmin = v; }}, {"aH", [&] { z.aH = v; }}, {"m1", [&] { b.W.mix1 = v; }}, {"m2", [&] { b.W.mix2 = v; }}, {"m3", [&] { b.W.mix3 = v; }}, {"lam", [&] { b.W.lam = v; }}, {"mg", [&] { b.W.margin = v; }}};
            if (!S.count(k)) { fprintf(stderr, "bad key %s\n", k.c_str()); exit(1); } S[k](); } }
    } else { fprintf(stderr, "bad bot %s\n", spec.c_str()); exit(1); }
    return b;
}
static void act(const GMap& m, const State& s, int p, const Bot& b, Orders& o, SearchStat& st, GameMem& mem, const Orders* truth = nullptr) {
    switch (b.kind) {
        case Bot::POL: policy(m, s, p, b.th, o); break;
        case Bot::SEARCH: searchAct(m, s, p, b.th, b.W, b.sp, o, st); break;
        case Bot::S2: search2Act(m, s, p, b.th, b.W, b.s2, o, st); break;
        case Bot::S3: search3Act(m, s, p, b.th, b.W, b.s3, o, st, truth, &mem.s3); break;
        case Bot::ALPHA: alpha::act(m, s, p, mem.alpha, o, b.s3.b1, max(4, b.s3.b1 / 4)); break;
        case Bot::RUSH: rushBot(m, s, p, o, b.s3.b1); break;
        case Bot::TURTLE: { Mod md; md.noAttackEnemy = s.turn < 70; policy(m, s, p, b.th, o, &md); break; }
        case Bot::BLOB: policy(m, s, p, b.th, o); break;
        case Bot::BETA: beta::act(m, s, p, mem.beta, o); break;
        case Bot::TANCHI: tanchi(m, s, p, o); break;
        default: o.k = 0;
    }
}
static int playGame(const GMap& m, const Bot& a, const Bot& b, SearchStat* st, State* fin = nullptr) {
    State s = initial(m); Orders x, y; GameMem M[2];
    while (s.winner < 0) { bool oa = a.kind == Bot::S3 && a.s3.oracle; if (!oa) act(m, s, 0, a, x, st[0], M[0]); act(m, s, 1, b, y, st[1], M[1], &x); if (oa) act(m, s, 0, a, x, st[0], M[0], &y); step(m, s, x, y); }
    if (fin) *fin = s;
    return s.winner;
}
struct Tally { double w = 0, d = 0, l = 0, kill = 0, lostk = 0; long long steps[2] = {0, 0}, calls[2] = {0, 0}; double score() const { return (w + 0.5 * d) / max(1.0, w + d + l); } };
static int THREADS = 3;
static Tally match(const vector<GMap>& maps, int lo, int cnt, const Bot& a, const Bot& b) {
    atomic<int> next{0}; mutex mu; Tally T; vector<thread> ts;
    for (int t = 0; t < THREADS; t++) ts.emplace_back([&] {
        Tally L; int i;
        while ((i = next++) < cnt * 2) {
            const GMap& m = maps[(lo + i / 2) % maps.size()]; SearchStat st[2]; State f;
            int side = i & 1; int w = side ? playGame(m, b, a, st, &f) : playGame(m, a, b, st, &f);
            if (w == 2) L.d++; else if (w == side) { L.w++; L.kill += f.turn < TURNS || f.owner[m.bases[1 - side]] == side; } else { L.l++; L.lostk += f.turn < TURNS || f.owner[m.bases[side]] == 1 - side; }
            L.steps[0] += st[side].steps; L.calls[0] += st[side].calls; L.steps[1] += st[1 - side].steps; L.calls[1] += st[1 - side].calls;
        }
        lock_guard<mutex> g(mu); T.w += L.w; T.d += L.d; T.l += L.l; T.kill += L.kill; T.lostk += L.lostk; for (int k = 0; k < 2; k++) { T.steps[k] += L.steps[k]; T.calls[k] += L.calls[k]; }
    });
    for (auto& t : ts) t.join();
    return T;
}
int main(int argc, char** argv) {
    string mode = argc > 1 ? argv[1] : "";
    if (getenv("THREADS")) THREADS = atoi(getenv("THREADS"));
    if (mode == "verify") {
        auto maps = loadMaps(argv[2]); ifstream f(argv[3]); int N; f >> N; int bad = 0;
        for (int r = 0; r < N; r++) {
            int k, win; f >> k >> win; const GMap& m = maps[k]; State s[2];
            for (int z = 0; z < 2; z++) { f >> s[z].turn >> s[z].pts[0] >> s[z].pts[1]; for (int i = 0; i < m.n; i++) f >> s[z].owner[i]; for (int i = 0; i < m.n; i++) f >> s[z].troops[i]; s[z].winner = -1; }
            Orders o[2]; for (int z = 0; z < 2; z++) { int c; f >> c; o[z].k = 0; for (int i = 0; i < c; i++) { int a, b, n; f >> a >> b >> n; o[z].add(a, b, n); } }
            State x = s[0]; step(m, x, o[0], o[1]); bool ok = x.winner == win && x.turn == s[1].turn && x.pts[0] == s[1].pts[0] && x.pts[1] == s[1].pts[1];
            for (int i = 0; i < m.n; i++) ok &= x.owner[i] == s[1].owner[i] && x.troops[i] == s[1].troops[i];
            bad += !ok;
        }
        printf("verify: %d transitions, %d mismatches\n", N, bad); return bad != 0;
    }
    if (mode == "match") {  // match maps lo cnt A B [B2 ...]
        auto maps = loadMaps(argv[2]); int lo = atoi(argv[3]), cnt = atoi(argv[4]); Bot a = parseBot(argv[5]);
        for (int k = 6; k < argc; k++) {
            Bot b = parseBot(argv[k]); auto t0 = chrono::steady_clock::now(); Tally T = match(maps, lo, cnt, a, b);
            double sec = chrono::duration<double>(chrono::steady_clock::now() - t0).count(), sc = T.score(), n = T.w + T.d + T.l;
            printf("%-40s vs %-40s  %5.1f%% ±%.1f  W%.0f D%.0f L%.0f kill %.0f/%.0f  steps/turn %.0f %.0f  %.1fs\n", a.name.c_str(), b.name.c_str(), 100 * sc, 100 * sqrt(max(sc * (1 - sc), 1e-9) / n), T.w, T.d, T.l, T.kill, T.lostk,
                   T.calls[0] ? double(T.steps[0]) / T.calls[0] : 0, T.calls[1] ? double(T.steps[1]) / T.calls[1] : 0, sec); fflush(stdout);
        }
        if (ERRN) { printf("  预测误差(5-30回合)："); const char* nm[4] = {"策略", "压上", "不攻", "搜索"}; for (int k = 0; k < 4; k++) printf(" %s %.1f", nm[k], double(ERRS[k]) / ERRN); printf("\n"); }
        if (getenv("MODSTAT")) { const char* nm[12] = {"决策", "压上敌", "压上中立", "强攻敌", "强攻中立", "弃攻敌", "弃攻中立", "增援", "原地不动", "调往己方", "单点改攻", "目标权重"}; for (int ph = 0; ph < 3; ph++) { printf("阶段%d:", ph); for (int k = 0; k < 12; k++) printf(" %s %.2f", nm[k], k ? double(STAT[ph * 12 + k]) / STAT[ph * 12] : double(STAT[ph * 12])); printf("\n"); } }
        return 0;
    }
    if (mode == "serve") {  // CMA-ES 评估服务：serve maps 对手1 对手2 ...；每行输入 lo cnt K 然后 K 行参数
        auto maps = loadMaps(argv[2]); vector<Bot> opp; for (int k = 3; k < argc; k++) opp.push_back(parseBot(argv[k]));
        printf("ready %d\n", NP); fflush(stdout); int lo, cnt, K;
        while (scanf("%d %d %d", &lo, &cnt, &K) == 3) {
            vector<Bot> c(K); for (auto& b : c) for (int i = 0; i < NP; i++) if (scanf("%lf", &b.th[i]) != 1) return 1;
            int J = opp.size(); vector<vector<double>> res(K, vector<double>(J, 0)); atomic<int> next{0}; mutex mu; vector<thread> ts; int tot = K * J * cnt * 2;
            for (int t = 0; t < THREADS; t++) ts.emplace_back([&] {
                vector<vector<double>> L(K, vector<double>(J, 0)); int i; SearchStat st[2];
                while ((i = next++) < tot) { int side = i & 1, mi = (i / 2) % cnt, j = (i / 2 / cnt) % J, k = i / 2 / cnt / J; const GMap& m = maps[(lo + mi) % maps.size()];
                    int w = side ? playGame(m, opp[j], c[k], st) : playGame(m, c[k], opp[j], st); L[k][j] += w == 2 ? 0.5 : w == side; }
                lock_guard<mutex> g(mu); for (int k = 0; k < K; k++) for (int j = 0; j < J; j++) res[k][j] += L[k][j];
            });
            for (auto& t : ts) t.join();
            for (int k = 0; k < K; k++) { for (int j = 0; j < J; j++) printf("%.5f ", res[k][j] / (2 * cnt)); printf("\n"); } fflush(stdout);
        }
        return 0;
    }
    if (mode == "data") {  // data maps lo cnt A B 输出文件：抽样局面特征与终局结果，拟合评估函数用
        auto maps = loadMaps(argv[2]); int lo = atoi(argv[3]), cnt = atoi(argv[4]); Bot a = parseBot(argv[5]), b = parseBot(argv[6]); ofstream out(argv[7]); mutex mu; atomic<int> next{0}; vector<thread> ts;
        for (int t = 0; t < THREADS; t++) ts.emplace_back([&] { int i; SearchStat st[2]; mt19937 rng(t + 99);
            while ((i = next++) < cnt) { const GMap& m = maps[(lo + i) % maps.size()]; State s = initial(m); vector<pair<int, array<double, NF>>> rows; Orders x, y; bool sw = i & 1; GameMem M[2];
                while (s.winner < 0) { act(m, s, 0, sw ? b : a, x, st[0], M[sw]); act(m, s, 1, sw ? a : b, y, st[1], M[!sw]); step(m, s, x, y); if (s.winner < 0 && s.turn >= 2 && rng() % 4 == 0) { array<double, NF> f; feats(m, s, 0, f.data()); rows.push_back({s.turn, f}); } }
                lock_guard<mutex> g(mu); for (auto& r : rows) { out << r.first << ' ' << (s.winner == 2 ? 0.5 : s.winner == 0 ? 1 : 0); for (double v : r.second) out << ' ' << v; out << '\n'; } } });
        for (auto& t : ts) t.join(); return 0;
    }
    if (mode == "leaf") {  // leaf maps lo cnt A B 输出 H：根局面走一步实际指令再推演 H-1 步，记录末端局面特征与真实终局
        auto maps = loadMaps(argv[2]); int lo = atoi(argv[3]), cnt = atoi(argv[4]); Bot a = parseBot(argv[5]), b = parseBot(argv[6]); ofstream out(argv[7]); int H = atoi(argv[8]); mutex mu; atomic<int> next{0}; vector<thread> ts;
        for (int t = 0; t < THREADS; t++) ts.emplace_back([&] { int i; SearchStat st[2]; mt19937 rng(t + 99 + lo);
            while ((i = next++) < cnt) { const GMap& m = maps[(lo + i) % maps.size()]; State s = initial(m); vector<pair<int, array<double, XF>>> rows; Orders x, y; bool sw = i & 1; GameMem M[2];
                while (s.winner < 0) { act(m, s, 0, sw ? b : a, x, st[0], M[sw]); act(m, s, 1, sw ? a : b, y, st[1], M[!sw]);
                    if (rng() % 100 < (s.turn < 30 ? 40u : 12u)) { State z = s; Orders u, v; step(m, z, x, y); int h = 1 + rng() % H; for (int k = 1; k < h && z.winner < 0; k++) { policy(m, z, 0, a.th, u); policy(m, z, 1, a.th, v); step(m, z, u, v); }
                        if (z.winner < 0) { array<double, XF> f; featsX(m, z, 0, f.data()); rows.push_back({z.turn, f}); } }
                    step(m, s, x, y); }
                lock_guard<mutex> g(mu); for (auto& r : rows) { out << r.first << ' ' << (s.winner == 2 ? 0.5 : s.winner == 0 ? 1 : 0); for (double v : r.second) out << ' ' << v; out << '\n'; } } });
        for (auto& t : ts) t.join(); return 0;
    }
    if (mode == "serve3") {  // 搜索内调参：serve3 maps b1 b2 基准theta 基准evalx 对手...；每行候选 = NP 个策略参数 + 8 个评估权重（回合 38 前的各段共用）
        auto maps = loadMaps(argv[2]); Bot base = parseBot(string("s3:") + argv[5] + ":" + argv[6] + ":H=5,opp=1,b1=" + argv[3] + ",b2=" + argv[4]);
        vector<Bot> opp; for (int k = 7; k < argc; k++) opp.push_back(parseBot(argv[k]));
        static const int FI[8] = {0, 1, 2, 3, 4, 5, 7, 14}; printf("ready %d\n", NP); fflush(stdout); int lo, cnt, K;
        while (scanf("%d %d %d", &lo, &cnt, &K) == 3) {
            vector<Bot> c(K, base); for (auto& b : c) { for (int i = 0; i < NP; i++) if (scanf("%lf", &b.th[i]) != 1) return 1; for (int j = 0; j < 8; j++) { double v; if (scanf("%lf", &v) != 1) return 1; for (int z = 0; z < 7; z++) b.W.x.w[z][FI[j]] = v; } }
            int J = opp.size(); vector<double> res(K, 0); atomic<int> next{0}; mutex mu; vector<thread> ts; int tot = K * cnt * 2;
            for (int t = 0; t < THREADS; t++) ts.emplace_back([&] { vector<double> L(K, 0); int i; SearchStat st[2];
                while ((i = next++) < tot) { int side = i & 1, mi = (i / 2) % cnt, k = i / 2 / cnt; const GMap& m = maps[(lo + mi) % maps.size()]; const Bot& o = opp[mi % J];
                    int w = side ? playGame(m, o, c[k], st) : playGame(m, c[k], o, st); L[k] += w == 2 ? 0.5 : w == side; }
                lock_guard<mutex> g(mu); for (int k = 0; k < K; k++) res[k] += L[k]; });
            for (auto& t : ts) t.join(); for (int k = 0; k < K; k++) printf("%.5f\n", res[k] / (2 * cnt)); fflush(stdout);
        }
        return 0;
    }
    if (mode == "dump") {  // dump maps lo cnt 机器人(s3) 输出：抽样局面、策略指令、搜索指令与推演值，供 Python 版逐条核对
        auto maps = loadMaps(argv[2]); int lo = atoi(argv[3]), cnt = atoi(argv[4]); Bot a = parseBot(argv[5]); FILE* f = fopen(argv[6], "w"); mt19937 rng(3); SearchStat st;
        auto po = [&](const Orders& o) { fprintf(f, "["); for (int k = 0; k < o.k; k++) fprintf(f, "%s[%d,%d,%d]", k ? "," : "", o.o[k].s, o.o[k].d, o.o[k].n); fprintf(f, "]"); };
        for (int i = 0; i < cnt; i++) { const GMap& m = maps[lo + i]; State s = initial(m); Orders x, y; GameMem M[2];
            while (s.winner < 0) { act(m, s, 0, a, x, st, M[0]); act(m, s, 1, a, y, st, M[1]);
                if (rng() % 4 == 0) { Orders u, v; policy(m, s, 0, a.th, u); policy(m, s, 1, a.th, v); double r = rollout(m, s, 0, x, y, min(5, TURNS - s.turn), a.th, a.th, a.W, st);
                    fprintf(f, "{\"seed\":%d,\"turn\":%d,\"pts\":[%d,%d],\"owner\":[", m.seed, s.turn, s.pts[0], s.pts[1]); for (int k = 0; k < m.n; k++) fprintf(f, "%s%d", k ? "," : "", s.owner[k]); fprintf(f, "],\"troops\":["); for (int k = 0; k < m.n; k++) fprintf(f, "%s%d", k ? "," : "", s.troops[k]);
                    fprintf(f, "],\"pol0\":"); po(u); fprintf(f, ",\"pol1\":"); po(v); fprintf(f, ",\"s0\":"); po(x); fprintf(f, ",\"s1\":"); po(y); fprintf(f, ",\"val\":%.12f}\n", r); }
                step(m, s, x, y); } }
        fclose(f); return 0;
    }
    if (mode == "seq") {  // seq maps lo cnt A B 输出：完整对局的局面序列与 A 的指令，核对外部 bot 移植
        auto maps = loadMaps(argv[2]); int lo = atoi(argv[3]), cnt = atoi(argv[4]); Bot a = parseBot(argv[5]), b = parseBot(argv[6]); FILE* f = fopen(argv[7], "w"); SearchStat st;
        for (int i = 0; i < cnt; i++) { const GMap& m = maps[lo + i]; State s = initial(m); Orders x, y; GameMem M[2]; int p = i & 1;
            while (s.winner < 0) { act(m, s, p, a, x, st, M[0]); act(m, s, 1 - p, b, y, st, M[1]); fprintf(f, "{\"seed\":%d,\"me\":%d,\"turn\":%d,\"points\":[%d,%d],\"owner\":[", m.seed, p, s.turn, s.pts[0], s.pts[1]); for (int k = 0; k < m.n; k++) fprintf(f, "%s%d", k ? "," : "", s.owner[k]); fprintf(f, "],\"troops\":["); for (int k = 0; k < m.n; k++) fprintf(f, "%s%d", k ? "," : "", s.troops[k]); fprintf(f, "],\"orders\":["); for (int k = 0; k < x.k; k++) fprintf(f, "%s[%d,%d,%d]", k ? "," : "", x.o[k].s, x.o[k].d, x.o[k].n); fprintf(f, "]}\n"); step(m, s, p ? y : x, p ? x : y); } }
        fclose(f); return 0;
    }
    if (mode == "growth") {  // growth maps lo cnt 机器人...：对手不动时的扩张速度（兵力/产能/累计积分）
        auto maps = loadMaps(argv[2]); int lo = atoi(argv[3]), cnt = atoi(argv[4]);
        for (int k = 5; k < argc; k++) { Bot a = parseBot(argv[k]); double T[40] = {}, I[40] = {}, P[40] = {}; atomic<int> next{0}; mutex mu; vector<thread> ts;
            for (int t = 0; t < THREADS; t++) ts.emplace_back([&] { double t1[40] = {}, i1[40] = {}, p1[40] = {}; int i; while ((i = next++) < cnt) { const GMap& m = maps[lo + i]; State s = initial(m); Orders x, y; y.k = 0; GameMem M; SearchStat st; while (s.winner < 0 && s.turn < 20) { act(m, s, 0, a, x, st, M); step(m, s, x, y); int tt = 0; for (int j = 0; j < m.n; j++) if (s.owner[j] == 0) tt += s.troops[j]; t1[s.turn] += tt; p1[s.turn] += s.pts[0]; uint32_t f = flood(m, ownMask(m, s, 0), m.bases[0]); for (; f; f &= f - 1) i1[s.turn] += m.value[__builtin_ctz(f)]; } } lock_guard<mutex> g(mu); for (int j = 0; j < 40; j++) { T[j] += t1[j]; I[j] += i1[j]; P[j] += p1[j]; } });
            for (auto& t : ts) t.join(); printf("%-60s", argv[k]); for (int j : {4, 6, 8, 10, 12, 14}) printf(" t%d %.1f/%.2f/%.1f", j, T[j] / cnt, I[j] / cnt, P[j] / cnt); printf("\n"); }
        return 0;
    }
    if (mode == "openpot") {  // openpot maps lo cnt theta 回合数 采样数 产能权重：爬山搜索持久目标权重，估计开局扩张的潜力
        auto maps = loadMaps(argv[2]); int lo = atoi(argv[3]), cnt = atoi(argv[4]); Theta th = readTheta(argv[5]); int HT = atoi(argv[6]), NS = atoi(argv[7]); double wi = atof(argv[8]); double B[3] = {}, E[3] = {}; atomic<int> next{0}; mutex mu; vector<thread> ts;
        for (int t = 0; t < THREADS; t++) ts.emplace_back([&] { double b[3] = {}, e[3] = {}; int i; while ((i = next++) < cnt) { const GMap& m = maps[lo + i]; mt19937 rng(i); normal_distribution<double> nd; double r[3], best[3];
                auto run = [&](const Mod& md, double* o) { State s = initial(m); Orders x, y; y.k = 0; while (s.turn < HT && s.winner < 0) { policy(m, s, 0, th, x, &md); step(m, s, x, y); } o[0] = o[1] = 0; for (int j = 0; j < m.n; j++) if (s.owner[j] == 0) { o[0] += s.troops[j]; o[1] += m.value[j]; } o[2] = o[0] + wi * o[1]; };
                Mod cur; cur.hasTw = true; run(cur, best); for (int k = 0; k < 3; k++) b[k] += best[k]; for (int z = 0; z < NS; z++) { Mod c = cur; int c2 = 1 + rng() % 3; if (rng() % 4 == 0) c2 = m.n; while (c2--) { int j = rng() % m.n; c.tw[j] = exp(nd(rng) * 1.2) * (rng() % 2 ? c.tw[j] : 1); } run(c, r); if (r[2] > best[2]) { memcpy(best, r, sizeof r); cur = c; } } for (int k = 0; k < 3; k++) e[k] += best[k]; }
            lock_guard<mutex> g(mu); for (int k = 0; k < 3; k++) { B[k] += b[k]; E[k] += e[k]; } });
        for (auto& t : ts) t.join(); printf("H=%d samples=%d wi=%.0f: policy T %.1f I %.2f | searched T %.1f I %.2f  score %.1f -> %.1f\n", HT, NS, wi, B[0] / cnt, B[1] / cnt, E[0] / cnt, E[1] / cnt, B[2] / cnt, E[2] / cnt); return 0;
    }
    if (mode == "replay") {  // replay maps idx side A B 起 止：打印一局，A 执 side 方
        auto maps = loadMaps(argv[2]); const GMap& m = maps[atoi(argv[3])]; int p = atoi(argv[4]); Bot a = parseBot(argv[5]), b = parseBot(argv[6]); int t0 = atoi(argv[7]), t1 = atoi(argv[8]); State s = initial(m); Orders x, y; GameMem M[2]; SearchStat st;
        printf("bases A=%d B=%d\n", m.bases[p], m.bases[1 - p]); for (int i = 0; i < m.n; i++) { printf("%d(v%d):", i, m.value[i]); for (int k = 0; k < m.deg[i]; k++) printf(" %d", m.adj[i][k]); printf(i % 5 == 4 ? "\n" : " | "); } printf("\n");
        while (s.winner < 0) { act(m, s, p, a, x, st, M[0]); double v = g_lastval, w = g_worst; act(m, s, 1 - p, b, y, st, M[1]);
            if (s.turn >= t0 && s.turn <= t1) { int T[2] = {}, I[2] = {}; for (int i = 0; i < m.n; i++) if (s.owner[i] >= 0) { T[s.owner[i]] += s.troops[i]; I[s.owner[i]] += m.value[i]; } printf("t%d A %d/%d B %d/%d val %.2f worst %.2f\n  A:", s.turn, T[p], I[p], T[1 - p], I[1 - p], v, w); for (int i = 0; i < m.n; i++) if (s.owner[i] == p) printf(" %d=%d", i, s.troops[i]); printf("\n  B:"); for (int i = 0; i < m.n; i++) if (s.owner[i] == 1 - p) printf(" %d=%d", i, s.troops[i]); printf("\n  N:"); for (int i = 0; i < m.n; i++) if (s.owner[i] < 0) printf(" %d=%d", i, s.troops[i]); printf("\n  A> "); for (int k = 0; k < x.k; k++) printf("%d>%d:%d ", x.o[k].s, x.o[k].d, x.o[k].n); printf("\n  B> "); for (int k = 0; k < y.k; k++) printf("%d>%d:%d ", y.o[k].s, y.o[k].d, y.o[k].n); printf("\n"); }
            step(m, s, p ? y : x, p ? x : y); }
        printf("winner %s turn %d\n", s.winner == p ? "A" : s.winner == 2 ? "draw" : "B", s.turn); return 0;
    }
    if (mode == "nat") {  // nat maps lo cnt A B 输出 随机扰动%：自然局面（每回合结算后）特征与终局
        auto maps = loadMaps(argv[2]); int lo = atoi(argv[3]), cnt = atoi(argv[4]); Bot a = parseBot(argv[5]), b = parseBot(argv[6]); ofstream out(argv[7]); int eps = atoi(argv[8]); mutex mu; atomic<int> next{0}; vector<thread> ts;
        for (int t = 0; t < THREADS; t++) ts.emplace_back([&] { int i; SearchStat st[2]; mt19937 rng(t + 99 + lo);
            while ((i = next++) < cnt) { const GMap& m = maps[(lo + i / 2) % maps.size()]; State s = initial(m); vector<pair<int, array<double, YF>>> rows; Orders x, y; bool sw = i & 1; GameMem M[2]; int until = rng() % 14;
                while (s.winner < 0) { act(m, s, 0, sw ? b : a, x, st[0], M[sw]); act(m, s, 1, sw ? a : b, y, st[1], M[!sw]);
                    if (s.turn < until && (int)(rng() % 100) < eps) { Theta t2; for (double& v : t2.v) v *= 0.5 + (rng() % 1000) / 1000.0; t2[LITE] = 1; if (rng() & 1) policy(m, s, 0, t2, x); else policy(m, s, 1, t2, y); }
                    step(m, s, x, y); if (s.winner < 0 && s.turn >= until && rng() % 100 < (s.turn < 25 ? 60u : 15u)) { array<double, YF> f; featsY(m, s, 0, f.data()); rows.push_back({s.turn, f}); } }
                lock_guard<mutex> g(mu); for (auto& r : rows) { out << r.first << ' ' << (s.winner == 2 ? 0.5 : s.winner == 0 ? 1 : 0); for (double v : r.second) out << ' ' << v; out << '\n'; } } });
        for (auto& t : ts) t.join(); return 0;
    }
    if (mode == "raw") {  // raw maps lo cnt A B 输出 随机扰动% 秒数上限：原始局面（int16）与终局，供查表评估训练
        auto maps = loadMaps(argv[2]); int lo = atoi(argv[3]), cnt = atoi(argv[4]); Bot a = parseBot(argv[5]), b = parseBot(argv[6]); FILE* out = fopen(argv[7], "wb"); int eps = atoi(argv[8]); double lim = atof(argv[9]); mutex mu; atomic<int> next{0}; vector<thread> ts; auto t0 = chrono::steady_clock::now(); atomic<long long> rowsN{0};
        for (int t = 0; t < THREADS; t++) ts.emplace_back([&] { int i; SearchStat st[2]; mt19937 rng(t * 7 + 99 + lo);
            while ((i = next++) < cnt && chrono::duration<double>(chrono::steady_clock::now() - t0).count() < lim) { int mi = (lo + i / 2) % maps.size(); const GMap& m = maps[mi]; State s = initial(m); vector<array<int16_t, 66>> rows; Orders x, y; bool sw = i & 1; GameMem M[2]; int until = rng() % 14;
                while (s.winner < 0) { act(m, s, 0, sw ? b : a, x, st[0], M[sw]); act(m, s, 1, sw ? a : b, y, st[1], M[!sw]);
                    if (s.turn < until && (int)(rng() % 100) < eps) { Theta t2; for (double& v : t2.v) v *= 0.5 + (rng() % 1000) / 1000.0; t2[LITE] = 1; if (rng() & 1) policy(m, s, 0, t2, x); else policy(m, s, 1, t2, y); }
                    step(m, s, x, y); if (s.winner < 0 && s.turn >= until && rng() % 100 < (s.turn < 25 ? 70u : 12u)) { array<int16_t, 66> r{}; r[0] = m.seed - maps[0].seed; r[1] = s.turn; r[2] = s.pts[0]; r[3] = s.pts[1]; r[5] = i; for (int j = 0; j < 30; j++) { r[6 + j] = j < m.n ? s.owner[j] : -9; r[36 + j] = j < m.n ? s.troops[j] : 0; } rows.push_back(r); } }
                for (auto& r : rows) r[4] = s.winner; lock_guard<mutex> g(mu); for (auto& r : rows) fwrite(r.data(), 2, 66, out); rowsN += rows.size(); } });
        for (auto& t : ts) t.join(); fclose(out); printf("rows %lld games %d\n", (long long)rowsN, min((int)next, cnt)); return 0;
    }
    if (mode == "cells") {  // cells maps 输出 raw...：把原始局面转成查表下标与全局项
        auto maps = loadMaps(argv[2]); FILE* out = fopen(argv[3], "wb"); long long N = 0; int mx = 0;
        for (int k = 4; k < argc; k++) { FILE* f = fopen(argv[k], "rb"); int16_t r[66]; while (fread(r, 2, 66, f) == 66) { const GMap& m = maps[r[0]]; State s; s.turn = r[1]; s.pts[0] = r[2]; s.pts[1] = r[3]; s.winner = -1; for (int i = 0; i < m.n; i++) { s.owner[i] = r[6 + i]; s.troops[i] = r[36 + i]; }
                int idx[ZL + 32] = {}; float g[ZG]; int c = cellsZ(m, s, idx, g); mx = max(mx, c); int32_t h[3] = {zphase(s.turn), r[4], (k - 4) * 1000000 + r[5]}; fwrite(h, 4, 3, out); fwrite(g, 4, ZG, out); fwrite(idx, 4, ZL, out); N++; } fclose(f); }
        fclose(out); printf("positions %lld maxcells %d ZT %d\n", N, mx, ZT); return 0;
    }
    if (mode == "ycells") {  // ycells maps 输出 raw...：原始局面转成 evaly 特征（float32）
        auto maps = loadMaps(argv[2]); FILE* out = fopen(argv[3], "wb"); long long N = 0;
        for (int k = 4; k < argc; k++) { FILE* f = fopen(argv[k], "rb"); int16_t r[66]; while (fread(r, 2, 66, f) == 66) { const GMap& m = maps[r[0]]; State s; s.turn = r[1]; s.pts[0] = r[2]; s.pts[1] = r[3]; s.winner = -1; for (int i = 0; i < m.n; i++) { s.owner[i] = r[6 + i]; s.troops[i] = r[36 + i]; }
                double g[YF]; featsY(m, s, 0, g); float h[3 + YF]; h[0] = s.turn; h[1] = r[4] == 0 ? 1 : r[4] == 1 ? 0 : 0.5; h[2] = (k - 4) * 1000000 + r[5]; for (int i = 0; i < YF; i++) h[3 + i] = g[i]; fwrite(h, 4, 3 + YF, out); N++; } fclose(f); }
        fclose(out); printf("positions %lld\n", N); return 0;
    }
    if (mode == "serve4") {  // 搜索内调参：serve4 maps 基准机器人(s3,evaly) 对手...；每行候选 = NP 个策略参数 + YF 个评估乘子
        auto maps = loadMaps(argv[2]); Bot base = parseBot(argv[3]); vector<Bot> opp; for (int k = 4; k < argc; k++) opp.push_back(parseBot(argv[k]));
        printf("ready %d\n", NP); fflush(stdout); int lo, cnt, K;
        while (scanf("%d %d %d", &lo, &cnt, &K) == 3) {
            vector<Bot> c(K, base); for (auto& b : c) { for (int i = 0; i < NP; i++) if (scanf("%lf", &b.th[i]) != 1) return 1; for (int j = 0; j < YF; j++) { double v; if (scanf("%lf", &v) != 1) return 1; for (int z = 0; z < YB; z++) b.W.y.w[z][j] *= v; } }
            int J = opp.size(); vector<vector<double>> res(K, vector<double>(J, 0)); atomic<int> next{0}; mutex mu; vector<thread> ts; int tot = K * cnt * 2;
            for (int t = 0; t < THREADS; t++) ts.emplace_back([&] { vector<vector<double>> L(K, vector<double>(J, 0)); int i; SearchStat st[2];
                while ((i = next++) < tot) { int side = i & 1, mi = (i / 2) % cnt, k = i / 2 / cnt; const GMap& m = maps[(lo + mi) % maps.size()]; const Bot& o = opp[mi % J];
                    int w = side ? playGame(m, o, c[k], st) : playGame(m, c[k], o, st); L[k][mi % J] += w == 2 ? 0.5 : w == side; }
                lock_guard<mutex> g(mu); for (int k = 0; k < K; k++) for (int j = 0; j < J; j++) res[k][j] += L[k][j]; });
            for (auto& t : ts) t.join(); for (int k = 0; k < K; k++) { for (int j = 0; j < J; j++) printf("%.5f ", res[k][j] / (2.0 * cnt / J)); printf("\n"); } fflush(stdout);
        }
        return 0;
    }
    if (mode == "alphachk") {  // alphachk maps lo cnt 输出：核对 alpha 的策略与推演值
        auto maps = loadMaps(argv[2]); int lo = atoi(argv[3]), cnt = atoi(argv[4]); FILE* f = fopen(argv[5], "w"); Bot a = parseBot("alpha:20"), b = parseBot("beta"); SearchStat st; double one[MAXN]; for (double& x : one) x = 1;
        auto po = [&](const Orders& o) { fprintf(f, "["); for (int k = 0; k < o.k; k++) fprintf(f, "%s[%d,%d,%d]", k ? "," : "", o.o[k].s, o.o[k].d, o.o[k].n); fprintf(f, "]"); };
        for (int i = 0; i < cnt; i++) { const GMap& m = maps[lo + i]; State s = initial(m); Orders x, y; GameMem M[2]; while (s.winner < 0) { act(m, s, 0, a, x, st, M[0]); act(m, s, 1, b, y, st, M[1]); int k = s.turn % 5; Orders u, v; alpha::plan(m, s, 0, one, alpha::MODELS[k], u); alpha::plan(m, s, 1, one, alpha::MODELS[k], v); double r = alpha::roll(m, s, 0, u, v, alpha::MODELS[k], one, alpha::DEF);
                fprintf(f, "{\"seed\":%d,\"turn\":%d,\"k\":%d,\"pts\":[%d,%d],\"val\":%.9f,\"owner\":[", m.seed, s.turn, k, s.pts[0], s.pts[1], r); for (int j = 0; j < m.n; j++) fprintf(f, "%s%d", j ? "," : "", s.owner[j]); fprintf(f, "],\"troops\":["); for (int j = 0; j < m.n; j++) fprintf(f, "%s%d", j ? "," : "", s.troops[j]); fprintf(f, "],\"u\":"); po(u); fprintf(f, ",\"v\":"); po(v); fprintf(f, "}\n"); step(m, s, x, y); } }
        fclose(f); return 0;
    }
    if (mode == "games") {  // games maps lo cnt A B：逐局输出 种子 A执方 结果(1胜0.5平0负) 终局回合 第8/12/16回合兵力差与产能差
        auto maps = loadMaps(argv[2]); int lo = atoi(argv[3]), cnt = atoi(argv[4]); Bot a = parseBot(argv[5]), b = parseBot(argv[6]); atomic<int> next{0}; mutex mu; vector<thread> ts;
        for (int t = 0; t < THREADS; t++) ts.emplace_back([&] { int i; SearchStat st[2]; while ((i = next++) < cnt * 2) { const GMap& m = maps[(lo + i / 2) % maps.size()]; int p = i & 1; State s = initial(m); Orders x, y; GameMem M[2]; string mid;
                while (s.winner < 0) { act(m, s, p, a, x, st[0], M[0]); act(m, s, 1 - p, b, y, st[1], M[1]); step(m, s, p ? y : x, p ? x : y); if (s.turn == 8 || s.turn == 12 || s.turn == 16) { int T[2] = {}, I[2] = {}; for (int j = 0; j < m.n; j++) if (s.owner[j] >= 0) { T[s.owner[j]] += s.troops[j]; I[s.owner[j]] += m.value[j]; } mid += " " + to_string(T[p] - T[1 - p]) + " " + to_string(I[p] - I[1 - p]); } }
                lock_guard<mutex> g(mu); printf("%d %d %g %d%s\n", m.seed, p, s.winner == 2 ? 0.5 : s.winner == p ? 1.0 : 0.0, s.turn, mid.c_str()); } });
        for (auto& t : ts) t.join(); return 0;
    }
    if (mode == "names") { for (int i = 0; i < NP; i++) printf("%s %g\n", PNAME[i], PDEF[i]); return 0; }
    fprintf(stderr, "modes: verify match serve data names\n"); return 1;
}
