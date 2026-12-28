"""사이드뱅(참고: 사용자가 준 검은 머리 피규어 4면, 2026-12-28). python3 sideb.py [n1game.json] [out] — 'sideb' 하나만 바꾼다. 다시 돌리면 그 자리만 바꾼다.
 뼈대는 guile.py와 같다: 옆·뒤는 댄디컷 가닥을 그대로 쓰고(KEEP), 앞과 위만 새로 짓는다. 위에서부터 짓고 아래 것은 위 것 밑으로 누른다.
 한쪽(사람 기준 왼쪽) 가르마에서 앞머리가 반대쪽 이마를 덮으며 눈썹 밑까지 떨어지고, 가르마 쪽은 이마가 세모로 열리며 가는 한 가닥만 떨어진다. 그 옆은 뒤로 넘긴다."""
import json,base64,sys,os,numpy as np,trimesh,igl
from scipy.interpolate import PchipInterpolator as PC
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
D0=os.path.dirname(os.path.abspath(__file__));SRC=sys.argv[1] if len(sys.argv)>1 else D0+'/../../n1game.json';OUT=sys.argv[2] if len(sys.argv)>2 else SRC
D=json.load(open(SRC));u=lambda s,t:np.frombuffer(base64.b64decode(s),t).copy();b=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
V_=json.loads(os.environ.get('RG','{}'));C=np.array([0,1.10,.05])
ss=lambda a,b_,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b_-a),0,1));un=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def dirv(a,e):a,e=np.radians(a),np.radians(e);return np.stack([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)],-1)
azel=lambda d:(np.degrees(np.arctan2(d[...,0],d[...,2])),np.degrees(np.arcsin(np.clip(d[...,1],-1,1))))
R=lambda l,p:('r',l,p)      # 옆기울기(왼-/오른+), 앞(0)→정수리(90)→뒤(180)
def pt(q):
    if q[0]=='r':l,p=np.radians(q[1]),np.radians(q[2]);return np.array([np.sin(l),np.cos(l)*np.sin(p),np.cos(l)*np.cos(p)])
    return dirv(*q)
# ---- 두상 겉면
hd=D['head'];hc=np.array(hd['c']);HR=u(hd['r'],'<i2').reshape(hd['nv'],hd['nu'])/32768
def hgt(P):
    o=np.array([0,.80,.10]);v=P-o;l=np.linalg.norm(v,axis=-1)+1e-9;w=(1-(v[...,2]*.893-v[...,1]*.45)/l)/2;q=o+v*(1-.065*w*np.minimum(1,l/.25))[...,None]-hc;l=np.linalg.norm(q,axis=-1)
    fu=(np.arctan2(q[...,0],q[...,2])/(2*np.pi)%1)*hd['nu'];fv=np.arccos((q[...,1]/l).clip(-1,1))/np.pi*(hd['nv']-1);i=np.floor(fu).astype(int);j=np.floor(fv).astype(int).clip(0,hd['nv']-2);f=fu-i;g=fv-j;i1=(i+1)%hd['nu'];i=i%hd['nu']
    return l-((HR[j,i]*(1-f)+HR[j,i1]*f)*(1-g)+(HR[j+1,i]*(1-f)+HR[j+1,i1]*f)*g)
def skin(d):
    r=np.full(d.shape[:-1],.36)
    for _ in range(12):r=r-hgt(C+d*r[...,None])
    return r
# ---- 헤어라인(방위 → 높이각)
HL=np.array([[0,13.5],[12,14],[22,13.5],[32,11],[42,6.5],[52,.5],[59.5,-4],[64,-12],[180,-80]],float)
at=PC(HL[:,0],HL[:,1]);A_=np.linspace(0,62,700);LD=cKDTree(np.concatenate([dirv(A_,at(A_)),dirv(-A_,at(A_))]))
def hd_(d):
    a,e=azel(d);q=np.degrees(2*np.arcsin(np.clip(LD.query(d.reshape(-1,3))[0]/2,0,1))).reshape(a.shape);return np.where(e>at(np.abs(a)),q,-q)
# ---- 댄디컷에서 옆·뒤를 그대로 가져온다. 부피도 댄디컷 겉면을 고르게 편 것에 앞을 더 세운다
DN=next(h for h in D['hairs'] if h['id'].startswith('dandy'));G=dict(P=u(DN['p'],'<i2').reshape(-1,3)/16384,N=u(DN['n'],'i1').reshape(-1,3)/127.,U=u(DN['uv'],'<u2').reshape(-1,2)/65535,S=u(DN['sw'],'u1').astype(float),K=u(DN['k'],'u1').astype(int),A=(u(DN['ao'],'u1').astype(float) if DN.get('ao') else np.full(len(u(DN['k'],'u1')),250.)),Q=(u(DN['inn'],'u1').astype(float) if DN.get('inn') else np.zeros(len(u(DN['k'],'u1')))),I=u(DN['i'],'<u2').reshape(-1,3).astype(int))
n_=7000;i_=np.arange(n_)+.5;y_=1-2*i_/n_;FB=np.stack([np.cos(np.pi*(1+5**.5)*i_)*np.sqrt(1-y_*y_),y_,np.sin(np.pi*(1+5**.5)*i_)*np.sqrt(1-y_*y_)],1);FT=cKDTree(FB)
def outer(P,I,d):
    t=trimesh.Trimesh(P,I,process=False);o=np.full(len(d),-1.)
    for k in range(3):
        loc,ir,_=t.ray.intersects_location(np.repeat(C[None],len(d),0),un(d+np.array([[0,0,0],[1,.3,.2],[-.8,.5,-.4]])[k]*.0009),multiple_hits=True);np.maximum.at(o,ir,np.linalg.norm(loc-C,axis=1))
    return o
e0=outer(G['P'],G['I'],FB);sk0=skin(FB);e0=np.where(e0>0,e0,sk0+.03)-sk0
def env(d):
    q,ix=FT.query(d.reshape(-1,3),k=90);w=np.exp(-(q/.085)**2);return ((e0[ix]*w).sum(1)/w.sum(1)).reshape(d.shape[:-1])
PA=V_.get('part',17);NR=[0]
def thick(d):
    a,e=azel(d);h=hd_(d);fr=np.cos(np.radians(a+4)).clip(0,1);t=env(d)
    t=t+V_.get('lift',.015)*np.exp(-((e-V_.get('le',42))/24)**2)*fr**1.5+V_.get('top',-.022)*ss(30,72,e)+V_.get('big',.010)*np.exp(-((e-60)/26)**2)*np.exp(-(((a+60+180)%360-180)/70)**2)
    t=t+V_.get('side',.070)*np.exp(-((e+4)/np.where(e>-4,26,26))**2)*ss(38,82,np.abs(a))*(1-.55*ss(110,165,np.abs(a)))
    t=np.maximum(t,V_.get('hang',.05)*ss(20,-10,e)*0+.018)
    t=t*(1-ss(35,-12,e)*V_.get('in',.68)*ss(30,65,np.abs(a)))      # 관자놀이로 내려오며 얼굴에 붙는다
    k=(0 if NR[0] else 1)*ss(V_.get('r1',40),V_.get('r0',12),np.abs(a-PA));return t*(1-k*(1-(.10+.90*np.sin(np.pi/2*np.clip(h/V_.get('rise',7),0,1))**.8)))
HM=lambda d:skin(d)+thick(d)
PL=dirv(np.full(80,float(PA)),np.linspace(20,90,80));PT=cKDTree(PL)
def root_(d):      # 모든 가닥의 뿌리가 이 한 면으로 모인다: 부피에서 가르마 선으로 갈수록 부드럽게 파인다
    v=NR[0];NR[0]=1;h=HM(d);NR[0]=v;q=np.degrees(2*np.arcsin(np.clip(PT.query(d.reshape(-1,3))[0]/2,0,1))).reshape(d.shape[:-1]);return h-V_.get('pg',.030)*np.exp(-(q/V_.get('pw',6.5))**1.4)
def curve(P,n):
    P=np.array([pt(q) for q in P]);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];return un(PC(l,P,axis=0)(np.linspace(0,l[-1],n)))
def vn(P,I):
    n=np.zeros_like(P);f=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]])
    for k in range(3):np.add.at(n,I[:,k],f)
    return un(n)
M=[];UP=[]
def grid(X,flip):
    a_,b_=X.shape[:2];I=np.arange(a_*b_).reshape(a_,b_);q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4);return q[:,::-1] if flip else q
tri=lambda q:np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])
def cast(m,d):      # 삼각형 모서리에 딱 맞으면 빗나가므로 조금씩 비껴 다섯 번
    t=trimesh.Trimesh(m['P'],m['I'],process=False);o=np.full(len(d),-1.)
    for k in range(5):
        q=un(d+np.array([[0,0,0],[1,.3,.2],[-.8,.5,-.4],[.3,-1,.6],[-.2,-.4,-1]])[k]*.0009);loc,ir,_=t.ray.intersects_location(np.repeat(C[None],len(d),0),q,multiple_hits=True);np.maximum.at(o,ir,np.linalg.norm(loc-C,axis=1))
    return o
def bflr(dd):
    b_=outer(G['P'],kI[G['K'][kI[:,0]]<2],dd)+.005
    for m in UP:x=cast(m,dd);b_=np.where(x>0,np.minimum(b_,x-.008),b_)
    return b_
def flr(d,T,s=None):
    q,ix=FT.query(d.reshape(-1,3),k=12);v=np.where(FT0[ix]>0,FT0[ix],0);w=np.exp(-(q/.03)**2);return ((v*w).sum(1)/w.sum(1)).reshape(d.shape[:-1])+(.004 if s is None else .004-.0055*ss(.80,1,s)[None])
def petal(name,F,Bk,tip,q,off=0.,cr=(),bulge=.017,edge=.012,wrap=.022,nr=30,nc=13,dep=.0032,sg=1,sw=0.,rt=.10,tuck=0,und=0,rz=0,fre=0,nf=0,gr=0.,fk=0.,ro=(-.5,-.5),uk=0,fo=.62,hz=0,rb=.30):
    if rz:F,Bk=[[(q[0][0],float(at(abs(q[0][0])))+ro[j_])]+[(a_,e_-V_.get('low',7)*(1-(k+1)/len(q))) for k,(a_,e_) in enumerate(q[1:])] for j_,q in enumerate((F,Bk))]      # 뿌리는 헤어라인 바로 위
    a=curve(list(F)+[tip],nr);c=curve(list(Bk)+[tip],nr);t=np.linspace(0,1,nr);tt=np.where(t>.6,.6+.4*(1-(1-(t-.6)/.4)**1.3),t);a,c=[un(np.stack([np.interp(tt,t,z[:,i]) for i in range(3)],1)) for z in(a,c)];t=tt
    s=(1-np.cos(np.linspace(0,np.pi,nc)))/2*.5+np.linspace(0,1,nc)*.5;d=un(a[:,None]*(1-s)[None,:,None]+c[:,None]*s[None,:,None])*np.array([sg,1,1]);T=t[:,None];wf=np.clip(np.linalg.norm(a-c,axis=1)/.26,0,1)[:,None]
    if rz:d=un(d+np.array([0,1.,0])*(np.radians(1.3)*(ss(.78,1,s)[None]**2*(ro[1]<ro[0]))*ss(.12,0,T))[...,None])      # 톱니 끝은 둥글게
    NR[0]=rz>0 or fre>0;h=skin(d)+uk*(.55+.45*ss(-70,-35,azel(d)[1])) if uk else HM(d);pr=1-np.abs(2*s-1)**2.2;lay=ss(.0,rt,T);ee=np.zeros(nc);ee[0]=ee[-1]=1
    r=h+off*lay+bulge*pr[None]*wf*ss(0,.16,T)-edge*.4*ee[None]*np.maximum(wf,.35)*lay;r[-1]-=edge*.3;r=r-(0. if und else .005)*ss(.04,0,T)
    for s0,g0 in cr:r=r-g0*np.exp(-((s-s0)/.055)**2)[None]*ss(.18,.45,T)*ss(1,.7,T)      # 큰 가닥 안의 얕은 골
    r=r-gr*ss(.26,0,T)**1.3+fk*ss(fo,1,T)      # gr: 가르마로 깊어지는 골, fk: 끝이 살짝 들린다
    if rz:z=skin(d);r=z+(r-z)*(.07+.93*np.sin(np.pi/2*np.clip(T/rz,0,1))**.75)      # 뿌리는 살에 붙고 금방 솟는다
    if hz:z=skin(d);r=z+(r-z)*(.06+.94*np.sin(np.pi/2*np.clip(T/hz,0,1))**.8)      # 헤어라인에서 살에 붙어 솟는다
    if fre:r=r-.016*ss(.16,0,T)-fre*ss(.30,.95,T)      # 떨어지는 앞머리: 뿌리는 가르마 골에 묻히고 끝은 이마로 붙는다
    if fre:z=skin(d);y=r-z;y2=y
    if fre:
        for _ in range(3):y2=gaussian_filter(np.r_[y2,2*y2[-1:]-y2[-7:-1][::-1]],(2.6,0),mode='nearest')[:nr]
        r=z+y+(y2-y)*ss(.30,.55,T)      # 이마로 붙으며 꺾이는 자리를 둥글게 편다
    if not hz and not uk:b0=root_(d);b1=b0-HM(d);k=ss(.02,rb,T);r=b0+(r+(b1 if not NR[0] else b1)-b0)*k
    dd=d.reshape(-1,3);rr=r.ravel().copy();sT=np.repeat(ss(.02,rb,T),nc,1).ravel()
    for m in UP:      # 뒤 가닥(rt>.2)은 뿌리까지 누른다 — 안 그러면 위 가닥을 뚫고 나온다
        if m.get('sl') and name[0]=='뒤':continue      # 뒤 가닥은 올백 끝을 덮는다
        x=cast(m,dd);dist,ix=m['rim'].query(dd);ang=np.degrees(dist);hit=x>0;lim=np.where(hit,x-.0012-(.0033+dep*ss(0,4,ang))*sT,m['rr'][ix]-.0008-.0032*sT);w=np.where(hit,1.,ss(6,1,ang));rr=rr+(np.minimum(rr,lim)-rr)*w
    if rt>.2 or und:y=rr.reshape(r.shape);y=np.minimum(y,gaussian_filter(y,(1.2,.8),mode='nearest'));rr=y.ravel()      # 누른 자리의 계단을 고른다
    if not hz and not uk:rr=np.maximum(rr,b0.ravel()-.0065-.9*sT)      # 여러 겹에 눌려도 뿌리는 골 바닥 밑으로 꺼지지 않는다
    if tuck:g=ss(.62,1,s)[None];rr=(rr.reshape(r.shape)*(1-g)+np.minimum(rr.reshape(r.shape),flr(d,T,s))*g).ravel()
    r=np.maximum(np.maximum(rr.reshape(r.shape),skin(d)+.0008),np.full(r.shape,-1.) if uk else bflr(dd).reshape(r.shape) if nf else flr(d,T,s if tuck else None));P=C+d*r[...,None];ring=lambda x:np.concatenate([x[:,0],x[::-1,-1][1:]]);rd=ring(d);md=np.concatenate([d[:,nc//2],d[::-1,nc//2][1:]]);rh=ring(r-h);t2=np.concatenate([t,t[::-1][1:]]);rw=.9+.1*ss(.0,.2,t2);wr=(lambda z:.22+.78*np.r_[z,z[::-1][1:]])(wf[:,0]**1.5);rows=[ring(P)]
    for g,dp in((.04,.4),(.18,.85),(.44,1.)):e=un(rd*(1-g)+md*g);rows.append(C+e*np.maximum(HM(e)+rh-wrap*dp*rw*wr,skin(e)+.0004)[:,None])
    X=np.stack(rows,1);sy=sw*ss(.4,1,T)**1.4*np.ones((1,nc));us=s if sg>0 else 1-s;side=np.r_[np.zeros(nr),np.ones(nr-1)]
    qd=grid(P,0);V=P.reshape(-1,3);f=np.cross(V[qd[:,2]]-V[qd[:,0]],V[qd[:,3]]-V[qd[:,1]]);qd=qd[:,::-1] if (f*(V[qd].mean(1)-C)).sum()<0 else qd
    M.append(dict(name=name,kind=0,P=V,U=np.stack(np.broadcast_arrays(.5+(us-.5)[None]*(.35+.65*ss(0,.2,T)),.30+.70*T),-1).reshape(-1,2),A=np.ones(len(V)),S=sy.ravel()*255,I=tri(qd),Q=np.full(len(V),q),d=dd,T=np.repeat(T,nc,1).ravel()))
    ku=0;qu=qd[(qd//nc).min(1)>=ku] if fre else qd;ri=ring(np.repeat(t[:,None],nc,1))>=-1;m=dict(P=V,I=tri(qu),rim=cKDTree(rd[ri]),rr=ring(r)[ri]);UP.append(m)
    e=d[0];r0=np.linalg.norm(P[0]-C,axis=1);Y=np.stack([C+un(e*(1-g)+d[2]*g)*np.maximum(r0-dp,skin(e)+.0004)[:,None] for g,dp in(((0,.0003),(.10,.010),(.24,.024)) if name=='앞하나' else ((0,.0003),(.15,.014),(.4,.045)))],1);W=Y.reshape(-1,3);qe=grid(Y,0);f=np.cross(W[qe[:,2]]-W[qe[:,0]],W[qe[:,3]]-W[qe[:,1]]);qe=qe[:,::-1] if (f*(W[qe].mean(1)-P[4].mean(0))).sum()<0 else qe      # 뿌리 끝을 막는 치마
    if 0:M.append(dict(name=name,kind=1,P=W,U=np.tile([.5,.4],(len(W),1)),A=np.tile([1.,.9,.8],nc),S=np.zeros(len(W)),I=tri(qe),Q=np.full(len(W),20),d=np.repeat(e,3,0),T=np.zeros(len(W))))
    ue=np.where((side>.5)==(sg>0),.93,.07);W=X.reshape(-1,3);qe=grid(X,0);
    if 1:tq=np.repeat(t2[:,None],4,1).ravel();qe=qe[tq[qe].min(1)>(.05 if rz else .06 if name in('앞하나','옆앞가는') else -1)]      # 헤어라인에서 옆면 모서리가 검은 점으로 삐져나오지 않게
    f=np.cross(W[qe[:,2]]-W[qe[:,0]],W[qe[:,3]]-W[qe[:,1]]);cm=np.repeat((C+md*np.linalg.norm(X[:,1]-C,axis=1)[:,None])[:,None],4,1).reshape(-1,3)      # 옆면은 그 높이의 가닥 가운데에서 바깥을 본다: 휜 가닥을 통째로 재면 뿌리에서 뒤집혀 검은 줄이 된다
    fl_=(f*(W[qe].mean(1)-cm[qe].mean(1))).sum(1)<0;qe=np.where(fl_[:,None],qe[:,::-1],qe)
    M.append(dict(name=name,kind=1,P=W,U=np.repeat(np.stack([.5+(ue-.5)*(.35+.65*ss(0,.2,t2)),.30+.70*t2],-1)[:,None],4,1).reshape(-1,2),A=np.stack([1-(1-v)*ss(.0,.2,t2) for v in(1.,.88,.74,.66)],1).ravel(),S=np.repeat(ring(sy)[:,None],4,1).ravel()*255,I=tri(qe),Q=np.full(len(W),20),d=np.repeat(rd[:,None],4,1).reshape(-1,3),T=np.repeat(t2[:,None],4,1).ravel()))
KEEP=np.isin(G['K'],[0,1])
_z=G['K']<2;_d=un(G['P'][_z]-C);_a=np.abs(azel(_d)[0]);_s=skin(_d);G['P'][_z]=C+_d*np.minimum(np.linalg.norm(G['P'][_z]-C,axis=1),_s+.003+.005*ss(58,72,_a)+.004*ss(95,120,_a)+.06*ss(26,2,azel(_d)[1])*ss(92,112,_a))[:,None]      # 밑머리는 얇게: 위 가닥을 밀어 올리지 않는다
kI=G['I'][KEEP[G['I'][:,0]]];BK=kI[G['K'][kI[:,0]]>1]
class Kept:      # 남긴 댄디 가닥 위로는 올라타야 한다
    pass
from scipy.ndimage import minimum_filter as _mf
wmin=lambda a:_mf(a,(3,3),mode='nearest')
def floor(dd):return np.full(len(dd),-1.)
FT0=floor(FB)
# (이름, 앞 가장자리, 뒤 가장자리, 끝, 순서) — 가르마에서 솟아 옆으로 넘어가 관자놀이로 떨어진다
A=lambda **k:dict(dict(rz=.24,bulge=.011,wrap=.014,nr=28,nc=11,cr=((.48,.004),)),**k)      # 헤어라인에서 바로 솟는 앞 가닥
B=lambda **k:dict(dict(bulge=.011,nr=28,nc=13,cr=((.5,.003),)),**k)
D_=lambda **k:dict(dict(bulge=.019,wrap=.020,nr=32,nc=13,cr=((.5,.0025),),fre=.006,gr=.010,und=1),**k)      # 떨어지는 앞머리
p,m_=PA+1.3,PA-1.3
SW=[
('위셋',[(p,66),(-8,72),(-60,71),(-92,58),(-110,40),(-117,22)],[(p,89.7),(-158,80),(-148,67),(-138,54),(-138,38),(-138,24)],(-130,2),235,B(off=.013,gr=.018  ,fk=.006)),
('옆위둘',[(m_,58),(48,70),(80,62),(98,46),(107,31),(112,18)],[(m_,89.7),(142,78),(130,63),(126,48),(128,32),(128,18)],(121,-1),233,B(off=.013,gr=.018  ,fk=.006)),
('위둘',[(p,55),(-10,63),(-46,60),(-70,46),(-80,32),(-86,21)],[(p,68),(-20,79),(-72,74),(-99,58),(-109,40),(-108,25)],(-97,2),232,B(off=.013,gr=.016,fk=-.026,fo=.40,und=1)),
('옆위하나',[(m_,44),(36,54),(62,48),(80,34),(92,19),(97,6)],[(m_,60),(50,73),(84,65),(102,49),(111,31),(115,14)],(107,-6),231,B(off=.013,gr=.016,fk=.006,und=1)),
('앞둘',[(p,31),(6,31),(-5,17),(-9,0),(-10,-12)],[(p,45),(-8,50),(-22,33),(-27,10),(-24,-8)],(-15,-30),229,D_(off=.014)),
('앞넷',[(p,43),(-16,50),(-36,34),(-42,12),(-42,-3)],[(p,57),(-30,64),(-54,47),(-62,22),(-60,1)],(-49,-27),228,D_(off=.014)),
('앞하나',[(p,20),(15,17),(11,5),(8,-8)],[(p,33),(3,39),(-8,24),(-12,5),(-9,-10)],(0,-32),226,D_(off=.007)),
('앞셋',[(p-9,45),(-7,43),(-21,27),(-26,6),(-26,-8)],[(p-9,54),(-18,56),(-39,40),(-46,14),(-42,-7)],(-32,-31),225,D_(off=.007)),
('앞다섯',[(p-10,58),(-31,58),(-55,41),(-62,16),(-61,-3)],[(p-10,66),(-46,68),(-76,51),(-84,24),(-80,0)],(-68,-25),224,D_(off=.007,fre=.003)),
('앞사이',[(p-9,38),(-2,34),(-15,20),(-20,2),(-21,-10)],[(p-9,45),(-10,45),(-26,29),(-31,8),(-30,-7)],(-23,-26),223,D_(off=-.004,nc=9,cr=())),
('앞사이둘',[(p-10,53),(-24,54),(-46,38),(-53,14),(-52,-2)],[(p-10,60),(-34,61),(-58,45),(-66,20),(-63,0)],(-56,-31),223,D_(off=-.004,nc=9,cr=())),
('옆앞가는',[(m_,22),(24,23),(33,14),(38,1),(40,-8)],[(m_,34),(29,38),(42,26),(48,9),(48,-3)],(43,-25),227,D_(off=.014,nc=9,cr=((.5,.004),))),
('옆앞큰',[(m_,32),(28,34),(45,28),(61,15),(75,3)],[(m_,46),(44,58),(72,46),(90,28),(98,11)],(93,-9),222,D_(off=.008,fre=0.,nc=15,cr=((.34,.004),(.67,.004))))]
for n,F,Bk,t,q,o in SW:petal(n,F,Bk,t,q,**o)
# ---- 앞 덩어리 밑의 안쪽 머리: 겹치지 않는 면 한 장씩. 아래 끝은 톱니(다발마다 가르마 쪽 모서리가 뾰족하게 내려온다), 다발 사이는 얕은 골
RE=np.array([[-62,-12],[-55,-9],[-46,7],[-30,23],[-11,28],[6,25],[16,20],[27,25],[40,24],[51,10],[57,-6],[64,-12]],float);re_=PC(RE[:,0],RE[:,1])      # 앞 덩어리 아래 가장자리
def inner(name,teeth,sg,q,nv=20,hi=.036):      # teeth: (안쪽 방위, 바깥 방위, 안쪽 높이, 바깥 높이, 골 깊이)
    a0=[];e0=[];w_=[];g0=[]
    for (x,y,lo,up,gd) in teeth:
        n=max(7,int(abs(y-x)/1.6));w=np.r_[0,.03,.08,np.linspace(.16,1,n)];a0+=list(x+(y-x)*w+(0 if w[0] else 0));e=lo+(up-lo)*w**.9+1.1*(1-ss(0,.14,w))**2;e0+=list(e);w_+=list(w);g0+=[gd]*len(w)
    a0,e0,w_,g0=map(np.array,(a0,e0,w_,g0));a0=a0+sg*np.where(w_==0,.12,0);e0=e0+at(np.abs(a0));v=np.r_[0,.012,.03,np.linspace(.07,1,nv-3)];V=v[:,None]
    far=np.abs(a0-16);a1=a0+sg*(.30*far*ss(0,14,far)+4*ss(0,20,far));a1=np.clip(a1,-58,58);e1=np.maximum(re_(a1)+13,e0+8);bow=ss(0,1,V)
    d=dirv(a0[None]*(1-bow)+a1[None]*bow,e0[None]*(1-V)+e1[None]*V);z=skin(d);nc=len(a0)
    sc=(1-np.abs(2*w_-1)**2.4)[None]*g0[None]*ss(.01,.16,V)*(1-.45*ss(.4,1,V))
    h=hi*(.16+.84*np.sin(np.pi/2*np.clip(V/.75,0,1))**.9)*(.85+.15*ss(0,16,far))[None]*ss(54,38,np.abs(a0))[None]+.004*ss(52,46,np.abs(a0))[None];h[0]=.0006;r=z+h
    dd=d.reshape(-1,3);x=np.max([cast(m,dd) for m in UP],0).reshape(r.shape);u_=x-z      # 덩어리 밑면까지의 높이: 빈 곳은 위 값으로 채우고 고르게
    for c_ in range(nc):
        ok_=np.nonzero(x[:,c_]>0)[0];u_[:,c_]=np.interp(np.arange(nv),ok_,u_[ok_,c_]) if len(ok_) else h[:,c_]+.004
    u_=gaussian_filter(u_,(2.2,3.),mode='nearest');b_=h+(np.maximum(u_-.005,h)-h)*np.clip((V-(.06+.29*ss(4,20,far)[None]))/(.45+.2*ss(4,20,far)[None]),0,1)**1.3;b_[3:]=gaussian_filter(b_,(1.4,2.),mode='nearest')[3:];r=z+b_+sc*(1-.5*ss(.5,1,V));r=np.where(x>0,np.minimum(r,x-.003),r)
    for m in UP:
        if m.get('sl'):y=cast(m,dd).reshape(r.shape);r=np.where(y>0,np.minimum(r,y-.004),r)      # 올백 밑으로
    r=np.maximum(r,z+.0006);P=C+d*r[...,None];W=P.reshape(-1,3);qd=grid(P,0);f=np.cross(W[qd[:,2]]-W[qd[:,0]],W[qd[:,3]]-W[qd[:,1]]);qd=qd[:,::-1] if (f*(W[qd].mean(1)-C)).sum()<0 else qd
    M.append(dict(name=name,kind=0,P=W,U=np.stack(np.broadcast_arrays(.5+(w_-.5)[None]*.7,.30+.60*V),-1).reshape(-1,2),A=np.repeat(1-.34*ss(.12,.75,V),nc,1).ravel(),S=np.zeros(len(W)),I=tri(qd),Q=np.full(len(W),q),d=dd,T=np.repeat(V,nc,1).ravel()))
    b_=np.zeros(r.shape,bool);b_[[0,-1]]=1;b_[:,[0,-1]]=1;IN.append(dict(P=W,I=tri(qd),rim=cKDTree(d[b_]),rr=r[b_]))
from scipy.ndimage import gaussian_filter
IN=[]
def slick(nr=38,nc=97):      # 가르마 쪽 관자놀이 올백: 헤어라인에서 귀 위 뒤로 흐르는 매끈한 한 장. 결은 얕은 골로만, 아래 가장자리는 얇아져 옆머리에 붙는다
    F=[(64,-20),(71,-18),(79,-14),(89,-10),(106,-12)];B_=[(-13,26),(-10,42),(6,62),(76,60),(108,24)]
    a=curve(F,nr);c=curve(B_,nr);v=np.linspace(0,1,nc);t=np.linspace(0,1,nr);d=un(a[:,None]*(1-v)[None,:,None]+c[:,None]*v[None,:,None])
    ha=np.linspace(64,-13,800);he=at(np.abs(ha))-1.;he=gaussian_filter(he,18,mode='nearest');hd=dirv(ha,he);hl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(hd,axis=0),axis=1))];iv=np.interp(v*hl[-1],hl,np.arange(800))
    d0=un(np.stack([np.interp(iv,np.arange(800),hd[:,i]) for i in range(3)],1));hn_=un(np.cross(np.gradient(d0,axis=0),d0));hn_*=np.sign(hn_[:,1:2]+1e-9);d0=un(d0+hn_*np.radians(.45)*np.abs(np.sin(np.pi*v*15))[:,None])
    # 뿌리에서 뒤로: 헤어라인에서 시작해 귀 위로 모이는 흐름과 섞는다
    w=((1-t)**2.2)[:,None,None];d=un(d+(d0-d[0])[None]*w)
    z=skin(d);T=t[:,None];wv=v+.05*np.sin(2.2*T+3*v)      # 결은 살짝 휘며 흐른다
    g=np.abs(np.sin(np.pi*wv*12))**.55;em=ss(.015,.29,v)[None]      # 아래로 갈수록 얇고 어두워져 옆머리에 스민다
    h=.0012+(.0102+.0180*em*ss(1,.7,T))*np.sin(np.pi/2*np.clip(T/(.40-.02*ss(.42,.22,v)[None]),0,1))**.85*(1-.24*(1-g)*ss(.05,.3,v)[None]*ss(.0,.25,T));r=z+h
    dd=d.reshape(-1,3);x=np.max([cast(m,dd) for m in UP],0).reshape(r.shape)
    q=np.degrees(2*np.arcsin(np.clip(PT.query(dd)[0]/2,0,1))).reshape(r.shape);tg=np.where(x>0,x,9.)      # 가르마 앞끝: 올백이 뿌리 밑면까지 차올라 붙는다(안 그러면 밑으로 빈 속이 보인다)
    bd=root_(d)-.004;r=r+(np.maximum(bd,r)-r)*ss(11,3,q)*ss(.10,.34,T);eq=azel(dd)[1].reshape(r.shape);r=np.where((q<14)&(eq>38),np.minimum(r,root_(d)-.004-.022*ss(38,47,eq)),r);r=np.maximum(r,z+.0008);r=z+gaussian_filter(r-z,(1.2,1.2),mode='nearest')*np.where(T<.03,.5,1.)
    r=np.where(x>0,np.minimum(r,np.maximum(x-.0025-.0015*ss(3,11,q),z+.0008)),r);P=(C+d*r[...,None]).reshape(-1,3)
    qd=grid(P.reshape(nr,nc,3),0);f=np.cross(P[qd[:,2]]-P[qd[:,0]],P[qd[:,3]]-P[qd[:,1]]);qd=qd[:,::-1] if (f*(P[qd].mean(1)-C)).sum()<0 else qd
    M.append(dict(name='올백',kind=0,P=P,U=np.stack(np.broadcast_arrays(.5+(v-.5)[None]*.6,.30+.45*T),-1).reshape(-1,2),A=((1-.17*(1-g)*ss(.02,.2,T))*(V_.get('sb',.48)+(1-V_.get('sb',.48))*ss(.02,.35,v)[None]*ss(1,.72,T))).ravel(),S=np.zeros(len(P)),I=tri(qd),Q=np.full(len(P),213),d=dd,T=np.repeat(t,nc)))
    b_=np.zeros(r.shape,bool);b_[[0,-1]]=1;b_[:,[0,-1]]=1;IN.append(dict(P=P,I=tri(qd),rim=cKDTree(d[b_]),rr=r[b_],sl=1))
slick();UP+=IN;IN=[]
UP+=IN
for sg,F_,B_ in((1,[(-54,62),(-58.5,30),(-61,4),(-65,-10)],[(-90,60),(-95,28),(-95,1),(-88,-14)]),):petal('귀앞',F_,B_,(-76,-27),210,sg=sg,off=-.022,dep=.009,bulge=.013,nr=28,nc=13,cr=((.36,.004),(.68,.003)),und=1,nf=1)      # 귀 앞 옆머리는 넓은 한 가닥
# ---- 뒤: 정수리에서 부챗살로 내려오는 넓은 잎 가닥 두 겹, 그 아래 목덜미 층
def fan(name,a,w,e,q,e0=89.9,dx=0,**o):
    g=lambda s:[(a+s*w*.9,e0),(a+s*w,(e0+34)/2),(a+s*w*1.04,min(34,e0-20)),(a+s*w*1.04,8),(a+s*w*.92,e+20),(a+s*w*.58,e+8)];petal(name,g(-1),g(1),(a+dx,e),q,**dict(dict(bulge=.020,edge=.018,wrap=.026,nr=34,nc=13,cr=((.36,.002),(.68,.002)),rt=.3,und=1,dep=.004),**o))
for a_,w_,e_,o_,x_ in((179,17,-37,.014,0),(151,15.5,-29,.009,3),(-152,16,-32,.009,-3),(123,16,-25,.004,4),(-124,16,-22,.004,-4),(-98,15,-15,.0,-3)):fan('뒤',a_,w_,e_,222,off=o_,dx=x_)
# ---- 가르마 골: 좌우 뿌리가 만나는 들쭉날쭉한 틈 위에 매끈한 띠 하나
def seam(n=54,q=236):
    el=np.linspace(23,82,n);of=np.array([-3.,-2.2,-1.4,-.7,0,.7,1.4,2.2,3.]);c=dirv(np.full(n,16.4),el);tg=un(np.gradient(c,axis=0));sd=un(np.cross(tg,c));d=un(c[:,None]+sd[:,None]*np.radians(of)[None,:,None]);dd=d.reshape(-1,3)
    o=np.max([cast(m,dd) for m in UP],0).reshape(n,-1);o=np.where(o>0,o,np.nan);md=np.nanmedian(o,0);o=np.where(np.isnan(o),md,o)
    for _ in range(2):o=np.maximum(gaussian_filter(o,(2.6,.7),mode='nearest'),0)
    hi=np.max(np.stack([np.roll(o,k,0) for k in(-1,0,1)]),0);hi[[0,-1]]=o[[0,-1]];e=np.abs(of)/3.;hi=.5*hi+.5*o;v=np.linspace(0,1,n)[:,None];r=hi+(.0018*(1-e**2)-.0042*(1-e)**2)[None]*ss(0,.08,v)*ss(1,.92,v)-.0045*(e[None]**6)-.006*(1-ss(0,.06,v)*ss(1,.94,v))
    P=(C+d*r[...,None]).reshape(-1,3);qd=grid(d,0);f=np.cross(P[qd[:,2]]-P[qd[:,0]],P[qd[:,3]]-P[qd[:,1]]);qd=qd[:,::-1] if (f*(P[qd].mean(1)-C)).sum()<0 else qd
    M.append(dict(name='가르마골',kind=0,P=P,U=np.stack(np.broadcast_arrays(.5+.12*of[None]/3.,.35+.2*v),-1).reshape(-1,2),A=np.tile(1-.38*(1-e)**1.5,n),S=np.zeros(len(P)),I=tri(qd),Q=np.full(len(P),q),d=dd,T=np.repeat(v,len(of),1).ravel()))
# ---- 이마로 흘러내린 잔가닥
def lock(name,pts,w,q,th=.010,nr=22,nc=7,sw=.8,r0=.06,sm=0,c3=None):      # pts: (방위, 높이각, 살 위 높이)
    if c3 is not None:l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c3,axis=0),axis=1))];c=PC(l,c3,axis=0)(np.linspace(0,l[-1],nr));dc=un(c-C)
    else:
        Z=[]
        for v in pts:      # 네 번째 값이 없으면 앞머리 겉면에서 잰 높이
            d0=dirv(*v[:2])[None];Z.append((*d0[0],v[2] if len(v)>3 else max([float(cast(m,d0)[0]) for m in UP]+[float(skin(d0)[0])])-float(skin(d0)[0])+v[2]))
        p=np.array(Z);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,:3],axis=0),axis=1))];x=PC(l,p,axis=0)(np.linspace(0,l[-1],nr));
        if sm:      # 꺾인 데 없이
            from scipy.ndimage import gaussian_filter1d as gf
            y=gf(x,sm,axis=0,mode='nearest');k_=np.minimum(np.arange(nr),np.arange(nr)[::-1])/4.;x=x+(y-x)*np.clip(k_,0,1)[:,None]
        dc=un(x[:,:3]);c=C+dc*(skin(dc)+x[:,3])[:,None];
    t=np.linspace(0,1,nr)
    tg=un(np.gradient(c,axis=0));hz=un(np.cross([0,1.,0],dc));sd=un(hz-tg*(hz*tg).sum(1)[:,None]);nn=un(np.cross(sd,tg));nn=nn*np.sign((nn[-nr//3:]*dc[-nr//3:]).sum());wd=w*(r0+(1-r0)*ss(0,.42,t))*(1-t**2.6)**.8+.0004;s=np.linspace(-1,1,nc)
    for k,(sgn,kd) in enumerate(((1,0),(-1,1))):
        P=c[:,None]+sd[:,None]*(s[None,:,None]*wd[:,None,None])+nn[:,None]*((sgn*(th*(1-np.abs(s)**(2.8 if sm else 2))-(.0032 if sm else 0)*np.exp(-((s-.1)/.15)**2)-(.0018 if sm else 0)*np.exp(-((s+.45)/.13)**2))[None]*(wd/w)[:,None]*(1. if sgn>0 else .45))[...,None]);V=P.reshape(-1,3);qd=grid(P,0);f=np.cross(V[qd[:,2]]-V[qd[:,0]],V[qd[:,3]]-V[qd[:,1]]);o=np.repeat(sgn*nn[:,None],nc,1).reshape(-1,3)[qd[:,0]];qd=qd[:,::-1] if (f*o).sum()<0 else qd
        M.append(dict(name=name,kind=3+kd,P=V,U=np.stack(np.broadcast_arrays(.5+s[None]*.48,.30+.70*t[:,None]),-1).reshape(-1,2),A=np.full(len(V),1. if kd==0 or sm else .6),S=np.repeat(sw*ss(.15,1,t)**1.3,nc)*255,I=tri(qd),Q=np.full(len(V),q),d=un(V-C),T=np.repeat(t,nc)))
def surf(a,e):d0=dirv(a,e)[None];return max([float(cast(m,d0)[0]) for m in UP])-float(skin(d0)[0])
# 사용자가 옆모습에 그린 선(앞으로 z, 위로 y): 뿌리에서 올라갔다가 둥글게 넘어 내려온다
ARCH=np.array([[0,0],[.012,.022],[.034,.040],[.062,.044],[.090,.028],[.112,-.008],[.122,-.055],[.120,-.105],[.106,-.155],[.080,-.200]])
_r=C+dirv(12,at(12)-.6)*(skin(dirv(12,at(12)-.6)[None])[0]+.002);ARCH=ARCH-ARCH[0]+[C[2]+np.hypot(_r[0],_r[2]-C[2]),_r[1]]      # 뿌리 = 헤어라인 위
def face(d):      # 앞머리 겉면(부피 줄인 뒤 자리)
    s_=skin(d);o=np.max([cast(m,d) for m in IN],0);return s_+np.maximum(o-s_,0)*V_.get('vol',.94)
def fall(name,w,q,sp,m,k=1.,drop=1.,a=12,cv=0.,**o):      # 세 가닥이 한 뿌리(방위 a)에서 나온다. sp: 꼭대기에서 옆으로 벌어진 거리, m: 내려가며 옆으로 가는 기울기(정면에서 곧은 선), k: 아치 크기, drop: 내려오는 길이
    from scipy.ndimage import gaussian_filter1d as gf
    A=ARCH[0]+(ARCH-ARCH[0])*k;m_=np.argmax(A[:,1]);tp=A[m_,1];A[m_+1:,1]=tp+(A[m_+1:,1]-tp)*drop;l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))];s_=np.linspace(0,1,90);p=gf(PC(l/l[-1],A,axis=0)(s_),2.5,axis=0,mode='nearest')
    top=np.argmax(p[:,1]);x=(ARCH[0,0]-C[2])*np.sin(np.radians(a))+sp*ss(0,s_[top],s_)+m*np.where(np.arange(90)>top,p[top,1]-p[:,1],0)+cv*np.where(np.arange(90)>top,np.sin(np.pi*np.clip((s_-s_[top])/(1-s_[top]),0,1)),0);c=np.stack([x,p[:,1],C[2]+(p[:,0]-C[2])*np.cos(np.radians(a))],1)
    d=un(c-C);r=np.linalg.norm(c-C,axis=1);up=np.maximum(0,face(d)+.004+.013*ss(0,.16,s_)-r);c=c+d*(gf(np.maximum.reduce([np.roll(up,k)*(np.arange(90)>=k) for k in(0,3,6)]+[up]),5,mode='nearest')*ss(-.06,.03,s_))[:,None];lock(name,None,w,q,c3=c,r0=.45,nr=32,nc=9,sm=1,**o)
if 0:
    fall('떨굼하나',.021,250,-.022,-.12,k=1.,drop=1.05,th=.012,cv=-.030)
    fall('떨굼둘',.017,248,.022,.14,k=.88,drop=.88,th=.010,cv=.022)
# ---- 속 메움: 가닥이 만나는 틈으로 검은 속이 비치지 않게, 겉에서 6mm쯤 밑에 한 장
from scipy.ndimage import median_filter,minimum_filter,gaussian_filter
nb=72;nR=40;w_=np.linspace(-180,180,nb+1);ext=np.where(np.abs(w_-16)<26,47,np.where(np.abs(w_)<62,34,46));ext=np.where((w_>27)&(w_<80),67,ext);ext=np.where(np.abs(w_)>78,98,ext);ext=np.where(np.abs(w_)>116,99,ext);ext=np.r_[gaussian_filter(np.r_[ext[:-1]].astype(float),1.2,mode='wrap'),0];ext[-1]=ext[0];g_=np.linspace(0,1,nR)[:,None]
d=dirv(np.broadcast_to(w_,(nR,nb+1)),90-ext[None]*g_);dd=d.reshape(-1,3);cs=np.array([cast(m,dd) for m in UP]);o_=cs.max(0).reshape(nR,nb+1);lo_=np.where(cs>0,cs,9.).min(0).reshape(nR,nb+1);wr=lambda F,a,k:F(np.pad(np.pad(a[:,:-1],((0,0),(6,7)),'wrap'),((6,6),(0,0)),'edge'),k)[6:-6,6:-6];md=wr(median_filter,o_,(7,9));o_=np.where((o_<md-.010)|(o_<0),md,o_);r=(wr(minimum_filter,o_,(3,3))-.005-.008*(np.abs(w_-16)<30)[None]*(g_>.6));r=(r+(np.minimum(r,wr(minimum_filter,lo_,(3,3))-.009)-r)*ss(12,22,ext[None]*g_)*(1-ss(40,28,np.abs(w_-16))[None]*ss(52,44,ext[None]*g_))).ravel()
_q=np.degrees(2*np.arcsin(np.clip(PT.query(dd)[0]/2,0,1)));r=np.where(_q<30,np.minimum(r,root_(dd)-.021),r)      # 가르마 골 밑으로
P=C+dd*np.maximum(r,skin(dd)+.0032+.003*np.repeat(ss(62,74,np.abs(w_))[None],nR,0).ravel())[:,None];qd=grid(d,0);n=np.cross(P[qd[:,2]]-P[qd[:,0]],P[qd[:,3]]-P[qd[:,1]]);qd=qd[:,::-1] if (n*(P[qd].mean(1)-C)).sum()<0 else qd
M.append(dict(name='가마메움',kind=2,P=P,U=np.tile([.5,.5],(len(P),1)),A=np.full(len(P),.9),S=np.zeros(len(P)),I=tri(qd),Q=np.full(len(P),5),d=dd,T=np.ones(len(P))))
NR[0]=1
# ---- 면 방향: 제 면 + 매끈한 부피
def hn(d):
    q=.03;t=un(np.cross(d,[0,1.,.013]));v=np.cross(d,t);f=lambda x:un(x)*HM(un(x))[:,None];n=un(np.cross(f(d+t*q)-f(d-t*q),f(d+v*q)-f(d-v*q)));return n*np.sign((n*d).sum(1))[:,None]
X=[]
for i,m in enumerate(M):
    N=vn(m['P'],m['I'])
    if m['kind']<3:H=hn(m['d']);k=(.5*ss(0,.7,(N*H).sum(1))*(0 if m['name'][:2]=='떨굼' else 1) if m['kind']==0 else np.full(len(N),.92 if m['kind']==1 else .6))[:,None];N=un(N*(1-k)+H*k)
    if m['name'][:2]=='떨굼' and m['kind']==4:N=un(m['d']+.35*N)      # 안쪽 면도 바깥처럼 밝게
    X.append(dict(P=m['P'],N=N,U=m['U'],S=m['S'],K=np.full(len(N),i),A=m['A'],Q=m['Q'],I=m['I']))
z=G['K']<2;zd=un(G['P']-C);za,ze=azel(zd);bl=lambda a:at(np.abs(a))+2.6*ss(47,40,np.abs(a));low=z&(np.abs(za)<62)&(ze<bl(za));q=dirv(za[low],bl(za[low]))      # 밑머리는 톱니 뒤로 물린다
G['P'][low]=C+q*(skin(q)+.0008)[:,None];low=low&False;q=dirv(za[low],bl(za[low]));G['P'][low]=C+q*(skin(q)+.0008)[:,None]
z=z&(ze>0)&(np.abs(za)<75);q=un(G['P'][z]-C);G['P'][z]=C+q*np.minimum(np.linalg.norm(G['P'][z]-C,axis=1),skin(q)+.001+.02*ss(0,12,hd_(q)))[:,None]
zz=np.nonzero(KEEP)[0];q=un(G['P'][zz]-C);rk=np.linalg.norm(G['P'][zz]-C,axis=1)
for m in UP:      # 남긴 가닥은 새 가닥 밑으로
    if m.get('sl'):continue
    x=cast(m,q);dist,_=m['rim'].query(q);rk=np.where(x>0,np.minimum(rk,x-.0035-.006*ss(0,4,np.degrees(dist))*ss(75,60,azel(q)[1])-.004*(G['K'][zz]<2)),rk)
G['P'][zz]=C+q*np.maximum(rk,np.minimum(np.linalg.norm(G['P'][zz]-C,axis=1),skin(q)+.0008))[:,None]
print('남긴 삼각형',len(kI),KEEP.sum(),G['I'].shape);f=np.cross(G['P'][kI[:,1]]-G['P'][kI[:,0]],G['P'][kI[:,2]]-G['P'][kI[:,0]]);kI=kI[np.linalg.norm(f,axis=1)>1e-8];uk,iv=np.unique(kI,return_inverse=True);k0=len(X)
X.append(dict(P=G['P'][uk],N=G['N'][uk],U=G['U'][uk],S=G['S'][uk],K=G['K'][uk]+k0+2,A=G['A'][uk]/250,Q=G['Q'][uk],I=iv.reshape(-1,3)))
J={k:np.concatenate([m[k] for m in X]) for k in('P','N','U','S','K','A','Q')};o=np.cumsum([0]+[len(m['P']) for m in X]);J['I']=np.concatenate([m['I']+k for m,k in zip(X,o)]);
z_=np.linalg.norm(J['P']-C,axis=1);y_=un(J['P']-C);s_=skin(y_);fl_=np.isin(J['K'],[i for i,m in enumerate(M) if m['name'][:2]=='떨굼']);J['P']=C+y_*(s_+np.where((z_>s_)&~fl_,(z_-s_)*V_.get('vol',.94),z_-s_))[:,None]      # 부피 줄이기: 살 위 높이만
ed=np.concatenate([J['I'][:,[0,1]],J['I'][:,[1,2]],J['I'][:,[2,0]]])
# 안 보이는 속면 빼기
def seen(P,I,nv=500):
    t=trimesh.Trimesh(P,I,process=False);i=np.arange(nv)+.5;y=1-2*i/nv;f=np.pi*(1+5**.5)*i;W=np.stack([np.cos(f)*np.sqrt(1-y*y),y,np.sin(f)*np.sqrt(1-y*y)],1);W=W[W[:,1]>-.75];c=P[I].mean(1);n=t.face_normals;ok=np.zeros(len(I),bool)
    for w in W:
        k=np.nonzero(~ok&((n@w)>.02))[0]
        if len(k):ok[k[~t.ray.intersects_any(c[k]+n[k]*2e-4+w*2e-4,np.repeat(w[None],len(k),0))]]=True
    return ok
ok=seen(J['P'],J['I']) if V_.get('cull',1) else np.ones(len(J['I']),bool);v=np.zeros(len(J['P']),bool);v[J['I'][ok]]=True
for _ in range(2):g=v[J['I']].any(1);v[J['I'][g]]=True

g0=g.copy();v0=v.copy()
for _ in range(6):g=v0[J['I']].any(1);v0[J['I'][g]]=True
keep=np.where((J['K'][J['I'][:,0]]>=k0)|np.isin(J['K'][J['I'][:,0]],[i for i,m in enumerate(M) if m['name'][:2]=='떨굼']),1,np.where(np.isin(J['K'][J['I'][:,0]],[i for i,m in enumerate(M) if m['name']=='가마메움']),v0[J['I']].any(1),g0)).astype(bool)      # 밑머리는 여유를 더 남긴다(가닥 틈으로 비친다)
_c=J['P'][J['I']].mean(1)-C;_g=np.degrees(2*np.arcsin(np.clip(PT.query(un(_c))[0]/2,0,1)));keep|=(J['K'][J['I'][:,0]]<k0)&((_g<16)|v0[J['I']].any(1)&np.isin(J['K'][J['I'][:,0]],[i for i,m in enumerate(M) if m['kind']==0]));print('남김',keep.sum())      # 가르마 둘레는 다 남긴다: 낮은 각도에서만 보이는 면이 빠지면 검은 실틈이 된다
print('삼각형',len(J['I']),'→',keep.sum())
AO=np.asarray(igl.ambient_occlusion(J['P'],J['I'].astype(np.int64),J['P']+un(J['N'])*.005,un(J['N']),300)).ravel()
for _ in range(9):
    y=np.zeros(len(AO));c=np.zeros(len(AO));np.add.at(y,ed[:,0],AO[ed[:,1]]);np.add.at(y,ed[:,1],AO[ed[:,0]]);np.add.at(c,ed[:,0],1);np.add.at(c,ed[:,1],1);AO=.6*AO+.4*y/np.maximum(c,1)
FL=np.isin(J['K'],[i for i,m in enumerate(M) if m['name'][:2] in('떨굼','가마')]);AO=np.where(FL,np.maximum(AO,.72),AO);J['A'][FL]=np.maximum(J['A'][FL],.85)
_pq=np.degrees(2*np.arcsin(np.clip(PT.query(un(J['P']-C))[0]/2,0,1)));K1=np.isin(J['K'],[i for i,m in enumerate(M) if m['kind']==1]);z0=np.nonzero(np.isin(J['K'],[i for i,m in enumerate(M) if m['kind']==0]))[0];ix=cKDTree(J['P'][z0]).query(J['P'][K1])[1]      # 옆면의 그늘은 바로 곁 겉면을 따른다(따로 두면 검은 선으로 보인다)
AO[K1]=AO[z0[ix]];J['A'][K1]=np.maximum(J['A'][K1],.86)
J['A']=J['A']*(1-V_.get('pa',.38)*np.exp(-(_pq/2.6)**2))      # 가르마 골은 조금 어둡게
J['A']=J['A']*np.where(J['K']>=k0,1,1-.42*np.clip((AO-.35)/.6,0,1))*250;J['I']=J['I'][keep];v=np.unique(J['I']);mp=np.full(len(J['P']),-1);mp[v]=np.arange(len(v));J={k:(mp[J[k]] if k=='I' else J[k][v]) for k in J}
fk=np.isin(J['K'][J['I'][:,0]],[i for i,m in enumerate(M) if m['name'][:2]=='떨굼']);J['I']=np.concatenate([J['I'][~fk],J['I'][fk]]);FLN=int((~fk).sum()*3)
for k in 'ASQK':J[k]=np.round(J[k]).clip(0,255).astype('u1')
P=J['P'];print('점',len(P),'높이',P[:,1].max().round(3),'앞',P[:,2].max().round(3),'뒤',P[:,2].min().round(3),'폭',np.abs(P[:,0]).max().round(3))
dn=next(h for h in D['hairs'] if h['id'].startswith('dandy'));h=dict(p=b(np.round(P*16384).astype('<i2')),n=b(np.round(un(J['N'])*127).astype('i1')),i=b(J['I'].astype('<u2')),uv=b(np.round(J['U'].clip(0,1)*65535).astype('<u2')),sw=b(J['S']),k=b(J['K']),lk=[],col=dn['col'],tex=dn['tex'],id='sideb',name='사이드뱅',fy=dn['fy'],f=0,fl=FLN,ro=dn['ro'],kc=dn['kc'],ts=dn['ts'],ao=b(J['A']))
D['hairs']=[x for x in D['hairs'] if x['id']!='sideb']+[h];s=json.dumps(D,separators=(',',':'),ensure_ascii=False);open(OUT,'w').write(s);print(OUT,len(s))
