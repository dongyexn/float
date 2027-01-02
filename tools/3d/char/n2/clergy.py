"""신부복·수녀복(2027-01-02): 둘 다 jacket.py 수단(목에서 발목·소매 끝까지 한 장)에 얹는 조각. 허리에서 나눈 위아래를 붙이지 않는다.
   신부: 앞단과 작은 단추 줄, 스탠드칼라와 흰 칼라, 허리띠와 늘어진 두 자락, 십자가. 수녀: 어깨를 덮는 흰 둥근 깃, 허리띠, 소매단, 십자가. 베일은 play/34-veil.js
   순서: jacket.py 수단 → clergy.py"""
import sys,os;sys.argv=sys.argv[:1]
from rain import *
from onep import *
from santa import relax,even
def bib(T,W,th=.0034,of=.0012,m=120,n=16,lift=0.):
    """둥근 깃: 목둘레에서 바깥으로 겉면을 따라 걸어 나간다(어깨는 옆으로, 가슴은 아래로 같은 길이)"""
    L=T.P[T.f[T.neck]];c=np.array([0,0,.105]);a=np.arctan2(L[:,0],L[:,2]-c[2]);o=np.argsort(a);a,L=a[o],L[o];t=np.arange(m)/m*2*np.pi-np.pi;X=np.stack([np.interp(t,np.r_[a[-1]-2*np.pi,a,a[0]+2*np.pi],np.r_[L[-1,k],L[:,k],L[0,k]]) for k in range(3)],1);X=relax(X,8,1)
    d=np.stack([np.sin(t),0*t-.35,np.cos(t)],1);X=X+d*.002+[0,lift,0];G=[X];V=un(d);N=[un(d*[1,0,1]+[0,1.2,0])]
    for i in range(n):
        Y=G[-1]+V*W/n;q=[T.near(y+n_*.002) for y,n_ in zip(Y,N[-1])];P=np.array([p for p,_ in q]);M=np.array([mm*np.sign(mm@k+1e-9) for (_,mm),k in zip(q,N[-1])]);P=relax(P,2,1);M=un(relax(M,4,1));V=P-G[-1];V=un(V-(V*M).sum(1)[:,None]*M);V=un(relax(V,3,1));G.append(P);N.append(M)
    G=np.array(G);N=np.array(N)
    for _ in range(3):G[1:-1]=(G[:-2]+2*G[1:-1]+G[2:])/4;N[1:-1]=un(N[:-2]+2*N[1:-1]+N[2:])
    k=np.linspace(0,1,len(G))[:,None,None];return sheet(G+N*(of+.0016*k),N,[T.wt(x) for x in G.reshape(-1,3)],th,1)
def mid(T,y,back=0):
    """앞뒤 가운데: 겹이 갈라진 자리라 양옆에서 받아 평균한다"""
    (a,n),(b,m)=T.at(.0080,y,back),T.at(-.0080,y,back);q=(a+b)/2;n=un(n+m);n[0]=0;q[0]=0;return q,un(n)
def cross(T,x,y,h,of,th=.0034):
    """십자가: 모서리가 둥근 두 막대를 한 덩어리로"""
    q,n=mid(T,y);n=un(n*[1,.3,1]);u=un(np.cross([0,1.,0],n));v=np.cross(n,u);w=T.wt(T.at(.008,y)[0]);L=[];a=np.arange(28)/28*2*np.pi;sq=lambda s:np.sign(s)*np.abs(s)**.42
    for hw,hh,dy,e in((h*.15,h*.5,0,0.),(h*.34,h*.15,h*.13,.0002)):L.append(solid(T,[q+n*(of+d+e)+v*dy+u*(hw*k)*sq(np.cos(a))[:,None]+v*(hh-(1-k)*hw*.6)*sq(np.sin(a))[:,None] for k,d in((.93,-.002),(1.,0),(1.,th*.6),(.86,th),(.5,th*1.1))],[.8,1,1,1,1],w))
    return L
def chain(T,y0,r,of,x0=.0600,ytop=.6230):
    """목 뒤에서 가슴의 한 점으로 모이는 줄"""
    L=[]
    for s in(1,-1):
        P=[T.at(s*x,y)[0] for x,y in zip(x0*np.cos(np.linspace(0,np.pi/2,40))**.9+.0010,ytop+(y0-ytop)*np.sin(np.linspace(0,np.pi/2,40)))];L.append(P[::1])
    X=np.array(L[0]+L[1][::-1]);X=relax(even(X,110),6);N=np.array([T.near(x)[1] for x in X]);N=un(relax(N,8));X=X+N*of;rr=pipe(X,r,8);P=np.vstack(rr);k=8;n=len(rr);Q=[[i*k+j,(i+1)*k+j,(i+1)*k+(j+1)%k,i*k+(j+1)%k] for i in range(n-1) for j in range(k)];f=Q[0]
    if np.cross(P[f[2]]-P[f[0]],P[f[3]]-P[f[1]])@(P[f[0]]-X[0])<0:Q=[g[::-1] for g in Q]
    return P,Q,[w for x in X for w in [T.wt(x)]*k],[1]*len(P)
def tail(T,x,y0,y1,w0,w1,of,th=.0030,back=0):
    """허리띠에서 늘어진 자락: 밑으로 갈수록 조금 넓다"""
    us=np.array([-1,-.94,-.5,0,.5,.94,1]);G=[];N=[]
    for v in np.linspace(0,1,34):y=y0+(y1-y0)*v;r=[mid(T,y,back) if x+(w0+(w1-w0)*v)*u==0 else T.at(x+(w0+(w1-w0)*v)*u,y,back) for u in us];G.append([p for p,_ in r]);N.append([n for _,n in r])
    G=np.array(G);N=np.array(N)
    for _ in range(8):G[1:-1]=(G[:-2]+2*G[1:-1]+G[2:])/4;N[1:-1]=(N[:-2]+2*N[1:-1]+N[2:])/4
    N=un(N);o=np.array([of(v) if callable(of) else of for v in np.linspace(0,1,34)])[:,None,None];return sheet(G+N*o,N,[T.wt(p) for p in G.reshape(-1,3)],th)
def worn():
    """게임이 입힌 몸판(체형 보정을 거친 것). 원본에 맞추면 조각이 1~2cm 뜨거나 묻힌다. 수단을 다시 지으면 이것도 다시 뜬다"""
    z=np.load(os.path.join(HR_,'cassock_worn.npz'));q=dict(J['outer']['수단']);assert len(z['p'])==len(U(q['p'],'<i2'))//3;q['p']=b64(np.round(z['p'].ravel()*16384),'<i2');q['n']=b64(np.round(z['n'].ravel()*127),'i1');J['outer']['수단입'] =q;r=skin('수단입');del J['outer']['수단입'];return r
HR_=os.path.dirname(os.path.abspath(__file__))
def make():
    TA0=skin('수단')[2];T,TB,TA=worn();A={};B={}
    A['앞섶']=out(join([strip(TB,.6060,.0930,.0092,.0022)]),T);S=[]
    for y in np.r_[np.arange(.5780,.425,-.0300),np.arange(.3700,.12,-.0300)]:
        (a,n),(b,m)=TB.at(.0070,y),TB.at(-.0070,y);n=un(n+m);q=(a+b)/2;S.append(solid(T,disc(q+n*.0030,n,[(.0042,-.0020),(.0046,.0006),(.0036,.0024),(.0016,.0030)],14),[.75,1,1,1],TB.wt(a)))
    A['잔단추']=out(join(S),T)
    P,Q,W,K=stand(T,.0225);A['칼라']=out(join([(P,Q,W,K)]),T)
    # 흰 칼라: 앞 가운데만 네모로 드러난다
    m=80;R=np.array(P).reshape(-1,m,3);c=np.array([0,0,.105]);ph=np.linspace(-.235,.235,15);G=[];N=[]
    for i in(1,2,3,4,5):r=np.hypot(R[i,:,0],R[i,:,2]-c[2]);a=np.arange(m)/m*2*np.pi-np.pi;rr=np.interp(ph,a,r);yy=np.interp(ph,a,R[i,:,1]);G.append(np.stack([np.sin(ph)*rr,yy+(.0012 if i==5 else .0030 if i==1 else 0),c[2]+np.cos(ph)*rr],1));N.append(np.stack([np.sin(ph),0*ph,np.cos(ph)],1))
    G=np.array(G);N=np.array(N);A['흰칼라']=out(join([sheet(G+N*.0006,N,[T.wt(x) for x in G.reshape(-1,3)],.0016)]),T)
    y0,y1=.3830,.4130
    for O,hw in((A,.0150),):
        g=list(belt(TB,.3980-hw,.3980+hw,th=.0034));P=np.array(g[0],float);f=P[:,2]>.15   # 앞단(단추 줄) 위로 넘어간다: 앞 가운데로 갈수록 띠 전체가 도톰하게 뜬다
        P[f]+=np.array([0,0,1.])*(.0052*sm(.0330,.0105,np.abs(P[f,0])))[:,None];g[0]=P;O['띠']=out(join([tuple(g)]),T)
    A['띠자락']=out(join([tail(TB,x,.3860,yb,.0125,.0150,o) for x,yb,o in((.0560,.2050,lambda v:.0032+.0050*np.sin(np.pi*min(1,v*1.6))),(.0420,.1800,lambda v:.0066+.0050*np.sin(np.pi*min(1,v*1.6))))]),T);q,n=TB.at(.0490,.3980);n=un(n);u=un(np.cross([0,1.,0],n));v=np.cross(n,u);a=np.arange(28)/28*2*np.pi;sq=lambda s:np.sign(s)*np.abs(s)**.6;A['띠매듭']=out(join([solid(T,[q+n*(.0036+d)+u*(.0165*k)*sq(np.cos(a))[:,None]+v*(.0165*k)*sq(np.sin(a))[:,None] for k,d in((.92,-.003),(1.,.002),(.94,.0055),(.6,.0072))],[.75,1,1,1],TB.wt(q))]),T)
    A['줄']=out(join([chain(TB,.4900,.0016,.0036)]),T);A['십자가']=out(join(cross(TB,0,.4660,.0500,.0064)),T)
    B['흰깃']=out(join([bib(T,.0980)]),T);B['목']=out(join([stand(T,.0200)]),T)
    B['스카풀라']=out(join([tail(TB,0,.5650,.1180,.0560,.0660,.0016,.0034),tail(TB,0,.5650,.1180,.0560,.0660,.0016,.0034,1)]),T);B['줄']=out(join([chain(TB,.4560,.0017,.0078)]),T);B['십자가']=out(join(cross(TB,0,.4320,.0500,.0078)),T)
    B['소매단']=out(join([*sleeve(TA0,.1600,.1835,th=.0026)]),T)
    return A,B
if __name__=='__main__':
    A,B=make();J=json.load(open(GJ));J['one']['신부복']=A;J['one']['수녀복']=B;json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print({k+a:len(U(b['i'],'<u2'))//6 for k,O in(('신',A),('수',B)) for a,b in O.items()})
