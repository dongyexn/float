"""손 부품(2026-12-27 사용자 결정: 넨도로이드처럼 손을 갈아 끼운다). 내린 손 rest · 편 손 open · 쥔 손 grip · 브이 peace.
 넨도로이드 손의 요령: 손가락은 거의 붙어 있고 사이에 얕은 골만, 손끝은 층이 진다. 손바닥은 납작하고 손끝으로 갈수록 좁다. 관절 대신 동작마다 다른 손.
 식(SH)을 네모로만 떠서(net) 곧은 팔의 고리(모든 손이 같은 고리)에 잇는다. 손 좌표: x 손끝, y 엄지 쪽, z 손등.
 담는 곳: n2.body에는 rest가 들어가고(hi = 두 손의 세모 자리), 나머지는 n2.hands에 왼손만(오른손은 char.js가 뒤집는다), n2.hr = 고리 점 번호, tops[].ha = 소매가 가리는 데까지.
 쓰기: ① body.py의 body()로 /tmp/hb.npz(X,Q,N,rows=I['rows'][-18:],d1=AX.d1) ② 공 손이던 n1game.json(main e5547c2~5b94b9b)을 /tmp/n1game.old.json으로 ③ 이 파일. 확인은 seam.py. 옛 벙어리장갑 손·엄지 뼈는 버렸다."""
import sys,json,base64,numpy as np
from scipy.spatial import cKDTree
Z0=np.load('/tmp/hb.npz');X0=Z0['X'];d1=np.r_[Z0['d1'],0];HC=np.array([.264,.360,.0945]);EZ=np.array([0,0,1.]);UP=np.array([-d1[1],d1[0],0]);R=np.stack([d1,EZ,UP])
def smin(a,b,k):h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
def ell(q,c,r,n=2.):
    v=np.abs((q-np.array(c))/np.array(r));e=(v**n).sum(-1)**(1/n);g=np.linalg.norm((v**(n-1))/np.array(r),axis=-1)/np.maximum(e,1e-6)**(n-1);return (e-1)/np.maximum(g,1e-6)
def cap(q,a,b,ra,rb):
    a=np.array(a,float);b=np.array(b,float);d=b-a;t=np.clip(((q-a)@d)/(d@d),0,1);return np.linalg.norm(q-a-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t)
_L=(X0-HC)@R.T;_m=(X0[:,0]>.15)&(_L[:,0]>-.10)&(_L[:,0]<-.072);ARR=float(np.hypot(_L[_m,1],_L[_m,2]).mean())
arm=lambda q:cap(q,(-.092,0,0),(-.048,0,0),ARR,.0262)*(q[...,0]>-.092)+(np.hypot(q[...,1],q[...,2])-ARR)*(q[...,0]<=-.092)   # 손목은 살짝 잘록하게
KN=[(.001,.0245,.001),(.005,.0083,.003),(.002,-.0080,.002),(-.005,-.0232,-.001)]   # 손가락 뿌리(검지·중지·약지·새끼)
FL=[(.0245,.0172,.0126),(.0262,.0186,.0134),(.0246,.0175,.0128),(.0198,.0142,.0108)]   # 마디 길이
FR=[(.0126,.0112,.0088),(.0130,.0115,.0090),(.0126,.0111,.0088),(.0114,.0100,.0080)]   # 굵기: 끝으로 갈수록 가늘다
def finger(q,i,bend,yaw=0.,ln=1.,fat=1.):
    """bend = 세 마디를 손바닥 쪽으로 굽힌 각(도), yaw = 엄지 쪽으로 벌린 각"""
    p=np.array(KN[i],float);u=None;th=0.;y=np.radians(yaw);r=FR[i];rr=[r[0],r[0]*.4+r[1]*.6,r[1]*.75+r[2]*.25,r[2]]
    for k in range(3):
        th+=np.radians(bend[k]);d=np.array([np.cos(th)*np.cos(y),np.sin(y)*max(np.cos(th),0),-np.sin(th)]);e=p+d*FL[i][k]*ln;f=1+(fat-1)*min(1,k);c=cap(q,p,e,rr[k]*f,rr[k+1]*fat);u=c if u is None else smin(u,c,.0003+.012*abs(np.sin(np.radians(bend[k]))));p=e
    return u
def hand(q,fs,th,tr=(.0165,.0138,.0106),pz=.0240,dent=.004,kf=.0040,kt=.006):
    s=ell(q,(-.020,.0005,.000),(.037,.0370,pz),2.4);t=np.clip(-q[...,2]/.02,0,1);s=s+dent*np.exp(-((q[...,0]+.014)/.020)**2-((q[...,1]+.004)/.020)**2)*t;F_=None
    for i,f in enumerate(fs):
        c=finger(q,i,*f);F_=c if F_ is None else smin(F_,c,kf)
    s=smin(s,F_,.014);s=smin(s,arm(q),.030);A,K,T=th;return smin(s,smin(cap(q,A,K,tr[0],tr[1]),cap(q,K,T,tr[1],tr[2]),.004),kt)
_f=((48,60,66),0,1.02,1.04);_i=((44,60,66),0,1.02,1.04);_p=((54,62,66),0,1.12,1.04)   # 주먹 쥔 손가락(중지·약지, 검지, 새끼)
SH={
'rest':lambda q:hand(q,[((12,15,12),-3),((13,16,12),-1),((15,18,14),1),((18,20,16),5)],((-.040,.011,-.006),(-.020,.032,-.013),(.001,.041,-.020))),
'open':lambda q:hand(q,[((1,4,4),8),((0,3,4),2),((1,4,4),-4),((3,6,5),-12)],((-.040,.011,-.005),(-.023,.034,-.008),(-.007,.055,-.009))),
'grip':lambda q:hand(q,[_i,_f,_f,_p],((-.040,.012,-.010),(-.022,.033,-.026),(.001,.022,-.045)),(.0165,.0140,.0118),dent=0.,kf=.0022,kt=.0035),
'peace':lambda q:hand(q,[((0,2,3),13,1.04),((0,2,3),-8,1.04),_f,_p],((-.040,.012,-.010),(-.022,.027,-.028),(-.001,.003,-.047)),dent=0.,kf=.0025,kt=.0035),
}
F=SH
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
    Q=np.array(Q);Q=Q[(X[Q][...,0]>AC).all(1)];Q=main(Q,X);use=np.unique(Q);mp=-np.ones(len(X),int);mp[use]=np.arange(len(use));return X[use],mp[Q]
def main(Q,X):   # 손목에 이어진 덩어리만(주먹 속에 갇힌 빈 곳은 버린다)
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc
    E=np.vstack([Q[:,[k,(k+1)%4]] for k in range(4)]);l=cc(coo_matrix((np.ones(len(E)),E.T),(len(X),len(X))),False)[1];return Q[l[Q[:,0]]==l[Q[X[Q[:,0],0].argmin(),0]]]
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
    f_=F[name];X,N,Q,Lp=make(name,h);p=P.copy();n=Nn.copy();A=[j.copy(),w.copy(),mv.copy(),ft.reshape(nb,-1).copy(),g.reshape(nb,-1).copy()];I2=[];CUT=dict(ids=[],rg=[]);drop=np.zeros(len(I),bool)
    for sg in (1,-1):
        mir=np.array([sg,1,1.]);loc=(P/16384.*mir-HC)@R.T;side=P[:,0]*sg>.15*16384;ha=side&(loc[:,0]>-.0610)
        # 남길 마지막 팔 고리와 그 너머(손)를 격자를 따라 가른다
        rows=Z0['rows'];kk=[r for r in range(len(rows)) if ((X0[rows[r]]-HC)@d1).max()<AC-.002][-1];_,rg=KT.query(X0[rows[kk]]*mir);st=np.zeros(nb,bool);tip=int(np.where(side)[0][np.argmax(loc[side,0])]);wall=np.zeros(nb,bool);wall[rg]=1;st[tip]=1
        while True:
            t=I[st[I].any(1)].ravel();c=st.sum();st[t[~wall[t]]]=1
            if st.sum()==c:break
        dead=st;print('   고리',kk,'손 점',dead.sum(),'고리 자리',loc[rg,0].min().round(4),loc[rg,0].max().round(4)) if sg>0 else 0;drop|=dead[I].any(1);slot=np.where(dead)[0];k=len(slot);m=len(X);base=len(p);ids=np.r_[slot[:m],base+np.arange(max(0,m-k))]
        arm_=side&(loc[:,0]>-.14);src=np.where(arm_)[0];oa=loc[src];nn=np.array([src[np.argmin((oa[:,0]-x[0])**2*4+((oa[:,1:]/np.maximum(np.linalg.norm(oa[:,1:],axis=1),1e-6)[:,None]-x[1:]/max(np.linalg.norm(x[1:]),1e-6))**2).sum(1)*2e-5)] for x in X])
        Wp=np.round((X@R+HC)*mir*16384).astype(np.int16);Np=np.round(N@R*mir*127).astype(np.int8);new=[Wp,Np]+[a[nn] for a in (j,w,mv,ft.reshape(nb,-1),g.reshape(nb,-1))];cur=[p,n]+A;out=[]
        for c,v in zip(cur,new):
            c=c.copy();c[ids[:min(m,k)]]=v[:min(m,k)];out.append(np.vstack([c,v[k:]]) if m>k else c)
        p,n,A=out[0],out[1],out[2:];q_=proj(f_,loc[rg],4);p[rg]=np.round((q_@R+HC)*mir*16384);n[rg]=np.round(grad(f_,q_,1e-3)@R*mir*127)
        T=np.vstack([Q[:,[0,1,2]],Q[:,[0,2,3]]]);T=ids[T];CUT['ids'].append(ids);CUT['rg'].append(rg)
        # 고리 잇기
        ang=lambda q:np.arctan2(q[:,2],q[:,1])%(2*np.pi);ra=ang(loc[rg]);o1=rg[np.argsort(ra)];r1=np.sort(ra);la=ang(X[Lp]);o2=ids[np.array(Lp)[np.argsort(la)]];r2=np.sort(la);a=b=0;Z=[]
        off=np.argmin(np.abs((r2-r1[0]+np.pi)%(2*np.pi)-np.pi));o2=np.roll(o2,-off);r2=np.roll(r2,-off);r2=np.unwrap(r2);r2-=2*np.pi*np.round((r2[0]-r1[0])/2/np.pi);r1=np.r_[r1,r1[0]+2*np.pi];r2=np.r_[r2,r2[0]+2*np.pi];o1=np.r_[o1,o1[0]];o2=np.r_[o2,o2[0]]
        while a<len(o1)-1 or b<len(o2)-1:
            if b==len(o2)-1 or (a<len(o1)-1 and r1[a+1]<=r2[b+1]):Z.append([o1[a],o1[a+1],o2[b]]);a+=1
            else:Z.append([o1[a],o2[b+1],o2[b]]);b+=1
        Z=np.array(Z);q=p[Z].astype(float);fn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);bad=(fn*n[Z].astype(float).sum(1)).sum(1)<0;Z[bad]=Z[bad][:,::-1]
        q=p[T].astype(float);fn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);bad=(fn*n[T].astype(float).sum(1)).sum(1)<0;T[bad]=T[bad][:,::-1];I2+= [T,Z]
    ii=np.vstack([I[~drop]]+I2).astype(np.uint16);k_=int((~drop).sum());m_=k_+len(I2[0])+len(I2[1]);CUT['hand']=[k_,m_,len(ii)];print('   전체 점',len(p),'세모',len(ii),'(원래',nb,len(I),')');return dict(J,p=b64(p),n=b64(n),i=b64(ii),j=b64(A[0]),w=b64(A[1]),mv=b64(A[2]),ft=b64(A[3]),g=b64(A[4]),nb=len(p),cut=CUT)
def armlen(q):return (np.c_[np.abs(q[:,0]),q[:,1:]]-HC)@d1
def build(old,h=.0052):
    """n2에 담을 것: 몸(rest 손), 나머지 손(왼손만), 소매가 가리는 데(ha)"""
    out={};DD={k:np.dtype(t) for k,t in dict(p='<i2',n='i1',j='u1',w='u1').items()};body=pack('rest',h);hr=None
    for k in SH:
        B=pack(k,h);I_=np.frombuffer(base64.b64decode(B['i']),np.uint16).reshape(-1,3);c=B['cut'];n=c['hand'];ids=c['ids'][0];rg=c['rg'][0];T=I_[n[0]:n[1]]
        if hr is None:hr=[r.tolist() for r in c['rg']];body['hi']=[int(x) for x in n]
        if k=='rest':continue
        mp={int(v):i for i,v in enumerate(ids)};mp.update({int(v):60000+i for i,v in enumerate(rg)});d={'i':b64(np.array([mp[int(v)] for v in T.ravel()],'<u2')),'nb':len(ids)}
        for a,t in DD.items():d[a]=b64(np.frombuffer(base64.b64decode(B[a]),t).reshape(B['nb'],-1)[ids])
        out[k]=d
    body.pop('cut');P1=np.frombuffer(base64.b64decode(body['p']),np.int16).reshape(-1,3)/16384.;P0=P/16384.;n0=len(P);ch=np.ones(len(P1),bool);ch[:n0]=(np.round(P1[:n0]*16384).astype(int)!=P).any(1);ar=np.abs(P0[:,0])>.15;tops={}
    for k,T in old.items():
        T=dict(T)
        if T.get('h'):   # 손 점은 표에서 빼고(0), 어디까지 가리는지는 ha로 넘긴다 — char.js가 모든 손에 똑같이 쓴다
            u=np.unpackbits(np.frombuffer(base64.b64decode(T['h']),np.uint8),bitorder='little');b=np.zeros(len(P1),np.uint8);b[:n0]=u[:n0];m=u[:n0].astype(bool)&ar;thr=armlen(P0)[m].max() if m.any() else -9;sl=ch&(np.abs(P1[:,0])>.15);b[sl]=0;T['h']=b64(np.packbits(b,bitorder='little'));T['ha']=round(float(thr),4)
        tops[k]=T
    return body,out,hr,tops
if __name__=='__main__':
    p_='/home/claude/float/tools/3d/char/n1game.json';J0=json.load(open('/tmp/n1game.old.json'));n2=J0['n2'];n2['body'],n2['hands'],n2['hr'],n2['tops']=build(n2['tops']);open(p_,'w').write(json.dumps(J0,separators=(',',':'),ensure_ascii=False));print({k:v['nb'] for k,v in n2['hands'].items()},'hi',n2['body']['hi'],{k:t.get('ha') for k,t in n2['tops'].items()})
