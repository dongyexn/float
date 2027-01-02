"""한벌옷(직업복, 2026-12-31~): 윗옷 몸판·치마·바지는 있는 것을 쓰고, 옷마다 다른 깃·앞단·소매단·주머니·띠 같은 조각만 여기서 짓는다. 결과: n1game.json의 one[옷][조각].
   깃·앞단·소매단은 셔츠의 함수(n1/shirt2/build.py)를 값만 바꿔 쓴다. 게임에서는 char.js ONE이 어느 조각에 어느 색을 칠할지 정한다. 실행: python3 onep.py [옷 이름…]. 모두 사각형."""
import numpy as np,json,sys,os,base64
from scipy.spatial import cKDTree
H=os.path.dirname(os.path.abspath(__file__));GJ=H+'/../n1game.json';NM=sys.argv[1:];sys.path.insert(0,H)
J=json.load(open(GJ));U=lambda s,t:np.frombuffer(base64.b64decode(s),t)
def tee(k):q=J['n2']['tops'][k];return dict(p=(U(q['p'],'<i2')/16384.).tolist(),n=(U(q['n'],'i1')/127.).tolist(),j=U(q['j'],'u1').tolist(),w=(U(q['w'],'u1')/255.).tolist(),i=U(q['i'],'<u2').tolist(),g=(U(q['g'],'u1')/255.).tolist())
D={k:tee(k) for k in('반팔티','긴팔티','오버긴')};json.dump(D,open('/tmp/onetees.json','w'))
_s=open(H+'/../n1/shirt2/build.py').read();_a=sys.argv;sys.argv=['x','/tmp/onetees.json'];S={'__file__':H+'/../n1/shirt2/build.py'};exec(compile(_s[:_s.index("OUT={};CW=[]")]+'CW=[];FOLD=[]\n','build','exec'),S);sys.argv=_a
from pants import FIT
from steth import pipe,ends,disc,un
from tie import loft
b64=lambda a,t:base64.b64encode(np.asarray(a).astype(t).tobytes()).decode();sm=S['Sm'];ZC=.097
class Tee(S['Tee']):
    def at(s,x,y,back=0):   # 앞에서(back이면 뒤에서) 본 자리의 겉면과 방향
        q,n=s.near(np.array([x,y,-.02 if back else .21]));
        for _ in range(3):q,n=s.near(np.array([x,y,q[2]]))
        return np.array([x,y,q[2]]),n
def topAt(T,x,z):
    """위에서 내려다본 겉면(어깨): 그 자리를 덮는 삼각형 가운데 가장 높은 점"""
    A,B,C=(T.P[T.I[:,k]] for k in range(3));d=(B[:,0]-A[:,0])*(C[:,2]-A[:,2])-(C[:,0]-A[:,0])*(B[:,2]-A[:,2]);d=np.where(np.abs(d)<1e-12,1e-12,d);v=((x-A[:,0])*(C[:,2]-A[:,2])-(C[:,0]-A[:,0])*(z-A[:,2]))/d;w=((B[:,0]-A[:,0])*(z-A[:,2])-(x-A[:,0])*(B[:,2]-A[:,2]))/d;k=np.nonzero((v>=-1e-6)&(w>=-1e-6)&(v+w<=1+1e-6))[0];y=A[k,1]*(1-v[k]-w[k])+B[k,1]*v[k]+C[k,1]*w[k];i=k[y.argmax()];n=T.N[T.I[i,0]]*(1-v[i]-w[i])+T.N[T.I[i,1]]*v[i]+T.N[T.I[i,2]]*w[i];n=n*np.sign(n[1]+1e-9);return np.array([x,y.max(),z]),un(n)
def out(b,T):   # build.py의 pack 결과(목록) → 게임 자료
    P=np.array(b['p']).reshape(-1,3);d,j=cKDTree(T.P).query(P,4);w=1/(d+.004)**2;g=np.array([T.ga(x) for x in P]) if hasattr(T,'ga') else (T.g[j]*w).sum(1)/w.sum(1)
    return dict(p=b64(np.round(P.ravel()*16384),'<i2'),n=b64(np.round(np.array(b['n'])*127),'i1'),j=b64(b['j'],'u1'),w=b64(np.round(np.array(b['w'])*255),'u1'),i=b64(b['i'],'<u2'),k=b64(np.round(np.clip(b['k'],0,1)*255),'u1'),g=b64(np.round(np.clip(g,0,1)*255),'u1'))
def mk(k):T=Tee(D[k]);T.g=np.array(D[k]['g']);return T
def join(L):
    P=[];Q=[];W=[];K=[];o=0
    for p,q,w,k in L:P+=list(p);Q+=[[v+o for v in f] for f in q];W+=list(w);K+=list(k);o+=len(p)
    return S['pack'](P,Q,W,np.array(K))
def solid(T,R,K,w=None):
    """고리들을 잇고 막은 덩어리. 무게는 w(없으면 가운데가 닿은 천 한 점)로 통째로"""
    P,Q,k,f=loft(R,np.repeat(np.array(K,float)[:,None],len(R[0]),1));c=np.array(R).mean(1);c[0]=c[1];c[-1]=c[-2];c=np.repeat(c,len(R[0]),0);Q=np.array(Q);fn=np.cross(P[Q[:,2]]-P[Q[:,0]],P[Q[:,3]]-P[Q[:,1]]);b=(fn*(P[Q].mean(1)-c[Q].mean(1))).sum(1)<0;Q[b]=Q[b][:,::-1];w=T.wt(P.mean(0)) if w is None else w;return P,Q.tolist(),np.repeat(w[None],len(P),0),k
def patch(T,x,y,w,h,th=.0030,rd=.35,rt=.0,band=.0,nu=15,nv=15,back=0,flap=0):
    """옷에 붙인 천 한 장(주머니·명찰·표지): 가운데 x,y, 너비 w, 높이 h, 아래(rd)·위(rt) 모서리 둥글기(너비에 대한 몫), band = 윗단 접음선 높이"""
    us=np.r_[-1,-.97,np.linspace(-.9,.9,nu-4),.97,1];vs=np.r_[0,.03,np.linspace(.09,.91,nv-4),.97,1] if nv<40 else (1-np.cos(np.linspace(0,np.pi,nv)))/2;G=[];K=[];r=lambda f:max(1e-6,f*w)
    if band:b=band/h;vs=np.sort(np.r_[vs[np.abs(vs-b)>.05],b-.018,b,b+.018])
    for v in vs:
        yy=y+h/2-h*v;a=1.
        for f,d in((rd,h*(1-v)),(rt,h*v)):
            if f>0 and d<r(f):a=min(a,1-2*f*(1-np.sqrt(max(0,1-(1-d/r(f))**2))))
        for u in us:
            q,n=T.at(x+u*a*w/2,yy,back);e=min(1-abs(u),1.)*w/2;e=min(e,h*(1-v),h*v);G.append((q,n,th*(.30+.70*min(1,(e/.0016))**.5)));K.append((.80 if e<.0004 else .90 if abs(e-.0030)<.0011 and w>.02 else 1.)*(.84 if band and abs(v-band/h)<.004 else 1))
    m=len(us);n_=len(vs);P=[q+n*t for q,n,t in G];Q=[[a*m+i,(a+1)*m+i,(a+1)*m+i+1,a*m+i+1] for a in range(n_-1) for i in range(m-1)]
    rim=[i for i in range(m)]+[a*m+m-1 for a in range(1,n_)]+[(n_-1)*m+i for i in range(m-2,-1,-1)]+[a*m for a in range(n_-2,0,-1)];o=len(P)
    for i in rim:q,n,t=G[i];P.append(q-n*.0012);K.append(.66)
    L=len(rim);Q+=[[rim[(k+1)%L],o+(k+1)%L,o+k,rim[k]][::-1] for k in range(L)]
    P=np.array(P);q=Q[(n_//2)*(m-1)+m//2];nn=np.cross(P[q[2]]-P[q[0]],P[q[3]]-P[q[1]])
    if nn@G[(n_//2)*m+m//2][1]<0:Q=[f[::-1] for f in Q]
    W=[T.wt(p) for p in P];return P,Q,W,K
def waist(T_,y0,y1,of=.0040,m=72,buckle=1):
    """허리띠: 넣어 입은 치마·바지 허리(char.js tukP를 거친 자리) 위에 두른다"""
    u=lambda y:(.36-y)/.28;g=lambda a,y:a[0]+(a[1]-a[0])*u(y)+a[2]*4*u(y)*(1-u(y));th=np.arange(m)/m*2*np.pi;s,c=np.sin(th),np.cos(th);F=FIT['jeans'];P=[];K=[];pr=[(y0+.0010,-.0030,.55),(y0,.45,.80),(y0+.0016,.92,.95),(y0+(y1-y0)*.3,1.,1.),(y0+(y1-y0)*.7,1.,1.),(y1-.0016,.92,1.),(y1,.45,.88),(y1-.0010,-.0030,.6)]
    for y,o,k in pr:
        yy=min(y,.36);hx,f,b=[float(g(F[q],yy)) for q in('x','f','b')];zc,d=(f+b)/2,(f-b)/2;r=(np.abs(s/hx)**2.55+np.abs(c/d)**2.55)**(-1/2.55)+(o*of if o>0 else o);P+=list(np.stack([r*s,0*th+y,zc+r*c],1));K+=[k]*m
    n=len(pr);Q=[[a*m+i,a*m+(i+1)%m,(a+1)*m+(i+1)%m,(a+1)*m+i] for a in range(n-1) for i in range(m)];w=np.zeros(27);w[0]=.86;w[1]=.14;return np.array(P),Q,[w]*len(P),K
def buckle(y0,y1,w=.0150,of=.0062):
    F=FIT['jeans'];z=F['f'][0]+of;yc=(y0+y1)/2;h=(y1-y0)/2+.0028;t=np.arange(28)/28*2*np.pi;c,s=np.cos(t),np.sin(t);r=(np.abs(c)**4+np.abs(s)**4)**(-.25);R=[np.stack([c*r*w*a,yc+s*r*h*a,0*t+z+d],1) for a,d in((.96,-.0050),(1.,-.0010),(1.,.0008),(.93,.0020),(.70,.0022),(.62,.0008),(.55,.0006))];ww=np.zeros(27);ww[0]=.86;ww[1]=.14;return R,[.6,.8,1,1,.95,.62,.55],ww
def nurse():
    T=mk('반팔티');col=dict(S['col'],tip=(.0500,.5590),ta=1.30,tr=.0290,wb=.026,ws=.030,wt=.043,arc=.0075,gap=.0036,lift=.0075,roll=.0030)
    fr=dict(hw=.0105,th=.0024,ny=40,by=[.548,.496,.444],br=.0078,slit=(0,1,0));pl,bt=S['front'](T,fr);O={}
    O['깃']=out(S['collar'](T,col),T);O['앞단']=out(pl,T);O['단추']=out(bt,T);O['소매단']=out(S['cuffs'](T,dict(nt=40,w=.0165,out=.0040,tube=(.0970,.0386,.0414))),T)
    O['주머니']=out(join([patch(T,.0660,.4930,.0400,.0400,rd=.30,band=.0085)]),T)
    O['아랫주머니']=out(join([patch(T,s*.0700,.3960,.0460,.0440,rd=.28,band=.0090) for s in(1,-1)]),T)
    # 가슴 주머니에 꽂은 펜 둘
    L=[]
    for x,k in((.0590,1.),(.0680,.62)):
        q,n=T.at(x,.5150);X=np.array([[x,y_,q[2]] for y_ in(.5000,.5080,.5170,.5225)])+n*.0030;L.append(solid(T,ends(pipe(X,[.0026]*4,8),X,.0026),[k]*6,T.wt(q)))
    O['펜']=out(join(L),T)
    # 가슴에 다는 간호사 시계: 핀 막대와 거꾸로 매달린 둥근 시계(입은 사람 오른쪽)
    x=-.0640;q,n=T.at(x,.5160);w=T.wt(T.at(x,.5000)[0]);X=np.array([[x-.0085,.5165,0],[x-.004,.5165,0],[x+.004,.5165,0],[x+.0085,.5165,0]]);X[:,2]=[T.at(a,.5165)[0][2]+.0026 for a in X[:,0]];A=[solid(T,ends(pipe(X,.0026,8),X,.0026),[1]*6,w)];q,n=T.at(x,.4880)
    X=np.array([[x,.5150,0],[x,.5080,0],[x,.5010,0]]);X[:,2]=[T.at(x,a)[0][2]+.0020 for a in X[:,1]];A.append(solid(T,ends(pipe(X,.0018,8),X,.0018),[.9]*5,w));A.append(solid(T,disc(q+n*.0016,n,[(.0125,-.0012),(.0152,.0004),(.0152,.0022),(.0135,.0036),(.0123,.0028)],24),[.7,.9,1,1,.8],w));O['시계']=out(join(A),T)
    O['시계판']=out(join([solid(T,disc(q+n*.0016,n,[(.0125,.0010),(.0125,.0030),(.0062,.0032)],24),[.9,1,1],w)]),T)
    H_=[]
    for d,l in((np.array([0,1.,0]),.0085),(np.array([.8,-.35,0]),.0062)):X=np.array([q+n*.0054-d*.0008,q+n*.0054+d*l*.5,q+n*.0054+d*l]);H_.append(solid(T,ends(pipe(X,.0011,6),X,.0011),[1]*5,w))
    O['시계침']=out(join(H_),T)
    y0,y1=.3570,.3840;O['띠']=out(join([waist(T,y0,y1,of=.0050)]),T);R,k,w=buckle(y0,y1,of=.0070);O['버클']=out(join([solid(T,R,k,w)]),T);return O
CLOUD=[(-.0085,-.0010,.0062),(-.0018,.0030,.0082),(.0072,.0012,.0068),(.0000,-.0025,.0066)]   # 구름 표지: 원 넷을 합친 윤곽
def emblem(T,x,y,s=1.,th=.0022,of=.0030,back=0,n=56,iso=0,rot=0.):   # iso: 옆으로 도는 가슴에서도 제 비율·수평을 지킨다(겉면에 눕힌 평면에서 재서 붙인다)
    """둥근 원들을 합친 납작한 구름. 옷 겉면을 따라 붙는다"""
    t=np.arange(n)/n*2*np.pi;c0=np.array([-.0002,-.0002]);B=[]
    for a in t:
        d=np.array([np.cos(a),np.sin(a)]);r=0
        for cx,cy,q in CLOUD:e=np.array([cx,cy])-c0;b=e@d;D=b*b-(e@e-q*q);r=max(r,b+np.sqrt(D)) if D>0 else r
        B.append(c0+d*r)
    B=np.array(B);B[:,1]=np.maximum(B[:,1],-.0078);R=[];B=B@np.array([[np.cos(rot),np.sin(rot)],[-np.sin(rot),np.cos(rot)]])
    if iso:c_,n_=T.at(x,y,back);e1=un(np.array([n_[2],0,-n_[0]]));e2=np.cross(n_,e1);e2=e2*(1 if e2[1]>0 else -1)
    for k,h in((1.,-.0006),(1.,.0007),(.90,.0016),(.6,.0020),(.25,.0021)):
        g=[]
        for bx,by in B*k*s:q,m=T.near(c_+e1*bx+e2*by) if iso else T.at(x+bx,y+by,back);g.append(q+m*(of+h*th/.0020))
        R.append(np.array(g))
    return solid(T,R,[.75,.9,1,1,1])
def ring(T,t0,t1,r,side=1,n=32,th=.0022):
    """팔에 두른 띠(팔찌·완장). 팔 축을 따라 t0~t1"""
    from body import AX
    m=np.array([side,1,1]);u=np.arange(n)/n*2*np.pi;R=[]
    for t,d in((t0+.0008,-.003),(t0,th*.5),(t0+.0012,th),(t1-.0012,th),(t1,th*.5),(t1-.0008,-.003)):R.append(AX.ring(np.full(n,t),u,np.full(n,r+d))*m)
    P=np.vstack(R);k=len(R);Q=[[a*n+i,a*n+(i+1)%n,(a+1)*n+(i+1)%n,(a+1)*n+i] for a in range(k-1) for i in range(n)];q=Q[n*2];c=AX.at((t0+t1)/2)*m;nn=np.cross(P[q[2]]-P[q[0]],P[q[3]]-P[q[1]])
    if nn@(P[q[0]]-c)<0:Q=[f[::-1] for f in Q]
    return P,Q,[1]*len(P)
def bodyw():
    q=J['n2']['body'];P=U(q['p'],'<i2').reshape(-1,3)/16384.;W=np.zeros((len(P),27));np.add.at(W,(np.arange(len(P))[:,None],U(q['j'],'u1').reshape(-1,4)),U(q['w'],'u1').reshape(-1,4)/255.);return cKDTree(P),W/W.sum(1)[:,None],U(q['g'],'u1')/255.
def outb(P,Q,K):   # 맨살에 붙는 조각: 무게와 팔 몫을 살에서 받는다
    t,W,g=bodyw();d,j=t.query(P,6);w=1/(d+.003)**2;w/=w.sum(1)[:,None];b=S['pack'](P,Q,(W[j]*w[...,None]).sum(1),np.array(K,float));gg=(g[j]*w).sum(1);P=np.array(b['p'])
    return dict(p=b64(np.round(P*16384),'<i2'),n=b64(np.round(np.array(b['n'])*127),'i1'),j=b64(b['j'],'u1'),w=b64(np.round(np.array(b['w'])*255),'u1'),i=b64(b['i'],'<u2'),k=b64(np.round(np.clip(b['k'],0,1)*255),'u1'),g=b64(np.round(gg*255),'u1'))
SOFT={k:v for k,v in S['col'].items() if k not in('tip','ta','tr','arc','pw','under')}
def patient():
    """환자복: 세로 줄무늬 천에 단색 작은 깃과 앞단. 가슴 주머니에 구름 표지, 반팔은 손목에 이름 팔찌"""
    O={}
    for tag,k,cu in(('','긴팔티',dict(nt=40,w=.0150,out=.0036,tube=(.1790,.0386,.0374))),('반','반팔티',dict(nt=40,w=.0135,out=.0040,tube=(.0970,.0386,.0414)))):
        T=mk(k);col=dict(SOFT,t0=.070,smooth=3,wb=.022,ws=.025,wt=.040,hf=.0020,hs=.0042,hb=.0064,lift=.0056,gap=.0036,roll=.0026,tipx=.95);fr=dict(hw=.0125,th=.0026,ny=44,by=[.540,.480,.420],br=.0082,slit=(0,1,0));pl,bt=S['front'](T,fr)
        O['깃'+tag]=out(S['collar'](T,col),T);O['앞단'+tag]=out(pl,T);O['단추'+tag]=out(bt,T);O['소매단'+tag]=out(S['cuffs'](T,cu),T);O['주머니'+tag]=out(join([patch(T,.0660,.4860,.0440,.0440,rd=.28,band=.0090)]),T);O['표지'+tag]=out(join([emblem(T,.0660,.4800,1.0,of=.0034)]),T)
    from body import AR0,AR1
    P,Q,K=ring(None,.1290,.1420,max(AR0,AR1)+.0002);O['팔찌반']=outb(P,Q,K);return O
def strap(T,s,x0=.0680,x1=.1240,w=.0165,zc=.0960,th=.0042):
    """견장: 어깨 위를 목 쪽에서 어깨 끝으로 덮는 띠. 목 쪽 끝은 뾰족하게 둥글다"""
    us=np.r_[0,.02,.06,.12,.20,np.linspace(.3,.95,7),.985,1];vs=np.r_[-1,-.94,-.6,0,.6,.94,1];G=[];K=[]
    for u in us:
        x=x0+(x1-x0)*u;ww=w*(np.sqrt(max(0,1-(1-min(u/.20,1))**2))*.96+.04)
        for v in vs:
            q,n=topAt(T,s*x,zc+v*ww);e=min(1-abs(v),min(u,1-u)*3);G.append((q,n,th*(.35+.65*min(1,e/.12)**.5)));K.append(.78 if e<.01 else 1)
    m=len(vs);k=len(us);P=[q+n*t for q,n,t in G];Q=[[a*m+i,(a+1)*m+i,(a+1)*m+i+1,a*m+i+1] for a in range(k-1) for i in range(m-1)];rim=list(range(m))+[a*m+m-1 for a in range(1,k)]+[(k-1)*m+i for i in range(m-2,-1,-1)]+[a*m for a in range(k-2,0,-1)];o=len(P)
    for i in rim:q,n,t=G[i];P.append(q-n*.0012);K.append(.62)
    L=len(rim);Q+=[[rim[(j+1)%L],o+(j+1)%L,o+j,rim[j]][::-1] for j in range(L)];P=np.array(P);q=Q[(k//2)*(m-1)+2];nn=np.cross(P[q[2]]-P[q[0]],P[q[3]]-P[q[1]])
    if nn[1]<0:Q=[f[::-1] for f in Q]
    return P,Q,[T.wt(p) for p in P],K
def shield(T,x,y,s=1.,of=.0012,n=56):
    """방패 표지: 위는 살짝 파인 어깨, 아래는 둥근 끝"""
    t=np.arange(n)/n*2*np.pi;R=[];b=[]
    for a in t:
        c,q=np.cos(a),np.sin(a);r=(abs(c)**3.2+abs(q)**3.2)**(-1/3.2) if q>0 else (abs(c)**2+abs(q/1.22)**2)**-.5;b.append((c*r*.0118,q*r*.0122+(.0012*np.cos(2*np.pi*c*.8)*(q>0)*r)))
    b=np.array(b)*s
    for k,h in((1.,-.0006),(1.,.0012),(.90,.0024),(.80,.0022),(.74,.0014),(.3,.0016)):
        g=[]
        for bx,by in b*k:q,m=T.at(x+bx,y+by);g.append(q+m*(of+h))
        R.append(np.array(g))
    return solid(T,R,[.7,.95,1,.9,.74,.86])
def hipAt(y,a,of):   # 허리(넣어 입은 자리) 둘레의 점과 바깥 방향. a: 앞 0 → 입은 사람 왼쪽 +
    F=FIT['jeans'];u=(.36-min(y,.36))/.28;g=lambda q:q[0]+(q[1]-q[0])*u+q[2]*4*u*(1-u);hx,f,b=g(F['x']),g(F['f']),g(F['b']);zc,d=(f+b)/2,(f-b)/2;s,c=np.sin(a),np.cos(a);r=(abs(s/hx)**2.55+abs(c/d)**2.55)**(-1/2.55);p=np.array([r*s,y,zc+r*c]);n=un(np.array([s/hx*abs(s/hx)**1.55,0,c/d*abs(c/d)**1.55]));return p+n*of,n
PW=np.zeros(27);PW[0]=.90;PW[1]=.10
def pouch(y,a,w,h,d,of=.0050,e=4.,top=1.):
    """허리띠에 거는 주머니: 모서리가 둥근 상자"""
    p,n=hipAt(y,a,of);t=np.arange(24)/24*2*np.pi;c,s=np.cos(t),np.sin(t);r=(np.abs(c)**e+np.abs(s)**e)**(-1/e);tx=np.array([n[2],0,-n[0]]);R=[]
    for k,q in((.94,-.004),(1.,0),(1.,.60),(.97,.86),(.86,1.),(.45,1.04)):R.append(np.array([p+tx*(c[i]*r[i]*w*k)+np.array([0,1.,0])*(s[i]*r[i]*h*k)+n*d*q for i in range(24)]))
    return R,[.6,.8,1,1,1,1]
def badge(T):
    """양 소매 위쪽의 구름 부대표: (바탕, 구름)"""
    from body import AX
    A=[];B=[]
    for s in(1,-1):
        c=AX.at(.055);q,n=T.near(np.array([s*(c[0]+.05),c[1]+.030,c[2]]));tz=np.array([0,0,1.]);up=un(np.cross(n,tz)*s*(1 if s>0 else 1));up=up if up[1]>0 else -up;R=[]
        for kk_,h in((1.,-.001),(1.,.0012),(.88,.0022),(.3,.0024)):
            g=[]
            for a in np.arange(28)/28*2*np.pi:
                cc,ss=np.cos(a),np.sin(a);r=(abs(cc)**3+abs(ss)**3)**(-1/3) if ss>0 else 1.;x,m=T.near(q+tz*cc*r*.0165*kk_+up*ss*r*.0185*kk_);g.append(x+m*h)
            R.append(np.array(g))
        A.append(solid(T,R,[.7,1,1,1]));Rb=[]
        for kk_,h in((1.,.0018),(1.,.0032),(.6,.0038),(.2,.0040)):
            g=[]
            for a in np.arange(40)/40*2*np.pi:
                d=np.array([np.cos(a),np.sin(a)]);r=0
                for cx,cy,q_ in CLOUD:e=np.array([cx,cy]);b_=e@d;D=b_*b_-(e@e-q_*q_);r=max(r,b_+np.sqrt(D)) if D>0 else r
                x,m=T.near(q+tz*d[0]*r*.85*kk_+up*(d[1]*r*.85*kk_+.001));g.append(x+m*h)
            Rb.append(np.array(g))
        B.append(solid(T,Rb,[.8,1,1,1]))

    return A,B
def police():
    """경찰복: 반팔 근무복(겨울에는 경찰 점퍼를 덧입는다). 견장, 뚜껑 주머니 둘, 방패, 이름표, 장비띠(주머니 둘·손전등)"""
    O={}
    for tag,k,cu in(('','반팔티',dict(nt=40,w=.0170,out=.0036,tube=(.0970,.0386,.0414))),):
        T=mk(k);pl,bt=S['front'](T,dict(S['fr'],by=[.553,.500,.447],br=.0076,hw=.0120));O['깃'+tag]=out(S['collar'](T,S['col']),T);O['앞단'+tag]=out(pl,T);O['단추'+tag]=out(bt,T);O['소매단'+tag]=out(S['cuffs'](T,cu),T)
        O['주머니'+tag]=out(join([patch(T,s*.0640,.4830,.0420,.0400,rd=.26) for s in(1,-1)]),T);O['뚜껑'+tag]=out(join([patch(T,s*.0640,.4985,.0450,.0150,th=.0058,rd=.30) for s in(1,-1)]),T)
        E=[]
        for s in(1,-1):q,n=T.at(s*.0640,.4960);E.append(solid(T,disc(q+n*.0052,n,[(.0042,-.001),(.0044,.0006),(.0036,.0018),(.0016,.0022)],14),[.7,1,1,1]))
        for s in(1,-1):q,n=topAt(T,s*.0800,.0960);E.append(solid(T,disc(q+n*.0038,n,[(.0044,-.001),(.0046,.0006),(.0038,.0018),(.0016,.0022)],14),[.7,1,1,1]))
        O['장식'+tag]=out(join(E),T);O['견장'+tag]=out(join([strap(T,s) for s in(1,-1)]),T);O['방패'+tag]=out(join([shield(T,.0600,.5250,1.18)]),T);O['방패속'+tag]=out(join([emblem(T,.0600,.5250,.72,of=.0030)]),T);O['이름표'+tag]=out(join([patch(T,-.0620,.5190,.0360,.0120,th=.0030,rd=.2,rt=.2,nu=9,nv=9)]),T)
        A,B=badge(T)
        O['부대표'+tag]=out(join(A),T);O['부대구름'+tag]=out(join(B),T)
    y0,y1=.3530,.3830;O['띠']=out(join([waist(T,y0,y1,of=.0062)]),T);R,k,w=buckle(y0,y1,w=.0135,of=.0085);O['버클']=out(join([solid(T,R,k,w)]),T);L=[];F_=[]
    for a,w,h,d in((.80,.0120,.0145,.0130),(-.78,.0135,.0150,.0125),(-1.75,.0150,.0170,.0135)):
        R,k=pouch(.3640,a,w,h,d);L.append(solid(T,R,k,PW));R,k=pouch(.3725,a,w*1.05,h*.46,d*1.10,of=.0056);F_.append(solid(T,R,k,PW))
    O['장비']=out(join(L),T);O['장비뚜껑']=out(join(F_),T);p,n=hipAt(.3600,1.72,.0125);X=np.array([p+[0,.0240,0],p+[0,.0150,0],p+[0,.0120,0],p-[0,.0120,0],p-[0,.0260,0]]);O['손전등']=out(join([solid(T,ends(pipe(X,[.0086,.0086,.0062,.0062,.0058],14),X,.004),[1,1,1,.9,.9,.9,.8],PW)]),T);return O
def cast(T,O_,D_):
    """O_에서 D_ 쪽으로 쏘아 만나는 가장 바깥 겉면"""
    A,B,C=(T.P[T.I[:,k]] for k in range(3));e1,e2=B-A,C-A;R=[]
    for o,d in zip(np.asarray(O_,float),np.asarray(D_,float)):
        h=np.cross(d,e2);a=(e1*h).sum(1);a=np.where(np.abs(a)<1e-12,1e-12,a);s=o-A;u=(s*h).sum(1)/a;q=np.cross(s,e1);v=(q@d)/a;t=(e2*q).sum(1)/a;k=np.nonzero((u>=-1e-4)&(v>=-1e-4)&(u+v<=1+1e-4)&(t>0))[0];R.append(o+d*t[k].max() if len(k) else np.full(3,np.nan))
    return np.array(R)
def sheet(G,N,W,th,wrap=0):
    """점 격자(행×열)를 두께 있는 천으로: 가장자리는 얇게 접어 겉면에 닿게"""
    G=np.array(G);n,m=G.shape[:2];E=np.minimum(np.minimum(np.arange(n),np.arange(n)[::-1])[:,None],np.full((1,m),9) if wrap else np.minimum(np.arange(m),np.arange(m)[::-1])[None]);h=np.where(E==0,-.0010,np.where(E==1,th*.75,th))[...,None];P=(G+N*h).reshape(-1,3);K=np.where(E==0,.66,np.where(E==1,.92,1.)).ravel()
    Q=[[a*m+i,(a+1)*m+i,(a+1)*m+(i+1)%m,a*m+(i+1)%m] for a in range(n-1) for i in range(m if wrap else m-1)];q=Q[(n//2)*(m if wrap else m-1)+m//2];nn=np.cross(P[q[2]]-P[q[0]],P[q[3]]-P[q[1]])
    if nn@N[n//2,m//2]<0:Q=[f[::-1] for f in Q]
    return P,Q,list(W),list(K)
def exact(T):
    """무게와 팔 몫을 가장 가까운 삼각형 안에서 그대로 물려받는다. 이웃 점들을 섞으면 옆구리처럼 무게가 급히 바뀌는 자리에서 천과 따로 움직여 묻힌다"""
    A,B,C=(T.P[T.I[:,k]] for k in range(3));tc=cKDTree((A+B+C)/3);W=np.zeros((len(T.P),27));np.add.at(W,(np.arange(len(T.P))[:,None],T.J),T.W);W/=W.sum(1)[:,None]
    def f(p):
        k=tc.query(p,48)[1];a,b,c=A[k],B[k],C[k];ab,ac,ap=b-a,c-a,p-a;d=lambda x,y:(x*y).sum(1);d1,d2,d3=d(ab,ab),d(ab,ac),d(ac,ac);d4,d5=d(ap,ab),d(ap,ac);e=d1*d3-d2*d2+1e-18;v=(d3*d4-d2*d5)/e;w=(d1*d5-d2*d4)/e;u=1-v-w;q=np.clip(np.stack([u,v,w],1),0,None);q/=q.sum(1)[:,None];x=(q[:,:,None]*np.stack([a,b,c],1)).sum(1);i=np.linalg.norm(x-p,axis=1).argmin();t=T.I[k[i]];return q[i]@W[t],q[i]@T.g[t]
    T.wt=lambda p:f(p)[0];T.ga=lambda p:f(p)[1];return T
def jumper():
    """경찰 점퍼(겨울 근무복의 겉옷): 바시티 몸판·시보리에 얹는 조각. 견장, 방패, 이름표, 부대표, 은색 반사띠(몸통·소매), 지퍼, 빗겨 뚫린 주머니"""
    from body import AX
    q=J['outer']['바시티'];p=U(q['p'],'<i2').reshape(-1,3)/16384.;ja=U(q['ja'],'<i2').reshape(-1,4)/16384.;jb=U(q['jb'],'<i2').reshape(-1,4)/16384.;I=U(q['i'],'<u2').reshape(-1,3);I=I[jb[I][:,:,3].max(1)<.3]
    def sub(m):
        t=I[m];u,v=np.unique(t,return_inverse=True);g=lambda k,T_,w,s:(U(q[k],T_).reshape(-1,w)[u]/s);T=Tee(dict(p=p[u].ravel(),n=g('n','i1',3,127.).ravel(),i=v.reshape(-1),j=g('j','u1',4,1).astype(int).ravel(),w=g('w','<u2',4,65535.).ravel()));T.g=g('g','u1',1,255.).ravel();return exact(T)
    arm=(ja[I][:,:,0].mean(1)>0)&(np.abs(p[I][:,:,0]).mean(1)>.10);T=sub(np.ones(len(I),bool));TB=sub(~arm);TA=sub(arm);O={};wt=lambda t,P:[t.wt(x) for x in P]
    O['견장']=out(join([strap(T,s,x0=.1060,x1=.1570,w=.0175) for s in(1,-1)]),T)
    E=[]
    for s in(1,-1):c,n=topAt(T,s*.1190,.0960);E.append(solid(T,disc(c+n*.0038,n,[(.0046,-.001),(.0048,.0006),(.0040,.0018),(.0018,.0022)],14),[.7,1,1,1]))
    O['장식']=out(join(E),T);X0=.0830;O['방패']=out(join([shield(TB,X0,.5080,1.30)]),T);O['방패속']=out(join([emblem(TB,X0,.5080,.80,of=.0030)]),T);O['이름표']=out(join([patch(TB,-X0,.5080,.0400,.0130,th=.0032,rd=.2,rt=.2,nu=9,nv=9)]),T);A,B=badge(T);O['부대표']=out(join(A),T);O['부대구름']=out(join(B),T)
    # 몸통 반사띠: 앞섶에서 등을 돌아 반대 앞섶까지
    L=[];ys=[.4300,.4306,.4350,.4400,.4450,.4494,.4500];xo=.0385;m=121;z0=ZC
    f=cast(TB,[[xo,y,z0] for y in ys],[[0,0,1.]]*len(ys));a0=[np.arctan2(v[0],v[2]-z0) for v in f];G=[];N=[]
    for y,a in zip(ys,a0):
        th=np.linspace(a,2*np.pi-a,m);d=np.stack([np.sin(th),0*th,np.cos(th)],1);r=cast(TB,np.tile([0,y,z0],(m,1)),d);G.append(r);N.append(np.array([TB.near(v)[1] for v in r]))
    G,N=np.array(G),np.array(N);assert not np.isnan(G).any();L.append(sheet(G,N,wt(TB,G.reshape(-1,3)),.0022+.0026*np.clip((np.abs(np.sin(np.linspace(a0[3],2*np.pi-a0[3],m)))-.75)/.2,0,1)[None]))   # 옆구리는 팔을 들 때 천이 접혀 조금 더 띄운다
    # 소매 반사띠
    for s in(1,-1):
        u=np.arange(40)/40*2*np.pi;G=[];N=[]
        for t in(.1000,.1006,.1050,.1100,.1144,.1150):
            c=AX.at(t);r=AX.ring(np.full(40,t),u,np.full(40,.02))-c;r=un(r);x=cast(TA,np.tile(c*[s,1,1],(40,1)),r*[s,1,1]);G.append(x);N.append(r*[s,1,1])
        G,N=np.array(G),np.array(N);assert not np.isnan(G).any();L.append(sheet(G,N,wt(TA,G.reshape(-1,3)),.0016,1))
    O['반사띠']=out(join(L),T)
    # 지퍼: 앞단을 따라 천 띠와 이
    e=TB.P[(TB.P[:,2]>ZC)&(TB.P[:,0]>0)&(TB.P[:,1]>.34)&(TB.P[:,1]<.600)];yy=np.linspace(.3400,.5950,40);xe=np.array([e[np.abs(e[:,1]-y)<.012][:,0].min() for y in yy]);xe=np.convolve(np.pad(xe,3,mode='edge'),np.ones(7)/7,'valid');Z=[];TT=[]
    for s in(1,-1):
        G=[];N=[]
        for y,x in zip(yy,xe):
            r=[TB.at(s*(x+d),y) for d in(.0012,.0020,.0050,.0078,.0084)];G.append([a for a,_ in r]);N.append([b for _,b in r])
        Z.append(sheet(np.array(G),np.array(N),wt(TB,np.array(G).reshape(-1,3)),.0014))
        X=np.array([TB.at(s*(x+.0012),y)[0]+TB.at(s*(x+.0012),y)[1]*.0012 for y,x in zip(yy,xe)]);R=ends(pipe(X,.0017,8),X,.0017);P_,Q_,_,K_=solid(TB,R,[1]*len(R));TT.append((P_,Q_,wt(TB,P_),K_))
    y=.3700;x=np.interp(y,yy,xe)+.0012;c,n=TB.at(x,y);X=np.array([c+n*.0040+[0,.006,0],c+n*.0046,c+n*.0040-[0,.016,0]]);TT.append(solid(TB,ends(pipe(X,[.0024,.0034,.0028],10),X,.002),[1]*5,TB.wt(c)))
    O['지퍼천']=out(join(Z),T);O['지퍼']=out(join(TT),T)
    W_=[]
    for s in(1,-1):
        X=np.array([TB.at(s*(.0790+.0110*k),.3880-.0200*k)[0] for k in np.linspace(-1,1,9)]);n=np.array([TB.at(*x[:2])[1] for x in X]);X=X+n*.0006;R=ends(pipe(X,.0036,10),X,.0036);P_,Q_,_,K_=solid(TB,R,[1]*len(R));W_.append((P_,Q_,wt(TB,P_),K_))
    O['주머니']=out(join(W_),T);return O
def armsplit(T,k0='오버긴'):
    """소매와 몸통을 따로 재는 겉면"""
    v=U(J['n2']['tops'][k0]['arms'],'<i2')/8192.;a=(v[T.I].min(1)>2.0)&(np.abs(T.P[T.I][:,:,0]).min(1)>.126)
    def sub(k):
        u,v=np.unique(T.I[k],return_inverse=True);S_=Tee(dict(p=T.P[u].ravel(),n=T.N[u].ravel(),i=v.reshape(-1),j=T.J[u].ravel(),w=T.W[u].ravel()));S_.g=T.g[u];return exact(S_)
    return sub(~a),sub(a)
def belt(TB,y0,y1,th=.0020,m=128,side=.0026,zc=ZC,hem=0):
    """몸통을 한 바퀴 도는 띠. hem이면 높이를 밑단에서 잰다(옆이 올라간 자락을 따라간다)"""
    ys=[y0,y0+.0006,*np.linspace(y0,y1,5)[1:-1],y1-.0006,y1];a=np.arange(m)/m*2*np.pi;d=np.stack([np.sin(a),0*a,np.cos(a)],1);e=np.zeros(m)
    if hem:
        b=np.arctan2(TB.P[:,0],TB.P[:,2]-zc)%(2*np.pi);e=np.array([TB.P[np.abs((b-q+np.pi)%(2*np.pi)-np.pi)<.09][:,1].min() for q in a])
        for _ in range(12):e=(np.roll(e,1)+2*e+np.roll(e,-1))/4
    G=np.array([cast(TB,np.stack([0*a,y+e,0*a+zc],1),d) for y in ys]);assert not np.isnan(G).any();N=np.array([[TB.near(v)[1] for v in r] for r in G]);return sheet(G,N,[TB.wt(x) for x in G.reshape(-1,3)],th+side*np.clip((np.abs(np.sin(a))-.75)/.2,0,1)[None],1)
def sleeve(TA,t0,t1,th=.0020,m=40,fine=False):
    from body import AX
    L=[]
    for s in(1,-1):
        u=np.arange(m)/m*2*np.pi;G=[];N=[]
        for t in((t0,t0+.0006,(t0+t1)/2,t1-.0006,t1) if t1-t0<.006 or fine is False else (t0,t0+.0006,*np.linspace(t0,t1,8)[1:-1],t1-.0006,t1)):
            c=AX.at(t);r=un(AX.ring(np.full(m,t),u,np.full(m,.02))-c);G.append(cast(TA,np.tile(c*[s,1,1],(m,1)),r*[s,1,1]));N.append(r*[s,1,1])
        G,N=np.array(G),np.array(N);assert not np.isnan(G).any();L.append(sheet(G,N,[TA.wt(x) for x in G.reshape(-1,3)],th,1))
    return L
def cord(T,pts,r,of,back=0,n=None):
    """겉면 위에 얹은 굵은 줄(글자·걸쇠)"""
    X=[]
    for x,y in pts:q,m=T.at(x,y,back);X.append(q+m*of)
    X=np.array(X);R=ends(pipe(X,r,8),X,r);P,Q,_,K=solid(T,R,[1]*len(R));return P,Q,[T.wt(x) for x in P],K
def stand(T,h=.021,m=80):
    """스탠드칼라: 목둘레 고리를 따라 두른 도톰한 단"""
    L=T.P[T.f[T.neck]];c=np.array([0,.105]);a=np.arctan2(L[:,0],L[:,2]-c[1]);r=np.hypot(L[:,0],L[:,2]-c[1]);o=np.argsort(a);a,r,y=a[o],r[o],L[o,1];th=np.arange(m)/m*2*np.pi-np.pi;I=lambda v:np.interp(th,np.r_[a[-1]-2*np.pi,a,a[0]+2*np.pi],np.r_[v[-1],v,v[0]]);r,y=I(r),I(y)
    for _ in range(6):r=(np.roll(r,1)+2*r+np.roll(r,-1))/4;y=(np.roll(y,1)+2*y+np.roll(y,-1))/4
    R=[]
    for dy,d in((-.0060,.0050),(-.0030,.0092),(.0040,.0100),(h*.60,.0098),(h*.93,.0088),(h,.0066),(h*.93,.0044),(h*.5,.0034),(.0010,.0030)):R.append(np.stack([np.sin(th)*(r+d),y+dy,c[1]+np.cos(th)*(r+d)],1))
    P=np.vstack(R);n=len(R);Q=[[i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j] for i in range(n-1) for j in range(m)];w=[T.wt(np.array([np.sin(t)*b,q,c[1]+np.cos(t)*b])) for t,b,q in zip(th,r,y)];return P,Q,w*n,np.repeat([.62,.85,1,1,1,1,.9,.7,.6],m).tolist()
def fire():
    """방화복: 오버핏 몸판 위에 스탠드칼라, 넓은 덮개 앞단과 걸쇠 셋, 큰 주머니, 삼색 반사띠(형광·은·형광), 등에 119. 바지 반사띠는 셰이더(char.js VSG)"""
    T=exact(mk('오버긴'));TB,TA=armsplit(T);O={};O['칼라']=out(join([stand(T)]),T)
    O['덮개단']=out(join([patch(TB,0,(.2860+.6000)/2,.0380,.3140,th=.0042,rd=.10,nu=13,nv=45)]),T);O['소매끝']=out(S['cuffs'](T,dict(nt=44,w=.0190,out=.0044,tube=(.1700,.0412,.0420))),T)
    Y=((.4150,.4400,0),(.0130,.0390,1));L=[];M=[]
    for a,b,hm in Y:
        L.append(belt(TB,a,b,hem=hm));M.append(belt(TB,a+.0080,b-.0080,.0030,hem=hm));a+=hm*.2840;b+=hm*.2840;L.append(patch(TB,0,(a+b)/2,.0400,b-a,th=.0062,rd=.03,nu=11,nv=11));M.append(patch(TB,0,(a+b)/2,.0402,b-a-.016,th=.0072,rd=.02,nu=11,nv=9))
    L+=sleeve(TA,.1240,.1480,.0030);M+=sleeve(TA,.1315,.1405,.0042);O['형광띠']=out(join(L),T);O['은띠']=out(join(M),T)
    O['주머니']=out(join([patch(TB,s*.0800,.3700,.0580,.0600,th=.0050,rd=.18) for s in(1,-1)]),T);O['뚜껑']=out(join([patch(TB,s*.0800,.3940,.0620,.0220,th=.0086,rd=.22) for s in(1,-1)]),T)
    C=[]
    for y in(.5450,.4920,.3750):C.append(cord(TB,[(x,y) for x in np.linspace(-.0140,.0140,7)],.0030,.0072));C+=[solid(TB,disc(q+n*.0052,n,[(.0062,-.002),(.0066,.0010),(.0054,.0030),(.0024,.0036)],14),[.7,1,1,1],TB.wt(q)) for q,n in(TB.at(s*.0150,y) for s in(1,-1))]
    O['걸쇠']=out(join(C),T)
    B=[];yc,h=.5280,.0560   # 등의 119
    for x in(.0430,.0070):B.append(cord(TB,[(x,y) for y in np.linspace(yc-h/2,yc+h/2,9)],.0050,.0022,1));B.append(cord(TB,[(x+.0110,yc+h/2-.0110),(x+.0055,yc+h/2-.0040),(x,yc+h/2)],.0046,.0022,1))
    a=np.linspace(0,2*np.pi,21);x0,r=-.0340,.0150;B.append(cord(TB,[(x0+r*np.cos(t),yc+h/2-r+r*np.sin(t)) for t in a],.0050,.0022,1));B.append(cord(TB,[(x0-r,yc+h/2-r),(x0-r,yc),(x0-r*.8,yc-h*.28),(x0-r*.1,yc-h/2+.001),(x0+r*.8,yc-h/2)],.0050,.0022,1))
    O['등번호']=out(join(B),T);O['이름표']=out(join([patch(TB,-.0660,.5050,.0420,.0150,th=.0034,rd=.2,rt=.2,nu=9,nv=9)]),T);O['표지']=out(join([emblem(TB,.0660,.5050,1.5,of=.0014)]),T);return O
def ribbon(T,X,w,of,th=.0034,wt=None,ns=None):
    """겉면에 붙은 띠: 가운데 줄 X를 따라 너비 w(반폭). 방향은 겉면에서 다시 잰다"""
    X=np.array(X,float);n=len(X);N=np.array([T.near(x)[1] for x in X]) if ns is None else ns
    for _ in range(4):N[1:-1]=(N[:-2]+2*N[1:-1]+N[2:])/4
    N=un(N);t=un(np.gradient(X,axis=0));b=un(np.cross(t,N));G=[];M=[]
    for k in(-1,-.93,-.5,0,.5,.93,1):
        r=[]
        for x,nn,bb in zip(X,N,b):q,m=T.near(x+bb*w*k+nn*.004);r.append(q+nn*(of(q) if callable(of) else of))
        r=np.array(r)
        for _ in range(3):r[1:-1]=(r[:-2]+2*r[1:-1]+r[2:])/4
        G.append(r);M.append(N)
    G,M=np.array(G),np.array(M);return sheet(G,M,[T.wt(x) for x in G.reshape(-1,3)],th)
def lapel(T,sd,end,top=.0,m=60,wd=.0165,of=.0010,cross=(0,.535)):
    """여미는 깃: 목 뒤 가운데에서 목을 돌아 앞에서 비스듬히 내려와 end까지. sd = 시작하는 쪽(+1 입은 사람 왼쪽)"""
    L=T.P[T.f[T.neck]];c=np.array([0,.105]);a=np.arctan2(L[:,0],L[:,2]-c[1]);r=np.hypot(L[:,0],L[:,2]-c[1]);o=np.argsort(a);a,r,y=a[o],r[o],L[o,1];I=lambda th,v:np.interp(th,np.r_[a[-1]-2*np.pi,a,a[0]+2*np.pi],np.r_[v[-1],v,v[0]])
    X=[]
    for th in np.linspace(np.pi,1.02,12):X.append(np.array([sd*np.sin(th)*(I(th,r)+.0085),I(th,y)-.0060,c[1]+np.cos(th)*(I(th,r)+.0085)]))
    p=X[-1];q=[(p[0],p[1])];
    from scipy.interpolate import PchipInterpolator as PI
    P=np.array([(p[0],p[1]),(sd*.034,.583),(cross[0]*1.,cross[1]),*end]);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];v=np.linspace(0,s[-1],34)[1:];xx,yy=PI(s,P[:,0])(v),PI(s,P[:,1])(v)
    for x,y_ in zip(xx,yy):X.append(T.at(x,y_)[0])
    X=np.array(X);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];X=np.stack([np.interp(np.linspace(0,s[-1],m),s,X[:,k]) for k in range(3)],1)
    for _ in range(8):X[1:-1]=(X[:-2]+2*X[1:-1]+X[2:])/4
    return ribbon(T,X,wd,of)
def bell(TA,r1,t0=.066,t1=.181,m=44):
    """넓은 소매: 팔꿈치 앞에서 벌어져 손목에서 통이 넓다. 안쪽 면까지 접어 넣는다"""
    from body import AX
    L=[]
    for s in(1,-1):
        u=np.arange(m)/m*2*np.pi;R=[];K=[]
        ro=lambda t:.0408+(r1-.0408)*np.clip((t-t0)/(t1-t0),0,1)**1.35
        for t,d,k in[(t0,-.0030,.7),(t0+.002,.0012,.9)]+[(t,.0012,1) for t in np.linspace(t0+.012,t1-.002,9)]+[(t1,.0006,1),(t1+.0006,-.0018,.9),(t1-.001,-.0034,.75),(t1-.020,-.0040,.6),(t1-.050,-.0040,.45)]:
            q=AX.ring(np.full(m,t),u,np.full(m,ro(min(t,t1))+d));R.append(q*[s,1,1]);K+=[k]*m
        P=np.vstack(R);n=len(R);Q=[[i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j] for i in range(n-1) for j in range(m)];f=Q[4*m+3];c=AX.at(.13)*[s,1,1];nn=np.cross(P[f[2]]-P[f[0]],P[f[3]]-P[f[1]])
        if nn@(P[f[0]]-c)<0:Q=[g[::-1] for g in Q]
        W=[]
        for i in range(n):
            t=min(t1-.006,max(t0,float(AX.q(np.abs(R[i]))[0].mean())));c_=AX.at(t);w=np.mean([TA.wt((c_+np.array(d_)*.04)*[s,1,1]) for d_ in((0,0,1.),(0,0,-1.),(.86,.51,0),(-.86,-.51,0))],0);W+=[w]*m
        L.append((P,Q,W,K))
    return L
def drape(T,TB,m=120,hw=.0610,of=.0050,beta=.735,c0=(-.0180,.5240)):
    """가사: 왼쪽 어깨에서 오른쪽 옆구리로 비스듬히 두르는 넓은 천"""
    u=np.array([np.cos(beta),np.sin(beta),0]);v=np.array([-np.sin(beta),np.cos(beta),0]);a=np.arange(m)/m*2*np.pi;d=np.cos(a)[:,None]*u+np.sin(a)[:,None]*np.array([0,0,1.]);G=[];ws=[-1,-.985,*np.linspace(-.9,.9,15),.985,1]
    for k in ws:G.append(fillring(cast(TB,np.tile(np.array([c0[0],c0[1],ZC])+v*hw*k,(m,1)),d)))
    G=np.array(G)
    for _ in range(3):G=(np.roll(G,1,1)+2*G+np.roll(G,-1,1))/4
    N=np.tile(un(d*[1,1,1])[None],(len(ws),1,1));N=np.array([[TB.near(p)[1] for p in r] for r in G])
    for _ in range(6):N=(np.roll(N,1,1)+2*N+np.roll(N,-1,1))/4
    return G+un(N)*of,un(N),a
def fillring(r):
    k=np.isnan(r[:,0]);n=len(r)
    if k.any():
        x=np.arange(n);g=x[~k]
        for c in range(3):r[k,c]=np.interp(x[k],np.r_[g-n,g,g+n],np.tile(r[g,c],3))
    return r
def monk():
    """승복. 평상 = 여미는 깃의 동방(오버핏 몸판)과 고름, 바지. 장삼 = 넓은 소매의 긴 옷(긴팔 몸판 + 긴 치마)에 가사와 허리 끈"""
    O={};T=exact(mk('오버긴'));TB,TA=armsplit(T)
    # 깃은 장삼처럼 목 뒤를 도는 한 줄(양쪽을 뒷목에서 맞대면 뭉친다)
    L=T.P[T.f[T.neck]];a=np.degrees(np.abs(np.arctan2(L[:,0],L[:,2]-.105)));o=np.argsort(a);I=lambda t,x:float(np.interp(t,a[o],x[o]));r=np.hypot(L[:,0],L[:,2]-.105);TF=full(mk('오버긴'))
    G,N,W=band(TF,nk=[(t,I(t,r)+.0010,I(t,L[:,1])+.0020) for t in(46,66,90,120,150,180)],v=[(.0340,.5970),(.0205,.5710),(.0075,.5470)],lo=[(-.0060,.5230),(-.0210,.4860),(-.0400,.4350),(-.0540,.3800),(-.0600,.3300),(-.0610,.3080)]);O['깃평']=out(join([sheet(G,N,W,.0030)]),TF)
    def inner(T):
        ys=np.linspace(.5980,.5400,12);G=[];N=[]
        for y in ys:
            h=max(.004,.040*(y-.533)/.065);r=[T.at(h*k,y) for k in np.linspace(-1,1,9)];G.append([q for q,_ in r]);N.append([n for _,n in r])
        G,N=np.array(G),np.array(N);return sheet(G,N,[T.wt(x) for x in G.reshape(-1,3)],.0012)
    O['속깃평']=out(join([inner(T)]),T)
    # 고름: 오른쪽 가슴 아래에서 묶어 늘어뜨린 두 가닥
    def tie(T,x,y,l=(.075,.058)):
        L=[]
        for dx,ln in((-.0060,l[0]),(.0070,l[1])):
            X=[T.at(x+dx*np.sin(min(1,k*1.6)*1.57)+.004*np.sin(k*5),y-ln*k)[0] for k in np.linspace(0,1,14)];L.append(ribbon(T,X,.0056,.0050,.0026))
        for s in(1,-1):X=[T.at(x+s*.0165*np.sin(k*np.pi)*(1-.0*k)+s*.003,y+.0075*np.sin(k*2*np.pi)-.002)[0]+T.at(x,y)[1]*.002 for k in np.linspace(0,1,16)];L.append(ribbon(T,X,.0042,.0050,.0026))
        q,n=T.at(x,y);L.append(solid(T,disc(q+n*.0070,n,[(.0052,-.004),(.0066,0),(.0058,.0030),(.0030,.0042)],14),[.7,1,1,1],T.wt(q)));return L
    O['고름평']=out(join(tie(T,-.0700,.4420)),T)
    O.update(robe());return O
def full(T):
    """목·소매 끝 가까운 면까지 다 겉면으로 친다(Tee는 티의 목 접힘을 빼느라 목에서 여덟 고리를 버린다)"""
    T.T=T.I;T.A,T.B,T.C=(T.P[T.I[:,k]] for k in range(3));T.tc=cKDTree((T.A+T.B+T.C)/3);T.outv=np.unique(T.I);T.tv=cKDTree(T.P[T.outv]);return exact(T)
def robeT():
    """장삼(jacket.py 장삼) 겉면: 전체, 몸통"""
    from body import AX
    q=J['outer']['장삼'];p=U(q['p'],'<i2').reshape(-1,3)/16384.;ja=U(q['ja'],'<i2').reshape(-1,4)/16384.;jb=U(q['jb'],'<i2').reshape(-1,4)/16384.;I=U(q['i'],'<u2').reshape(-1,6);I=I[jb[I][:,:,3].max(1)<.3].reshape(-1,3)
    def sub(m):
        t=I[m];u,v=np.unique(t,return_inverse=True);g=lambda k,T_,w,s_:(U(q[k],T_).reshape(-1,w)[u]/s_);T=Tee(dict(p=p[u].ravel(),n=g('n','i1',3,127.).ravel(),i=v.reshape(-1),j=g('j','u1',4,1).astype(int).ravel(),w=g('w','<u2',4,65535.).ravel()));T.g=g('g','u1',1,255.).ravel();return full(T)
    wj=U(q['w'],'<u2').reshape(-1,4)/65535.;aw=(wj*np.isin(U(q['j'],'u1').reshape(-1,4),[5,6,7,8,9,10,11,12,23,24,25,26])).sum(1);I6=I.reshape(-1,6);arm=((aw[I6].mean(1)>.40)&(np.abs(p[I6][:,:,0]).mean(1)>.10)).repeat(2);return sub(np.ones(len(I),bool)),sub(~arm),sub(arm),AX
def loop(T,c,d,of=0,m=150):
    """c에서 d 방향들로 쏘아 만난 고리(펴서 고르게)"""
    G=fillring(cast(T,np.tile(c,(len(d),1)),d))
    for _ in range(4):G=(np.roll(G,1,0)+2*G+np.roll(G,-1,0))/4
    return G
HF=lambda y,z:.0050*sm(.270,.140,y)   # 밑으로 갈수록 장삼에서 더 뜬다: 걸을 때 앞자락이 비틀려 속이 비친다
def stitch(TB):
    """앞 트임을 꿰맨 몸통 겉면: 가사는 트임을 건너 한 장으로 덮는다"""
    PP=TB.P.copy();q_=TB.I.reshape(-1,6);TI=q_[~((np.abs(PP[q_][:,:,0])<.0032)&(PP[q_][:,:,2]>ZC)&(PP[q_][:,:,1]<.540)).all(1)].reshape(-1,3)   # 트임 단의 접힌 면은 뺀다
    c_=np.nonzero((np.abs(PP[:,0])<.0032)&(PP[:,2]>ZC)&(PP[:,1]<.534))[0];l_,r_=c_[PP[c_,0]<=0],c_[PP[c_,0]>0]
    PP[l_,0]=0;PP[r_]=PP[l_[cKDTree(PP[l_,1:]).query(PP[r_,1:])[1]]]
    _,k0,k1=np.unique(np.round(PP*6000).astype(int),axis=0,return_index=True,return_inverse=True);I=k0[k1.ravel()][TI];I=I.reshape(-1,6);I=I[((I[:,[0,3]]!=I[:,[1,4]])&(I[:,[1,4]]!=I[:,[2,5]])&(I[:,[0,3]]!=I[:,[2,5]])).all(1)].reshape(-1,3);u,v=np.unique(I,return_inverse=True);P=PP[u];v=v.reshape(-1,3);N=np.zeros_like(P);fn=np.cross(P[v[:,1]]-P[v[:,0]],P[v[:,2]]-P[v[:,0]])
    for k in range(3):np.add.at(N,v[:,k],fn)
    S_=Tee(dict(p=P.ravel(),n=un(N).ravel(),i=v.ravel(),j=TB.J[u].ravel(),w=TB.W[u].ravel()));S_.g=TB.g[u];return full(S_)
def kasa(T,TB,TA,AX,h=.0066,yb=.1240,ta=.148):
    """가사: 왼 어깨를 덮고 오른쪽 겨드랑이 밑을 지나 정강이까지 몸을 한 바퀴 감싼 큰 천. 장삼 겉면의 면을 그대로 떼어 띄우므로 장삼과 똑같이 움직인다"""
    # 비스듬한 위 가장자리(앞뒤로 같은 선): 깃 바깥을 따라 내려와 오른쪽 겨드랑이 밑으로
    from scipy.interpolate import PchipInterpolator as PI
    yt=PI([-.30,-.14,-.06,0,.020,.040,.054,.064,.4],[.410,.418,.455,.487,.505,.548,.610,.720,1.8])
    aw=np.zeros(len(T.P));np.add.at(aw,np.arange(len(T.P)).repeat(4),(T.W*np.isin(T.J,[5,6,7,8,9,10,11,12,23,24,25,26])).ravel())
    def F(p,arm=None):   # 소매 면은 팔을 따라 ta까지, 몸통 면은 비스듬한 선 밑에서 밑단까지
        f=(yt(p[:,0])-p[:,1])*.72;a_=arm;g_=np.where(p[:,1]>.585,np.hypot(p[:,0],p[:,2]-.105)-.0890,1.);return np.where(a_,np.minimum(f,ta-AX.q(np.abs(p))[0]),np.minimum(np.minimum(f,g_),p[:,1]-yb))
    PP=T.P;_,k0,k1=np.unique(np.round(PP*6000).astype(int),axis=0,return_index=True,return_inverse=True);I=k0[k1.ravel()][T.I].reshape(-1,6);cm=PP[I].mean(1);am=(aw[T.I].reshape(-1,6).mean(1)>.40)&(np.abs(cm[:,0])>.10);k_=(F(cm,am)>0)&~(am&(cm[:,0]<0));I=I[k_];us,iv=np.unique(I,return_inverse=True);P=PP[us].copy();va=np.zeros(len(PP),bool);va[I[am[k_]].ravel()]=1;va[I[~am[k_]].ravel()]=0;va=va[us];nr=lambda i,x:(TA if va[i] else TB).near(x)
    F_=F;F=lambda p,a=None:F_(p,va[R] if a is None else a);Q=iv.reshape(-1,6);qs=[]
    # 두 세모 → 네모
    for a in Q:
        x,y=a[:3],a[3:];s_=[v for v in x if v in y];o=[v for v in x if v not in y];e=[v for v in y if v not in x]
        
        if len(s_)!=2 or len(o)!=1:continue   # 꿰매면서 납작해진 면
        if len({*x,*y})<4:continue
        k=list(x).index(o[0]);qs.append([x[k],x[(k+1)%3],e[0],x[(k+2)%3]])
    ed={}
    for f in qs:
        for i in range(4):ed[(f[i],f[(i+1)%4])]=1
    rim={a:b for (a,b) in ed if (b,a) not in ed};R=np.array(sorted({*rim,*rim.values()}))
    for _ in range(6):   # 가장자리 점을 자르는 선 위로
        e=1e-4;f0=F(P[R]);g=np.stack([(F(P[R]+e*v)-F(P[R]-e*v))/(2*e) for v in np.eye(3)],1);P[R]-=g*(f0/np.maximum((g*g).sum(1),1e-6))[:,None]*.8
        P[R]=[nr(i,P[i])[0] for i in R]
    ad=[set() for _ in P]
    for f in qs:
        for i in range(4):ad[f[i]].add(f[(i+1)%4]);ad[f[(i+1)%4]].add(f[i])
    rs=set(R.tolist());nr_=sorted({j for r in R for j in ad[r]}-rs)
    for _ in range(3):   # 가장자리 옆 칸을 고르게
        q={i:np.mean([P[j] for j in ad[i]],0)*.5+P[i]*.5 for i in nr_}
        for i,v in q.items():P[i]=nr(i,v)[0]
    for _ in range(3):   # 가장자리를 따라 고르게
        q={a:(P[a]*2+P[b])/3 for a,b in rim.items()};pv={b:a for a,b in rim.items()}
        q={a:(P[pv[a]]+2*P[a]+P[b])/4 for a,b in rim.items() if a in pv}
        for i,v in q.items():P[i]=v
    N=np.array([nr(i,x)[1] for i,x in enumerate(P)]);W=[(TA if va[i] else TB).wt(x) for i,x in enumerate(P)]
    for _ in range(3):N=un(np.array([N[i]+sum(N[j] for j in ad[i])/len(ad[i]) for i in range(len(N))]))
    V=list(P+N*(.0010+(h+HF(P[:,1],P[:,2])-.0010)*low(P))[:,None]);K=[.92 if i in rs else 1. for i in range(len(P))];o=len(V);ix={r:o+i for i,r in enumerate(R)}
    for r in R:V.append(P[r]+N[r]*.0004);W.append(W[r]);K.append(.62)
    for a,b in rim.items():qs.append([b,a,ix[a],ix[b]])
    ga=[(TA if va[i] else TB).ga(P[i]) for i in range(len(P))];ga+=[ga[r] for r in R]
    return np.array(V),qs,W,K,yt,type('G',(),dict(P=T.P,g=T.g,it=iter(ga),ga=lambda s,x:next(s.it)))()
def band(T,wd=.0330,nk=None,v=None,lo=None):
    """큰 옷의 깃: 오른쪽 앞에서 목 뒤를 돌아 왼쪽 앞, 오른쪽 허리까지 이음새 없는 한 줄. 안쪽 가장자리가 앞 트임과 목둘레 끝을 덮는다"""
    from scipy.interpolate import PchipInterpolator as PI
    R=lambda th,r,y:(np.sin(np.deg2rad(th))*r,y,.105+np.cos(np.deg2rad(th))*r)
    nk=nk or [(46,.0700,.6240),(66,.0745,.6355),(90,.0795,.6440),(120,.0825,.6450),(150,.0795,.6400),(180,.0760,.6385)]
    fr=lambda sd,pts:[T.at(x*sd,y)[0]+[0,0,.002] for x,y in pts]
    v=v or [(.0325,.6060),(.0190,.5790),(.0060,.5520)];lo=lo or [(-.0060,.5250),(-.0210,.4900),(-.0370,.4450),(-.0500,.3900),(-.0560,.3400),(-.0575,.2950)]
    A=fr(-1,[(-.0190,.5060),(-.0070,.5250)]+v[::-1])+[np.array(R(-t,r,y)) for t,r,y in nk]+[np.array(R(t,r,y)) for t,r,y in nk[-2::-1]]+fr(1,v+lo)
    A=np.array(A);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))];m=150;X=np.stack([PI(s,A[:,k])(np.linspace(0,s[-1],m)) for k in range(3)],1)
    for _ in range(14):X[1:-1]=(X[:-2]+2*X[1:-1]+X[2:])/4
    t=un(np.gradient(X,axis=0));u=np.linspace(0,1,m)
    out_=un(np.stack([X[:,0],0*u,X[:,2]-.105],1));bk=sm(.150,.105,X[:,2])[:,None];n=un(np.array([0,.25,1.])*(1-bk)+(out_*.62+np.array([0,.78,0]))*bk)   # 겉면 방향의 큰 흐름
    for _ in range(12):n[1:-1]=(n[:-2]+2*n[1:-1]+n[2:])/4
    b=un(np.cross(n,t));b*=np.sign((b*np.where(X[:,2:]>.15,[1.,-.4,0],out_*.6-[0,.8,0])).sum(1)*np.where(X[:,2]>.15,np.where(u>.5,1,-1),1))[:,None]
    for _ in range(12):b[1:-1]=un(b[:-2]+2*b[1:-1]+b[2:])
    of=.0006+.0030*sm(.30,.55,u);ks=[0,.03,.14,.34,.56,.78,.97,1.];G=np.array([X+b*wd*k for k in ks]);M=np.zeros_like(G)
    def hug(g):
        for a,k in enumerate(ks):
            for i in range(m):
                q,nn=T.near(g[a,i]);nn=nn*np.sign(nn@n[i]+1e-9);h=(g[a,i]-q)@nn;M[a,i]=nn;w=sm(.10,.40,k);g[a,i]+=n[i]*np.clip((of[i]-h)*w+max(0,of[i]*.5-h)*(1-w),-.02,.02)
        return g
    for it in range(6):
        G=hug(G)
        for _ in range(5):G[:,1:-1]=(G[:,:-2]+2*G[:,1:-1]+G[:,2:])/4
        G[2:-2]=(G[1:-3]+2*G[2:-2]+G[3:-1])/4
    N=np.cross(np.gradient(G,axis=0),np.gradient(G,axis=1));N=un(N);N*=np.sign((N*n[None]).sum(2))[...,None]
    return G,N,[T.wt(x) for x in G.reshape(-1,3)]
BN={}
def low(P):   # 1 = 제 높이, 0 = 깃 밑
    P=np.atleast_2d(P);d=BN['t'].query(P)[0];return 1-(1-sm(.006,.026,d))*sm(.512,.540,P[:,1])*sm(-.005,.012,P[:,0])
def robe():
    """장삼(큰 옷)에 얹는 조각: 넓은 동정 깃, 앞섶, 가사"""
    O={};T0=exact(mk('긴팔티'));T,TB,TA,AX=robeT()
    G,N,W=band(T);O['장삼깃']=out(join([sheet(G,N,W,.0030)]),T);e=int(np.nonzero(G[3,:,1]>.460)[0].max())+1;W_=np.array(W).reshape(G.shape[0],G.shape[1],-1)[:,:e].reshape(-1,27);O['가사깃']=out(join([sheet(G[:,:e],N[:,:e],W_,.0030)]),T)   # 가사 밑으로 들어간 끝은 자른다
    # 가사는 깃 밑으로 들어간다: 왼쪽 깃에 가까운 윗자리에서는 낮게 깔린다
    c=np.array(G)[2:6].reshape(-1,3);c=c[(c[:,0]>.012)&(c[:,1]>.520)];BN['t']=cKDTree(c)
    TB,T=stitch(TB),stitch(T)
    X=np.array([TB.at(-.0060,y)[0] for y in np.linspace(.5000,.0905,46)]);X[:,0]=-.0055;O['장삼섶']=out(join([ribbon(T,X,.0085,.0004,.0016)]),T)
    V,Q,W,K,yt,TG=kasa(T,TB,TA,AX);O['가사']=out(join([(V,Q,W,K)]),TG)
    # 조각보: 세로 조각선 여덟, 칸마다 어긋난 가로선, 두른 단(위·아래), 왼쪽 앞에서 겹치는 끝단
    h=lambda q:.0006+(.0054+HF(q[1],q[2]))*low(q)[0];L=[];M=[];yb=.1240
    def ring(a,y):
        for d in(0,.02,-.02,.05,-.05,.1,-.1):
            q=cast(TB,np.array([[0,y,ZC]]),np.array([[np.sin(a+d),0,np.cos(a+d)]]))[0]
            if q[0]==q[0]:return q
        raise ValueError((a,y))
    def top(a):
        y=.40
        lim=.432 if abs(np.sin(a))>.55 else .585
        for _ in range(30):q=ring(a,min(y,lim));y+=.5*(float(yt(q[0]))-y)
        return min(y,lim+.012)
    A_=np.deg2rad([-158,-118,-78,-40,-8,64,104,142]);Y_=[top(a) for a in A_]
    for a,y in zip(A_,Y_):L.append(ribbon(TB,[ring(a,v) for v in np.linspace(y-.014,yb+.020,30)],.0021,h,.0014))
    for i in range(8):
        a0,a1=A_[i],A_[(i+1)%8]+(2*np.pi if i==7 else 0)
        for y in((.205,.315,.425) if i%2 else (.255,.368,.470)):
            if y>min(top(a0),top(a1),.44 if i in(1,2,5,6) else 1)-.022:continue
            L.append(ribbon(TB,[ring(a,y) for a in np.linspace(a0,a1,14)],.0021,h,.0014))
    b_=np.linspace(0,2*np.pi,90);L.append(ribbon(TB,[ring(a,yb+.020) for a in b_],.0021,h,.0014))
    a=np.deg2rad(27);M.append(ribbon(TB,[ring(a,v) for v in np.linspace(top(a)-.006,yb+.0015,34)],.0100,h,.0030))
    X=[]   # 위 단: 왼쪽 깃 밑에서 앞을 지나 오른쪽 겨드랑이 밑을 돌아 뒤까지 끊김 없이
    for s_ in(1,-1):
        for x in np.linspace(.0560,-.1150,46)[::s_]:q,_=TB.at(x,float(yt(x))-.0085,s_<0);q[0]=x;X.append(q)
        if s_>0:
            a0=np.arctan2(X[-1][0],X[-1][2]-ZC)
            for a in np.linspace(a0,-np.pi-a0,26)[1:-1]:
                y=.41
                for _ in range(12):q=ring(a,y);y+=.6*(float(yt(q[0]))-.0085-y)
                X.append(ring(a,y))
    X=np.array(X);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];X=np.stack([np.interp(np.linspace(0,s[-1],130),s,X[:,k]) for k in range(3)],1)
    for _ in range(4):X[1:-1]=(X[:-2]+2*X[1:-1]+X[2:])/4
    M.append(ribbon(TB,X,.0078,h,.0024))
    O['가사줄']=out(join(L),TB);O['가사단']=out(join(M),TB)
    q,n=TB.at(.0560,.5180);n=un(n);r_=[(.0150,.004),(.0168,.0062),(.0150,.0090),(.0112,.0090),(.0096,.0066),(.0112,.0046)];t=np.arange(26)/26*2*np.pi;ux=un(np.cross([0,1.,0],n));uy=np.cross(n,ux);k=len(r_);P=np.vstack([q+n*(h_+.0050)+np.outer(np.cos(t)*r,ux)+np.outer(np.sin(t)*r,uy) for r,h_ in r_]);Q=[[i*26+b,i*26+(b+1)%26,((i+1)%k)*26+(b+1)%26,((i+1)%k)*26+b] for i in range(k) for b in range(26)];g=Q[2*26];nn=np.cross(P[g[2]]-P[g[0]],P[g[3]]-P[g[1]])
    if nn@n<0:Q=[g[::-1] for g in Q]
    O['가사고리']=out(join([(P,Q,[TB.wt(q)]*len(P),[1]*len(P))]),TB)
    return O
from scipy.ndimage import gaussian_filter1d
def ourtie(T,V,VB):
    """코디 창의 넥타이(바짝 맨 것)를 그대로 가져와 상의의 V 안에서만 보이게 한다: 뒷면이 닿던 자리를 상의 속셔츠 겉으로 옮기고, V 밖은 버리고, 가장자리는 검깃 밑으로 눕힌다"""
    q=J['tie']['넥타이'];P=U(q['p'],'<i2').reshape(-1,3)/16384.;P=P.copy();I=U(q['i'],'<u2').reshape(-1,6);yy=np.linspace(P[:,1].min(),P[:,1].max(),40);b=np.array([P[abs(P[:,1]-y)<.009,2].min() for y in yy]);b=gaussian_filter1d(b,1.5);Vv=lambda y:V(y) if y<.585 else .09
    c=P[I].mean(1);I=I[(np.abs(c[:,0])<np.array([Vv(y)+.0075 for y in c[:,1]]))&(c[:,1]>VB-.004)]
    for i in np.unique(I):
        x,y,z=P[i];h=max(0,z-np.interp(y,yy,b));s_=np.array([x,y,np.mean([T.at(x*f,y+d)[0][2] for f in(-1,1) for d in(-.006,0,.006)])]);k=1-sm(-.0050,.0010,abs(x)-Vv(y));k=min(k,sm(VB-.002,VB+.016,y));P[i]=s_+np.array([0,0,1])*(.0022*(1-k)+(.0046-.0016*sm(.565,.580,y)+min(h,.016))*k)
    u,m=np.unique(I,return_inverse=True);m=m.reshape(-1,6);p=P[u];N=np.zeros_like(p);t=m.reshape(-1,3);fn=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]])
    for k in range(3):np.add.at(N,t[:,k],fn)
    g=lambda k,ty,w:U(q[k],ty).reshape(-1,w)[u];return dict(p=b64(np.round(p.ravel()*16384),'<i2'),n=b64(np.round(un(N)*127).ravel(),'i1'),j=b64(g('j','u1',4).ravel(),'u1'),w=b64(g('w','u1',4).ravel(),'u1'),i=b64(m.ravel(),'<u2'),k=b64(g('k','u1',1).ravel(),'u1'),g=b64(g('g','u1',1).ravel(),'u1'))
def studs(T,pts,r=.0064,of=.0030):
    L=[]
    for x,y in pts:q,n=T.at(x,y);L.append(solid(T,disc(q+n*of,n,[(r*.94,-.0016),(r,.0004),(r*.86,.0021),(r*.40,.0029)],16),[.7,1,1,1],T.wt(q)))
    return L
def wheel(T,x,y,r=.0125,of=.0022):
    """철도 표지: 바퀴 테와 살 여섯, 가운데 축"""
    c,n=T.at(x,y);n=un(n);ux=un(np.cross([0,1.,0],n));uy=np.cross(n,ux);w=T.wt(c);t=np.arange(30)/30*2*np.pi;L=[];pr=[(-.0016,-.0012),(-.0018,.0010),(-.0006,.0024),(.0010,.0024),(.0018,.0008),(.0016,-.0012)]
    P=np.vstack([c+n*(of+h)+np.outer(np.cos(t)*(r+d),ux)+np.outer(np.sin(t)*(r+d),uy) for d,h in pr]);k=len(pr);Q=[[i*30+b,i*30+(b+1)%30,((i+1)%k)*30+(b+1)%30,((i+1)%k)*30+b] for i in range(k) for b in range(30)];g=Q[2*30];nn=np.cross(P[g[2]]-P[g[0]],P[g[3]]-P[g[1]])
    if nn@n<0:Q=[g[::-1] for g in Q]
    L.append((P,Q,[w]*len(P),[1]*len(P)))
    for i in range(6):
        a=i*np.pi/3+np.pi/6;d=np.cos(a)*ux+np.sin(a)*uy;X=np.array([c+n*(of+.0006)+d*q for q in(.0020,r*.5,r-.0006)]);L.append(solid(T,ends(pipe(X,.0010,6),X,.001),[1]*5,w))
    L.append(solid(T,disc(c+n*of,n,[(.0034,-.001),(.0036,.0010),(.0028,.0024),(.0012,.0028)],14),[.7,1,1,1],w));return L
def station():
    """역무원 제복(2027-01-01). 정복 = 오버핏 몸판의 두 줄 단추 상의(흰 셔츠와 넥타이, 검깃, 견장, 소매 금줄, 바퀴 표지). 여름 = 반팔 흰 셔츠와 넥타이, 견장"""
    T=exact(mk('오버긴'));TB,TA=armsplit(T);O={};VB=.4960;V=lambda y:max(.0008,.0385*max(0,(y-VB)/(.598-VB))**.92)
    G=[];N=[]
    for y in np.linspace(.6100,VB-.002,18):r=[T.at(x*(V(y)+.0060+.0100*sm(.580,.600,y)),y) for x in np.linspace(-1,1,11)];G.append([q for q,_ in r]);N.append([n for _,n in r])
    G,N=np.array(G),np.array(N);O['흰속']=out(join([sheet(G,N,[T.wt(x) for x in G.reshape(-1,3)],.0010)]),T);O['깃흰']=out(S['collar'](T,S['col']),T);O['타이']=ourtie(T,V,VB)
    yo,xo=[VB-.002,.5180,.5400,.5530,.5600,.5680,.5840,.5990],[.0040,.0330,.0590,.0790,.0745,.0665,.0600,.0530];L=[]
    for s,of in((-1,.0004),(1,.0014)):
        G=[];N=[]
        for y in np.r_[np.linspace(.5990,.5700,8),.5640,.5600,.5565,.5530,np.linspace(.5480,VB-.002,14)]:
            a,b=V(y),max(V(y)+.0030,np.interp(y,yo,xo));r=[TB.at(s*(a+(b-a)*k),y) for k in(0,.04,.2,.4,.6,.8,.96,1)];G.append([q for q,_ in r]);N.append([n for _,n in r])
        G,N=np.array(G),np.array(N)
        for _ in range(3):N[1:-1]=(N[:-2]+2*N[1:-1]+N[2:])/4
        N=un(N);of=of-.0050*sm(.572,.584,G[...,1:2]);L.append(sheet(G+N*of,N,[TB.wt(x) for x in G.reshape(-1,3)],.0050))
    O['검깃']=out(join(L),T)
    P=np.array([(.0020,VB),(.0200,.4870),(.0400,.4700),(.0480,.4460),(.0490,.4000),(.0490,.3140)]);l=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
    from scipy.interpolate import PchipInterpolator as PI
    v=np.linspace(0,l[-1],40);O['여밈']=out(join([ribbon(TB,[TB.at(x,y)[0] for x,y in zip(PI(l,P[:,0])(v),PI(l,P[:,1])(v))],.0011,.0002,.0012)]),T)
    O['금단추']=out(join(studs(TB,[(s*.0270,y) for y in(.4560,.4110,.3660) for s in(1,-1)])),T);O['견장']=out(join([strap(T,s,x0=.0900,x1=.1340) for s in(1,-1)]),T);E=[]
    for s in(1,-1):q,n=topAt(T,s*.1000,.0960);E.append(solid(T,disc(q+n*.0054,n,[(.0044,-.001),(.0046,.0006),(.0038,.0018),(.0016,.0022)],14),[.7,1,1,1]))
    O['장식']=out(join(E+wheel(TB,.0870,.5180)),T);O['뚜껑']=out(join([patch(TB,s*.0820,.3560,.0500,.0170,th=.0044,rd=.24) for s in(1,-1)]),T);O['이름표']=out(join([patch(TB,-.0870,.5130,.0360,.0115,th=.0030,rd=.2,rt=.2,nu=9,nv=9)]),T)
    O['금줄']=out(join(sleeve(TA,.1450,.1495,.0022)+sleeve(TA,.1545,.1590,.0022)),T)
    T=mk('반팔티');pl,bt=S['front'](T,dict(S['fr'],by=[.553,.500,.447],br=.0076,hw=.0120));O['깃여']=out(S['collar'](T,S['col']),T);O['앞단여']=out(pl,T);O['소매단여']=out(S['cuffs'](T,dict(nt=40,w=.0170,out=.0036,tube=(.0970,.0386,.0414))),T);T=exact(T);
    O['견장여']=out(join([strap(T,s,x0=.0900,x1=.1340) for s in(1,-1)]),T);E=[]
    for s in(1,-1):q,n=topAt(T,s*.1000,.0960);E.append(solid(T,disc(q+n*.0054,n,[(.0044,-.001),(.0046,.0006),(.0038,.0018),(.0016,.0022)],14),[.7,1,1,1]))
    O['장식여']=out(join(E+wheel(T,.0640,.5150,.0110)),T);O['주머니여']=out(join([patch(T,.0640,.4760,.0400,.0400,rd=.28,band=.0085)]),T);O['이름표여']=out(join([patch(T,-.0620,.5100,.0360,.0120,th=.0030,rd=.2,rt=.2,nu=9,nv=9)]),T);return O
def pantw(k='jeans'):
    """스트레이트진의 무게(반쪽 자료라 좌우를 뒤집어 읽는다): 허리 아래는 바지와 한 몸으로 움직여야 숙일 때 벌어지지 않는다"""
    q=J['n2']['pants'][k];p=U(q['p'],'<i2').reshape(-1,3)/65536.;w=U(q['w'],'u1').reshape(-1,4)/255.;j=U(q['j'],'u1').reshape(-1,4);W=np.zeros((len(p),27));np.add.at(W,(np.arange(len(p))[:,None],j),w);W/=W.sum(1)[:,None];K=cKDTree(p);mr=np.arange(27);mr[[13,14,15,16,17,18]]=[16,17,18,13,14,15]
    def f(x):
        s=x[0]<0;d,i=K.query([abs(x[0]),x[1],x[2]],8);k=1/(d+.004)**2;r=(W[i]*k[:,None]).sum(0)/k.sum();return r[mr] if s else r
    return f
def scarf(T,TB,dr0=0.,dy0=0.):
    """목에 두른 스카프. dr0만큼 목에 붙이고(칼라가 없을 때) dy0만큼 내린다"""
    # 스카프: 칼라 밑을 두른 둥근 띠, 매듭, 짧은 두 자락
    L=T.P[T.f[T.neck]];c=np.array([0,.105]);a=np.arctan2(L[:,0],L[:,2]-c[1]);r=np.hypot(L[:,0],L[:,2]-c[1]);o=np.argsort(a);a,r,y=a[o],r[o],L[o,1];th=np.arange(88)/88*2*np.pi-np.pi;I=lambda q:np.interp(th,np.r_[a[-1]-2*np.pi,a,a[0]+2*np.pi],np.r_[q[-1],q,q[0]]);r,y=I(r),I(y)
    for _ in range(14):r=(np.roll(r,1)+2*r+np.roll(r,-1))/4;y=(np.roll(y,1)+2*y+np.roll(y,-1))/4
    yF,yB=y[44],y[0];y=np.minimum(y,yB+.0062)   # 옆이 뾰족하지 않게
    for _ in range(20):y=(np.roll(y,1)+2*y+np.roll(y,-1))/4
    f=np.exp(-(th/.55)**2);R=[]
    for q,(dr,dy) in enumerate(((.0085,-.0090),(.0170,-.0135),(.0265,-.0085),(.0290,.0010),(.0255,.0090),(.0175,.0120),(.0085,.0080))):R.append(np.stack([np.sin(th)*(r+dr-dr0),y+dy+.0050-.0030*f-dy0,c[1]+np.cos(th)*(r+dr-dr0)],1))
    m=88;Pp=np.vstack(R);n=len(R);Q=[[i*m+j,i*m+(j+1)%m,((i+1)%n)*m+(j+1)%m,((i+1)%n)*m+j] for i in range(n) for j in range(m)];w=[T.wt(np.array([np.sin(t)*b,q,c[1]+np.cos(t)*b])) for t,b,q in zip(th,r,y)]
    nn=np.cross(Pp[Q[2*m+5][2]]-Pp[Q[2*m+5][0]],Pp[Q[2*m+5][3]]-Pp[Q[2*m+5][1]])
    if nn@(Pp[2*m+5]*[1,0,1]-[0,0,c[1]])<0:Q=[q[::-1] for q in Q]
    K=[(Pp,Q,w*n,[1.]*len(Pp))];ky=yF-.0075-dy0;q0,nq=TB.at(0,ky-.0015);nq=un(nq);kc=np.array([0,ky,c[1]+r[44]+.0262-dr0]);   # 매듭은 띠 앞 아래에 물린다(떠 있으면 비스듬히 볼 때 떨어져 보인다)
    kn=un(nq*[0,1,1]);ux=np.array([1.,0,0]);uy=np.cross(kn,ux)
    R=[]
    for h,q in((-.0150,.70),(-.0070,.96),(.0010,1.),(.0070,.86),(.0108,.52)):R.append(np.array([kc+kn*h+ux*np.sign(np.cos(t))*abs(np.cos(t))**.8*.0180*q*(1-.12*np.sin(t))+uy*np.sign(np.sin(t))*abs(np.sin(t))**.8*.0150*q for t in np.arange(20)/20*2*np.pi]))
    K.append(solid(T,R,[.7,.95,1,1,1],T.wt(q0)))
    for s in(1,-1):   # 자락: 매듭 밑에서 벌어지며 끝이 넓다
        ys=np.linspace(0,1,13);G=[];N=[]
        for k in ys:
            y_=ky-.0050-.0700*k;x_=s*(.0065+.0235*k);hw=.0085+.0140*k;row=[TB.at(x_+hw*u+0*s,y_-.0050*s*u*k) for u in(-1,-.88,-.4,0,.4,.88,1)];G.append([q+n*(.0085*(1-k)+.0014+.0010*(s>0)) for q,n in row]);N.append([n for _,n in row])
        G,N=np.array(G),np.array(N)
        for _ in range(3):N[1:-1]=(N[:-2]+2*N[1:-1]+N[2:])/4
        N=un(N);K.append(sheet(G,N,[TB.wt(x) for x in G.reshape(-1,3)],.0030))
    return out(join(K),T)
def chef():
    """요리사복(2027-01-01). 오버핏 몸판의 두 줄 단추 흰 상의: 스탠드칼라, 한쪽으로 넘긴 앞섶, 접은 소매, 목에 맨 스카프. 앞치마는 있는 허리 앞치마를 두른다(char.js)"""
    T=exact(mk('오버긴'));TB,TA=armsplit(T);O={};O['칼라']=out(join([stand(T,.0190)]),T)
    from scipy.interpolate import PchipInterpolator as PI
    P=np.array([(.0060,.6010),(.0300,.5860),(.0480,.5640),(.0530,.5300),(.0530,.4200),(.0530,.3140)]);l=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];v=np.linspace(0,l[-1],56)
    X=np.array([TB.at(x,y)[0] for x,y in zip(PI(l,P[:,0])(v),PI(l,P[:,1])(v))])
    for n,g in(('앞섶',X[:,1]>.3740),('밑섶',X[:,1]<.3800)):O[n]=out(join([ribbon(TB,X[g],.0016,.0006,.0018)]),T)   # 밑섶은 앞치마를 두르면 그리지 않는다
    O['단추']=out(join(studs(TB,[(s*.0330,y) for y in(.4980,.4660,.4340,.4020) for s in(1,-1)],r=.0068)),T)
    O['소매단']=out(S['cuffs'](T,dict(nt=44,w=.0210,out=.0046,tube=(.1690,.0412,.0420))),T);O['소매줄']=out(join(sleeve(TA,.1490,.1520,.0062)),T)
    O['스카프']=scarf(T,TB,-.0012,-.0012);return O
RF={'반팔티':[('간호사복','소매단'),('환자복','소매단반'),('경찰복','소매단'),('경찰복','견장'),('경찰복','부대표'),('경찰복','부대구름'),('역무원복','소매단여'),('역무원복','견장여'),('셔츠/반팔셔츠','소매단')],'긴팔티':[('환자복','소매단')],'오버긴':[('방화복','소매끝'),('역무원복','견장'),('역무원복','금줄'),('요리사복','소매단'),('요리사복','소매줄')]}   # 오버반 소매단은 build.py가 rigid로 맞춘다
def refit(J_):
    """소매단·견장의 무게를 바로 밑 천에서 그대로 받는다(2027-01-01): 여러 점을 섞어 받던 무게는 팔을 들면 소매가 단 밖으로 밀려 나와 살처럼 보였고(사용자), 견장이 어깨에 묻혔다"""
    for k,L in RF.items():
        T=exact(mk(k));TA=armsplit(T,k)[1]
        for o,n in L:
            q=(J_['shirt2'][o[3:]] if o.startswith('셔츠/') else J_['one'].get(o,{})).get(n)
            if not q:continue
            P=U(q['p'],'<i2').reshape(-1,3)/16384.;S_=T if '견장' in n else TA;W=np.array([S_.wt(p) for p in P]);j=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,j,1);w/=w.sum(1)[:,None];w=np.round(w*255).astype(int);w[:,0]+=255-w.sum(1);q['j']=b64(j.ravel(),'u1');q['w']=b64(w.ravel(),'u1')
            if 'g' in q:q['g']=b64(np.round(np.array([S_.ga(p) for p in P])*255),'u1')
MK={'요리사복':chef,'역무원복':station,'승복':monk,'방화복':fire,'간호사복':nurse,'환자복':patient,'경찰복':police,'경찰점퍼':jumper}
if __name__=='__main__':
    one=J.get('one',{})
    for k,f in MK.items():
        if NM and k not in NM:continue
        one[k]=f();print(k,{a:len(U(b['i'],'<u2'))//6 for a,b in one[k].items()})
    J=json.load(open(GJ));J['one']=one;refit(J);json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'))
