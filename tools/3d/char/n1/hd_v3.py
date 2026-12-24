"""새 머리 2차: 애니 얼굴 구조. 높이 h(턱 0 → 정수리 1)마다 반폭·앞·뒤를 정한 단면 + 눈자리·코·입가·볼·턱.
이마는 둥글게 나오고 눈자리에서 들어갔다가 코끝으로, 입가를 지나 작은 턱으로. 정면은 귀 밑에서 턱까지 길게 좁아진다"""
import numpy as np,json,os
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
from body2 import ss
K=dict(H=.955,Y0=.560,Z=.002)
if os.path.exists('K.json'):K.update(json.load(open('K.json')))
H=K['H'];Y0=K['Y0'];ZO=K['Z']
hh=[0,.04,.08,.12,.18,.25,.33,.40,.50,.60,.70,.80,.88,.95,1]
_W=[0,.245,.335,.388,.426,.442,.447,.451,.4570,.4520,.430,.383,.325,.218,0]
_F=[0,.336,.394,.413,.426,.437,.445,.451,.4635,.4640,.442,.391,.316,.204,0]
_B=[0,.185,.262,.322,.385,.430,.460,.479,.4920,.4920,.470,.418,.344,.226,0]
_NF=[2.,2.05,2.12,2.2,2.3,2.36,2.36,2.34,2.25,2.15,2.1,2.05,2.,2.,2.]
_t=np.arccos(1-2*np.array(hh));_g=np.linspace(-.3,np.pi+.3,1201)
def _mk(v,odd=True):
    c=CubicSpline(_t,v,bc_type='natural')(_g.clip(0,np.pi));
    if odd:c=np.where(_g<0,-np.interp(-_g,_g,c),np.where(_g>np.pi,-np.interp(2*np.pi-_g,_g,c),c))
    c=gaussian_filter1d(c,22);return lambda h:np.interp(np.arccos(1-2*np.clip(h,0,1)),_g,c)
Wf,Ff,Bf,Nf=_mk(_W),_mk(_F),_mk(_B),_mk(_NF,False)
HO=np.array([0,Y0+.50*H,ZO])
g=lambda a,s:np.exp(-(a/s)**2)
def head_f(p):
    q=(p-[0,Y0,ZO])/H;x,h,z=np.abs(q[...,0]),q[...,1],q[...,2]
    lo=ss(.34,.02,h);h=h-.052*ss(.20,-.20,z)*lo+.014*ss(.06,.34,z)*g(x,.22)*lo          # 턱 밑면은 목 쪽으로 올라간다
    r=np.hypot(x,z)+1e-9;s,c=x/r,z/r;w=Wf(h)*(1-.17*ss(.06,-.32,z)*ss(.36,.10,h));d=np.where(c>=0,Ff(h),Bf(h));n=np.where(c>=0,Nf(h),2.08);R=((s/np.maximum(w,1e-4))**n+(np.abs(c)/np.maximum(d,1e-4))**n)**(-1/n)
    return np.where((h<=0)|(h>=1),.3,r-R)
def ray(d,o=HO,f=head_f):
    lo=np.zeros(len(d));hi=np.full(len(d),1.)
    for _ in range(44):m=(lo+hi)/2;v=f(o+d*m[:,None]);lo=np.where(v<0,m,lo);hi=np.where(v<0,hi,m)
    return (lo+hi)/2
def feat(P):
    """얼굴 굴곡(머리 높이 비율)"""
    q=(P-[0,Y0,ZO])/H;x,h,z=np.abs(q[:,0]),q[:,1],q[:,2];fr=ss(.02,.20,z);D=np.zeros_like(P)
    eye=-.0290*g(h-.385,np.where(h>.385,.085,.070))*(.78+.22*ss(.03,.16,x))*(1-ss(.38,.47,x))
    nb=.0030*g(x,.034)*g(h-.330,.055)
    nose=.0265*g(x,np.where(h<.262,.026,.022+.02*np.clip(h-.262,0,.1)))*g(h-.262,np.where(h>.262,.046,.0240))
    mz=.0100*g(x,.095)*g(h-.165,.050);sub=-.0060*g(x,.085)*g(h-.090,.020);chin=.0190*g(x,.095)*g(h-.042,.042)
    D[:,2]=(eye+nb+nose+mz+sub+chin)*fr
    ck=.0400*g(x-.305,.115)*g(h-np.where(h>.195,.195,.195),np.where(h>.195,.082,.078))*fr;D[:,0]=np.sign(P[:,0])*ck*.64;D[:,2]+=ck*.56;D[:,1]-=ck*.12
    tp=-.0080*g(h-.40,.085)*ss(.34,.42,x)*ss(-.05,.12,z);D[:,0]+=np.sign(P[:,0])*tp    # 관자놀이 살짝 들어감
    bk=ss(-.04,-.20,z);D[:,2]+=.0120*g(h-.150,.060)*bk*ss(.42,.20,x)   # 목덜미 오목
    return D*H
def surf(d,lift=0):
    P=HO+d*ray(d)[:,None];P=P+feat(P);return P+(d*lift if lift else 0)
def normals(d,e=2e-3):
    a=np.cross(d,[0,1.,.013]);a/=np.linalg.norm(a,axis=1)[:,None];b=np.cross(d,a);u=lambda v:v/np.linalg.norm(v,axis=1)[:,None];n=np.cross(surf(u(d+a*e))-surf(u(d-a*e)),surf(u(d+b*e))-surf(u(d-b*e)));n*=np.sign((n*d).sum(1))[:,None];return u(n)
from hd_v1 import cubesphere
def head(n=26):
    d,Q=cubesphere(n);
    # 얼굴 앞은 칸을 모은다(코·입 언저리)
    f=np.array([0,-.36,.933]);c=d@f;d=d+f*(.30*ss(.35,1.,c))[:,None]*np.maximum(c,0)[:,None];d/=np.linalg.norm(d,axis=1)[:,None];return surf(d),Q,normals(d)
def ear(n=8):
    d,Q=cubesphere(n);P=d*[.030,.087,.062]
    r=np.hypot(d[:,1],d[:,2]*1.05);out=d[:,0]>0;P[:,0]-=np.where(out,.024*np.clip(1-(r/.74)**2,0,1)**1.1,0);P[:,1]*=1+.12*np.clip(d[:,1],0,1);P[:,2]*=1-.34*np.clip(-d[:,1],0,1);P[:,2]-=.012*np.clip(-d[:,1],0,1)*0
    a=np.deg2rad(-46);R=np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]]);b=np.deg2rad(-10);Rz=np.array([[np.cos(b),-np.sin(b),0],[np.sin(b),np.cos(b),0],[0,0,1]]);c=np.deg2rad(8);Rx=np.array([[1,0,0],[0,np.cos(c),-np.sin(c)],[0,np.sin(c),np.cos(c)]]);P=P@Rx.T@R.T@Rz.T*(H/.87)
    t=np.array([1,(.335-.5)/.43,+.092/.43]);t/=np.linalg.norm(t);P=P+surf(t[None])[0]+np.array([.024,0,-.004])
    return np.concatenate([P,P*[-1,1,1]]),np.concatenate([Q,(Q+len(P))[:,::-1]])
