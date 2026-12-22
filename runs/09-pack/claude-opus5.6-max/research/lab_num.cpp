// vlab.cpp - prototype of the numeric engine: fixed-width values coded MSB first, distribution experts + contexts mixed.
//   ./vlab h0=44 types=i2 ch=1 S=0 off=1,2,3.. file      types: u1 i2 u2 i4 u4 u8 i8 f4 f8, suffix b = big endian
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
typedef uint8_t U8; typedef uint16_t U16; typedef uint32_t U32; typedef uint64_t U64; typedef long long ll; typedef __int128 LL;
static map<string, string> PS;
static double par(const char* n, double d) { auto it = PS.find(n); return it == PS.end() ? d : atof(it->second.c_str()); }
static string pars(const char* n, const char* d) { auto it = PS.find(n); return it == PS.end() ? d : it->second; }
static inline U64 hs(U64 a, U64 b) { a = (a ^ (b + 0x9E3779B97F4A7C15ull + (a << 6) + (a >> 2))) * 0xD6E8FEB86659FD93ull; return a ^ (a >> 32); }
static inline double squash(double x) { return 1 / (1 + exp(-x)); }
static inline double stretch(double p) { return log(p / (1 - p)); }
struct Auto { vector<U16> nx[2]; vector<double> init; };
static Auto makeAuto(int lim, int lastm, double dt, double dk, double alpha) {
  Auto A; map<array<int, 3>, int> id; vector<array<int, 3>> st; auto norm = [&](int a, int b, int l) { return array<int, 3>{a, b, (a && b && a + b <= lastm) ? l : 2}; };
  for (int s = 0; s <= lim; s++) for (int n1 = 0; n1 <= s; n1++) for (int l = 0; l < 2; l++) { auto k = norm(s - n1, n1, l); if (!id.count(k)) { id[k] = st.size(); st.push_back(k); } }
  for (auto& s : st) { for (int y = 0; y < 2; y++) { int n[2] = {s[0], s[1]}; n[y]++; if (n[1 - y] > dt) n[1 - y] = (int)(dt + (n[1 - y] - dt) * dk); if (n[0] + n[1] > lim) { n[0] = (n[0] + (n[0] > n[1])) / 2; n[1] /= 2; if (!n[y]) n[y] = 1; } A.nx[y].push_back(id[norm(n[0], n[1], y)]); }
    double a1 = s[1] + alpha, a0 = s[0] + alpha; if (s[2] != 2) (s[2] ? a1 : a0) += 0.3; A.init.push_back(log(a1 / a0)); }
  return A; }
// octave histogram of differences (same as the text engine's)
struct Hist {
  vector<ll> ds; vector<double> dc, cs; double oct[2][66]; double n = 0; bool dirty = true; double cu[2][67], um[2][66]; double al, be, lim; int fk;
  Hist(double al = 0.02, double be = 2, double lim = 400, int fk = 12) : al(al), be(be), lim(lim), fk(fk) { memset(oct, 0, sizeof oct); }
  static int o(ll a) { return a ? 64 - __builtin_clzll(a) : 0; }
  void add(ll d) { ll a = llabs(d); int k = o(a); oct[d < 0][k]++; n++; dirty = true; if (k <= fk) { size_t p = lower_bound(ds.begin(), ds.end(), d) - ds.begin(); if (p < ds.size() && ds[p] == d) dc[p]++; else { ds.insert(ds.begin() + p, d); dc.insert(dc.begin() + p, 1.0); } }
    if (n > lim) { n *= .5; for (auto& r : oct) for (double& v : r) v *= .5; for (auto& v : dc) v *= .5; } }
  void prep() { if (!dirty) return; dirty = false; double t = n + al * 60, po[2][66]; for (int q = 0; q < 2; q++) { double c = 0; for (int k = 0; k <= 64; k++) { double C = oct[q][k]; if (q && !k) { um[q][k] = cu[q][k] = po[q][k] = 0; continue; } double p = (C + al * (k < 24 ? 1 : 0.1)) / t, u = k <= fk ? be / (C + be) : 1; po[q][k] = k <= fk ? p / (C + be) : 0; um[q][k] = p * u; cu[q][k] = c; c += p * u; } cu[q][65] = c; }
    cs.resize(ds.size() + 1); cs[0] = 0; for (size_t i = 0; i < ds.size(); i++) cs[i + 1] = cs[i] + dc[i] * po[ds[i] < 0][o(llabs(ds[i]))]; }
  double F(LL X) const { ll x = X > (LL)4e18 ? (ll)4e18 : X < -(LL)4e18 ? (ll)-4e18 : (ll)X; double u = 0; if (x > 0) { int k = o(x); double L = k ? ldexp(1.0, k - 1) : 0; u = cu[0][k] + um[0][k] * ((double)x - L) / (k ? L : 1); } else if (x < 0) { ll a = -x; int k = o(a); double L = ldexp(1.0, k - 1); u = -(cu[1][k] + um[1][k] * ((double)a - L + 1) / L); }
    size_t p = lower_bound(ds.begin(), ds.end(), x) - ds.begin(); return u + cs[p]; }
};
// normalised residual shape
struct Shape { static const int B = 96; double h[B], c[B + 1]; double tot = 0; int cnt = 0; double lap; 
  void init(double w) { tot = 0; for (int i = 0; i < B; i++) { double a = (i - B / 2) / 6.0, b = a + 1 / 6.0; auto f = [](double z) { return 0.5 * squash(z * 1.6) + 0.5 * 0.5 * (1 + erf(z / 1.2533 / sqrt(2.0) )); }; h[i] = w * (f(b) - f(a)) + 0.0004 * w; tot += h[i]; } cum(); }
  void cum() { c[0] = 0; for (int i = 0; i < B; i++) c[i + 1] = c[i] + h[i] / tot; }
  double F(double z) const { z = z * 6 + B / 2; if (z <= 0) return 0; if (z >= B) return 1; int k = (int)z; return c[k] + (z - k) * (c[k + 1] - c[k]); }
  void add(double z, double lim) { double q = z * 6 + B / 2; int k = q < 0 ? 0 : q >= B ? B - 1 : (int)q; h[k] += 1; tot += 1; if (tot > lim) { tot = 0; for (double& v : h) { v *= .5; tot += v; } } if (++cnt % 4 == 0) cum(); }
};
struct OLS { int n; double lam, nu; vector<double> C, b, w, L; int cnt = 0, per; 
  void init(int n_, double l, double nu_, int per_) { n = n_; lam = l; nu = nu_; per = per_; C.assign(n * n, 0); b.assign(n, 0); w.assign(n, 0); L.assign(n * n, 0); }
  double pred(const double* x) { double s = 0; for (int i = 0; i < n; i++) s += w[i] * x[i]; return s; }
  void upd(const double* x, double y) { for (int i = 0; i < n; i++) { double* r = &C[i * n]; for (int j = 0; j <= i; j++) r[j] = r[j] * lam + x[i] * x[j]; b[i] = b[i] * lam + x[i] * y; }
    if (++cnt % per && cnt > 2 * n) return; if (cnt < 4) return; if (cnt <= 2 * n && cnt % 4) return;
    double tr = 0; for (int i = 0; i < n; i++) tr += C[i * n + i]; double reg = nu * tr / n + 1e-6;
    for (int i = 0; i < n; i++) for (int j = 0; j <= i; j++) { double s = C[i * n + j] + (i == j ? reg : 0); for (int k = 0; k < j; k++) s -= L[i * n + k] * L[j * n + k]; if (i == j) { if (s <= 1e-12) return; L[i * n + i] = sqrt(s); } else L[i * n + j] = s / L[j * n + j]; }
    vector<double> z(n); for (int i = 0; i < n; i++) { double s = b[i]; for (int k = 0; k < i; k++) s -= L[i * n + k] * z[k]; z[i] = s / L[i * n + i]; } for (int i = n - 1; i >= 0; i--) { double s = z[i]; for (int k = i + 1; k < n; k++) s -= L[k * n + i] * w[k]; w[i] = s / L[i * n + i]; } }
};
static double GM = 0;
int main(int argc, char** argv) {
  string file; for (int i = 1; i < argc; i++) { string a = argv[i]; size_t e = a.find('='); if (e != string::npos && a.find('/') > e) PS[a.substr(0, e)] = a.substr(e + 1); else file = a; }
  FILE* fp = fopen(file.c_str(), "rb"); vector<U8> d(1 << 18); d.resize(fread(d.data(), 1, d.size(), fp)); fclose(fp);
  int h0 = (int)par("h0", 0); struct Fd { int sz, k; bool be; }; vector<Fd> F; { string t = pars("types", "u1"); size_t p = 0; while (p < t.size()) { size_t c = t.find(',', p); if (c == string::npos) c = t.size(); string s = t.substr(p, c - p); F.push_back({s[1] - '0', s[0] == 'f' ? 2 : s[0] == 'i' ? 1 : 0, s.size() > 2}); p = c + 1; } }
  int nf = (int)F.size(), R = 0; for (auto& f : F) R += f.sz; int nr = ((int)d.size() - h0) / R; int S = (int)par("S", 0); // S: row length in elements (images)
  vector<U64> X; vector<double> V; X.reserve(nr * nf); double dec = par("dec", 0); // dec: decimal scaling for floats
  double hdr = h0 * 5.0 + (d.size() - h0 - nr * R) * 8.0 + 80;
  vector<int> W(nf); for (int f = 0; f < nf; f++) W[f] = F[f].sz * 8;
  for (int t = 0, p = h0; t < nr; t++) for (int f = 0; f < nf; f++) { U64 v = 0; int z = F[f].sz; for (int k = 0; k < z; k++) v |= (U64)d[p + (F[f].be ? z - 1 - k : k)] << (8 * k); p += z; U64 top = 1ull << (8 * z - 1); double val; U64 all = z == 8 ? ~0ull : (1ull << 8 * z) - 1;
      if (F[f].k == 2) { if (z == 4) { float g; U32 u = (U32)v; memcpy(&g, &u, 4); val = g; } else memcpy(&val, &v, 8); if (!(fabs(val) < 1e15)) val = 0; if (dec > 0) { ll q = llround(val * dec); v = (U64)(q + (1 << 23)); val = (double)q; W[f] = 24; } else v = v & top ? ~v & all : v | top; }
      else { if (F[f].k == 1) { val = (double)((ll)(v << (64 - 8 * z)) >> (64 - 8 * z)); v ^= top; } else val = (double)v; }
      X.push_back(v); V.push_back(val); }
  int n = (int)X.size(); vector<int> off; { string t = pars("off", ""); size_t p = 0; while (p < t.size()) { off.push_back(atoi(t.c_str() + p)); size_t c = t.find(',', p); if (c == string::npos) break; p = c + 1; } }
  if (par("gm", 0) > 0 && n) { double m = 0; for (double v : V) m += v; m = floor(m / n + 0.5); for (double& v : V) v -= m; GM = m; }
  int no = (int)off.size(); int nch = max(nf, (int)par("ch", 1)); 
  // OLS experts
  vector<OLS> ols(no ? nch : 0), ols2(no ? nch : 0); for (auto& o : ols) o.init(no, par("lam", 0.998), par("nu", 0.0005), (int)par("per", 8)); int n2 = min(no, (int)par("n2", 6)); for (auto& o : ols2) o.init(n2, par("lam2", 0.98), par("nu", 0.0005), 4);
  const int NB = 24; struct Sc { double s[NB], c[NB]; }; vector<Sc> sc(nch * 2); vector<Shape> sh(nch * 2 * 2); double unit = 1; for (auto& s : sc) for (int k = 0; k < NB; k++) { s.s[k] = ldexp(1.0, k); s.c[k] = 0; } for (auto& s : sh) s.init(par("shw", 60));
  vector<Hist> h1(nch, Hist(par("nal", 0.02), par("nbe", 2), par("hlim", 400), (int)par("fk", 12))), h2(h1), h3(h1);
  const int NC = 7, NE = 5, NI = NC + NE + 1; Auto A = makeAuto(60, 16, 4, 0.25, 0.3); int ns = (int)A.init.size(); const int HB = 24; vector<U16> tab(1 << HB, 0); vector<float> smx(NC * ns); for (int i = 0; i < NC; i++) for (int s = 0; s < ns; s++) smx[i * ns + s] = (float)A.init[s];
  int nws = nch * 64; vector<array<float, NI>> w1(nws), w2(nch * 64 * 4); for (auto& a : w1) { for (int k = 0; k < NC; k++) a[k] = (float)par("wc", 0.1); for (int k = NC; k < NC + NE; k++) a[k] = (float)par("we", 0.3); a[NI - 1] = 0; } for (auto& a : w2) a.fill(0);
  double lr = par("lr", 0.02), lrmin = par("lrmin", 0.002), smbp = par("smbp", 0.05); double cost = 0; long long nb = 0; vector<double> rs(n, 0), fcost(nf, 0); vector<double> xr(no + 1); double win = par("win", 0); int w2m = (int)par("w2m", 0); int cm = (int)par("cm", 127), em = (int)par("em", 31);
  for (int i = 0; i < n; i++) {
    int f = nf > 1 ? i % nf : S ? (i % S) % nch : i % nch; int w = W[nf > 1 ? f : 0]; U64 x = X[i]; int lag = nf > 1 ? nf : nch;
    int key = (int)par("key", -1); static unordered_map<U64, array<U64, 2>> KM; U64 kk = 0; bool useK = key >= 0 && nf > 1 && f > key; if (useK) kk = hs(X[i - f + key], f);
    U64 N = i >= lag ? X[i - lag] : 1ull << (w - 1), NN = i >= 2 * lag ? X[i - 2 * lag] : N; U64 N0_ = N; if (useK) { auto it = KM.find(kk); if (it != KM.end()) { N = it->second[0]; NN = it->second[1]; } else NN = N; KM[kk] = {X[i], it == KM.end() ? X[i] : N}; } (void)N0_; U64 Wv = i ? X[i - 1] : 0; U64 U = S && i >= S ? X[i - S] : 0; double P = 0, P2 = 0, s1 = 1, s2 = 1; int b1 = 0, b2 = 0; bool on = no > 0;
    double toV = on ? V[max(0, i - 1)] : 0; (void)toV; double act = 0;
    if (on) { double mean = 0; for (int k = 0; k < no; k++) xr[k] = i >= off[k] ? V[i - off[k]] : 0; mean = 0; int mk = min(no, (int)par("mk", 3)); if (mk > 0) { for (int k = 0; k < mk; k++) mean += xr[k]; mean /= mk; } for (int k = 0; k < no; k++) xr[k] -= mean; P = ols[f].pred(xr.data()) + mean; P2 = ols2[f].pred(xr.data()) + mean;
      for (int k = 0; k < min(no, 4); k++) if (i >= off[k]) act += fabs(rs[i - off[k]]) * (k < 2 ? 0.35 : 0.15); xr[no] = mean;
      double scf = par("scf", 1); b1 = b2 = max(0, min(NB - 1, (int)(log2(act * scf + 0.02) * 2 + 6))); auto& a = sc[f * 2]; auto& c = sc[f * 2 + 1]; s1 = a.s[b1]; if (a.c[b1] == 0) s1 = max(act, 0.5); s2 = c.s[b2]; if (c.c[b2] == 0) s2 = max(act, 0.5); }
    // map prediction into the integer domain
    bool isf = F[nf > 1 ? f : 0].k == 2 && dec == 0; auto toI = [&](double v) -> double { v += GM; if (!isf) return v + (F[nf > 1 ? f : 0].k == 1 ? ldexp(1.0, w - 1) : dec > 0 ? (double)(1 << 23) : 0.0); if (F[nf > 1 ? f : 0].sz == 4) { float g = (float)v; U32 u; memcpy(&u, &g, 4); return u >> 31 ? (double)(~u) : (double)(u | 0x80000000u); } U64 u; memcpy(&u, &v, 8); return u >> 63 ? (double)(~u) : (double)(u | (1ull << 63)); };
    double Pi = 0, Pi2 = 0, si1 = s1, si2 = s2; if (on) { Pi = toI(P); Pi2 = toI(P2); if (isf) { si1 = max(1.0, fabs(toI(P + s1) - toI(P - s1)) / 2); si2 = max(1.0, fabs(toI(P2 + s2) - toI(P2 - s2)) / 2); } }
    h1[f].prep(); h2[f].prep(); LL lin = (LL)2 * N - NN; LL mx = (LL)1 << w; if (lin < 0) lin = 0; if (lin >= mx) lin = mx - 1; LL opi = (LL)llround(max(0.0, min(ldexp(1.0, w) - 1, Pi))); if (on) h3[f].prep();
    U64 ch[NC]; int q = 0; ch[q++] = hs(f, 1); ch[q++] = hs(hs(f, 2), N); ch[q++] = hs(hs(f, 3), Wv); ch[q++] = hs(hs(hs(f, 4), N), NN); ch[q++] = hs(hs(hs(f, 5), N >> max(0, w - 8)), Wv); ch[q++] = S ? hs(hs(hs(f, 6), U >> max(0, w - 6)), N >> max(0, w - 6)) : hs(hs(hs(f, 6), N), Wv); ch[q++] = on ? hs(hs(hs(f, 7), (U64)(opi >> max(0, w - 8))), b1 / 2) : hs(hs(f, 7), N - NN);
    LL lo = 0; double c0 = cost; double fl[NE], fh[NE], fm[NE]; for (int e = 0; e < NE; e++) { fl[e] = 0; fh[e] = 0; } 
    auto EV = [&](int e, LL v) -> double { switch (e) { case 0: return h1[f].F(v - (LL)N); case 1: return h2[f].F(v - lin); case 2: return on ? sh[f * 4 + 0].F(((double)v - 0.5 - Pi) / si1) : 0; case 3: return on ? sh[f * 4 + 1].F(((double)v - 0.5 - Pi2) / si2) : 0; default: return on ? h3[f].F(v - opi) : 0; } };
    for (int e = 0; e < NE; e++) { fl[e] = EV(e, 0); fh[e] = EV(e, mx); }
    int wbits = w; LL bs = 0; int kwx = 0;
    if (win > 0 && on) { double sc_ = si1 * win; int kw = 1; while (kw < w - 1 && ldexp(1.0, kw) < sc_) kw++; if (kw < w - 1) { bs = opi - ((LL)1 << (kw - 1)); if (bs < 0) bs = 0; if (bs + ((LL)1 << kw) > mx) bs = mx - ((LL)1 << kw); bool in = (LL)x >= bs && (LL)x < bs + ((LL)1 << kw); static double pin = 0.999; cost += -log2(in ? pin : 1 - pin); nb++; pin += (in - pin) * 0.005; pin = min(0.9999, max(0.5, pin));
        if (in) { wbits = kw; lo = bs; for (int e = 0; e < NE; e++) { fl[e] = EV(e, bs); fh[e] = EV(e, bs + ((LL)1 << kw)); } kwx = 1; } else bs = 0; } }
    for (int bit = wbits - 1; bit >= 0; bit--) { int y = (int)(((LL)x - bs) >> bit & 1); LL mid = lo + ((LL)1 << bit); float xi[NI]; int st[NC]; U32 ix[NC]; U64 pre = (U64)(mid >> bit) | (U64)(w - bit) << 56;
      for (int k = 0; k < NC; k++) { ix[k] = (U32)(hs(ch[k], pre) >> (64 - HB)); st[k] = tab[ix[k]]; xi[k] = (st[k] && (cm >> k & 1)) ? smx[k * ns + st[k]] : 0.f; }
      for (int e = 0; e < NE; e++) { xi[NC + e] = 0; if (!(em >> e & 1) || (e >= 2 && !on)) continue; fm[e] = EV(e, mid); double a = fm[e] - fl[e], b = fh[e] - fm[e]; double c = e == 2 ? Pi : e == 3 ? Pi2 : e == 0 ? (double)N : e == 1 ? (double)lin : (double)opi; double p = a + b > 1e-9 ? b / (a + b) : c >= (double)mid ? 0.98 : 0.02; p = max(0.0005, min(0.9995, p)); xi[NC + e] = (float)stretch(p); }
      xi[NI - 1] = 0.3f; int rel = on ? max(0, min(7, (int)(bit - log2(si1 + 0.01) + 3))) : 0; int k1 = f * 64 + (kwx ? 63 - (wbits - 1 - bit) : bit); int k2 = w2m == 0 ? (f * 64 + rel * 8 + min(7, w - 1 - bit)) * 4 : w2m == 1 ? 0 : w2m == 2 ? (f * 64 + rel * 8) * 4 : (f * 64) * 4; auto& a = w1[k1]; auto& b = w2[k2]; double dt = 0; for (int k = 0; k < NI; k++) dt += (a[k] + (w2m == 1 ? 0.f : b[k])) * xi[k]; dt = max(-11.0, min(11.0, dt)); double p = squash(dt); p = max(1 / 65536.0, min(1 - 1 / 65536.0, p)); cost += -log2(y ? p : 1 - p); nb++;
      double e = y - p, g = e * max(lrmin, lr / (1 + nb * 0.0001)); for (int k = 0; k < NI; k++) { a[k] += (float)(g * xi[k]); b[k] += (float)(g * xi[k]); }
      for (int k = 0; k < NC; k++) { tab[ix[k]] = A.nx[y][st[k]]; if (st[k]) smx[k * ns + st[k]] += (float)(smbp * e); }
      if (y) { lo = mid; for (int e = 0; e < NE; e++) fl[e] = fm[e]; } else for (int e = 0; e < NE; e++) fh[e] = fm[e]; }
    fcost[nf > 1 ? f : 0] += cost - c0;
    h1[f].add((ll)((LL)x - (LL)N)); h2[f].add((ll)((LL)x - lin)); if (on) { h3[f].add((ll)((LL)x - opi)); double r = V[i] - P, r2 = V[i] - P2; rs[i] = r; auto& a = sc[f * 2]; auto& c = sc[f * 2 + 1]; double lm = par("slim", 100); auto us = [&](Sc& q, int b, double v) { q.s[b] = q.c[b] == 0 ? fabs(v) * 0.7 + act * 0.3 + 1e-9 : q.s[b] + (fabs(v) - q.s[b]) / min(lm, q.c[b] + 1.5); q.c[b]++; if (!isf) q.s[b] = max(q.s[b], 0.2); }; double hl = par("shlim", 4000); sh[f * 4].add(((double)x - Pi) / si1, hl); sh[f * 4 + 1].add(((double)x - Pi2) / si2, hl); us(a, b1, r); us(c, b2, r2); ols[f].upd(xr.data(), V[i] - xr[no]); if (i % (int)par("sub", 1) == 0) ols2[f].upd(xr.data(), V[i] - xr[no]); }
  }
  double tot = (cost + hdr) / 8; printf("%-26s %7zu -> %9.1f  %.2f%%  dec/byte %.2f ", file.substr(file.rfind('/') + 1).c_str(), d.size(), tot, 100 * tot / d.size(), nb / (double)d.size()); if (nf > 1) for (int f = 0; f < nf; f++) printf(" f%d:%.2f", f, fcost[f] / nr); printf("\n");
}
