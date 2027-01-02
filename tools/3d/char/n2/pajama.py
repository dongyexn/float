"""잠옷(2027-01-01): 파자마와 동물 후드 잠옷(공룡·꿀벌·펭귄). 바탕은 오버핏 몸판(오버긴)과 조거·슬랙스, 여기서는 얹는 조각만. 머리에 쓴 동물 후드와 수면 모자는 play/34-rainhood.js. 순서: onep.py → rain.py → pajama.py
   동물 잠옷의 색은 펫 옷(pets/n2/wear.js)과 같다 — 커플룩"""
import sys;sys.argv=sys.argv[:1]
from onep import *
from rain import hood
import onep as _O
_c=_O.cast
def cast(T,O_,D_):
    """점과 점 사이로 새는 광선은 살짝 옮겨 다시 쏜다"""
    O_,D_=np.asarray(O_,float),np.asarray(D_,float);R=_c(T,O_,D_)
    for e in(.0004,-.0004,.0010,-.0010,.0020,-.0020):
        k=np.isnan(R).any(1)
        if not k.any():break
        R[k]=_c(T,O_[k]+[e*.7,e,e*.3],D_[k])
    return R
_O.cast=cast
from scipy.interpolate import PchipInterpolator as PI
def fin(T,q,n,t,L,H,W,s=1,m=18,w=None,sink=.004):
    """둥근 지느러미(등 뿔): 밑 길이 L(t 방향), 높이 H, 두께 W. 끝이 뒤로 조금 눕는다"""
    n=un(n);t=un(t-n*(t@n));b=np.cross(n,t);R=[]
    for h in(-sink/H,.0,.25,.5,.72,.88,.97):
        k=max(.0,1-max(h,0))**.72;c=q+n*H*h-t*L*.16*max(h,0)**1.5*s;a=np.arange(m)/m*2*np.pi;R.append(c+np.outer(np.cos(a)*L*.5*k,t)+np.outer(np.sin(a)*W*.5*(.35+.65*k),b))
    return solid(T,R,[.82,.88,1,1,1,1,1],T.wt(q) if w is None else w)
def ball(T,c,r,w,sc=(1,1,1),m=18,k=1.):
    a=np.arange(m)/m*2*np.pi;R=[np.array(c)+np.stack([np.cos(a)*np.sin(h)*r*sc[0],0*a+np.cos(h)*r*sc[1],np.sin(a)*np.sin(h)*r*sc[2]],1) for h in np.linspace(.12,np.pi-.12,11)];return solid(T,R,[k]*len(R),w)
def belly(TB,y0,y1,w,rb=.5,rt=.5):return patch(TB,0,(y0+y1)/2,w,y1-y0,th=.0030,rd=rb,rt=rt,nu=35,nv=49)
def knobs(TB,ys,r=.0078):return join(studs(TB,[(0.,y) for y in ys],r=r,of=.0046))
def back(T,y):q,n=T.at(.0,y,1);return q,un(n)
def tail(T,pts,rr,m=20):
    """엉덩이에 단단히 붙은 꼬리"""
    P=np.array(pts);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];v=np.linspace(0,l[-1],15);X=np.stack([PI(l,P[:,k])(v) for k in range(3)],1);r=PI(l,rr)(v);return X,r
HIP=np.zeros(27);HIP[0]=1.
Y0,Y1=.2640,.4200
def whole(tt=None,key='onesie|sl',kind='onesie'):
    """허리 이음매 없는 한 장(완성 자리): 윗옷 허리(.41)에서 바지 골반(.264)까지. 위아래 끝은 천 속으로 스며 단이 보이지 않는다. 돌려주는 것: 조각, 윗옷과 이은 겉면"""
    import apron as A;T,TB=tt or A.cover('잠옷');T,TB=exact(T),exact(TB);q=J['n2']['pants'][key];p=U(q['p'],'<i2').reshape(-1,3)/65536.;n=U(q['n'],'i1').reshape(-1,3)/127.;I=U(q['i'],'<u2').reshape(-1,3).astype(int);o=len(p)
    L=Tee(dict(p=np.vstack([p,p*[-1,1,1]]).ravel(),n=np.vstack([n,n*[-1,1,1]]).ravel(),i=np.vstack([I,I[:,::-1]+o]).ravel(),j=np.zeros((2*o,4),int).ravel(),w=np.tile([1.,0,0,0],(2*o,1)).ravel()));L.g=np.zeros(2*o);L=full(L);pw=pantw(key);m=128;th=np.arange(m)/m*2*np.pi;D_=np.stack([np.sin(th),0*th,np.cos(th)],1)
    import pants as PT_
    def sup(y):   # 바지 식 그대로(가랑이 위는 타원 하나)
        *_,hx,F_,B_=PT_.sec(PT_.FIT[kind],np.array(y));zc,b=(F_+B_)/2,(F_-B_)/2;p=np.stack([hx*np.sign(np.sin(th))*np.abs(np.sin(th))**(2/2.55),zc+b*np.sign(np.cos(th))*np.abs(np.cos(th))**(2/2.55)],1);a=np.arctan2(p[:,0],p[:,1]-ZC)%(2*np.pi);o_=np.argsort(a);return np.interp(th,a[o_],np.hypot(p[:,0],p[:,1]-ZC)[o_],period=2*np.pi)
    def ring(S_,y):
        if S_ is L and y>.300:return sup(y)
        g=fillring(cast(S_,np.tile([0,y,ZC],(m,1)),D_));return np.hypot(g[:,0],g[:,2]-ZC)
    ys=np.r_[Y0,Y0+.0035,Y0+.0080,np.linspace(Y0+.0150,Y1-.0150,24),Y1-.0080,Y1-.0035,Y1];R=[]
    for y in ys:
        rp=ring(L,min(y,.408));rt=ring(TB,max(y,.400));k=sm(.360,.412,y);R.append(rp*(1-k)+rt*k)
    R=np.array(R)
    for _ in range(6):R[1:-1]=(R[:-2]+2*R[1:-1]+R[2:])/4;R=(np.roll(R,1,1)+2*R+np.roll(R,-1,1))/4
    for i,y in enumerate(ys):   # 바지와 윗옷 겉면보다 늘 밖으로
        if y<.400:R[i]=np.maximum(R[i],ring(L,y)+.0022*sm(Y0+.006,Y0+.040,y)*sm(.402,.352,y))
        if y>.398:R[i]=np.maximum(R[i],ring(TB,y)+.0002)
    for _ in range(3):R=(np.roll(R,1,1)+2*R+np.roll(R,-1,1))/4
    for i,y in enumerate(ys):   # 아래 4cm는 바지 겉면에 그대로 붙어 내려간다(단이 지면 팬티 선처럼 보인다)
        k=sm(Y0+.045,Y0+.012,y)
        if k>0:R[i]=R[i]*(1-k)+(ring(L,y)+.0026*sm(Y0+.006,Y0+.040,y)+.0003)*k
    # 가슴에서 골반까지는 곡선 하나: 윗옷의 기울기로 떠나 바지의 기울기로 닿는다(굴곡·띠가 생기지 않는다)
    a_,b_=.3150,Y1;e_=.010;fb=ring(TB,b_);db=(fb-ring(TB,b_-.016))/.016;fa=ring(L,a_)+.0010;da=(ring(L,a_+e_)-ring(L,a_-e_))/(2*e_);bl=lambda q:(np.roll(q,2)+2*np.roll(q,1)+3*q+2*np.roll(q,-1)+np.roll(q,-2))/9
    for _ in range(4):db,da=bl(db),bl(da)
    for i,y in enumerate(ys):
        if y>a_:
            u=(y-a_)/(b_-a_);H=b_-a_;R[i]=(2*u**3-3*u*u+1)*fa+(u**3-2*u*u+u)*H*da+(3*u*u-2*u**3)*fb+(u**3-u*u)*H*db
    dn=(ys>.285)&(ys<.345)
    for _ in range(6):q_=R.copy();q_[1:-1]=(R[:-2]+2*R[1:-1]+R[2:])/4;R[dn]=q_[dn]
    R+=(-.0016*sm(Y0+.0070,Y0,ys)-0*ys)[:,None]
    G=np.stack([np.sin(th)*R,np.repeat(ys[:,None],m,1),ZC+np.cos(th)*R],-1);du=np.roll(G,-1,1)-np.roll(G,1,1);dv=np.gradient(G,axis=0);N=un(np.cross(du,dv));N*=np.sign((N*(G-[0,0,ZC])*[1,0,1]).sum(-1,keepdims=True))
    wt=lambda x:(lambda s:TB.wt(x)*s+pw(x)*(1-s))(sm(.335,.402,x[1]));W=np.array([wt(x) for x in G.reshape(-1,3)])
    Q=[[a*m+i,(a+1)*m+i,(a+1)*m+(i+1)%m,a*m+(i+1)%m] for a in range(len(ys)-1) for i in range(m)];P=G.reshape(-1,3);f=Q[m//2];nn=np.cross(P[f[2]]-P[f[0]],P[f[3]]-P[f[1]])
    if nn@N.reshape(-1,3)[f[0]]<0:Q=[q_[::-1] for q_ in Q]
    global LONG;LONG=stretch(T,TB,L,ys,R,th,wt)
    def nrm(x,n):   # 위아래 끝의 면 방향은 바로 밑 천과 같게
        a,b=sm(Y0+.045,Y0+.008,x[1]),sm(Y1-.030,Y1-.006,x[1])
        if a>0:n=n*(1-a)+L.near(x)[1]*a
        if b>0:n=n*(1-b)+TB.near(x)[1]*b
        return un(n)
    N=np.array([nrm(x,n) for x,n in zip(G.reshape(-1,3),N.reshape(-1,3))]).reshape(N.shape);piece=(P,Q,list(W),[1.]*len(P),N.reshape(-1,3))
    # 윗옷(.405 위)과 이은 겉면
    c=TB.P[TB.I][:,:,1].min(1)>.405;u,v=np.unique(TB.I[c],return_inverse=True);jj=np.argsort(-W,1)[:,:4];ti=np.array(Q)[:,[0,1,2,0,2,3]].reshape(-1,3);S_=Tee(dict(p=np.vstack([TB.P[u],P]).ravel(),n=np.vstack([TB.N[u],N.reshape(-1,3)]).ravel(),i=np.vstack([v.reshape(-1,3),ti+len(u)]).ravel(),j=np.vstack([TB.J[u],jj]).ravel(),w=np.vstack([TB.W[u],np.take_along_axis(W,jj,1)]).ravel()));S_.g=np.r_[TB.g[u],np.zeros(len(P))];return piece,LSK
LONG=None
def stretch(T,TB,L,ys,R,th,wt,yt=.4560):
    """윗옷 몸판을 골반까지 늘린 한 장: 점과 면은 게임 윗옷(오버긴) 그대로고 가슴 밑 점만 새 자리로 옮긴다 — 허리에 경계가 아예 없다(두 장을 겹치면 아무리 맞춰도 줄이 보인다, 2027-01-01 사용자)"""
    from scipy.interpolate import RegularGridInterpolator as RG
    P=T.P;u=cKDTree(TB.P[np.unique(TB.I)]).query(P)[0]<1e-7;v=np.nonzero(u&(P[:,1]<yt))[0];y=P[v][:,1];tv=np.arctan2(P[v][:,0],P[v][:,2]-ZC)%(2*np.pi);nb=72;bn=(tv/(2*np.pi)*nb).astype(int)%nb;hb=np.array([y[np.isin(bn,[(b-1)%nb,b,(b+1)%nb])].min() for b in range(nb)])
    for _ in range(6):hb=(np.roll(hb,1)+2*hb+np.roll(hb,-1))/4
    h0=np.interp(tv,(np.arange(nb)+.5)/nb*2*np.pi,hb,period=2*np.pi);s_=np.clip((yt-y)/(yt-h0),0,1.05);yn=y-(h0-Y0)*s_**1.5
    t=np.arctan2(P[v][:,0],P[v][:,2]-ZC)%(2*np.pi);r0=np.hypot(P[v][:,0],P[v][:,2]-ZC);m=len(th);t2=np.r_[th,2*np.pi];f=RG((ys,t2),np.hstack([R,R[:,:1]]))
    yo=np.linspace(h0.max()+.010,.4240,12);R0=[]
    for q in yo:g=fillring(cast(TB,np.tile([0,q,ZC],(m,1)),np.stack([np.sin(th),0*th,np.cos(th)],1)));R0.append(np.hypot(g[:,0],g[:,2]-ZC))
    R0=np.array(R0);g0=RG((yo,t2),np.hstack([R0,R0[:,:1]]));d=np.clip(r0-g0(np.stack([np.clip(y,yo[0],yo[-1]),t],1)),-.03,.0006);rn=f(np.stack([np.clip(yn,ys[0],ys[-1]),t],1))+d;k=sm(.4230,.4130,yn);r=r0*(1-k)+rn*k;X=P.copy();X[v]=np.stack([np.sin(t)*r,yn,ZC+np.cos(t)*r],1)
    # 옮긴 점끼리 고르게(겉면만, 겉면 위에서)
    fn=np.cross(X[T.I[:,1]]-X[T.I[:,0]],X[T.I[:,2]]-X[T.I[:,0]]);N=np.zeros_like(X)
    for c in range(3):np.add.at(N,T.I[:,c],fn)
    N=un(N);F0=np.cross(P[T.I[:,1]]-P[T.I[:,0]],P[T.I[:,2]]-P[T.I[:,0]]);M=np.zeros_like(X)
    for c in range(3):np.add.at(M,T.I[:,c],F0)
    N=un(T.N+(N-un(M)));N[v]=un(np.array([n*(1-a)+L.near(x)[1]*a if a>0 and dd>-.0015 else n for x,n,a,dd in zip(X[v],N[v],sm(Y0+.045,Y0+.008,yn),d)]))
    W=np.array([wt(x) for x in X[v]]);o=np.zeros((len(v),27));np.add.at(o,(np.arange(len(v))[:,None],T.J[v]),T.W[v]);q=sm(.4300,.4000,yn)[:,None];W=o*(1-q)+W*q;j=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,j,1);w/=w.sum(1)[:,None];print('늘린 윗옷',len(v),'밑단',h0.min().round(4),h0.max().round(4),'→',yn.min().round(4))
    global LSK;uu,vv=np.unique(TB.I,return_inverse=True);ix=cKDTree(P).query(TB.P[uu])[1];WW=np.zeros((len(P),27));np.add.at(WW,(np.arange(len(P))[:,None],T.J),T.W);WW[v]=W;JJ=np.argsort(-WW,1)[:,:4];LSK=Tee(dict(p=X[ix].ravel(),n=N[ix].ravel(),i=vv.reshape(-1),j=JJ[ix].ravel(),w=np.take_along_axis(WW,JJ,1)[ix].ravel()));LSK.g=T.g[ix];LSK=exact(full(LSK))
    return dict(n=len(P),v=b64(v,'<u2'),p=b64(np.round(X[v].ravel()*16384),'<i2'),d=b64(np.round(N[v].ravel()*127),'i1'),j=b64(j,'u1'),w=b64(np.round(w*255),'u1'))
_W=None
def base():
    global _W
    if _W is None:_W=whole()
    T=exact(mk('오버긴'));TA=armsplit(T)[1];return T,TA,_W[1],{'후드':hood(T),'소매단':out(S['cuffs'](T,dict(nt=44,w=.0150,out=.0042,tube=(.1690,.0412,.0420))),T)}
def tube_(X,r,ky=1.):a=np.arange(20)/20*2*np.pi;return [x+np.outer(np.cos(a),[1,0,0])*q+np.outer(np.sin(a),un(np.cross(t,[1,0,0])))*q*ky for x,q,t in zip(X,r,np.gradient(X,axis=0))]
def dino():
    T,TA,B,O=base();O['배']=out(join([belly(B,.2900,.5660,.1900,.46,.44)]),B);O['단추']=out(knobs(B,(.5200,.4560,.3920)),B);L=[]
    for y,s in((.5480,.0380),(.4900,.0480),(.4260,.0520),(.3600,.0480)):q,n=back(B,y);L.append(fin(B,q,n,np.array([0,-1.,0]),s*1.15,s*.84,.0160))
    z0=back(B,.3300)[0][2];X,r=tail(B,[(0,.3080,z0+.036),(0,.2880,z0-.020),(0,.2460,z0-.0800),(0,.2080,z0-.1400),(0,.2080,z0-.1950)],[.0700,.0640,.0450,.0250,.0070]);Rr=tube_(X,r,.92);O['꼬리']=out(join([solid(B,Rr,[1]*len(Rr),HIP)]),B);G=un(np.gradient(X,axis=0))
    for i,s in((3,.0420),(7,.0340),(10,.0250)):n=un(np.cross([1.,0,0],G[i]));n=n if n[1]>0 or n[2]<0 else -n;L.append(fin(B,X[i]+n*r[i]*.90,n,G[i],s*1.15,s*.85,.0140,w=HIP))
    O['등뿔']=out(join(L),B);return O
def shell(R,w):
    """얇고 휜 덩어리: 면 방향을 면마다 가운데로 따지면 오목한 쪽이 뒤집힌다 → 부피의 부호로 한꺼번에"""
    P,Q,k,f=loft(R,np.ones((len(R),len(R[0]))));P,Q=np.array(P),np.array(Q);a=P[Q]-P.mean(0);v=(np.cross(a[:,0],a[:,1])*a[:,2]).sum()+(np.cross(a[:,0],a[:,2])*a[:,3]).sum();Q=Q[:,::-1] if v<0 else Q;return P,Q.tolist(),np.repeat(w[None],len(P),0),k
def bee():
    T,TA,B,O=base();L=[belt(B,y,y+.0260,.0030,side=.0006) for y in(.3920,.3380,.2840)];O['줄']=out(join(L),B);O['소매줄']=out(join(sleeve(TA,.1335,.1450,.0024,fine=True)),T);O['단추']=out(knobs(B,(.5400,.5000)),B)
    W_=[];V_=[];q0,n0=back(B,.4740);w=B.wt(q0)
    for s in(1,-1):   # 벌 날개: 끝이 둥글고 넓은 물방울 두 쌍(앞날개 크고 뒷날개 작다). 테와 맥은 줄무늬 색
        for a,ln,wd,ox,oy,dz in((.46,.1900,.1180,.012,.008,0.),(-.26,.1360,.0920,.012,-.012,.0070)):
            d=un(np.array([s*np.cos(a),np.sin(a),-.40]));e=un(np.cross(d,[0,0,1.])*s);nn=un(np.cross(d,e));nn=nn*(1 if nn[2]<0 else -1);c0=q0+np.array([s*ox,oy,.006-dz*.4]);us=np.r_[0,.03,.08,np.linspace(.15,.88,12),.94,.975,.995]
            hw=lambda u:wd*.5*max(1e-3,(np.sin(np.pi*min(max(u,0),1)**1.55))**.62*(1 if u>.02 else .5))+.0050*(1-u)**3
            cv=lambda u,v:c0+d*ln*u+e*v-nn*.018*(u*u)+nn*.010*(1-(v/(wd*.5))**2)   # 살짝 오목하게 휜다
            R=[]
            for u in us:h=hw(u);b_=np.arange(20)/20*2*np.pi;R.append(np.array([cv(u,np.cos(t)*h)+nn*np.sin(t)*.0030*min(1,h/.006) for t in b_]))
            W_.append(shell(R,w))
            def line(P_,r):
                P_=np.array(P_);R=ends(pipe(P_,r,8),P_,r);V_.append(solid(B,R,[1]*len(R),w))
            uu=np.r_[np.linspace(.02,.90,22),.94,.97,.99];line([cv(u,hw(u)) for u in uu]+[cv(1.,0.)]+[cv(u,-hw(u)) for u in uu[::-1]],.0030)
            for k in(.34,-.30):
                for sd in(1,-1):line([cv(u,hw(.60)*k*np.sin(min(1,u/.62)*np.pi/2))+nn*sd*.0030 for u in np.linspace(.06,.80,14)],.0017)
    O['날개']=out(join(W_),B);O['날개맥']=out(join(V_),B);z0=back(B,.3300)[0][2];X,r=tail(B,[(0,.3250,z0+.012),(0,.3150,z0-.0180),(0,.3020,z0-.0480),(0,.2950,z0-.0680)],[.0300,.0270,.0160,.0030]);Rr=tube_(X,r);O['침']=out(join([solid(B,Rr,[1]*len(Rr),HIP)]),B);return O
def penguin():
    T,TA,B,O=base();O['배']=out(join([belly(B,.2820,.5860,.2120,.48,.40)]),B);O['단추']=out(knobs(B,(.5260,.4620,.3980)),B)
    z0=back(B,.3300)[0][2];X,r=tail(B,[(0,.3200,z0+.022),(0,.3000,z0-.0180),(0,.2760,z0-.0560),(0,.2660,z0-.0760)],[.0580,.0500,.0280,.0060]);Rr=tube_(X,r,.55);O['꼬리']=out(join([solid(B,Rr,[1]*len(Rr),HIP)]),B);return O
def berry():
    """딸기: 씨는 셰이더(uVs 4.4)가 온몸에 찍는다. 목둘레에 꼭지잎 깃"""
    T,TA,B,O=base();O['단추']=out(knobs(B,(.5000,.4360,.3720)),B);return O
def turtle():
    """아기 거북: 등에 도톰한 등딱지. 판은 봉긋하고 사이가 파이며, 둘레에 배와 같은 색 단"""
    T,TA,B,O=base();O['배']=out(join([belly(B,.2820,.5660,.1900,.46,.44)]),B);O['단추']=out(knobs(B,(.5200,.4560,.3920)),B)
    q,n=back(B,.4400);w=B.wt(q);z=un(n*[0,.5,1]);y=un(np.array([0,1.,0])-z*z[1]);x=np.array([1.,0,0]);c=q-z*.0100;RX,RY,D=.1330,.1480,.0860
    S_=[(0,.60),(0,0),(0,-.60)]+[(a,b) for a in(.62,-.62) for b in(.34,-.34)]+[(np.sin(a)*1.16,np.cos(a)*1.16) for a in(np.arange(12)+.5)/12*2*np.pi];S_=np.array(S_);m=96;th=np.arange(m)/m*2*np.pi;R=[];K=[]
    for h in np.r_[-.55,-.25,np.linspace(0,1.52,40)]:   # 밑면 → 둘레 → 꼭대기
        t=max(h,0);r=np.cos(t) if h>=0 else 1+h*1.2;ar=(np.pi/2-t)/(np.pi/2);u,v=np.sin(th)*ar,np.cos(th)*ar;d=np.sort(np.hypot(u[:,None]-S_[:,0],v[:,None]-S_[:,1]),1);e=sm(.02,.17,d[:,1]-d[:,0]) if h>0 else 0*th+.6;f=1+(e-.5)*.085
        R.append(c+np.outer(np.sin(th)*RX*r*f,x)+np.outer(np.cos(th)*RY*r*f,y)+np.outer((np.sin(t)*D if h>=0 else h*.030)*f,z));K.append(.58+.42*sm(.05,.75,e) if h>0 else 0*th+.7)
    P,Q,k,_=loft(R,np.array(K));P,Q=np.array(P),np.array(Q);a=P[Q]-P.mean(0);v=(np.cross(a[:,0],a[:,1])*a[:,2]).sum()+(np.cross(a[:,0],a[:,2])*a[:,3]).sum();Q=Q[:,::-1] if v<0 else Q;O['등딱지']=out(join([(P,Q.tolist(),np.repeat(w[None],len(P),0),k)]),B)
    X=np.array([c+x*np.sin(t)*RX*1.03+y*np.cos(t)*RY*1.03+z*.001 for t in np.linspace(0,2*np.pi,97)[:-1]]);R=[]
    for i in range(96):t=un(X[(i+1)%96]-X[i-1]);o=un(np.cross(t,z));a=np.arange(14)/14*2*np.pi;R.append(X[i]+np.outer(np.cos(a)*.0165,o)+np.outer(np.sin(a)*.0125,z))
    P=np.vstack(R);Q=[[i*14+j,((i+1)%96)*14+j,((i+1)%96)*14+(j+1)%14,i*14+(j+1)%14] for i in range(96) for j in range(14)];f=Q[0];
    if np.cross(P[f[2]]-P[f[0]],P[f[3]]-P[f[1]])@(P[f[0]]-X[0])<0:Q=[g[::-1] for g in Q]
    O['등단']=out(join([(P,Q,np.repeat(w[None],len(P),0),[1.]*len(P))]),B)
    z0=back(B,.3000)[0][2];X,r=tail(B,[(0,.2960,z0+.016),(0,.2860,z0-.0200),(0,.2700,z0-.0480),(0,.2640,z0-.0620)],[.0340,.0300,.0180,.0040]);Rr=tube_(X,r,.85);O['꼬리']=out(join([solid(B,Rr,[1]*len(Rr),HIP)]),B);return O
def lion():
    """사자: 크림색 배, 갈기 색 털 소매단, 끝에 술이 달린 꼬리"""
    from santa import hemfur
    from skirt import lump
    T,TA,B,O=base();O['배']=out(join([belly(B,.2820,.5660,.1900,.46,.44)]),B);O['단추']=out(knobs(B,(.5200,.4560,.3920)),B);O['털단']=out(join(hemfur(T,TA,U(O['소매단']['p'],'<i2').reshape(-1,3)/16384.,.0165,1.30)),T)
    z0=back(B,.3200)[0][2];X,r=tail(B,[(0,.3160,z0+.010),(0,.3080,z0-.0300),(0,.2700,z0-.0900),(0,.2560,z0-.1400),(0,.2950,z0-.1750),(0,.3350,z0-.1780)],[.0190,.0165,.0150,.0145,.0140,.0120]);Rr=tube_(X,r);O['꼬리']=out(join([solid(B,Rr,[1]*len(Rr),HIP)]),B)
    e=X[-1];d=un(np.array([0,1.,-.12]));y=un(np.cross(d,[1.,0,0]));R=[];K=[];m=40
    for t in np.linspace(.01,.995,22):
        h=.0400*(t**.55)*(1-t**2.4)**.62*1.5+.0008;a=np.arange(m)/m*2*np.pi;p=e+d*(.1050*t-.0140);g=np.outer(np.cos(a),[1.,0,0])+np.outer(np.sin(a),y);l=.5+.5*np.cos(a*7+t*2.4);f=1-.20*(1-l)*sm(.1,.5,t);R.append(p+g*(h*f)[:,None]);K.append(.84+.16*l)
    P,Q,k,_=loft(R,np.array(K));P,Q=np.array(P),np.array(Q);a=P[Q]-P.mean(0);v=(np.cross(a[:,0],a[:,1])*a[:,2]).sum()+(np.cross(a[:,0],a[:,2])*a[:,3]).sum();Q=Q[:,::-1] if v<0 else Q;O['꼬리술']=out(join([(P,Q.tolist(),np.repeat(HIP[None],len(P),0),k)]),B);return O
def pajama(kind='오버긴'):
    """파자마: 단추를 끝까지 잠그지 않는 오픈 깃(캠프 칼라) — 목 뒤에서 눕는 깃 한 장과 앞으로 젖혀진 라펠이 노치에서 만난다. 배색 바이핑, 단추 셋"""
    T=exact(mk('오버긴'));TB,TA=armsplit(T);O={};VB=.5080;V=lambda y:max(.0008,.0420*max(0,(y-VB)/(.598-VB))**.95);G=[];N=[]
    for y in np.linspace(.5840,VB-.002,14):r=[T.at(x*(V(y)+.0060+.0100*sm(.580,.600,y)),y) for x in np.linspace(-1,1,11)];G.append([q for q,_ in r]);N.append([n for _,n in r])
    R4=T.P[T.f[T.NR[4]]];cn_=(0,.105);ne=lambda a:S['interp_ring'](R4,cn_,(a+np.pi)%(2*np.pi)-np.pi,0);us=np.linspace(-1,1,11);top=np.array([ne(u*.70) for u in us]);bot=np.array(G[0]);UG=[];UN=[]
    for k in np.linspace(1,1/8,8):   # 목둘레까지 이어진 흰 티
        r=[];
        for b,t in zip(bot,top):q=b*(1-k)+t*k;d=un(np.array([q[0],0,q[2]-.105]));r.append((q+d*.0046*sm(0,.25,k),un(d+[0,.45*k,0])))
        UG.append([q for q,_ in r]);UN.append([n for _,n in r])
    G,N=np.array(UG+G),np.array(UN+N);IN=[sheet(G,N,[T.wt(x) for x in G.reshape(-1,3)],.0014)]
    # 흰 티의 목둘레와, 라펠과 같은 천·같은 바이핑의 윗깃: 목 가장자리에서 눕는 납작한 한 장
    a=np.linspace(-1.5,1.5,60);X=np.array([ne(t)+np.array([np.sin(t),0,np.cos(t)])*.0006+[0,.0012,0] for t in a]);P,Q,_,K=solid(T,ends(pipe(X,.0052,10),X,.0052),[1]*62);IN.append((P,Q,[T.wt(x) for x in P],K));O['속']=out(join(IN),T)
    TE=.60;th=np.r_[np.linspace(TE,.95,9),np.linspace(1.05,np.pi,26)];th=np.r_[th,2*np.pi-th[-2::-1]];vs=np.r_[0,.10,.22,np.linspace(.36,.94,6),1.];G=[];N=[]
    for t in th:
        s_=min(t,2*np.pi-t);d=np.array([np.sin(t),0,np.cos(t)]);f=sm(1.25,TE,s_);w=.0330+.0150*f;d=un(d+np.array([np.sign(np.sin(t))*.42*f,0,0]));x0=ne(t);x0=x0+[0,.0050+.0035*sm(1.2,2.4,s_),0]-np.array([np.sin(t),0,np.cos(t)])*.0006
        pts=[(x0,un(np.array([0,1.,0])+d*.3))];x,n=T.near(x0+d*.004);L_=0;PT=[x];NT=[n]
        for _ in range(60):
            g=un(d-n*(d@n)+[0,-.10,0]);y,n=T.near(x+g*.0012);L_+=np.linalg.norm(y-x);x=y;PT.append(x);NT.append(n)
            if L_>w:break
        PT=np.array(PT);NT=np.array(NT);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(PT,axis=0),axis=1))]
        g_=[];n_=[]
        for v in vs:
            q=np.array([np.interp(v*w,l,PT[:,k]) for k in range(3)]);m=un(np.array([np.interp(v*w,l,NT[:,k]) for k in range(3)]));k=sm(.30,0,v);h=.0062*(1-k)*(1-.35*v)+.0006;q=q+m*h;q=q*(1-k)+x0*k if v<.30 else q;g_.append(q);n_.append(un(m*(1-k)+pts[0][1]*k))
        G.append(g_);N.append(n_)
    G,N=np.array(G),np.array(N)
    for _ in range(2):G[1:-1]=(G[:-2]+2*G[1:-1]+G[2:])/4;N[1:-1]=(N[:-2]+2*N[1:-1]+N[2:])/4
    N=un(N);O['목깃']=out(join([sheet(G,N,[T.wt(x) for x in G.reshape(-1,3)],.0044)]),T)
    H=G+N*.0038;X=np.vstack([H[0,2:-2],H[1:-1,-2],H[-1,2:-2][::-1]]);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];v=np.linspace(0,l[-1],130);CE=np.stack([np.interp(v,l,X[:,c]) for c in range(3)],1)
    for _ in range(2):CE[1:-1]=(CE[:-2]+2*CE[1:-1]+CE[2:])/4
    yo,xo=[VB-.002,.5200,.5360,.5500,.5600,.5680,.5750,.5840,.5990],[.0040,.0300,.0540,.0700,.0770,.0790,.0740,.0600,.0520];L=[];E=[]
    R=ends(pipe(CE,.0024,8),CE,.0024);P,Q,_,K=solid(T,R,[1]*len(R));E.append((P,Q,[T.wt(x) for x in P],K))
    for s,of in((-1,.0004),(1,.0014)):
        G=[];N=[];ed=[]
        for y in np.r_[np.linspace(.5990,.5780,7),.5740,.5710,.5680,.5650,.5610,.5570,.5520,.5470,np.linspace(.5410,VB-.002,9)]:
            a,b=V(y),max(V(y)+.0030,float(PI(yo,xo)(y)));r=[TB.at(s*(a+(b-a)*k),y) for k in(0,.04,.2,.4,.6,.8,.96,1)];G.append([q for q,_ in r]);N.append([n for _,n in r])
        G,N=np.array(G),np.array(N)
        for _ in range(3):N[1:-1]=(N[:-2]+2*N[1:-1]+N[2:])/4
        N=un(N);of=of-.0050*sm(.584,.594,G[...,1:2]);L.append(sheet(G+N*of,N,[TB.wt(x) for x in G.reshape(-1,3)],.0048))
        X=(G+N*(of+.0042))[:,6];k=X[:,1]<.5800;X=X[k];n_=N[:,6][k];l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];v=np.linspace(0,l[-1],46);Y=np.stack([np.interp(v,l,X[:,c]) for c in range(3)],1)
        for _ in range(3):Y[1:-1]=(Y[:-2]+2*Y[1:-1]+Y[2:])/4
        R=ends(pipe(Y,.0024,8),Y,.0024);P,Q,_,K=solid(TB,R,[1]*len(R));E.append((P,Q,[TB.wt(x) for x in P],K))
    O['깃']=out(join(L),T)
    ys=np.linspace(VB-.001,.3160,40);E.append(ribbon(TB,[TB.at(.0150*sm(VB,VB-.016,y)+.0006,y)[0] for y in ys],.0018,.0006,.0022))
    O['주머니']=out(join([patch(T,.0720,.4870,.0600,.0700,rd=.16,th=.0036,nu=19,nv=19)]),T);E.append(ribbon(TB,[T.at(x,.5110)[0]+T.at(x,.5110)[1]*.0030 for x in np.linspace(.0437,.1003,18)],.0020,.0036,.0022))
    if kind=='오버긴':E+=sleeve(TA,.1600,.1632,.0034)
    O['줄']=out(join(E),T);O['단추']=out(join(studs(TB,[(0.,y) for y in(.4860,.4320,.3780)],r=.0078,of=.0030)),T);return O
if __name__=='__main__':
    R={'딸기잠옷':berry,'사자잠옷':lion,'거북잠옷':turtle,'공룡잠옷':dino,'꿀벌잠옷':bee,'펭귄잠옷':penguin,'파자마':pajama};N_=os.environ.get('ONLY','').split(',') if os.environ.get('ONLY') else list(R);W={k:R[k]() for k in N_}
    J=json.load(open(GJ));J['one'].update(W);J['n2']['long']=LONG or J['n2'].get('long');RF.clear();RF['오버긴']=[(k,n) for k in W for n in('소매단','소매줄') if n in W[k]];refit(J);json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print({k:{a:len(U(b['i'],'<u2'))//6 for a,b in v.items()} for k,v in W.items()})
