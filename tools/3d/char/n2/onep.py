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
def out(b,T):   # build.py의 pack 결과(목록) → 게임 자료
    P=np.array(b['p']).reshape(-1,3);d,j=cKDTree(T.P).query(P,4);w=1/(d+.004)**2;g=(T.g[j]*w).sum(1)/w.sum(1)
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
MK={'간호사복':nurse,'환자복':patient}
if __name__=='__main__':
    one=J.get('one',{})
    for k,f in MK.items():
        if NM and k not in NM:continue
        one[k]=f();print(k,{a:len(U(b['i'],'<u2'))//6 for a,b in one[k].items()})
    J=json.load(open(GJ));J['one']=one;json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'))
