"""한벌옷(직업복, 2026-12-31~): 윗옷 몸판·치마·바지는 있는 것을 쓰고, 옷마다 다른 깃·앞단·소매단·주머니·띠 같은 조각만 여기서 짓는다. 결과: n1game.json의 one[옷][조각].
   깃·앞단·소매단은 셔츠의 함수(n1/shirt2/build.py)를 값만 바꿔 쓴다. 게임에서는 char.js ONE이 어느 조각에 어느 색을 칠할지 정한다. 실행: python3 onep.py [옷 이름…]. 모두 사각형."""
import numpy as np,json,sys,os,base64
from scipy.spatial import cKDTree
H=os.path.dirname(os.path.abspath(__file__));GJ=H+'/../n1game.json';NM=sys.argv[1:];sys.path.insert(0,H)
J=json.load(open(GJ));U=lambda s,t:np.frombuffer(base64.b64decode(s),t)
def tee(k):q=J['n2']['tops'][k];return dict(p=(U(q['p'],'<i2')/16384.).tolist(),n=(U(q['n'],'i1')/127.).tolist(),j=U(q['j'],'u1').tolist(),w=(U(q['w'],'u1')/255.).tolist(),i=U(q['i'],'<u2').tolist(),g=(U(q['g'],'u1')/255.).tolist())
D={k:tee(k) for k in('반팔티','긴팔티')};json.dump(D,open('/tmp/onetees.json','w'))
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
    us=np.r_[-1,-.97,np.linspace(-.9,.9,nu-4),.97,1];vs=np.r_[0,.03,np.linspace(.09,.91,nv-4),.97,1];G=[];K=[];r=lambda f:max(1e-6,f*w)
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
def emblem(T,x,y,s=1.,th=.0022,of=.0030,back=0,n=56):
    """둥근 원들을 합친 납작한 구름. 옷 겉면을 따라 붙는다"""
    t=np.arange(n)/n*2*np.pi;c0=np.array([-.0002,-.0002]);B=[]
    for a in t:
        d=np.array([np.cos(a),np.sin(a)]);r=0
        for cx,cy,q in CLOUD:e=np.array([cx,cy])-c0;b=e@d;D=b*b-(e@e-q*q);r=max(r,b+np.sqrt(D)) if D>0 else r
        B.append(c0+d*r)
    B=np.array(B);B[:,1]=np.maximum(B[:,1],-.0078);R=[]
    for k,h in((1.,-.0006),(1.,.0007),(.90,.0016),(.6,.0020),(.25,.0021)):
        g=[]
        for bx,by in B*k*s:q,m=T.at(x+bx,y+by,back);g.append(q+m*(of+h*th/.0020))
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
MK={'간호사복':nurse,'환자복':patient,'경찰복':police,'경찰점퍼':jumper}
if __name__=='__main__':
    one=J.get('one',{})
    for k,f in MK.items():
        if NM and k not in NM:continue
        one[k]=f();print(k,{a:len(U(b['i'],'<u2'))//6 for a,b in one[k].items()})
    J=json.load(open(GJ));J['one']=one;json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'))
