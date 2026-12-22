"""xver.py c|d codec_dir in out : compress/decompress with whatever interpreter runs this"""
import sys,resource; sys.path.insert(0,sys.argv[2]); import codec
a,_,i,o=sys.argv[1:]; d=open(i,'rb').read(); r=(codec.compress if a=='c' else codec.decompress)(d); open(o,'wb').write(r)
print(sys.version.split()[0],a,len(d),"->",len(r),"peak MB",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024)
