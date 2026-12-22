from brush import *
rng=np.random.default_rng(5)
def capbase(front):
    H=np.array(front+[[68,-4],[70,-18],[74,-28],[79,-20],[84,-12],[89,-9],[94.5,-14],[98.5,-28],[102,-40],[113,-48],[137,-54],[156,-57],[180,-59]],float);p=PC(H[:,0],H[:,1])
    def hl(a):
        a=np.abs(a);s=np.abs((a/12+.5)%1-.5)*2;return p(a)-3.4*(s-.5)*ss(112,130,a)      # 목덜미 잔톱니
    base(hl,lambda az,up:.0035+.017*(1-np.exp(-up/3.5))+.012*ss(12,45,up)*ss(70,45,up+p(np.abs(az)))-.012*ss(55,72,up+p(np.abs(az))))
C0=();C1=((-.22,.20,.004),);C2=((.28,.18,.004),);C3=((-.35,.16,.004),(.25,.18,.004))
P=lambda k:('P',k)
o=lambda v:38-10*ss(120,340,v)
def key(pts,L,m):
    """그림에서 딴 선 → 흐름면의 뼈대(방위,고도,띄움)"""
    r=[]
    for q,l in zip(pts,L):
        if q[0]=='F' and m:q=('F',q[1]+o(q[2]),q[2])
        if q[0]=='R':l=hang(*q[1:])[1]
        r.append((*ang(pt(q,l,m)),l))
    return r
F_=lambda *p:[('F',*q) for q in p]
S_=lambda *p:[('S',*q) for q in p]
B_=lambda *p:[('B',*q) for q in p]
def put(F,rows,grp,th,**k):
    for a,b,tip,L,cr in rows:
        q=dict(th=th,tt=.60,tp=2.6,tq=.8,nt=50,nu=19,root=.12,rootfree=.14,arch=2.1,thp=.45,te=.34,up=.002,crease=cr,grp=grp);q.update(k);lock(F,a,b,tip=tip,L=(0,L),**q)
# ---- 윗층 컬: 겉면에서 서서히 솟아 끝이 말린다. 크기·방향·간격을 다르게
def curl(p,w,L,m=False,th=.040,cr=C1,**k):
    q=dict(th=th,tp=1.9,tt=.50,tq=.88,up=.004,clr=.004,te=.45,root=.25,thp=.55,rootfree=0,born=.42,grp=6,nt=52,nu=19,crease=cr,rootw=.5);q.update(k);brush(p,w,mir=m,L=L,**q)
