# repoint face tint paths left over from the merge; drop face files for NPCs that are not in the plugin
import sys,os,re,struct,shutil
sys.path.insert(0,sys.argv[1]);from rec2 import load
D,ESP=sys.argv[2:4]
u=lambda b,o:struct.unpack_from('<I',b,o)[0]
PL='populated skyrim legendary.esp'
def patch(b,fid):
    p=b.index(b'\n')+1;assert u(b,p)==0x14020007;p+=5;uv=u(b,p);nb=u(b,p+4);v2=u(b,p+8);p+=12;assert v2==100
    for _ in range(3):p+=1+b[p]
    nt=struct.unpack_from('<H',b,p)[0];p+=2;T=[]
    for _ in range(nt):n=u(b,p);T.append(b[p+4:p+4+n]);p+=4+n
    ix=struct.unpack_from('<%dH'%nb,b,p);p+=2*nb;sp=p;sz=list(struct.unpack_from('<%dI'%nb,b,p));p+=4*nb
    ns=u(b,p);p+=8
    for _ in range(ns):p+=4+u(b,p)
    p+=4+4*u(b,p);he=p;out=[];c=0
    for i in range(nb):
        k=b[p:p+sz[i]];p+=sz[i]
        if T[ix[i]&0x7fff]==b'BSShaderTextureSet':
            n=u(k,0);q=4;o=k[:4]
            for _ in range(n):
                l=u(k,q);s=k[q+4:q+4+l];q+=4+l
                m=re.search(rb'facetint[\\/]+([^\\/]+)[\\/]+[0-9a-f]{8}\.dds',s,re.I)
                if m and m[1].lower().decode()!=PL and m[1].lower()!=b'skyrim.esm':s=s[:m.start(1)]+b'Populated Skyrim Legendary.esp'+s[m.end(1):];c+=1
                o+=struct.pack('<I',len(s))+s
            assert q==len(k);k=o;sz[i]=len(k)
        out.append(k)
    return b[:sp]+struct.pack('<%dI'%nb,*sz)+b[sp+4*nb:he]+b''.join(out)+b[p:],c
_,R,_,_=load(ESP);ids={'%08x'%(k&0xffffff) for k,v in R.items() if v[0]=='NPC_' and k>>24==5}
M=D+'/meshes/actors/character/facegendata/facegeom/'+PL;X=D+'/textures/actors/character/facegendata/facetint/'+PL
rm=fx=0
for d in(M,X):
    for x in os.listdir(d):
        if x[:8].lower() not in ids:os.remove(d+'/'+x);rm+=1
for x in os.listdir(M):
    b=open(M+'/'+x,'rb').read();n,c=patch(b,x)
    if c:open(M+'/'+x,'wb').write(n);fx+=1
    else:assert n==b
print('removed unused',rm,'repointed',fx,'left',len(os.listdir(M)),len(os.listdir(X)))
