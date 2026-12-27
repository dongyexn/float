"""손 시안(2026-12-27). 공 손의 점을 새 모양(식) 위로 옮기고 엄지·손가락 자리만 네모를 넷으로 쪼갠다. 손목 위쪽 팔·소매·뼈 무게는 그대로.
 A 둥근 손+엄지 · B 벙어리장갑 · C 살짝 쥔 손 · D 뭉툭한 손가락. 엄지·손가락은 조금씩 자라게 하며 편다(SC) — 한 번에 붙이면 면이 접힌다.
 먼저 body.py의 body()로 반쪽 격자를 /tmp/hb.npz(X,Q,d1)에 담는다. 결과는 n1game.json의 n2.body를 바꿀 묶음. 결재 전이라 게임에는 아직 없다."""
import sys,json,base64,numpy as np
from scipy.spatial import cKDTree
Z=np.load('/tmp/hb.npz');X0=Z['X'];Q0=Z['Q'];d1=np.r_[Z['d1'],0];HC=np.array([.264,.360,.0945]);EZ=np.array([0,0,1.]);UP=np.array([-d1[1],d1[0],0]);R=np.stack([d1,EZ,UP])
def smin(a,b,k):h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
def smax(a,b,k):return -smin(-a,-b,k)
def ell(q,c,r,n=2.):
    v=np.abs((q-np.array(c))/np.array(r));e=(v**n).sum(-1)**(1/n);g=np.linalg.norm((v**(n-1))/np.array(r),axis=-1)/np.maximum(e,1e-6)**(n-1);return (e-1)*e**0/np.maximum(g,1e-6)
def cap(q,a,b,ra,rb):
    a=np.array(a,float);b=np.array(b,float);d=b-a;t=np.clip(((q-a)@d)/(d@d),0,1);return np.linalg.norm(q-a-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t)
arm=lambda q:cap(q,(-.30,0,0),(-.02,0,0),ARR,ARR)
SC=[1.]
TH={'A':((-.012,.028,-.004),(.020,.066,-.010),.0215,.0190),'B':((-.014,.026,-.004),(.018,.068,-.012),.0215,.0190),'C':((-.014,.036,-.002),(.026,.047,-.024),.0195,.0180),'D':((-.024,.022,-.006),(.012,.064,-.018),.0200,.0175)}
def thumb(q,n):
    a,b,ra,rb=TH[n];a=np.array(a);b=np.array(b);t=SC[0];return cap(q,a*(.35+.65*t),a*(.35+.65*t)+(b-a*(.35+.65*t))*max(t,.05),ra,rb)
def hA(q):   # 둥근 손 + 엄지
    s=ell(q,(.002,-.002,0),(.0600,.0590,.0545),2.);return smin(smin(s,thumb(q,'A'),.014),arm(q),.018)
def hB(q):   # 벙어리장갑
    s=ell(q,(.005,-.003,0),(.0620,.0560,.0450),2.15);return smin(smin(s,thumb(q,'B'),.014),arm(q),.018)
def hC(q):   # 살짝 쥔 손
    s=ell(q,(-.001,-.002,.007),(.0560,.0560,.0450),2.08);r=ell(q,(.018,-.004,-.027*SC[0]),(.0330,.0500,.0300),2.15);return smin(smin(smin(s,r,.007),thumb(q,'C'),.007),arm(q),.018)
def hD(q):   # 뭉툭한 손가락
    s=ell(q,(-.014,-.002,0),(.0430,.0500,.0400),2.2);u=None;t=SC[0]
    for b,a,sp in ((-.0385,.040,-.10),(-.0130,.054,-.03),(.0125,.056,.03),(.0375,.047,.09)):
        e=np.array((a*(.25+.75*t),b+sp*.05,-.016*t));m=np.array((a*(.12+.38*t),b*.96,0.));c=np.minimum(cap(q,(-.010,b*.85,0),m,.0165,.0168),cap(q,m,e,.0168,.0158));u=c if u is None else smin(u,c,.004)
    return smin(smin(smin(s,u,.012),thumb(q,'D'),.010),arm(q),.018)
_L=(X0-HC)@R.T;_m=(X0[:,0]>.15)&(_L[:,0]>-.10)&(_L[:,0]<-.072);ARR=float(np.hypot(_L[_m,1],_L[_m,2]).mean());print('팔 반지름',ARR,np.hypot(_L[_m,1],_L[_m,2]).std())
F={'A':hA,'B':hB,'C':hC,'D':hD}
def fine(name,p):   # 더 잘게 나눌 자리
    m=(cap(p,*TH[name])<.008)&(p[:,1]>.026)
    if name=='D':m|=p[:,0]>.000
    return m
def grad(f,p,e=4e-4):
    g=np.stack([(f(p+np.eye(3)[k]*e)-f(p-np.eye(3)[k]*e)) for k in range(3)],-1);return g/(np.linalg.norm(g,axis=-1,keepdims=True)+1e-12)
def proj(f,p,n=6):
    for _ in range(n):p=p-grad(f,p)*(f(p))[:,None]*.9
    return p
def edges(Q):
    E=np.vstack([Q[:,[k,(k+1)%4]] for k in range(4)]);return np.unique(np.sort(E,1),axis=0)
def make(name,sub,X1=None):
    f=F[name];L=(X0-HC)@R.T;hand=(X0[:,0]>.15)&(L[:,0]>-.085);free=(X0[:,0]>.15)&(L[:,0]>-.076)
    X=L.copy() if X1 is None else X1.copy();Q=Q0.copy();par=None
    if sub:
        core=free[Q].all(1)&fine(name,X[Q].mean(1));C=Q[core];E=edges(C);em={tuple(e):len(X)+i for i,e in enumerate(E)};Xm=X[E].mean(1);ci={i:len(X)+len(E)+i for i in range(len(C))};Xc=X[C].mean(1);PAR=[list(e) for e in E]+[list(c) for c in C]
        nq=[]
        for i,c in enumerate(C):
            m=[em[tuple(sorted((c[k],c[(k+1)%4])))] for k in range(4)]
            for k in range(4):nq.append([c[k],m[k],ci[i],m[k-1]])
        # 경계 네모: 쪼개진 변이 있으면 세모로
        rest=Q[~core];T=[]
        for q in rest:
            pts=[]
            for k in range(4):
                pts.append(q[k]);e=em.get(tuple(sorted((q[k],q[(k+1)%4]))))
                if e is not None:pts.append(e)
            if len(pts)==4:T+= [[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
            else:
                j=[i for i,p in enumerate(pts) if p>=len(L)][0];o=pts[j:]+pts[:j]
                for k in range(1,len(o)-1):T.append([o[0],o[k],o[k+1]])
        X=np.vstack([X,Xm,Xc]);free=np.r_[free,np.ones(len(Xm)+len(Xc),bool)];Q=np.array(nq);tri=np.vstack([np.array(T),Q[:,[0,1,2]],Q[:,[0,2,3]]]);par=PAR;AQ=np.vstack([rest,Q])
    else:tri=np.vstack([Q[:,[0,1,2]],Q[:,[0,2,3]]]);AQ=Q
    # 가운데에서 뻗어 겉면에 닿는 자리(가장 바깥)
    fi=np.where(free)[0]
    SC[0]=1. if sub else 0.
    if X1 is None:
     p=X[fi];c0=np.array([-.004,0,0]);w=np.clip((p[:,0]+.062)/.03,0,1)
     d=p-c0;r=np.linalg.norm(d,axis=1);d/=r[:,None];t=np.linspace(.12,.0,241);s=np.stack([f(c0+d*u) for u in t]);k=(s<0).argmax(0);tt=t[k];y=c0+d*tt[:,None];y=np.where((p[:,0]>-.030)[:,None],y,p);y=proj(f,y,5);X[fi]=y
    else:X[fi]=proj(f,X[fi],5)
    E=edges(AQ);n=len(X)
    keep=free[E].any(1);E=E[keep]
    IT=300 if sub else 420
    for it in range(IT):
        if not sub:SC[0]=min(1.,it/300)
        S=np.zeros((n,3));C_=np.zeros(n);l=np.linalg.norm(X[E[:,0]]-X[E[:,1]],axis=1);wt=l**.8
        for a_,b_ in ((0,1),(1,0)):np.add.at(S,E[:,a_],X[E[:,b_]]*wt[:,None]);np.add.at(C_,E[:,a_],wt)
        g=grad(f,X[fi]);dd=S[fi]/C_[fi,None]-X[fi];dd-=g*(dd*g).sum(1)[:,None];Y=X[fi]+dd*.5;X[fi]=proj(f,Y,2)
    SC[0]=1.
    X[fi]=proj(f,X[fi],3);N=grad(f,X[fi]);W=X@R+HC;NW=N@R;print(name,'점',len(fi),'변(mm)',np.percentile(np.linalg.norm(X[E[:,0]]-X[E[:,1]],axis=1)*1000,[1,50,99]).round(1),'오차',np.abs(f(X[fi])).max())
    return W,NW,fi,tri,par,X
J=json.load(open('/home/claude/float/tools/3d/char/n1game.json'))['n2']['body'];D=lambda k,t:np.frombuffer(base64.b64decode(J[k]),t)
P=D('p',np.int16).reshape(-1,3);Nn=D('n',np.int8).reshape(-1,3);I=D('i',np.uint16).reshape(-1,3);j=D('j',np.uint8).reshape(-1,4);w=D('w',np.uint8).reshape(-1,4);mv=D('mv',np.uint16).reshape(-1,3) if len(D('mv',np.uint16))==3*len(P) else D('mv',np.uint16).reshape(len(P),-1);ft=D('ft',np.uint8);g=D('g',np.uint8);nb=len(P)
kt=cKDTree(P/16384.);b64=lambda a:base64.b64encode(a.tobytes()).decode()
def pack(name,sub):
    X1=make(name,False)[5];W,NW,fi,tri,par,_=make(name,True,X1[:len(X0)]);p=P.copy();n=Nn.copy();A=[j,w,mv,ft.reshape(nb,-1),g.reshape(nb,-1)];n0=len(X0);out_i=[I];new=[];nn=[];ex=[[] for _ in A]
    drop=np.zeros(len(I),bool)
    for sg in (1,-1):
        mir=np.array([sg,1,1.]);_,ix=kt.query(X0*mir);a=fi[fi<n0];p[ix[a]]=np.round(W[a]*mir*16384);n[ix[a]]=np.round(NW[fi<n0]*mir*127)
        if par:
            base=nb+len(new);mp=np.r_[ix,base+np.arange(len(par))];pos={v:i for i,v in enumerate(fi)}
            for k,pr in enumerate(par):
                v=n0+k;new.append(np.round(W[v]*mir*16384));nn.append(np.round(NW[pos[v]]*mir*127));q=ix[pr]
                for e,arr in zip(ex,A):e.append(arr[q[0]] if arr is mv or arr is j else np.round(arr[q].astype(float).mean(0)))
            hv=np.zeros(nb,bool);hv[ix[(X0[:,0]>.15)&((X0-HC)@d1>-.10)]]=1;drop|=hv[I].all(1);hs=np.zeros(n0+len(par),bool);hs[:n0]=(X0[:,0]>.15)&((X0-HC)@d1>-.10);hs[n0:]=1
            t=tri[hs[tri].all(1)];t=mp[t];out_i.append(t if sg>0 else t[:,::-1])
    out_i[0]=I[~drop]
    if par:p=np.vstack([p,new]).astype(np.int16);n=np.vstack([n,nn]).astype(np.int8);A=[np.vstack([a,np.array(e)]).astype(a.dtype) for a,e in zip(A,ex)]
    ii=np.vstack(out_i).astype(np.uint16);print(name,'점',len(p),'세모',len(ii),'(원래',nb,len(I),')')
    return dict(J,p=b64(p),n=b64(n),i=b64(ii),j=b64(A[0]),w=b64(A[1]),mv=b64(A[2]),ft=b64(A[3]),g=b64(A[4]),nb=len(p))
if __name__=='__main__':
    # hb.npz 만들기: import body as B; f,X,N,Q,I=B.body(); np.savez('/tmp/hb.npz',X=X,Q=Q,N=N,d1=B.AX.d1)
    O={k:pack(k,True) for k in 'ABCD'};json.dump(O,open('/tmp/hands.json','w'))
    O['0']=J;S=[["eval","window.__HB=%s;1"%json.dumps(O)]];json.dump(S,open('/tmp/hinj.json','w'))
