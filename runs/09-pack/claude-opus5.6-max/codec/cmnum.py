"""Numeric engine. Generated and compacted by research/build.py; the commented source is research/tmpl_num.py."""
from math import frexp
from struct import pack,unpack

from cmbase import M32,N0,N1,SQ,ST,XI,Diffs,_exp,below


STC=[max(-7.6,min(7.6,v))for v in ST]


class Shape:

 prior=None

 def __init__(self):
  if Shape.prior is None:
   f=[]
   for i in range(97):
    z=(i-48)/6.0
    t=z/1.2533
    f.append(0.5/(1.0+_exp(-1.386*z))+0.5/(1.0+_exp(max(-12.0,min(12.0,-1.5976*t-0.070565*t*t*t)))))
   Shape.prior=[60.0*(f[i+1]-f[i])+0.024 for i in range(96)]
  self.h=Shape.prior[:]
  self.adds=0
  self.next=4
  self.build()

 def build(self):
  t=0.0
  for v in self.h:
   t+=v
  t=1.0/t
  c=0.0
  off=[]
  slope=[]
  for k,v in enumerate(self.h):
   v*=t
   slope.append(v)
   off.append(c-k*v)
   c+=v
  self.off=off
  self.slope=slope

 def add(self,z):
  self.h[0 if z<0.0 else 95 if z>=96.0 else int(z)]+=1.0
  self.adds+=1
  if self.adds>=self.next:
   self.next=self.adds+4+(self.adds>>4)
   if self.adds>6000:
    self.adds=3000
    self.next=3200
    self.h=[v*0.5 for v in self.h]
   self.build()


def solve(A,w):
 n=len(A)
 reg=0.0
 for r in A:
  reg+=r[0]
 reg=0.00001*reg/n+1e-6
 for r in A:
  r[0]+=reg
 for k in range(n):
  r=A[k]
  if r[0]<=1e-12:
   return w
  p=1.0/r[0]
  for i in range(1,n-k):
   f=r[i]*p
   A[k+i]=[a-f*b for a,b in zip(A[k+i],r[i:])]
 w=[]
 for r in reversed(A):
  s=r[-1]
  for a,b in zip(r[1:-1],w):
   s-=a*b
  w.insert(0,s/r[0])
 return w


class Scales:

 def __init__(self,floor):
  self.floor=floor
  self.s=[0.0]*25
  self.n=[0.0]*25


def bucket(act):
 m,e=frexp(act+0.02)
 e=2*e+4+(m>=0.7071)
 return 0 if e<0 else 24 if e>24 else e


def to_int(v,size):
 if size==4:
  v=3.4e38 if v>3.4e38 else-3.4e38 if v<-3.4e38 else v
  u=unpack("<I",pack("<f",v))[0]
  return u^0xFFFFFFFF if u>>31 else u|0x80000000
 u=unpack("<Q",pack("<d",v))[0]
 return u^0xFFFFFFFFFFFFFFFF if u>>63 else u|1<<63


def to_float(x,size):
 if size==4:
  v=unpack("<f",pack("<I",x&0x7FFFFFFF if x>>31 else x^0xFFFFFFFF))[0]
 else:
  v=unpack("<d",pack("<Q",x&(1<<63)-1 if x>>63 else x^0xFFFFFFFFFFFFFFFF))[0]
 return v if-1e15<v<1e15 else 0.0


def smooth_ctx(size,isfloat,ch,off,scale,order,every,row,near,window,diffs):
 w=size*8
 top=(1<<w)-1
 inv=1.0/scale
 K=order
 K2=6 if row else min(16,order)
 X=[1<<w-1]*(max(near)if row else ch)
 lead=len(X)
 V=[0.0]*max(lead,K+2)
 pad=len(V)-lead
 R=V[:]
 rows=[[0.0]*(K+1)for _ in range(K+ch+2)]
 rows2=[[0.0]*(K2+1)for _ in range(K2+ch+2)]
 cov=[[[0.0]*(K+1-p)for p in range(K)]for _ in range(ch)]
 cov2=[[[0.0]*(K2+1-p)for p in range(K2)]for _ in range(ch)]
 first=[0.0]*K
 first[0 if row else ch-1]=1.0
 W1=[first]*ch
 W2=[first[:K2]if row or ch<=K2 else first]*ch
 floor=0.2*scale if not isfloat else 0.0
 S1=[Scales(floor)for _ in range(ch)]
 S2=[Scales(floor)for _ in range(ch)]
 H1=[Shape()for _ in range(ch)]
 H2=[Shape()for _ in range(ch)]
 D1=[Diffs(1000.0,16)for _ in range(ch)]
 D2=[Diffs(1000.0,16)for _ in range(ch)]
 i=0
 L1,L2=0.998,0.99
 act4=near[:4]if row else (1,2,3,4)
 while True:
  t=i//ch
  if row:
   f=i%row%ch
   h=[V[-o]for o in near]
  else:
   f=i%ch
   h=V[-1:-K-2:-1]
   v=h[0]
   rows.append([a*L1+v*b for a,b in zip(rows[-ch],h)])
   rows2.append([a*L2+v*b for a,b in zip(rows2[-ch],h)])
   if len(rows)>1000:
    del rows[:-K-ch-2]
    del rows2[:-K2-ch-2]
   if t>=8:
    if t%every==0 or t<2*K and t%8==0:
     b=rows[-ch]
     W1[f]=solve([rows[-1-ch-p][:K-p]+[b[p+1]]for p in range(K)],W1[f])
    if t%32==0 or t==16:
     b=rows2[-ch]
     W2[f]=solve([rows2[-1-ch-p][:K2-p]+[b[p+1]]for p in range(K2)],W2[f])
  p1=0.0
  for a,b in zip(W1[f],h):
   p1+=a*b
  p2=0.0
  for a,b in zip(W2[f],h):
   p2+=a*b
  act=(abs(R[-act4[0]])+abs(R[-act4[1]]))*0.35+(abs(R[-act4[2]])+abs(R[-act4[3]]))*0.15
  k=bucket(act)
  s1,s2=S1[f],S2[f]
  e1=s1.s[k]or max(act,0.5*scale)
  e2=s2.s[k]or max(act,0.5*scale)
  if isfloat:
   q1=to_int(p1*inv+off,size)
   q2=to_int(p2*inv+off,size)
   g1=max(1.0,(to_int((p1+e1)*inv+off,size)-to_int((p1-e1)*inv+off,size))*0.5)
   g2=max(1.0,(to_int((p2+e2)*inv+off,size)-to_int((p2-e2)*inv+off,size))*0.5)
  else:
   q1=p1*inv+off
   q2=p2*inv+off
   g1=e1*inv
   g2=e2*inv
  g1=6.0/g1
  g2=6.0/g2
  m1=48.0-(q1+0.5)*g1
  m2=48.0-(q2+0.5)*g2
  k1=int(q1+0.5)if q1>0 else 0
  k1=top if k1>top else k1
  N=X[-(row and near[0]or ch)]
  d1=D1[f]
  a1,a2=H1[f],H2[f]
  if not window:
   U=X[-row]
   B=X[-1]
   d2=D2[f]
   x=yield (f,w,N,d1.tab,k1,d2.tab,m1,g1,a1.off,a1.slope,m2,g2,a2.off,a2.slope,
      f*0x27D4EB2F&0x3FFFFF,((B<<2|f)*0x9E3779B1+77&M32)>>10,
      (((U>>2)<<8|N>>2)*0x85EBCA6B+f*0x3C6EF372&M32)>>10,((k1<<2|f)*0xA24BAED5+99&M32)>>10)
  else:
   kw=(int(72.0/g1)+1).bit_length()
   if kw>w-2:
    kw=base=0
   else:
    base=k1-(1<<kw-1)
    base=0 if base<0 else top+1-(1<<kw)if base>top+1-(1<<kw)else base
   x=yield f,w,N,d1.tab if diffs else None,m1,g1,a1.off,a1.slope,m2,g2,a2.off,a2.slope,base,kw
  v=((to_float(x,size)if isfloat else x)-off)*scale
  X.append(x)
  V.append(v)
  R.append(v-p1)
  i+=1
  for z,e,r in ((s1,e1,abs(v-p1)),(s2,e2,abs(v-p2))):
   n=z.n[k]
   z.n[k]=n+1.0
   z.s[k]=max(z.floor,r*0.7+act*0.3+1e-9 if n==0.0 else z.s[k]+(r-z.s[k])/(100.0 if n>98.0 else n+1.5))
  a1.add(x*g1+m1+0.5*g1)
  a2.add(x*g2+m2+0.5*g2)
  if diffs:
   d1.add(x-N)
   if d1.adds<9 or (d1.adds-d1.last)*8>=d1.adds:
    d1.prepare()
  if not window:
   d2.add(x-k1)
   if d2.adds<9 or (d2.adds-d2.last)*8>=d2.adds:
    d2.prepare()
  if row:
   h.append(v)
   for C,l,m,W,e in ((cov[f],L1,K,W1,every),(cov2[f],L2,K2,W2,16 if window else 4)):
    q=h if m==K else h[:m]+[v]
    for p in range(m)if t&1 or t<2000 or not window else ():
     a=q[p]
     C[p]=[y*l+a*b for y,b in zip(C[p],q[p:])]
    if t%e==0 and t>8:
     W[f]=solve([r[:]for r in C],W[f])


def record_ctx(widths,keys):
 nf=len(widths)
 last=[{}for _ in widths]
 D1=[Diffs(1000.0,16)for _ in widths]
 D2=[Diffs(1000.0,16)for _ in widths]
 prev=[0]*nf
 now=[0]*nf
 x=0
 while True:
  for f in range(nf):
   w=widths[f]
   k=now[keys[f]]if keys[f]>=0 else 0
   N,NN=last[f].get(k)or (prev[f],prev[f])
   L=2*N-NN
   L=0 if L<0 else (1<<w)-1 if L>>w else L
   a,b=D1[f],D2[f]
   z=f*0x9E3779B1
   W=x
   x=yield (f,w,N,a.tab,L,b.tab,None,None,None,None,None,None,None,None,z&0x3FFFFF,((N*0x9E3779B97F4A7C15+z)*0xC2B2AE3D&M32)>>10,
      ((W*0x9E3779B97F4A7C15+z)*0x27D4EB2F&M32)>>10,(((N*0x9E3779B97F4A7C15+NN)*0x85EBCA77+z)*0xA24BAED5&M32)>>10)
   now[f]=x
   prev[f]=x
   last[f][k]=(x,N)
   a.add(x-N)
   b.add(x-L)
   if a.adds<9 or (a.adds-a.last)*8>=a.adds:
    a.prepare()
    b.prepare()


def signal(rc,xs,n,gen,nf):
 enc=rc.enc
 sq,st,F=SQ,STC,below
 WA=[[0.3]*3+[0.1]*0+[0.0]]*(nf*64)
 WB=[[0.0]*4]*nf
 low=value=0.0
 pos=y=x=count=0
 rng=rc.rng
 buf=out=()
 cap=1<<30
 pin=0.999
 if enc:
  low=rc.low
  out=rc.out
  emit=out.append
  cap=rc.cap
 else:
  value,pos=rc.value,rc.pos
  buf=rc.buf+[0.0]*8
 send=gen.send
 c=next(gen)
 for i in range(n):
  if len(out)>cap:
   break
  f,w,R0,t0,m0,g0,o0,l0,m1,g1,o1,l1,base,kw=c
  if enc:
   x=xs[i]
  lo=0
  bit=w-1
  j=f*64
  if kw:
   r=rng*pin//1.0
   if enc:
    y=base<=x<base+(1<<kw)
    if y:
     rng=r
    else:
     low+=r
     rng-=r
    while rng<4294967296.0:
     r=low//4294967296.0
     emit(r)
     low=(low-r*4294967296.0)*65536.0
     rng*=65536.0
   else:
    if value<r:
     rng=r
     y=1
    else:
     value-=r
     rng-=r
     y=0
    while rng<4294967296.0:
     rng*=65536.0
     value=value*65536.0+buf[pos]
     pos+=1
   if y:
    pin+=(0.9999-pin)*0.005
    lo=base
    bit=kw-1
    j+=64-kw
   else:
    pin-=(pin-0.5)*0.005
  hi=lo+(2<<bit)
  if t0:
   A0=F(lo-R0,t0)
   Z0=F(hi-R0,t0)
  else:
   A0=Z0=0.0
  z=lo*g0+m0
  k=int(z)if z>0.0 else 0
  D0=0.0 if z<=0.0 else 1.0 if z>=96.0 else o0[k]+l0[k]*z
  z=hi*g0+m0
  k=int(z)if z>0.0 else 0
  E0=0.0 if z<=0.0 else 1.0 if z>=96.0 else o0[k]+l0[k]*z
  z=lo*g1+m1
  k=int(z)if z>0.0 else 0
  D1=0.0 if z<=0.0 else 1.0 if z>=96.0 else o1[k]+l1[k]*z
  z=hi*g1+m1
  k=int(z)if z>0.0 else 0
  E1=0.0 if z<=0.0 else 1.0 if z>=96.0 else o1[k]+l1[k]*z
  rate=0.02/(1.0+0.0001*count)
  if rate<0.002:
   rate=0.002
  count+=bit+1
  v0,v1,v2,v3=WB[f]
  while bit>=0:
   mid=lo+(1<<bit)
   if t0:
    M0=F(mid-R0,t0)
    d=Z0-A0
    x0=st[int((Z0-M0)/d*4095.9)]if d>1e-9 else 3.9 if R0>=mid else-3.9
   else:
    M0=x0=0.0
   z=mid*g0+m0
   if z<=0.0:
    G0=0.0
   elif z>=96.0:
    G0=1.0
   else:
    k=int(z)
    G0=o0[k]+l0[k]*z
   d=E0-D0
   x1=st[int((E0-G0)/d*4095.9)]if d>1e-9 else 3.9 if z<48.0 else-3.9
   z=mid*g1+m1
   if z<=0.0:
    G1=0.0
   elif z>=96.0:
    G1=1.0
   else:
    k=int(z)
    G1=o1[k]+l1[k]*z
   d=E1-D1
   x2=st[int((E1-G1)/d*4095.9)]if d>1e-9 else 3.9 if z<48.0 else-3.9
   u0,u1,u2,u3=WA[j+bit]
   d=(u0+v0)*x0+(u1+v1)*x1+(u2+v2)*x2+(u3+v3)*0.3+12.0
   if d>23.99:
    d=23.99
   elif d<0.01:
    d=0.01
   p=sq[int(d*256.0)]
   r=rng*p//1.0
   if enc:
    y=(x-lo>>bit)&1
    if y:
     rng=r
    else:
     low+=r
     rng-=r
    while rng<4294967296.0:
     r=low//4294967296.0
     emit(r)
     low=(low-r*4294967296.0)*65536.0
     rng*=65536.0
   else:
    if value<r:
     rng=r
     y=1
    else:
     value-=r
     rng-=r
     y=0
    while rng<4294967296.0:
     rng*=65536.0
     value=value*65536.0+buf[pos]
     pos+=1
   if y:
    p=1.0-p
    lo=mid
    A0=M0
    D0=G0
    D1=G1
   else:
    p=-p
    Z0=M0
    E0=G0
    E1=G1
   if p>0.002 or p<-0.002:
    d=p*rate
    d0=d*x0;d1=d*x1;d2=d*x2;d3=d*0.3
    WA[j+bit]=[u0+d0,u1+d1,u2+d2,u3+d3]
    v0+=d0;v1+=d1;v2+=d2;v3+=d3
   bit-=1
  WB[f]=[v0,v1,v2,v3]
  if not enc:
   xs.append(lo)
  c=send(lo)
 rc.rng=rng
 if enc:
  rc.low=low
 else:
  rc.value,rc.pos=value,pos


def fields(rc,xs,n,gen,nf):
 enc=rc.enc
 sq,st,F=SQ,STC,below
 WA=[[0.3]*4+[0.1]*4+[0.0]]*(nf*64)
 WB=[[0.0]*9]*nf
 T=bytearray(4194304)
 n0,n1=N0,N1
 X0=XI[:];X1=XI[:];X2=XI[:];X3=XI[:]
 G0=D0=E0=x2=0.0;G1=D1=E1=x3=0.0
 low=value=0.0
 pos=y=x=count=0
 rng=rc.rng
 buf=out=()
 cap=1<<30
 pin=0.999
 if enc:
  low=rc.low
  out=rc.out
  emit=out.append
  cap=rc.cap
 else:
  value,pos=rc.value,rc.pos
  buf=rc.buf+[0.0]*8
 send=gen.send
 c=next(gen)
 for i in range(n):
  if len(out)>cap:
   break
  f,w,R0,t0,R1,t1,m0,g0,o0,l0,m1,g1,o1,l1,b0,b1,b2,b3=c
  if enc:
   x=xs[i]
  lo=0
  bit=w-1
  j=f*64
  hi=lo+(2<<bit)
  if t0:
   A0=F(lo-R0,t0)
   Z0=F(hi-R0,t0)
  if t1:
   A1=F(lo-R1,t1)
   Z1=F(hi-R1,t1)
  if g0:
   z=lo*g0+m0
   k=int(z)if z>0.0 else 0
   D0=0.0 if z<=0.0 else 1.0 if z>=96.0 else o0[k]+l0[k]*z
   z=hi*g0+m0
   k=int(z)if z>0.0 else 0
   E0=0.0 if z<=0.0 else 1.0 if z>=96.0 else o0[k]+l0[k]*z
   z=lo*g1+m1
   k=int(z)if z>0.0 else 0
   D1=0.0 if z<=0.0 else 1.0 if z>=96.0 else o1[k]+l1[k]*z
   z=hi*g1+m1
   k=int(z)if z>0.0 else 0
   E1=0.0 if z<=0.0 else 1.0 if z>=96.0 else o1[k]+l1[k]*z
  rate=0.02/(1.0+0.0001*count)
  if rate<0.002:
   rate=0.002
  count+=bit+1
  v0,v1,v2,v3,v4,v5,v6,v7,v8=WB[f]
  while bit>=0:
   mid=lo+(1<<bit)
   M0=F(mid-R0,t0)
   d=Z0-A0
   x0=st[int((Z0-M0)/d*4095.9)]if d>1e-9 else 3.9 if R0>=mid else-3.9
   M1=F(mid-R1,t1)
   d=Z1-A1
   x1=st[int((Z1-M1)/d*4095.9)]if d>1e-9 else 3.9 if R1>=mid else-3.9
   if g0:
    z=mid*g0+m0
    if z<=0.0:
     G0=0.0
    elif z>=96.0:
     G0=1.0
    else:
     k=int(z)
     G0=o0[k]+l0[k]*z
    d=E0-D0
    x2=st[int((E0-G0)/d*4095.9)]if d>1e-9 else 3.9 if z<48.0 else-3.9
    z=mid*g1+m1
    if z<=0.0:
     G1=0.0
    elif z>=96.0:
     G1=1.0
    else:
     k=int(z)
     G1=o1[k]+l1[k]*z
    d=E1-D1
    x3=st[int((E1-G1)/d*4095.9)]if d>1e-9 else 3.9 if z<48.0 else-3.9
   k=((1<<w-1-bit)+(lo>>bit+1))*0x9E3779B1
   i0=b0+k&4194303;s0=T[i0];x4=X0[s0]
   i1=b1+k&4194303;s1=T[i1];x5=X1[s1]
   i2=b2+k&4194303;s2=T[i2];x6=X2[s2]
   i3=b3+k&4194303;s3=T[i3];x7=X3[s3]
   u0,u1,u2,u3,u4,u5,u6,u7,u8=WA[j+bit]
   d=(u0+v0)*x0+(u1+v1)*x1+(u2+v2)*x2+(u3+v3)*x3+(u4+v4)*x4+(u5+v5)*x5+(u6+v6)*x6+(u7+v7)*x7+(u8+v8)*0.3+12.0
   if d>23.99:
    d=23.99
   elif d<0.01:
    d=0.01
   p=sq[int(d*256.0)]
   r=rng*p//1.0
   if enc:
    y=(x-lo>>bit)&1
    if y:
     rng=r
    else:
     low+=r
     rng-=r
    while rng<4294967296.0:
     r=low//4294967296.0
     emit(r)
     low=(low-r*4294967296.0)*65536.0
     rng*=65536.0
   else:
    if value<r:
     rng=r
     y=1
    else:
     value-=r
     rng-=r
     y=0
    while rng<4294967296.0:
     rng*=65536.0
     value=value*65536.0+buf[pos]
     pos+=1
   if y:
    p=1.0-p
    lo=mid
    A0=M0
    A1=M1
    D0=G0
    D1=G1
    T[i0]=n1[s0];T[i1]=n1[s1];T[i2]=n1[s2];T[i3]=n1[s3]
   else:
    p=-p
    Z0=M0
    Z1=M1
    E0=G0
    E1=G1
    T[i0]=n0[s0];T[i1]=n0[s1];T[i2]=n0[s2];T[i3]=n0[s3]
   if p>0.002 or p<-0.002:
    d=p*rate
    d0=d*x0;d1=d*x1;d2=d*x2;d3=d*x3;d4=d*x4;d5=d*x5;d6=d*x6;d7=d*x7;d8=d*0.3
    WA[j+bit]=[u0+d0,u1+d1,u2+d2,u3+d3,u4+d4,u5+d5,u6+d6,u7+d7,u8+d8]
    v0+=d0;v1+=d1;v2+=d2;v3+=d3;v4+=d4;v5+=d5;v6+=d6;v7+=d7;v8+=d8
    p*=0.05
    if s0:X0[s0]=x4+p
    if s1:X1[s1]=x5+p
    if s2:X2[s2]=x6+p
    if s3:X3[s3]=x7+p
   bit-=1
  WB[f]=[v0,v1,v2,v3,v4,v5,v6,v7,v8]
  if not enc:
   xs.append(lo)
  c=send(lo)
 rc.rng=rng
 if enc:
  rc.low=low
 else:
  rc.value,rc.pos=value,pos
