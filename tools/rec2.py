import sys,struct,zlib
from collections import Counter,defaultdict
u=lambda x,o=0:struct.unpack_from('<I',x,o)[0]
def subs(d):
    p=0;big=None;o=[]
    while p+6<=len(d):
        t=d[p:p+4];n=struct.unpack_from('<H',d,p+4)[0];p+=6
        if t==b'XXXX': big=u(d,p);p+=n;continue
        if big is not None:n=big;big=None
        o.append((t,d[p:p+n]));p+=n
    if p!=len(d):o.append((b'!BAD',b''))
    return o
def load(P):
    f=open(P,'rb').read();R={};dup=[];errs=[]
    hs=u(f,4);H=subs(f[24:24+hs]);hdr=(u(f,8),struct.unpack_from('<H',f,20)[0],H)
    def walk(p,e,c):
        while p<e:
            s=f[p:p+4];z=u(f,p+4)
            if s==b'GRUP':
                l,t=struct.unpack_from('<II',f,p+8)
                if p+z>e:errs.append(('grpoverrun',p))
                walk(p+24,p+z,c+[(t,l)]);p+=z;continue
            fl,fid=struct.unpack_from('<II',f,p+8);ver=struct.unpack_from('<H',f,p+20)[0];d=f[p+24:p+24+z]
            if fl&0x40000:
                try:d=zlib.decompress(d[4:])
                except Exception as x:errs.append(('zlib',hex(fid)));d=b''
            if fid in R:dup.append(hex(fid))
            R[fid]=(s.decode('latin1'),fl,ver,subs(d),c);p+=24+z
        if p!=e:errs.append(('size',p,e))
    walk(24+hs,len(f),[]);return hdr,R,dup,errs
