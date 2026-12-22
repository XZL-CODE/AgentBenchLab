// 二进制专家：以“参照字节 + 进位”为中心学习差值直方图，直接给出下一字节的分布。每个专家输出逐判决的 P(1)。
#pragma once
#include "hist.h"
static double BPK=0.15,BPK2=0.05,BDEC=0.005,BPRI=1.0,BSC=12;
struct DHist{ float h[256]; float tot; void init(){ tot=0; for(int d=0;d<256;d++){ int a=min(d,256-d); h[d]=BPRI*(0.02+exp(-a/BSC))/ (1.0); tot+=h[d]; } double s=BPRI*3/tot; tot=0; for(float&v:h){ v*=s; tot+=v; } }
  void add(int d){ float g=1-BDEC; if(tot>1/BDEC){ for(float&v:h) v*=g; tot*=g; } h[d]+=1; h[(d+1)&255]+=BPK; h[(d-1)&255]+=BPK; h[(d+2)&255]+=BPK2; h[(d-2)&255]+=BPK2; tot+=1+2*BPK+2*BPK2; } };
static inline int dcls(int d){ if(d==0) return 0; int s=d<128?d:256-d; int q=s<4?1:s<32?2:3; return d<128?q:q+3; }
// 从直方图算出 8 个二元判决的概率
static vector<array<int,3>> SPAN; static vector<U8> BPATH[256]; static const int MAXD=20;
static void probs(const DHist&H,int ref,int c,float*out){ for(size_t k=0;k<BPATH[c].size();k++){ auto&r=SPAN[BPATH[c][k]]; double a=0,b=0; for(int v=r[0];v<r[1];v++) a+=H.h[(v-ref)&255]; for(int v=r[1];v<r[2];v++) b+=H.h[(v-ref)&255]; { double t=(a+b)*2e-4+1e-9; out[k]=(b+t)/(a+b+2*t); } } }
struct BinInfo{ int R1=0,R2=0; };
static double LTH=0; static int LINR=0;
static BinInfo detectLags(const vector<U8>&d){ // R1：最佳短周期；R2：在 R1 之外的最佳长周期（行距）
  int n=d.size(); BinInfo B; if(n<32) return B; int M=min(n/3,2048); vector<double> sc(M+1,0); const int WN=12,WL=384; vector<int> pos; if(n<=WN*WL+M) for(int i=M;i<n;i++) pos.push_back(i); else for(int w=0;w<WN;w++){ int st=M+(long)(n-M-WL)*w/(WN-1); for(int i=st;i<st+WL;i++) pos.push_back(i); }
  for(int r=1;r<=M;r++){ double s=0; for(int i:pos){ int a=abs((int)d[i]-(int)d[i-r]); a=min(a,256-a); s+=log2(1+a); } sc[r]=s/pos.size(); }
  vector<double> so(sc.begin()+1,sc.end()); nth_element(so.begin(),so.begin()+so.size()/2,so.end()); double med=so[so.size()/2]; double rng=max(0.02,med-*min_element(sc.begin()+1,sc.end()));
  int b1=1; for(int r=2;r<=min(M,64);r++) if(sc[r]<sc[b1]-0.06*rng-0.005) b1=r; B.R1=b1; 
  int b2=0; double bv=med-0.12*rng-0.02; for(int r=b1+1;r<=M;r++){ if(r<=64&&r%b1) continue; if(r<=4*b1&&b1>=4) continue; if(r<16) continue; if(sc[r]<bv-0.04*rng){ bv=sc[r]; b2=r; } } B.R2=b2; if(rng<LTH){ B.R1=b1=1; B.R2=b2=0; } if(LINR&&b2){ double a=0,g=0; for(int i:pos) if(i>=b2+b1&&i>=2*b1){ auto L=[&](int v){ v&=255; v=min(v,256-v); return log2(1.0+v); }; a+=L(d[i]-2*d[i-b1]+d[i-2*b1]); int W=d[i-b1],N=d[i-b2],Q=d[i-b1-b2],mx=max(W,N),mn=min(W,N); g+=L(d[i]-(Q>=mx?mn:Q<=mn?mx:W+N-Q)); } if(a<g-0.1*pos.size()) B.R2=b2=0; } if(getenv("LAGS")) fprintf(stderr,"med %.3f R1=%d %.3f R2=%d %.3f\n",med,b1,sc[b1],b2,b2?sc[b2]:0); return B; }
static const int NBX=8;
static double LMU=0.004,LSD=0.03,LSC=1.386; static int LORD=16;
static void wordExpert(const vector<U8>&d,int R1,vector<float>&out,int off){ // 16 位小端采样：按记录内的列做自适应线性预测
  int n=d.size(); int st=max(2,R1); if(st%2) return; int ch=st/2; struct C{ vector<double> w,h; double s; }; vector<C> cs(ch); for(auto&c:cs){ c.w.assign(LORD,0); c.h.assign(LORD,0); if(LORD>1){c.w[0]=2;c.w[1]=-1;} else c.w[0]=1; c.s=200; }
  auto F=[](double x,double s){ x/=s; return x>12?1.0:x<-12?0.0:1/(1+exp(-x)); };
  double p=0; for(int i=off;i<n;i++){ int k=((i-off)%st); C&c=cs[k/2]; int lowb=(k%2==0); if(lowb){ p=0; for(int j=0;j<LORD;j++) p+=c.w[j]*c.h[j]; p=min(33000.0,max(-33000.0,p)); }
    double s=max(0.3,c.s/LSC); double pr[256]; int l=lowb?0:d[i-1]; for(int v=0;v<256;v++){ double a=0; if(lowb){ int hc=(int)floor((p-v)/256); for(int h=hc-6;h<=hc+7;h++) if(h>=-128&&h<128) a+=F(h*256+v-p+0.5,s)-F(h*256+v-p-0.5,s); } else { int h=v<128?v:v-256; a=F(h*256+l-p+0.5,s)-F(h*256+l-p-0.5,s); } pr[v]=a+1e-9; }
    int cc=d[i]; for(size_t q=0;q<BPATH[cc].size();q++){ auto&r=SPAN[BPATH[cc][q]]; double a=0,b=0; for(int v=r[0];v<r[1];v++) a+=pr[v]; for(int v=r[1];v<r[2];v++) b+=pr[v]; double t=(a+b)*2e-4+1e-12; out[(size_t)i*MAXD+q]=(b+t)/(a+b+2*t); }
    if(!lowb){ int x=(int16_t)(d[i-1]|d[i]<<8); double e=x-p; c.s+=(min(fabs(e),8*c.s+50)-c.s)*LSD; double pw=1; for(double v:c.h) pw+=v*v; double g=LMU*LORD*e/pw*1.0; if(LMU>0) for(int j=0;j<LORD;j++) c.w[j]+=g*c.h[j]; for(int j=LORD-1;j>0;j--) c.h[j]=c.h[j-1]; c.h[0]=x; } } }
static void binExperts(const vector<U8>&d,int R1,int R2,vector<vector<float>>&out,double*alone){ int n=d.size(); out.assign(NBX,vector<float>()); for(auto&v:out) v.assign((size_t)n*MAXD,-1); auto at=[&](int i)->int{ return i>=0?d[i]:0; };
  struct X{ vector<DHist> H; int carry=0,pd=0; }; vector<X> xs(NBX); int C=max(1,R1); for(int z=0;z<NBX;z++){ xs[z].H.resize((size_t)max(C,R2>0&&R2<=256?R2:0)*8+64); for(auto&h:xs[z].H) h.init(); }
  for(int i=0;i<n;i++){ int c=d[i]; for(int z=0;z<NBX;z++){ X&x=xs[z]; int ref=0,key=0; bool on=true; bool car=false; int col=R1>0?i%R1:0;
      if(z==0){ ref=at(i-R1); key=col*8+dcls(x.pd); car=true; }                       // 上一条记录同列，带进位
      else if(z==1){ ref=at(i-R1); key=col*8; }                                         // 同上，不带进位
      else if(z==2){ ref=2*at(i-R1)-at(i-2*R1); key=col*8+dcls(x.pd); car=true; }       // 线性外推
      else if(z==3){ if(!R2){on=false;} else { ref=at(i-R2); key=(R2<=256?(i%R2):col)*8+dcls(x.pd); car=true; } }
      else if(z==4){ if(!R2) on=false; else { int W=at(i-R1),N=at(i-R2),Q=at(i-R1-R2); int a=abs(W-Q)+abs(N-Q); int mx=max(W,N),mn=min(W,N); ref=Q>=mx?mn:Q<=mn?mx:W+N-Q; key=min(col,3)*8+min(7,(int)log2(1+a)); } } // MED 图像预测
      else if(z==5){ if(!R2) on=false; else { int W=at(i-R1),N=at(i-R2),Q=at(i-R1-R2),E=at(i-R2+R1); int a=abs(W-Q)+abs(N-Q)+abs(N-E); ref=(3*W+3*N-2*Q+E*0+2)>>2; ref=(2*W+N+E+2)>>2; key=min(col,3)*8+min(7,(int)log2(1+a)); } }
      else if(z==6){ int W=at(i-R1),WW=at(i-2*R1),W3=at(i-3*R1); int a=abs(W-WW)+abs(WW-W3); ref=(W+WW+1)>>1; key=col*8+min(7,(int)log2(1+a)); }
      else { on=false; }
      if(!on) continue; if(car) ref+=x.carry; DHist&H=x.H[key]; float p[MAXD]; probs(H,ref,c,p); for(size_t k=0;k<BPATH[c].size();k++){ out[z][(size_t)i*MAXD+k]=p[k]; }
      int dd=(c-ref)&255; H.add(dd); int ds=dd<128?dd:dd-256; if(car){ int t=((ref&255)+ds); x.carry=t>255?1:t<0?-1:0; if((i+1)%max(1,R1)==0) x.carry=0; } x.pd=dd; } } if(getenv("WORD")) wordExpert(d,R1,out[7],n>44&&d[0]=='R'&&d[1]=='I'?44%max(2,R1):0); }
