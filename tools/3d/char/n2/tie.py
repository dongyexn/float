"""넥타이·나비넥타이(2026-12-27): 셔츠 위에 매는 액세서리. 셔츠 앞면을 따라가고, 매듭·나비는 목 앞 한 무게로 통째로 움직인다.
   '○○'는 잠근 셔츠, '○○|o'는 깃을 푼 오버핏 셔츠에 느슨하게 맨 것(매듭이 V 아래에 걸리고 목끈이 깃 밑으로 올라간다). 셔츠 모양은 넥타이를 매도 바뀌지 않는다.
   결과: n1game.json의 tie. 실행: python3 tie.py (pack.py·shirt2/build.py 뒤). 모두 사각형."""
import numpy as np,json,base64
from scipy.interpolate import LinearNDInterpolator,PchipInterpolator as PI
from scipy.spatial import cKDTree
from knit import part,GJ,sm
from jacket import cloth,U
import weights as WT
J=json.load(open(GJ));q_=J['n2']['body'];bx=U(q_['p'],'<i2').reshape(-1,3)/16384.;bm=bx[:,0]>=-1e-5;WT.GB.update(X=bx[bm],N=(U(q_['n'],'i1').reshape(-1,3)/127.)[bm],g=(U(q_['g'],'u1')/255.)[bm])
class Shirt:
    def __init__(s,top,sh,dy):
        P,N,W,_,_=cloth(J['n2']['tops'][top]);m=(N[:,2]>.25)&(np.abs(P[:,0])<.10)&(P[:,1]>.30);s.P=P[m];s.f=LinearNDInterpolator(P[m][:,:2],P[m][:,2]);s.t=cKDTree(P[m]);s.W=W[m];s.dy=dy;s.loose=dy>0
        c=J['shirt2'][sh]['깃'];C=U(c['p'],'<i2').reshape(-1,3)/16384.;n=U(c['n'],'i1').reshape(-1,3)/127.;k=(n[:,2]>.15)&(C[:,2]>.13);s.C=s.CT=cKDTree(C[k][:,:2]);s.Cz=C[k][:,2];s.leaf(C);s.NK=s.wt(np.array([[x,.580-dy,.195] for x in(0,.012,-.012)])).mean(0)
    def leaf(s,C):
        """깃 잎 앞 모서리(shirt2/build.py collar의 줄 순서 그대로: 열마다 16점, 4~12가 겉면). 높이 y에서 두 깃이 벌어진 반폭과 그 자리의 잎 겉면 높이"""
        G=C[:55*16].reshape(55,16,3)[1:-1,4:13];e=G[0] if G[0,4,0]>0 else G[-1];o=e[:,1].argsort();e=e[o];s.edge=e
        s.op=lambda y:float(np.interp(y,e[:,1],np.abs(e[:,0])));s.ez=lambda y:float(np.interp(y,e[:,1],e[:,2]));s.top=e[-1]
    def z(s,x,y):return float(s.f(x,np.clip(y,.358,.590 if not s.loose else .575)))
    def zc(s,x,y):   # 셔츠나 깃 중 앞에 있는 면
        d,i=s.C.query([x,y],4);return max(s.z(x,y),float(s.Cz[i].max()) if d[0]<.005 else 0)
    def wt(s,p,n=8):d,i=s.t.query(p,n);w=1/(d+.003)**2;w/=w.sum(1)[:,None];return (s.W[i]*w[...,None]).sum(1)
def loft(R,K):
    """고리들(줄 × 둘레)을 잇고 양 끝을 사각형 줄로 막는다"""
    R=np.array(R);a,n=R.shape[:2];Q=[[j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i] for j in range(a-1) for i in range(n)]
    for o in(0,(a-1)*n):Q+=[[o+i,o+i+1,o+n-2-i,o+n-1-i] for i in range(n//2-1)]
    P=R.reshape(-1,3);c=np.repeat(R.mean(1),n,0);T=cKDTree(P);return P,Q,np.array(K).reshape(-1),(lambda q:q-c[T.query(q)[1]])
def se(n,e):t=(np.arange(n)+.5)/n*2*np.pi;c,s=np.cos(t),np.sin(t);r=(np.abs(c)**e+np.abs(s)**e)**(-1/e);return c*r,s*r
def join(L):
    B=[part(P,Q,W,K,f) for P,Q,W,K,f in L];b=lambda a:base64.b64encode(a.tobytes()).decode();o=0;I=[];out={}
    for d in B:I.append(U(d['i'],'<u2')+o);o+=len(U(d['p'],'<i2'))//3
    for k,t in(('p','<i2'),('n','i1'),('j','u1'),('w','u1'),('k','u1'),('g','u1')):out[k]=b(np.concatenate([U(d[k],t) for d in B]))
    out['i']=b(np.concatenate(I).astype('<u2'));return out,o,sum(len(q[1]) for q in L)
rigid=lambda S,P:np.repeat(S.NK[None],len(P),0)
cap=lambda t,r:1. if min(t,1-t)>=r else (1-(1-min(t,1-t)/r)**2)**.5
def band(S,y0):
    """목끈: 매듭 옆에서 깃 밑으로 올라간다"""
    L=[]
    for s in(1,-1):
        A=np.array([.004,y0]);B=np.array([.0440,.6180]) if S.loose else np.array([.0400,.6080]);R=[];K=[];cy,cz=se(12,2.6);d=(B-A)/np.linalg.norm(B-A);n=np.array([-d[1],d[0]])
        for t in np.linspace(0,1,12):
            c=A+(B-A)*t;y=min(c[1],.590);z=(S.z(c[0],y)-.0022 if not S.loose else S.z(c[0]+.012,min(y,.575)))+(.0046 if S.loose else .0024)-.55*max(0,c[1]-.590)-.0030*t
            R.append(np.stack([s*(c[0]+n[0]*cy*.0062),c[1]+n[1]*cy*.0062,z+cz*.0016],1));K.append(np.full(12,.84))
        P,Q,K,f=loft(R,K);L.append((P,Q,rigid(S,P),K,f))
    return L
def knot(S):
    """매듭: 위가 넓고 아래가 좁은 통통한 사다리꼴(하프 윈저). 잠근 셔츠에서는 두 깃 사이(∧)에 끼워 위와 옆이 깃 밑으로 들어간다"""
    n=36;cx,cz=se(n,2.8);R=[];K=[];yt=.6150-S.dy*1.09;H=.0430
    if not S.loose:yt=S.top[1]-.0068;H=yt-.5665;LE=lambda y:S.ez(y)-.0028
    for t in np.r_[0,.02,.06,.12,.20,np.linspace(.27,.79,9),.86,.92,.97,1]:
        y=yt-H*t
        if S.loose:e=.35+.65*cap(t,.20);w=float(PI([0,.18,.55,1],[.0232,.0244,.0212,.0158])(t))*(.62+.38*e);d=.0082*(.45+.55*e);z=S.z(0,y)+.0030
        else:e=.35+.65*(cap(t,.17) if t>.5 else 1);w=min(float(PI([0,.35,.62,1],[.0250,.0268,.0236,.0176])(t))*(.62+.38*e),S.op(y)+.0065);d=.0078*(.45+.55*e);z=S.z(0,y)+.0036;z-=max(0,z-float(LE(y))+.0010)*float(sm(.578,.590,y))
        fold=np.exp(-((cx*.9+(t-.62)*1.5)/.10)**2)*(cz>0);x=cx*w;zz=z+cz*d-.0007*fold;sh=np.ones(n)
        if not S.loose:   # 깃 모서리에서 잎 아랫면 높이가 되도록 앞면을 둥글게 낮춘다(점마다 자르면 톱니가 진다)
            o=S.op(y);l=float(LE(y));c_=min(z+d,l+.0004+o*.16);dm=l+(c_-l)*(1-(np.abs(x)/max(o,.0012))**2.4);dm=np.maximum(dm,l-.006)+.012*(1-float(sm(.572,.587,y)));h=.0010;m_=-h*np.logaddexp(-zz/h,-dm/h)+h*.25;zz=np.where(cz>0,m_,np.minimum(zz,m_-.0005));sh=1-.20*sm(-.0045,.0004,np.abs(x)-o)*(cz>0)*(o<w)
        R.append(np.stack([x,np.full(n,y),zz],1));K.append((.84+.16*e)*(1-.16*np.clip(np.abs(cx)-.6,0,1))*(1-.13*fold)*sh)
    P,Q,K,f=loft(R,K);return P,Q,rigid(S,P),K,f
def blade(S):
    """몸통: 매듭 밑에서 좁게 나와 아래로 넓어지다 뾰족하게 끝난다. 배에서는 살짝 떠서 곧게 드리운다"""
    y0=(.5800-S.dy if S.loose else .5720);y1=.3790-S.dy*.5;ts=np.r_[np.linspace(0,.84,22),.875,.91,.945,.975,.995,1.];hw=PI([0,.12,.50,.86],[.0150,.0170,.0218,.0264]);us=np.r_[-1,-1,-.93,-.72,-.45,-.2,0,.2,.45,.72,.93,1,1];nu=len(us);P=[];K=[]
    yy=y0+(y1-y0)*ts;zc=np.array([S.z(0,y) for y in yy])+.0038
    for i in range(1,len(zc)):zc[i]=max(zc[i],zc[i-1]-.0011)
    for _ in range(6):zc[1:-1]=zc[1:-1]*.5+(zc[:-2]+zc[2:])*.25
    for t,y,z in zip(ts,yy,zc):
        w=float(hw(min(t,.86)))
        for q,u in enumerate(us):
            v=1-.94*np.clip((t-.86)/.14,0,1);x=w*v*u;edge=1-abs(u);h=[-.0030,.0004][q not in(0,nu-1)]+(.0030*float(sm(0,.10,edge)) if 0<q<nu-1 else 0)+.0014*(1-u*u)-.0034*np.exp(-((t-.06)/.055)**2)*np.exp(-(u/.38)**2)
            P.append([x,y,z+h-(x/.05)**2*.012-.0010*float(sm(.556-S.dy,.566-S.dy,y))]);K.append((.80 if q in(0,nu-1) else 1)*(1-.26*np.exp(-((t-.03)/.035)**2))*(1-.14*np.exp(-((t-.06)/.08)**2)*np.exp(-(u/.30)**2)))
    P+=[[p[0],p[1]-.0004,p[2]-.0042] for p in P[-nu:]];K+=[.8]*nu
    Q=[[j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i] for j in range(len(ts)) for i in range(nu-1)];P=np.array(P);W=S.wt(P,10);k=sm(.545-S.dy,.572-S.dy,P[:,1])[:,None];return P,Q,W*(1-k)+S.NK*k,np.array(K),(lambda q:np.repeat([[0,0,1.]],len(q),0))
def bow(S):
    """나비: 깃과 가슴 면을 따라 뒤로 휘어 그 위에 살짝 얹힌다(곧은 판으로 두면 떠 보인다)"""
    yc=.5905-S.dy;n=28;cy,cz=se(n,2.5);L=[];XN=.0556;X0=.0076   # 날개 뿌리(매듭 너비 2026-12-30 사용자: 매듭을 넓힌 만큼 주름이 가려지지 않게 바깥에서 시작, 전체 폭은 그대로)
    for s in(1,-1):
        for ly,(sx,sy,rot,dz) in enumerate(((1.,1.,.03,0.),)):
            us=np.r_[np.linspace(0,.80,14),.86,.91,.95,.98,1.];hh=PI([0,.10,.38,.80,1],[.0076,.0090,.0158,.0232,.0238]);dd=PI([0,.15,.45,.85,1],[.0048,.0072,.0070,.0046,.0040]);R=[];K=[]
            zb=np.array([S.zc(s*(X0+XN*sx*u),yc+.004) for u in us])
            for i in range(1,len(zb)):zb[i]=min(max(zb[i],zb[i-1]-.0030),zb[0]+.004)
            for _ in range(8):zb[1:-1]=zb[1:-1]*.5+(zb[:-2]+zb[2:])*.25
            for u,z in zip(us,zb):
                e=cap(min(1,.5+u/2) if u>.5 else .5,.13);x=X0+XN*sx*u;h=float(hh(u))*sy*(.70+.30*e);d=float(dd(u))*(.35+.65*e);f=np.exp(-(u/.32)**2);pl=1+.30*f*np.cos(cy*np.pi*2.2)*np.sign(cz)*np.abs(cz);yy=cy*h
                xx=x-.0040*(u>.6)*(np.abs(cy)**2.5)*(u-.6)/.4   # 바깥 끝은 살짝 둥글게
                R.append(np.stack([s*(xx*np.cos(rot)-yy*np.sin(rot)*(u>0)),yc+yy*np.cos(rot)+xx*np.sin(rot),z+.0062+dz+cz*d*pl],1));K.append((1-.26*np.exp(-(u/.10)**2))*(1-.20*f*np.clip(-np.cos(cy*np.pi*2.2),0,1))*(.94+.06*cz))
            P,Q,K,f=loft(R,K);L.append((P,Q,rigid(S,P),K,f))
    # 매듭(2026-12-30 사용자: 네모는 이상하다. 실제로 묶은 나비넥타이 사진 대조): 위가 넓고 아래로 좁아지는 둥근 사다리꼴, 아래로 모이는 세로 주름 둘
    R=[];K=[];n=40;cx,cz=se(n,2.3);z0=S.zc(0,yc)+.0075;H=.0124
    for v in np.sin(np.linspace(-1,1,19)*np.pi/2)*.985:   # v: 위 -1 → 아래 1
        o=(1-abs(v)**3.2)**(1/2.4);w=(.0150-.0036*v)*(.16+.84*o);d=.0104*(.12+.88*o);fd=sum(np.exp(-((cx-c)/.13)**2) for c in(-.40+.06*v,.30-.06*v))*(cz>0)*o
        R.append(np.stack([cx*w,np.full(n,yc-H*v)+.0010*(1-cx**2)*(-v),z0+cz*d-.0012*fd],1));K.append((.86+.14*o)*(1-.17*fd)*(1-.10*np.clip(np.abs(cx)-.7,0,1)/.3))
    P,Q,K,f=loft(R,K);L.append((P,Q,rigid(S,P),K,f));return L+(band(S,.562) if S.loose else [])
if __name__=='__main__':
    T={};A=Shirt('긴팔티','셔츠',0.);B=Shirt('오버긴','셔츠|o',.0330)
    for k,L in(('넥타이',[blade(A),knot(A)]),('나비넥타이',bow(A)),('넥타이|o',[blade(B),knot(B)]+band(B,.562)),('나비넥타이|o',bow(B))):T[k],n,q=join(L);print(k,'점',n,'사각형',q)
    J=json.load(open(GJ));J['tie']=T;json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'))
