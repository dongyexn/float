import numpy as np,ctypes,json,math
from PIL import Image,ImageDraw,ImageFont
L=ctypes.CDLL('/home/claude/work/ras.so');fp=np.ctypeslib.ndpointer(np.float32,flags='C');ip=np.ctypeslib.ndpointer(np.int32,flags='C');bp=np.ctypeslib.ndpointer(np.uint8,flags='C')
L.ras.argtypes=[ctypes.c_int,ctypes.c_int,fp,fp,fp,ip,bp,ctypes.c_int,ctypes.c_int,ctypes.c_float,fp,fp]
PK=json.load(open('/home/claude/float/tools/3d/char/pack.json'));BO=np.array([b['o'] for b in PK['bones']],float);BPa=[b['p'] for b in PK['bones']];BN=[b['n'].replace('.','') for b in PK['bones']]
BO=np.concatenate([BO[:23],[[.166,.350,.0905],[-.166,.350,.0905],[.185,.445,.0905],[-.185,.445,.0905]]]);BPa=BPa[:23]+[2,2,2,2];BN=BN[:23]+['pitL','pitR','delL','delR'];AD0=np.array([.625,-.7806,-.004]);AD0/=np.linalg.norm(AD0)
PIT=dict(up=.030,inn=.006)
def qm(a,b):
    w1,x1,y1,z1=np.moveaxis(np.asarray(a,float),-1,0);w2,x2,y2,z2=np.moveaxis(np.asarray(b,float),-1,0)
    return np.stack([w1*w2-x1*x2-y1*y2-z1*z2,w1*x2+x1*w2+y1*z2-z1*y2,w1*y2-x1*z2+y1*w2+z1*x2,w1*z2+x1*y2-y1*x2+z1*w2],-1)
def R(ax,a):v=[math.cos(a/2),0,0,0];v[1+'xyz'.index(ax)]=math.sin(a/2);return np.array(v)
def rot(q,v):
    u=q[...,1:];w=q[...,:1];t=2*np.cross(u,v);return v+w*t+np.cross(u,t)
T=lambda a:R('x',a);Z=lambda a,f=0:qm(R('z',a),R('x',f));Y=lambda a,y:qm(R('y',y),R('x',a))
DELA=.05;AUTO=False;SHR=.24;CAP=(.12,.37)
HB=None  # (팔 뿌리, 팔꿈치, 손 중심, 머리 중심, 손 반지름까지 넓힌 머리 반지름)
def _down(q,s,h):
    d=rot(q,AD0*[s,1,1]);ax_=np.cross(d,[0,1,0]);ax_=ax_/(np.linalg.norm(ax_)+1e-9);return qm(np.r_[math.cos(h/2),-ax_*math.sin(h/2)],q)
def _in(q,f,s):
    m=np.array([s,1,1]);g,e,h,c,r=HB;p=g*m+rot(q,(e-g)*m)+rot(qm(q,f),(h-e)*m)-c;return (np.abs(p/r)**2.5).sum()<1
def avoid(q,f,s):
    """손이 머리에 닿으면 닿지 않을 만큼만 팔을 내린다"""
    if HB is None or not _in(q,f,s):return q
    a,b=0,1.
    for _ in range(9):
        m=(a+b)/2
        if _in(_down(q,s,m),f,s):a=m
        else:b=m
    return _down(q,s,b)
def autos(q,s):
    """팔이 올라가면 어깨뼈가 따라 들린다 + 손이 볼에 닿기 전에 부드럽게 멈춘다. 돌려주는 값: (어깨 회전, 팔 회전)"""
    d=rot(q,AD0*[s,1,1]);e=math.asin(max(-1,min(1,d[1])));a,b=CAP
    if e>a:
        e2=a+(b-a)*math.tanh((e-a)/(b-a));ax_=np.cross(d,[0,1,0]);ax_/=np.linalg.norm(ax_)+1e-9;h=(e2-e)/2;q=qm(np.r_[math.cos(h),ax_*math.sin(h)],q);d=rot(q,AD0*[s,1,1])
    u=d[1]-AD0[1];t=max(0,min(1,(u-.30)/1.0));l=max(0,min(1,(s*d[0]/math.hypot(d[0],d[2])-.2)/.6));r=SHR*t*t*(3-2*t)*(.35+.65*l)*s
    S=np.array([math.cos(r/2),0,0,math.sin(r/2)]);return S,q
def pose_mats(pose,legd=.03,off=None):
    """뼈마다 (회전 q, 옮김 t): p' = q p q* + t"""
    n=len(BO);Q=np.zeros((n,4));H=np.zeros((n,3))
    A2={}
    if AUTO:
        pose=dict(pose)
        for c,s in(('L',1),('R',-1)):
            if 'upper_arm'+c in pose:
                S,q=autos(avoid(pose['upper_arm'+c],pose.get('forearm'+c,np.array([1.,0,0,0])),s),s);A2[c]=q;pose['shoulder'+c]=S;pose['upper_arm'+c]=qm(S*[1,-1,-1,-1],q)
    for i in range(n):
        p=BPa[i];rest=BO[i]-(BO[p] if p>=0 else 0)
        if BN[i] in('thighL','thighR'):rest=rest+[0,0,legd]
        if off and BN[i] in off:rest=rest+off[BN[i]]
        q=pose.get(BN[i],np.array([1.,0,0,0]))
        if BN[i][:3] in('pit','del'):
            s=1 if BN[i][-1]=='L' else -1;d=rot(A2.get(BN[i][-1]) if BN[i][-1] in A2 else pose.get('upper_arm'+BN[i][-1],np.array([1.,0,0,0])),AD0*[s,1,1]);u=max(0,min(1.35,d[1]-AD0[1]));k=u*(1-.18*u);l=max(0,min(1,(s*d[0]/math.hypot(d[0],d[2])-.7)/.25))
            rest=rest+(np.array([-s*.60,.80,0])*.12*k*(.4+.6*l) if BN[i][0]=='p' else np.array([s*.15,.9887,0])*DELA*k*l)
        if p>=0:H[i]=H[p]+rot(Q[p],rest);Q[i]=qm(Q[p],q)
        else:H[i]=rest;Q[i]=q
    return Q,H-np.stack([rot(Q[i],BO[i]) for i in range(n)])
def skin(P,N,J,W,Q,Tt):
    q=Q[J];t=Tt[J];sg=np.sign((q*q[:,:1]).sum(-1,keepdims=True));sg[sg==0]=1;q=q*sg
    d=.5*qm(np.concatenate([np.zeros(t.shape[:-1]+(1,)),t],-1),q);w=W[:,:,None]
    r=(q*w).sum(1);du=(d*w).sum(1);l=np.linalg.norm(r,axis=1,keepdims=True);r/=l;du/=l
    tr=2*(r[:,:1]*du[:,1:]-du[:,:1]*r[:,1:]+np.cross(r[:,1:],du[:,1:]));return rot(r,P)+tr,rot(r,N)
def vn(P,F):
    n=np.zeros_like(P);t=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])
    for k in range(3):np.add.at(n,F[:,k],t)
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
class M:
    """삼각형 F 또는 사각형 Q"""
    def __init__(s,P,F,J=None,W=None,col=(1,.86,.72),two=False,N=None,keep=None):
        s.P=np.asarray(P,float);F=np.asarray(F)
        if F.shape[1]==4:s.F=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]).astype(np.int32);s.E=np.r_[np.full(len(F),5),np.full(len(F),3)].astype(np.uint8);s.E[:len(F)]=1|4;s.E[len(F):]=1|2
        else:s.F=F.astype(np.int32);s.E=np.full(len(F),7,np.uint8)
        s.F=np.ascontiguousarray(s.F);s.J=J;s.W=W;s.N=N if N is not None else vn(s.P,s.F);s.col=np.broadcast_to(np.asarray(col,float),s.P.shape);s.two=two
def draw(ms,ry=0,rx=0,c=(0,.35,.09),half=.4,S=480,pose=None,wire=0,legd=.03,ss=2,bg=(.93,.945,.96)):
    n=S*ss;rgb=np.ones((n*n,3),np.float32)*np.array(bg,np.float32);zb=np.full(n*n,-1e9,np.float32)
    a=math.radians(ry);A=np.array([[math.cos(a),0,-math.sin(a)],[0,1,0],[math.sin(a),0,math.cos(a)]]);b=math.radians(rx);B=np.array([[1,0,0],[0,math.cos(b),-math.sin(b)],[0,math.sin(b),math.cos(b)]]);V=B@A
    qt=pose_mats(pose or {},legd)
    for m in ms:
        P,N=m.P,m.N
        if m.J is not None:P,N=skin(P,N,m.J,m.W,*qt)
        q=(P-np.array(c))@V.T;s=np.stack([n/2+q[:,0]*n/2/half,n/2-q[:,1]*n/2/half,q[:,2]*1000],1).astype(np.float32);nn=(N@V.T).astype(np.float32)
        L.ras(n,n,np.ascontiguousarray(s),np.ascontiguousarray(nn),np.ascontiguousarray(m.col.astype(np.float32)),m.F,m.E,len(m.F),int(m.two),float(wire*ss),rgb,zb)
    im=rgb.reshape(n,n,3)**(1/1.35);im=Image.fromarray((im*255).clip(0,255).astype(np.uint8));return im.resize((S,S),Image.BOX)
def sheet(ims,cols,fn,labels=None):
    S=ims[0].size[0];r=-(-len(ims)//cols);o=Image.new('RGB',(S*cols,S*r),'white')
    for i,m in enumerate(ims):o.paste(m,((i%cols)*S,(i//cols)*S))
    if labels:
        d=ImageDraw.Draw(o)
        for i,t in enumerate(labels):d.text(((i%cols)*S+6,(i//cols)*S+4),t,fill='#b00')
    o.save(fn)
# 게임 동작 (play_game.js 그대로)
def walk(ph,mv=1,run=False):
    sw=math.sin(ph)*mv*.55 if not run else 0;P={}
    l=sw*.8;P.update(thighL=T(l),thighR=T(-l),shinL=T(max(0,l)*.7),shinR=T(max(0,-l)*.7),upper_armL=T(-sw),upper_armR=T(sw),forearmL=T(-.35*mv),forearmR=T(-.35*mv))
    if run:
        s=math.sin(ph)*mv;P.update(thighL=T(s*1.05),thighR=T(-s*1.05),shinL=T(.35+.9*max(0,-s)),shinR=T(.35+.9*max(0,s)),upper_armL=T(-s*1.1),upper_armR=T(s*1.1),forearmL=T(-1.35),forearmR=T(-1.35))
    return P
def wave(t):w=math.sin(t*13);return dict(upper_armR=Z(-.8,-.45),forearmR=Z(-.3+w*.3,-1.0))
def clap(t):s=abs(math.sin(t*11));return dict(upper_armL=Z(-.32+.36*s,-1),upper_armR=Z(.32-.36*s,-1),forearmL=T(-.55),forearmR=T(-.55))
def sit():return dict(thighL=T(-1.45),thighR=T(-1.45),shinL=T(.25),shinR=T(.25),upper_armL=T(-.7),upper_armR=T(-.7),forearmL=T(-.5),forearmR=T(-.5))
def jump(r=1):return dict(thighL=T(-.75*r),thighR=T(-.15*r),shinL=T(1.3*r),shinR=T(.5*r),upper_armL=Z(.25,-1.25*r),upper_armR=Z(-.25,-1.25*r),forearmL=T(-.35),forearmR=T(-.35))
def up():return dict(upper_armL=Z(1.6),upper_armR=Z(-1.6))
def side():return dict(upper_armL=Z(.9),upper_armR=Z(-.9))
POSES=[('rest',{}),('walk+',walk(1.57)),('walk-',walk(-1.57)),('run',walk(1.57,1,True)),('wave',wave(.12)),('clap',clap(0)),('clap2',clap(.14)),('sit',sit()),('jump',jump()),('side',side()),('up',up())]
