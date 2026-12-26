import sys,struct,pickle;sys.path.insert(0,sys.argv[1])
from nav import *
P0,P1,T,PA,U=sys.argv[2:7]
def N(d):
    s=dict(subs(d));return parse(s[b'NVNM']) if b'NVNM' in s else None
def layer(p,name):
    ms,fl,r=load(p);ms=ms+[name];return conv(ms,[(f,N(d)) for s,f,g,d,c,q in r if s==b'NAVM'])
def conv(ms,it):
    g=lambda i:(ms[min(i>>24,len(ms)-1)].lower(),i&0xFFFFFF);o={}
    for f,n in it:
        if n is None: o[g(f)]=None;continue
        for e in n.e:e[1]=g(e[1])
        for d in n.d:d[2]=g(d[2])
        o[g(f)]=n
    return o
ref=pickle.load(open(U+'/ref.pkl','rb'));base={}
for k,(ms,o,_) in ref.items(): base[k]=conv(ms+[k],[(f,N(d) if d else None) for f,(g,d) in o.items()])
tn='The Great Cities - Minor Cities and Towns.esp';pn='Populated Skyrim Legendary.esp'
K=list(base);van=[base[k] for k in K[:-1]];us=[base[K[-1]]]
TG=layer(T,tn);O=layer(P0,pn);NW=layer(P1,pn);PT=layer(PA,'patch.esp')
E={('skyrim.esm',i) for i in(0x1689A,0x100F4B,0xE808A,0xA8243,0x105918)}
def test(nm,ls):
    w={}
    for l in ls:w.update(l)
    foc=set(E)|{e[1] for f in E if w.get(f) for e in w[f].e}
    oob=wrong=0;tot=0;miss=0
    for f in foc:
        n=w.get(f)
        if not n:continue
        for i,t in enumerate(n.t):
            for k in range(3):
                if not t[6]>>k&1:continue
                e=n.e[t[3+k]]
                if f not in E and e[1] not in E: continue
                tot+=1;tg=w.get(e[1])
                if tg is None:miss+=1
                elif e[2]>=len(tg.t):oob+=1
                elif not any(tg.t[e[2]][6]>>q&1 and tg.e[tg.t[e[2]][3+q]][1]==f and tg.e[tg.t[e[2]][3+q]][2]==i for q in range(3)):wrong+=1
    dr=[sum(d[2][0]==pn.lower() for d in w[f].d) for f in sorted(E)]
    print('%-46s links %d out-of-range %d wrong %d missing %d | mod doors %s'%(nm,tot,oob,wrong,miss,dr))
test('vanilla+OLD',van+[O]);test('vanilla+NEW',van+[NW]);test('USSEP+OLD',van+us+[O]);test('USSEP+NEW',van+us+[NW])
test('TGC+OLD (reporter)',van+us+[TG,O]);test('TGC+NEW, no patch',van+us+[TG,NW]);test('TGC+NEW+PATCH',van+us+[TG,NW,PT]);test('noUSSEP TGC+NEW+PATCH',van+[TG,NW,PT]);test('NEW then TGC (order only)',van+us+[NW,TG])
