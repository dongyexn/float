"""보브컷 도구(petal.py·opt.py)를 게임 좌표에서 돌리기 위한 두상: R(방향) = 가운데 HO에서 살까지 거리"""
import json,base64,os,numpy as np
from types import SimpleNamespace
from scipy.ndimage import map_coordinates as mc
D0=os.path.dirname(os.path.abspath(__file__));SRC=os.environ.get('HSRC',D0+'/../../../n1game.json');D=json.load(open(SRC))
u=lambda s,t:np.frombuffer(base64.b64decode(s),t).copy();HO=np.array([0,1.10,.05])
ss=lambda a,b_,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b_-a),0,1))
def dirv(a,e):a,e=np.radians(a),np.radians(e);return np.stack([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)],-1)
_h=D['head'];_c=np.array(_h['c']);_H=u(_h['r'],'<i2').reshape(_h['nv'],_h['nu'])/32768
def hgt(P):
    o=np.array([0,.80,.10]);v=P-o;l=np.linalg.norm(v,axis=-1)+1e-9;w=(1-(v[...,2]*.893-v[...,1]*.45)/l)/2;q=o+v*(1-.065*w*np.minimum(1,l/.25))[...,None]-_c;l=np.linalg.norm(q,axis=-1)
    fu=(np.arctan2(q[...,0],q[...,2])/(2*np.pi)%1)*_h['nu'];fv=np.arccos((q[...,1]/l).clip(-1,1))/np.pi*(_h['nv']-1);i=np.floor(fu).astype(int);j=np.floor(fv).astype(int).clip(0,_h['nv']-2);f=fu-i;g=fv-j;i1=(i+1)%_h['nu'];i=i%_h['nu']
    return l-((_H[j,i]*(1-f)+_H[j,i1]*f)*(1-g)+(_H[j+1,i]*(1-f)+_H[j+1,i1]*f)*g)
def skin(d):
    r=np.full(d.shape[:-1],.36)
    for _ in range(14):r=r-hgt(HO+d*r[...,None])
    return r
_A,_E=np.meshgrid(np.linspace(-180,180,361),np.linspace(-90,90,181));_T=skin(dirv(_A,_E))
def R(d):
    a=np.degrees(np.arctan2(d[...,0],d[...,2]));e=np.degrees(np.arcsin(np.clip(d[...,1],-1,1)));return mc(_T,[(e+90).ravel(),(a+180).ravel()],order=1,mode='nearest').reshape(a.shape)
def head(k):
    a,e=np.meshgrid(np.linspace(-180,180,k*8+1),np.linspace(-80,89.9,k*4+1));d=dirv(a,e);P=(HO+d*R(d)[...,None]).reshape(-1,3);n,m=a.shape;I=np.arange(n*m).reshape(n,m);q=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4);return P,q,None
hd=SimpleNamespace(HO=HO,head=head)
