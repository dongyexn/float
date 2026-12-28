from mesh8 import *
import math
H=1.22;r=.275;P=math.pi
arc=lambda cx,cy,rx,ry,a0,a1,n=50:[(cx+rx*math.cos(a),cy+ry*math.sin(a)) for a in np.linspace(a0,a1,n)]
S={'F':([[(0,0),(0,H),(.60,H)],[(0,.54),(.47,.54)]],.60),'L':([[(0,H),(0,0),(.56,0)]],.56),'O':([arc(.50,H/2,.50,H/2,0,2*P)],1.0),
'A':([[(0,0),(.27,1.02)]+arc(.57,1.0,.30,.22,P*.95,P*.05,24)+[(.87,1.02),(1.14,0)],[(.12,.34),(1.02,.34)]],1.14),'T':([[(0,H),(.98,H)],[(.49,H),(.49,0)]],.98)}
rad={'F':.255,'L':.285,'O':.275,'A':.232,'T':.27}
def seg(X,Y,pl):
    d=np.full(X.shape,9.)
    for (a,b),(c,e) in zip(pl[:-1],pl[1:]):
        dx,dy=c-a,e-b;t=np.clip(((X-a)*dx+(Y-b)*dy)/(dx*dx+dy*dy+1e-12),0,1);d=np.minimum(d,np.hypot(X-a-dx*t,Y-b-dy*t))
    return d
def smin(a,b,k):h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
over=dict(zip('FLOAT',[.03,-.05,.03,-.05,.04]));rz=dict(zip('FLOAT',[.06,-.03,0,.03,-.07]))
s0=1/PX;x=.45;D=[];ov=.075;yy,xx=np.mgrid[0:int(3.0*PX),0:int(8.2*PX)]/PX;yy=2.1-yy
adv={'FL':-.13,'LO':-.25,'OA':-.13,'AT':-.34}
for i,c in enumerate('FLOAT'):
    pl,w=S[c];R0=rad[c];cx,cy=x+w/2,H/2+over[c];ca,sa=math.cos(rz[c]),math.sin(rz[c]);X,Y=xx-cx,yy-cy;U=ca*X+sa*Y+w/2;V=-sa*X+ca*Y+H/2;d=None
    for q in pl:
        e=seg(U,V,q)-R0;d=e if d is None else smin(d,e,.09)
    D.append(d);n='FLOAT'[i:i+2];x+=w+2*.27-.06+adv.get(n,0)
xm=int((x+.1)*PX);D=[a[:,:xm] for a in D];R={}
for i,a in enumerate(D):
    o=np.min([b for j,b in enumerate(D) if j!=i],0);d=np.maximum(a-.03,(a-o)*.5+.011)
    Y,X=np.mgrid[0:d.shape[0],0:d.shape[1]]/PX;c=np.exp(-np.maximum(o-a,0)/.15)*np.exp(np.minimum(d,0)/.12);n=np.sin(Y*26+2.5*np.sin(X*4+i))*c
    v,f=inflate(d,.50,q=4,crease=gaussian_filter(n,5)*.09);R[f'p{i}v']=v;R[f'p{i}f']=f
np.savez('/tmp/w/n8/m.npz',**R);print([len(R[f'p{i}v']) for i in range(5)])
