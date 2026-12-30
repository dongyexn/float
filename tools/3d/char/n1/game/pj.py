import numpy as np
class Pj:
    """chShot 화면 투영. 머리 좌표(게임에 나온 뒤) → 화소"""
    def __init__(s,m,view,px,hh=.34,f=(0,.73)):
        M=np.array(m['m']).reshape(4,4).T;H=m['H'];ce=np.array([f[0]*H,m['y0']+f[1]*H,0.]);c=np.array(view['cam'],float);z=c/np.linalg.norm(c);x=np.cross([0,1.,0],z);x/=np.linalg.norm(x);y=np.cross(z,x)
        k=px/2/(hh*H);A=np.stack([x*k,-y*k,z*k]);s.L=A@M[:3,:3];s.t=A@(M[:3,3]-ce)+np.array([px/2,px/2,0])
    def __call__(s,P):return np.asarray(P,float)@s.L.T+s.t      # u,v,깊이(클수록 앞)
