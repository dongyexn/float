"""시안 3면 → 자동 헤어: 윤곽에서 부피, 색에서 머리 영역, 명암에서 결(밝은 곳=볼록, 어두운 곳=골)을 읽어 두상 위 높이로 새긴다. 손으로 찍는 점 없음(윤곽 제외)."""
import os,sys,time;t0=time.time()
ST=os.environ.get('ST','1')
from sheet import *
import sheet
from scipy.ndimage import gaussian_filter as G,map_coordinates as mc,label,binary_opening,binary_fill_holes
from PIL import Image
AMP=float(os.environ.get('AMP','.085'));src=Image.open(f'/home/claude/new/hair/ref/r{ST}.png').convert('RGB');X0=dict(F=0,S=700,B=1400);D_,M_={},{}
for k in 'FSB':
    a=np.asarray(src.crop((X0[k],0,X0[k]+700,700)).resize((1400,1400),Image.LANCZOS)).astype(float);L=G(np.log(a.mean(2)+10),2.5)
    m=(a.mean(2)<122)&(a[...,2]<a[...,0]+4)&(a[...,0]-a[...,2]<75);m=binary_opening(m,iterations=11 if k=='F' else 5);lb,n=label(m);m=lb==np.argmax(np.bincount(lb.ravel())[1:])+1;m=binary_fill_holes(m) if k=='B' else m
    w=m.astype(float)
    bl_=lambda s:G(L*w,s)/np.maximum(G(w,s),1e-3)
    d=1.0*(bl_(3)-bl_(16))+.9*(bl_(16)-bl_(52));from scipy.ndimage import distance_transform_edt as edt_;ix=edt_(~binary_opening(m,iterations=3),return_distances=False,return_indices=True);dd_=np.clip(d,-.42,.32);D_[k]=G(dd_[tuple(ix)],1.2);sky=(a.min(2)>205)&(a[...,2]>a[...,0]);M_[k]=np.maximum(G(w,3),G(sky.astype(float),2))
    Image.fromarray(np.uint8(np.clip(128+D_[k]*300,0,255)*m)).resize((700,700)).save(f'/tmp/rl{k}.png')
_p=np.array([q7(*q) for q in OS]);_a=np.degrees(np.arctan2(_p[:,1],-_p[:,0]));_a=np.where(_a<-60,_a+360,_a);_o=np.argsort(_a);SA,SR=_a[_o],np.hypot(*_p.T)[_o];_k=np.r_[True,np.diff(SA)>.4];SP=PC(SA[_k],SR[_k]);SL=(SA[_k][0],SA[_k][-1]);CS_=np.maximum(np.where(GA>95,1,cs),.90);CF_=np.clip(cf,.90,1.05)
def href(d):   # 시안 쪽 부피(우리 두상 여유 없이)
    el=np.degrees(np.arcsin(np.clip(d[...,1],-1,1)));h=np.hypot(d[...,0],d[...,2])+1e-9;c,s=d[...,2]/h,np.abs(d[...,0])/h;aS=np.where(c>=0,el,180-el);S_=lambda a:SP(np.clip(a,*SL))*np.interp(a,GA,CS_);rs=S_(aS);f,a0,a1,_,_=sheet._f;e=np.clip(el,a0,min(a1,88));rf=f(e)*np.interp(e,GA,CF_);top=S_(np.full_like(el,90.));rf=rf+(top-rf)*ss(70,90,el);return (s**2/rf**2+c**2/rs**2)**-.5
def sample(d):
    p=d*href(d)[...,None];e=1e-3;out=np.zeros(d.shape[:-1]);mk=np.zeros_like(out);W=np.zeros_like(out)+1e-6;x,y,z=p[...,0],p[...,1],p[...,2]
    for k,(a,q,pw) in dict(F=(x,z,1.),S=(-z,np.abs(x),1.),B=(-x,-z,1.)).items():
        s=DC/(DC-q);u=350+a*s*700;v=350-(y-Y0)*s*700;c=np.clip(q/np.linalg.norm(p,axis=-1),0,1)
        if k=='F':c=c*1.0
        w=ss(.18,.75,c)**2+1e-7;I=[np.clip(v*2,0,1399),np.clip(u*2,0,1399)];out+=w*mc(D_[k],I,order=1);mk+=w*mc(M_[k],I,order=1);W+=w
    return out/W*(W/(W+.12)),mk/W
na,ne=1440,720;AZ=np.linspace(-180,180,na,endpoint=False);EL=np.linspace(-75,89.9,ne);A2,E2=np.meshgrid(AZ,EL);d=dirv(A2.ravel(),E2.ravel());det,mk=sample(d);det=det.reshape(ne,na);mk=mk.reshape(ne,na)
np.savez('/tmp/relief.npz',det=det,mk=mk);print('읽기',round(time.time()-t0,1),'초')
exec(open('perm3.py').read().split('def bl(')[0].split('from trace2 import K')[1])
HH=(H(d)).reshape(ne,na);RR=R(d).reshape(ne,na);hl_=hl(A2.ravel()).reshape(ne,na);az=np.abs(A2)
low=RR+.006+.010*(1-np.exp(-np.maximum(E2-hl_,0)/3))
lay=ss(-30,-12,E2)                                      # 뒤 밑단 아래는 짧게 친 부분
top=HH+AMP*det*1.0
front=ss(70,55,az)*ss(62,48,E2);hair=mk*front+(1-front)
h=low+(np.maximum(top,low)-low)*np.where(front>0,ss(.35,.65,hair),1)
cut=np.maximum(ss(-36,-24,E2)*ss(55,75,az),np.maximum(front*ss(-30,-20,E2),ss(30,46,E2)));h=low+(h-low)*cut
valid=((E2>hl_)&~((mk<.5)&(az<22)&(E2<42)&(E2>10)))|((mk>.5)&(az<66)&(E2>-8));np.savez('/tmp/hm.npz',h=h,valid=valid,low=low)
import clay
from scipy.ndimage import distance_transform_edt as edt
sd=(edt(~valid)-edt(valid))*np.radians(EL[1]-EL[0])*.45
def rl(a,e,F):return mc(F,[(e+75)/(EL[1]-EL[0]),(a+180)/360*na],order=1,mode='grid-wrap')
def field(p,r,dd):
    a=np.degrees(np.arctan2(dd[:,0],dd[:,2]));e=np.clip(np.degrees(np.arcsin(np.clip(dd[:,1],-1,1))),-74.9,89.8);hh=rl(a,e,h);lo=np.minimum(rl(a,e,low)-.03,hh-.055);return np.maximum(np.maximum((r-hh)*.75,lo-r),rl(a,e,sd))
flow.LK.clear();clay.clay(os.environ.get('OUT','/tmp/perm.npz'),hl,None,field=field);print('전체',round(time.time()-t0,1),'초')
