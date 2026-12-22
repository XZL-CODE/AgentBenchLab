"""Context mixing for text and bytes. Generated and compacted by research/build.py; the commented source is research/tmpl_text.py."""
from cmbase import APM0,M32,N0,N1,P10,SQ,ST,XI,Diffs,below,kind


def mixbig(rc,syms,n,tree,ctx,size,warm):
 enc=rc.enc or warm>0
 left,right,depth,nn,code,clen=tree.left,tree.right,tree.depth,tree.nn,tree.code,tree.size
 T=bytearray(size+nn+1)
 n0,n1,sq=N0,N1,SQ
 X0=XI[:];X1=XI[:];X2=XI[:];X3=XI[:];X4=XI[:];X5=XI[:];X6=XI[:];X7=XI[:];X8=XI[:];X9=XI[:];X10=XI[:];X11=XI[:];X12=XI[:];X13=XI[:];X14=XI[:];X15=XI[:];X16=XI[:];X17=XI[:]
 zero=[0.0]*21
 init=[0.12]*20+[0.0]
 WU=[init]*nn
 WV=[zero]*2200
 WW=[zero]*4096
 A1={}
 ga=A1.get
 A2={}
 gb=A2.get
 low=value=0.0
 pos=y=sym=bits=0
 rng=281474976710656.0
 buf=()
 emit=[].append
 cap=1<<30
 out=()
 send=ctx.send
 c=next(ctx)
 count=0
 for i in range(n):
  if i==warm:
   enc=rc.enc
   count=0
   rng=rc.rng
   if enc:
    low=rc.low
    out=rc.out
    emit=out.append
    cap=rc.cap
   else:
    value,pos=rc.value,rc.pos
    buf=rc.buf+[0.0]*8
  b0,b1,b2,b3,b4,b5,b6,b7,b8,b9,b10,b11,b12,b13,b14,b15,b16,b17,kb,kc,k1,k2,md,mx,nd=c
  md=md.get
  nd=nd.get
  wc=WW[kc]
  rate=0.02/(1.0+0.0001*count)
  if rate<0.001:
   rate=0.001
  if enc:
   sym=syms[i]
   bits=code[sym]
  if len(out)>cap:
   break
  node=0
  while node>=0:
   i0=b0+node;s0=T[i0];x0=X0[s0]
   i1=b1+node;s1=T[i1];x1=X1[s1]
   i2=b2+node;s2=T[i2];x2=X2[s2]
   i3=b3+node;s3=T[i3];x3=X3[s3]
   i4=b4+node;s4=T[i4];x4=X4[s4]
   i5=b5+node;s5=T[i5];x5=X5[s5]
   i6=b6+node;s6=T[i6];x6=X6[s6]
   i7=b7+node;s7=T[i7];x7=X7[s7]
   i8=b8+node;s8=T[i8];x8=X8[s8]
   i9=b9+node;s9=T[i9];x9=X9[s9]
   i10=b10+node;s10=T[i10];x10=X10[s10]
   i11=b11+node;s11=T[i11];x11=X11[s11]
   i12=b12+node;s12=T[i12];x12=X12[s12]
   i13=b13+node;s13=T[i13];x13=X13[s13]
   i14=b14+node;s14=T[i14];x14=X14[s14]
   i15=b15+node;s15=T[i15];x15=X15[s15]
   i16=b16+node;s16=T[i16];x16=X16[s16]
   i17=b17+node;s17=T[i17];x17=X17[s17]
   x18=md(node,0.0)*mx
   x19=nd(node,0.0)
   db=kb+depth[node]
   u0,u1,u2,u3,u4,u5,u6,u7,u8,u9,u10,u11,u12,u13,u14,u15,u16,u17,u18,u19,u20=WU[node]
   v0,v1,v2,v3,v4,v5,v6,v7,v8,v9,v10,v11,v12,v13,v14,v15,v16,v17,v18,v19,v20=WV[db]
   w0,w1,w2,w3,w4,w5,w6,w7,w8,w9,w10,w11,w12,w13,w14,w15,w16,w17,w18,w19,w20=wc
   d=((u0+v0+w0)*x0+(u1+v1+w1)*x1+(u2+v2+w2)*x2+(u3+v3+w3)*x3+(u4+v4+w4)*x4+(u5+v5+w5)*x5+(u6+v6+w6)*x6+(u7+v7+w7)*x7+(u8+v8+w8)*x8+(u9+v9+w9)*x9+(u10+v10+w10)*x10+(u11+v11+w11)*x11+(u12+v12+w12)*x12+(u13+v13+w13)*x13+(u14+v14+w14)*x14+(u15+v15+w15)*x15+(u16+v16+w16)*x16+(u17+v17+w17)*x17+(u18+v18+w18)*x18+(u19+v19+w19)*x19+(u20+v20+w20)*0.3+12.0)
   if d>23.99:
    d=23.99
   elif d<0.01:
    d=0.01
   p=sq[int(d*256.0)]
   d*=2.0
   j=int(d)
   d-=j
   q=j+1
   a=ga(k1+node)
   if a is None:
    a=A1[k1+node]=APM0[:]
   b=gb(k2+node)
   if b is None:
    b=A2[k2+node]=APM0[:]
   r0=a[j];r1=a[q];r2=b[j];r3=b[q]
   r=rng*(p*0.1+(r0+r2+(r1-r0+r3-r2)*d)*0.45)//1.0
   if enc:
    y=bits&1
    bits>>=1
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
   h=d*0.05
   d=0.05-h
   if y:
    a[j]=r0+(1.0-r0)*d;a[q]=r1+(1.0-r1)*h;b[j]=r2+(1.0-r2)*d;b[q]=r3+(1.0-r3)*h
    p=1.0-p
    l=right[node]
    if p>0.006:
     T[i0]=n1[s0];T[i1]=n1[s1];T[i2]=n1[s2];T[i3]=n1[s3];T[i4]=n1[s4];T[i5]=n1[s5];T[i6]=n1[s6];T[i7]=n1[s7];T[i8]=n1[s8];T[i9]=n1[s9];T[i10]=n1[s10];T[i11]=n1[s11];T[i12]=n1[s12];T[i13]=n1[s13];T[i14]=n1[s14];T[i15]=n1[s15];T[i16]=n1[s16];T[i17]=n1[s17]
    else:
     node=l
     continue
   else:
    a[j]=r0-r0*d;a[q]=r1-r1*h;b[j]=r2-r2*d;b[q]=r3-r3*h
    l=left[node]
    if p>0.006:
     p=-p
     T[i0]=n0[s0];T[i1]=n0[s1];T[i2]=n0[s2];T[i3]=n0[s3];T[i4]=n0[s4];T[i5]=n0[s5];T[i6]=n0[s6];T[i7]=n0[s7];T[i8]=n0[s8];T[i9]=n0[s9];T[i10]=n0[s10];T[i11]=n0[s11];T[i12]=n0[s12];T[i13]=n0[s13];T[i14]=n0[s14];T[i15]=n0[s15];T[i16]=n0[s16];T[i17]=n0[s17]
    else:
     node=l
     continue
   d=p*rate
   d0=d*x0;d1=d*x1;d2=d*x2;d3=d*x3;d4=d*x4;d5=d*x5;d6=d*x6;d7=d*x7;d8=d*x8;d9=d*x9;d10=d*x10;d11=d*x11;d12=d*x12;d13=d*x13;d14=d*x14;d15=d*x15;d16=d*x16;d17=d*x17;d18=d*x18;d19=d*x19;d20=d*0.3
   WU[node]=[u0+d0,u1+d1,u2+d2,u3+d3,u4+d4,u5+d5,u6+d6,u7+d7,u8+d8,u9+d9,u10+d10,u11+d11,u12+d12,u13+d13,u14+d14,u15+d15,u16+d16,u17+d17,u18+d18,u19+d19,u20+d20]
   WV[db]=[v0+d0,v1+d1,v2+d2,v3+d3,v4+d4,v5+d5,v6+d6,v7+d7,v8+d8,v9+d9,v10+d10,v11+d11,v12+d12,v13+d13,v14+d14,v15+d15,v16+d16,v17+d17,v18+d18,v19+d19,v20+d20]
   wc=[w0+d0,w1+d1,w2+d2,w3+d3,w4+d4,w5+d5,w6+d6,w7+d7,w8+d8,w9+d9,w10+d10,w11+d11,w12+d12,w13+d13,w14+d14,w15+d15,w16+d16,w17+d17,w18+d18,w19+d19,w20+d20]
   p*=0.04
   if s0:X0[s0]=x0+p
   if s1:X1[s1]=x1+p
   if s2:X2[s2]=x2+p
   if s3:X3[s3]=x3+p
   if s4:X4[s4]=x4+p
   if s5:X5[s5]=x5+p
   if s6:X6[s6]=x6+p
   if s7:X7[s7]=x7+p
   if s8:X8[s8]=x8+p
   if s9:X9[s9]=x9+p
   if s10:X10[s10]=x10+p
   if s11:X11[s11]=x11+p
   if s12:X12[s12]=x12+p
   if s13:X13[s13]=x13+p
   if s14:X14[s14]=x14+p
   if s15:X15[s15]=x15+p
   if s16:X16[s16]=x16+p
   if s17:X17[s17]=x17+p
   node=l
  WW[kc]=wc
  if not enc:
   sym=~node
   syms.append(sym)
  count+=clen[sym]
  c=send(sym)
 rc.rng=rng
 if enc:
  rc.low=low
 else:
  rc.value,rc.pos=value,pos


def mixfew(rc,syms,n,tree,ctx,size,warm):
 enc=rc.enc or warm>0
 left,right,depth,nn,code,clen=tree.left,tree.right,tree.depth,tree.nn,tree.code,tree.size
 T=bytearray(size+nn+1)
 n0,n1,sq=N0,N1,SQ
 X0=XI[:];X1=XI[:];X2=XI[:];X3=XI[:];X4=XI[:];X5=XI[:];X6=XI[:];X7=XI[:];X8=XI[:];X9=XI[:];X10=XI[:];X11=XI[:]
 zero=[0.0]*15
 init=[0.12]*14+[0.0]
 WU=[init]*nn
 WV=[zero]*2200
 WW=[zero]*4096
 A2={}
 gb=A2.get
 low=value=0.0
 pos=y=sym=bits=0
 rng=281474976710656.0
 buf=()
 emit=[].append
 cap=1<<30
 out=()
 send=ctx.send
 c=next(ctx)
 count=0
 for i in range(n):
  if i==warm:
   enc=rc.enc
   count=0
   rng=rc.rng
   if enc:
    low=rc.low
    out=rc.out
    emit=out.append
    cap=rc.cap
   else:
    value,pos=rc.value,rc.pos
    buf=rc.buf+[0.0]*8
  b0,b1,b2,b3,b4,b5,b6,b7,b8,b9,b10,b11,kb,kc,k1,k2,md,mx,nd=c
  md=md.get
  nd=nd.get
  wc=WW[kc]
  rate=0.02/(1.0+0.0001*count)
  if rate<0.001:
   rate=0.001
  if enc:
   sym=syms[i]
   bits=code[sym]
  if len(out)>cap:
   break
  node=0
  while node>=0:
   i0=b0+node;s0=T[i0];x0=X0[s0]
   i1=b1+node;s1=T[i1];x1=X1[s1]
   i2=b2+node;s2=T[i2];x2=X2[s2]
   i3=b3+node;s3=T[i3];x3=X3[s3]
   i4=b4+node;s4=T[i4];x4=X4[s4]
   i5=b5+node;s5=T[i5];x5=X5[s5]
   i6=b6+node;s6=T[i6];x6=X6[s6]
   i7=b7+node;s7=T[i7];x7=X7[s7]
   i8=b8+node;s8=T[i8];x8=X8[s8]
   i9=b9+node;s9=T[i9];x9=X9[s9]
   i10=b10+node;s10=T[i10];x10=X10[s10]
   i11=b11+node;s11=T[i11];x11=X11[s11]
   x12=md(node,0.0)*mx
   x13=nd(node,0.0)
   db=kb+depth[node]
   u0,u1,u2,u3,u4,u5,u6,u7,u8,u9,u10,u11,u12,u13,u14=WU[node]
   v0,v1,v2,v3,v4,v5,v6,v7,v8,v9,v10,v11,v12,v13,v14=WV[db]
   w0,w1,w2,w3,w4,w5,w6,w7,w8,w9,w10,w11,w12,w13,w14=wc
   d=((u0+v0+w0)*x0+(u1+v1+w1)*x1+(u2+v2+w2)*x2+(u3+v3+w3)*x3+(u4+v4+w4)*x4+(u5+v5+w5)*x5+(u6+v6+w6)*x6+(u7+v7+w7)*x7+(u8+v8+w8)*x8+(u9+v9+w9)*x9+(u10+v10+w10)*x10+(u11+v11+w11)*x11+(u12+v12+w12)*x12+(u13+v13+w13)*x13+(u14+v14+w14)*0.3+12.0)
   if d>23.99:
    d=23.99
   elif d<0.01:
    d=0.01
   p=sq[int(d*256.0)]
   d*=2.0
   j=int(d)
   d-=j
   q=j+1
   b=gb(k2+node)
   if b is None:
    b=A2[k2+node]=APM0[:]
   r2=b[j];r3=b[q]
   r=rng*(p*0.3+(r2+(r3-r2)*d)*0.7)//1.0
   if enc:
    y=bits&1
    bits>>=1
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
   h=d*0.05
   d=0.05-h
   if y:
    b[j]=r2+(1.0-r2)*d;b[q]=r3+(1.0-r3)*h
    p=1.0-p
    l=right[node]
    if p>0.015:
     T[i0]=n1[s0];T[i1]=n1[s1];T[i2]=n1[s2];T[i3]=n1[s3];T[i4]=n1[s4];T[i5]=n1[s5];T[i6]=n1[s6];T[i7]=n1[s7];T[i8]=n1[s8];T[i9]=n1[s9];T[i10]=n1[s10];T[i11]=n1[s11]
    else:
     node=l
     continue
   else:
    b[j]=r2-r2*d;b[q]=r3-r3*h
    l=left[node]
    if p>0.015:
     p=-p
     T[i0]=n0[s0];T[i1]=n0[s1];T[i2]=n0[s2];T[i3]=n0[s3];T[i4]=n0[s4];T[i5]=n0[s5];T[i6]=n0[s6];T[i7]=n0[s7];T[i8]=n0[s8];T[i9]=n0[s9];T[i10]=n0[s10];T[i11]=n0[s11]
    else:
     node=l
     continue
   d=p*rate
   d0=d*x0;d1=d*x1;d2=d*x2;d3=d*x3;d4=d*x4;d5=d*x5;d6=d*x6;d7=d*x7;d8=d*x8;d9=d*x9;d10=d*x10;d11=d*x11;d12=d*x12;d13=d*x13;d14=d*0.3
   WU[node]=[u0+d0,u1+d1,u2+d2,u3+d3,u4+d4,u5+d5,u6+d6,u7+d7,u8+d8,u9+d9,u10+d10,u11+d11,u12+d12,u13+d13,u14+d14]
   WV[db]=[v0+d0,v1+d1,v2+d2,v3+d3,v4+d4,v5+d5,v6+d6,v7+d7,v8+d8,v9+d9,v10+d10,v11+d11,v12+d12,v13+d13,v14+d14]
   wc=[w0+d0,w1+d1,w2+d2,w3+d3,w4+d4,w5+d5,w6+d6,w7+d7,w8+d8,w9+d9,w10+d10,w11+d11,w12+d12,w13+d13,w14+d14]
   p*=0.04
   if s0:X0[s0]=x0+p
   if s1:X1[s1]=x1+p
   if s2:X2[s2]=x2+p
   if s3:X3[s3]=x3+p
   if s4:X4[s4]=x4+p
   if s5:X5[s5]=x5+p
   if s6:X6[s6]=x6+p
   if s7:X7[s7]=x7+p
   if s8:X8[s8]=x8+p
   if s9:X9[s9]=x9+p
   if s10:X10[s10]=x10+p
   if s11:X11[s11]=x11+p
   node=l
  WW[kc]=wc
  if not enc:
   sym=~node
   syms.append(sym)
  count+=clen[sym]
  c=send(sym)
 rc.rng=rng
 if enc:
  rc.low=low
 else:
  rc.value,rc.pos=value,pos


def widths(r,tab):
 V,dec,w,fixed=r
 if fixed:
  return (w,)
 ws=[w]
 q=P10[w-1]*P10[dec]
 if w>1 and below(q-V,tab)-below(1-q-V,tab)>0.002:
  ws.append(w-1)
 q*=10
 if below(q-V,tab)-below(1-q-V,tab)<tab[0][65]+tab[5][-1]+tab[2][65]-0.002:
  ws.append(w+1)
 return ws


def digits(r,tab,ws,neg,idg,dd,iv):
 V,dec,w,fixed=r
 got={}
 other=0.0
 if neg:
  def B(v):
   return-below(1-v-V,tab)
 else:
  def B(v):
   return below(v-V,tab)
 if dd<0:
  sc=P10[dec]
  if idg:
   if idg in ws:
    other=B((iv+1)*sc)-B(iv*sc)
   if not iv and not fixed:
    ws=()
  elif not neg and not fixed:
   other=below(-V,tab)+tab[2][65]
  spans=[(P10[k-idg-1]*sc,k>1 and not idg and not fixed)for k in ws if k>idg]
 else:
  spans=((P10[dec-dd-1],False),)
 aim=-V if neg else V
 for q,first in spans:
  base=iv*10*q
  e=(aim-base)//q
  e=first if e<first else 9 if e>9 else e
  lo=B(base+first*q)
  hi=B(base+10*q)
  left=hi-lo
  if left<1e-9:
   continue
  a=lo if e==first else B(base+e*q)
  b=hi if e==9 else B(base+(e+1)*q)
  got[e]=got.get(e,0.0)+b-a
  lim=left*0.002
  x=e
  while a-lo>lim:
   x-=1
   c=lo if x==first else B(base+x*q)
   got[x]=got.get(x,0.0)+a-c
   a=c
  x=e+1
  while hi-b>lim:
   c=hi if x==9 else B(base+(x+1)*q)
   got[x]=got.get(x,0.0)+c-b
   b=c
   x+=1
 return got,other


def text_ctx(alpha,tree,P,few):
 sign,path=tree.sign,tree.path
 index={c:s for s,c in enumerate(alpha)}
 tails={d:path[index[48+d]]for d in range(10)if 48+d in index}
 stem=()
 if tails:
  q=list(tails.values())
  k=0
  while k<min(map(len,q))and all(p[k]==q[0][k]for p in q):
   k+=1
  stem=q[0][:k]
  tails={d:p[k:]for d,p in tails.items()}
 attr=[]
 for c in alpha:
  k=kind(c)
  letter=k in (0,1,4,7)
  low=c+32 if k==4 else c
  fmt=1 if k<2 else 2 if k==3 else 3 if k==4 else 4 if c>127 else c+5
  group=3 if c==10 else 1 if letter else 2 if k==3 else 4 if c==95 else 5 if c in (45,46)or c>127 else 0
  attr.append((c,group,low+1,fmt&255,k))
 sh=8 if len(alpha)<=256 else 16
 m1=(1<<sh)-1
 m2=(1<<2*sh)-1
 m3=(1<<3*sh)-1
 m4=(1<<4*sh)-1
 m6=(1<<6*sh)-1
 m7=(1<<7*sh)-1
 M64=(1<<64)-1
 hist=f64=w0=w1=w2=l1=l2=0
 S=[]
 pf=[0]
 cf=[0]
 fld=fst=fp=fe=fh=pfh=nl=i=0
 sep=11
 seen={}
 mp=ml=0
 mconf=[min(5.0,1.0+k*0.15)for k in range(33)]
 mprob=[SQ[int((v+12.0)*256.0)]for v in mconf]
 mcnt=[5.5]*33
 lb=0
 k1c=k2c=0
 lst=tok=ftok=pre=nlen=tlen=0
 TAG,STG,WTG=0x1234567,0x2345671,0x3456712
 tag,stg=TAG,STG
 neg=idg=iv=0
 dd=-1
 term=10
 num=True
 ref=None
 refs={}
 hists={}
 tab=ws=None
 empty={}
 while True:
  nd=empty
  if ref:
   if dd==ref[1]>0:
    got=empty
    q=1.0
   else:
    got,q=digits(ref,tab,ws,neg&1,idg,dd,iv)
   tot={}
   nd={}
   m=0.0
   for d,v in got.items():
    if d in tails:
     m+=v
     for node,b in tails[d]:
      tot[node]=tot.get(node,0.0)+v
      if b:
       nd[node]=nd.get(node,0.0)+v
   for node,b in stem:
    tot[node]=m
    if b:
     nd[node]=m
   if q>1e-9:
    c=index.get(45 if not idg else 46 if dd<0<ref[1]else term)
    if c is not None:
     for node,b in path[c]:
      tot[node]=tot.get(node,0.0)+q
      if b:
       nd[node]=nd.get(node,0.0)+q
   for node,m in tot.items():
    m=nd.get(node,0.0)/m if m>1e-12 else 0.5
    nd[node]=ST[4 if m<0.001 else 4091 if m>0.999 else int(m*4096.0)]
  off=i-fst
  p=fp+off
  if p<fe:
   fa=S[p]+1
   fan=S[p+1]+1 if p+1<i else 0
  else:
   fa=fan=0
  n7=nlen+tlen
  a=(
   (hist&m1)*0x9E3779B97F4A7C15%P,
   (hist&m2)*0xC2B2AE3D27D4EB4F%P,
   (hist&m3)*0x165667B19E3779F9%P,
   w0*0xFF51AFD7ED558CCD%P,
   (w0*0x9FB21C651E98DF25+w1)*0xC4CEB9FE1A85EC53%P,
   (lst*0x9E3779B1+nlen+64*tlen)*0xA0761D6478BD642F%P,
   f64*0xE7037ED1A0B428DB%P,
   (((fa<<16|fan)<<16|fld)<<16|off)*0x589965CC75374CC3%P,
   (stg*0x9E3779B1+pre)*0x1D8E4E27C47D124F%P,
   (w0*0x9FB21C651E98DF25+w2)*0x9C6E6877736C46E3%P,
   (sep<<12|off&4095)*0xC4CEB9FE1A85EC53%P,
   (hist&m6)*0x85EBCA77C2B2AE63%P)
  if not few:
   a+=(
    (hist&m4)*0x27D4EB2F165667C5%P,
    (fa<<20|fld)*0x8EBC6AF09C88C6E3%P,
    (l1<<21|l2)*0xEB44ACCAB455D165%P,
    (w0*65536+(0 if f64&255==1 else f64&65535))*0xD6E8FEB86659FD93%P,
    (lst<<20|hist&m1)*0xFF51AFD7ED558CCD%P,
    pfh*0xA24BAED4963EE407%P)
  s=yield a+(k2c|k1c,(stg+(n7 if n7<7 else 7)*0x9E3779B1&M32)*0x9E3779B1>>20&4095,
      (hist&m1)<<12,(f64&0xFFFFFF)<<12,sign[S[mp]]if ml else empty,mconf[lb],nd)
  c,g,low,fmt,k=attr[s]
  S.append(s)
  i+=1
  if ml:
   q=mprob[lb]
   q+=((S[mp]==s)-q)/mcnt[lb]
   if mcnt[lb]<250.0:
    mcnt[lb]+=1.0
   q=0.5 if q<0.5 else 0.9998 if q>0.9998 else q
   mprob[lb]=q
   mconf[lb]=ST[int(q*4096.0)]
  hist=(hist<<sh|s)&m7
  k2c=k1c<<4&1023
  k1c=k<<2
  f64=(f64<<8|fmt)&M64
  if ml and S[mp]==s:
   ml+=1
   mp+=1
  else:
   ml=0
  if i>=7:
   if not ml:
    mp=seen.get(hist,0)
    if mp:
     ml=7
     while ml<400 and ml<mp and S[mp-1-ml]==S[i-1-ml]:
      ml+=1
   seen[hist]=i
   lb=ml if ml<16 else 16+(ml-16>>2)if ml<32 else min(31,20+(ml-32>>4))
  if g==1:
   w0=(w0+low)*0x2F0B4C47&M32
   l2=l1
   l1=low
  elif w0:
   w2=w1
   w1=w0
   w0=0
  if g==3:
   pf=cf
   cf=[i]
   fst=i
   fp=pf[0]
   fe=pf[1]if len(pf)>1 else i
   nl=i
   fld=fh=0
   sep=c<<8|(f64>>8&255)
  elif g==0 or g==5 and c>127:
   fld+=1
   fst=i
   cf.append(i)
   if fld<len(pf):
    fp=pf[fld]
    fe=pf[fld+1]if fld+1<len(pf)else nl
   else:
    fe=0
   if fh:
    pfh=fh
   fh=0
   sep=c<<8|(f64>>8&255)
  else:
   fh=(fh+c+1)*0x3C6EF372+77&M32
  done=True
  if num:
   if g==2:
    if nlen<18:
     iv=iv*10+c-48
    if dd<0:
     idg+=1
     if idg==2 and iv<10:
      neg|=2
    else:
     dd+=1
    done=False
   elif c==46 and idg and dd<0:
    dd=0
    done=False
   elif c==45 and ref and not idg and not neg:
    neg=1
    done=False
   else:
    ref=None
    num=False
    if idg:
     dec=dd if dd>0 else 0
     if idg+dec<16:
      v=-iv if neg&1 else iv
      r=refs.get(tag)
      if r and r[1]==dec:
       h=hists.get(stg)
       if h is None:
        h=hists[stg]=Diffs()
       h.rate(v-r[0],idg+dec)
       h.add(v-r[0])
      refs[tag]=(v,dec,idg,neg>1)
     tag=(tag+35)*0x2C1B3C6D&M32
     stg=(stg+35)*0x2C1B3C6D&M32
     lst=(lst+35)*0x297A2D39&M32
     if dd==0:
      tag=(tag+46)*0x2C1B3C6D&M32
      stg=(stg+46)*0x2C1B3C6D&M32
     term=c
    elif neg:
     tag=(tag+45)*0x2C1B3C6D&M32
     stg=(stg+45)*0x2C1B3C6D&M32
  if done:
   if g==1 or g==4 or g==2 and tlen:
    tok=(tok+c+1)*0x2F0B4C47&M32
    tlen+=tlen<20
    pre=(pre+c+300)*0x1B873593&M32
   else:
    if tlen:
     ftok=ftok or tok
     tag=tok*0x2C1B3C6D&M32
     stg=WTG
     lst=(lst+87)*0x297A2D39&M32
     tok=0
    if g==3:
     tag=(TAG+ftok)*0x2C1B3C6D&M32
     ftok=0
     stg=STG
     lst=0
    else:
     tag=(tag+c+1)*0x2C1B3C6D&M32
     stg=(stg+c+1)*0x2C1B3C6D&M32
     lst=(lst+c+1)*0x297A2D39&M32
    num=True
    tlen=nlen=pre=neg=idg=iv=0
    dd=-1
    ref=refs.get(tag)
    if ref:
     h=hists.get(stg)
     if h is None:
      h=hists[stg]=Diffs()
     if h.score<0.2:
      ref=None
     else:
      if h.adds<9 or (h.adds-h.last)*8>=h.adds:
       h.prepare()
      tab=h.tab
      ws=widths(ref,tab)
  else:
   nlen+=1
   pre=(pre+c+1)*0x1B873593&M32
   if idg+(dd if dd>0 else 0)>15 or ref and dd>ref[1]:
    ref=None


def byte_ctx(alpha,tree,P,R,few):
 sign=[None]*256
 for c,p in zip(alpha,tree.sign):
  sign[c]=p
 fmts=[]
 for c in range(256):
  k=kind(c)
  fmts.append((1 if k<2 else 2 if k==3 else 3 if k==4 else 4 if c>127 else c+5)&255)
 M64=(1<<64)-1
 S=[0]*R*2
 lead=len(S)
 hist=f64=w0=off=i=lb=mp=ml=0
 sep=11
 seen={}
 mconf=[min(5.0,1.0+k*0.15)for k in range(33)]
 mprob=[SQ[int((v+12.0)*256.0)]for v in mconf]
 mcnt=[5.5]*33
 empty={}
 while True:
  col=i%R
  N=S[-R]
  o2=hist&65535
  a=(
   (hist&255)*0x9E3779B97F4A7C15%P,
   o2*0xC2B2AE3D27D4EB4F%P,
   (hist&0xE0E0E0E0)*0x165667B19E3779F9%P,
   (hist>>24&255|hist>>48&0xFF00)*0x27D4EB2F165667C5%P,
   (col<<8|N)*0x85EBCA77C2B2AE63%P,
   (sep<<12|off&4095)*0xC4CEB9FE1A85EC53%P,
   (hist&0xFF00FF00)*0x9FB21C651E98DF25%P,
   w0*0xFF51AFD7ED558CCD%P,
   (hist&0xF0F0)*0xA0761D6478BD642F%P,
   (hist&0xFFFF0000)*0x8EBC6AF09C88C6E3%P,
   (hist&0xFF00FF)*0x589965CC75374CC3%P,
   f64*0xE7037ED1A0B428DB%P)
  if not few:
   a+=(
    (hist&0xFFFFFF)*0x1D8E4E27C47D124F%P,
    (hist&M32)*0xEB44ACCAB455D165%P,
    (col+1)*0x9C6E6877736C46E3%P,
    (N<<8|S[-2*R])*0xD6E8FEB86659FD93%P,
    12345,
    (hist&0xFFFF00)*0xA24BAED4963EE407%P)
  s=alpha[(yield a+(hist<<1&0x1C0|hist>>10&0x38|hist>>21&7,col&4095,
      (hist&255)<<8,(f64&0xFFFFFF)<<8,sign[S[mp]]if ml else empty,mconf[lb],empty))]
  S.append(s)
  i+=1
  if ml:
   q=mprob[lb]
   q+=((S[mp]==s)-q)/mcnt[lb]
   if mcnt[lb]<250.0:
    mcnt[lb]+=1.0
   q=0.5 if q<0.5 else 0.9998 if q>0.9998 else q
   mprob[lb]=q
   mconf[lb]=ST[int(q*4096.0)]
   if S[mp]==s:
    ml+=1
    mp+=1
   else:
    ml=0
  fmt=f64&255
  f64=(f64<<8|fmts[s])&M64
  hist=(hist<<8|s)&M64
  if i>=7:
   k=hist&0xFFFFFFFFFFFFFF
   if not ml:
    mp=seen.get(k,0)
    if mp:
     ml=7
     j=i+lead
     while ml<400 and ml<mp and S[mp-1-ml]==S[j-1-ml]:
      ml+=1
   seen[k]=i+lead
   lb=ml if ml<16 else 16+(ml-16>>2)if ml<32 else min(31,20+(ml-32>>4))
  k=fmts[s]
  if k==1 or k==3 or k==4:
   w0=(w0+(s|32))*0x2F0B4C47&M32
  else:
   w0=0
   if k!=2 and s!=95 and s!=46 and s!=45:
    off=0
    sep=s<<8|fmt
    continue
  off+=1
