# 삐친 끝: 옆 그림에서 딴 꼬리 두 선 → 표면에서 떠올라 뾰족해지는 뿔. (아래선, 위선, 들림)
from scipy.spatial import cKDTree as KT_
from scipy.interpolate import PchipInterpolator as PC_
_a,_e=np.meshgrid(np.arange(4,172,.5),np.arange(-20,80,.5));_a,_e=_a.ravel(),_e.ravel();_d=dirv(_a,_e);_h=lambda d:rl(h,np.degrees(np.arctan2(d[:,0],d[:,2])),np.degrees(np.arcsin(np.clip(d[:,1],-1,1))));_P=HOx+_d*_h(_d)[:,None];_TD={}
for _k in 'SF':_u,_v=pj(_P,_k);_vd=vw.campos(_k)-_P;_ok=(_d*_vd).sum(1)>0;_TD[_k]=(KT_(np.stack([_u,_v],1)[_ok]),_d[_ok])
HN=(13,9) if os.environ.get('QUAD','1')=='1' else (34,13)
TIPS=[([(395,205),(418,235),(455,263),(492,275),(531,264)],[(452,150),(470,190),(490,225),(510,248),(531,264)],.036),
      ([(318,190),(327,235),(346,280),(380,312),(415,327),(459,327)],[(375,150),(385,195),(396,250),(416,290),(440,313),(459,327)],.021),
      ([(222,300),(230,340),(252,382),(290,409),(330,419),(369,413)],[(292,265),(300,300),(318,350),(340,386),(369,413)],.014),
      ([(330,395),(370,425),(410,441),(459,442)],[(392,340),(410,375),(428,408),(459,442)],.012)]
def _edge(p,nt,k='S'):
    p=np.array(p,float)*2;d=unwarp(k,_TD[k][1][_TD[k][0].query(p)[1]]);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(d,axis=0),axis=1))];q=PC_(s/s[-1],d,axis=0)(np.linspace(0,1,nt));q=np.stack([g1(q[:,i],1.2,mode='nearest') for i in range(3)],1);return q/np.linalg.norm(q,axis=1)[:,None]
def horn(L,U,lift,m,k_='S',nt=HN[0],nu=HN[1]):
    a,b=_edge(L,nt,k_),_edge(U,nt,k_);b[-1]=a[-1];t=np.linspace(0,1,nt);u=np.sin(np.linspace(-1,1,nu)*np.pi/2);k=((u+1)/2)[None,:,None];d=a[:,None]*(1-k)+b[:,None]*k;d/=np.linalg.norm(d,axis=-1)[...,None]
    w=np.linalg.norm(b-a,axis=1);A=np.sqrt(np.maximum(1-u**2,0));top=_h(d.reshape(-1,3)).reshape(nt,nu);th=(np.minimum(.030,w*.42)*(1-.45*ss(.6,1,t)))[:,None]
    up=lift*ss(.35,1,t)[:,None]**1.7+.008*ss(0,.3,t)[:,None];o=top+up-(.010+.008*(1-ss(.3,.7,t)))[:,None]*(1-A)-.02*(1-ss(0,.25,t))[:,None];lo=o-th*(.35+.65*A)-.004
    if m:d=d*[-1,1,1]
    P=HOx+d*o[...,None];Bt=HOx+d*lo[...,None];V=np.concatenate([P,Bt[:,::-1][:,1:-1]],1);n=V.shape[1];I=np.arange(nt*n).reshape(nt,n);Q=[[I[i,j],I[i,(j+1)%n],I[i+1,(j+1)%n],I[i+1,j]] for i in range(nt-1) for j in range(n)]
    for j in range((n-2)//2):
        Q.append([I[0,j+1],I[0,j],I[0,n-1-j],I[0,n-2-j]]);Q.append([I[-1,j],I[-1,j+1],I[-1,n-2-j],I[-1,n-1-j]])
    LK.append(dict(V=V.reshape(-1,3),Q=np.array(Q),t=np.zeros(nt*n),bot=np.tile(np.r_[np.zeros(nu),np.ones(n-nu)],nt)>0,grp=6,name=('왼쪽' if m else '오른쪽')+' 삐친 끝',nt=nt,m=n))
for L_,U_,lf in (TIPS if HN[0]>20 else TIPS[:2]):
    for m_ in(False,True):horn(L_,U_,lf,m_)

# 앞머리 끝: 앞 그림의 다발 두 선을 그대로 따라 뾰족하게 모은다
TF=[([(572,375),(593,400),(622,413),(654,410)],[(606,325),(615,372),(629,397),(654,410)],.010)]
for L_,U_,lf in (TF if HN[0]>20 else []):
    for m_ in(False,True):horn(L_,U_,lf,m_,'F')
