"""목·어깨(2026-12-23 사용자: 목은 가늘고 짧게, 어깨가 있어야 한다). 게임 몸 좌표에서 목 옆 비탈을 낮춰 평평한 어깨선을 만들고, 어깨 끝을 조금 넓혀 둥글게 세우고, 목을 가늘게 한다. 몸·옷 마디·새 윗옷이 모두 같은 식을 쓴다"""
import os,numpy as np
from scipy.interpolate import PchipInterpolator as PC
NK=float(os.environ.get('NK',.014))          # 머리를 들어 올리는 높이
NR=float(os.environ.get('NR',.80))           # 목 굵기 배율
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
_f=PC([.40,.50,.525,.536,.545,.558,.566,.579,.60,.62,.66,.80],[.40,.5002,.5272,.5362,.5415,.5475,.5505,.5550,.5610,.5730,.650,.80])
def body(P):
    P=np.asarray(P,float).copy();x,y,z=P.T;ax=np.abs(x);s=np.sign(x);far=ss(.24,.20,ax)*ss(.45,.50,y);y2=np.where(y>.5,_f(np.minimum(y,.79)),y);y2=y+(y2-y)*ss(.24,.20,ax)
    k=1-(1-NR)*ss(.560,.600,y);y2=y2-.013*ss(.040,.078,np.abs(z-.097))*ss(.50,.55,y)*ss(.64,.60,y);zz=.097+(z-.097)*k
    ax=ax+.0012*np.exp(-((y-.331)/.017)**2)*ss(.070,.115,ax)*ss(.150,.140,ax)      # 허리와 골반 사이 옆 턱을 편다
    return np.stack([s*(ax*k+.0060*ss(.095,.140,ax)*far),y2+NK*ss(.600,.660,y),zz],1)
def pit(P,F,A=None):
    """겨드랑이에 접혀 뭉친 살을 편다: 둘레를 고정하고 그 안을 매끈한 곡면(이중 라플라스)으로 다시 푼다. A(뼈 가중치)도 같이 고른다"""
    import scipy.sparse as sp,scipy.sparse.linalg as sl
    P=np.asarray(P,float).copy();_,ix,iv=np.unique(np.round(P*2e4).astype(int),axis=0,return_index=True,return_inverse=True);iv=iv.ravel();X=P[ix].copy();n=len(X);f=iv[F];f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
    e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);e=np.unique(np.sort(e,1),axis=0);e=np.concatenate([e,e[:,::-1]]);W=sp.csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n));dg=np.maximum(np.asarray(W.sum(1)).ravel(),1);L=sp.diags(1/dg)@W-sp.eye(n);M=(L.T@L+.02*(-(L+L.T)/2)).tocsr()
    a=np.abs(X[:,0]);z=(((a-.140)/.034)**2+((X[:,1]-.405)/.034)**2+((X[:,2]-.095)/.060)**2<1);fr=np.where(z)[0];fx=np.where(~z)[0]
    if len(fr)==0:return (P,A) if A is not None else P
    X[fr]=sl.spsolve(M[fr][:,fr].tocsc(),-(M[fr][:,fx]@X[fx]));P2=X[iv]
    if A is None:return P2
    B=np.zeros((n,A.shape[1]));c=np.zeros(n);np.add.at(B,iv,A);np.add.at(c,iv,1);B/=c[:,None];G=(sp.diags(dg)-W).tocsr();B[fr]=sl.spsolve(G[fr][:,fr].tocsc(),-(G[fr][:,fx]@B[fx]));B=np.maximum(B,0);A2=np.where(z[iv][:,None],B[iv],A);return P2,A2/A2.sum(1)[:,None]

def chin(N):
    """얼굴 음영: 아래를 보는 정도를 눌러 볼·턱이 탁해지지 않게. 턱 밑면(거의 수직으로 아래)만 그늘이 남는다"""
    N=np.asarray(N,float);N=N/(np.linalg.norm(N,axis=1)[:,None]+1e-12);t=np.maximum(-N[:,1],0);u=.22*t+.78*t*ss(.80,.99,t);y=np.where(N[:,1]<0,-u,N[:,1]);h=np.hypot(N[:,0],N[:,2])+1e-9;k=np.sqrt(np.maximum(1-y*y,0))/h;return np.stack([N[:,0]*k,y,N[:,2]*k],1)
# ---- 턱선(2026-12-23 사용자: 턱선이 귀 아래로 자연스럽게 이어지게, 일본 만화 얼굴). 높이는 머리를 들기 전(NK=0) 게임 좌표
_JL=PC([0,18,38,55,68,80,92,180],np.array([.598,.6005,.611,.6300,.6530,.6880,.7280,.7700])-.014)
JK=float(os.environ.get('JK',0))
def _pol(P):x,y,z=P.T;zz=z-.098;return np.degrees(np.arctan2(np.abs(x),zz)),np.hypot(x,zz),y
def jaw(P):
    """귀 밑 → 턱 각 → 턱 끝을 잇는 능선. 선 위 볼은 턱으로 좁아지고, 선 아래 밑면은 안으로 들어간다"""
    P=np.asarray(P,float).copy();a,r,y=_pol(P);J=_JL(a);fr=ss(104,84,a)*ss(.075,.15,r)*JK;u=J-y
    k=1-.135*ss(.735,.585,y)*ss(8,60,a)*fr                       # 앞에서 볼 때 턱으로 좁아진다
    k*=1-.24*ss(0,.045,u)*ss(16,46,a)*fr                          # 선 아래는 안으로
    k*=1+.020*np.exp(-((u-.002)/.014)**2)*ss(20,50,a)*fr          # 능선
    P[:,0]*=k;P[:,2]=.098+(P[:,2]-.098)*(1-(1-k)*ss(10,45,a));P[:,1]=y+np.maximum(u,0)*.45*ss(22,60,a)*fr-.006*np.exp(-(a/16)**2)*ss(.67,.59,y)*fr*ss(.18,.26,r);return P
def under(P):
    a,r,y=_pol(np.asarray(P,float));q=1+1.3*ss(66,90,a);return ss(-.016*q,.020*q,_JL(np.minimum(a,92))-y)      # 귀 뒤로는 같은 높이로 이어 목덜미까지(중간에 끊기면 톱니가 진다)
def nrm(P,F):
    k=np.round(P*1e5).astype(int);_,iv=np.unique(k,axis=0,return_inverse=True);iv=iv.ravel();S=np.zeros((iv.max()+1,3));fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])
    for j in range(3):np.add.at(S,iv[F[:,j]],fn)
    N=S[iv];return N/(np.linalg.norm(N,axis=1)[:,None]+1e-12)
def facen(P0,N):
    """선 위(볼·턱 앞)는 밝게 편 면 방향, 선 아래는 제 면 방향 그대로 → 그늘이 턱선을 따라 갈린다"""
    w=under(P0)[:,None]*JK;a,r,y=_pol(np.asarray(P0,float));h=np.stack([P0[:,0],0*y,P0[:,2]-.098],1)/(r[:,None]+1e-9);U=h*.62+np.array([0,-.78,0]);o=chin(N)*(1-w)+U*w;      # 밑면은 고른 면 방향(잔 얼룩이 안 생긴다)
    return o/(np.linalg.norm(o,axis=1)[:,None]+1e-12)
# ---- 턱(시안): 앞면이 입 아래에서 공처럼 말려 들어가지 않고 턱 끝 가까이까지 서 있다가 꺾이게 한다. 정면 윤곽(x)은 FB만큼만 넓힌다. FA=0이면 원래 얼굴
FA=float(os.environ.get('FA',0));FB=float(os.environ.get('FB',0))
_FY=PC([.40,.555,.583,.604,.619,.637,.656,.675,.694,.713,.735,.80,1.5],[0,.17,.19,.222,.200,.163,.120,.080,.045,.018,0,0,0])
def face(P):
    P=np.asarray(P,float).copy();a,r,y=_pol(P);g=_FY(y);P[:,2]=np.where(P[:,2]>.098,.098+(P[:,2]-.098)*(1+g*FA*ss(92,60,a)),P[:,2]);P[:,0]*=1+g*FB*ss(118,80,a)*ss(8,50,a);return P
def facenrm(P0,P1,F,N):
    """옮긴 자리만 면 방향을 새 모양에서 다시 구한다(밝기 보정 없음)"""
    M=nrm(P1,F);M*=np.sign((M*N).sum());M0=nrm(P0,F);M0*=np.sign((M0*N).sum());o=N+(M-M0);return o/(np.linalg.norm(o,axis=1)[:,None]+1e-12)
# ---- 하관 시안(2026-12-24 사용자: 앞모습은 좋은데 옆이 턱돌이, 머리 아래쪽이 커 보임 → 확 꺾이지 않게 자연스럽게). 머리·얼굴 판·머리카락·모자가 같은 식을 탄다
# JV='{"F":앞면을 세우는 정도,"C":하관 높이를 줄임,"U":턱선이 귀·목덜미로 올라감,"X":아래로 갸름}'
import json as _js
JV=_js.loads(os.environ.get('JV','{"KB":0.175,"KS":0.15,"KF":0.085,"H1":0.8,"H2":0.5,"GP":0.02,"NC":0.70,"NA":0.45,"Z0":0.25,"Z1":-0.9,"T":1.32,"D":0.010,"R":0.5,"G":0.85,"Z":0.02,"Q":0}'))
_FS=PC([.40,.560,.583,.600,.620,.640,.660,.680,.700,.725,.76,1.5],[0,.085,.100,.106,.100,.082,.058,.034,.015,.003,0,0])
# 두상 옆 윤곽(2026-12-24 사용자가 그린 선): 뒤통수 → 목덜미 → 턱 밑이 끊기지 않는 둥근 곡선. 머리 가운데(.80,.098)에서 본 내림각(-45~90°, 5°마다)별 반지름 비율
_RK=[1.0,1.0,.9993,.9942,.9805,.9597,.9299,.8903,.8554,.8262,.7937,.7642,.7393,.7193,.7037,.692,.6856,.6906,.7102,.729,.7331,.7299,.7368,.7571,.7752,.7922,.8111,.8269]
from scipy.ndimage import gaussian_filter1d as _gf
_RE=np.arange(-45,91,1.);_RS=_gf(PC(np.arange(-45,91,5),_RK)(_RE),3,mode='nearest')
def skull(P,g=1.):
    c=np.array([0,.80,.098]);q=np.asarray(P,float)-c;h=np.hypot(q[:,0],q[:,2]);a=np.degrees(np.arctan2(np.abs(q[:,0]),q[:,2]));e=np.degrees(np.arctan2(-q[:,1],h))
    k=np.interp(e,_RE,_RS);w=ss(JV.get('A0',72),JV.get('A1',172),a);w=w+(1-w)*ss(JV.get('E0',62),90,e);g=g+(JV.get('G',1)-g)*ss(58,88,e);return c+q*(1+(k-1)*w*g)[:,None]
def low(P,ear=False):
    P=np.asarray(P,float).copy()
    if not JV:return P
    F,C,U,X=[JV.get(k,0) for k in 'FCUX'];a,r,y=_pol(P);rr=ss(.10,.24,r);k=1
    if not ear:
        P[:,2]=np.where(P[:,2]>.098,.098+(P[:,2]-.098)*(1+F*_FS(y)*ss(95,40,a)),P[:,2]);w=ss(.80,.585,y)*rr;P[:,0]*=1-X*w;P[:,2]=np.where(P[:,2]<.098,.098+(P[:,2]-.098)*(1-X*w),P[:,2])
        y=y+U*ss(15,90,a)*ss(.79,.60,y)*rr+(JV.get('S',0)+.5*U)*ss(.32,.15,r)*ss(.70,.61,y)      # 턱 뒤 밑면은 목 쪽으로 들어 올린다
    P[:,1]=y
    if JV.get('R'):P=skull(P,JV['R']);y=P[:,1].copy()
    if not ear:v=np.maximum(y-.95,0);y=y-JV.get('V',0)*v*ss(0,.15,v)      # V: 정수리 높이만 낮춘다(이마 위부터)
    q=np.maximum(.098-P[:,2],0);P[:,2]+=JV.get('Q',0)*q*ss(0,.20,q)      # Q: 뒤통수 앞뒤 깊이만 줄인다(귀 쪽은 그대로, 뒤로 갈수록)
    P[:,1]=y+C*ss(.84,.585,y)-C-JV.get("D",0);P[:,2]-=JV.get("Z",0);return P      # Z: 머리를 뒤로(=목·몸이 앞으로)

def under_smooth(H,F,it=60):
    """귀 밑~목덜미의 턱선에서 밑면으로 넘어가는 골을 편다(앞 턱은 그대로)"""
    import scipy.sparse as sp
    H=np.asarray(H,float).copy();a,r,y=_pol(H);n=len(H);w=ss(30,75,a)*ss(.78,.655,y)*ss(.07,.13,r)*.55
    e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);e=np.unique(np.sort(e,1),axis=0);e=np.concatenate([e,e[:,::-1]]);W=sp.csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n));W=sp.diags(1/np.asarray(W.sum(1)).ravel())@W
    for i in range(it):H+=w[:,None]*(W@H-H)
    return H
def flare(H,F,N,nr=22,nu=64):
    """목 → 머리 밑면을 잇는 살(머리와 몸이 한 덩어리로). 목 둘레에서 곧게 올라가 머리 밑면에 접하며 눕는다. 폭은 방향마다 다르다: 뒤 KB(완만하게 목덜미로), 옆 KS, 앞 KF(곧은 목).
    면 방향은 머리 겉면과의 틈으로 섞는다 — 머리에 닿는 자리에선 머리의 면 방향과 같아서 만나는 선이 안 보인다. 돌려주는 값: 자리·면·면 방향·머리 뼈 무게"""
    from scipy.interpolate import CloughTocher2DInterpolator as CT,LinearNDInterpolator as LI
    KB,KS,KF=JV.get('KB',.21),JV.get('KS',.135),JV.get('KF',.082);r=np.hypot(H[:,0],H[:,2]-.098);m=(r<max(KB,KS)+.10)&(N[:,1]<.1)&(H[:,1]<.76)
    xz=np.c_[H[m,0],H[m,2]];_,ix=np.unique(np.round(xz*1e4).astype(int),axis=0,return_index=True);xz=xz[ix];Y=LI(xz,H[m,1][ix]);YS=CT(xz,H[m,1][ix]);NN=LI(xz,N[m][ix])
    u=np.arange(nu)/nu*2*np.pi;cx=np.sin(u);cz=np.cos(u);nk=JV.get('T',1.);bk=np.maximum(-cz,0);fr=np.maximum(cz,0)
    p0=np.stack([cx*.0475*nk,0*u+.548,.096+cz*.0405*nk],1);R=KS+(KB-KS)*ss(0,1,bk)+(KF-KS)*ss(0,1,fr)
    e=.020;xo,zo=cx*R,.098+cz*R;yo=YS(xo,zo);sl=(yo-YS(cx*(R-e),.098+cz*(R-e)))/e;L=R-np.hypot(p0[:,0],p0[:,2]-.098)
    a1=JV.get('H1',.62)+.18*fr;a2=JV.get('H2',.50)+.04*fr                     # 손잡이 길이: 짧을수록 굽이가 크고 완만하다
    yc=YS(p0[:,0],p0[:,2])                                                     # 목 바로 위 머리 밑면 높이 = 모서리
    p3=np.stack([xo,yo+.0010,zo],1);p1=p0+np.array([0,1,0])*(np.maximum(yc-.548,.018)*a1)[:,None];p2=p3-np.stack([cx,sl,cz],1)*(L*a2)[:,None]
    P=[];W=[];T=np.linspace(0,1,nr)
    for t in T:P.append((1-t)**3*p0+3*t*(1-t)**2*p1+3*t*t*(1-t)*p2+t**3*p3);W.append(np.full(nu,ss(.05,.80,t)))
    P=np.concatenate(P);W=np.concatenate(W);f=[]
    for i in range(nr-1):
        for j in range(nu):a,b=i*nu+j,i*nu+(j+1)%nu;f+=[[a,b,b+nu],[a,b+nu,a+nu]]
    f=np.array(f);n=nrm(P,f);s=np.sign((n[nu:2*nu]*np.stack([cx,0*u,cz],1)).sum());n*=s
    if s<0:f=f[:,::-1]
    hn=NN(P[:,[0,2]]);gap=Y(P[:,0],P[:,2])-P[:,1];tt=np.repeat(T,nu);w=np.maximum(ss(JV.get('GP',.016),.001,gap),ss(.86,1,tt))*ss(.30,.62,tt);w=np.where(np.isfinite(hn[:,0]),w,0)[:,None];n=n*(1-w)+np.nan_to_num(hn)*w
    return P,f,n/np.linalg.norm(n,axis=1)[:,None],W
def nsoft(N,P,dy=0.):
    """목 둘레 밑면의 면 방향을 목 축에서 바깥으로 고르게 눕힌다: 바로 아래를 보는 면이 좁은 띠로 몰려 어두운 줄이 지던 것. 머리와 이음 살이 같은 식(자리만의 함수)을 타서 이음이 안 보인다"""
    c=JV.get('NC',.62);N=np.asarray(N,float);r=np.hypot(P[:,0],P[:,2]-.098);t=np.maximum(-N[:,1],0);w=ss(JV.get('NR',.34),.17,r)*ss(.80,.70,P[:,1])*ss(JV.get('Z0',.05),JV.get('Z1',-.75),(P[:,2]-.098)/(r+1e-6))      # 목덜미 쪽에만
    rd=np.stack([P[:,0],0*r,P[:,2]-.098],1)/(r[:,None]+1e-6);h=N*[1,0,1]+rd*(JV.get('NA',.55)*ss(.35,1,t))[:,None];h/=np.linalg.norm(h,axis=1)[:,None]+1e-9;u=c*np.tanh(t/c)
    M=h*np.sqrt(1-u*u)[:,None]-np.outer(u,[0,1,0]);w=(w*ss(0,.25,t))[:,None];o=N*(1-w)+M*w;return o/(np.linalg.norm(o,axis=1)[:,None]+1e-12)
# ---- 하관 새로 긋기(2026-12-24 "1·2번 중간, 옆에서 귀 밑→턱선, 뒷머리→목이 자연스럽게"): 방향마다 볼→턱선→목 곡선 하나(B-스플라인), 한 면
LW=_js.loads(os.environ.get('LW','null') or 'null')
_LC=np.array([0,.80,.098])
class Low:
    # 방향(도)별 조절점: (볼 반지름에 대한 비율, 높이). 뒤에 목 점이 붙는다
    T={0:[(.996,.706),(.948,.648),(.82,.597),(.60,.597),(.37,.613)],
       35:[(.980,.705),(.896,.653),(.735,.612),(.55,.609),(.37,.616)],
       65:[(.965,.711),(.868,.668),(.70,.636),(.52,.625),(.36,.619)],
       90:[(.955,.717),(.862,.684),(.705,.656),(.52,.637),(.36,.619)],
       125:[(.93,.719),(.81,.689),(.65,.661),(.48,.635),(.34,.609)],
       180:[(.905,.718),(.78,.688),(.63,.657),(.48,.627),(.355,.599)]}
    def __init__(s,H,T=None,nk=1.20,yn=.546):
        from scipy.interpolate import RegularGridInterpolator as RG,griddata,make_interp_spline
        T=T or s.T;a,e,R=s.pol(H);aa=np.r_[a,-a,360-a];ee=np.r_[e,e,e];RR=np.r_[R,R,R];m=(ee>-30)
        A=np.arange(0,181,5.);E=np.arange(-20,90.1,1.);ga,ge=np.meshgrid(A,E,indexing='ij');R0=griddata((aa[m],ee[m]),RR[m],(ga,ge),'linear');b=np.isnan(R0);R0[b]=griddata((aa[m],ee[m]),RR[m],(ga[b],ge[b]),'nearest')
        k=np.array(sorted(T));Q=np.array([T[i] for i in k],float);R1=R0.copy();s.cv=[]
        from scipy.interpolate import PchipInterpolator as PI
        kk=np.r_[k[0]*2-k[1:3][::-1],k,360-k[-3:-1][::-1]];qq=Q.reshape(len(k),-1);QA=PI(kk,np.concatenate([qq[1:3][::-1],qq,qq[-3:-1][::-1]]))(A).reshape(len(A),-1,2)      # 앞·뒤 가운데에서 꺾이지 않게 거울로 잇는다
        for i,az in enumerate(A):
            er=np.radians(E);r=R0[i]*np.cos(er);y=.80-R0[i]*np.sin(er);f=lambda yy:np.interp(-yy,-y,r);r0=f(.76);bk=ss(70,160,az);c=np.cos(np.radians(az));nr=np.hypot(.0475*np.sin(np.radians(az)),.0425*c)*nk
            P=[(f(.86),.86),(f(.83),.83),(f(.80),.80),(f(.765),.765),(f(.735)*.35+r0*QA[i,0,0]*.65,.735)]+[(r0*u,v) for u,v in QA[i]]+[(nr+.028+bk*.030,.600-bk*.008),(nr+.004+bk*.018,.579),(nr+bk*.006,.561),(nr,yn),(nr,yn-.014)]
            P=np.array(P);n=len(P);t=np.linspace(0,n-3-1e-9,900);j=t.astype(int);u=(t-j)[:,None]
            C=((1-u)**3*P[j]+(3*u**3-6*u*u+4)*P[j+1]+(-3*u**3+3*u*u+3*u+1)*P[np.minimum(j+2,n-1)]+u**3*P[np.minimum(j+3,n-1)])/6;s.cv.append(C)
            ce=np.degrees(np.arctan2(.80-C[:,1],C[:,0]));cR=np.hypot(C[:,0],.80-C[:,1]);o=np.maximum.accumulate(ce);g=np.r_[True,np.diff(o)>1e-9];rn=np.interp(E,o[g],cR[g]);w=ss(3,14,E);R1[i]=R0[i]*(1-w)+rn*w
        s.bad=[(int(az),int((np.diff(np.degrees(np.arctan2(.80-C[:,1],C[:,0])))<-1e-6).sum())) for az,C in zip(A,s.cv)]
        s.cv=np.array(s.cv);s.A=A;
        from scipy.ndimage import gaussian_filter1d as gf
        rt=gf(R1/R0,1.3,axis=0,mode='mirror');R1=R0*rt;s.f=RG((A,E),R1/R0,bounds_error=False,fill_value=None);s.R1=RG((A,E),R1,bounds_error=False,fill_value=None)
    @staticmethod
    def pol(P):
        q=np.asarray(P,float)-_LC;h=np.hypot(q[:,0],q[:,2]);return np.degrees(np.arctan2(abs(q[:,0]),q[:,2])),np.degrees(np.arctan2(-q[:,1],h)),np.linalg.norm(q,axis=1)
    def __call__(s,P,ear=False):
        P=np.asarray(P,float)
        if ear:return P.copy()
        a,e,_=s.pol(P);k=s.f(np.c_[np.clip(a,0,180),np.clip(e,-20,90)]);return _LC+(P-_LC)*k[:,None]
    def surf(s,a,t):
        """곡선 위의 점(목 살용): 부호 있는 방향 a(도), 곡선 자리 t(0~899)"""
        from scipy.ndimage import map_coordinates as mc
        t=np.atleast_1d(np.asarray(t,float));k=np.array([np.full(len(t),abs(a)/5),t]);r=mc(s.cv[:,:,0],k,order=1,mode='nearest');y=mc(s.cv[:,:,1],k,order=1,mode='nearest');return np.c_[r*np.sin(np.radians(a)),y,.098+r*np.cos(np.radians(a))]

def skirt(L,Hn,Nn,off,nr=20,nu=64,rm=.235):
    """곡선 그대로 촘촘히 뜬 턱 밑~목 살. Hn·Nn: 머리 점·면 방향(바깥 고리의 면 방향을 맞춘다). off: 높이 옮김"""
    from scipy.interpolate import griddata
    P=[];W=[];u=np.arange(nu)/nu*360;u=np.where(u>180,u-360,u)
    G=[]
    for az in u:
        C=L.cv[:,:,0];r=np.array([np.interp(abs(az)/5,range(len(L.A)),C[:,j]) for j in range(300,900,6)]);t=np.arange(300,900,6);i0=np.where(r>rm*(1-.08*ss(60,150,abs(az))))[0][-1];d=L.surf(az,t[i0:].astype(float));l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(d,axis=0),axis=1))];G.append(np.interp(np.linspace(0,l[-1],nr),l,t[i0:]))
    G=np.array(G)
    for i in range(nr):P.append(np.concatenate([L.surf(az,np.array([G[k,i]])) for k,az in enumerate(u)]));W.append(np.full(nu,1-i/(nr-1)))
    P=np.concatenate(P);W=ss(.02,.96,np.concatenate(W));f=[]
    for i in range(nr-1):
        for j in range(nu):a,b=i*nu+j,i*nu+(j+1)%nu;f+=[[a,b,b+nu],[a,b+nu,a+nu]]
    f=np.array(f);n=nrm(P,f);q=n[nr//2*nu:(nr//2+1)*nu]
    if q[:,1].sum()>0:n=-n
    v=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]);
    if (v*n[f[:,0]]).sum()<0:f=f[:,::-1]
    m=Hn[:,1]<.76;h=griddata(Hn[m][:,[0,2]],Nn[m],P[:nu][:,[0,2]],'linear')
    for i,k in((0,1.),(1,.6),(2,.25)):n[i*nu:(i+1)*nu]=n[i*nu:(i+1)*nu]*(1-k)+h*k
    P[:nu]+=h*-.0015;return P+[0,off,0],f,n/np.linalg.norm(n,axis=1)[:,None],W
