import sys,glob;sys.argv=['x','32']
from load import *
from scipy.spatial import cKDTree
import load,retopo_core as C
b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode();MR=np.array([-1,1,1.])
bare=np.load('bare.npz');nb=8981;HB=bare['P'][nb:nb+len(P)];HN_=bare['N'][nb:nb+len(P)];assert len(HB)==len(P)
# 머리 자리 바꿈(게임이 머리를 줄이고 얹는 변환) = 배율+이동
Pw,Fw,iv,ix=weld(P[:NBH],I[(I<NBH).all(1)]);par=np.arange(len(Pw))
def fd(a):
    while par[a]!=a:par[a]=par[par[a]];a=par[a]
    return a
for t in Fw:
    a=fd(t[0]);par[fd(t[1])]=a;par[fd(t[2])]=a
rt=np.array([fd(a) for a in range(len(Pw))]);mn=Counter(rt[Fw[:,0]]).most_common(1)[0][0];isS=rt[iv]==mn
A=np.c_[P[:NBH][isS],np.ones(isS.sum())];co=np.linalg.lstsq(A,HB[:NBH][isS],rcond=None)[0];print('변환 오차',abs(A@co-HB[:NBH][isS]).max());af=lambda x:np.c_[x,np.ones(len(x))]@co
print('귀 오차',abs(af(P[NBH:])-HB[NBH:]).max())
def quadE(P_,F_):
    E=defaultdict(int);L=lambda e:np.linalg.norm(P_[e[0]]-P_[e[1]]);T=[]
    for a,b,c in F_:
        es=[tuple(sorted(e)) for e in((a,b),(b,c),(c,a))]
        for e in es:E[e]+=1
        T.append(max(es,key=L))
    D={e for e,k in Counter(T).items() if k==2};return np.array([e for e in E if e not in D])
b0,bv=np.load('body0.npz'),np.load('bv.npz');B0x=np.load('body0x.npz')['n'];hd=np.load('head_final.npz')
def part(p,n,F_):# 번호 합치기
    k,ix_,inv=np.unique(np.round(p/2e-5).astype(np.int64),axis=0,return_index=True,return_inverse=True);inv=inv.ravel();G=inv[F_];G=G[(G[:,0]!=G[:,1])&(G[:,1]!=G[:,2])&(G[:,0]!=G[:,2])];return p[ix_],n[ix_],G
h0p,h0x,h0f=part(HB,HN_,I)
nk=~isS;fn_=I[(I<NBH).all(1)];nf_=fn_[nk[fn_].all(1)];u=np.unique(nf_);mp=np.zeros(NBH,int);mp[u]=np.arange(len(u));nkp,nkx,nkf=part(HB[u],HN_[u],mp[nf_])
q1=json.load(open('/tmp/w/n1.json'))['head'];P1=load.f(q1['p'],'<i2').reshape(-1,3)/16384;N1=load.f(q1['n'],'<i2').reshape(-1,3)/16384;I1=load.f(q1['i'],'<u2').reshape(-1,3).astype(int);ef=I1[(I1>=NBH).all(1)]-NBH;ep,ex,ef=part(af(P1[NBH:]),N1[NBH:],ef)
Y=hd['X'];S=C.Surf(Pw,Fw[rt[Fw[:,0]]==mn]);
def corr(x):
    R,o=S.proj(x,True);tr=Fw[rt[Fw[:,0]]==mn][o];a,b,c=Pw[tr[:,0]],Pw[tr[:,1]],Pw[tr[:,2]];ar=lambda p,q,r:np.linalg.norm(np.cross(q-p,r-p),axis=1);w=np.stack([ar(R,b,c),ar(R,c,a),ar(R,a,b)],1)+1e-12;w/=w.sum(1)[:,None];nw=np.zeros_like(Pw);nw[iv]=N[:NBH];return (nw[tr]*w[...,None]).sum(1)
Yx=(corr(Y)+corr(Y*MR)*MR);Yx/=np.linalg.norm(Yx,axis=1)[:,None];
def resid(x):
    R,o=S.proj(x,True);tr=Fw[rt[Fw[:,0]]==mn][o];a,b,c=Pw[tr[:,0]],Pw[tr[:,1]],Pw[tr[:,2]];ar=lambda p,q,r:np.linalg.norm(np.cross(q-p,r-p),axis=1);w=np.stack([ar(R,b,c),ar(R,c,a),ar(R,a,b)],1)+1e-12;w/=w.sum(1)[:,None];r=np.zeros_like(Pw);r[iv]=HB[:NBH]-af(P[:NBH]);return (r[tr]*w[...,None]).sum(1)
Yg=af(Y)+(resid(Y)+resid(Y*MR)*MR)/2
K2=np.load('k2.npz')['p'];Yg=Yg+(K2-Y)@co[:3];Y0=Y;Y=K2
Sb=C.Surf(b0['p'],b0['i']);_,ob=Sb.proj(bv['p'],True);bx=B0x[b0['i'][ob]].mean(1);bx+=bv['n']*0;bx/=np.linalg.norm(bx,axis=1)[:,None]

BS=np.load('body_s.npz');BX,BT=BS['X'],BS['T'];bn=vn(BX,BT)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
SH=C.Surf(Yg,hd['T']);hn=vn(Yg,hd['T']);SB=C.Surf(BX,BT)
def near(S,T_,nr,p):
    R,o=S.proj(p,True);n=nr[T_[o]].mean(1);n/=np.linalg.norm(n,axis=1)[:,None];return ((p-R)*n).sum(1),n
NP=nkp.copy()
for _ in range(2):
    sh,n=near(SH,hd['T'],hn,nkp);
sh,n=near(SH,hd['T'],hn,NP);NP=NP-n*(.0075*(1-sm(0,.0075,sh)))[:,None]          # 위: 머리 살 속으로 물린다
y=NP[:,1];sb,n=near(SB,BT,bn,NP);want=np.interp(y,[.636,.650,.656],[-.004,.0010,.0016]);up=np.maximum(want-sb,0)*sm(.632,.640,y)*(1-sm(.655,.659,y));NP=NP+n*up[:,None]   # 아래: 몸 목 끝을 덮는다
NP=(NP+NP[cKDTree(NP).query(NP*MR)[1]]*MR)/2
_n0=vn(NP,nkf);sh,nh=near(SH,hd['T'],hn,NP);sb,nb_=near(SB,BT,bn,NP);wh=(1-sm(.0,.012,sh))[:,None];wb=((1-sm(.0008,.006,sb))*(1-sm(.654,.664,NP[:,1])))[:,None]
def bl(n):
    n=n*(1-wh)+nh*wh;n=n*(1-wb)+nb_*wb;return n/np.linalg.norm(n,axis=1)[:,None]
print('목: 머리까지 최소 %.4f, 테두리 물림 최소 %.4f'%(sh.min(),0))
def join(L):
    p=[];g=[];x=[];F_=[];E=[];o=0
    for a,b,c,d,e in L:p.append(a);g.append(b);x.append(c);F_.append(d+o);E.append(e+o);o+=len(a)
    return [np.concatenate(v) for v in(p,g,x,F_,E)]
import nfix
_bx=nfix.spread(BX,BT,bn,np.full(len(BX),.010));_bx=_bx+_bx[cKDTree(BX).query(BX*MR)[1]]*MR;_bx/=np.linalg.norm(_bx,axis=1)[:,None]   # 몸: 새 모양 그대로, 자잘한 떨림만
Hx,_=nfix.head(Y,hd['T'],hd['mi'],.09,.020)                                                        # 머리: 새 모양에서 계산
Li=np.linalg.inv(co[:3]).T;Yx=Hx@Li.T if False else Hx@np.linalg.inv(co[:3]).T;Yx/=np.linalg.norm(Yx,axis=1)[:,None]
def nx(p,w=6):                                                                                      # 머리 위 자리의 새 면 방향
    d,k=cKDTree(Yg).query(p,k=w);u=1/(d+1e-4)**2;n=(Yx[k]*u[...,None]).sum(1);return n/np.linalg.norm(n,axis=1)[:,None]
_wh=wh;_nhx=nx(NP);_sb,_nbx=near(SB,BT,_bx,NP)
def blx(n):
    n=n*(1-_wh)+_nhx*_wh;n=n*(1-wb)+_nbx*wb;return n/np.linalg.norm(n,axis=1)[:,None]
_she,_=near(SH,hd['T'],hn,ep);_we=(1-sm(.0,.016,_she))[:,None];_en=vn(ep,ef);_ex=ex*(1-_we)+nx(ep)*_we;_ex/=np.linalg.norm(_ex,axis=1)[:,None]
a=join([(b0['p'],b0['n'],B0x,b0['i'],b0['e']),(h0p,vn(h0p,h0f),h0x,h0f,quadE(h0p,h0f))])
q2=hd['Q'];he=np.unique(np.sort(np.concatenate([q2[:,[i,(i+1)%4]] for i in range(4)]),axis=1),axis=0)
b=join([(BX,bn,_bx,BT,BS['ed']),(Yg,vn(Yg,hd['T']),Yx,hd['T'],he),(NP,bl(_n0),blx(_n0),nkf,quadE(NP,nkf)),(ep,vn(ep,ef),_ex,ef,quadE(ep,ef))])
print('삼각형 전',len(a[3]),'후',len(b[3]),'머리',len(hd['T']))
from scipy.spatial import cKDTree
for nm,m in(('전',a),('후',b)):
    p=m[0];d,_=cKDTree(p).query(p*MR);print(nm,'좌우 차이 최대 %.6f'%d.max())
F1=load.q['face'];f=load.f;fp=f(F1['p'],'<i2').reshape(-1,3)/16384;fn=f(F1['n'],'<i2').reshape(-1,3)/16384;fu=f(F1['uv'],'<u2').reshape(-1,2)/65535;fi=f(F1['i'],'<u2').reshape(-1,3).astype(int);nf=131*97;fi=fi[(fi<nf).all(1)];fp,fn,fu=fp[:nf],fn[:nf],fu[:nf]
S2=C.Surf(Y,hd['T']);fa=fp+S2.proj(fp)-S.proj(fp);print('그림 판 간격',np.linalg.norm(fa-S2.proj(fa),axis=1).min())
i2=lambda v:b64(np.round(np.clip(v,-1,1)*32767).astype('<i2'));f4=lambda v:b64(v.astype('<f4'));u2=lambda v:b64(v.astype('<u2'));Mk=lambda m:dict(p=f4(m[0]),g=i2(m[1]),x=i2(m[2]),i=u2(m[3]),e=u2(m[4]));Fk=lambda p:dict(p=f4(af(p)),g=i2(vn(af(p),fi)),x=i2(fn))
D=dict(a=Mk(a),b=Mk(b),fa=Fk(fp),fb=dict(p=f4(af(fa)),g=i2(vn(af(fa),fi)),x=i2(nx(af(fa)))),fu=f4(fu),fi=u2(fi),img='data:image/webp;base64,'+base64.b64encode(open(glob.glob('/home/claude/float/tools/3d/face/cut/w/F07*')[0],'rb').read()).decode())
no=af(np.array([[0,.75097656,.50628662]]))[0];print('코끝 자리',no,a[0].min(0),a[0].max(0))
h=open('page.html').read().replace('/*DATA*/',json.dumps(D,separators=(',',':')));open('/home/claude/retopo/index.html','w').write(h);print(len(h)//1024,'KB')
