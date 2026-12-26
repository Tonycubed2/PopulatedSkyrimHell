# record fixes for Hell Edition: aggression, dragon-blood spell, horses, USSEP cell data, 50 percent switch
import sys,struct,pickle,zlib,re
from collections import Counter,defaultdict
u=lambda x,o=0:struct.unpack_from('<I',x,o)[0]
IN,FD,OUT=sys.argv[1:4]
f=open(IN,'rb').read();town,fwd=pickle.load(open(FD,'rb'));town={0x5000000|i for i in town}
ARCH={0x5022995,0x5023526,0x5023581,0x5022989,0x502298C}
HORSE={0x5015826,0x5015833,0x5015838}
def subs(d):
    p=0;big=None;o=[]
    while p<len(d):
        t=d[p:p+4];n=struct.unpack_from('<H',d,p+4)[0];p+=6
        if t==b'XXXX':big=u(d,p);p+=n;continue
        if big is not None:n=big;big=None
        o.append([t,d[p:p+n]]);p+=n
    return o
def ser(s):
    o=b''
    for t,x in s:
        if len(x)>0xFFFF:o+=b'XXXX'+struct.pack('<HI',4,len(x))+t+b'\0\0'+x
        else:o+=t+struct.pack('<H',len(x))+x
    return o
hs=u(f,4);R={};order=[]
def scan(p,e,c):
    while p<e:
        z=u(f,p+4)
        if f[p:p+4]==b'GRUP':scan(p+24,p+z,c+[(u(f,p+12),u(f,p+8))]);p+=z;continue
        fl,fid=u(f,p+8),u(f,p+12);d=f[p+24:p+24+z]
        if fl&0x40000:d=zlib.decompress(d[4:])
        R[fid]=(f[p:p+4],fl,d,c);order.append(fid);p+=24+z
scan(24+hs,len(f),[])
g=lambda i,t:next((x for a,x in subs(R[i][2]) if a==t),None)
ed=lambda i:(g(i,b'EDID')or b'')[:-1].decode('latin1') if i in R else ''
ach={i for i in R if R[i][0]==b'ACHR' and i>>24==5}
used=set()
for i,v in R.items():
    if v[0] in(b'PACK',b'ACHR',b'REFR',b'QUST'):
        for t,x in subs(v[2]):
            for o in range(0,len(x)-3):
                q=u(x,o)
                if q in ach and q!=i:used.add(q)
TRAVEL=re.compile('Horse|ssssMerchant\\d|BodyGuard|Knight|Adventurer|Pilgrim|Squad|BountyHunter|WanderingMag',re.I)
half=set();byc=defaultdict(list)
for i in order:
    if i in ach and R[i][3][-1][0]==9 and g(i,b'XESP') is None and i not in used and not TRAVEL.search(ed(u(g(i,b'NAME')))):byc[next(b for a,b in R[i][3] if a==6)].append(i)
n=0
for c,l in byc.items():
    for i in l:
        n+=1
        if n%2==0:half.add(i)
print('eligible',n,'added to 50% switch',len(half),'referenced actors kept',len(used))
cnt=Counter()
def fix(i,sig,s):
    if sig==b'NPC_':
        for q in s:
            if q[0]==b'AIDT':
                if i in ARCH:assert q[1][0]==1;q[1]=b'\2'+q[1][1:];cnt['archers']+=1
                if i in town:assert q[1][0]==1;q[1]=b'\0'+q[1][1:];cnt['town']+=1
                if i in HORSE:assert q[1][1]==1;q[1]=q[1][:1]+b'\0'+q[1][2:];cnt['horse']+=1
        if i==0x50339ED:
            k=len(s);s=[q for q in s if not(q[0]==b'SPLO' and u(q[1])==0xD7D56)];assert len(s)==k-1
            for q in s:
                if q[0]==b'SPCT':q[1]=struct.pack('<I',u(q[1])-1);cnt['spell']+=1
    if sig==b'CELL' and i in fwd:
        for q in s:
            if q[0] in fwd[i]:q[1]=fwd[i][q[0]];cnt['cell '+q[0].decode()]+=1
    if i in half:
        k=next(j for j,q in enumerate(s) if q[0] in(b'XOWN',b'XRNK',b'XEMI',b'XMBR',b'XIBS',b'XSCL',b'DATA'))
        s.insert(k,[b'XESP',struct.pack('<II',0x5022984,0)]);cnt['half']+=1
    return s
def walk(p,e):
    o=[]
    while p<e:
        z=u(f,p+4)
        if f[p:p+4]==b'GRUP':
            b=walk(p+24,p+z);o.append(b'GRUP'+struct.pack('<I',len(b)+24)+f[p+8:p+24]+b);p+=z;continue
        fl,fid=u(f,p+8),u(f,p+12);raw=f[p:p+24+z];p+=24+z
        if fid in ARCH|town|HORSE|half or fid==0x50339ED or fid in fwd:
            a=subs(R[fid][2]);assert ser(a)==R[fid][2],hex(fid)
            d=ser(fix(fid,raw[:4],a))
            if fl&0x40000:d=struct.pack('<I',len(d))+zlib.compress(d,9)
            raw=raw[:4]+struct.pack('<I',len(d))+raw[8:24]+d
        o.append(raw)
    return b''.join(o)
b=walk(24+hs,len(f));open(OUT,'wb').write(f[:24+hs]+b);print(dict(cnt))
