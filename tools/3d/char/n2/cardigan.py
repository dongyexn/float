"""가디건·후리스에 얹는 조각(2027-01-02). 몸판: 가디건 = jacket.py 가디건, 후리스 = 숏패딩의 민무늬(p2)에 보송한 재질(char.js pdMat oX).
   가디건: 왼쪽 밑단에서 V를 타고 뒷목을 돌아 오른쪽까지 이음새 없는 앞단 한 줄, 단추 다섯, 낮은 주머니 둘. 후리스: 왼가슴의 덧댄 주머니와 덮개, 지퍼 손잡이 끈.
   순서: jacket.py 가디건 → cardigan.py"""
import sys;sys.argv=sys.argv[:1]
from rain import *
from onep import *
from santa import relax,even
def body(k,p2=0):
    q=dict(J['outer'][k])
    if p2:q['p']=q['p2'];q['n']=q['n2']
    J['outer']['_']=q;r=skin('_');del J['outer']['_'];return r
VB=.454
VX=lambda y:.0860*np.clip((y-VB)/.154,0,2)**1.22# V의 가운데 줄: 단추 줄에서 곧게 올라와 목까지 벌어지기만 한다. 중간에 꺾이지 않는다(2027-01-02 사용자)
def nsm(X,V,k=120):
    """뒷목 구간(y>.600, 뒤쪽)만 세게 고른다. 앞쪽과는 서서히 잇는다"""
    W=np.array(V,float)
    for _ in range(k):W[1:-1]=(W[:-2]+2*W[1:-1]+W[2:])/4
    a=sm(.105,.085,X[:,2]);return V+(W-V)*(a[:,None] if W.ndim>1 else a)
def band(T,X,w,lift,th):
    """앞단줄: 바깥쪽 반은 옷 겉면을 따르고, 안쪽 반은 트인 데라 가운데의 접평면으로 반듯하게 뻗는다(겉면에서 찾으면 가장자리에 달라붙어 들쭉날쭉해진다)"""
    up=X[:,1]>.585;D=un((X-[0,0,.105])*[1,0,1]);t=un(np.gradient(X,axis=0));N=np.array([T.near(x+d*(.011 if u else 0)+[0,.004*u,0])[1] for x,d,u in zip(X,D,up)])# 목둘레는 트인 가장자리라 어깨 쪽으로 들어간 자리에서 방향을 잰다
    f0=(X[:,1]<VB+.012)&~up# 단추 줄: 가운데는 좌우 몸판이 만나는 틈이라 옆벽을 짚는다. 양옆에서 재어 평균한다
    for i in np.where(f0)[0]:n=un(T.at(.012,X[i,1])[1]+T.at(-.012,X[i,1])[1]);N[i]=un(n*[0,1,1])
    N=np.where(up[:,None],un(N+D*.5+[0,.5,0]),N)
    for _ in range(24):N[1:-1]=(N[:-2]+2*N[1:-1]+N[2:])/4
    N=un(nsm(X,N));t=un(np.gradient(X,axis=0));b=un(np.cross(t,N));G=[];F0=(X[:,1]<VB)
    for k in(-1,-.93,-.5,0,.5,.93,1):
        r=X+b*(w*k)[:,None];q=np.array([T.near(x+n*.004)[0] for x,n in zip(r,N)]);h=((q-r)*N).sum(1);h=h if k>=0 else np.where(X[:,1]<VB-.004,h,np.maximum(h,0));h=np.clip(h,-.006,.0075)
        for _ in range(14):h[1:-1]=(h[:-2]+2*h[1:-1]+h[2:])/4
        h=nsm(X,h);G.append(r+N*(h+lift)[:,None])
    G=np.array(G);return sheet(G,np.array([N]*7),[T.wt(x) for x in G.reshape(-1,3)],th)
def cardigan():
    T,TB,TA=body('가디건');O={};hw=.0126
    # 앞단 가운데 줄: 밑단 → V → 뒷목 → V
    # 목둘레(각도 → 자리). 앞을 넓게 트면 목 고리를 못 찾으므로 좁게 튼 몸판에서 재어 적어 둔다
    c=np.array([0,.105]);a=np.array([.98,1.2,1.41,1.63,1.85,2.08,2.31,2.54,2.79,3.05]);L=np.array([[.0768,.6110,.1562],[.0872,.6194,.1387],[.0908,.6286,.1197],[.0931,.6324,.0994],[.0914,.6315,.0790],[.0832,.6282,.0590],[.0682,.6253,.0433],[.0494,.6232,.0326],[.0286,.6218,.0268],[.0073,.6224,.0270]]);a=np.r_[a,2*np.pi-a[::-1]];L=np.r_[L,L[::-1]*[-1,1,1]]
    fr=lambda s,y:T.at(s*max(VX(y),.0080),y)[0]*[0,1,1]+[s*VX(y),0,0]
    F=[np.r_[0,(T.at(.008,y)[0]+T.at(-.008,y)[0])[1:]/2] for y in np.linspace(.3262,VB,40)];S1=[fr(1,y) for y in np.linspace(VB+.004,.604,48)]
    ph=np.linspace(1.22,2*np.pi-1.22,80);N_=np.stack([np.interp(ph,a,L[:,k]) for k in range(3)],1);B_=np.stack([np.cos(k*ph) for k in range(4)],1);S_=np.stack([np.sin(k*ph) for k in(1,2,3)],1);N_=np.stack([M@np.linalg.lstsq(M,N_[:,k],rcond=None)[0] for k,M in((0,S_),(1,B_),(2,B_))],1);d=un((N_-[0,0,c[1]])*[1,0,1]);N_=N_+d*.0075-[0,.0052,0]
    S2=[fr(-1,y) for y in np.linspace(.604,VB+.004,48)]+F[::-1][2:9]# 끝은 앞단 밑으로 들어가 숨는다
    X=relax(even(np.array(F+S1+list(N_)+S2),230),16)
    Y=np.array([T.near(x)[0] for x in X]);X=relax(Y,14);X=nsm(X,X,60);z_=np.array([(T.at(.010,y)[0]+T.at(-.010,y)[0])[2]/2 if y<VB+.004 else z for _,y,z in X]);X[:,2]=np.where(X[:,1]<VB+.004,z_,X[:,2]);X=relax(X,4);u=np.arange(len(X))/(len(X)-1);O['앞단줄']=out(join([band(T,X,hw*(1-.25*sm(.93,.965,u)),.0010+.0014*sm(VB+.02,VB-.01,X[:,1])*(u<.5)-.0020*sm(.90,.97,u),.0036)]),T)
    S_=[]
    for y in(.4430,.4165,.3900,.3635,.3370):
        (p,n),(q,m)=TB.at(.008,y),TB.at(-.008,y);n=un(n+m);n[0]=0;q=(p+q)/2;q[0]=0;m_=u<.4;q=np.array([0,y,np.interp(y,X[m_][:,1],X[m_][:,2])])+n*.0012;S_.append(solid(T,disc(q+n*.0058,un(n),[(.0066,-.0024),(.0070,.0002),(.0062,.0015),(.0040,.0016),(.0016,.0010)],18),[.7,1,1,.92,.85],TB.wt(p)))
    O['동단추']=out(join(S_),T)
    O['낮은주머니']=out(join([patch(TB,s*.0890,.3990,.0780,.0660,th=.0032,rd=.18,band=.0135) for s in(1,-1)]),T);return O
def fleece():
    T,TB,TA=body('숏패딩',1);O={}
    O['가슴주머니']=out(join([patch(TB,.0780,.4960,.0560,.0520,th=.0036,rd=.16)]),T);O['가슴덮개']=out(join([patch(TB,.0780,.5170,.0600,.0200,th=.0062,rd=.20)]),T)
    q,n=TB.at(.0780,.5110);O['똑딱']=out(join([solid(T,disc(q+un(n)*.0074,un(n),[(.0046,-.002),(.0050,.0006),(.0040,.0022),(.0018,.0026)],14),[.7,1,1,1],TB.wt(q))]),T);return O
if __name__=='__main__':
    A,B=cardigan(),fleece();J=json.load(open(GJ));J['one']['가디건']=A;J['one']['후리스']=B;json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print({k:len(U(b['i'],'<u2'))//6 for k,b in {**A,**B}.items()})
