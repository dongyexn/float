from fit import *
from scipy.interpolate import RegularGridInterpolator as RG,griddata
from scipy.ndimage import gaussian_filter as GF
C0=np.array([0,.93,ZC])
# 우리 두상의 단면 모양(폭·앞·뒤로 나눈 값): 높이 × 방위
def section(P,T,y):
    t=P[T];s=t[:,:,1]-y;q=[]
    for a,b in((0,1),(1,2),(2,0)):
        m=s[:,a]*s[:,b]<0;k=(s[m,a]/(s[m,a]-s[m,b]))[:,None];q.append(t[m,a]+(t[m,b]-t[m,a])*k)
    return np.concatenate(q)
AZ=np.radians(np.arange(0,181,3.));HY=np.linspace(.60,1.30,36);SH=[]
for y in HY:
    q=section(P0,sk,y);w=abs(q[:,0]).max();e=abs(abs(q[:,0])-.07)<.02;f=q[e,2].max()+.006;b=q[:,2].min();X=abs(q[:,0])/w;Z=(q[:,2]-ZC);Z=np.where(Z>0,Z/(f-ZC),Z/(ZC-b));a=np.arctan2(X,Z);o=np.argsort(a);r=np.hypot(X,Z);SH.append(np.interp(AZ,a[o],r[o]))
SH=GF(np.array(SH),(2,1.5),mode='nearest');SHI=RG((HY,AZ),SH)
PT,PB=101.4,346.2      # 정수리·턱 밑 끝(그림 y)
_p=np.r_[np.linspace(PT,108,60),np.linspace(108.2,330,300),np.linspace(330.2,PB,90)][::-1];Y1=yh(_p)
def cap(v,p0,p1):
    """끝을 둥글게 닫는다"""
    v=v.copy();t=_p<p0;v[t]=np.interp(p0,_p[::-1],v[::-1])*np.sqrt(np.clip((_p[t]-PT)/(p0-PT),0,1));u=_p>p1;v[u]=np.interp(p1,_p[::-1],v[::-1])*(1-np.clip((_p[u]-p1)/(PB-p1),0,1)**2.2)**(1/2.2);return np.maximum(v,1e-4)
WD=np.zeros(len(Y1));W0=cap(rw(Y1),107,344.5);W1=W0.copy();F1=ZC+cap(rfb(Y1)-ZC,107,339);B1=ZC-cap(ZC-rb(Y1),107,331)
YI=lambda y:np.interp(y,YM(np.linspace(.5,1.45,300)),np.linspace(.5,1.45,300))
def tune(p,n=7):
    """완성된 면의 정면 윤곽을 다시 재서 레퍼런스와 어긋난 만큼 단면 폭을 고친다"""
    global W1,F1,B1
    T=I0[MAIN[I0].all(1)];yy=np.r_[np.linspace(yh(343),yh(108),170)]
    for i in range(n):
        P=build(p,ears=False);A=prof(P,T,yy)[:,0];Q=prof(P,T,yy);bk=ss(yh(334),yh(322),yy);B1=np.minimum(B1+.9*np.interp(Y1,yy,gf((rb(yy)-Q[:,2])*bk,1.5)),ZC-1e-4);fk=ss(.66,.62,yy);F1=np.maximum(F1+.9*np.interp(Y1,yy,gf((rf(yy)-Q[:,1])*fk,1.)),ZC+1e-4);d=gf(rw(yy)-A,1.5);W1=np.maximum(W1+.9*np.interp(Y1,yy,d),1e-4);print('폭 오차 px',(abs(d)/S).max().round(2),(abs(d)/S).mean().round(2))
def rad(y,a,p):
    """새 단면: 높이 y, 방위 a(0 앞)에서 가운데 축까지 거리"""
    w=np.interp(y,Y1,W1);f=np.interp(y,Y1,F1)-ZC;b=ZC-np.interp(y,Y1,B1);sx=np.abs(np.sin(a));cz=np.cos(a);d=np.where(cz>0,f,b)
    ax=sx/np.maximum(w,1e-4);az=cz/np.maximum(d,1e-4);an=np.arctan2(ax,az);n=SHI(np.stack([np.clip(YI(y),HY[0],HY[-1]),an],-1))
    # 볼 아래(턱 모서리)를 둥글린다: 레퍼런스 비스듬한 윤곽
    n=n*(1-p.get('lc',0)*ss(.72,.60,y)*np.sin(2*np.clip(an,0,np.pi/2))**2)
    n=n*(1-p.get('bc',0)*np.sin(2*np.clip(an-np.pi/2,0,np.pi/2))**2)
    return n/np.hypot(ax,az)
def ray(d,p,n=260):
    """C0에서 방향 d로 쏴서 새 겉면까지 거리"""
    lo=np.zeros(len(d));hi=np.full(len(d),.75);a=np.arctan2(np.abs(d[:,0]),d[:,2]);h=np.hypot(d[:,0],d[:,2])
    T=np.linspace(.02,.62,n);ins=np.zeros((len(d),n),bool)
    for i,t in enumerate(T):y=C0[1]+d[:,1]*t;ins[:,i]=(y>Y1[0])&(y<Y1[-1])&(h*t<rad(np.clip(y,Y1[0],Y1[-1]),a,p))
    j=np.argmax(~ins,1);lo=T[np.maximum(j-1,0)];hi=T[j]
    for _ in range(14):m=(lo+hi)/2;y=C0[1]+d[:,1]*m;k=(y>Y1[0])&(y<Y1[-1])&(h*m<rad(np.clip(y,Y1[0],Y1[-1]),a,p));lo=np.where(k,m,lo);hi=np.where(k,hi,m)
    return (lo+hi)/2
def ang(q):h=np.hypot(q[:,0],q[:,2]);return np.degrees(np.arctan2(np.abs(q[:,0]),q[:,2])),np.degrees(np.arctan2(q[:,1],h))
mb=max(np.unique(L[SK]),key=lambda l:(L==l).sum());MAIN=SK&(L==mb);FL=SK&~MAIN
def lap():
    global _W
    try:return _W
    except NameError:pass
    import scipy.sparse as sp
    T=I0[MAIN[I0].all(1)];_,iv=np.unique(np.round(P0*4e4).astype(int),axis=0,return_inverse=True);iv=iv.ravel();f=iv[T];n=iv.max()+1;e=np.r_[f[:,:2],f[:,1:],f[:,[2,0]]];e=np.unique(np.sort(e,1),axis=0);W=sp.csr_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n));d=np.asarray(W.sum(1)).ravel();fi=np.zeros(n,int);fi[iv]=np.arange(len(iv));_W=(sp.diags(1/np.maximum(d,1))@W,iv,fi,d>0);return _W
def relax(P,w,it):
    W,iv,fi,ok=lap();Q=P[fi].copy();w=(w[fi]*ok)[:,None]
    for _ in range(it):
        Q=Q+w*(W@Q-Q)
    R=P.copy();R[MAIN]=Q[iv][MAIN];return R
def taubin(P,w,it):
    W,iv,fi,ok=lap();Q=P[fi].copy();w=(w[fi]*ok)[:,None]
    for _ in range(it):
        for l in(.5,-.52):Q=Q+l*w*(W@Q-Q)
    R=P.copy();R[MAIN]=Q[iv][MAIN];return R
def smooth(P):
    """턱 밑과 정수리만 매끈하게(부피 유지). 목 둘레 고리는 고정"""
    r=np.hypot(P[:,0],P[:,2]-ZC);y=P[:,1];hold=ss(.07,.12,r);return taubin(P,np.maximum(ss(.72,.64,y)*hold,ss(1.25,1.33,y)),40)
def build(p=None,ears=True):
    p=p or {};P=P0.copy();q=P0[MAIN].copy();q[:,1]=YM(np.clip(q[:,1],.45,1.8));d=q-C0;d/=np.linalg.norm(d,axis=1)[:,None]
    # 목 둘레는 우리 목에 이어지게 남긴다
    N=C0+d*ray(d,p)[:,None];r=np.hypot(P0[MAIN][:,0],P0[MAIN][:,2]-ZC);k=1-(1-ss(.075,.15,r))*ss(.66,.60,P0[MAIN][:,1]);N=P0[MAIN]*(1-k[:,None])+N*k[:,None]
    P[MAIN]=N
    x,y,z=P.T;m=MAIN&(P0[:,2]>.12);fr=ss(.12,.30,P0[:,2])
    e=p.get('e',.0)*ss(.03,p.get('ex',.17),abs(x))*ss(p.get('e0',.67),p.get('e1',.80),y)*ss(p.get('e3',1.10),p.get('e2',.86),y)*fr-p.get('ck',0)*np.exp(-((abs(x)-.17)/.09)**2-((y-p.get('cy',.70))/.06)**2)*fr;P[m,2]-=e[m]
    T=I0[MAIN[I0].all(1)]
    for it in range(5):
        h=np.linspace(.60,1.12,150);A=prof(P,T,h)[:,1];dl=gf((gf(rfb(h),6) if p.get('flat') else rf(h))-A,1.0);yy=P[:,1];dd=np.interp(yy,h,dl,left=0,right=0)*ss(1.12,1.0,yy);nz=ss(.655,.69,yy)*ss(.815,.775,yy);w=(.12 if p.get('flat') else p.get('nw',.027)+(1-nz)*.12);P[m,2]+=(dd*np.exp(-(P[:,0]/w)**2)*fr*ss(.594,.622,yy))[m]
    P=smooth(P)
    if FL.any():
        # 목-머리 이음 살: 머리 밑면이 움직인 만큼 따라간다
        u=(P0[MAIN][:,1]<.80)&(P0[MAIN][:,1]>0);a=P0[MAIN][u];g=griddata(a[:,[0,2]],(P[MAIN]-P0[MAIN])[u],P0[FL][:,[0,2]],'linear',fill_value=0);w=ss(.05,.13,np.hypot(P0[FL][:,0],P0[FL][:,2]-ZC));P[FL]+=g*w[:,None]
    if ears:P[EAR]=ear(p)
    return P
def ear(p):
    """귀: 우리 모양 그대로, 레퍼런스 자리·크기로(좁아진 두상에 붙인다)"""
    Q=P0[EAR].copy();s=np.sign(Q[:,0]);X=abs(Q[:,0]);c=np.array([X.mean(),Q[:,1].mean(),Q[:,2].mean()]);v=np.stack([X,Q[:,1],Q[:,2]],1)-c;t=p.get('eyaw',0.);
    v=v*p.get('es',1.);co,si=np.cos(t),np.sin(t);v=np.stack([v[:,0]*co-v[:,2]*si,v[:,1],v[:,0]*si+v[:,2]*co],1);o=v+np.array([p.get('ear_x',.338),p.get('ear_y',.800),p.get('ear_z',.030)]);o[:,0]*=s;return o
def radial(P,A,E):
    q=P[MAIN]-C0;a,e=ang(q);r=np.linalg.norm(q,axis=1);aa=np.r_[a,-a,360-a];ee=np.r_[e,e,e];g=griddata((aa,ee),np.r_[r,r,r],(A,E),'linear');b=np.isnan(g);g[b]=griddata((aa,ee),np.r_[r,r,r],(A[b],E[b]),'nearest');return g
def hairwarp(P1):
    ga,ge=np.meshgrid(np.arange(0,181,4.),np.arange(-60,91,4.),indexing='ij');R=GF(radial(P1,ga,ge)/radial(P0,ga,ge),(1.5,1.5),mode='nearest');f=RG((ga[:,0],ge[0]),R,bounds_error=False,fill_value=None)
    def g(Q):
        q=Q-C0;yl=np.maximum(Q[:,1],.78);qq=q.copy();qq[:,1]=yl-C0[1];a,e=ang(qq);k=f(np.c_[a,np.clip(e,-60,90)]);o=q*k[:,None];lo=ss(.80,.62,Q[:,1])[:,None];o2=np.stack([q[:,0]*k,q[:,1]+0,q[:,2]*k],1);return C0+o*(1-lo)+o2*lo
    return g
if __name__=='__main__':
    print('귀',np.abs(P0[EAR]).mean(0),P0[EAR].min(0),P0[EAR].max(0),'이음',FL.sum(),len(np.unique(L[SK])))
    hd=I0[(np.arange(len(P0))>=NB)[I0].all(1)];cyp=YB-(.95-Y0)/S;R={'front':(158.5,cyp,0),'side':(721,cyp,-np.pi/2),'q45':(441,cyp,0),'q135':(994,cyp,0)};rows=[]
    for nm,p in(('기본',{}),('B',dict(e=.03,lc=.05)),('C',dict(e=.045,lc=.09,ck=.006))):
        P=build(p);o=[]
        for k,(cx,cy_,ry) in R.items():
            r=refsil(k,cx,cy_);best=None
            for a in([ry] if k in('front','side') else np.radians(np.arange(-24,-52,-4) if k=='q45' else np.arange(-120,-150,-4))):
                a_=sil(P,hd,a)
                for dx in(range(-16,17,2) if k[0]=='q' else [0]):
                    b=np.roll(a_,dx,1);n=slice(0,430);iou=(b[n].astype(bool)&r[n]).sum()/(b[n].astype(bool)|r[n]).sum()
                    if best is None or iou>best[0]:best=(iou,np.degrees(a),dx,b)
            iou,a,dx,b=best;print(nm,k,round(iou,4),round(a),dx);im=np.full((600,600,3),255,np.uint8);im[b>0]=(190,215,240);c,_=cv2.findContours(r.astype(np.uint8),0,1);cv2.drawContours(im,c,-1,(150,30,200),2);o.append(im[60:520,80:520])
        rows.append(cv2.hconcat(o))
    cv2.imwrite('t2.png',cv2.vconcat(rows))
