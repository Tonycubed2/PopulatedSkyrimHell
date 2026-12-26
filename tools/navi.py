import sys,pickle;sys.path.insert(0,sys.argv[1]);from nav import *
def pv(x):
    o=NM();o.f,o.flags,o.x,o.y,o.z,o.pref=struct.unpack_from('<II3ff',x,0) ;p=24
    n,=struct.unpack_from('<I',x,p);p+=4;o.merged=struct.unpack_from('<%dI'%n,x,p);p+=4*n
    n,=struct.unpack_from('<I',x,p);p+=4;o.prefm=struct.unpack_from('<%dI'%n,x,p);p+=4*n
    n,=struct.unpack_from('<I',x,p);p+=4;o.doors=[struct.unpack_from('<II',x,p+8*i) for i in range(n)];p+=8*n
    o.isl=x[p];o.rest=x[p+1:];return o
if __name__=='__main__':
    ref=pickle.load(open(sys.argv[3],'rb'))
    _,_,r=load(sys.argv[2])
    E={};van={}
    nav=next(d for s,f,g,d,c,p in r if s==b'NAVI')
    L=list(subs(nav));from collections import Counter;print(Counter(t for t,x in L),[len(x) for t,x in L if t!=b'NVMI'])
    van={struct.unpack_from('<I',x)[0]:x for t,x in subs(ref['Skyrim.esm'][2][2]) if t==b'NVMI'}
    us={struct.unpack_from('<I',x)[0]:x for t,x in subs(ref['unofficial skyrim special edition patch.esp'][2][2]) if t==b'NVMI'}
    same=0;own={f for s,f,g,d,c,p in r if s==b'NAVM'};diff=[]
    for t,x in L:
        if t==b'NVMI':
            f=struct.unpack_from('<I',x)[0]
            if van.get(f)==x:same+=1
            else:diff.append(f)
    print('identical to vanilla',same,'diff',len(diff),'of which own',len(set(diff)&own),'not own',[hex(f) for f in diff if f not in own][:20],'own missing',own-{struct.unpack_from('<I',x)[0] for t,x in L if t==b'NVMI'})
    for t,x in L:
        if t==b'NVMI':
            f=struct.unpack_from('<I',x)[0]
            if f in own or f in(0x10377b,0x103616):
                for n,y in(('mod',x),('van',van.get(f)),('uss',us.get(f))):
                    if y:o=pv(y);print(hex(f),n,hex(o.flags),[round(q,1) for q in(o.x,o.y,o.z,o.pref)],[hex(i) for i in o.merged],[hex(i) for i in o.prefm],[(hex(a),hex(b)) for a,b in o.doors],o.isl,o.rest.hex())
