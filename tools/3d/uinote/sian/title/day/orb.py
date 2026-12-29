# 해·달: 게임 구름처럼 둥근 덩이를 부드럽게 이어 빚는다. m = 재질 번호(0 해·달, 1 구름, 2 빛살)
import numpy as np,json,math,base64
from skimage.measure import marching_cubes
P=math.pi
def U(d,e,k):h=np.clip(.5+.5*(d-e)/k,0,1);return d+(e-d)*h-k*h*(1-h)
def SUB(d,e,k):return -U(-d,e,k)
sp=lambda X,Y,Z,a,b,c,r,sz=1.:np.sqrt((X-a)**2+(Y-b)**2+((Z-c)*sz)**2)-r
def cap(X,Y,Z,a,b,r0,r1):
    dx,dy=b[0]-a[0],b[1]-a[1];t=np.clip(((X-a[0])*dx+(Y-a[1])*dy)/(dx*dx+dy*dy),0,1);return np.sqrt((X-a[0]-dx*t)**2+(Y-a[1]-dy*t)**2+Z*Z)-(r0+(r1-r0)*t)
def cloud(B,k=.05):
    def f(X,Y,Z):
        d=9.
        for a,b,r,c in B:d=U(d,sp(X,Y,Z,a,b,c,r),k)
        c=B[0][4] if len(B[0])>4 else -9;return d
    return f
def puff(cx,cy,s):
    Q=[(-.62,.16,.23,0),(-.26,.34,.33,0),(.18,.27,.29,.02),(.55,.13,.21,0),(-.42,.12,.2,.14),(0,.14,.24,.18),(.36,.10,.19,.14)]
    def f(X,Y,Z):
        d=9.;x,y,z=(X-cx)/s,(Y-cy)/s,(Z-.42)/s
        for a,b,r,c in Q:d=U(d,sp(x,y,z,a,b,c,r),.07)
        e=.02-y;h=np.clip(.5+.5*(e-d)/.14,0,1);return (d+(e-d)*h+.14*h*(1-h))*s
    return f
def flower(X,Y,Z):
    d=sp(X,Y,Z,0,0,0,.60,1.15)
    for i in range(9):
        a=P/2+i/9*2*P;d=U(d,sp(X,Y,Z,.63*math.cos(a),.63*math.sin(a),0,.215),.07)
    return d
ball=lambda r,sz=1.:lambda X,Y,Z:sp(X,Y,Z,0,0,0,r,sz)
def rays(X,Y,Z):
    d=9.
    for i in range(10):
        a=P/2+i/10*2*P;c,s=math.cos(a),math.sin(a);r1=.90 if i%2 else .97;d=np.minimum(d,cap(X,Y,Z,(.76*c,.76*s),(r1*c,r1*s),.085,.05))
    return d
def cres(r=.74,ox=.34,oy=.20,r2=.60):return lambda X,Y,Z:SUB(sp(X,Y,Z,0,0,0,r,1.25),sp(X,Y,Z,ox,oy,0,r2,.72),.09)
def full(X,Y,Z):
    d=sp(X,Y,Z,0,0,0,.74)
    for a,b,r in((-.24,.24,.20),(.24,.06,.13),(-.04,-.30,.16),(.34,.40,.085),(-.46,-.12,.09),(.36,-.28,.08)):
        z=math.sqrt(max(0,.74**2-a*a-b*b));n=np.array([a,b,z])/.74*(.74+r*.55);d=SUB(d,sp(X,Y,Z,*n,r),.05)
    return d
def cresp(X,Y,Z):
    x,y=X+.10,Y;d=9.
    for t in np.linspace(-1,1,25):
        a=math.radians(205)+t*math.radians(112);r=.075+.255*(1-abs(t)**2.2)**.8;d=U(d,sp(x,y,Z,.50*math.cos(a),.50*math.sin(a),0,r,1.05),.05)
    return d
def star(X,Y,Z):
    x,y,z=X-.40,Y-.20,Z-.10;d=sp(x,y,z,0,0,0,.115,1.1)
    for i in range(5):
        a=P/2+.18+i/5*2*P;d=U(d,cap(x,y,z,(.05*math.cos(a),.05*math.sin(a)),(.165*math.cos(a),.165*math.sin(a)),.085,.052),.05)
    return d
T={'s1':[(flower,0)],'s2':[(ball(.60),0),(rays,2)],'s3':[(ball(.66),0),(puff(.20,-.74,.88),1)],'m1':[(cresp,0),(star,2)],'m2':[(full,0)],'m3':[(cres(),0),(puff(.06,-.80,.80),1)]}
s=.02;OUT={}
b=lambda a,t:base64.b64encode(np.concatenate(a).astype(t).tobytes()).decode()
for n,L in T.items():
    V=[];k=0;al=lambda q:np.min([f(*q.T) for f,_ in L],0)
    for f,m in L:
        g=np.arange(-1.12,1.14,s);z=np.arange(-.86,.98,s);v,F,_,_=marching_cubes(f(g[:,None,None],g[None,:,None],z[None,None,:]).astype('f4'),0,spacing=(s,)*3);v+=np.array([g[0],g[0],z[0]]);e=np.eye(3)*.006
        N=np.stack([f(*(v+e[i]).T)-f(*(v-e[i]).T) for i in range(3)],1);N/=np.linalg.norm(N,axis=1,keepdims=True);t=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]);F=F if (t*N[F[:,0]]).sum()>0 else F[:,::-1]
        ao=sum(np.clip(al(v+N*q)/q,0,1) for q in(.06,.16,.30))/3;V.append((v,N,np.stack([ao,np.full(len(v),float(m))],1),F+k));k+=len(v)
    OUT[n]=dict(p=b([q[0] for q in V],'<f4'),n=b([q[1] for q in V],'<f4'),o=b([q[2] for q in V],'<f4'),i=b([q[3] for q in V],'<u4'));print(n,k)
json.dump(OUT,open('/tmp/w/gm/orb.json','w'))
