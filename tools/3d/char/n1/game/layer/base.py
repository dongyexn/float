"""레이어드 가르마(사용자가 준 갈색 머리 4면 시안, 2026-12-29)의 바탕: 시안 카메라, 두상, 겉부피.
 좌표는 모두 '게임에 나온 뒤' 머리 자리(seethru/warp.py). 시안 화소 = 원본을 칸마다 네 배로 키운 것(CROP)."""
import os,sys,json,numpy as np,cv2
D0=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D0+'/../seethru')
from flow import dirv,R,ss,HO
from scipy.interpolate import PchipInterpolator as PC
from scipy.ndimage import gaussian_filter as G2,gaussian_filter1d as g1,map_coordinates as mc
un=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
azel=lambda d:(np.degrees(np.arctan2(d[...,0],d[...,2])),np.degrees(np.arcsin(np.clip(d[...,1],-1,1))))
CROP=dict(front=(165,25,245,230),side=(745,25,245,230),back=(165,455,245,230),top=(730,490,265,250))
# ---- 카메라: 게임 chShot 900칸 화면과 시안을 잇는다
CAM=json.load(open(D0+'/cam.json'));PX=1000;K9=900/2/.34
class Pj:
    def __init__(s,cam,ry):
        M=np.array(CAM['m']).reshape(4,4).T;H=CAM['H'];sc=M[0,0];t=M[:3,3];c_,s_=np.cos(ry),np.sin(ry);Ry=np.array([[c_,0,s_],[0,1,0],[-s_,0,c_]]);ce=np.array([0,CAM['y0']+.73*H,0.]);c=np.array(cam,float);z=c/np.linalg.norm(c);x=un(np.cross([0,1.,0],z));y=np.cross(z,x);k=K9/H
        A=np.stack([x*k,-y*k,z*k])@Ry;s.L=A*sc;s.t=A@t-np.stack([x*k,-y*k,z*k])@ce+np.array([PX/2,PX/2,0]);s.Li=np.linalg.inv(s.L)
    def __call__(s,P):return np.asarray(P,float)@s.L.T+s.t
    def ray(s,uv,dp):uv=np.asarray(uv,float);return (np.concatenate([uv,np.broadcast_to(np.asarray(dp,float)[...,None],uv.shape[:-1]+(1,))],-1)-s.t)@s.Li.T
VW=dict(front=dict(cam=[0,.25,4],ry=0),side=dict(cam=[0,.25,4],ry=-np.pi/2),back=dict(cam=[0,.25,4],ry=np.pi),top=dict(cam=CAM['top']['cam'],ry=0))
PJ={k:Pj(**v) for k,v in VW.items()}
S_=.955
def r2g(k,P):
    """시안 화소 → 게임 화면 화소"""
    P=np.asarray(P,float);u,v=P[...,0],P[...,1]
    if k=='top':t=CAM['top'];return np.stack([500+(u-t['u0'])*t['s'],50+t['v1']+(v-t['v0'])*t['s']],-1)
    if k!='front':v=np.where(v>720,720+(v-720)*.74,v)      # 목덜미 끝은 우리 두상에서 조금 짧게
    y=640+(v-655)*S_
    if k=='side':
        sh=-CAM['ear']*np.exp(-((u-500)/170)**2)*ss(470,650,v);x=50+CAM['sx']+(u-78)*S_+sh
    else:x=500+(u-(491 if k=='front' else 490))*S_
    return np.stack([x,y],-1)
def refimg(k,size=PX):      # 시안을 게임 화면 자리로 옮긴 그림
    im=cv2.imread(os.environ.get('REF',D0+'/ref.png'));x,y,w,h=CROP[k];o=cv2.resize(im[y-20:y+h+40,x-40:x+w+40],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC);U,V=np.meshgrid(np.arange(size),np.arange(size))
    # r2g의 역(귀 밀기 빼고)
    if k=='top':t=CAM['top'];ur=(U-500)/t['s']+t['u0'];vr=(V-50-t['v1'])/t['s']+t['v0']
    else:vr=(V-640)/S_+655;ur=(U-50-CAM['sx'])/S_+78 if k=='side' else (U-500)/S_+(491 if k=='front' else 490)
    return cv2.remap(o,(ur+160).astype(np.float32),(vr+80).astype(np.float32),cv2.INTER_LINEAR,borderValue=(244,237,230))
def mask(im):
    L=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(float);m=(np.linalg.norm(L-np.median(L[:12].reshape(-1,3),axis=0),axis=2)>12).astype(np.uint8);return cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
# ---- 겉부피: 높이마다 앞·뒤·옆 폭(시안 겉선) → 방향마다 반지름, 그 뒤 겉선 보정(outline.json)
A_,E_=np.meshgrid(np.linspace(-180,180,361),np.linspace(-85,90,351))
class Hull:
    def __init__(s,T):s.T=T
    def __call__(s,d):a,e=azel(d);return mc(s.T,[((e+85)*2).ravel(),(a+180).ravel()],order=1,mode='nearest').reshape(a.shape)
RS=R(dirv(A_.ravel(),E_.ravel())).reshape(A_.shape)
def hull0():
    f=mask(refimg('front'));s=mask(refimg('side'));ys=[];W=[];zf=[];zb=[]
    for v in range(40,810,8):
        a=np.nonzero(f[v])[0];b=np.nonzero(s[v])[0]
        if len(a)<4 or len(b)<4:continue
        w=(a[-1]-a[0])/2/abs(PJ['front'].L[0,0]);y=PJ['front'].ray([500,v],0.)[1];p=PJ['side'].ray([[b[0],v],[b[-1],v]],[0.,0.]);ys.append(y);W.append(w);zf.append(p[0,2]);zb.append(-p[1,2])
    ys,W,zf,zb=[np.array(q)[::-1] for q in(ys,W,zf,zb)]
    # 이마 밑 앞쪽은 앞머리 겉을 그대로 이어 내린다, 귀 밑 옆은 좁아진다
    k=ys<1.06;i=np.argmax(~k);zf[k]=np.maximum(zf[k],zf[i]-.35*(ys[i]-ys[k]));
    top=ys[-1]+.006;q=lambda a:PC(np.r_[ys,top],np.r_[g1(a,1.2),1e-4]);t=[q(zf),q(zb),q(W)];n=np.where(np.abs(A_.ravel())<90,2.2+float(os.environ.get("NF",".1"))*ss(90,55,np.abs(A_.ravel())),2.2);d=dirv(A_.ravel(),E_.ravel());lo=np.zeros(len(d))+.1;hi=np.zeros(len(d))+.8
    for _ in range(28):
        m=(lo+hi)/2;p=HO+d*m[:,None];y=np.clip(p[:,1],ys[0],top);a=[np.maximum(c(y),1e-4) for c in t];z=p[:,2];ok=(np.abs(p[:,0]/a[2])**n+np.abs(z/np.where(z>0,a[0],a[1]))**n<1)&(p[:,1]<top);lo=np.where(ok,m,lo);hi=np.where(ok,hi,m)
    T=G2(lo.reshape(A_.shape),(5,5),mode=('nearest','wrap'));T=(T+T[:,::-1])/2;T[-6:]=T[-6:].mean(1)[:,None];return T
def smax(a,b,k=.008):return k*np.logaddexp(a/k,b/k)
_f=D0+'/hull.npy'
H=Hull(np.load(_f)) if os.path.exists(_f) and not os.environ.get('NEWHULL') else Hull(hull0())
T_=H.T;H=Hull(smax(H.T,RS+.022))
_d=dirv(A_,E_);H.T=H.T-.031*np.exp(-(np.abs(_d[...,0]*H.T)/.042)**1.25)*ss(.05,.35,_d[...,1])*ss(-.75,-.45,_d[...,2])      # 가르마 골
def pick(k,P,h=None):
    """시안 화소들 → 그 시선이 겉부피와 만나는 방향"""
    h=h or H;uv=r2g(k,np.asarray(P,float).reshape(-1,2));p=PJ[k];c=p(HO[None])[0,2];lo=np.full(len(uv),c);hi=np.full(len(uv),c+700.)
    for _ in range(32):
        m=(lo+hi)/2;v=p.ray(uv,m)-HO;ok=np.linalg.norm(v,axis=1)<h(un(v));lo=np.where(ok,m,lo);hi=np.where(ok,hi,m)
    return list(un(p.ray(uv,lo)-HO))
# ---- 네 그림은 서로 조금씩 어긋난다(같은 끝이 앞·옆 그림에서 40~100화소 차이). 같은 자리끼리 짝지어, 그 면을 더 마주 보는 그림 쪽으로 기울인 자리에서 만나게 부드럽게 옮긴다
PAIR=[('front',(775,515),'side',(285,515)),('front',(855,415),'side',(404,422)),('front',(800,606),'side',(372,608)),('front',(680,325),'side',(212,325)),('front',(720,395),'side',(238,395)),('front',(640,155),'side',(345,160)),('front',(760,230),'side',(370,230)),('front',(800,290),'side',(378,290)),('front',(720,150),'side',(463,150)),('front',(780,200),'side',(497,200)),('front',(775,705),'side',(455,707)),
 ('back',(183,450),'side',(782,432)),('back',(287,545),'side',(838,535)),('back',(438,548),'side',(915,535)),('back',(250,682),'side',(735,670)),('back',(321,694),'side',(785,686)),('back',(403,714),'side',(818,712)),('back',(190,280),'side',(705,285)),('back',(230,200),'side',(662,200)),('back',(310,260),'side',(812,260)),('back',(350,180),'side',(770,180))]
def _mkwarp():
    from scipy.interpolate import RBFInterpolator as RB
    X={k:[] for k in PJ};Y={k:[] for k in PJ};ax=dict(front=np.array([0,0,1.]),side=np.array([1.,0,0]),back=np.array([0,0,-1.]))
    for a,p,b,q in PAIR:
        u,v=pick(a,p)[0],pick(b,q)[0];m=un(u+v);wa,wb=max(m@ax[a],.05)**2,max(m@ax[b],.05)**2;t=un(u*wa+v*wb)
        for k,s in((a,u),(b,v)):X[k].append(s);Y[k].append(t-s)
    for k,L in dict(front=[(500,y) for y in(100,200,350)]+[(518,580),(640,580),(560,250),(600,420)],back=[(490,y) for y in(120,300,500,700)],side=[(600,430),(585,560),(640,670),(560,250)]).items():
        for d in pick(k,L):X[k].append(d);Y[k].append(d*0)
    o={}
    for k in('front','side','back'):
        x,y=np.array(X[k]),np.array(Y[k])
        if k!='side':x=np.vstack([x,x*[-1,1,1]]);y=np.vstack([y,y*[-1,1,1]])
        o[k]=RB(x,y,kernel='linear',smoothing=.02)
    return o
_WP=None
def pk(k,P):
    global _WP
    if _WP is None:_WP=_mkwarp()
    d=np.array(pick(k,P));return list(un(d+_WP[k](d)))
if __name__=='__main__':
    print('겉부피',H.T.min(),H.T.max());P=HO+dirv(A_,E_)*H.T[...,None];print(P.reshape(-1,3).min(0),P.reshape(-1,3).max(0));print('두피와 사이 앞/옆/뒤/위',[(H.T-RS)[int((e+85)*2),180+a].round(3) for a,e in((0,20),(90,10),(180,10),(0,88),(0,50),(180,50),(90,50))])
