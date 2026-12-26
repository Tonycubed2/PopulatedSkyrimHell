import sys,struct,pickle,zlib;sys.path.insert(0,sys.argv[1])
P,T,RF,IP,OUT=sys.argv[2:7]
from nav import *
from navi import pv
CRC=0xE48B73F3
PN='Populated Skyrim Legendary.esp';TN='The Great Cities - Minor Cities and Towns.esp'
def sub(t,d):
    if len(d)>0xFFFF: return b'XXXX'+struct.pack('<HI',4,len(d))+t+b'\0\0'+d
    return t+struct.pack('<H',len(d))+d
def ser(n):
    b=n.head+struct.pack('<I',len(n.v))+b''.join(struct.pack('<3f',*v) for v in n.v)
    b+=struct.pack('<I',len(n.t))+b''.join(struct.pack('<3H3hHH',*t) for t in n.t)
    b+=struct.pack('<I',len(n.e))+b''.join(struct.pack('<IIh',*e) for e in n.e)
    b+=struct.pack('<I',len(n.d))+b''.join(struct.pack('<hII',*e) for e in n.d)
    return b+struct.pack('<I',len(n.c))+struct.pack('<%dh'%len(n.c),*n.c)+n.grid
def N(d):
    raw=dict(subs(d))[b'NVNM'];n=parse(raw);n.head=raw[:16];assert ser(n)==raw;return n
def adddoor(n,tri,ref,near=None):
    assert not n.t[tri][6]&0x400,'triangle already used by a door'
    n.t[tri][6]|=0x400;n.d.append([tri,CRC,ref]);return n
def nvmi(x,ref,fix=lambda i:i):
    o=pv(x);k=24;b=struct.pack('<I',fix(o.f))+x[4:24]
    for L in(o.merged,o.prefm): b+=struct.pack('<I',len(L))+b''.join(struct.pack('<I',fix(i)) for i in L)
    ds=[(a,fix(i)) for a,i in o.doors]+([(CRC,ref)] if ref else [])
    return b+struct.pack('<I',len(ds))+b''.join(struct.pack('<II',*q) for q in ds)+bytes([o.isl])+o.rest
def rec(sig,fl,fid,data,tail):
    if fl&0x40000: data=struct.pack('<I',len(data))+zlib.compress(data,9)
    return sig+struct.pack('<III',len(data),fl,fid)+tail+data
def nl(d): return list(subs(d))
def navidict(d): return {struct.unpack_from('<I',x)[0]:x for t,x in nl(d) if t==b'NVMI'}
def tri_at(n,x,y):
    o=[]
    for i,t in enumerate(n.t):
        a,b,c=[n.v[j] for j in t[:3]];d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if not d:continue
        u=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/d;v=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/d
        if min(u,v,1-u-v)>=0:o.append((i,u*a[2]+v*b[2]+(1-u-v)*c[2]))
    return o
_,_,pr=load(P);_,_,tr=load(T);ref=pickle.load(open(RF,'rb'));II=pickle.load(open(IP,'rb'))
US='unofficial skyrim special edition patch.esp'
uss={**{f:x[1] for f,x in ref[US][1].items()},**{f:x[1] for f,x in II[US].items()}}
ussN=navidict(ref[US][2][2])
pn={f:d for s,f,g,d,c,p in pr if s==b'NAVM'};tn={f:d for s,f,g,d,c,p in tr if s==b'NAVM'}
pN=next(d for s,f,g,d,c,p in pr if s==b'NAVI');tNd=next(d for s,f,g,d,c,p in tr if s==b'NAVI');tN=navidict(tNd)
vN=navidict(ref['Skyrim.esm'][2][2])
DOOR={0x1689A:(0x5089E0F,441),0xA8243:(0x508A768,275),0xA6E7B:(0x508AA1B,None)}
# ---- main plugin: rebuild
newnav={};newtri={}
for f,(dr,tri) in DOOR.items():
    n=N(uss[f]);assert not any(e[1]>>24 for e in n.e) and not any(d[2]>>24 for d in n.d)
    old=next(d for d in N(pn[f]).d if d[2]==dr)
    if tri is None:
        om=N(pn[f]);c=[sum(om.v[j][k] for j in om.t[old[0]][:3])/3 for k in range(3)]
        h=[q for q in tri_at(n,-535,-646) if abs(q[1]-c[2])<60];print('Drunken Huntsman old tri',old[0],c,'new candidates',h);assert len(h)==1;tri=h[0][0]
        newtri[dr]=tri
    else: assert old[0]==tri
    newnav[f]=ser(adddoor(n,tri,dr))
DROPNAVM={0xE808A}
def fixnavi(d):
    o=b'';dropped=[]
    for t,x in nl(d):
        if t==b'NVMI':
            f=struct.unpack_from('<I',x)[0]
            if f in DROPNAVM or (f not in pn and vN.get(f)==x): dropped.append(f);continue
            if f in DOOR: x=nvmi(ussN[f],DOOR[f][0])
        o+=sub(t,x)
    print('NAVI entries dropped',[hex(i) for i in dropped]);return o
f0=open(P,'rb').read();cnt=[0]
def walk(p,e):
    o=b''
    while p<e:
        sig=f0[p:p+4];z=struct.unpack_from('<I',f0,p+4)[0]
        if sig==b'GRUP':
            b=walk(p+24,p+z)
            if b or z==24: o+=b'GRUP'+struct.pack('<I',len(b)+24)+f0[p+8:p+24]+b;cnt[0]+=1
            p+=z;continue
        fl,fid=struct.unpack_from('<II',f0,p+8);raw=f0[p:p+24+z];p+=24+z
        if sig==b'NAVM' and fid in DROPNAVM: continue
        cnt[0]+=1
        if sig==b'NAVM' and fid in newnav: raw=rec(sig,fl,fid,sub(b'NVNM',newnav[fid]),raw[16:24])
        elif sig==b'NAVI': raw=rec(sig,fl,fid,fixnavi(pN),raw[16:24])
        elif sig==b'REFR' and fid in newtri:
            d=b''.join(sub(t,struct.pack('<Ihh',*struct.unpack('<I',x[:4]),newtri[fid],0) if t==b'XNDP' else x) for t,x in nl(raw[24:]));raw=rec(sig,fl,fid,d,raw[16:24])
        o+=raw
    return o
hs=struct.unpack_from('<I',f0,4)[0];body=walk(24+hs,len(f0));h=bytearray(f0[:24+hs])
i=h.index(b'HEDR');oldc=struct.unpack_from('<I',h,i+10)[0];struct.pack_into('<I',h,i+10,cnt[0]);print('HEDR count',oldc,'->',cnt[0])
open(OUT+'/'+PN,'wb').write(bytes(h)+body)
# ---- The Great Cities patch: masters Skyrim(0) TGC(1) PCTV(2)
def ft(i):  # TGC file index -> patch index
    k=i>>24;assert k in(0,4),hex(i);return (i&0xFFFFFF)|({0:0,4:1}[k]<<24)
TD={0x1689A:(0x5089E0F,137),0x100F4B:(0x508A7A6,379),0xA8243:(0x508A768,275),0x105918:(0x508A74C,425)}
tail=struct.pack('<IHH',0,44,0)
raws={}
def scan(b,p,e,ctx,o):
    while p<e:
        s=b[p:p+4];z=struct.unpack_from('<I',b,p+4)[0]
        if s==b'GRUP': scan(b,p+24,p+z,ctx+[b[p+8:p+24]],o);p+=z
        else: o[(struct.unpack_from('<I',b,p+12)[0])]=(b[p:p+24+z],ctx);p+=24+z
    return o
praw=scan(f0,24+hs,len(f0),[],{});t0=open(T,'rb').read();traw=scan(t0,24+struct.unpack_from('<I',t0,4)[0],len(t0),[],{})
def data(r):
    d=r[24:]; return zlib.decompress(d[4:]) if struct.unpack_from('<I',r,8)[0]&0x40000 else d
n_=[0]
def grp(lab,ty,b): n_[0]+=1;return b'GRUP'+struct.pack('<III',len(b)+24,lab,ty)+b'\0'*8+b
def cellrec(raw,src): # copy CELL/WRLD override, remapped
    n_[0]+=1;return raw
navm={}
for f,(dr,tri) in TD.items():
    n=N(tn[f])
    for e in n.e:e[1]=ft(e[1])
    for d in n.d:d[2]=ft(d[2])
    navm[f]=rec(b'NAVM',0x40000,f,sub(b'NVNM',ser(adddoor(n,tri,dr))),tail)
print('cells: '); 
for f in TD:
    ctx=traw[f][1];cid=struct.unpack_from('<I',ctx[-1])[0]
    print(hex(f),hex(cid),'TGC cell subs',[(t,x.hex()[:40]) for t,x in nl(data(traw[cid][0]))])
    print('     PCTV cell subs',[(t,x.hex()[:40]) for t,x in nl(data(praw[cid][0]))])
print('0xd74 T',[(t,x.hex()[:40]) for t,x in nl(data(traw[0xd74][0]))],'P',[(t,x.hex()[:40]) for t,x in nl(data(praw[0xd74][0]))])
print('WRLD T',[(t,len(x)) for t,x in nl(data(traw[0x3c][0]))],'P',[(t,len(x)) for t,x in nl(data(praw[0x3c][0]))])
pickle.dump((navm,TD),open('/home/claude/work/pp.pkl','wb'))
