// lab.cpp - model laboratory for the text engine. Estimates the coded size of files under a configurable
// context-mixing model; nothing here ships, it only decides what codec/codec.py does.
//   g++ -O3 -march=native -ffast-math -o lab lab.cpp -lpthread
//   ./lab [-v] [-m 0,1,2,...] [name=value ...] file...
#include <algorithm>
#include <array>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <mutex>
#include <string>
#include <thread>
#include <unordered_map>
#include <vector>
using namespace std;
typedef uint8_t U8; typedef uint16_t U16; typedef uint32_t U32; typedef uint64_t U64;

static map<string, double> PR;
static double par(const char* n, double d) { auto it = PR.find(n); return it == PR.end() ? d : it->second; }
static vector<int> MODELS;
static bool verbose = false;

static inline U64 hs(U64 a, U64 b) { a = (a ^ (b + 0x9E3779B97F4A7C15ull + (a << 6) + (a >> 2))) * 0xD6E8FEB86659FD93ull; return a ^ (a >> 32); }
static inline double squash(double x) { return 1.0 / (1.0 + exp(-x)); }
static inline double stretch(double p) { return log(p / (1 - p)); }

// ---------- decomposition tree ----------
struct Tree {
  vector<array<int, 2>> ch;            // children: >=0 internal node, <0 leaf ~sym
  vector<vector<pair<int, int>>> path; // per symbol: (node, bit)
  int root = 0;
  void finish(int nsym) {
    // renumber breadth first so that busy nodes get the small ids
    vector<int> order{root}, id(ch.size(), -1);
    for (size_t i = 0; i < order.size(); i++) { id[order[i]] = (int)i; for (int b = 0; b < 2; b++) if (ch[order[i]][b] >= 0) order.push_back(ch[order[i]][b]); }
    vector<array<int, 2>> nc(order.size());
    for (size_t i = 0; i < order.size(); i++) for (int b = 0; b < 2; b++) { int c = ch[order[i]][b]; nc[i][b] = c >= 0 ? id[c] : c; }
    ch = nc; root = 0; path.assign(nsym, {});
    vector<pair<int, int>> cur; walk(0, cur);
  }
  void walk(int n, vector<pair<int, int>>& cur) {
    for (int b = 0; b < 2; b++) { cur.push_back({n, b}); int c = ch[n][b]; if (c < 0) path[~c] = cur; else walk(c, cur); cur.pop_back(); }
  }
};
static int huff(Tree& t, vector<pair<double, int>> items) { // items: (weight, ref) ref<0 leaf
  if (items.empty()) return -1;
  while (items.size() > 1) {
    sort(items.begin(), items.end(), [](const pair<double, int>& a, const pair<double, int>& b) { return a.first != b.first ? a.first > b.first : a.second < b.second; });
    auto a = items.back(); items.pop_back(); auto b = items.back(); items.pop_back();
    t.ch.push_back({b.second, a.second}); items.push_back({a.first + b.first, (int)t.ch.size() - 1});
  }
  return items[0].second;
}
static int balanced(Tree& t, const vector<int>& syms, const vector<double>& w, int lo, int hi) {
  if (hi - lo == 1) return ~syms[lo];
  double tot = 0; for (int i = lo; i < hi; i++) tot += w[syms[i]];
  double acc = 0, best = 1e300; int cut = lo + 1;
  for (int i = lo; i < hi - 1; i++) { acc += w[syms[i]]; double d = fabs(tot - 2 * acc); if (d < best) { best = d; cut = i + 1; } }
  int a = balanced(t, syms, w, lo, cut), b = balanced(t, syms, w, cut, hi);
  t.ch.push_back({a, b}); return (int)t.ch.size() - 1;
}
static int cls(U32 c) {
  if (c >= 'a' && c <= 'z') return strchr("aeiou", (int)c) ? 0 : 1;
  if (c == ' ' || c == '\n') return 2;
  if (c >= '0' && c <= '9') return 3;
  if (c >= 'A' && c <= 'Z') return 4;
  if (c < 32 || c == 127) return 6;
  if (c < 128) return 5;
  if (c >= 0x3000 && c < 0x3100) return 8;
  if (c >= 0xff00) return 8;
  return 7;
}

// ---------- counters: (n0,n1) automaton ----------
struct Auto { vector<U16> nx[2]; vector<U8> a0, a1; vector<double> init; };
static Auto makeAuto(int lim, double dt, double dk, double alpha) {
  // reachable (n0, n1, last) states only; the cap on the total depends on the smaller count
  Auto A; int lastm = (int)par("lastm", 8); map<array<int, 3>, int> id; vector<array<int, 3>> st; int L[4] = {(int)par("lim0", lim), (int)par("lim1", lim), (int)par("lim2", lim), (int)par("lim3", lim)}; if (lim < 0) L[0] = L[1] = L[2] = L[3] = -lim;
  auto norm = [&](int a, int b, int l) { return array<int, 3>{a, b, (a && b && a + b <= lastm) ? l : 2}; };
  auto get = [&](array<int, 3> k) { auto it = id.find(k); if (it != id.end()) return it->second; int v = (int)st.size(); id[k] = v; st.push_back(k); return v; };
  get({0, 0, 2});
  for (size_t i = 0; i < st.size(); i++) { auto s = st[i];
    for (int y = 0; y < 2; y++) { int n[2] = {s[0], s[1]}; n[y]++; if (n[1 - y] > dt) n[1 - y] = (int)(dt + (n[1 - y] - dt) * dk);
      int m = min(n[0], n[1]), M = max(n[0], n[1]), cap = L[min(m, 3)]; if (M + m > cap) { if (n[y] == M && m < M) n[y]--; else { n[0] = n[0] - (n[0] > 1); n[1] = n[1] - (n[1] > 1); } }
      A.nx[y].push_back((U16)get(norm(n[0], n[1], y))); }
    A.a0.push_back((U8)min(255, s[0])); A.a1.push_back((U8)min(255, s[1])); double a1 = s[1] + alpha, a0 = s[0] + alpha; if (s[2] != 2) (s[2] ? a1 : a0) += par("lastw", 0.3); A.init.push_back(log(a1 / a0)); }
  return A;
}

// ---------- numeric field expert ----------
// Remembers, per tag (last word on the line + punctuation since), the previous number; models the difference with an
// octave histogram plus exact spikes and turns it into character probabilities for the next number at the same place.
static double lazy = 0, gate = 0, gthr = 3, grate = 0.1;
struct Hist {
  vector<int> ds, pds; vector<double> dc, cs; double oct[2][42]; double n = 0; bool dirty = true; double score = 1; int nadd = 0, lastp = -100;
  double cu[2][43]; double um[2][42]; // cumulative uniform mass per octave
  Hist() { memset(oct, 0, sizeof oct); }
  static int o(long long a) { int k = 0; while (a) { k++; a >>= 1; } return k; }
  void add(long long d) { long long a = llabs(d); int k = o(a); if (k > 40) return; oct[d < 0][k]++; n++; dirty = true;
    if (k <= 12) { size_t p = lower_bound(ds.begin(), ds.end(), (int)d) - ds.begin(); if (p < ds.size() && ds[p] == d) dc[p]++; else { ds.insert(ds.begin() + p, (int)d); dc.insert(dc.begin() + p, 1.0); } }
    if (n > 400) { n *= .5; for (auto& r : oct) for (double& v : r) v *= .5; for (auto& v : dc) v *= .5; } }
  void prep(double al, double be) { if (!dirty) return; if (nadd > 8 && (nadd - lastp) * lazy < nadd) return; lastp = nadd; dirty = false; double t = n + al * 60; double po[2][42];
    for (int q = 0; q < 2; q++) { double c = 0; for (int k = 0; k <= 40; k++) { double C = oct[q][k]; if (q && !k) { um[q][k] = 0; cu[q][k] = 0; po[q][k] = 0; continue; } double p = (C + al * (k < 24 ? 1 : 0.1)) / t; double u = k <= 12 ? be / (C + be) : 1; po[q][k] = k <= 12 ? p / (C + be) : 0; um[q][k] = p * u; cu[q][k] = c; c += p * u; } cu[q][41] = c; }
    pds = ds; cs.resize(ds.size() + 1); cs[0] = 0; for (size_t i = 0; i < ds.size(); i++) cs[i + 1] = cs[i] + dc[i] * po[ds[i] < 0][o(llabs((long long)ds[i]))]; }
  double F(long long x) const { // mass of d < x, relative to d = 0 (uniform part), spikes absolute
    double u; if (x > 0) { int k = o(x); if (k > 41) k = 41; long long L = k ? 1ll << (k - 1) : 0; if (k == 41) u = cu[0][41]; else u = cu[0][k] + um[0][k] * (double)(x - L) / (double)(k ? L : 1); }
    else if (x == 0) u = 0; else { long long a = -x; int k = o(a); if (k > 41) k = 41; long long L = 1ll << (k - 1); if (k == 41) u = -cu[1][41]; else u = -(cu[1][k] + um[1][k] * (double)(a - L + 1) / (double)L) + um[1][k] / (double)L * 0; if (k < 41) { // d in [-a, -1] have |d| <= a
          u = -(cu[1][k] + um[1][k] * (double)(a - L + 1) / (double)L); } }
    if (x <= 0 && x > -(1ll << 41)) {}
    size_t p = x > 5000 ? pds.size() : x < -5000 ? 0 : lower_bound(pds.begin(), pds.end(), (int)x) - pds.begin(); return u + cs[p]; }
};
struct NumExpert {
  struct Ref { long long v; int dec, width; bool zero, neg; };
  unordered_map<U64, Ref> ref; unordered_map<U64, Hist> H1, H2; unordered_map<U64, array<double, 2>> perf;
  bool active = false; Ref r; Hist *h1 = nullptr, *h2 = nullptr; U64 k1 = 0, k2 = 0; double mw = 0.5; double al, be;
  string typed;
  double mass(long long a, long long b) { if (a >= b) return 0; a -= r.v; b -= r.v; return max(0.0, mw * (h1->F(b) - h1->F(a)) + (1 - mw) * (h2->F(b) - h2->F(a))); }
  static long long p10(int k) { long long v = 1; while (k--) v *= 10; return v; }
  void start(U64 tag, U64 st) { active = false; k1 = tag; k2 = st; typed.clear(); auto it = ref.find(tag); if (it == ref.end()) return; r = it->second; h1 = &H1[tag]; h2 = &H2[st]; h1->prep(al, be); h2->prep(al, be); auto& p = perf[st]; double d = p[0] - p[1]; mw = 1 / (1 + exp(-max(-20.0, min(20.0, d)))); static double nh = par("nh", 2); if (h2->score < gate) { active = false; return; } if (nh == 1) mw = 1; if (nh == 0) mw = 0; active = true; }
  void cand(vector<pair<int, double>>& out, int term) {
    out.clear(); if (!active) return; bool neg = !typed.empty() && typed[0] == '-'; string t = neg ? typed.substr(1) : typed; size_t dot = t.find('.'); int idg = (int)(dot == string::npos ? t.size() : dot); long long iv = 0; for (int k = 0; k < idg; k++) iv = iv * 10 + t[k] - '0'; long long sc = p10(r.dec);
    if (t.size() > 15) return;
    auto rng = [&](long long a, long long b) { return neg ? mass(-b + 1, -a + 1) : mass(a, b); };
    if (typed.empty()) { if (!r.zero) { double m = mass(-p10(15), 0); if (m > 0) out.push_back({'-', m}); } }
    if (dot == string::npos) {
      int riw = r.width;
      for (int d = 0; d < 10; d++) { double m = 0;
        if (r.zero) { int rem = riw - idg - 1; if (rem < 0) continue; long long q = p10(rem); m = rng((iv * 10 + d) * q * sc, (iv * 10 + d + 1) * q * sc); }
        else { if (idg && iv == 0) continue; for (int w = max(1, riw - 1); w <= riw + 1; w++) { int rem = w - idg - 1; if (rem < 0) continue; if (idg == 0 && d == 0 && w > 1) continue; long long q = p10(rem); m += rng((iv * 10 + d) * q * sc, (iv * 10 + d + 1) * q * sc); } }
        if (m > 0) out.push_back({'0' + d, m}); }
      if (idg && (!r.zero || idg == riw)) { double m = r.dec ? rng(iv * sc, (iv + 1) * sc) : rng(iv, iv + 1); if (m > 0) out.push_back({r.dec ? '.' : term, m}); }
    } else { int dd = (int)t.size() - idg - 1; for (int k = 0; k < dd; k++) iv = iv * 10 + t[dot + 1 + k] - '0'; int rem = r.dec - dd - 1; if (rem < 0) { out.push_back({term, 1.0}); return; }
      long long q = p10(rem); for (int d = 0; d < 10; d++) { double m = rng((iv * 10 + d) * q, (iv * 10 + d + 1) * q); if (m > 0) out.push_back({'0' + d, m}); } }
  }
  void finish(const string& num) {
    bool neg = num[0] == '-'; string t = neg ? num.substr(1) : num; size_t dot = t.find('.'); int w = (int)(dot == string::npos ? t.size() : dot), dec = dot == string::npos ? 0 : (int)t.size() - w - 1; if (w + dec > 15) { return; } long long v = 0; for (char c : t) if (c != '.') v = v * 10 + c - '0'; if (neg) v = -v;
    auto it = ref.find(k1); if (it != ref.end() && it->second.dec == dec) { long long d = v - it->second.v; Hist &a = H1[k1], &b = H2[k2]; a.prep(al, be); b.prep(al, be); auto& p = perf[k2]; double pa = a.F(d + 1) - a.F(d), pb = b.F(d + 1) - b.F(d); for (double& z : p) z *= 0.98; p[0] += log(max(0.0, pa) + 1e-12); p[1] += log(max(0.0, pb) + 1e-12); b.score += ((pb * (double)p10(min(18, w + dec)) > gthr) - b.score) * grate; a.add(d); b.add(d); a.nadd++; b.nadd++; }
    ref[k1] = {v, dec, w, w > 1 && t[0] == '0', neg}; }
};

static const int NCTX = 130;
static const char* CNAME[NCTX];

struct Result { double bytes; double sym; };
struct Prior { int N = 0, ns = 0; vector<double> w, x, c; vector<float> w1; }; static Prior PRI; static mutex PMX; static vector<double> tw, tx, tc, tw1, tv1; static double tn = 0;

struct Input { vector<U32> s; bool utf8; };
static Input decode(const vector<U8>& d) {
  Input in; in.utf8 = true; size_t i = 0;
  while (i < d.size()) {
    U32 c = d[i]; int n = c < 0x80 ? 0 : c >= 0xC2 && c < 0xE0 ? 1 : c >= 0xE0 && c < 0xF0 ? 2 : c >= 0xF0 && c < 0xF5 ? 3 : -1;
    if (n < 0 || i + n >= d.size() + 0) { if (n >= 0 && i + n >= d.size()) { while (i < d.size()) in.s.push_back(d[i++]); break; } in.utf8 = false; break; }
    U32 v = n == 0 ? c : c & (0x3F >> n); bool ok = true;
    for (int k = 1; k <= n; k++) { if ((d[i + k] & 0xC0) != 0x80) ok = false; v = v << 6 | (d[i + k] & 0x3F); }
    if (!ok) { in.utf8 = false; break; }
    in.s.push_back(v); i += n + 1;
  }
  if (!in.utf8 || par("bytes", 0) > 0) { in.s.assign(d.begin(), d.end()); in.utf8 = false; }
  return in;
}

static Result run(const vector<U8>& d) {
  Input in = decode(d); int plen = 0;
  if (par("primer", 0) > 0 && in.utf8) { // generic warm-up text, restricted to the alphabet of the file, line by line / word by word
    const char* nm[4] = {"", "primer_en.txt", "primer_code.txt", "primer_both.txt"}; FILE* f = fopen(nm[(int)par("primer", 0)], "rb"); vector<U8> p(1 << 16); p.resize(fread(p.data(), 1, p.size(), f)); fclose(f); vector<char> ok(256, 0); for (U32 c : in.s) if (c < 256) ok[c] = 1;
    vector<U32> q; size_t i = 0; while (i < p.size()) { size_t j = i; while (j < p.size() && p[j] != ' ' && p[j] != '\n') j++; if (j < p.size()) j++; bool g = true; for (size_t k = i; k < j; k++) if (!ok[p[k]]) g = false; if (g) for (size_t k = i; k < j; k++) q.push_back(p[k]); i = j; }
    plen = (int)q.size(); q.insert(q.end(), in.s.begin(), in.s.end()); in.s = q; } const vector<U32>& S = in.s; int n = (int)S.size();
  if (!n) return {1, 0};
  // alphabet
  vector<U32> alpha(S); sort(alpha.begin(), alpha.end()); alpha.erase(unique(alpha.begin(), alpha.end()), alpha.end());
  int tt = (int)par("tree", 3); Tree T; int nsym = (int)alpha.size();
  unordered_map<U32, int> ix; for (int i = 0; i < nsym; i++) ix[alpha[i]] = i;
  vector<double> w(nsym, 0); for (int i = plen; i < n; i++) w[ix[S[i]]]++;
  double header = 0;
  if (tt == 5 || tt == 6) { FILE* f = fopen("static_w.txt", "r"); double sw[128]; for (int i = 0; i < 128; i++) { int v = 0; if (fscanf(f, "%d", &v) != 1) v = 0; sw[i] = pow(2.0, v / 2.0); } fclose(f);
    double hw = par("hiw", 30); for (int i = 0; i < nsym; i++) { if (tt == 5) w[i] = alpha[i] < 128 ? sw[alpha[i]] : hw; else w[i] = pow(4.0, floor(log2(w[i]) / 2 + 0.5)); } tt = 4; }
  if (tt == 0) { // plain bits over byte values
    nsym = 256; alpha.resize(256); for (int i = 0; i < 256; i++) alpha[i] = i; ix.clear(); for (int i = 0; i < 256; i++) ix[i] = i;
    T.ch.resize(256); for (int i = 1; i < 256; i++) for (int b = 0; b < 2; b++) T.ch[i][b] = 2 * i + b < 256 ? 2 * i + b : ~(2 * i + b - 256); T.root = 1;
  } else if (nsym == 1) { nsym = 2; alpha.push_back(alpha[0] + 1); w.push_back(0); T.ch.push_back({~0, ~1}); T.root = 0; }
  else {
    if (tt == 1) { vector<pair<double, int>> it; for (int i = 0; i < nsym; i++) it.push_back({w[i], ~i}); T.root = huff(T, it); }
    if (tt == 2) { vector<int> sy; for (int i = 0; i < nsym; i++) sy.push_back(i); T.root = balanced(T, sy, w, 0, nsym); }
    if (tt == 3 || tt == 4) { // class groups; inside: 3 = Huffman, 4 = alphabetic
      double pw = par("tpow", 1.0);
      vector<pair<double, int>> gr; for (int g = 0; g < 9; g++) { vector<pair<double, int>> it; vector<int> sy; double tot = 0;
        for (int i = 0; i < nsym; i++) if (cls(alpha[i]) == g) { it.push_back({pow(w[i], pw), ~i}); sy.push_back(i); tot += w[i]; }
        if (it.empty()) continue;
        int r = it.size() == 1 ? it[0].second : tt == 3 ? huff(T, it) : balanced(T, sy, w, 0, (int)sy.size()); gr.push_back({tot, r}); }
      if (par("vc", 1) > 0) { // vowels+consonants joined first
        int a = -1, b = -1; for (int i = 0; i < (int)gr.size(); i++) { } (void)a; (void)b; }
      T.root = huff(T, gr);
      if (T.root < 0) { T.ch.push_back({T.root, T.root}); T.root = 0; }
    }
    header = nsym * par("hbits", 3) / 8;
  }
  T.finish(nsym);
  int nn = (int)T.ch.size();

  int N = (int)MODELS.size(); // contexts
  int hb = (int)par("hb", 24); U32 HM = (1u << hb) - 1; vector<U16> tab((size_t)(HM + 1) + nn + 8, 0);
  vector<U16> tab2;
  static atomic<int> shown(0);
  Auto A = makeAuto((int)par("lim", 127), par("dt", 6), par("dk", 0.5), par("alpha", 0.4));
  static thread_local double save[4]; const char* nm[4] = {"lim0", "lim1", "lim2", "lim3"}; (void)save; (void)nm; Auto A2 = makeAuto(-(int)par("limb", 60), par("dt2", 30), par("dk2", 0.9), par("alpha", 0.4));
  vector<int> bcs; for (const char* z : {"b1", "b2", "b3"}) for (int k = 0; k < (int)MODELS.size(); k++) if ((int)par(z, -1) == MODELS[k]) bcs.push_back(k); int bfm = (int)par("bfm", 0); double bp0 = par("bp0", 0.95), bleak = par("bleak", 0.002), bpow = par("bpow", 1); vector<double> BW(4096 * 4); for (int i = 0; i < 4096; i++) for (int j = 0; j < 4; j++) BW[i * 4 + j] = j ? (1 - bp0) / max<size_t>(1, bcs.size()) : bp0;
  vector<int> cset, oset; for (int k = 0; k < (int)MODELS.size(); k++) { int c = MODELS[k]; for (const char* z : {"c0", "c1", "c2", "c3", "c4"}) if ((int)par(z, -1) == c) cset.push_back(k); if (c >= 1 && c <= 9) oset.push_back(k); }
  sort(oset.begin(), oset.end(), [&](int a, int b) { return MODELS[a] < MODELS[b]; });
  { size_t q = max(A.init.size(), A2.init.size()); A.init.resize(q, 0); A2.init.resize(q, 0); for (auto* z : {&A, &A2}) { z->a0.resize(q, 0); z->a1.resize(q, 0); for (auto& v : z->nx) v.resize(q, 0); } }
  int ns = (int)A.init.size();
  if (par("reach", 0) > 0 && !shown++) { vector<char> seen(ns, 0); vector<int> q{0}; seen[0] = 1; for (size_t i = 0; i < q.size(); i++) for (int y = 0; y < 2; y++) { int t = A.nx[y][q[i]]; if (!seen[t]) { seen[t] = 1; q.push_back(t); } } printf("reachable states %zu of %d\n", q.size(), ns); }
  vector<float> smp(N * ns), smx(N * ns * 2); vector<float> smc(N * ns, (float)par("smc", 3));
  double sclamp = par("sclamp", 8);
  for (int i = 0; i < N; i++) for (int s = 0; s < ns; s++) { double x = (MODELS[i] >= 1000 ? A2 : A).init[s] * par("smscale", 1); smp[i * ns + s] = (float)squash(x); smx[i * ns + s] = (float)max(-sclamp, min(sclamp, x)); }
  if (PRI.N && !PRI.x.empty()) for (int i = 0; i < N * ns; i++) smx[i] = (float)PRI.x[i];
  copy(smx.begin(), smx.begin() + N * ns, smx.begin() + N * ns);
  double smlim = par("smlim", 255); bool train = par("train", 0) > 0; vector<double> vis(train ? N * ns : 0, 0), wsum(N + 4, 0); double wcnt = 0; int smmode = (int)par("smmode", 0); double smbp = par("smbp", 0.02);

  // inputs: N contexts + 2 match + bias
  int inp2 = (int)par("inp2", 0); double i2s = par("i2s", 2); int NM = 3, NI = N + NM + 1 + (inp2 ? N : 0); int NIp = (NI + 7) & ~7;
  // mixers
  int M = (int)par("mix", 3); vector<vector<float>> W(M);  vector<int> selsize(M);
  vector<int> msel(M); for (int m = 0; m < M; m++) { char b[16]; sprintf(b, "sel%d", m); static const int defs[8] = {0, 1, 2, 3, 4, 5, 6, 7}; msel[m] = (int)par(b, defs[m & 7]); }
  double wi = par("winit", 0.25);
  for (int m = 0; m < M; m++) { selsize[m] = msel[m] == 0 ? nn : 4096; W[m].assign((size_t)selsize[m] * NIp, 0); for (int s = 0; s < selsize[m]; s++) for (int i = 0; i < N + NM; i++) W[m][s * NIp + i] = (float)wi; }
  if (PRI.N) for (int s = 0; s < selsize[0]; s++) for (int i = 0; i < NI; i++) W[0][s * NIp + i] = (float)PRI.w[i];
  int nets = (int)par("nets", 1); vector<double> nw(nets * nn, 1.0 / nets); double nlr = par("nlr", 0.002);
  vector<vector<float>> VC(M); for (int m = 0; m < M; m++) VC[m].assign(selsize[m], 0.f); double vlr = par("vlr", 0), vdec = par("vdec", 0.02), lrms = par("lrms", 1); vector<float> EC(1 << 16, -1.f); double erate = par("erate", 0.1); int NQ = max(1, (int)par("nq", 1));
  int fpt = (int)par("fpt", 0); double fpw = par("fpw", 0.6), fpm = par("fpm", 0.9); long long fpn = 0; vector<float> FP1(64, 0.98f), FP2(1 << 16, 0.95f); int ap0 = (int)par("ap0", 0), ap1 = (int)par("ap1", 1); bool x0l = par("x0l", 0) > 0; double eth = par("eth", 0), etht = par("etht", 0), etha = par("etha", 0); long long updn = 0; bool apni = par("apni", 0) > 0; bool mchar = par("mchar", 0) > 0;
  bool addmix = par("addmix", 0) > 0; if (addmix) for (int m = 1; m < M; m++) if (m % (M / max(1, (int)par("nets", 1)))) fill(W[m].begin(), W[m].end(), 0.f);
  if (!PRI.w1.empty()) for (int s = 0; s < 4096; s++) for (int i = 0; i < NI; i++) W[1][s * NIp + i] = PRI.w1[s * NI + i];
  vector<double> v1(4096, 0);
  double lr0 = par("lr", 0.02), lrmin = par("lrmin", 0.002), lrdec = par("lrdec", 0.0005);
  vector<double> fw(M * nn, 1.0 / M); double flr = par("flr", 0.002);
  // match model
  int ml[2] = {(int)par("ml0", 6), (int)par("ml1", 12)}; vector<unordered_map<U64, int>> mh(2); int mp[2] = {-1, -1}, mlen[2] = {0, 0};
  vector<double> mmx(2 * 64), mmc(2 * 64, 0); for (int i = 0; i < 128; i++) { int L = i & 63; mmx[i] = squash(min(5.0, 1.0 + L * 0.15)); }
  // APM
  int an = 33; vector<float> apm[2]; int asz[2] = {1 << 16, 1 << 16}; double arate = par("arate", 0.02);
  for (int k = 0; k < 2; k++) { apm[k].resize((size_t)asz[k] * an); for (int s = 0; s < asz[k]; s++) for (int j = 0; j < an; j++) apm[k][s * an + j] = (float)squash((j - 16) / 2.0); }

  vector<vector<float>> W_i; vector<float> smx_i, apm_i[2];
  vector<float> x(NIp, 0.f); vector<U32> idx(N); vector<int> sts(N); vector<float> err(M);
  double cost = 0; vector<double> ctxgain;
  // history state
  U64 w0 = 0, w1 = 0, w2 = 0, w3 = 0, t0 = 0, t1 = 0; int nl = 0, pnl = 0, ppnl = 0; int fld = 0, fst = 0; vector<int> pf, cf; cf.push_back(0);
  U64 fmtH = 0; vector<U32> fm(n + 1); vector<U32> lets; U64 key = 0, lastkey = 0, strh = 0; bool inq = false; U64 fh = 0; U64 firstw = 0, pfldh = 0;
  vector<U64> fldhash; vector<U64> pfh;
  vector<U64> C(NCTX, 0);
  int RR = (int)par("stride", 0); if (!RR && !in.utf8) { double best = 0; RR = 4; for (int L = 2; L <= 600 && L < n / 4; L++) { int e = 0; for (int i = L; i < n; i++) e += S[i] == S[i - L] && S[i]; double v = e / (double)(n - L) - 0.00002 * L; if (v > best * 1.02 + 1e-9) { best = v; RR = L; } } if (par("showr", 0) > 0) printf("stride %d\n", RR); } if (!RR) RR = 4;
  auto at = [&](int i) -> U32 { return i >= 0 ? S[i] : 0; };
  double bitsn = 0; long long upd = 0;
  NumExpert NE; NE.al = par("nal", 0.05); NE.be = par("nbe", 2); bool nfe = par("nfe", 1) > 0; string num, tok; U64 lst = 0, ltok = 0, pre = 0, tag = hs(94, 0), stg = hs(94, 1), ftok = 0, pftok = 0; int term = 0; bool innum = false; vector<pair<int, double>> cd; int nhit = 0;
  FILE* dump = par("dump", 0) > 0 ? fopen("dump.txt", "w") : nullptr;
  for (int i = 0; i < n; i++) {
    if (i == 0 && plen) { W_i = W; smx_i = smx; apm_i[0] = apm[0]; apm_i[1] = apm[1]; }
    if (i == plen) { cost = 0; if (par("plr", 0) > 0) bitsn = 0; int pw = (int)par("plw", 0); if (plen) { if (pw & 1) W = W_i; if (pw & 2) smx = smx_i; if (pw & 4) { apm[0] = apm_i[0]; apm[1] = apm_i[1]; } if (pw & 8) { for (size_t q = 0; q < smx.size(); q++) smx[q] = (smx[q] + smx_i[q]) / 2; } if (pw & 16) for (size_t m = 0; m < W.size(); m++) for (size_t q = 0; q < W[m].size(); q++) W[m][q] = (W[m][q] + W_i[m][q]) / 2; } }
    // ---- contexts at char boundary ----
    U32 c1 = at(i - 1), c2 = at(i - 2), c3 = at(i - 3), c4 = at(i - 4), c5 = at(i - 5), c6 = at(i - 6);
    // ---- numeric expert: token automaton ----
    if (nfe) {
      auto isd = [](U32 c) { return c >= '0' && c <= '9'; }; auto isa = [](U32 c) { return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c == '_' || c >= 128; };
      if (i) { U32 c = c1; bool done = false;
        if (innum) { // extend or finish
          if (isd(c) || (c == '-' && num.empty() && NE.active) || (c == '.' && num.find('.') == string::npos && num != "-" && !num.empty())) { num.push_back((char)c); }
          else { if (num == "-" || num.empty()) { for (char z : num) { tag = hs(tag, z); stg = hs(stg, z); } } else { bool dotend = num.back() == '.'; if (dotend) num.pop_back(); NE.finish(num); tag = hs(tag, '#'); stg = hs(stg, '#'); lst = hs(lst, '#'); if (dotend) { tag = hs(tag, '.'); stg = hs(stg, '.'); } term = (int)c; } innum = false; NE.active = false; done = true; }
          if (innum && NE.active) { NE.typed = num; }
        } else done = true;
        if (done) {
          if (isa(c) || (isd(c) && !tok.empty())) { tok.push_back((char)c); }
          else { if (!tok.empty()) { U64 h = 0; for (char z : tok) h = hs(h, (U8)z); if (!ftok) ftok = h; tag = hs(h, 77); stg = hs(78, 77); lst = hs(lst, 'W'); ltok = h; tok.clear(); }
            if (c == '\n') { pftok = ftok; ftok = 0; tag = hs(hs(94, 0), pftok); stg = hs(94, 1); lst = 0; } else { tag = hs(tag, c); stg = hs(stg, c); lst = hs(lst, c); }
            if (c == '-' && 0) { } innum = false; }
          if (tok.empty()) { innum = true; num.clear(); NE.start(tag, stg); }
        }
      } else { innum = true; num.clear(); NE.start(tag, stg); }
      // a leading '-' belongs to the number, any other character ends it at once
      if (innum && i && num.empty()) { }
      NE.cand(cd, term);
      pre = 0; for (char z : num) pre = hs(pre, (U8)z); for (char z : tok) pre = hs(pre, (U8)z + 256);
    }
    if (i) {
      U32 c = c1; bool al = (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c >= 128, dg = c >= '0' && c <= '9';
      if (c == 0xFF0C || c == 0x3002 || c == 0xFF01 || c == 0xFF1F || c == 0x3001) al = false;
      U32 lc = c >= 'A' && c <= 'Z' ? c + 32 : c;
      if (al) { w0 = hs(w0, lc); lets.push_back(lc); } else if (w0) { w3 = w2; w2 = w1; w1 = w0; w0 = 0; }
      if (al || dg || c == '_') t0 = hs(t0, c); else if (t0) { t1 = t0; t0 = 0; }
      U32 f = dg ? '0' : (c >= 'a' && c <= 'z') ? 'a' : (c >= 'A' && c <= 'Z') ? 'A' : c >= 128 ? 128 : c;
      fm[i - 1] = f;
      if (c == '"') { if (inq) { lastkey = strh; } inq = !inq; strh = 0; } else if (inq) strh = hs(strh, c);
      if (c == ':') key = lastkey;
      if (c == '\n') { ppnl = pnl; pnl = nl; nl = i; pf = cf; cf.clear(); cf.push_back(i); fld = 0; fst = i; pfh = fldhash; fldhash.clear(); fh = 0; inq = false; key = 0; firstw = 0; }
      else if (!(al || dg || c == '_' || c == '.' || c == '-')) { fld++; fst = i; cf.push_back(i); fldhash.push_back(fh); if (fh) pfldh = fh; fh = 0; }
      else fh = hs(fh, c);
      if (al && !firstw && !w0) firstw = 0;
    }
    int col = i - nl; U32 ab = 0, abn = 0, abp = 0;
    if (pnl < nl || nl) { if (pnl + col < nl) ab = at(pnl + col);  }
    U32 fa = 0, fan = 0; int off = i - fst; if (fld < (int)pf.size()) { int p = pf[fld] + off; int e = fld + 1 < (int)pf.size() ? pf[fld + 1] : nl; if (p < e) { fa = at(p); fan = p + 1 < i ? at(p + 1) : 0; } }
    U64 o1 = c1, o2 = hs(o1, c2), o3 = hs(o2, c3), o4 = hs(o3, c4), o5 = hs(o4, c5), o6 = hs(o5, c6), o7 = hs(o6, at(i - 7)), o8 = hs(o7, at(i - 8));
    U64 o10 = hs(hs(o8, at(i - 9)), at(i - 10)), o12 = hs(hs(o10, at(i - 11)), at(i - 12));
    auto F = [&](int k) -> U32 { return i - k >= 0 ? fm[i - k] : 0; };
    U64 f4 = hs(hs(hs(F(1), F(2)), F(3)), F(4)), f6 = hs(hs(f4, F(5)), F(6)), f8 = hs(hs(f6, F(7)), F(8)), f12 = hs(hs(hs(hs(f8, F(9)), F(10)), F(11)), F(12));
    auto LL = [&](int k) -> U32 { return (int)lets.size() >= k ? lets[lets.size() - k] : 0; };
    U64 l2 = hs(LL(1), LL(2)), l3 = hs(l2, LL(3)), l4 = hs(l3, LL(4)), l5 = hs(l4, LL(5)), l6 = hs(l5, LL(6));
    U64 pfx = fh; // field prefix
    U64 pfsame = fld < (int)pfh.size() ? pfh[fld] : 0;
    int q = 0;
#define CX(name, v) { CNAME[q] = name; C[q] = (v); q++; }
    CX("o0", 0) CX("o1", o1) CX("o2", o2) CX("o3", o3) CX("o4", o4) CX("o5", o5) CX("o6", o6) CX("o7", o7) CX("o8", o8) CX("o10", o10) CX("o12", o12) // 0-10
    CX("w0", w0) CX("w0c", hs(w0, w0 ? 0 : c1)) CX("w01", hs(w0, w1)) CX("w012", hs(hs(w0, w1), w2)) CX("w0123", hs(hs(hs(w0, w1), w2), w3)) CX("w0_2", hs(w0, w2) + 1) // 11-16
    CX("w01c", hs(hs(w0, w1), w0 ? 0 : c1)) CX("w012c", hs(hs(hs(w0, w1), w2), w0 ? 0 : c1)) // 17,18
    CX("t0", hs(t0, 7)) CX("t01", hs(t0, t1)) CX("t01c", hs(hs(t0, t1), t0 ? 0 : hs(c1, c2))) // 19-21
    CX("f4", f4) CX("f6", f6) CX("f8", f8) CX("f12", f12) CX("f8c", hs(f8, c1)) CX("f6c2", hs(f6, o2)) // 22-27
    CX("fld", hs(fld, c1)) CX("fldp", hs(fld, pfx)) CX("fldoff", hs(fld, off)) CX("fldpre", hs(hs(fld, pfx), pfsame)) // 28-31
    CX("ab", hs(ab, c1)) CX("fa", hs(hs(fa, fan), c1)) CX("fa1", hs(fa, fld)) CX("fa2", hs(hs(fa, fan), hs(fld, off))) // 32-35
    CX("col", hs(col, c1)) CX("colab", hs(col, ab)) // 36,37
    CX("key", hs(key, pfx)) CX("keyc", hs(hs(key, c1), c2)) // 38,39
    CX("s23", hs(c2, c3)) CX("s34", hs(c3, c4)) CX("s13", hs(c1, c3) + 5) CX("s234", hs(hs(c2, c3), c4)) // 40-43
    CX("l2", l2) CX("l3", l3) CX("l4", l4) CX("l5", l5) CX("l6", l6) // 44-48
    CX("l1", LL(1)) CX("w0f", hs(w0, F(1) == 'a' ? 0 : hs(F(1), F(2)))) CX("ind", hs(min(col, 40), hs(w0, c1))) // 49-51
    CX("w1", hs(w1, c1)) CX("o1w1", hs(hs(w1, c1), c2)) CX("abw", hs(ab, w0)) CX("f16", hs(hs(hs(hs(f12, F(13)), F(14)), F(15)), F(16))) // 52-55
    CX("wl", hs(w0, l3) + 3) CX("w0fld", hs(w0, fld) + 9) CX("o3fld", hs(o3, fld)) CX("o2fld", hs(o2, fld)) CX("w13", hs(hs(w0, w1), w3)) // 56-60
    CX("tagp", hs(tag, pre)) CX("stgp", hs(stg, pre)) CX("lstp", hs(lst, pre)) CX("lstp1", hs(hs(lst, pre), ltok)) CX("lsto2", hs(lst, o2)) CX("lsto1", hs(lst, o1)) // 61-66
    CX("lstof", hs(lst, num.size() + 64 * min<size_t>(tok.size(), 20))) CX("o9", hs(o8, at(i - 9))) CX("o4w1", hs(hs(o3, c4), w1) + 1) CX("fan1", hs(hs(fa, fan), hs(fld, c1))) CX("w02", hs(hs(w0, w1), ltok) + 3) // 67-71
    CX("pfo", hs(pfldh, min(off, 20))) CX("pf0", hs(pfldh, 4)) CX("pfp", hs(pfldh, fh)) CX("off", hs(off, fm[max(0, i - 1)])) CX("sepf", hs(hs(at(fst - 1), off), fst >= 2 ? fm[fst - 2] : 0)) CX("sepp", hs(hs(at(fst - 1), fh), fst >= 2 ? fm[fst - 2] : 0)) // 72-77
    { U32 N_ = at(i - RR), NN_ = at(i - 2 * RR), NW_ = at(i - RR - 1), NE_ = at(i - RR + 1); int col_ = i % RR;
      CX("rN", hs(N_, 11)) CX("rNc1", hs(N_, c1)) CX("rcol", hs(col_, 12)) CX("rcolN", hs(col_, N_)) CX("rNNN", hs(N_, NN_)) CX("rcolc1", hs(col_, c1) + 1) // 78-83
      CX("rNWc1", hs(hs(N_, NW_), c1)) CX("rNNE", hs(N_, NE_)) CX("rNNNc", hs(hs(N_, NN_), col_)) CX("rNc12", hs(hs(N_, c1), c2)) // 84-87
      CX("p4", hs(i & 3, c1)) CX("p4b", hs(i & 3, hs(at(i - 4), c1))) CX("w4", hs(at(i - 4), at(i - 8))) CX("s4", hs(hs(c1, c2), at(i - 4)) + 2) CX("hi12", hs(c1 >> 4, c2 >> 4)) CX("hi123", hs(hs(c1 >> 4, c2 >> 4), c3 >> 4)) CX("hi1", hs(c1 >> 5, hs(c2 >> 5, hs(c3 >> 5, c4 >> 5)))) CX("s24", hs(c2, c4)) // 88-95
    }
#undef CX
    { // lengths since punctuation / sentence end, counted in words and characters
      static thread_local int sw, pw, pc, lw; if (i == 0) sw = pw = pc = lw = 0;
      if (i) { U32 c = c1; bool al = (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || (c >= 128 && cls(c) == 7); bool ps = !al && !(c == ' ' || (c >= '0' && c <= '9')); bool se = c == '.' || c == '!' || c == '?' || c == '\n' || c == 0x3002 || c == 0xFF01 || c == 0xFF1F;
        if (al) { if (!lw) { sw++; pw++; } lw = 1; pc++; if (cls(c) == 7 && c >= 0x3000) { sw += lw && pc > 1; pw += lw && pc > 1; } } else { lw = 0; } if (ps) { pw = 0; pc = 0; } if (se) sw = 0; }
      int a1 = lw; int v = 0; 
      C[96] = hs(min(sw, 40), a1 + 7); C[97] = hs(min(pc, 60), a1 + 17); C[98] = hs(min(pw, 30), a1 + 27); C[99] = hs(hs(min(sw, 40), c1), 37); C[100] = hs(hs(min(pc, 60), c1), 47); C[101] = hs(hs(min(pw, 30), c1), 57); C[102] = hs(hs(min(sw, 40), min(pw, 30)), a1 + 67); C[103] = hs(hs(min(sw, 40), w0), 77); C[104] = hs(hs(min(pw, 30), w0), 87); (void)v; }
    for (int k = 0; k < N; k++) { U64 h = hs(C[MODELS[k] % 1000], MODELS[k] + 1) * 0x9E3779B97F4A7C15ull; idx[k] = (U32)(h >> (64 - hb)); }
    // ---- match model ----
    U32 ex[2] = {0, 0}; int exs[2] = {-1, -1};
    for (int m = 0; m < 2; m++) {
      if (mp[m] >= 0 && i && S[mp[m]] == c1) { mlen[m]++; mp[m]++; } else { mp[m] = -1; mlen[m] = 0; }
      if (i >= ml[m]) { U64 h = 0; for (int k = 1; k <= ml[m]; k++) h = hs(h, at(i - k));
        if (mp[m] < 0) { auto it = mh[m].find(h); if (it != mh[m].end()) { mp[m] = it->second; mlen[m] = 0; while (mlen[m] < 400 && mp[m] - 1 - mlen[m] >= 0 && S[mp[m] - 1 - mlen[m]] == S[i - 1 - mlen[m]]) mlen[m]++; } }
        mh[m][h] = i; }
      if (mp[m] >= 0) { ex[m] = S[mp[m]]; exs[m] = ix[ex[m]]; if (m >= (int)par("nmm", 2)) exs[m] = -1; }
    }
    int lb[2]; for (int m = 0; m < 2; m++) { int L = mlen[m]; lb[m] = L == 0 ? 0 : L < 16 ? L : L < 32 ? 16 + (L - 16) / 4 : min(31, 20 + (L - 32) / 16); }
    U64 eh = 0; switch ((int)par("ectx", 0)) { case 0: eh = lst; break; case 1: eh = hs(lst, min(off, 15)); break; case 2: eh = stg; break; case 3: eh = hs(stg, min<size_t>(num.size() + tok.size(), 15)); break; case 4: eh = tag; break; case 5: eh = hs(tag, min<size_t>(num.size() + tok.size(), 15)); break; case 6: eh = hs(lst, min<size_t>(num.size() + tok.size(), 15)); break; }
    float& ec = EC[(eh ^ (eh >> 17) ^ (eh >> 34)) & 0xffff]; int qc = ec < 0 ? 0 : 1 + (ec > 0.15) + (ec > 0.5) + (ec > 1.2) + (ec > 2.2) + (ec > 3.2) + (ec > 4.5);
    int qx = NQ > 1 ? (qc <= (int)par("qthr", 4) ? 0 : 1) : 0;
    int s = ix[S[i]]; const auto& pth = T.path[s]; int c1c = cls(c1);
    size_t dep = 0; double c0 = cost; bool skip = false;
    if (fpt > 0 && mp[0] >= 0 && mlen[0] >= fpt) { // fast path: one flag "the match model is right"
      int hit = S[mp[0]] == S[i]; U64 kx = hs(o3, 5) ^ (hs(o3, 5) >> 30); float& f1 = FP1[min(mlen[0], 400) / 8]; float& f2 = FP2[kx & 0xffff]; float& f3 = FP2[(hs(hs(stg, pre), S[mp[0]]) >> 9) & 0xffff];
      double z = (stretch(f1) + stretch(f2) + stretch(f3)) * fpw; double q = squash(max(-11.0, min(11.0, z))); q = max(1 / 65536.0, min(1 - 1 / 65536.0, q));
      if (q > fpm) { cost += -log2(hit ? q : 1 - q); bitsn++; fpn++;
      float r1 = 0.02f; f1 += (hit - f1) * r1; for (float* f : {&f2, &f3}) { *f += (hit - *f) * 0.15f; *f = min(0.9995f, max(0.0005f, *f)); } f1 = min(0.9998f, max(0.01f, f1));
      if (hit) skip = true; } }
    if (!skip) for (auto& nb : pth) {
      int node = nb.first, y = nb.second; int conf = 0;
      for (int k = 0; k < N; k++) { int st = tab[idx[k] + node]; sts[k] = st; x[k] = (st || x0l) ? smx[qx * N * ns + k * ns + st] : 0.f; }
      if (inp2) for (int k = 0; k < N; k++) { int st = sts[k]; double v = 0; if (st) { if (inp2 == 1) v = (squash(smx[qx * N * ns + k * ns + st]) - 0.5) * i2s; else if (inp2 == 2) v = (squash(A.init[st]) - 0.5) * i2s; else if (inp2 == 3) { int a = A.a0[st], b = A.a1[st]; v = (a == 0 || b == 0) ? (b ? 1 : -1) * i2s * 0.5 : 0; } else v = A.init[st] * i2s * 0.25; } x[N + 4 + k] = (float)v; }
      conf = 0; for (int k = 0; k < N && k < 8; k++) conf += sts[k] != 0;
      int exb[2] = {-1, -1};
      for (int m = 0; m < 2; m++) { x[N + m] = 0; if (exs[m] >= 0) { const auto& ep = T.path[exs[m]]; if (dep < ep.size() && ep[dep].first == node) { exb[m] = ep[dep].second; double v = stretch(mmx[m * 64 + lb[m]]); x[N + m] = (float)(exb[m] ? v : -v); } else exs[m] = -1; } }
      x[N + NM] = 0.3f; x[N + 2] = 0; int ns_ = 0;
      if (nfe && !cd.empty()) { double m0 = 0, m1 = 0; for (auto& c : cd) { auto it = ix.find((U32)c.first); if (it == ix.end()) continue; const auto& ep = T.path[it->second]; bool on = dep < ep.size(); for (size_t z = 0; on && z <= dep; z++) if (z < dep ? ep[z] != pth[z] : ep[z].first != node) on = false; if (on) (ep[dep].second ? m1 : m0) += c.second; }
        if (m0 + m1 > 0) { double P = m1 / (m0 + m1); P = max(0.001, min(0.999, P)); x[N + 2] = (float)stretch(P); ns_ = 1 + (P < 0.1 || P > 0.9); } }
      int mb = exb[1] >= 0 ? 3 : exb[0] >= 0 ? (lb[0] > 12 ? 2 : 1) : 0;
      int sel[12]; double fd = 0, dots[12], rawd[12], nd[4];
      for (int m = 0; m < M; m++) {
        switch (msel[m]) {
          case 0: sel[m] = node; break;
          case 1: sel[m] = mb * 16 + min(conf, 15); break;
          case 2: sel[m] = c1c * 16 + min((int)dep, 15); break;
          case 3: sel[m] = 0; break;
          case 4: sel[m] = min(fld, 31) * 16 + min(off, 15); break;
          case 5: sel[m] = (c1 & 255) + 256 * mb; break;
          case 6: sel[m] = cls(c2) * 16 + c1c + 256 * min((int)dep, 3); break;
          case 7: sel[m] = min(conf, 15) * 16 + min((int)dep, 15); break;
          case 8: sel[m] = ns_ * 4 + min((int)num.size(), 3); break;
          case 9: sel[m] = (ns_ * 4 + min((int)num.size(), 3)) * 16 + min((int)dep, 15); break;
          case 10: sel[m] = (int)((tag ^ (tag >> 20)) & 4095); break;
          case 11: sel[m] = (int)((stg ^ (stg >> 20)) & 4095); break;
          case 12: { int v = 0; for (int q : cset) v = v * 4 + min(3, (int)A.a0[sts[q]] + (int)A.a1[sts[q]]); sel[m] = v & 4095; break; }
          case 13: { int v = 0; for (int q : cset) { int a = A.a0[sts[q]], b = A.a1[sts[q]]; v = v * 5 + (a + b == 0 ? 0 : a && b ? 1 : a + b == 1 ? 2 : a + b < 4 ? 3 : 4); } sel[m] = v % 4096; break; }
          case 17: { U64 h = hs(stg, min<size_t>(num.size() + tok.size(), 7)); sel[m] = (int)((h ^ (h >> 20)) & 4095); break; }
          case 18: { U64 h = hs(tag, min<size_t>(num.size() + tok.size(), 7)); sel[m] = (int)((h ^ (h >> 20)) & 4095); break; }
          case 19: { U64 h = hs(stg, node); sel[m] = (int)((h ^ (h >> 20)) & 4095); break; }
          case 20: { U64 h = hs(pfldh, min(off, 9)); sel[m] = (int)((h ^ (h >> 20)) & 4095); break; }
          case 21: { U64 h = hs(pfldh, 3); sel[m] = (int)((h ^ (h >> 20)) & 4095); break; }
          case 22: { U64 h = hs(hs(F(off + 1), off > 15 ? 15 : off), F(1)); sel[m] = (int)((h ^ (h >> 20)) & 4095); break; }
          case 23: { U64 h = hs(hs(F(1), F(2)), F(3)); sel[m] = (int)((h ^ (h >> 20)) & 4095); break; }
          case 24: { U64 h = hs(hs(F(1), F(2)), node); sel[m] = (int)((h ^ (h >> 20)) & 4095); break; }
          case 31: sel[m] = cls(c2) * 16 + c1c; break;
          case 32: sel[m] = (cls(c3) * 16 + cls(c2)) * 16 + c1c; break;
          case 33: sel[m] = (cls(c2) * 16 + c1c) * 4 + mb; break;
          case 34: sel[m] = (int)(ix.count(c1) ? ix[c1] : 0) * 4 + mb; break;
          case 25: sel[m] = (i % RR) & 4095; break;
          case 26: sel[m] = (i & 3) * 16 + mb * 4; break;
          case 27: sel[m] = mb * 1024 + (int)c1 * 4 % 1024 + min((int)dep, 3); break;
          case 28: { U64 h = hs(i % RR, min((int)dep, 7)); sel[m] = (int)((h ^ (h >> 20)) & 4095); break; }
          case 29: sel[m] = (int)(at(i - RR) & 255) + 256 * (int)(dep > 3); break;
          case 30: sel[m] = (int)((c1 >> 5) * 64 + (c2 >> 5) * 8 + (c3 >> 5)); break;
          case 15: sel[m] = qc * 16 + min((int)dep, 15); break;
          case 16: sel[m] = qc * 256 + min(255, node); break;
          case 14: { int bk = 0; for (int q = (int)oset.size() - 1; q >= 0; q--) if (sts[oset[q]]) { bk = q + 1; break; } sel[m] = bk * 16 + min((int)dep, 15); break; }
          default: sel[m] = 0;
        }
        const float* wp = &W[m][(size_t)sel[m] * NIp]; float dt = 0; if (m < 12) for (int k = 0; k < NIp; k++) dt += wp[k] * x[k];
        dots[m] = max(-12.f, min(12.f, dt)); fd += fw[m * nn + node] * dots[m]; rawd[m] = dt;
      }
      if (addmix) { fd = 0; int G = M / nets; for (int g = 0; g < nets; g++) { double t = 0; for (int m = g * G; m < (g + 1) * G; m++) t += rawd[m]; nd[g] = max(-12.0, min(12.0, t)); fd += nw[g * nn + node] * nd[g]; } fd = max(-12.0, min(12.0, fd)); }
      double p = squash(fd); p = max(1e-6, min(1 - 1e-6, p));
      // APM
      double pf2 = p;
      auto AC = [&](int w) -> U64 { switch (w) { case 0: return o1; case 1: return o2; case 2: return hs(w0, 3); case 3: return hs(tag, pre); case 4: return hs(stg, pre); case 5: return mb * 40 + lb[0]; case 6: return hs(hs(w0, w1), 5); case 7: return o3; case 8: return hs(C[34], 1); case 9: return hs(lst, off); case 10: return 0; case 11: return hs(fld, off); case 12: return hs(F(1), hs(F(2), F(3))); default: return 0; } };
      int acx[2] = {(int)(hs(AC(ap0), node) & 0xffff), (int)(hs(AC(ap1), node) & 0xffff)}; double st = max(-7.999, min(7.999, stretch(p))); int aj = (int)((st + 8) * 2); double aw = (st + 8) * 2 - aj; double ap[2]; if (apni) aw = aw > 0.5 ? 1 : 0;
      for (int k = 0; k < 2; k++) { float* a = &apm[k][(size_t)acx[k] * an + aj]; ap[k] = a[0] * (1 - aw) + a[1] * aw; if (fabs(y - p) >= etha) { a[0] += (float)((y - a[0]) * arate * (1 - aw)); a[1] += (float)((y - a[1]) * arate * aw); } }
      double am = par("apmw", 0.25); static thread_local double amc = -1; if (amc < 0) amc = am;
      static thread_local int oneap = -1; if (oneap < 0) oneap = (int)par("oneap", 0); if (oneap == 1) ap[1] = ap[0]; if (oneap == 2) ap[0] = ap[1]; pf2 = p * (1 - 2 * amc) + ap[0] * amc + ap[1] * amc; pf2 = max(1.0 / 65536, min(1 - 1.0 / 65536, pf2));
      if (!bcs.empty()) { // Bayesian averaging of the CM with simple per-field statistics, weights kept per field
        U64 fh_ = bfm == 0 ? stg : bfm == 1 ? hs(stg, min<size_t>(num.size() + tok.size(), 7)) : bfm == 2 ? lst : bfm == 3 ? hs(lst, min<size_t>(num.size() + tok.size(), 7)) : bfm == 4 ? tag : hs(stg, node); int fi = (int)((fh_ ^ (fh_ >> 23)) & 4095); double* bw = &BW[fi * 4]; double pj[4]; int nb_ = (int)bcs.size() + 1; pj[0] = pf2; 
        for (int j = 1; j < nb_; j++) { int st = sts[bcs[j - 1]]; double z = (MODELS[bcs[j - 1]] >= 1000 ? A2 : A).init[st]; pj[j] = squash(z); }
        double pm = 0, tw_ = 0; for (int j = 0; j < nb_; j++) { pm += bw[j] * pj[j]; tw_ += bw[j]; } pm /= tw_; double t2 = 0; for (int j = 0; j < nb_; j++) { bw[j] *= pow(y ? pj[j] : 1 - pj[j], bpow); t2 += bw[j]; } for (int j = 0; j < nb_; j++) bw[j] = bw[j] / t2 * (1 - bleak) + bleak * (j ? (1 - bp0) / (nb_ - 1) : bp0); pf2 = max(1.0 / 65536, min(1 - 1.0 / 65536, pm)); }
      cost += -log2(y ? pf2 : 1 - pf2); bitsn++;
      if (train && i > n / 2) { wcnt++; for (int k = 0; k < NI; k++) for (int m = 0; m < M; m++) wsum[k] += W[m][(size_t)sel[m] * NIp + k]; }
      if (train) v1[sel[1]]++;
      if (train) for (int k = 0; k < N; k++) vis[k * ns + sts[k]]++;
      // ---- update ----
      double e = y - p; if (nets > 1) for (int g = 0; g < nets; g++) nw[g * nn + node] += nlr * e * nd[g]; double lr = max(lrmin, lr0 / (1 + lrdec * bitsn));
      bool skipu = fabs(e) < eth; if (!skipu) { updn++; }
      if (!skipu) for (int m = 0; m < M; m++) { double em = addmix ? (nets > 1 ? y - squash(nd[m / (M / nets)]) : e) : y - squash(dots[m]); double lrm = lr; if (vlr > 0) { float& vc = VC[m][sel[m]]; lrm = max(lrmin * (m ? lrms : 1.0), (m ? vlr : lr0) / (1 + vc * vdec)); vc++; } float g = (float)(em * lrm); float* wp = &W[m][(size_t)sel[m] * NIp]; for (int k = 0; k < NIp; k++) wp[k] += g * x[k]; fw[m * nn + node] += flr * e * dots[m]; }
      for (int k = 0; k < N; k++) {
        int st = sts[k]; if (fabs(e) >= etht) tab[idx[k] + node] = MODELS[k] >= 1000 ? A2.nx[y][st] : A.nx[y][st]; upd++;
        if ((!st && !x0l) || skipu) continue; int j = k * ns + st;
        if (smmode == 0) { float c = smc[j]; float pr = smp[j]; pr += (y - pr) / (c + 1.5f); smp[j] = pr; if (c < smlim) smc[j] = c + 1; pr = min(max(pr, 0.0004f), 0.9996f); smx[j] = (float)log(pr / (1 - pr)); }
        else if (smmode == 3) { smx[qx * N * ns + j] += (float)(smbp * e); }
        else if (smmode == 4) { double ww = 0; for (int m = 0; m < M; m++) ww += W[m][(size_t)sel[m] * NIp + k]; smx[j] += (float)(smbp * e * ww / M); }
        else if (smmode == 5) { float c = smc[j]; smx[j] += (float)((smbp + par("smb2", 1.0) / (c + 1)) * e); smc[j] = c + 1; }
        else if (smmode == 1) { smx[j] += (float)(smbp * e * W[0][(size_t)sel[0] * NIp + k]); }
      }
      if (!mchar) for (int m = 0; m < 2; m++) if (exb[m] >= 0) { int j = m * 64 + lb[m]; double ag = exb[m] == y; mmx[j] += (ag - mmx[j]) / (mmc[j] + 1.5 + 4); if (mmc[j] < 250) mmc[j]++; mmx[j] = min(0.9998, max(0.5, mmx[j])); }
      dep++;
    }
    if (mchar) for (int m = 0; m < 2; m++) if (mp[m] >= 0) { int j = m * 64 + lb[m]; double ag = S[mp[m]] == S[i]; mmx[j] += (ag - mmx[j]) / (mmc[j] + 1.5 + 4); if (mmc[j] < 250) mmc[j]++; mmx[j] = min(0.9998, max(0.5, mmx[j])); }
    { float cc = (float)(cost - c0); if (ec < 0) ec = cc; else ec += (float)((cc - ec) * erate); }
    if (dump) { fprintf(dump, "%u %.3f\n", S[i], cost - c0); }
  }
  if (dump) fclose(dump);
  if (train) { lock_guard<mutex> g(PMX); if (tw.empty()) { tw.assign(NI, 0); tx.assign(N * ns, 0); tc.assign(N * ns, 0); } for (int k = 0; k < NI; k++) tw[k] += wsum[k] / max(1.0, wcnt); if (tw1.empty()) { tw1.assign(4096 * NI, 0); tv1.assign(4096, 0); } for (int q = 0; q < 4096; q++) if (v1[q] > 0) { double v = min(v1[q], 1000.0); tv1[q] += v; for (int k = 0; k < NI; k++) tw1[q * NI + k] += v * W[1][q * NIp + k]; } tn++; for (int j = 0; j < N * ns; j++) { double v = min(vis[j], 300.0); tx[j] += v * smx[j]; tc[j] += v; } }
  if (par("shu", 0) > 0) printf("[%.2f] ", updn / bitsn); return {cost / 8 + header + 4, bitsn};
}

int main(int argc, char** argv) {
  vector<string> files; for (int i = 0; i < 32; i++) {}
  string mods = "0,1,2,3,4,5,6,8,11,13,14,24,29,33,16,42";
  for (int i = 1; i < argc; i++) {
    string a = argv[i];
    if (a == "-v") verbose = true;
    else if (a == "-m") mods = argv[++i];
    else if (a.find('=') != string::npos && a[0] != '/' && a[0] != '.') { size_t e = a.find('='); PR[a.substr(0, e)] = atof(a.c_str() + e + 1); }
    else files.push_back(a);
  }
  { size_t p = 0; while (p < mods.size()) { MODELS.push_back(atoi(mods.c_str() + p)); size_t c = mods.find(',', p); if (c == string::npos) break; p = c + 1; } }
  if (par("prior", 0) > 0) { FILE* f = fopen(par("prior", 0) > 1 ? "prior2.txt" : "prior.txt", "r"); int a, b; if (f && fscanf(f, "%d %d", &a, &b) == 2 && a == (int)MODELS.size()) { PRI.N = a; PRI.ns = b; PRI.w.resize(a + 4); PRI.x.resize(a * b); for (double& v : PRI.w) if (fscanf(f, "%lf", &v) != 1) v = 0; for (double& v : PRI.x) if (fscanf(f, "%lf", &v) != 1) v = 0; } { int cnt = 0; if (PRI.N && par("w1", 1) > 0 && fscanf(f, "%d", &cnt) == 1) { int NI = PRI.N + 4; PRI.w1.assign(4096 * NI, 0.f); for (int z = 0; z < cnt; z++) { int q; if (fscanf(f, "%d", &q) != 1) break; for (int k = 0; k < NI; k++) { double v; if (fscanf(f, "%lf", &v) != 1) v = 0; PRI.w1[q * NI + k] = (float)v; } } } if (par("px", 1) < 1) PRI.x.clear(); }
    if (f) fclose(f); if (!PRI.N) printf("no prior!\n"); }
  lazy = par("lazy", 0); gate = par("gate", 0); gthr = par("gthr", 3); grate = par("grate", 0.1);
  int nf = (int)files.size(); vector<Result> res(nf); vector<size_t> sz(nf); atomic<int> nxt(0);
  int J = (int)par("jobs", 4); vector<thread> th;
  for (int t = 0; t < J; t++) th.emplace_back([&] { for (;;) { int k = nxt++; if (k >= nf) break; FILE* f = fopen(files[k].c_str(), "rb"); if (!f) { res[k] = {0, 0}; sz[k] = 0; continue; } vector<U8> d(1 << 18); size_t r = fread(d.data(), 1, d.size(), f); fclose(f); d.resize(r); sz[k] = r; res[k] = run(d); } });
  for (auto& t : th) t.join();
  if (par("train", 0) > 0) { int N = (int)MODELS.size(), ns = (int)tx.size() / N; double c0 = par("shrink", 30); Auto A = makeAuto((int)par("lim", 127), par("dt", 6), par("dk", 0.5), par("alpha", 0.4)); FILE* f = fopen(par("prior", 0) > 1 ? "prior2.txt" : "prior.txt", "w"); fprintf(f, "%d %d\n", N, ns); for (double v : tw) fprintf(f, "%.4f ", v / tn); fprintf(f, "\n");
    for (int k = 0; k < N; k++) { for (int s = 0; s < ns; s++) { double base = PRI.N ? PRI.x[k * ns + s] : A.init[s]; fprintf(f, "%.3f ", s ? (base * c0 + tx[k * ns + s]) / (c0 + tc[k * ns + s]) : 0.0); } fprintf(f, "\n"); } double cw = par("shrw", 200); int cnt = 0; for (int q = 0; q < 4096; q++) if (tv1[q] > 0) cnt++; fprintf(f, "%d\n", cnt); int NI = (int)tw1.size() / 4096; for (int q = 0; q < 4096; q++) if (tv1[q] > 0) { fprintf(f, "%d", q); for (int k = 0; k < NI; k++) fprintf(f, " %.4f", tw1[q * NI + k] / (tv1[q] + cw)); fprintf(f, "\n"); } fclose(f); }
  double tot = 0, so = 0, lr = 0; for (int k = 0; k < nf; k++) { tot += res[k].bytes; so += sz[k]; lr += log(res[k].bytes / sz[k]);
    if (verbose) { size_t p = files[k].rfind('/'); printf("%-28s %7zu %9.1f %6.2f%%  dec/byte %.2f\n", files[k].c_str() + (p == string::npos ? 0 : p + 1), sz[k], res[k].bytes, 100 * res[k].bytes / sz[k], res[k].sym / sz[k]); } }
  printf("TOTAL %.1f  %.3f%%  geo %.3f%%\n", tot, 100 * tot / so, 100 * exp(lr / nf));
}
