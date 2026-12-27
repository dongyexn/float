import json,base64,numpy as np,cv2
from scipy.interpolate import PchipInterpolator as PC
from scipy.ndimage import gaussian_filter1d as gf
from r8 import mask,V as RV
D=json.load(open('/tmp/w/head.json'));f32=lambda s:np.frombuffer(base64.b64decode(s),np.float32).astype(float);u32=lambda s:np.frombuffer(base64.b64decode(s),np.uint32).astype(int)
NB=4045;ZC=.098;S=.0035;Y0=.555;YB=345.;ZX=721.
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
P0=f32(D['body']['position'][1]).reshape(-1,3);I0=u32(D['body']['i']).reshape(-1,3)
def comps(P,I):
    _,iv=np.unique(np.round(P*2e4).astype(int),axis=0,return_inverse=True);iv=iv.ravel();import scipy.sparse as sp;from scipy.sparse.csgraph import connected_components as cc
    f=iv[I];n=iv.max()+1;g=sp.coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),(n,n));return cc(g,False)[1][iv]
L=comps(P0,I0);HI=np.where(np.arange(len(P0))>=NB)[0];EAR=np.zeros(len(P0),bool)
for l in np.unique(L[HI]):
    m=(L==l)&(np.arange(len(P0))>=NB)
    if abs(P0[m,0]).min()>.28:EAR|=m
SK=(np.arange(len(P0))>=NB)&~EAR
def prof(P,T,ys,x0=.0,ear=None):
    """높이마다 반폭·앞·뒤"""
    t=P[T];o=[]
    for y in ys:
        s=t[:,:,1]-y;q=[]
        for a,b in((0,1),(1,2),(2,0)):
            m=s[:,a]*s[:,b]<0;k=(s[m,a]/(s[m,a]-s[m,b]))[:,None];q.append(t[m,a]+(t[m,b]-t[m,a])*k)
        q=np.concatenate(q);c=q[abs(q[:,0]-x0)<.022];o.append((abs(q[:,0]).max(),c[:,2].max(),q[:,2].min()))
    return np.array(o)
# ---- 레퍼런스 윤곽
yh=lambda py:Y0+(YB-np.asarray(py,float))*S
def ref():
    m,x0,y0=mask('front');b,_,by=mask('back');s,sx,sy=mask('side');W=[];F=[]
    for py in range(103,346):
        r=np.where(m[py-y0])[0]+x0;w=(r[-1]-r[0]+1)/2.;W.append(w)
        r=np.where(s[py-sy])[0]+sx;F.append((r[0],r[-1]+1))
    py=np.arange(103,346);W=np.array(W);F=np.array(F,float)
    k=(py<247)|((py>309)&(py<338));W=gf(W,1.2);W=np.interp(np.clip(py,103,337),np.r_[py[py<247],258,270,282,294,py[(py>309)&(py<338)]],np.r_[W[py<247],99.2,97.,94.2,90.,W[(py>309)&(py<338)]]);W=gf(W,2.);t=py>=328;W[t]=PC([326,331,337,341,344,346.3],[67.2,59.5,47.5,35.5,22.5,2.])(py[t]);W=gf(W,1.)
    k=py<340;return yh(py)[::-1],W[::-1]*S,(ZC+(ZX-gf(F[:,0],1.))*S)[::-1],(ZC+(ZX-gf(F[:,1],1.))*S)[::-1]
RY,RW,RF,RB=ref()
rw=lambda y:np.interp(y,RY,RW);rf=lambda y:np.interp(y,RY,RF)
# 뒤: 목이 시작되는 자리(그림 y 334 밑)부터는 우리 목으로
k_=RY>yh(330);rb=lambda y:np.interp(y,RY[k_],RB[k_])
# 코를 뺀 앞선
bn=(RY>yh(278))|(RY<yh(320));RFb=PC(RY[bn],RF[bn])(RY);rfb=lambda y:np.interp(y,RY,gf(RFb,4))
YM=PC([.45,.50,.548,.60,.69,.7815,.86,1.0,1.2,1.387,1.6,1.8],[.45,.50,.548,.594,.660,.7335,.828,.978,1.202,yh(102),yh(102)+.213,yh(102)+.413])
ys=np.linspace(.562,1.383,170);sk=I0[SK[I0].all(1)];O=prof(P0,sk,ys);Oe=prof(P0,sk,ys,.065)
OY=YM(ys);ow=gf(O[:,0],1.5);ob=gf(O[:,2],1.5);of=gf(Oe[:,1],1.5)
def warp(P,ear=False,p=None):
    """공간 변형: 두상 폭·앞·뒤를 높이마다 레퍼런스 윤곽으로. 머리카락에도 그대로 쓴다"""
    p=p or {};P=np.asarray(P,float);x,y,z=P.T;y1=YM(np.clip(y,.45,1.8));yc=np.clip(y1,OY[0],OY[-1])
    kw=np.interp(yc,OY,gf(rw(OY)/ow,3));kf=np.interp(yc,OY,gf((rfb(OY)-ZC)/(of-ZC),3));kb=np.interp(yc,OY,gf((rb(OY)-ZC)/(ob-ZC),3))
    m=ss(-.10,.10,z-ZC);k=kb+(kf-kb)*m
    fade=ss(.553,.600,y);r=np.hypot(x,z-ZC);fade=np.maximum(fade,ss(.10,.17,r)*ss(.50,.56,y))
    # 머리 옆 단면: 앞쪽 폭과 뒤쪽 폭
    X=x*(1+(kw-1)*fade);Z=ZC+(z-ZC)*(1+(k-1)*fade);Y=y+(y1-y)*fade
    if p.get('e'):Z=Z-p['e']*ss(.03,p.get('ex',.17),abs(X))*ss(p.get('e0',.68),p.get('e1',.80),Y)*ss(p.get('e3',1.12),p.get('e2',.88),Y)*ss(.12,.30,z)
    if p.get('ck'):Z=Z+p['ck']*np.exp(-((abs(X)-p.get('cx',.17))/.085)**2-((Y-p.get('cy',.70))/.06)**2)*ss(.12,.30,z)
    return np.stack([X,Y,Z],1)
def fit(p=None):
    P=P0.copy();P[SK]=warp(P0[SK],p=p)
    # 가운데 옆선(코·콧대·턱)을 레퍼런스에 맞춤
    for it in range(4):
        q=np.linspace(.572,1.15,150);A=prof(P,sk,q)[:,1];d=gf(rf(q)-A,1.0);yy=P[:,1];dd=np.interp(yy,q,d,left=0,right=0)*ss(1.14,1.0,yy)
        nz=ss(.655,.70,yy)*ss(.815,.775,yy);w=.030+(1-nz)*.10;m=SK&(P0[:,2]>.15);P[m,2]+=(dd*np.exp(-(P[:,0]/w)**2)*ss(.15,.30,P0[:,2]))[m]
    return P
def sil(P,T,ry,rx=0,size=600,sc=420.,cy=.95,cz=ZC):
    """직교 실루엣. ry: 우리 회전(+면 오른쪽을 봄)"""
    q=P-[0,cy,cz];c,s=np.cos(ry),np.sin(ry);x=q[:,0]*c+q[:,2]*s;z=-q[:,0]*s+q[:,2]*c;y=q[:,1];y2=y*np.cos(rx)-z*np.sin(rx)
    u=np.stack([size/2+x*sc,size/2-y2*sc],1);im=np.zeros((size,size),np.uint8)
    for t in np.round(u[T]*16).astype(int):cv2.fillConvexPoly(im,t,1,shift=4)
    return cv2.morphologyEx(im,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
def refsil(k,cx,cy_px,size=600,sc=420.,cy=.95):
    m,x0,y0=mask(k);s=S*sc;M=np.float32([[s,0,size/2-(cx-x0)*s],[0,s,size/2-(cy-Y0)*sc*0-(cy_px-y0)*s]]);return cv2.warpAffine(m*255,M,(size,size),flags=cv2.INTER_CUBIC)>127
