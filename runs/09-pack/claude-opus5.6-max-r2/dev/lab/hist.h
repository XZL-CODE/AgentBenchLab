// 逐字节维护的上下文信息，以及所有候选上下文的定义。Python 版只移植最终选中的那些。
#pragma once
#include <bits/stdc++.h>
using namespace std;
typedef uint8_t U8; typedef uint16_t U16; typedef uint32_t U32; typedef uint64_t U64;
static inline U64 H(U64 a,U64 b){ U64 x=(a+0x9E3779B97F4A7C15ull)*0xBF58476D1CE4E5B9ull ^ (b+0x632BE59BD9B4E019ull)*0x94D049BB133111EBull; x^=x>>29; x*=0xD6E8FEB86659FD93ull; x^=x>>32; return x; }
template<class...T> static inline U64 HH(U64 a,T...r){ U64 h=a; ((h=H(h,(U64)r)),...); return h; }
struct NumBins{ vector<double> e; NumBins(){ for(int i=0;i<=16;i++) e.push_back(i); while(e.back()<4e9) e.push_back(floor(e.back()*1.25)); } int pos(double a)const{ return upper_bound(e.begin(),e.end(),a)-e.begin()-1; } };
static const NumBins NB; static double NA0=0.5,NA1=1.0; static double NK0=0.6,NK1=0.15,NK2=0.05,NPR=2.0,NDEC=0.0;
struct NumCol{ vector<double> ek,ec{0},en; double N=0,n1=0; vector<double> c,cum; int B; double seen=0; // 以 0 为中心的差值直方图：下标 B+k 表示第 k 档正差值，B-k 表示负差值
  NumCol(){ B=NB.e.size()-1; c.assign(2*B+1,0); double t=0; for(int k=0;k<B;k++){ double w=NB.e[k+1]-NB.e[k]; double m=k<=16?1.0/(1.5+k):0.2; (void)w; c[B+k]=m; c[B-k]=m; } for(double v:c)t+=v; for(double&v:c) v*=NPR/t; recum(); }
  void recum(){ cum.assign(c.size()+1,0); for(size_t i=0;i<c.size();i++) cum[i+1]=cum[i]+c[i]; }
  double cdf(double x)const{ double u=min(1.0,(NA1*n1+NA0)/(N+NA0)); int q=lower_bound(ek.begin(),ek.end(),x)-ek.begin(); return (N>0?(1-u)*ec[q]/N:0)+u*scdf(x)/cum.back(); }
  double scdf(double x)const{ // P(差值 < x)，x 为整数
    if(x>=1){ int k=NB.pos(x); if(k>=B) return cum.back(); double f=(x-NB.e[k])/(NB.e[k+1]-NB.e[k]); return cum[B+k]+c[B+k]*f; } double a=1-x; // x<=0: 1 - P(差值>=x) => 对称处理：P(d<x)=P(-d>-x)=P(-d>=1-x)
    int k=NB.pos(a); if(k>=B) return 0; double f=(a-NB.e[k])/(NB.e[k+1]-NB.e[k]); return cum[B-k+1]-c[B-k]*f; }
  void add(double d){ { int q=lower_bound(ek.begin(),ek.end(),d)-ek.begin(); if(q<(int)ek.size()&&ek[q]==d){ if(en[q]==1) n1-=1; en[q]+=1; } else { n1+=1; ek.insert(ek.begin()+q,d); en.insert(en.begin()+q,1); } N+=1; ec.assign(ek.size()+1,0); for(size_t i=0;i<ek.size();i++) ec[i+1]=ec[i]+en[i]; }
    int k=min(NB.pos(fabs(d)),B-1); int j=d>=0?B+k:B-k; if(NDEC>0) for(double&v:c) v*=1-NDEC; auto up=[&](int q,double w){ if(q>=0&&q<(int)c.size()) c[q]+=w; }; up(j,NK0); up(j-1,NK1); up(j+1,NK1); up(j-2,NK2); up(j+2,NK2); recum(); seen++; } };
struct NumEx{ unordered_map<U64,NumCol> cols; bool on=false; double R; int L,k; bool fixed; int term; double Pv; int j; bool dot,neg; int nd; NumCol*col=nullptr; float w[256]; bool rneg;
  void start(const U8*b,int r,int lim,U64 key){ on=false; if(r<0) return; int q=r; rneg=false; if(b[q]=='-'){ rneg=true; q++; } if(q>=lim||b[q]<'0'||b[q]>'9') return; int s0=q; double v=0; int n=0; k=0; bool dt=false; while(q<lim&&n<16){ int c=b[q]; if(c>='0'&&c<='9'){ v=v*10+c-48; n++; if(dt)k++; } else if(c=='.'&&!dt&&q+1<lim&&b[q+1]>='0'&&b[q+1]<='9') dt=true; else break; q++; } if(q>=lim||n>=15) return; term=b[q]; R=rneg?-v:v; L=n; fixed=(b[s0]=='0'&&n>1&&n>k+1); on=true; Pv=0;j=0;dot=neg=false; col=&cols[key]; }
  double mass(double lo,double hi)const{ // 绝对值区间 [lo,hi] 对应的概率质量
    if(neg) return max(0.0,col->cdf(-lo-R+1)-col->cdf(-hi-R)); return max(0.0,col->cdf(hi-R+1)-col->cdf(lo-R)); }
  void dist(){ // 下一个字符的分布，写到 w
    memset(w,0,sizeof w); if(!on) return; if(j==0&&!neg&&!dot){ double m=col->cdf(-R); if(!fixed&&m>0) w['-']+=m; }
    for(int n=max(1,max(k+1,L-1));n<=L+1;n++){ if(fixed&&n!=L) continue; if(j>n) continue; if(k>0&&!dot&&j==n-k){ double u=1; for(int z=j;z<n;z++)u*=10; w['.']+=mass(Pv*u,Pv*u+u-1); continue; } if(j==n){ if(k==0||dot) w[term]+=mass(Pv,Pv); continue; } double u=1; for(int z=j+1;z<n;z++)u*=10; for(int d=0;d<10;d++){ if(j==0&&d==0&&!fixed&&n>k+1) continue; double lo=(Pv*10+d)*u; w['0'+d]+=mass(lo,lo+u-1); } } }
  void feed(int c){ if(!on) return; if(c>='0'&&c<='9'){ Pv=Pv*10+c-48; j++; if(j>15) on=false; } else if(c=='.'&&!dot&&k>0) dot=true; else if(c=='-'&&j==0&&!neg) neg=true; else { if(j>0&&(k==0||dot)){ double v=neg?-Pv:Pv; col->add(v-R); } on=false; } } };
struct Hist{
  const U8*b; int n,i; U64 c8,c16; U64 w,w1,w2,w3; int ls,pls,ppls; U64 fh,pf,pf2; int fi,fs; int indent; U64 fmt,fmt2; int rlen; U64 tok,tk1,tk2,tk3; int ts;
  int ref,rstate,rd,rk; unordered_map<U64,int> fmap; U64 pun; U64 fc; int fclen,lastk; U64 uc,u1,u2,u3,u4; int u8need; U64 lpun; int npun; U64 slotv; unordered_map<U64,U64> slot; U64 slotkey; int ind1[256]; vector<U32> ind2; U64 key; U64 firstw; U64 lfw; U64 numv; int instr; U64 skey;
  U64 linehash; int xref,xstate,xd; int cref,cstate,cd; bool talpha,tk1a; unordered_map<U64,int> kmap; NumEx nx1,nx2,nx3; U64 nf; int sincealpha; U64 lastalpha; int nw; U64 sw; int wl; int sn,cm,cp; unordered_set<U64> dict; unordered_map<U64,U32> I[8]; U32 iv[8]; U64 ik[8]; bool known; int lastp1; static inline int WP=1;
  void init(const U8*d,int nn,int R){ b=d;n=nn;i=0;c8=c16=0;w=w1=w2=w3=0;ls=0;pls=ppls=-1;fh=pf=pf2=0;fi=0;fs=0;indent=0;fmt=fmt2=0;rlen=R;tok=tk1=tk2=tk3=0;ts=0;ref=-1;rstate=3;rd=0;rk=0;fmap.clear();pun=0;fc=0;fclen=0;lastk=0;uc=u1=u2=u3=u4=0;u8need=0;lpun=0;npun=0;slot.clear();slotv=0;slotkey=0;memset(ind1,0,sizeof ind1);ind2.assign(65536,0);key=0;firstw=0;lfw=0;numv=0;instr=0;skey=0;linehash=0;xref=-1;xstate=3;xd=0;cref=-1;cstate=3;cd=0;talpha=tk1a=false;kmap.clear();nx1=NumEx();nx2=NumEx();nx3=NumEx();nf=0;sincealpha=0;lastalpha=0;nw=0;sw=0;wl=0;sn=cm=cp=0;dict.clear();for(auto&q:I)q.clear();memset(iv,0,sizeof iv);memset(ik,0,sizeof ik);known=false;lastp1=0;}
  static int cls(int c){ if(c>='0'&&c<='9')return 1; if(c>='a'&&c<='z')return 2; if(c>='A'&&c<='Z')return 3; if(c>=128)return 4; if(c==' ')return 5; if(c=='\n')return 6; return 7; }
  static bool isd(int c){ return c==','||c=='\t'||c==' '||c=='|'||c==';'||c=='"'||c==':'||c=='='||c=='/'||c=='\n'||c=='('||c==')'||c=='['||c==']'||c=='<'||c=='>'||c=='&'||c=='?'||c=='{'||c=='}'||c=='\''; }
  static int cl(int v,int m){ return v>m?m:v<-m?-m:v; }
  void add(int c){
    int k=cls(c); int c1=c8&255,c2=(c8>>8)&255;
    ind1[c1]=(ind1[c1]<<8|c)&0xffffff; ind2[c1|c2<<8]=(ind2[c1|c2<<8]<<8|c)&0xffff;
    c16=(c16<<8)|(c8>>56); c8=(c8<<8)|c;
    if(k==2||k==3||k==4){ w=H(w,(k==3)?c+32:c); wl++; }
    else if(w){ dict.insert(w); w3=w2;w2=w1;w1=w;w=0;wl=0; nw++; sn++; }
    if(k>=5&&c!=' '){ if(c==','||c==';'||c==':') cm++; else { sn=0; cm=0; } }
    if(k<=4){ if(k>1) talpha=true; tok=H(tok,c); if(k==1) numv=numv*10+c-48; } else { sincealpha++; if(tok){ tk1a=talpha; if(talpha){ lastalpha=tok; sincealpha=0; } talpha=false; tk3=tk2;tk2=tk1;tk1=tok; if(!firstw) firstw=tok; } tok=0; numv=0; ts=i+1; pun=(pun<<8)|c; npun++; }
    int kk=k==7?8+(c&7):k; fmt2=(fmt2<<4)|(fmt>>60); fmt=(fmt<<4)|kk;
    if(k!=lastk||k>=5){ fc=(fc<<4)|kk; fclen=1; } else fclen++; lastk=k;
    bool d=isd(c);
    for(int z=0;z<8;z++){ U32&v=I[z][ik[z]]; v=(v<<8)|c; }
    int pos=i; i=pos+1; nx1.feed(c); nx2.feed(c); nx3.feed(c);
    linehash=H(linehash,c);
    if(c=='\n'){ ppls=pls;pls=ls;ls=i;fi=0;pf2=pf;pf=fh;fh=0;fs=i;indent=0; lfw=firstw; firstw=0; linehash=0; nw=0; }
    else { if(c==' '&&pos-ls==indent) indent++; if(d){ fi++;pf2=pf;pf=H(fh,c);fh=0;fs=i; } else fh=H(fh,c); }
    if(c<128){ u4=u3;u3=u2;u2=u1;u1=c;uc=0;u8need=0; }
    else if(c>=192){ uc=c; u8need=c>=240?3:c>=224?2:1; }
    else { uc=(uc<<8)|c; if(u8need>0&&--u8need==0){ u4=u3;u3=u2;u2=u1;u1=uc;uc=0; cp++;
        U64 v=u1; bool wp=(v>=0xe38080&&v<=0xe380bf)||(v>=0xefbc81&&v<=0xefbc8f)||(v>=0xefbc9a&&v<=0xefbca0)||(v>=0xe28090&&v<=0xe280a7);
        if(wp&&WP){ dict.insert(w); w3=w2;w2=w1;w1=w;w=0;wl=0; tk3=tk2;tk2=tk1;tk1=tok;tok=0; ts=i; pun=(pun<<8)|(v&255); bool stop=v==0xe38082||v==0xefbc9f||v==0xefbc81; if(stop){cm=0;} else cm++; sn=0; cp=0; lastp1=v&255; } } }
    if(k>=5){ cp=0; lastp1=c; }
    known=w&&dict.count(w);
    // 槽位：最近 3 个标点决定的位置上，上次出现的记号
    if(k>=5){ slot[slotkey]=tk1; slotkey=H(pun&0xffffff,fi); auto it=slot.find(slotkey); slotv=it==slot.end()?0:it->second; }
    // 参照行指针 A：按 (字段号, 上一字段) 找参照；失配后在下一个相同分隔符处重新对齐
    step(ref,rstate,rd,c,d,pos);
    if(d){ if(c=='\n'){ ref=pls; rstate=0; rd=0; }
      else { U64 q=HH(fi,pf); auto it=fmap.find(q); if(it!=fmap.end()&&(fi<=2||rstate>=2)){ ref=it->second; rstate=0; rd=0; } fmap[q]=i; } }
    // 参照行指针 B：始终是上一行，按分隔符对齐
    step(xref,xstate,xd,c,d,pos); if(c=='\n'){ xref=pls; xstate=0; xd=0; }
    // 参照指针 C：上一个含字母的记号 + 标点决定键；同键上次出现的位置就是参照
    step(cref,cstate,cd,c,d,pos); if(c=='\n'){ cref=pls; cstate=0; cd=0; }
    if(k>=5&&sincealpha<=3&&lastalpha){ U64 q=HH(lastalpha,pun&((1ull<<(8*(sincealpha+1)))-1),sincealpha); auto it=kmap.find(q); if(it!=kmap.end()&&c!='\n'){ cref=it->second; cstate=0; cd=0; } kmap[q]=i; }
    // 上一行里“下一个字段”的内容，作为判断本字段是否变化的线索
    if(k>=5){ nf=0; if(xref>=0&&xstate==0){ int q=xref; while(q<pos&&!isd(b[q])) q++; q++; int z=0; while(q<pos&&!isd(b[q])&&z<24){ nf=H(nf,b[q]); q++; z++; } } }
    // 数值专家：上一字节不是字母数字时，看参照处是不是一个数
    if(k>=5&&c!='.'&&c!='-'){ if(!nx1.on||nx1.j==0) { auto nm=[](int c){return c==':'||c=='=';}; bool named=sincealpha<=3&&lastalpha&&(nm(pun&255)||nm(pun>>8&255)||nm(pun>>16&255)); nx1.start(b,cstate==0?cref:-1,i,named?HH(2,lastalpha,sincealpha):HH(1,fi)); } if(!nx2.on||nx2.j==0) nx2.start(b,cstate==0?cref:-1,i,HH(2,lastalpha,sincealpha)); if(!nx3.on||nx3.j==0) nx3.start(b,xstate==0?xref:-1,i,HH(3,fi,nf)); }
      ik[0]=HH(1,w); ik[1]=HH(2,w,w1); ik[2]=HH(3,c8&0xffffff); ik[3]=HH(4,c8&0xffffffff); ik[4]=HH(5,pun&0xffffff,i-ts); ik[5]=HH(6,fc&0xffffffffull,fclen); ik[6]=HH(7,tok,pun&0xffff); ik[7]=HH(8,u1,uc); for(int z=0;z<8;z++){ auto it=I[z].find(ik[z]); iv[z]=it==I[z].end()?0:it->second; }
  }
  void step(int&r,int&st,int&dd,int c,bool d,int pos){
    if(r<0){ st=3; return; }
    if(st==0){ if(b[r]==c){ r++; return; } st=1; dd=cl((int)c-(int)b[r],3); if(dd==0)dd=3; }
    else if(st==1&&!d){ dd=(dd&0xff)|0; }
    if(st==1){ if(d){ int q=r; while(q<pos&&b[q]!=c&&b[q]!='\n') q++; if(q<pos&&b[q]==c){ r=q+1; st=0; dd=0; } else st=2; }
      else if(!isd(b[r])&&r<pos) r++; }
  }
  int above(int k=0)const{ if(pls<0) return 0; int p=pls+(i-ls)+k; return p<ls&&p>=0?b[p]:10; }
  int above2(int k=0)const{ if(ppls<0) return 0; int p=ppls+(i-ls)+k; return p<pls&&p>=0?b[p]:10; }
  int at(int k)const{ return k>0&&i-k>=0?b[i-k]:0; }
  int e(int k=0)const{ return ref>=0&&ref+k<i?b[ref+k]:0; }
  int y(int k=0)const{ return cref>=0&&cref+k<i?b[cref+k]:0; }
  int x(int k=0)const{ return xref>=0&&xref+k<i?b[xref+k]:0; }
};
typedef function<U64(const Hist&)> CF;
static map<string,CF>& pool(){ static map<string,CF> M; if(!M.empty()) return M;
#define C(name,...) M[name]=[](const Hist&h)->U64{ U64 c=h.c8; int c1=c&255; (void)c;(void)c1; return __VA_ARGS__; }
  for(int k=0;k<=8;k++) M["o"+to_string(k)]=[k](const Hist&h)->U64{ return k>=8?h.c8:(h.c8&((1ull<<(8*k))-1)); };
  C("o10",HH(c,h.c16&0xffff)); C("o12",HH(c,h.c16&0xffffffff)); C("o16",HH(c,h.c16));
  C("w",HH(h.w,h.w?0:c1)); C("ww",HH(h.w,h.w1,h.w?0:c1)); C("www",HH(h.w,h.w1,h.w2,h.w?0:c1)); C("wxw",HH(h.w,h.w2,h.w?0:c1));
  C("w0",h.w); C("wn",HH(h.wl,c1)); C("wnn",HH(h.wl,c&0xffff));
  C("t",HH(h.tok,c1)); C("tt",HH(h.tok,h.tk1,c1)); C("ttt",HH(h.tok,h.tk1,h.tk2,c1)); C("txt",HH(h.tok,h.tk2,c1)); C("txxt",HH(h.tok,h.tk3,c1));
  C("col",h.i-h.ls); C("cola",HH(h.i-h.ls,h.above())); C("a1",HH(h.above(),c1)); C("a2",HH(h.above(),h.above(1),c1)); C("a3",HH(h.above(),h.above(1),c&0xffff)); C("aa",HH(h.above(),h.above2(),h.i-h.ls)); C("aa1",HH(h.above(),h.above2(),c1)); C("ab",HH(h.above(),h.above(1),h.above(-1)));
  C("colc",HH(h.i-h.ls,c1));
  C("f",HH(h.fi,h.fh)); C("ff",HH(h.fi,h.fh,h.pf)); C("fff",HH(h.fi,h.fh,h.pf,h.pf2)); C("fx",HH(h.fi,h.fh,h.pf2)); C("f0",HH(h.fh,h.pf)); C("fp",HH(h.fi,h.i-h.fs,c1)); C("fp0",HH(h.fi,h.i-h.fs)); C("fp2",HH(h.fi,h.i-h.fs,c&0xffff));
  C("s2",(c>>8)&0xffff); C("s3",(c>>8)&0xffffff); C("s13",c&0xff00ff); C("s4",(c>>16)&0xffff); C("s24",(c>>8)&0xff); C("s34",(c>>16)&0xffffff); C("s5",(c>>24)&0xffff); C("s14",c&0xff0000ff); C("sh",c&0xf0f0f0f0f0f0ull);
  for(int k=2;k<=16;k++) M["fm"+to_string(k)]=[k](const Hist&h)->U64{ return h.fmt&(k>=16?~0ull:((1ull<<(4*k))-1)); };
  C("fm20",HH(h.fmt,h.fmt2&0xffff)); C("fm24",HH(h.fmt,h.fmt2&0xffffffff)); C("fm32",HH(h.fmt,h.fmt2));
  C("fm41",HH(h.fmt&0xffff,c1)); C("fm61",HH(h.fmt&0xffffff,c1)); C("fm81",HH(h.fmt&0xffffffffull,c1)); C("fm121",HH(h.fmt&0xffffffffffffull,c1)); C("fm161",HH(h.fmt,c1)); C("fm82",HH(h.fmt&0xffffffffull,c&0xffff)); C("fm122",HH(h.fmt&0xffffffffffffull,c&0xffff));
  for(int k=2;k<=16;k+=2) M["fc"+to_string(k)]=[k](const Hist&h)->U64{ return HH(h.fc&(k>=16?~0ull:((1ull<<(4*k))-1)),h.fclen); };
  C("fcw4",HH(h.fc&0xffff,h.tok)); C("fcw8",HH(h.fc&0xffffffffull,h.tok)); C("fcw12",HH(h.fc&0xffffffffffffull,h.tok)); C("fc81",HH(h.fc&0xffffffffull,h.fclen,c1)); C("fc121",HH(h.fc&0xffffffffffffull,h.fclen,c1));
  C("p2",HH(h.pun&0xffff,h.i-h.ts)); C("p3",HH(h.pun&0xffffff,h.i-h.ts)); C("p4",HH(h.pun&0xffffffffull,h.i-h.ts)); C("p6",HH(h.pun&0xffffffffffffull,h.i-h.ts)); C("p8",HH(h.pun,h.i-h.ts));
  C("p2t",HH(h.pun&0xffff,h.tok)); C("p3t",HH(h.pun&0xffffff,h.tok)); C("p4t",HH(h.pun&0xffffffffull,h.tok)); C("p6t",HH(h.pun&0xffffffffffffull,h.tok)); C("p8t",HH(h.pun,h.tok));
  C("p31",HH(h.pun&0xffffff,h.i-h.ts,c1)); C("p41",HH(h.pun&0xffffffffull,h.i-h.ts,c1)); C("p1w",HH(h.pun&0xff,h.w,c1));C("p2w",HH(h.pun&0xffff,h.w,c1));
  C("sl",HH(h.slotkey,h.slotv,h.tok)); C("sl1",HH(h.slotkey,h.tok)); C("sl2",HH(h.slotv,h.tok,c1)); 
  C("ind",HH(h.indent,h.i-h.ls==h.indent,c1)); C("ind2",HH(h.indent,h.lfw,h.i-h.ls==h.indent?1:0,h.tok,c1)); C("lf",HH(h.firstw,h.tok,c1)); C("lft",HH(h.firstw,h.fi,h.tok,c1)); C("lfp",HH(h.lfw,h.linehash)); C("lh",HH(h.linehash,h.indent)); C("nw",HH(h.nw,h.w,c1));
  C("u0",h.uc); C("u1",HH(h.uc,h.u1)); C("u2",HH(h.uc,h.u1,h.u2)); C("u3",HH(h.uc,h.u1,h.u2,h.u3)); C("u4",HH(h.uc,h.u1,h.u2,h.u3,h.u4)); C("ux",HH(h.uc,h.u2)); C("ux3",HH(h.uc,h.u2,h.u3));
  C("r1",HH(h.rstate,h.rd,h.e(),h.e(1))); C("r2",HH(h.rstate,h.rd,h.e(),h.e(1),c1)); C("r3",HH(h.rstate,h.rd,h.fi,h.e(),h.e(1))); C("r4",HH(h.rstate,h.rd,h.fi,h.e())); C("r5",HH(h.rstate,h.rd,h.e(),h.fi,c1)); C("r6",HH(h.rstate,h.rd,h.e(),h.e(1),h.e(2),h.fi)); C("r7",HH(h.rstate,h.rd,h.e(),c1)); C("r8",HH(h.rstate,h.rd,h.e(),c&0xffff));
  C("x1",HH(h.xstate,h.xd,h.x(),h.x(1))); C("x2",HH(h.xstate,h.xd,h.x(),h.x(1),c1)); C("x3",HH(h.xstate,h.xd,h.fi,h.x(),h.x(1))); C("x4",HH(h.xstate,h.xd,h.fi,h.x())); C("x5",HH(h.xstate,h.xd,h.fi,h.x(),c1));
  C("q1",HH(h.cstate,h.cd,h.y(),h.y(1))); C("q2",HH(h.cstate,h.cd,h.y(),h.y(1),c1)); C("q3",HH(h.cstate,h.cd,h.fi,h.y(),h.y(1))); C("q4",HH(h.cstate,h.cd,h.fi,h.y())); C("q5",HH(h.cstate,h.cd,h.fi,h.y(),c1)); C("q6",HH(h.cstate,h.cd,h.y(),h.y(1),h.y(2),h.fi)); C("q7",HH(h.cstate,h.cd,h.y(),c1)); C("q8",HH(h.cstate,h.cd,h.y(),c&0xffff)); C("q9",HH(h.cstate,h.cd,h.y(),h.lastalpha,h.sincealpha));
  C("k1",HH(h.lastalpha,h.sincealpha,h.i-h.ts)); C("k2",HH(h.lastalpha,h.sincealpha,h.tok)); C("k3",HH(h.lastalpha,h.sincealpha,h.i-h.ts,c1)); C("k4",HH(h.lastalpha,h.pun&0xffff,h.i-h.ts));
  C("nf1",HH(h.nf,h.fi,h.tok,h.x())); C("nf2",HH(h.nf,h.tok,c1)); C("sl3",HH(h.slotkey,h.slotv,h.i-h.ts,c1));
  C("h1",HH(min(h.sn,31),h.known,h.cm>0,h.w!=0)); C("h2",HH(min(h.sn,31),h.known)); C("h3",HH(min(h.sn,31),h.known,c1)); C("h4",HH(min(h.cp,40),h.lastp1,h.uc)); C("h5",HH(min(h.cp,40),h.uc,h.cm)); C("h6",HH(min(h.cp,40),h.uc)); C("h7",HH(h.known,h.sn,h.cm,c1)); C("h8",HH(h.known,c1,h.wl)); C("h9",HH(min(h.cp,40),h.uc,h.u1));
  { static const char*NM[8]={"w","ww","o3","o4","p3","fc","tk","u1"}; for(int z=0;z<8;z++){ string nm=NM[z]; M["I1"+nm]=[z](const Hist&h)->U64{ return h.iv[z]&0xff; }; M["I2"+nm]=[z](const Hist&h)->U64{ return h.iv[z]&0xffff; }; M["I3"+nm]=[z](const Hist&h)->U64{ return h.iv[z]&0xffffff; }; M["J2"+nm]=[z](const Hist&h)->U64{ return HH(h.iv[z]&0xffff,h.c8&255); }; } M["Iww3"]=[](const Hist&h)->U64{ return HH(h.iv[0]&0xff,h.iv[1]&0xff); }; M["Iwo"]=[](const Hist&h)->U64{ return HH(h.iv[1]&0xff,h.iv[2]&0xff,h.iv[0]&0xff); }; M["Iwp"]=[](const Hist&h)->U64{ return HH(h.iv[0]&0xff,h.iv[4]&0xff); }; M["Iwt"]=[](const Hist&h)->U64{ return HH(h.iv[0]&0xff,h.iv[6]&0xff); }; }
  C("rx",HH(h.rstate,h.rd,h.xstate,h.xd,h.e(),h.x()));
  C("i1",HH(h.ind1[c1],0)); C("i2",HH(h.ind1[c1]&0xffff,c1)); C("i3",HH(h.ind2[c&0xffff],c1)); C("i4",HH(h.ind2[c&0xffff],0)); C("i5",HH(h.ind1[c1]&0xff,c&0xffff));
  C("ch",HH(c1>>4,(c>>8)&0xff)); C("lm3",HH(c&0xe0e0e0ull)); C("lm5",HH(c&0xe0e0e0e0e0ull));
  C("b0",h.i%h.rlen); C("b1",HH(h.i%h.rlen,h.at(h.rlen))); C("b2",HH(h.at(h.rlen),c1)); C("b3",HH(h.i%h.rlen,h.at(h.rlen),c1)); C("b4",HH(h.at(h.rlen),h.at(2*h.rlen))); C("b5",HH(h.i%h.rlen,c1)); C("b6",(U8)(h.at(h.rlen)+h.at(1)-h.at(h.rlen+1))); C("b7",HH((U8)(h.at(h.rlen)*2-h.at(2*h.rlen)),h.i%h.rlen)); C("b8",HH(h.i%h.rlen,c&0xffff)); C("b9",HH(h.at(h.rlen),c1,h.at(h.rlen-1))); C("b10",HH(h.at(h.rlen),h.at(2*h.rlen),h.i%h.rlen)); C("b11",HH(h.at(h.rlen),h.at(h.rlen+1),c1)); C("b12",HH((U8)(h.at(h.rlen)+h.at(1)-h.at(h.rlen+1)),h.i%h.rlen)); C("b13",HH(h.at(h.rlen),c&0xffff));
  // 16 位小端/波形类
  C("g1",(U16)(h.at(2)|h.at(1)<<8)); C("g2",HH((U8)(2*c1-h.at(2)))); C("g3",HH((U8)(2*h.at(2)-h.at(4)),h.i&1)); C("g4",HH(h.i&1,h.at(2),c1)); C("g5",HH(h.i&3,h.at(4))); C("g6",HH(h.i&3,h.at(4),c1)); C("g7",HH(h.i&3,h.at(4),h.at(8))); C("g8",HH(h.i&3,c1)); C("g9",HH(h.i&3,c&0xffff));
  return M; }
#undef C
