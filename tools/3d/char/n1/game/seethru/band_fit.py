"""시안의 머리띠를 앞·옆 그림에서 읽어 3차원 띠로 되살리고, 게임의 기운 원통 좌표(φ,s,r) 표로 바꾼다.
   python3 band_fit.py <시안 그림> <fin.npz: warp 뒤 머리> → band_ref.json (play/34-headband.js의 표)"""
import sys,json,cv2,numpy as np,os
from scipy.interpolate import PchipInterpolator as PI
from scipy.ndimage import gaussian_filter1d as G1
D=os.path.dirname(os.path.abspath(__file__));C=json.load(open(D+'/cam.json'));K=C['K'];PH=np.arctan2(.25,4);V0=C['front'][1];U0,US=C['front'][0],C['side'][0]
im=cv2.imread(sys.argv[1]);W,H=840,750;R=[cv2.resize(im[30:280,a:a+280],(W,H),interpolation=cv2.INTER_CUBIC) for a in(180,690)]
def mask(i):
    g=i.astype(int);m=((g.min(2)>168)&(g[...,2]-g[...,0]>-4)&(g[...,2]-g[...,0]<40)&(g.max(2)-g.min(2)<34)).astype('u1');m[470:]=0
    n,l,s,_=cv2.connectedComponentsWithStats(m);k=max((k for k in range(1,n) if s[k,0]>0 and s[k,1]>0),key=lambda k:s[k,4]);return l==k
mf,ms=mask(R[0]),mask(R[1])
# 옆: 행마다 앞 모서리·뒤 모서리
vs=np.arange(120,424);sL=np.array([np.where(ms[v])[0][0] for v in vs],float);sR=np.array([np.where(ms[v])[0][-1] for v in vs],float)
vr=np.arange(72,424);rR=np.array([np.where(ms[v])[0][-1] for v in vr],float)
sL,rR=G1(sL,4),G1(rR,4)
# 앞: 가운데에서 바깥으로 각도마다 안쪽·바깥 경계(좌우 평균)
c=(U0,330.);th=np.radians(np.arange(0,91,1.5));rr=np.arange(60,460,.5)
def pol(sg):
    I,O=[],[]
    for a in th:
        x=np.clip(np.round(c[0]+sg*np.sin(a)*rr).astype(int),0,W-1);y=np.clip(np.round(c[1]-np.cos(a)*rr).astype(int),0,H-1);h=np.where(mf[y,x]&(rr>200))[0]
        I.append(rr[h[0]] if len(h) else np.nan);O.append(rr[h[-1]] if len(h) else np.nan)
    return np.array(I),np.array(O)
a,b=pol(1),pol(-1);In=G1((a[0]+b[0])/2,2);Ou=G1((a[1]+b[1])/2,2)
def XV(r):
    x=np.sin(th)*r*K;v=c[1]-np.cos(th)*r;return x,v
# 옆 끝은 띠가 화면과 나란해 두께가 몇 화소뿐이다 — 각도 대신 행마다 안팎 가로 거리(좌우 평균)를 읽어 잇는다
LV=np.array([315,330,345,360,375,390,405,420.]);LI=np.array([284,286,287.5,288,287.5,286,284,281.]);LO_=np.array([291,292,293,292.5,291.5,290,288,285.])
N0=int(np.argmax(np.degrees(th)>=85.5))
def solve(r,vv,uu,L):
    """앞 그림의 (x,v)와 옆 그림의 (z,v)를 높이로 맞춘다"""
    x,v=XV(r);x=np.r_[x[:N0],L*K];v=np.r_[v[:N0],LV];zf=PI(vv,(US-uu)*K,extrapolate=True);z=np.full_like(x,.3)
    for _ in range(30):
        y=((V0-v)*K+z*np.sin(PH))/np.cos(PH);vside=V0-(y*np.cos(PH)-x*np.sin(PH))/K;z=.5*z+.5*zf(np.clip(vside,vv[0],vv[-1]))
    return np.stack([x,y,z],-1)
F=solve(In,vs,sL,LI);B=solve(Ou,vr,rR,LO_)
# 우리 귀는 시안보다 뒤에 있다(뒷머리 앞선을 뒤로 물린 만큼: v240 +22, 330 +36, 410 +48). 띠도 같은 만큼 뒤로 — 시안처럼 띠 뒤선이 뒷머리 앞선을 따라 귀 뒤로 들어간다
sh=PI([60,110,240,330,410,470],[0,0,21,36,49,56])
for E in(F,B):
    v=V0-(E[:,1]*np.cos(PH)-E[:,0]*np.sin(PH))/K;E[:,2]-=sh(np.clip(v,60,470))*K
TI=float(sys.argv[3]) if len(sys.argv)>3 else .47;CC=np.array([0,.868,.075]);ct,st=np.cos(TI),np.sin(TI)
def cyl(P):
    x=P[:,0];y=P[:,1]-CC[1];z=P[:,2]-CC[2];u=y*ct+z*st;return np.arctan2(x,u),-y*st+z*ct,np.hypot(x,u)
fF,sF,rF=cyl(F);fB,sB,rB=cyl(B)
f=np.load('/tmp/fin.npz');V,T=f['V'],f['F'].astype(int);nm=f['names'][f['K'][T[:,0]]]
# 머리 겉면(φ,s)
NP,NS,PM,SM=112,47,2.2,.24;ph,s_,r_=cyl(V);G=np.zeros((NP,NS));t=np.stack([ph[T],s_[T],r_[T]],-1);ok=(np.ptp(t[...,0],1)<1.5)&(t[...,1].min(1)<SM)&(t[...,1].max(1)>-SM);t=t[ok]
for i in range(13):
    for j in range(13-i):
        q=t[:,0]*(1-i/12-j/12)+t[:,1]*i/12+t[:,2]*j/12;a=np.round((q[:,0]+PM)/(2*PM)*(NP-1)).astype(int);b=np.round((q[:,1]+SM)/(2*SM)*(NS-1)).astype(int);h=(a>=0)&(a<NP)&(b>=0)&(b<NS);np.maximum.at(G,(a[h],b[h]),q[h,2])
at=lambda f_,s:G[np.clip(np.round((f_+PM)/(2*PM)*(NP-1)).astype(int),0,NP-1),np.clip(np.round((s+SM)/(2*SM)*(NS-1)).astype(int),0,NS-1)]
for i in [*range(0,N0,6),*range(N0,len(F))]:
    print('%.2f F s%.3f r%.3f 머리%.3f | %.2f B s%.3f r%.3f 머리%.3f(뒤 %.3f)'%(fF[i],sF[i],rF[i],at(fF[i],sF[i]),fB[i],sB[i],rB[i],at(fB[i],sB[i]),at(fB[i],sB[i]-.03)),F[i].round(3),B[i].round(3))
np.savez('/tmp/bandref.npz',F=F,B=B,cF=np.stack([fF,sF,rF]),cB=np.stack([fB,sB,rB]),G=G)
# ---- 게임 표: φ마다 가운데 s, 반폭, 겉면에서 띠 바깥까지 깊이(앞·뒤 모서리). 게임과 같은 고른 겉면 M으로 잰다
S_=np.zeros_like(G);E=np.zeros_like(G)
for a in range(-2,3):
    for b in range(-1,2):E=np.maximum(E,G[np.clip(np.arange(NP)+a,0,NP-1)][:,np.clip(np.arange(NS)+b,0,NS-1)])
M=G1(G1(E,3.2,axis=0,mode='nearest'),4,axis=1,mode='nearest')
from scipy.ndimage import map_coordinates as MC
Mt=lambda f_,s:MC(M,[(np.asarray(f_)+PM)/(2*PM)*(NP-1),(np.asarray(s)+SM)/(2*SM)*(NS-1)],order=1,mode='nearest')
g=np.arange(0,1.81,.1);e=g<=1.44
def tab(f_,v):
    o=np.argsort(f_);f_,v=f_[o],v[o];k=np.r_[True,np.diff(f_)>1e-4];return PI(f_[k],v[k],extrapolate=True)(g)
a,b=tab(fF,sF),tab(fB,sB);dF,dB=tab(fF,Mt(fF,sF)-rF),tab(fB,Mt(fB,sB)-rB)
sc,hw=(a+b)/2,(a-b)/2
# 끝: 시안은 귀 위 머리 밑으로 사라진다. 우리는 귀 뒤로 돌아 귀 중간에서 뭉툭하게 끝난다(사용자)
i0=np.where(e)[0][-1];sc=PI(np.r_[g[:i0+1],1.66,1.80],np.r_[sc[:i0+1],-.021,-.006])(g);hw=PI(np.r_[g[:i0+1],1.6,1.80],np.r_[hw[:i0+1],.0115,.0110])(g);dF[i0+1:]=dF[i0];dB[i0+1:]=dB[i0]
sm=lambda v:np.r_[v[0],G1(np.r_[v[::-1],v],.6)[len(v)+1:]]
o={k:[round(float(x),4) for x in sm(v)] for k,v in dict(sc=sc,hw=hw,dF=dF,dB=dB).items()};o.update(TI=TI,C=CC.tolist());json.dump(o,open(D+'/band_ref.json','w'));print(json.dumps(o))
