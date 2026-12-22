"""Round-trip edge cases through the real entry points in this process. usage: edge.py [quick]"""
import sys,random,time,struct,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','codec'))
import codec; codec.STRICT=True
R=random.Random(5); rb=lambda n:bytes(R.getrandbits(8) for _ in range(n))
C={
 'empty':b'','one':b'a','nul':b'\0','ff':b'\xff','two':b'ab','three':b'\xe4\xbd\xa0','bom8':b'\xef\xbb\xbf','bom8text':b'\xef\xbb\xbfhello world\r\n'*5,
 'bom16':b'\xff\xfe','bom16be':b'\xfe\xff','u16le':'\ufeff你好, world \U0001F600 test\r\n'.encode('utf-16-le')*20,'u16be':'\ufeffabc def ghi\n'.encode('utf-16-be')*20,'u16lone':b'\xff\xfe\x00\xd8a\0\x00\xdc\x00\xd8','u16odd':b'\xff\xfea\0b',
 'trunc_utf8':'中文文本测试，截断。'.encode()*20+b'\xe4\xbd','surrogate_utf8':b'\xed\xa0\x80abc'*9,'latin1':'café déjà vu\n'.encode('latin-1')*30,'gbk':'这是一个测试文件，用来检验编码。\n'.encode('gbk')*20,
 'zeros1k':bytes(1000),'aaaa':b'a'*5000,'ab':b'ab'*3000,'nl':b'\n'*777,'crlf':b'\r\n'*500,'digits':b'0123456789'*300,'neg':b'-1,-2,-3.5,--4,-.5,1.2.3.4,00012,-0.0,1e5,99999999999999999999999,\n'*40,
 'dots':b'...1..2...3.-.-.\n'*50,'minus':b'-\n--\n-1-\n'*50,'bigint':(b'%d\n'*50)%tuple(10**k+k for k in range(50)),'ctrl':bytes(range(32))*20,'all256':bytes(range(256))*8,'desc':bytes(range(255,-1,-1))*5,
 'rand16':rb(16),'rand63':rb(63),'rand64':rb(64),'rand65':rb(65),'rand300':rb(300),'rand5000':rb(5000),'hex':rb(1500).hex().encode(),'low2':bytes(R.choice(b'\x00\x01') for _ in range(3000)),'dna':bytes(R.choice(b'ACGT') for _ in range(4000)),
 'f32nan':struct.pack('<200f',*([float('nan'),float('inf'),-float('inf'),-0.0,0.0,1e-45,3.4e38,-3.4e38]*25)),'f64nan':struct.pack('<200d',*([float('nan'),float('inf'),-0.0,5e-324,1.7e308,-1.7e308,0.1,1e15]*25)),
 'f64dec':struct.pack('<500d',*[round(R.gauss(20,3),2) for _ in range(500)]),'f32dec':struct.pack('<500f',*[round(R.gauss(20,3),1) for _ in range(500)]),'f64be':struct.pack('>400d',*[i*0.25 for i in range(400)]),
 'i64':struct.pack('<300q',*[1700000000000000+i*250000+R.randrange(99) for i in range(300)]),'i32ext':struct.pack('<300i',*[R.choice((-2**31,2**31-1,0,-1)) for _ in range(300)]),'u64max':b'\xff'*2400,'i16sat':struct.pack('<900h',*[R.choice((-32768,32767)) for _ in range(900)]),
 'step':b''.join(struct.pack('<IHb',i,i%7,-i%100) for i in range(400)),'bmpbad':b'BM'+rb(60),'bmpzero':b'BM'+bytes(100),'bmplie':b'BM'+struct.pack('<IIIIiiHH',99,0,54,40,100,100,1,24)+rb(500),'text+nul':b'abc\0def\0'*200,'longline':b'x'*300+b' '+b'y'*3000,
 'emoji':'😀😁😂🤣😃'.encode()*60,'fullcjk':''.join(chr(0x4e00+R.randrange(20000)) for _ in range(1500)).encode(),'astral':''.join(chr(0x10000+R.randrange(60000)) for _ in range(400)).encode(),'nonchar':'\uffff\ufffe\u0080\u07ff\u0800\U0010ffff'.encode()*20,
}
quick='quick' in sys.argv; bad=0; t0=time.process_time()
for k,d in C.items():
    try:
        t=time.process_time(); b=codec.compress(d); o=codec.decompress(b); ok=o==d and isinstance(b,bytes) and isinstance(o,bytes)
        if not ok or not quick: print(f"{k:14} {len(d):6} -> {len(b):6} mode {b[0] if b else '-'} {'ok' if ok else 'FAIL'} {time.process_time()-t:.2f}s")
    except Exception as e: ok=False; print(f"{k:14} {len(d):6} EXCEPTION {type(e).__name__}: {e}")
    bad+=not ok
print(len(C),"cases,",bad,"failures,",f"{time.process_time()-t0:.1f}s")
