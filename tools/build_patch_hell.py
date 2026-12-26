import sys
exec(open(sys.argv[1]+'/build_hell.py').read().split('navm={}')[0].replace('0:0,4:1','0:0,4:2'))
P3=lambda i:(i&0xFFFFFF)|({0:0,1:1,5:3}[i>>24]<<24)
navm={}
for f,(dr,tri) in TD.items():
    n=N(tn[f])
    for e in n.e:e[1]=ft(e[1])
    for d in n.d:d[2]=ft(d[2])
    navm[f]=rec(b'NAVM',0x40000,f,sub(b'NVNM',ser(adddoor(n,tri,P3(dr)))),tail)
    n_[0]+=1
def cp(fid,mh=None):
    r=praw[fid][0];d=data(r);o=b''
    for t,x in nl(d):
        if t in(b'XCLR',b'XLCN',b'XCMO',b'XCWT',b'CNAM',b'NAM2',b'NAM3',b'ZNAM'):
            assert all((v>>24)<2 for v in struct.unpack('<%dI'%(len(x)//4),x)),(t,x.hex())
        if t==b'MHDT' and mh:x=mh
        o+=sub(t,x)
    n_[0]+=1;return rec(r[:4],struct.unpack_from('<I',r,8)[0],fid,o,r[16:24])
def refr(dr,tri,nm):
    r=praw[dr][0];o=b''
    for t,x in nl(data(r)):
        if t==b'XNDP':assert struct.unpack_from('<I',x)[0]==nm;x=struct.pack('<Ihh',nm,tri,0)
        if t==b'XTEL':x=struct.pack('<I',P3(struct.unpack_from('<I',x)[0]))+x[4:]
        o+=sub(t,x)
    n_[0]+=1;return rec(b'REFR',struct.unpack_from('<I',r,8)[0],P3(dr),o,r[16:24])
assert not any(t in(b'XCLR',) and 0 for t,x in [])
pers=b''.join(refr(dr,tri,f) for f,(dr,tri) in TD.items())
wr=cp(0xd74)+grp(0xd74,6,grp(0xd74,8,pers))
for f in TD:
    ctx=traw[f][1];L=[struct.unpack_from('<II',c) for c in ctx]
    bl=next(a for a,b in L if b==4);sb=next(a for a,b in L if b==5);cid=next(a for a,b in L if b==6)
    mh=dict(nl(data(traw[cid][0])))[b'MHDT']
    wr+=grp(bl,4,grp(sb,5,cp(cid,mh)+grp(cid,6,grp(cid,9,navm[f]))))
wg=grp(struct.unpack('<I',b'WRLD')[0],0,cp(0x3c)+grp(0x3c,1,wr))
nv=dict(nl(pN));nb=sub(b'NVER',nv[b'NVER'])
for f,(dr,tri) in TD.items(): nb+=sub(b'NVMI',nvmi(tN[f],P3(dr),ft))
x=nv[b'NVPP'];
ids=[v for v in struct.unpack('<%dI'%(len(x)//4),x)];assert all(v<0x01000000 for v in ids);nb+=sub(b'NVPP',x)
n_[0]+=1;ng=grp(struct.unpack('<I',b'NAVI')[0],0,rec(b'NAVI',0,0x12FB4,nb,tail))
z=lambda s:s.encode()+b'\0'
hd=sub(b'HEDR',struct.pack('<fII',1.7,n_[0],0x800))+sub(b'CNAM',z('tonycubed2'))+sub(b'SNAM',z('Compatibility patch: Populated Skyrim HELL EDITION 5 + The Great Cities - Minor Cities and Towns. Joins both navmeshes and the inn cellar doors. Load after both.'))
for m in('Skyrim.esm','Update.esm',TN,PN): hd+=sub(b'MAST',z(m))+sub(b'DATA',b'\0'*8)
open(OUT+'/Populated Skyrim HELL - The Great Cities Patch.esp','wb').write(rec(b'TES4',0x200,0,hd,tail)+ng+wg)
