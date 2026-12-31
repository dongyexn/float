"""공기통(소방, 2026-12-31): 등에 메는 액세서리. 어깨끈·허리끈은 윗옷·겉옷마다 그 겉면을 따라 짓고(천과 같은 무게), 등판·통·밸브는 등 한 점의 무게로 통째로 움직인다.
   결과: n1game.json의 tie['공기통|겉옷/조각']. 조각: 통 · 띠(통의 반사띠) · 끈 · 쇠. 실행: python3 tank.py (jacket.py·onep.py 뒤). 모두 사각형"""
import sys;_a=sys.argv;sys.argv=['onep.py','없음']
from onep import *
sys.argv=_a
def outerT(o):
    q=J['outer'][o];p=U(q['p'],'<i2').reshape(-1,3)/16384.;ja=U(q['ja'],'<i2').reshape(-1,4)/16384.;jb=U(q['jb'],'<i2').reshape(-1,4)/16384.;I=U(q['i'],'<u2').reshape(-1,3);I=I[jb[I][:,:,3].max(1)<.3]
    # 몸통만: 바깥을 보고 소매가 아닌 면
    from body import AX
    m=np.abs(p[I].mean(1));t,r=AX.q(m);I=I[~((t>.060)&(r<.060)&(m[:,1]<.60))];u,v=np.unique(I,return_inverse=True);g=lambda k,T_,w,s:U(q[k],T_).reshape(-1,w)[u]/s;S_=Tee(dict(p=p[u].ravel(),n=g('n','i1',3,127.).ravel(),i=v.reshape(-1),j=g('j','u1',4,1).astype(int).ravel(),w=g('w','<u2',4,65535.).ravel()));S_.g=g('g','u1',1,255.).ravel();return exact(S_)
def fillnan(G):
    G=G.copy();k=np.isnan(G[:,0]);x=np.arange(len(G))
    if k.any():
        for c in range(3):G[k,c]=np.interp(x[k],x[~k],G[~k,c])
    return G
def tank(o):
    T=outerT(o) if o else armsplit(exact(mk('오버긴')))[0];O={k:[] for k in('통','띠','끈','쇠')};ZC_=ZC
    # 어깨끈: x가 일정한 세로 단면을 등 아래에서 어깨를 넘어 가슴 아래까지
    def xs(f):return .0720-.0170*sm(.55,1.,np.abs(f)) if 0 else .0720
    from body import sm as sm_
    F=np.linspace(-1,1,71);oy=.500;GS=[]
    for s in(1,-1):
        R=[]
        for dx in(-.0110,-.0104,-.0055,0,.0055,.0104,.0110):
            # 각도: 뒤 아래(-) → 위(0) → 앞 아래(+)
            a=np.where(F<0,F*2.05,F*2.47);x=s*(.0740+dx-.012*np.clip(-F,0,1));d=np.stack([0*a,np.cos(a),np.sin(a)],1);O0=np.stack([x,0*a+oy,0*a+ZC_],1);R.append(fillnan(cast(T,O0,d)))
        G=np.array(R)
        for _ in range(3):G[:,1:-1]=(G[:,:-2]+2*G[:,1:-1]+G[:,2:])/4
        N=np.array([[T.near(v)[1] for v in r] for r in G]);
        for _ in range(4):N[:,1:-1]=(N[:,:-2]+2*N[:,1:-1]+N[:,2:])/4
        N=un(N);O['끈'].append(sheet(G,N,[T.wt(v) for v in G.reshape(-1,3)],.0062));GS.append((G,N))
        # 조절 쇠
        k=58;c=G[3,k];n=N[3,k];tx=np.array([1.,0,0]);ty=un(np.cross(n,tx));t=np.arange(24)/24*2*np.pi;r=(np.abs(np.cos(t))**4+np.abs(np.sin(t))**4)**-.25;O['쇠'].append(solid(T,[c+n*h+np.outer(np.cos(t)*r*.0135*q,tx)+np.outer(np.sin(t)*r*.0085*q,ty) for q,h in((.95,.004),(1.,.0060),(1.,.0088),(.85,.0098),(.45,.0096))],[.7,.9,1,1,.85],T.wt(c)))
    # 허리끈
    y=.3720;m=128;a=np.arange(m)/m*2*np.pi;d=np.stack([np.sin(a),0*a,np.cos(a)],1);G=[]
    for yy in(y-.0085,y-.0079,y,y+.0079,y+.0085):
        r=cast(T,np.tile([0,yy,ZC_],(m,1)),d);G.append(np.roll(fillnan(np.roll(r,m//2,0)),-m//2,0))
    G=np.array(G);N=np.tile(d[None],(5,1,1));O['끈'].append(sheet(G,N,[T.wt(v) for v in G.reshape(-1,3)],.0050+.0022*np.clip((np.abs(np.sin(a))-.75)/.2,0,1)[None],1))
    c=G[2,0];r=(np.abs(np.cos(t))**4+np.abs(np.sin(t))**4)**-.25;O['쇠'].append(solid(T,[c+np.array([np.cos(t)*r*.0170*q,np.sin(t)*r*.0125*q,0*t+h]).T for q,h in((.95,.003),(1.,.0066),(1.,.0090),(.80,.0100),(.4,.0098))],[.7,.9,1,1,.85],T.wt(c)))
    # 등판과 통: 등 한 점의 무게
    zb=min(np.nanmin(cast(T,[[x_,y_,ZC_]],[[0,0,-1.]])[0,2]) for x_ in(-.03,0,.03) for y_ in(.40,.44,.48,.52));w0=T.wt(cast(T,[[0,.480,ZC_]],[[0,0,-1.]])[0]);w0=w0*.75+T.wt(cast(T,[[0,.420,ZC_]],[[0,0,-1.]])[0])*.25
    rr=lambda e:(np.abs(np.cos(t))**e+np.abs(np.sin(t))**e)**(-1/e);P=lambda cx,cy,cz,hw,hh,e,L:[np.array([cx+np.cos(t)*rr(e)*hw*q,cy+np.sin(t)*rr(e)*hh*q,0*t+cz-h]).T for q,h in L]
    O['끈'].append(solid(T,P(0,.4600,zb,.0560,.1000,3.2,((.94,-.006),(1.,-.002),(1.,.0080),(.94,.0115),(.5,.0120))),[.6,.8,1,1,1],w0))
    R=.0400;z=zb-.0105-R;u=np.arange(28)/28*2*np.pi;pr=[(.30,.3640),(.62,.3655),(.86,.3710),(.97,.3800),(1.,.3920),(1.,.5180),(.98,.5330),(.90,.5470),(.74,.5580),(.50,.5650),(.34,.5680)];ring_=lambda q,y_,k=1.:np.stack([np.cos(u)*R*q*k,0*u+y_,z+np.sin(u)*R*q*k],1);O['통'].append(solid(T,[ring_(q,y_) for q,y_ in pr],[.8,.85,.95]+[1]*8,w0))
    for y0,y1 in((.4120,.4260),(.4980,.5080)):O['띠'].append(solid(T,[ring_(1,y_,k) for y_,k in((y0,.97),(y0+.0004,1.05),(y1-.0004,1.05),(y1,.97))],[.8,1,1,.8],w0))
    # 통을 잡는 띠, 밸브(아래)
    for y0 in(.4460,.4780):O['쇠'].append(solid(T,[ring_(1,y_,k) for y_,k in((y0,.97),(y0+.0005,1.07),(y0+.0115,1.07),(y0+.0120,.97))],[.7,1,1,.7],w0))
    O['쇠'].append(solid(T,[ring_(q,y_) for q,y_ in((.20,.3660),(.34,.3640),(.34,.3540),(.42,.3520),(.42,.3420),(.30,.3390),(.15,.3385))],[.7,.9,.9,1,1,.9,.8],w0))
    X=np.array([[R*.36,.3470,z],[R*.95,.3470,z],[R*1.15,.3470,z],[R*1.42,.3470,z]]);O['끈'].append(solid(T,ends(pipe(X,[.0052,.0052,.0115,.0110],12),X,.005),[.8,.9,1,1,1,.9],w0))
    # 호스: 밸브에서 왼쪽 옆을 올라와 어깨끈을 따라 가슴의 압력계로
    G,N=GS[0];K=np.arange(26,54);S1=G[5,K]+N[5,K]*.0120;X=np.vstack([[[-R*.30+R*.0,.3470,z-.004],[.030,.352,z-.012],[.052,.385,z+.002],[.058,.440,z+.012],[.062,.500,zb-.018]],S1[::3]]);from scipy.interpolate import CubicSpline as CS
    s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];v=np.linspace(0,s_[-1],70);Y=np.stack([np.interp(v,s_,X[:,c_]) for c_ in range(3)],1)
    for _ in range(10):Y[1:-1]=(Y[:-2]+2*Y[1:-1]+Y[2:])/4
    H_=ends(pipe(Y,.0052,8),Y,.005);k=sm_(.45,.62,v/v[-1]);W=np.array([w0*(1-b)+T.wt(p)*b for p,b in zip(Y,k)]);P_,Q_,_,K_=solid(T,H_,[.95]*len(H_));O['끈'].append((P_,Q_,np.repeat(np.vstack([W[:1],W,W[-1:]]),8,0),K_))
    c=Y[-1];n=N[5,53];O['쇠'].append(solid(T,disc(c+n*.002,n,[(.0135,-.004),(.0150,.0010),(.0150,.0065),(.0130,.0085),(.0118,.0078)],22),[.7,.9,1,1,.8],T.wt(c)));O['띠'].append(solid(T,disc(c+n*.002,n,[(.0116,.0060),(.0116,.0082),(.0050,.0084)],22),[.9,1,1],T.wt(c)))
    return {k:out(join(L),T) for k,L in O.items()}
if __name__=='__main__':
    J=json.load(open(GJ));V=sys.argv[1:] or ['','가운','바시티','데님','블레이저','숏패딩']
    for o in V:
        o='' if o=='없음' else o
        for k,b in tank(o).items():J['tie']['공기통'+('|'+o if o else '')+'/'+k]=b;print(o or '윗옷',k,len(U(b['i'],'<u2'))//6)
    json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'))
