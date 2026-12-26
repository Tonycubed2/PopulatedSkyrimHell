import struct,zlib,sys,mmap
def subs(d):
    i=0;big=None
    while i+6<=len(d):
        t=d[i:i+4];n=struct.unpack_from('<H',d,i+4)[0];i+=6
        if t==b'XXXX': big=struct.unpack_from('<I',d,i)[0];i+=n;continue
        if big is not None:n=big;big=None
        yield t,d[i:i+n];i+=n
class NM: pass
def parse(b):
    o=NM();p=0
    o.ver,o.magic,o.ws=struct.unpack_from('<III',b,0)
    o.locraw=b[12:16];o.gy,o.gx=struct.unpack_from('<hh',b,12);o.cell=struct.unpack_from('<I',b,12)[0]
    p=16
    n,=struct.unpack_from('<I',b,p);p+=4;o.v=[struct.unpack_from('<3f',b,p+12*i) for i in range(n)];p+=12*n
    n,=struct.unpack_from('<I',b,p);p+=4;o.t=[list(struct.unpack_from('<3H3hHH',b,p+16*i)) for i in range(n)];p+=16*n
    n,=struct.unpack_from('<I',b,p);p+=4;o.e=[list(struct.unpack_from('<IIh',b,p+10*i)) for i in range(n)];p+=10*n
    n,=struct.unpack_from('<I',b,p);p+=4;o.d=[list(struct.unpack_from('<hII',b,p+10*i)) for i in range(n)];p+=10*n
    n,=struct.unpack_from('<I',b,p);p+=4;o.c=list(struct.unpack_from('<%dh'%n,b,p));p+=2*n
    o.grid=b[p:]
    return o
def load(path,want=(b'NAVM',b'NAVI')):
    f=open(path,'rb');m=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
    hs=struct.unpack_from('<I',m,4)[0]
    h=m[24:24+hs];masters=[d[:-1].decode('latin1') for t,d in subs(h) if t==b'MAST'];fl=struct.unpack_from('<I',m,8)[0]
    out=[];p=24+hs
    def walk(p,e,ctx):
        while p<e:
            sig=m[p:p+4];sz=struct.unpack_from('<I',m,p+4)[0]
            if sig==b'GRUP':
                lab,gt=struct.unpack_from('<II',m,p+8)
                if gt==0 and struct.pack('<I',lab) not in (b'CELL',b'WRLD',b'NAVI'): p+=sz;continue
                walk(p+24,p+sz,ctx+[(gt,lab)]);p+=sz
            else:
                if sig in want:
                    flg,fid=struct.unpack_from('<II',m,p+8);d=m[p+24:p+24+sz]
                    if flg&0x40000: d=zlib.decompress(d[4:])
                    out.append((sig,fid,flg,d,ctx,p))
                p+=24+sz
    walk(p,len(m),[])
    return masters,fl,out
