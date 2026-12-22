"""逐比特的预测、编码和学习。由 dev/gen_core.py 生成，请改生成器；带注释的版本也在那里。

编码和解码走同一条路径，只在“这一比特从哪里来”上分叉，所以两边的模型状态始终一致。
"""
from bisect import bisect_right
from itertools import accumulate
from math import frexp
from tables import SQ,LN,HIST0,HIST1,HIST_LOGIT,COUNT0,COUNT1,COUNT_LOGIT
EMPTY={"H":[0]*32,"C":[0]*32,"B":[0]*48}
CURVE=[SQ[int((j-16)/2.0*170.0+2048.0)]for j in range(33)]
LONGEST=208
def finish(L,F,B):
 for CG in range(56,-1,-8):
  G=(F+(1<<CG)-1)>>CG<<CG
  if G<F+B:
   break
 if G>>56:
  carry(L)
 L+=(G&0xffffffffffffff).to_bytes(7,"big")
 return bytes(L).rstrip(b"\0")
def carry(L):
 at=len(L)-1
 while L[at]==255:
  L[at]=0
  at-=1
 L[at]+=1
def emit(L,F):
 if F>>56:
  carry(L)
  F&=0xffffffffffffff
 L+=(F>>32).to_bytes(3,"big")
 return(F&0xffffffff)<<24
def pull(R,at,G):
 return G<<24|int.from_bytes(R[at:at+3].ljust(3,b"\0"),"big")
def flat(R,BD,I):
 BI,CJ,L=[1]*256,256,bytearray()
 F,B,at=0,1<<56,7
 G=int.from_bytes(R[:7].ljust(7,b"\0"),"big")
 for i in range(BD):
  B//=CJ
  if I:
   E=bisect_right(list(accumulate(BI)),min(G//B,CJ-1))
   G-=sum(BI[:E])*B
   L.append(E)
  else:
   E=R[i]
   F+=sum(BI[:E])*B
  B*=BI[E]
  BI[E]+=24
  CJ+=24
  while B<0x100000000:
   B<<=24
   if I:
    G=pull(R,at,G)
    at+=3
   else:
    F=emit(L,F)
 return bytes(L)if I else finish(L,F,B)
def grower(S,N):
 CL=[]
 for code in S.code:
  CK=[]
  for CN in range(0,len(code),4):
   BR,AA=EMPTY[N][:],1
   for U in code[CN:CN+4]:
    CC,CB=(HIST1 if U else HIST0)[0],(COUNT1 if U else COUNT0)[0]
    BR[AA]=CB if N=="C" else CC
    if N=="B":
     BR[AA+32]=CB
    AA=AA*2+U
   CK.append((BR,AA))
  CL.append(CK[::-1])
 def grow(E):
  CA=None
  for BR,AA in CL[E]:
   A=BR[:]
   if CA is not None:
    A[AA]=CA
   CA=A
  return CA
 return grow
def strength(AR):
 return AR if AR<16 else 16+(AR-16)//4 if AR<32 else min(20+(AR-32)//16,31)
MATCH=[LN[int((1.0-1.0/(2+j))*4096.0)]for j in range(32)]
RATIO=4095.99
def setup(R,S,BV,CQ,BC,AP):
 grow={N:grower(S,N)for N in "HCB"}
 CC=sum(N in "HB" for N in BV)
 BI=sum(N in "CB" for N in BV)
 CR=([0.12]*CC+[0.1]*BI+[0.15]*CQ+[0.15]*2+[0.12])
 return(int.from_bytes(R[:7].ljust(7,b"\0"),"big"),
 [grow[N]for N in BV],[{}for _ in BV],
 [[HIST_LOGIT[:]for _ in range(CC)]for _ in range(4)],
 [[CR]*CB for CB in(256,BC,1024,len(BV)+1,256)][:AP],
 [[1.0/AP]*AP for _ in range(256)],[[0.5,0.5]for _ in range(256)],
 [CURVE[:]for _ in range(256)])
def visit(BE,AG,AX,AL,AK):
 C=at=0
 for AV,T,grow in zip(BE,AG,AX):
  A=AV.get(T)
  if A is None:
   AK.append((AV,T))
  else:
   C+=1
   if A.__class__ is int:
    A=AV[T]=grow(A)
   AL[at]=A
  at+=1
 return C
def matcher(M):
 CO,CP={},{}
 p0=l0=p1=l1=0
 def extend(AR,CM,i):
  while AR<LONGEST and CM>AR and M[CM-AR-1]==M[i-AR-1]:
   AR+=1
  return AR
 def match(i,O):
  nonlocal p0,l0,p1,l1
  if i<5:
   return 0,0,0.0,0,0,0.0
  c=O&255
  if l0:
   if M[p0]==c:
    l0+=1
    p0+=1
   else:
    l0=0
  if l1:
   if M[p1]==c:
    l1+=1
    p1+=1
   else:
    l1=0
  T=O&0xffffffffff
  if not l0:
   p0=CO.get(T,0)
   if p0:
    l0=extend(5,p0,i)
  CO[T]=i
  if i>=12:
   if not l1:
    p1=CP.get(O,0)
    if p1:
     l1=extend(12,p1,i)
   CP[O]=i
  q0,q1=strength(l0),strength(l1)
  return M[p0],q0,MATCH[q0],M[p1],q1,MATCH[q1]
 return match
def text16(R,BD,I,BJ,S,AP,AI):
 kids,code,sign,Q=S.kids,S.code,S.sign,COUNT_LOGIT
 AB=EMPTY['H'];Z=EMPTY['C'];Y=EMPTY['B']
 M,L=bytearray(),bytearray()
 F,B,at=0,1<<56,7
 G,AX,BE,BL,AS,BZ,BQ,BS=setup(R,S,"BBCBCBCHCCBHCHHB",1,512,AP)
 AM=BJ(M).send
 AG,e0,AQ,N,AT,AU=AM(None)
 AD=AS[-1]
 CE,BT,BU=(False,AP>2,False,False,False),{},{}
 match,BX=matcher(M),S.middle
 O=AO=0
 J,AN=0.03,0.005
 for i in range(BD):
  V=AB[:];P=Z[:];H=Y[:]
  AL,AK=[H,H,P,H,P,H,P,V,P,P,H,V,P,V,V,H],[]
  C=visit(BE,AG,AX,AL,AK)
  a0,a1,a2,a3,a4,a5,a6,a7,a8,a9,aa,ab,ac,ad,ae,af=AL
  t0,t1,t3,t5,t7,ta,tb,td,te,tf,=BL[AQ]
  AY,q0,b0,AZ,q1,b1=match(i,O)
  g0=sign[AY]if q0 else None
  g1=sign[AZ]if q1 else None
  m0=m1=0.0
  c1=O&255
  CH=c1<<8
  if not I:
   BG=code[R[i]]
  A,c,W=1,1,0
  while True:
   d=c+32
   s0=a0[c];x0=t0[s0];r0=a0[d];y0=Q[r0]
   s1=a1[c];x1=t1[s1];r1=a1[d];y1=Q[r1]
   r2=a2[c];y2=Q[r2]
   s3=a3[c];x3=t3[s3];r3=a3[d];y3=Q[r3]
   r4=a4[c];y4=Q[r4]
   s5=a5[c];x5=t5[s5];r5=a5[d];y5=Q[r5]
   r6=a6[c];y6=Q[r6]
   s7=a7[c];x7=t7[s7]
   r8=a8[c];y8=Q[r8]
   r9=a9[c];y9=Q[r9]
   sa=aa[c];xa=ta[sa];ra=aa[d];ya=Q[ra]
   sb=ab[c];xb=tb[sb]
   rc=ac[c];yc=Q[rc]
   sd=ad[c];xd=td[sd]
   se=ae[c];xe=te[se]
   sf=af[c];xf=tf[sf];rf=af[d];yf=Q[rf]
   n0=e0.get(A,0.0)
   BK=BM=0
   if g0:
    m0=g0.get(A,0.0)*b0
    if m0:
     BK,BM=q0,AY
   if g1:
    m1=g1.get(A,0.0)*b1
    if m1:
     BK,BM=q1,AZ
   BY=A,N+(W if W<7 else 7),AT,C,AU
   BF,BO,z=[],BZ,0.0
   for AD,AH,CD in zip(AS,BY,CE):
    BP=z
    w0,w1,w2,w3,w4,w5,w6,w7,w8,w9,wa,wb,wc,wd,we,wf,wg,wh,wi,wj,wk,wl,wm,wn,wo,wp=AD[AH]
    z=w0*x0+w1*x1+w2*x3+w3*x5+w4*x7+w5*xa+w6*xb+w7*xd+w8*xe+w9*xf+wa*y0+wb*y1+wc*y2+wd*y3+we*y4+wf*y5+wg*y6+wh*y8+wi*y9+wj*ya+wk*yc+wl*yf+wm*n0+wn*m0+wo*m1+wp*0.3
    if z>11.9:
     z=11.9
    elif z<-11.9:
     z=-11.9
    BF.append(z)
    if CD and(z>4.0 and BP>4.0 or z<-4.0 and BP<-4.0):
     BO=BQ
     break
   v=BO[A]
   g=0.0
   for w0,z in zip(v,BF):
    g+=w0*z
   if g>11.9:
    g=11.9
   elif g<-11.9:
    g=-11.9
   p=SQ[int(g*170.0+2048.0)]
   f=(g+8.0)*2.0 if-7.999<g<7.999 else 31.998 if g>0 else 0.002
   j=int(f)
   f-=j
   c0=BS[A]
   u0=c0[j]
   v0=c0[j+1]
   T=CH|A
   AE=BT.get(T)
   if AE is None:
    AE=BT[T]=CURVE[:]
   u1=AE[j]
   v1=AE[j+1]
   T=(BM<<5|BK)<<8|A
   c2=BU.get(T)
   if c2 is None:
    c2=BU[T]=CURVE[:]
   u2=c2[j]
   v2=c2[j+1]
   h=1.0-f
   q=int((p*0.05+(u0*h+v0*f)*0.3135+((u1+u2)*h+(v1+v2)*f)*0.31825)*65536.0)
   if q<1:
    q=1
   elif q>65535:
    q=65535
   X=(B>>16)*q
   if I:
    U=1 if G<X else 0
   else:
    U=BG[W]
   if U:
    B=X
    D=1.0-p
    go,K=HIST1,COUNT1
    f*=0.028
    h*=0.028
    c0[j]=u0+(1.0-u0)*h
    c0[j+1]=v0+(1.0-v0)*f
    AE[j]=u1+(1.0-u1)*h
    AE[j+1]=v1+(1.0-v1)*f
    c2[j]=u2+(1.0-u2)*h
    c2[j+1]=v2+(1.0-v2)*f
   else:
    B-=X
    if I:
     G-=X
    else:
     F+=X
    D=-p
    go,K=HIST0,COUNT0
    f=1.0-f*0.028
    h=1.0-h*0.028
    c0[j]=u0*h
    c0[j+1]=v0*f
    AE[j]=u1*h
    AE[j+1]=v1*f
    c2[j]=u2*h
    c2[j+1]=v2*f
   if B<0x100000000:
    B<<=24
    if I:
     G=pull(R,at,G)
     at+=3
    else:
     F=emit(L,F)
   if D>0.01 or D<-0.01:
    e=D*AN
    BO[A]=[w0+e*z for w0,z in zip(v,BF)]
    for AD,AH,z,e in zip(AS,BY,BF,(J,J,J,J*0.2,J*0.2)):
     e*=U-SQ[int(z*170.0+2048.0)]
     w0,w1,w2,w3,w4,w5,w6,w7,w8,w9,wa,wb,wc,wd,we,wf,wg,wh,wi,wj,wk,wl,wm,wn,wo,wp=AD[AH]
     AD[AH]=[w0+e*x0,w1+e*x1,w2+e*x3,w3+e*x5,w4+e*x7,w5+e*xa,w6+e*xb,w7+e*xd,w8+e*xe,w9+e*xf,wa+e*y0,wb+e*y1,wc+e*y2,wd+e*y3,we+e*y4,wf+e*y5,wg+e*y6,wh+e*y8,wi+e*y9,wj+e*ya,wk+e*yc,wl+e*yf,wm+e*n0,wn+e*m0,wo+e*m1,wp+e*0.3]
    D*=0.2
    a0[c]=go[s0];a0[d]=K[r0];t0[s0]=x0+D
    a1[c]=go[s1];a1[d]=K[r1];t1[s1]=x1+D
    a2[c]=K[r2]
    a3[c]=go[s3];a3[d]=K[r3];t3[s3]=x3+D
    a4[c]=K[r4]
    a5[c]=go[s5];a5[d]=K[r5];t5[s5]=x5+D
    a6[c]=K[r6]
    a7[c]=go[s7];t7[s7]=x7+D
    a8[c]=K[r8]
    a9[c]=K[r9]
    aa[c]=go[sa];aa[d]=K[ra];ta[sa]=xa+D
    ab[c]=go[sb];tb[sb]=xb+D
    ac[c]=K[rc]
    ad[c]=go[sd];td[sd]=xd+D
    ae[c]=go[se];te[se]=xe+D
    af[c]=go[sf];af[d]=K[rf];tf[sf]=xf+D
    t0[0]=t1[0]=t3[0]=t5[0]=t7[0]=ta[0]=tb[0]=td[0]=te[0]=tf[0]=0.0
   W+=1
   A=kids[A*2+U]
   if A>255:
    break
   c=c*2+U
   if c>15:
    C=0
    AJ=AB[:];AF=Z[:];AC=Y[:]
    q=a0[c]
    if q:a0=q;C+=1
    elif a0 is H:a0=AC
    else:a0[c]=a0=Y[:]
    q=a1[c]
    if q:a1=q;C+=1
    elif a1 is H:a1=AC
    else:a1[c]=a1=Y[:]
    q=a2[c]
    if q:a2=q;C+=1
    elif a2 is P:a2=AF
    else:a2[c]=a2=Z[:]
    q=a3[c]
    if q:a3=q;C+=1
    elif a3 is H:a3=AC
    else:a3[c]=a3=Y[:]
    q=a4[c]
    if q:a4=q;C+=1
    elif a4 is P:a4=AF
    else:a4[c]=a4=Z[:]
    q=a5[c]
    if q:a5=q;C+=1
    elif a5 is H:a5=AC
    else:a5[c]=a5=Y[:]
    q=a6[c]
    if q:a6=q;C+=1
    elif a6 is P:a6=AF
    else:a6[c]=a6=Z[:]
    q=a7[c]
    if q:a7=q;C+=1
    elif a7 is V:a7=AJ
    else:a7[c]=a7=AB[:]
    q=a8[c]
    if q:a8=q;C+=1
    elif a8 is P:a8=AF
    else:a8[c]=a8=Z[:]
    q=a9[c]
    if q:a9=q;C+=1
    elif a9 is P:a9=AF
    else:a9[c]=a9=Z[:]
    q=aa[c]
    if q:aa=q;C+=1
    elif aa is H:aa=AC
    else:aa[c]=aa=Y[:]
    q=ab[c]
    if q:ab=q;C+=1
    elif ab is V:ab=AJ
    else:ab[c]=ab=AB[:]
    q=ac[c]
    if q:ac=q;C+=1
    elif ac is P:ac=AF
    else:ac[c]=ac=Z[:]
    q=ad[c]
    if q:ad=q;C+=1
    elif ad is V:ad=AJ
    else:ad[c]=ad=AB[:]
    q=ae[c]
    if q:ae=q;C+=1
    elif ae is V:ae=AJ
    else:ae[c]=ae=AB[:]
    q=af[c]
    if q:af=q;C+=1
    elif af is H:af=AC
    else:af[c]=af=Y[:]
    V=AJ;P=AF;H=AC
    c=1
  E=A-256
  for AV,T in AK:
   AV[T]=E
  M.append(E)
  O=(O<<8|E)&0xffffffffffffffffffffffff
  AO+=W
  if J>AI:
   J=0.03/(1.0+0.0025*AO)
   if J<AI:
    J=AI
  if AN>0.0028:
   AN=0.005/(1.0+0.0025*AO)
   if AN<0.0028:
    AN=0.0028
  AG,e0,AQ,N,AT,AU=AM(E)
 return bytes(M)if I else finish(L,F,B)
def text7(R,BD,I,BJ,S,AP,AI):
 kids,code,sign,Q=S.kids,S.code,S.sign,COUNT_LOGIT
 Z=EMPTY['C'];Y=EMPTY['B']
 M,L=bytearray(),bytearray()
 F,B,at=0,1<<56,7
 G,AX,BE,BL,AS,BZ,BQ,BS=setup(R,S,"BBCBCBC",1,512,AP)
 AM=BJ(M).send
 AG,e0,AQ,N,AT,AU=AM(None)
 AD=AS[-1]
 match,BX=matcher(M),S.middle
 O=AO=0
 J,AN=0.03,0.005
 for i in range(BD):
  P=Z[:];H=Y[:]
  AL,AK=[H,H,P,H,P,H,P],[]
  C=visit(BE,AG,AX,AL,AK)
  a0,a1,a2,a3,a4,a5,a6=AL
  t0,t1,t3,t5,=BL[AQ]
  AY,q0,b0,AZ,q1,b1=match(i,O)
  g0=sign[AY]if q0 else None
  g1=sign[AZ]if q1 else None
  m0=m1=0.0
  c1=O&255
  if not I:
   BG=code[R[i]]
  A,c,W=1,1,0
  while True:
   d=c+32
   s0=a0[c];x0=t0[s0];r0=a0[d];y0=Q[r0]
   s1=a1[c];x1=t1[s1];r1=a1[d];y1=Q[r1]
   r2=a2[c];y2=Q[r2]
   s3=a3[c];x3=t3[s3];r3=a3[d];y3=Q[r3]
   r4=a4[c];y4=Q[r4]
   s5=a5[c];x5=t5[s5];r5=a5[d];y5=Q[r5]
   r6=a6[c];y6=Q[r6]
   n0=e0.get(A,0.0)
   m0=g0.get(A,0.0)*b0 if g0 else 0.0
   m1=g1.get(A,0.0)*b1 if g1 else 0.0
   AH=N+(W if W<7 else 7)
   w0,w1,w2,w3,w4,w5,w6,w7,w8,w9,wa,wb,wc,wd,we=v=AD[AH]
   z=w0*x0+w1*x1+w2*x3+w3*x5+w4*y0+w5*y1+w6*y2+w7*y3+w8*y4+w9*y5+wa*y6+wb*n0+wc*m0+wd*m1+we*0.3
   if z>11.9:
    z=11.9
   elif z<-11.9:
    z=-11.9
   p=SQ[int(z*170.0+2048.0)]
   q=int(p*65536.0)
   if q<1:
    q=1
   elif q>65535:
    q=65535
   X=(B>>16)*q
   if I:
    U=1 if G<X else 0
   else:
    U=BG[W]
   if U:
    B=X
    D=1.0-p
    go,K=HIST1,COUNT1
   else:
    B-=X
    if I:
     G-=X
    else:
     F+=X
    D=-p
    go,K=HIST0,COUNT0
   if B<0x100000000:
    B<<=24
    if I:
     G=pull(R,at,G)
     at+=3
    else:
     F=emit(L,F)
   if D>0.01 or D<-0.01:
    e=D*J
    AD[AH]=[w0+e*x0,w1+e*x1,w2+e*x3,w3+e*x5,w4+e*y0,w5+e*y1,w6+e*y2,w7+e*y3,w8+e*y4,w9+e*y5,wa+e*y6,wb+e*n0,wc+e*m0,wd+e*m1,we+e*0.3]
    D*=0.2
    a0[c]=go[s0];a0[d]=K[r0];t0[s0]=x0+D
    a1[c]=go[s1];a1[d]=K[r1];t1[s1]=x1+D
    a2[c]=K[r2]
    a3[c]=go[s3];a3[d]=K[r3];t3[s3]=x3+D
    a4[c]=K[r4]
    a5[c]=go[s5];a5[d]=K[r5];t5[s5]=x5+D
    a6[c]=K[r6]
    t0[0]=t1[0]=t3[0]=t5[0]=0.0
   W+=1
   A=kids[A*2+U]
   if A>255:
    break
   c=c*2+U
   if c>15:
    C=0
    AF=Z[:];AC=Y[:]
    q=a0[c]
    if q:a0=q;C+=1
    elif a0 is H:a0=AC
    else:a0[c]=a0=Y[:]
    q=a1[c]
    if q:a1=q;C+=1
    elif a1 is H:a1=AC
    else:a1[c]=a1=Y[:]
    q=a2[c]
    if q:a2=q;C+=1
    elif a2 is P:a2=AF
    else:a2[c]=a2=Z[:]
    q=a3[c]
    if q:a3=q;C+=1
    elif a3 is H:a3=AC
    else:a3[c]=a3=Y[:]
    q=a4[c]
    if q:a4=q;C+=1
    elif a4 is P:a4=AF
    else:a4[c]=a4=Z[:]
    q=a5[c]
    if q:a5=q;C+=1
    elif a5 is H:a5=AC
    else:a5[c]=a5=Y[:]
    q=a6[c]
    if q:a6=q;C+=1
    elif a6 is P:a6=AF
    else:a6[c]=a6=Z[:]
    P=AF;H=AC
    c=1
  E=A-256
  for AV,T in AK:
   AV[T]=E
  M.append(E)
  O=(O<<8|E)&0xffffffffffffffffffffffff
  AO+=W
  if J>AI:
   J=0.03/(1.0+0.0025*AO)
   if J<AI:
    J=AI
  AG,e0,AQ,N,AT,AU=AM(E)
 return bytes(M)if I else finish(L,F,B)
def binary8(R,BD,I,BJ,S,AP,AI):
 kids,code,sign,Q=S.kids,S.code,S.sign,COUNT_LOGIT
 AB=EMPTY['H'];Y=EMPTY['B']
 M,L=bytearray(),bytearray()
 F,B,at=0,1<<56,7
 G,AX,BE,BL,AS,BZ,BQ,BS=setup(R,S,"BBHBHHHH",5,1024,AP)
 AM=BJ(M).send
 AG,BC,AQ,N,AT,AU=AM(None)
 AD=AS[-1]
 CE,BT,BU=(False,AP>2,False,False,False),{},{}
 BW,BN=[4.0]*128,[0]*128
 match,BX=matcher(M),S.middle
 O=AO=0
 J,AN=0.03,0.005
 for i in range(BD):
  AA=N>>3
  if BN[AA]:
   BN[AA]-=1
   B>>=8
   if I:
    E=min(G//B,255)
    G-=E*B
   else:
    E=R[i]
    F+=E*B
   if B<0x100000000:
    B<<=24
    if I:
     G=pull(R,at,G)
     at+=3
    else:
     F=emit(L,F)
   M.append(E)
   O=(O<<8|E)&0xffffffffffffffffffffffff
   AG,BC,AQ,N,AT,AU=AM(E)
   continue
  BH=1.0
  V=AB[:];H=Y[:]
  AL,AK=[H,H,V,H,V,V,V,V],[]
  C=visit(BE,AG,AX,AL,AK)
  a0,a1,a2,a3,a4,a5,a6,a7=AL
  t0,t1,t2,t3,t4,t5,t6,t7,=BL[AQ]
  AY,q0,b0,AZ,q1,b1=match(i,O)
  g0=sign[AY]if q0 else None
  g1=sign[AZ]if q1 else None
  m0=m1=0.0
  c1=O&255
  CH=c1<<8
  if not I:
   BG=code[R[i]]
  (h0,o0,z0,f0),(h1,o1,z1,f1),(h2,o2,z2,f2),(h3,o3,z3,f3),(h4,o4,z4,f4)=BC
  CI,AW=0,256
  A,c,W=1,1,0
  while True:
   d=c+32
   s0=a0[c];x0=t0[s0];r0=a0[d];y0=Q[r0]
   s1=a1[c];x1=t1[s1];r1=a1[d];y1=Q[r1]
   s2=a2[c];x2=t2[s2]
   s3=a3[c];x3=t3[s3];r3=a3[d];y3=Q[r3]
   s4=a4[c];x4=t4[s4]
   s5=a5[c];x5=t5[s5]
   s6=a6[c];x6=t6[s6]
   s7=a7[c];x7=t7[s7]
   middle=BX[A]
   i0=sum(h0[o0+middle:o0+AW])+f0;n0=LN[int(i0/z0*RATIO)]
   i1=sum(h1[o1+middle:o1+AW])+f1;n1=LN[int(i1/z1*RATIO)]
   i2=sum(h2[o2+middle:o2+AW])+f2;n2=LN[int(i2/z2*RATIO)]
   i3=sum(h3[o3+middle:o3+AW])+f3;n3=LN[int(i3/z3*RATIO)]
   i4=sum(h4[o4+middle:o4+AW])+f4;n4=LN[int(i4/z4*RATIO)]
   BK=BM=0
   if g0:
    m0=g0.get(A,0.0)*b0
    if m0:
     BK,BM=q0,AY
   if g1:
    m1=g1.get(A,0.0)*b1
    if m1:
     BK,BM=q1,AZ
   BY=A,N+(W if W<7 else 7),AT,C,AU
   BF,BO,z=[],BZ,0.0
   for AD,AH,CD in zip(AS,BY,CE):
    BP=z
    w0,w1,w2,w3,w4,w5,w6,w7,w8,w9,wa,wb,wc,wd,we,wf,wg,wh,wi=AD[AH]
    z=w0*x0+w1*x1+w2*x2+w3*x3+w4*x4+w5*x5+w6*x6+w7*x7+w8*y0+w9*y1+wa*y3+wb*n0+wc*n1+wd*n2+we*n3+wf*n4+wg*m0+wh*m1+wi*0.3
    if z>11.9:
     z=11.9
    elif z<-11.9:
     z=-11.9
    BF.append(z)
    if CD and(z>4.0 and BP>4.0 or z<-4.0 and BP<-4.0):
     BO=BQ
     break
   v=BO[A]
   g=0.0
   for w0,z in zip(v,BF):
    g+=w0*z
   if g>11.9:
    g=11.9
   elif g<-11.9:
    g=-11.9
   p=SQ[int(g*170.0+2048.0)]
   f=(g+8.0)*2.0 if-7.999<g<7.999 else 31.998 if g>0 else 0.002
   j=int(f)
   f-=j
   c0=BS[A]
   u0=c0[j]
   v0=c0[j+1]
   T=CH|A
   AE=BT.get(T)
   if AE is None:
    AE=BT[T]=CURVE[:]
   u1=AE[j]
   v1=AE[j+1]
   T=(BM<<5|BK)<<8|A
   c2=BU.get(T)
   if c2 is None:
    c2=BU[T]=CURVE[:]
   u2=c2[j]
   v2=c2[j+1]
   h=1.0-f
   q=int((p*0.05+(u0*h+v0*f)*0.3135+((u1+u2)*h+(v1+v2)*f)*0.31825)*65536.0)
   if q<1:
    q=1
   elif q>65535:
    q=65535
   X=(B>>16)*q
   if I:
    U=1 if G<X else 0
   else:
    U=BG[W]
   if U:
    B=X
    D=1.0-p
    go,K=HIST1,COUNT1
    f*=0.028
    h*=0.028
    c0[j]=u0+(1.0-u0)*h
    c0[j+1]=v0+(1.0-v0)*f
    AE[j]=u1+(1.0-u1)*h
    AE[j+1]=v1+(1.0-v1)*f
    c2[j]=u2+(1.0-u2)*h
    c2[j+1]=v2+(1.0-v2)*f
    CI=middle
    z0=i0+f0
    z1=i1+f1
    z2=i2+f2
    z3=i3+f3
    z4=i4+f4
    BH*=q
   else:
    B-=X
    if I:
     G-=X
    else:
     F+=X
    D=-p
    go,K=HIST0,COUNT0
    f=1.0-f*0.028
    h=1.0-h*0.028
    c0[j]=u0*h
    c0[j+1]=v0*f
    AE[j]=u1*h
    AE[j+1]=v1*f
    c2[j]=u2*h
    c2[j+1]=v2*f
    AW=middle
    z0+=f0-i0
    z1+=f1-i1
    z2+=f2-i2
    z3+=f3-i3
    z4+=f4-i4
    BH*=65536-q
   if B<0x100000000:
    B<<=24
    if I:
     G=pull(R,at,G)
     at+=3
    else:
     F=emit(L,F)
   if D>0.01 or D<-0.01:
    e=D*AN
    BO[A]=[w0+e*z for w0,z in zip(v,BF)]
    for AD,AH,z,e in zip(AS,BY,BF,(J,J,J,J*0.2,J*0.2)):
     e*=U-SQ[int(z*170.0+2048.0)]
     w0,w1,w2,w3,w4,w5,w6,w7,w8,w9,wa,wb,wc,wd,we,wf,wg,wh,wi=AD[AH]
     AD[AH]=[w0+e*x0,w1+e*x1,w2+e*x2,w3+e*x3,w4+e*x4,w5+e*x5,w6+e*x6,w7+e*x7,w8+e*y0,w9+e*y1,wa+e*y3,wb+e*n0,wc+e*n1,wd+e*n2,we+e*n3,wf+e*n4,wg+e*m0,wh+e*m1,wi+e*0.3]
    D*=0.2
    a0[c]=go[s0];a0[d]=K[r0];t0[s0]=x0+D
    a1[c]=go[s1];a1[d]=K[r1];t1[s1]=x1+D
    a2[c]=go[s2];t2[s2]=x2+D
    a3[c]=go[s3];a3[d]=K[r3];t3[s3]=x3+D
    a4[c]=go[s4];t4[s4]=x4+D
    a5[c]=go[s5];t5[s5]=x5+D
    a6[c]=go[s6];t6[s6]=x6+D
    a7[c]=go[s7];t7[s7]=x7+D
    t0[0]=t1[0]=t2[0]=t3[0]=t4[0]=t5[0]=t6[0]=t7[0]=0.0
   W+=1
   A=kids[A*2+U]
   if A>255:
    break
   c=c*2+U
   if c>15:
    C=0
    AJ=AB[:];AC=Y[:]
    q=a0[c]
    if q:a0=q;C+=1
    elif a0 is H:a0=AC
    else:a0[c]=a0=Y[:]
    q=a1[c]
    if q:a1=q;C+=1
    elif a1 is H:a1=AC
    else:a1[c]=a1=Y[:]
    q=a2[c]
    if q:a2=q;C+=1
    elif a2 is V:a2=AJ
    else:a2[c]=a2=AB[:]
    q=a3[c]
    if q:a3=q;C+=1
    elif a3 is H:a3=AC
    else:a3[c]=a3=Y[:]
    q=a4[c]
    if q:a4=q;C+=1
    elif a4 is V:a4=AJ
    else:a4[c]=a4=AB[:]
    q=a5[c]
    if q:a5=q;C+=1
    elif a5 is V:a5=AJ
    else:a5[c]=a5=AB[:]
    q=a6[c]
    if q:a6=q;C+=1
    elif a6 is V:a6=AJ
    else:a6[c]=a6=AB[:]
    q=a7[c]
    if q:a7=q;C+=1
    elif a7 is V:a7=AJ
    else:a7[c]=a7=AB[:]
    V=AJ;H=AC
    c=1
  E=A-256
  BB,CF=frexp(BH)
  BB+=BB-1.0
  BA=BW[AA]
  BA+=(16*W+1-CF-BB*(1.3465-0.3465*BB)-BA)*0.06
  BW[AA]=BA
  if BA>7.95:
   BN[AA]=15
  for AV,T in AK:
   AV[T]=E
  M.append(E)
  O=(O<<8|E)&0xffffffffffffffffffffffff
  AO+=W
  if J>AI:
   J=0.03/(1.0+0.0025*AO)
   if J<AI:
    J=AI
  if AN>0.0028:
   AN=0.005/(1.0+0.0025*AO)
   if AN<0.0028:
    AN=0.0028
  AG,BC,AQ,N,AT,AU=AM(E)
 return bytes(M)if I else finish(L,F,B)
def binary3(R,BD,I,BJ,S,AP,AI):
 kids,code,sign,Q=S.kids,S.code,S.sign,COUNT_LOGIT
 AB=EMPTY['H'];Z=EMPTY['C']
 M,L=bytearray(),bytearray()
 F,B,at=0,1<<56,7
 G,AX,BE,BL,AS,BZ,BQ,BS=setup(R,S,"CHC",2,1024,AP)
 AM=BJ(M).send
 AG,BC,AQ,N,AT,AU=AM(None)
 AD=AS[-1]
 BW,BN=[4.0]*128,[0]*128
 match,BX=matcher(M),S.middle
 O=AO=0
 J,AN=0.03,0.005
 for i in range(BD):
  AA=N>>3
  if BN[AA]:
   BN[AA]-=1
   B>>=8
   if I:
    E=min(G//B,255)
    G-=E*B
   else:
    E=R[i]
    F+=E*B
   if B<0x100000000:
    B<<=24
    if I:
     G=pull(R,at,G)
     at+=3
    else:
     F=emit(L,F)
   M.append(E)
   O=(O<<8|E)&0xffffffffffffffffffffffff
   AG,BC,AQ,N,AT,AU=AM(E)
   continue
  BH=1.0
  V=AB[:];P=Z[:]
  AL,AK=[P,V,P],[]
  C=visit(BE,AG,AX,AL,AK)
  a0,a1,a2=AL
  t1,=BL[AQ]
  AY,q0,b0,AZ,q1,b1=match(i,O)
  g0=sign[AY]if q0 else None
  g1=sign[AZ]if q1 else None
  m0=m1=0.0
  c1=O&255
  if not I:
   BG=code[R[i]]
  (h0,o0,z0,f0),(h1,o1,z1,f1)=BC
  CI,AW=0,256
  A,c,W=1,1,0
  while True:
   r0=a0[c];y0=Q[r0]
   s1=a1[c];x1=t1[s1]
   r2=a2[c];y2=Q[r2]
   middle=BX[A]
   i0=sum(h0[o0+middle:o0+AW])+f0;n0=LN[int(i0/z0*RATIO)]
   i1=sum(h1[o1+middle:o1+AW])+f1;n1=LN[int(i1/z1*RATIO)]
   m0=g0.get(A,0.0)*b0 if g0 else 0.0
   m1=g1.get(A,0.0)*b1 if g1 else 0.0
   AH=N+(W if W<7 else 7)
   w0,w1,w2,w3,w4,w5,w6,w7=v=AD[AH]
   z=w0*x1+w1*y0+w2*y2+w3*n0+w4*n1+w5*m0+w6*m1+w7*0.3
   if z>11.9:
    z=11.9
   elif z<-11.9:
    z=-11.9
   p=SQ[int(z*170.0+2048.0)]
   q=int(p*65536.0)
   if q<1:
    q=1
   elif q>65535:
    q=65535
   X=(B>>16)*q
   if I:
    U=1 if G<X else 0
   else:
    U=BG[W]
   if U:
    B=X
    D=1.0-p
    go,K=HIST1,COUNT1
    CI=middle
    z0=i0+f0
    z1=i1+f1
    BH*=q
   else:
    B-=X
    if I:
     G-=X
    else:
     F+=X
    D=-p
    go,K=HIST0,COUNT0
    AW=middle
    z0+=f0-i0
    z1+=f1-i1
    BH*=65536-q
   if B<0x100000000:
    B<<=24
    if I:
     G=pull(R,at,G)
     at+=3
    else:
     F=emit(L,F)
   if D>0.01 or D<-0.01:
    e=D*J
    AD[AH]=[w0+e*x1,w1+e*y0,w2+e*y2,w3+e*n0,w4+e*n1,w5+e*m0,w6+e*m1,w7+e*0.3]
    D*=0.2
    a0[c]=K[r0]
    a1[c]=go[s1];t1[s1]=x1+D
    a2[c]=K[r2]
    t1[0]=0.0
   W+=1
   A=kids[A*2+U]
   if A>255:
    break
   c=c*2+U
   if c>15:
    C=0
    AJ=AB[:];AF=Z[:]
    q=a0[c]
    if q:a0=q;C+=1
    elif a0 is P:a0=AF
    else:a0[c]=a0=Z[:]
    q=a1[c]
    if q:a1=q;C+=1
    elif a1 is V:a1=AJ
    else:a1[c]=a1=AB[:]
    q=a2[c]
    if q:a2=q;C+=1
    elif a2 is P:a2=AF
    else:a2[c]=a2=Z[:]
    V=AJ;P=AF
    c=1
  E=A-256
  BB,CF=frexp(BH)
  BB+=BB-1.0
  BA=BW[AA]
  BA+=(16*W+1-CF-BB*(1.3465-0.3465*BB)-BA)*0.06
  BW[AA]=BA
  if BA>7.95:
   BN[AA]=15
  for AV,T in AK:
   AV[T]=E
  M.append(E)
  O=(O<<8|E)&0xffffffffffffffffffffffff
  AO+=W
  if J>AI:
   J=0.03/(1.0+0.0025*AO)
   if J<AI:
    J=AI
  AG,BC,AQ,N,AT,AU=AM(E)
 return bytes(M)if I else finish(L,F,B)
