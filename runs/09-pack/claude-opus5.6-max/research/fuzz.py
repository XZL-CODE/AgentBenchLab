"""Randomised round trips. usage: fuzz.py seed seconds [maxlen]   Builds inputs from many generators, splices and corrupts them."""
import sys,os,random,time,struct,math,glob
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','codec')); import codec; codec.STRICT=True
seed,secs=int(sys.argv[1]),float(sys.argv[2]); MX=int(sys.argv[3]) if len(sys.argv)>3 else 6000; R=random.Random(seed)
pool=[open(f,'rb').read() for f in sorted(glob.glob(os.path.join(os.path.dirname(__file__),'corpus/dev/*')))+sorted(glob.glob(os.path.join(os.path.dirname(__file__),'../samples/*')))]
def piece():
    k=R.randrange(16); n=R.choice((1,2,3,7,8,9,31,63,64,65,100,255,256,257,1000,R.randrange(1,MX)))
    if k==0: return bytes(R.getrandbits(8) for _ in range(n))
    if k==1: return bytes([R.randrange(256)])*n
    if k in (2,3,4,5): b=R.choice(pool); a=R.randrange(len(b)); return b[a:a+n]
    if k==6: s=R.choice((1,2,4,8)); v=R.randrange(1<<8*s); d=R.choice((1,3,50,1000)); o=[]; 
    if k==6:
        for _ in range(n//s): v=(v+R.randrange(-d,d+1))%(1<<8*s); o.append(v.to_bytes(s,R.choice(('little','little','big')) if n<100 else 'little'))
        return b''.join(o)
    if k==7: f=R.choice('fd'); a=R.uniform(0,.5); q=R.choice((None,0,1,2,3)); v=[R.gauss(0,1)+50*math.sin(i*a) for i in range(n//4)]; return struct.pack('<%d%s'%(len(v),f),*(v if q is None else [round(x,q) for x in v]))
    if k==8: return ''.join(chr(R.choice((R.randrange(32,127),R.randrange(0x4e00,0x5e00),R.randrange(0xa0,0x2000),0x1f600+R.randrange(50),10))) for _ in range(n//3+1)).encode()
    if k==9: return ''.join(R.choice(('%d','%.2f','-%d.5','%05d','.%d','%d.','-','--','\n',',',' ','a%d'))%(() if False else (R.randrange(10**R.randrange(1,18)),)) if False else R.choice(('1','23','-4.5','0007','.','-','\n',',',' ','x9','99999999999999999','3.14','1e5',':','/')) for _ in range(n)).encode()
    if k==10: w=R.randrange(3,40); return b''.join(struct.pack('<IHb',i*R.randrange(1,3),R.randrange(5),R.randrange(-9,9))+bytes(w) for i in range(n//(w+7)+1))
    if k==11: r=R.randrange(16,300); return bytes(int(128+100*math.sin(i%r/9)+R.gauss(0,2))&255 for i in range(n))
    if k==12: return ''.join(R.choice('abc \n') for _ in range(n)).encode('utf-16')
    if k==13: return bytes(R.choice((0,255)) for _ in range(n))
    if k==14: return b'BM'+struct.pack('<IHHIIiiHHIIiiII',n,0,0,54,40,R.randrange(1,60),R.randrange(1,60),1,R.choice((8,24,32,1)),0,0,0,0,0,0)+bytes(R.getrandbits(4) for _ in range(n))
    return R.choice((b'P5\n%d %d\n255\n',b'P6 %d %d 255\n'))%(R.randrange(1,50),R.randrange(1,50))+bytes(R.getrandbits(3) for _ in range(n))
FD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'fails'); t0=time.time(); c=bad=0; tot=out=0; slow=0
while time.time()-t0<secs:
    d=b''.join(piece() for _ in range(R.choice((1,1,1,2,3,5))))[:131072]
    if R.random()<.2 and d: d=bytearray(d); [d.__setitem__(R.randrange(len(d)),R.randrange(256)) for _ in range(R.randrange(1,6))]; d=bytes(d)
    try:
        t=time.process_time(); b=codec.compress(d); ok=codec.decompress(b)==d; slow=max(slow,time.process_time()-t)
        if len(b)>len(d)+1: ok=False
    except Exception as e: ok=False; print("EXC",type(e).__name__,e)
    c+=1; tot+=len(d); out+=len(b)
    if not ok: bad+=1; (os.makedirs(FD,exist_ok=True),open(os.path.join(FD,'%d_%d'%(seed,c)),'wb'))[1].write(d); print("FAIL",seed,c,len(d))
print(f"seed {seed}: {c} inputs, {bad} failures, {tot} -> {out} bytes, slowest pair {slow:.1f}s")
