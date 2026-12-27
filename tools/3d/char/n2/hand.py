"""손(2026-12-27 사용자 결정: B2 벙어리장갑, 손끝 살짝 굽힘, 말랑하게). n1game.json의 n2.body와 n2.tops[].h를 바꾼다.
 식(hS1)을 네모로만 떠서(net) 곧은 팔의 고리에 잇는다. 이음 고리의 자리·법선도 새 식에 맞춘다(옛 공 손의 법선이 남으면 자국이 보인다).
 손 점 자리를 먼저 다시 쓰고 모자란 만큼만 뒤에 붙인다 → 다른 점 번호는 그대로. 단 소매 가림 표(h)는 masks()로 꼭 다시 쓴다(안 하면 셔츠 소매 속이 톱니로 뜯긴다).
 쓰기: ① body.py의 body()로 /tmp/hb.npz(X,Q,N,rows=I['rows'][-18:],d1=AX.d1) ② 공 손이던 n1game.json(main e5547c2, v573)을 /tmp/n1game.old.json으로 ③ 이 파일. 확인은 seam.py.
 엄지는 제 뼈 둘(뿌리 27 thumbL·28 thumbR, 끝마디 29 thumbTL·30 thumbTR, char.js TMB)로 움직인다: 몫은 thw(). 관절 자리 TJ의 A·K를 바꾸면 char.js TMB도 같이 바꾼다.
 손 좌표: x 손끝 쪽, y 엄지(앞) 쪽, z 손등 쪽. 공 격자를 당겨 만드는 방식은 가는 손가락에서 끝이 찢어져 버렸다."""
import sys,json,base64,numpy as np
from scipy.spatial import cKDTree
Z0=Z=np.load('/tmp/hb.npz');X0=Z['X'];Q0=Z['Q'];d1=np.r_[Z['d1'],0];HC=np.array([.264,.360,.0945]);EZ=np.array([0,0,1.]);UP=np.array([-d1[1],d1[0],0]);R=np.stack([d1,EZ,UP])
def smin(a,b,k):h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
def smax(a,b,k):return -smin(-a,-b,k)
def ell(q,c,r,n=2.):
    v=np.abs((q-np.array(c))/np.array(r));e=(v**n).sum(-1)**(1/n);g=np.linalg.norm((v**(n-1))/np.array(r),axis=-1)/np.maximum(e,1e-6)**(n-1);return (e-1)*e**0/np.maximum(g,1e-6)
def cap(q,a,b,ra,rb):
    a=np.array(a,float);b=np.array(b,float);d=b-a;t=np.clip(((q-a)@d)/(d@d),0,1);return np.linalg.norm(q-a-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t)
arm=lambda q:cap(q,(-.30,0,0),(-.02,0,0),ARR,ARR)
SC=[1.]
TH={'S1':((-.036,.012,-.006),(0.0049,0.0559,-0.0155),.0215,.0212),'S2':((-.012,.026,-.004),(.018,.060,-.016),.0212,.0192),'B1':((-.012,.026,-.003),(.024,.063,-.012),.0205,.0178),'B2':((-.012,.026,-.004),(.023,.061,-.018),.0205,.0178),'B3':((-.014,.026,-.004),(.018,.061,-.018),.0200,.0172),'D1':((-.032,.016,-.006),(.002,.053,-.019),.0170,.0148),'D2':((-.032,.014,-.006),(.003,.046,-.020),.0150,.0130)}
def thumb(q,n):
    a,b,ra,rb=TH[n];a=np.array(a);b=np.array(b);t=SC[0];a=a*(.35+.65*t);return cap(q,a,a+(b-a)*max(t,.05),ra,rb)
def curl(q,k,a0=-.005):   # 손끝을 손바닥 쪽으로 휜다
    q=q.copy();u=np.maximum(q[...,0]-a0,0);q[...,2]=q[...,2]+k*SC[0]*u*u;return q
def mit(q,k,lx=.0585):return ell(curl(q,k),(.008,-.003,0),(lx,.0535,.0450),2.2)
def hB1(q):return smin(smin(mit(q,0.),thumb(q,'B1'),.011),arm(q),.012)
def hB2(q):return smin(smin(mit(q,3.0,.0600),thumb(q,'B2'),.011),arm(q),.012)
def soft(q,cu,sz,k1,k2,n,th):   # 말랑하게: 손등은 도톰, 손끝은 둥글게, 엄지 뿌리와 손목은 넓게 이어 붙인다
    s=ell(curl(q,cu,-.012),sz[0],sz[1],n);return smin(smin(s,thumb(q,th),k1),arm(q),k2)
PD=[.0110]   # 손바닥을 파는 깊이(2026-12-27 사용자: 살짝 들어가게)
MT=[(.011,-.0125,0),(.0580,.0425,.0450),2.05]   # 손 덩어리: 가운데, 반지름, 네모난 정도
def mS1(q):   # 엄지 없는 손. 손바닥은 겉면을 완만하게 밀어 판다(공으로 파내면 접시 자국처럼 테가 생긴다)
    p=curl(q,2.2,-.012);s=ell(p,*MT);t=np.clip(-p[...,2]/.030,0,1);return s+PD[0]*np.exp(-((p[...,0]-.010)/.030)**2-((p[...,1]+.012)/.027)**2)*t*t*(3-2*t)
TK=[.0050]   # 엄지와 손·손목 사이 살이 메워지는 폭. 넓으면 엄지가 지느러미처럼 보인다
TJ=dict(A=(-0.028, 0.007, -0.013),K=(-0.012, 0.029, -0.0185),T=(-0.0045, 0.044, -0.022),r=(.0190,.0185,.0190))   # 엄지 두 마디(2026-12-27 사용자: 관절은 실제처럼 둘): A 뿌리 관절, K 끝마디 관절, T 끝
def thS1(q):
    A,K,T=[np.array(TJ[k]) for k in 'AKT'];a,b,c=TJ['r'];return smin(cap(q,A,K,a,b),cap(q,K,T,b,c),.004)
def hS1(q):return smin(smin(mS1(q),arm(q),.0200),thS1(q),TK[0])   # 손과 팔을 먼저 잇고 엄지는 나중에 — 거꾸로 하면 엄지와 손목 사이가 살로 메워진다
TW=[(-.2,.7),(-.020,.010),(-.010,.010)]   # 엄지 몫: 뿌리에서 끝으로, 손에서 엄지로, 끝마디로 넘어가는 폭
def thw(q):
    """엄지 뼈 몫 [뿌리 마디(27 왼, 28 오른), 끝마디(29, 30)]"""
    A,K,T=[np.array(TJ[k]) for k in 'AKT'];sm=lambda e0,e1,x:(lambda u:u*u*(3-2*u))(np.clip((x-e0)/(e1-e0),0,1));d=K-A;t=((q-A)@d)/(d@d);w=sm(*TW[0],t)*sm(*TW[1],smin(mS1(q),arm(q),.02)-thS1(q));e=(K-A)/np.linalg.norm(K-A)+(T-K)/np.linalg.norm(T-K);e/=np.linalg.norm(e);k=sm(*TW[2],(q-K)@e);return np.stack([w*(1-k),w*k],1)
def hS2(q):return soft(q,2.4,((.005,-.003,0),(.0590,.0530,.0465)),.030,.034,2.05,'S2')
def fing(q,bs,ln,r,k,cu,base=-.012):
    p=curl(q,cu);u=None;t=SC[0]
    for b,a,sp in zip(bs,ln,(-.0045,-.0015,.0015,.0045)):
        c=cap(p,(base,b*.90,0),(a*(.25+.75*t),b+sp,0.),r*1.03,r*.94);u=c if u is None else smin(u,c,k)
    return u
def hB3(q):
    s=ell(curl(q,3.0),(-.002,-.003,0),(.0500,.0530,.0440),2.2);u=fing(q,(-.0350,-.0120,.0110,.0340),(.0335,.0435,.0435,.0350),.0225,.0080,3.0);return smin(smin(smin(s,u,.018),thumb(q,'B3'),.011),arm(q),.012)
def hD1(q):
    s=ell(q,(-.016,-.003,0),(.0380,.0415,.0345),2.2);u=fing(q,(-.0330,-.0125,.0080,.0275),(.0400,.0555,.0590,.0490),.0142,.0030,3.0,-.014);return smin(smin(smin(s,u,.012),thumb(q,'D1'),.009),arm(q),.014)
def hD2(q):
    s=ell(q,(-.016,-.003,0),(.0370,.0365,.0305),2.2);u=fing(q,(-.0290,-.0110,.0068,.0240),(.0385,.0530,.0565,.0470),.0125,.0026,4.5,-.014);return smin(smin(smin(s,u,.011),thumb(q,'D2'),.008),arm(q),.016)
_L=(X0-HC)@R.T;_m=(X0[:,0]>.15)&(_L[:,0]>-.10)&(_L[:,0]<-.072);ARR=float(np.hypot(_L[_m,1],_L[_m,2]).mean());print('팔 반지름',ARR,np.hypot(_L[_m,1],_L[_m,2]).std())
F={'S1':hS1}
def grad(f,p,e=4e-4):
    g=np.stack([(f(p+np.eye(3)[k]*e)-f(p-np.eye(3)[k]*e)) for k in range(3)],-1);return g/(np.linalg.norm(g,axis=-1,keepdims=True)+1e-12)
def proj(f,p,n=6):
    for _ in range(n):p=p-grad(f,p)*(f(p))[:,None]*.9
    return p
AC=-.0835
def net(f,h):
    """겉면을 네모로만 뜬다(surface nets) → 점, 네모, 손목 쪽 열린 고리"""
    lo=np.array([-.107,-.075,-.075]);n=np.ceil((np.array([.095,.085,.075])-lo)/h).astype(int)+1;ax=[lo[k]+h*np.arange(n[k]) for k in range(3)];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1);V=f(G.reshape(-1,3)).reshape(n);S=V<0
    pos=np.zeros(tuple(n-1)+(3,));cnt=np.zeros(tuple(n-1))
    for k in range(3):
        o=[i for i in range(3) if i!=k]
        for u in (0,1):
            for v in (0,1):
                a=[slice(None,-1)]*3;a[o[0]]=slice(u,n[o[0]]-1+u);a[o[1]]=slice(v,n[o[1]]-1+v);b=list(a);b[k]=slice(1,None);A=V[tuple(a)];B=V[tuple(b)];c=(A<0)!=(B<0);t=np.where(c,A/np.where(c,A-B,1),0);P=G[tuple(a)]+(G[tuple(b)]-G[tuple(a)])*t[...,None];pos+=np.where(c[...,None],P,0);cnt+=c
    idx=-np.ones(tuple(n-1),int);m=cnt>0;idx[m]=np.arange(m.sum());X=pos[m]/cnt[m][:,None];Q=[]
    for k in range(3):
        o=[(k+1)%3,(k+2)%3];a=[slice(1,-1)]*3;a[k]=slice(None,-1);b=list(a);b[k]=slice(1,None);A=S[tuple(a)];B_=S[tuple(b)];w=np.argwhere(A!=B_)
        for c in w:
            c=c.copy();c[o[0]]+=1;c[o[1]]+=1;q=[]
            for du,dv in ((-1,-1),(0,-1),(0,0),(-1,0)):
                e=c.copy();e[o[0]]+=du;e[o[1]]+=dv;q.append(idx[tuple(e)])
            Q.append(q if S[tuple(c)] else q[::-1])
    Q=np.array(Q);Q=Q[(X[Q][...,0]>AC).all(1)];use=np.unique(Q);mp=-np.ones(len(X),int);mp[use]=np.arange(len(use));return X[use],mp[Q]
def edges(Q):
    E=np.vstack([Q[:,[k,(k+1)%4]] for k in range(4)]);return np.unique(np.sort(E,1),axis=0)
def rim(Q):
    d={}
    for q in Q:
        for k in range(4):d[(q[k],q[(k+1)%4])]=1
    nx={a:b for a,b in d if (b,a) not in d};L=[next(iter(nx))]
    while nx[L[-1]]!=L[0]:L.append(nx[L[-1]])
    assert len(L)==len(nx),('고리',len(L),len(nx));return L
def make(name,h):
    f=F[name];X,Q=net(f,h);L=rim(Q);E=edges(Q);n=len(X);X=proj(f,X,8);fix=np.zeros(n,bool);fix[L]=1
    for it in range(40):
        S=np.zeros((n,3));C=np.zeros(n)
        for a,b in ((0,1),(1,0)):np.add.at(S,E[:,a],X[E[:,b]]);np.add.at(C,E[:,a],1)
        g=grad(f,X);d=S/C[:,None]-X;d-=g*(d*g).sum(1)[:,None];d[fix,0]*=0;X=proj(f,X+d*.5,2)
    X=proj(f,X,10);N=grad(f,X,1.0e-3);l=np.linalg.norm(X[E[:,0]]-X[E[:,1]],axis=1)*1000;print(name,'점',n,'네모',len(Q),'변(mm)',np.percentile(l,[1,50,99]).round(1),'오차',np.abs(f(X)).max(),'고리',len(L));return X,N,Q,L
J=json.load(open('/tmp/n1game.old.json'))['n2']['body'];D=lambda k,t:np.frombuffer(base64.b64decode(J[k]),t)
P=D('p',np.int16).reshape(-1,3);Nn=D('n',np.int8).reshape(-1,3);I=D('i',np.uint16).reshape(-1,3);j=D('j',np.uint8).reshape(-1,4);w=D('w',np.uint8).reshape(-1,4);nb=len(P);mv=D('mv',np.uint16).reshape(nb,-1);ft=D('ft',np.uint8);g=D('g',np.uint8);b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
KT=cKDTree(P/16384.)
def pack(name,h):
    f_=F[name];X,N,Q,Lp=make(name,h);p=P.copy();n=Nn.copy();A=[j.copy(),w.copy(),mv.copy(),ft.reshape(nb,-1).copy(),g.reshape(nb,-1).copy()];I2=[];drop=np.zeros(len(I),bool)
    for sg in (1,-1):
        mir=np.array([sg,1,1.]);loc=(P/16384.*mir-HC)@R.T;side=P[:,0]*sg>.15*16384;ha=side&(loc[:,0]>-.0610)
        # 남길 마지막 팔 고리와 그 너머(손)를 격자를 따라 가른다
        rows=Z0['rows'];kk=[r for r in range(len(rows)) if ((X0[rows[r]]-HC)@d1).max()<AC-.002][-1];_,rg=KT.query(X0[rows[kk]]*mir);st=np.zeros(nb,bool);tip=int(np.where(side)[0][np.argmax(loc[side,0])]);wall=np.zeros(nb,bool);wall[rg]=1;st[tip]=1
        while True:
            t=I[st[I].any(1)].ravel();c=st.sum();st[t[~wall[t]]]=1
            if st.sum()==c:break
        dead=st;print('   고리',kk,'손 점',dead.sum(),'고리 자리',loc[rg,0].min().round(4),loc[rg,0].max().round(4)) if sg>0 else 0;drop|=dead[I].any(1);slot=np.where(dead)[0];k=len(slot);m=len(X);base=len(p);ids=np.r_[slot[:m],base+np.arange(max(0,m-k))]
        arm_=side&(loc[:,0]>-.14);src=np.where(arm_)[0];oa=loc[src];nn=np.array([src[np.argmin((oa[:,0]-x[0])**2*4+((oa[:,1:]/np.maximum(np.linalg.norm(oa[:,1:],axis=1),1e-6)[:,None]-x[1:]/max(np.linalg.norm(x[1:]),1e-6))**2).sum(1)*2e-5)] for x in X])
        Wp=np.round((X@R+HC)*mir*16384).astype(np.int16);Np=np.round(N@R*mir*127).astype(np.int8);tw=thw(X);D_=np.zeros((len(X),31));r_=np.arange(len(X));[np.add.at(D_,(r_,j[nn][:,c]),w[nn][:,c]/255.) for c in range(4)];D_*=(1-tw.sum(1))[:,None];D_[:,27 if sg>0 else 28]=tw[:,0];D_[:,29 if sg>0 else 30]=tw[:,1];o_=np.argsort(-D_,1)[:,:4];v_=np.take_along_axis(D_,o_,1);v_=np.round(v_/v_.sum(1,keepdims=True)*255);v_[:,0]+=255-v_.sum(1);o_=np.where(v_>0,o_,0);jw=[o_.astype(np.uint8)];v_=v_.astype(np.uint8)
        new=[Wp,Np]+[jw[0],v_]+[a[nn] for a in (mv,ft.reshape(nb,-1),g.reshape(nb,-1))];cur=[p,n]+A;out=[]
        for c,v in zip(cur,new):
            c=c.copy();c[ids[:min(m,k)]]=v[:min(m,k)];out.append(np.vstack([c,v[k:]]) if m>k else c)
        p,n,A=out[0],out[1],out[2:];q_=proj(f_,loc[rg],4);p[rg]=np.round((q_@R+HC)*mir*16384);n[rg]=np.round(grad(f_,q_,1e-3)@R*mir*127)
        T=np.vstack([Q[:,[0,1,2]],Q[:,[0,2,3]]]);T=ids[T]
        # 고리 잇기
        ang=lambda q:np.arctan2(q[:,2],q[:,1])%(2*np.pi);ra=ang(loc[rg]);o1=rg[np.argsort(ra)];r1=np.sort(ra);la=ang(X[Lp]);o2=ids[np.array(Lp)[np.argsort(la)]];r2=np.sort(la);a=b=0;Z=[]
        off=np.argmin(np.abs((r2-r1[0]+np.pi)%(2*np.pi)-np.pi));o2=np.roll(o2,-off);r2=np.roll(r2,-off);r2=np.unwrap(r2);r2-=2*np.pi*np.round((r2[0]-r1[0])/2/np.pi);r1=np.r_[r1,r1[0]+2*np.pi];r2=np.r_[r2,r2[0]+2*np.pi];o1=np.r_[o1,o1[0]];o2=np.r_[o2,o2[0]]
        while a<len(o1)-1 or b<len(o2)-1:
            if b==len(o2)-1 or (a<len(o1)-1 and r1[a+1]<=r2[b+1]):Z.append([o1[a],o1[a+1],o2[b]]);a+=1
            else:Z.append([o1[a],o2[b+1],o2[b]]);b+=1
        Z=np.array(Z);q=p[Z].astype(float);fn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);bad=(fn*n[Z].astype(float).sum(1)).sum(1)<0;Z[bad]=Z[bad][:,::-1]
        q=p[T].astype(float);fn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);bad=(fn*n[T].astype(float).sum(1)).sum(1)<0;T[bad]=T[bad][:,::-1];I2+= [T,Z]
    ii=np.vstack([I[~drop]]+I2).astype(np.uint16);print('   전체 점',len(p),'세모',len(ii),'(원래',nb,len(I),')');return dict(J,p=b64(p),n=b64(n),i=b64(ii),j=b64(A[0]),w=b64(A[1]),mv=b64(A[2]),ft=b64(A[3]),g=b64(A[4]),nb=len(p))
def masks(old,new):
    """소매에 가린 점 표(tops[].h)를 새 손 점에 맞춘다: 원래 가리던 데까지만 가린다"""
    n0=len(P);Pn=np.frombuffer(base64.b64decode(new['p']),np.int16).reshape(-1,3)/16384.;ch=np.ones(len(Pn),bool);ch[:n0]=(np.round(Pn[:n0]*16384).astype(int)!=P).any(1);a=lambda q:(np.c_[np.abs(q[:,0]),q[:,1:]]-HC)@d1;ao=a(P/16384.);an=a(Pn);arm=np.abs(P[:,0])>.15*16384;R_={}
    for k,T in old.items():
        T=dict(T)
        if T.get('h'):
            h=np.unpackbits(np.frombuffer(base64.b64decode(T['h']),np.uint8),bitorder='little');b=np.zeros(len(Pn),np.uint8);b[:n0]=h[:n0];m=h[:n0].astype(bool)&arm;thr=ao[m].max() if m.any() else -9
            sl=ch&(np.abs(Pn[:,0])>.15);b[sl]=(an[sl]<=thr) if thr>-.099 else 0;T['h']=b64(np.packbits(b,bitorder='little'))
        R_[k]=T
    return R_
if __name__=='__main__':
    print('엄지 관절(몸 좌표)',[(np.array(TJ[k])@R+HC).round(5).tolist() for k in 'AK'],'손 축 x',d1,'z',UP)
    p_='/home/claude/float/tools/3d/char/n1game.json';J0=json.load(open('/tmp/n1game.old.json'));B2=pack('S1',.0072);J0['n2']['tops']=masks(J0['n2']['tops'],B2);J0['n2']['body']=B2;open(p_,'w').write(json.dumps(J0,separators=(',',':'),ensure_ascii=False))
