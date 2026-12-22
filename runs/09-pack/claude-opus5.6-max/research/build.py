"""Generates codec/ from the templates: python-level loop unrolling is the only way to afford this many models per bit."""
import ast, io, keyword, re, subprocess, sys, tokenize
from pathlib import Path
HERE=Path(__file__).resolve().parent; OUT=HERE.parent/"codec"

def strip(src):
    """Remove docstrings and comments (the commented originals are the templates)."""
    lines=src.split("\n"); cut=set()
    for n in ast.walk(ast.parse(src)):
        if isinstance(n,(ast.FunctionDef,ast.ClassDef,ast.Module)) and ast.get_docstring(n,False) is not None: cut|=set(range(n.body[0].lineno-1,n.body[0].end_lineno))
    com={t.start[0]-1:t.start[1] for t in tokenize.generate_tokens(io.StringIO(src).readline) if t.type==tokenize.COMMENT}
    out=[]
    for i,l in enumerate(lines):
        if i in cut: continue
        if i in com:
            l=l[:com[i]].rstrip()
            if not l: continue
        out.append(l)
    return "\n".join(out)

def tight(src, unit=1):
    """Shrink indentation to `unit` spaces per level and drop blanks next to operators; comments and strings stay intact."""
    lines=src.split("\n"); toks=[t for t in tokenize.generate_tokens(io.StringIO(src).readline) if t.type not in (tokenize.INDENT,tokenize.DEDENT,tokenize.NEWLINE,tokenize.NL,tokenize.ENDMARKER)]
    out=[]; row=0; k=0
    while row<len(lines):
        cur=[t for t in toks[k:k+400] if t.start[0]==row+1]; k+=len(cur)
        if not cur: out.append("") ; row+=1; continue
        ind=cur[0].start[1]; s=" "*((ind+3)//4*unit); prev=None
        for t in cur:
            if prev is not None and t.start[1]>prev.end[1]:
                if t.type==tokenize.COMMENT: s+="  "
                elif t.type!=tokenize.OP and prev.type!=tokenize.OP or (t.type==tokenize.OP and t.string in "[(" and prev.type==tokenize.NAME and keyword.iskeyword(prev.string)): s+=" "
            s+=t.string; prev=t
        out+=s.split("\n"); row=cur[-1].end[0]
    r="\n".join(out); assert ast.dump(ast.parse(r))==ast.dump(ast.parse(src)); return r

def core(name, N, wi=0.12, lr=0.02, lrmin=0.001, lrdec=0.0001, sm=0.04, aw=0.45, ar=0.05, eps=0.006, apms=2):
    """Per-symbol/per-decision loop mixing N hashed contexts, the match model, the numeric expert and a bias."""
    K=range(N); E=N+3; Q=range(E); o=[]; a=o.append
    j=lambda f,r=Q,s=", ": s.join(f%((i,)*f.count("%d")) for i in r)
    a(f'def {name}(rc, syms, n, tree, ctx, size, warm):')
    a(f'    """{N} hashed contexts, match model, numeric expert and bias; weights are the sum of three selected sets; {apms} APM(s).')
    a(f'\n    The first `warm` symbols are known to both sides: they train the model but are not coded.\n    """')
    a(f'    enc = rc.enc or warm > 0')
    a(f'    left, right, depth, nn, code, clen = tree.left, tree.right, tree.depth, tree.nn, tree.code, tree.size')
    a(f'    T = bytearray(size + nn + 1)')
    a(f'    n0, n1, sq = N0, N1, SQ')
    a(f'    {j("X%d",K," = XI[:]; ")} = XI[:]')
    a(f'    zero = [0.0] * {E}\n    init = [{wi}] * {N+2} + [0.0]')
    a(f'    WU = [init] * nn\n    WV = [zero] * 2200\n    WW = [zero] * 4096')
    if apms==2: a('    A1 = {}\n    ga = A1.get')
    a('    A2 = {}\n    gb = A2.get')
    a(f'    low = value = 0.0\n    pos = y = sym = bits = 0\n    rng = 281474976710656.0\n    buf = ()\n    emit = [].append\n    cap = 1 << 30\n    out = ()')
    a(f'    send = ctx.send\n    c = next(ctx)\n    count = 0')
    a(f'    for i in range(n):')
    a(f'        if i == warm:\n            enc = rc.enc\n            count = 0\n            rng = rc.rng')
    a(f'            if enc:\n                low = rc.low\n                out = rc.out\n                emit = out.append\n                cap = rc.cap\n            else:\n                value, pos = rc.value, rc.pos\n                buf = rc.buf + [0.0] * 8')
    a(f'        {j("b%d",K)}, kb, kc, k1, k2, md, mx, nd = c')
    a(f'        md = md.get\n        nd = nd.get\n        wc = WW[kc]')
    a(f'        rate = {lr} / (1.0 + {lrdec} * count)\n        if rate < {lrmin}:\n            rate = {lrmin}')
    a(f'        if enc:\n            sym = syms[i]\n            bits = code[sym]')
    a(f'        if len(out) > cap:\n            break')
    a(f'        node = 0')
    a(f'        while node >= 0:')
    for i in K: a(f'            i{i} = b{i} + node; s{i} = T[i{i}]; x{i} = X{i}[s{i}]')
    a(f'            x{N} = md(node, 0.0) * mx')
    a(f'            x{N+1} = nd(node, 0.0)')
    a(f'            db = kb + depth[node]')
    a(f'            {j("u%d")} = WU[node]')
    a(f'            {j("v%d")} = WV[db]')
    a(f'            {j("w%d")} = wc')
    def dot(t,z): return f'({" + ".join("("+" + ".join(f"{q}{i}" for q in t)+f") * x{i}" for i in range(E-1))} + ({" + ".join(f"{q}{E-1}" for q in t)}) * 0.3{z})'
    clamp=lambda v: f'            if {v} > 23.99:\n                {v} = 23.99\n            elif {v} < 0.01:\n                {v} = 0.01'
    a(f'            d = {dot("uvw"," + 12.0")}'); a(clamp("d"))
    a(f'            p = sq[int(d * 256.0)]')
    a(f'            d *= 2.0\n            j = int(d)\n            d -= j\n            q = j + 1')
    if apms==2: a(f'            a = ga(k1 + node)\n            if a is None:\n                a = A1[k1 + node] = APM0[:]')
    a(f'            b = gb(k2 + node)\n            if b is None:\n                b = A2[k2 + node] = APM0[:]')
    if apms==2:
        a(f'            r0 = a[j]; r1 = a[q]; r2 = b[j]; r3 = b[q]')
        a(f'            r = rng * (p * {1-2*aw:.4g} + (r0 + r2 + (r1 - r0 + r3 - r2) * d) * {aw}) // 1.0')
    else:
        a(f'            r2 = b[j]; r3 = b[q]')
        a(f'            r = rng * (p * {1-aw:.4g} + (r2 + (r3 - r2) * d) * {aw}) // 1.0')
    a(f'            if enc:')
    a(f'                y = bits & 1\n                bits >>= 1')
    a(f'                if y:\n                    rng = r\n                else:\n                    low += r\n                    rng -= r')
    a(f'                while rng < 4294967296.0:\n                    r = low // 4294967296.0\n                    emit(r)\n                    low = (low - r * 4294967296.0) * 65536.0\n                    rng *= 65536.0')
    a(f'            else:')
    a(f'                if value < r:\n                    rng = r\n                    y = 1\n                else:\n                    value -= r\n                    rng -= r\n                    y = 0')
    a(f'                while rng < 4294967296.0:\n                    rng *= 65536.0\n                    value = value * 65536.0 + buf[pos]\n                    pos += 1')
    a(f'            h = d * {ar}\n            d = {ar} - h')
    a(f'            if y:')
    a(f'                {"a[j] = r0 + (1.0 - r0) * d; a[q] = r1 + (1.0 - r1) * h; " if apms==2 else ""}b[j] = r2 + (1.0 - r2) * d; b[q] = r3 + (1.0 - r3) * h')
    a(f'                p = 1.0 - p\n                l = right[node]')
    a(f'                if p > {eps}:\n                    {j("T[i%d] = n1[s%d]",K,"; ")}')
    a(f'                else:\n                    node = l\n                    continue')
    a(f'            else:')
    a(f'                {"a[j] = r0 - r0 * d; a[q] = r1 - r1 * h; " if apms==2 else ""}b[j] = r2 - r2 * d; b[q] = r3 - r3 * h')
    a(f'                l = left[node]')
    a(f'                if p > {eps}:\n                    p = -p\n                    {j("T[i%d] = n0[s%d]",K,"; ")}')
    a(f'                else:\n                    node = l\n                    continue')
    a(f'            d = p * rate')
    a(f'            {j("d%d = d * x%d",range(E-1),"; ")}; d{E-1} = d * 0.3')
    a(f'            WU[node] = [{j("u%d + d%d")}]')
    a(f'            WV[db] = [{j("v%d + d%d")}]')
    a(f'            wc = [{j("w%d + d%d")}]')
    a(f'            p *= {sm}')
    for i in K: a(f'            if s{i}: X{i}[s{i}] = x{i} + p')
    a(f'            node = l')
    a(f'        WW[kc] = wc')
    a(f'        if not enc:\n            sym = ~node\n            syms.append(sym)')
    a(f'        count += clen[sym]')
    a(f'        c = send(sym)')
    a(f'    rc.rng = rng')
    a(f'    if enc:\n        rc.low = low')
    a(f'    else:\n        rc.value, rc.pos = value, pos')
    return "\n".join(o)+"\n"

def vcore(name, H, S, C, win, lr=0.02, lrmin=0.002, sm=0.05, eps=0.002):
    """Loop coding fixed-width integers bit by bit: H histogram experts (off when their table is None), S residual-shape
    experts (off when their gain is None), C context tables; win codes inside a window around the prediction."""
    E=H+S+C+1; o=[]; Q=range(E); hs=range(H); ss=range(S); cs=range(C)
    def L(ind, *txt):
        for t in txt: o.append("    "*ind+t)
    j=lambda f,r=Q,s=", ": s.join(f%((i,)*f.count("%d")) for i in r)
    def put(ind, cond=None):    # range coder step for bit y with r = share of y=1
        L(ind,"if enc:"); 
        if cond: L(ind+1,cond)
        L(ind+1,"if y:"); L(ind+2,"rng = r"); L(ind+1,"else:"); L(ind+2,"low += r","rng -= r")
        L(ind+1,"while rng < 4294967296.0:"); L(ind+2,"r = low // 4294967296.0","emit(r)","low = (low - r * 4294967296.0) * 65536.0","rng *= 65536.0")
        L(ind,"else:"); L(ind+1,"if value < r:"); L(ind+2,"rng = r","y = 1"); L(ind+1,"else:"); L(ind+2,"value -= r","rng -= r","y = 0")
        L(ind+1,"while rng < 4294967296.0:"); L(ind+2,"rng *= 65536.0","value = value * 65536.0 + buf[pos]","pos += 1")
    names=["f","w"]+[n for h in hs for n in (f"R{h}",f"t{h}")]+[n for s in ss for n in (f"m{s}",f"g{s}",f"o{s}",f"l{s}")]+[f"b{c}" for c in cs]+(["base","kw"] if win else [])
    L(0,f"def {name}(rc, xs, n, gen, nf):")
    L(1,f'"""{H} histogram and {S} residual-shape experts, {C} contexts{", coded inside a window around the prediction" if win else ""}."""')
    L(1,"enc = rc.enc","sq, st, F = SQ, STC, below",f"WA = [[0.3] * {H+S} + [0.1] * {C} + [0.0]] * (nf * 64)",f"WB = [[0.0] * {E}] * nf")
    if C: L(1,"T = bytearray(4194304)","n0, n1 = N0, N1",f'{j("X%d",cs," = XI[:]; ")} = XI[:]')
    if S and not win: L(1,"; ".join(f"G{s} = D{s} = E{s} = x{H+s} = 0.0" for s in ss))
    L(1,"low = value = 0.0","pos = y = x = count = 0","rng = rc.rng","buf = out = ()","cap = 1 << 30","pin = 0.999","if enc:"); L(2,"low = rc.low","out = rc.out","emit = out.append","cap = rc.cap"); L(1,"else:"); L(2,"value, pos = rc.value, rc.pos","buf = rc.buf + [0.0] * 8")
    L(1,"send = gen.send","c = next(gen)","for i in range(n):"); L(2,"if len(out) > cap:"); L(3,"break")
    L(2,", ".join(names)+" = c","if enc:"); L(3,"x = xs[i]"); L(2,"lo = 0","bit = w - 1","j = f * 64")
    if win:
        L(2,"if kw:"); L(3,"r = rng * pin // 1.0"); put(3,"y = base <= x < base + (1 << kw)")
        L(3,"if y:"); L(4,"pin += (0.9999 - pin) * 0.005","lo = base","bit = kw - 1","j += 64 - kw"); L(3,"else:"); L(4,"pin -= (pin - 0.5) * 0.005")
    L(2,"hi = lo + (2 << bit)")
    for h in hs:
        L(2,f"if t{h}:"); L(3,f"A{h} = F(lo - R{h}, t{h})",f"Z{h} = F(hi - R{h}, t{h})")
        if win: L(2,"else:"); L(3,f"A{h} = Z{h} = 0.0")
    if S:
        d=2
        if not win: L(2,"if g0:"); d=3
        for s in ss:
            for v,e_ in (("D","lo"),("E","hi")): L(d,f"z = {e_} * g{s} + m{s}","k = int(z) if z > 0.0 else 0",f"{v}{s} = 0.0 if z <= 0.0 else 1.0 if z >= 96.0 else o{s}[k] + l{s}[k] * z")
    L(2,f"rate = {lr} / (1.0 + 0.0001 * count)",f"if rate < {lrmin}:"); L(3,f"rate = {lrmin}"); L(2,"count += bit + 1",f'{j("v%d")} = WB[f]',"while bit >= 0:")
    L(3,"mid = lo + (1 << bit)")
    for h in hs:
        d=3
        if win: L(3,f"if t{h}:"); d=4
        L(d,f"M{h} = F(mid - R{h}, t{h})",f"d = Z{h} - A{h}",f"x{h} = st[int((Z{h} - M{h}) / d * 4095.9)] if d > 1e-9 else 3.9 if R{h} >= mid else -3.9")
        if win: L(3,"else:"); L(4,f"M{h} = x{h} = 0.0")
    d=3
    if S and not win: L(3,"if g0:"); d=4
    for s in ss:
        L(d,f"z = mid * g{s} + m{s}","if z <= 0.0:"); L(d+1,f"G{s} = 0.0"); L(d,"elif z >= 96.0:"); L(d+1,f"G{s} = 1.0"); L(d,"else:"); L(d+1,"k = int(z)",f"G{s} = o{s}[k] + l{s}[k] * z")
        L(d,f"d = E{s} - D{s}",f"x{H+s} = st[int((E{s} - G{s}) / d * 4095.9)] if d > 1e-9 else 3.9 if z < 48.0 else -3.9")
    if C:
        L(3,"k = ((1 << w - 1 - bit) + (lo >> bit + 1)) * 0x9E3779B1")
        for c in cs: L(3,f"i{c} = b{c} + k & 4194303; s{c} = T[i{c}]; x{H+S+c} = X{c}[s{c}]")
    L(3,f'{j("u%d")} = WA[j + bit]',f'd = {j("(u%d + v%d) * x%d",range(E-1)," + ")} + (u{E-1} + v{E-1}) * 0.3 + 12.0',"if d > 23.99:"); L(4,"d = 23.99"); L(3,"elif d < 0.01:"); L(4,"d = 0.01")
    L(3,"p = sq[int(d * 256.0)]","r = rng * p // 1.0"); put(3,"y = (x - lo >> bit) & 1")
    L(3,"if y:"); L(4,"p = 1.0 - p","lo = mid"); 
    for h in hs: L(4,f"A{h} = M{h}")
    for s in ss: L(4,f"D{s} = G{s}")
    if C: L(4,j("T[i%d] = n1[s%d]",cs,"; "))
    L(3,"else:"); L(4,"p = -p")
    for h in hs: L(4,f"Z{h} = M{h}")
    for s in ss: L(4,f"E{s} = G{s}")
    if C: L(4,j("T[i%d] = n0[s%d]",cs,"; "))
    L(3,f"if p > {eps} or p < -{eps}:"); L(4,"d = p * rate",f'{j("d%d = d * x%d",range(E-1),"; ")}; d{E-1} = d * 0.3',f'WA[j + bit] = [{j("u%d + d%d")}]',"; ".join(f"v{i} += d{i}" for i in Q))
    if C:
        L(4,f"p *= {sm}")
        for c in cs: L(4,f"if s{c}: X{c}[s{c}] = x{H+S+c} + p")
    L(3,"bit -= 1"); L(2,f'WB[f] = [{j("v%d")}]',"if not enc:"); L(3,"xs.append(lo)"); L(2,"c = send(lo)")
    L(1,"rc.rng = rng","if enc:"); L(2,"rc.low = low"); L(1,"else:"); L(2,"rc.value, rc.pos = value, pos")
    return "\n".join(o)+"\n"

HEAD='"""%s Generated and compacted by research/build.py; the commented source is research/tmpl_%s.py."""\n'
def pack85(raw):
    """Printable form of bytes: 4 bytes -> 5 characters of '#'..'w' (no double quote; used in a raw string)."""
    raw+=bytes(-len(raw)%4); s=""
    for i in range(0,len(raw),4):
        v=int.from_bytes(raw[i:i+4],"big"); t=""
        for _ in range(5): t=chr(35+v%85)+t; v//=85
        s+=t
    return s

def main():
    write("",0)
    # the warm-up text is stored compressed by this very codec
    text=(HERE/"primer.txt").read_text(); prog=("import sys;sys.path.insert(0,%r);import codec;from cmbase import Encoder;t=[ord(c) for c in sys.stdin.read()];"
        "rc=Encoder();codec._text(rc,t,len(t),0);sys.stdout.buffer.write(rc.finish())"%str(OUT))
    raw=subprocess.run([sys.executable,"-B","-c",prog],input=text.encode(),capture_output=True,check=True).stdout
    write(pack85(raw),len(text)); print("primer",len(text),"->",len(raw))

def write(primer,count):
    r=lambda n:(HERE/n).read_text()
    for p in OUT.glob("*.py"): p.unlink()
    text="from cmbase import APM0, M32, N0, N1, P10, SQ, ST, XI, Diffs, below, kind\n\n\n"+core("mixbig",18)+"\n\n"+core("mixfew",12,aw=0.35*2,eps=0.015,apms=1)+"\n\n"+r("tmpl_text.py")
    num="from math import frexp\nfrom struct import pack, unpack\n\nfrom cmbase import M32, N0, N1, SQ, ST, XI, Diffs, _exp, below\n\n\n"+r("tmpl_num.py")+"\n\n"+vcore("signal",1,2,0,True)+"\n\n"+vcore("fields",2,2,4,False)
    (OUT/"cmbase.py").write_text(HEAD%("Tables, counters, trees, range coder.","base")+tight(strip(r("tmpl_base.py"))).lstrip())
    (OUT/"cmtext.py").write_text(HEAD%("Context mixing for text and bytes.","text")+tight(strip(text)))
    (OUT/"cmnum.py").write_text(HEAD%("Numeric engine.","num")+tight(strip(num)))
    (OUT/"codec.py").write_text(tight(r("tmpl_codec.py").replace("@PRIMER@",primer).replace("@PRIMED@",str(count))))
    s={p.name:p.stat().st_size for p in OUT.glob("*.py")}; print(s,"total",sum(s.values()))
if __name__=="__main__": main()
