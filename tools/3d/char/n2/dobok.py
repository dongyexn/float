"""태권도복과 트레이닝복(2027-01-01, 펫과 커플). 허리띠는 char.js beltOf가 몸판에서 떠내고 여기서는 매듭과 늘어진 두 가닥만 짓는다.
   결과: n1game.json one['태권도복'], one['트레이닝복']. 실행: python3 dobok.py (jacket.py 뒤)"""
import sys;sys.argv=sys.argv[:1]
from onep import *
from hanbok import collar,stripe,outs,table,flat,RT
from santa import even,relax
LOGO=(.0880,.5240)   # 가슴 로고 자리: 사용자가 사진으로 정해 준 기준(왼가슴 위쪽·바깥쪽, 수평). 새 옷은 모두 이 자리
def dobok():
    T=exact(mk('오버긴'));TB,TA=armsplit(T);O={};wt=lambda G:[T.wt(x) for x in G.reshape(-1,3)]
    yh=float(TB.P[(np.abs(TB.P[:,0]+.060)<.02)&(TB.P[:,2]>ZC)][:,1].min());G,N,lf=collar(T,.0270,(.0120,.4780),(-.0250,.4330),[(-.0450,.3920),(-.0630,.3420),(-.0760,yh+.0075)]);O['깃']=out(join([sheet(G,N,wt(G),.0032)]),T)
    # 깃 안의 흰 속옷: 트인 V를 채운다
    g=[];nn=[]
    for y in np.linspace(.6075,.4780,24):h=max(.003,.050*(y-.474)/.130);q=[T.at(h*k,min(y,.6035)) for k in np.linspace(-1,1,13)];g.append([x+[0,max(0,y-.6035),0] for x,_ in q]);nn.append([x for _,x in q])
    g,nn=np.array(g),np.array(nn);O['속']=out(join([sheet(g+nn*.0008,nn,wt(g),.0012)]),T)
    # 띠 매듭: 가로로 감긴 도톰한 매듭 하나와 팔자로 벌어지는 두 가닥
    yb=.4020;q0,n0=TB.at(0,yb);L=[];W0=TB.wt(q0);e=np.array([0,1.,0])
    for j,(dx,ln,of) in enumerate(((-.0190,.0900,.0070),(.0300,.1040,.0090))):
        g=[];nn=[]
        for v in np.r_[0,.02,np.linspace(.08,.95,16),.985,1]:
            cx=dx*(.16+.84*v**.9);cy=yb-.003-ln*v;hw=.0125*(.72+.28*sm(0,.25,v));r_=[];b_=[]
            for u in(-1,-.94,-.5,0,.5,.94,1):q,b=TB.at(cx+u*hw,cy+u*hw*dx/ln*.5);r_.append(q+b*(of+.0050*np.exp(-(v/.12)**2)));b_.append(b)
            g.append(r_);nn.append(b_)
        g,nn=np.array(g),np.array(nn)
        for _ in range(4):nn[1:-1]=nn[1:-1]/2+(nn[:-2]+nn[2:])/4
        nn=un(nn);w=np.array([TB.wt(p) for p in g.reshape(-1,3)]);L.append(sheet(g,nn,list(w*.5+W0*.5),.0034))
    a=np.arange(28)/28*2*np.pi;c,s_=np.cos(a),np.sin(a);r=(np.abs(c)**3.2+np.abs(s_)**3.2)**(-1/3.2);L.append(solid(T,[q0+n0*h+np.stack([c*r*.0175*k,s_*r*.0150*k,0*a],1) for h,k in((.0030,.86),(.0080,1.),(.0125,1.),(.0158,.86),(.0172,.55))],[.72,1,1,1,1],W0))
    O['매듭']=out(join(L),T)
    G_=[];   # 매듭을 비스듬히 넘어가는 접힌 금
    X=np.array([q0+n0*.0166+np.array([x,x*.55,0]) for x in np.linspace(-.0120,.0120,9)]);O['매듭금']=out(join([solid(T,ends(pipe(X,.0009,6),X,.0009),[1]*len(ends(pipe(X,.0009,6),X,.0009)),W0)]),T)
    O['표지']=out(join([emblem(T,*LOGO,1.55,of=.0012,rot=-.09)]),T);return O
def armline(T,du,hw,t0,t1,of,th=.0016,n=30):
    """소매 바깥선을 따라 내려가는 줄: 소매 겉면 반지름표(table)에서 바로 뽑는다"""
    from body import AX
    ts,u,R=RT['r'];TA=RT['a'];L=[];m=len(u)
    for s in(1,-1):
        G=[];N=[];W=[]
        for t in np.linspace(t0,t1,n):
            c=AX.at(t);r=flat(AX,t,AX.ring(np.full(m,t),u,np.full(m,.02))-c);ax=un(AX.at(t+.004)-AX.at(t-.004));up=np.array([0,1.,0]);up=un(up-ax*(up@ax));b=un(np.cross(ax,up));rr=np.array([np.interp(t,ts,R[:,k]) for k in range(m)]);g=[];nn=[]
            for k in(-1,-.9,0,.9,1):
                h=(du+hw*k)/rr.mean();d=up*np.cos(h)+b*np.sin(h);w=np.maximum(0,(r@d))**24;rad=(rr*w).sum()/w.sum();g.append((c+d*(rad+of))*[s,1,1]);nn.append(d*[s,1,1])
            G.append(g);N.append(nn);W.append(np.mean([TA.wt(x) for x in(c+r*rr[:,None])[r[:,1]>.25]*[s,1,1]],0))
        W=np.array(W)
        for _ in range(3):W[1:-1]=W[1:-1]/2+(W[:-2]+W[2:])/4
        G,N=np.array(G),np.array(N);L.append(sheet(G,N,[w for w in W for _ in range(5)],th))
    return L
def shoulder(T,dz,hw=.0036):
    """목 옆에서 어깨를 넘어 소매단까지 한 줄로 내려오는 줄"""
    from body import AX
    L=[]
    for s in(1,-1):
        X=[]
        for t in np.linspace(.0,.1600,26):
            c=AX.at(t);ax=un(AX.at(t+.004)-AX.at(t-.004));up=np.array([0,1.,0]);up=un(up-ax*(up@ax));X.append((c+up*.060)*[s,1,1])
        a=X[0];nk=np.array([s*.0560,.640,ZC]);X=[nk+(a-nk)*k for k in np.linspace(0,1,9)[:-1]]+X
        X=relax(even(np.array(X),70),6);Y=np.array([T.near(x)[0] for x in X]);Y[:,2]=Y[:,2]*.3+ZC*.7+dz
        Y=np.array([T.near(y+[0,.004,0])[0] for y in Y]);Y=relax(even(Y,64),4);L.append(ribbon(T,Y,hw,.0006,.0016))
    return L
def neckband(T):
    """세운 깃: 몸판의 목 시보리를 덮고 그 위로 선다"""
    P,Q,W,K=stand(T,.0300);P=np.array(P);c=np.array([0,0,.105]);o=un((P-c)*[1,0,1]);return P+o*.0080-[0,.0075,0],Q,W,K
def track():
    T=exact(mk('오버긴'));TB,TA=armsplit(T);O={}
    from hanbok import GA
    stripe(T,.0565,.1620,.0016,n=25);GA.clear();O['소매단']=outs(stripe(T,.1600,.1755,.0032,n=8,close=1),T)
    GA.append((np.array(T.P),np.array([float(T.ga(x)) for x in T.P])));L=shoulder(T,-.0085)+shoulder(T,.0085);O['소매줄']=outs(L,T)
    O['깃']=out(join([neckband(T)]),T);O['밑단']=out(join([belt(TB,.0030,.0210,.0034,hem=1)]),T)
    yt=.6000;O['지퍼천']=out(join([ribbon(TB,[TB.at(0,y)[0] for y in np.linspace(yt,.2920,44)],.0062,.0006,.0016)]),T)
    X=np.array([TB.at(0,y)[0]+TB.at(0,y)[1]*.0030 for y in np.linspace(yt-.002,.2975,60)]);X=relax(X,3);R=ends(pipe(X,.0021,8),X,.0021);P_,Q_,_,K_=solid(TB,R,[1]*len(R));Z=[(P_,Q_,[TB.wt(x) for x in P_],K_)]
    # 깃 앞의 지퍼와 손잡이
    top=T.P[T.f[T.neck]];f=top[np.argmax(top[:,2])];c=np.array([0,f[1],f[2]+.0104]);X=np.array([c+[0,y,-.001*(y>.018)] for y in np.linspace(-.006,.0220,8)]);w=T.wt(c);Z.append(solid(T,ends(pipe(X,.0021,8),X,.0021),[1]*len(ends(pipe(X,.0021,8),X,.0021)),w))
    y=.5560;q,n=TB.at(0,y);X=np.array([q+n*.0052+[0,.004,0],q+n*.0062+[0,-.006,0],q+n*.0058+[0,-.018,0]]);Z.append(solid(TB,ends(pipe(X,[.0026,.0036,.0030],10),X,.0024),[1]*5,TB.wt(q)));O['지퍼']=out(join(Z),T)
    W_=[]
    for s in(1,-1):
        X=np.array([TB.at(s*(.0800+.0110*k),.3720-.0210*k)[0] for k in np.linspace(-1,1,9)]);n=np.array([TB.at(*x[:2])[1] for x in X]);X=X+n*.0006;R=ends(pipe(X,.0034,10),X,.0034);P_,Q_,_,K_=solid(TB,R,[1]*len(R));W_.append((P_,Q_,[TB.wt(x) for x in P_],K_))
    O['주머니']=out(join(W_),T);O['표지']=out(join([emblem(T,*LOGO,1.55,of=.0012,rot=-.09)]),T);return O
if __name__=='__main__':
    O={'태권도복':dobok(),'트레이닝복':track()};J=json.load(open(GJ));J['one'].update(O);json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print({k:{a:len(U(b['p'],'<i2'))//3 for a,b in v.items()} for k,v in O.items()})
