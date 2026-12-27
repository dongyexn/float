"""리젠트(북부대공). python3 regent.py [n1game.json] [out] — 다른 머리는 건드리지 않는다. 다시 돌리면 그 자리만 바꾼다.
 이마선에서 솟아 뒤로 넘어가는 큰 가닥(top) → 뒤로 빗은 옆가닥(side) → 뒤 가닥(back) 순으로 위에서부터 짓고, 아래 것은 위 것 밑으로 누른다. 이마로 흘러내린 잔가닥은 따로."""
import json,base64,sys,os,numpy as np,trimesh,igl
from scipy.interpolate import PchipInterpolator as PC
from scipy.spatial import cKDTree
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
HL=np.array([[0,22],[14,22.6],[27,23],[37,22.4],[46,17.6],[54,8.8],[59.5,0],[63.5,-12],[65,-22],[71,-19.5],[75,-15.5],[78,-11.5],[81,-8.6],[84,-7],[88,-6.5],[92,-7.4],[95.5,-10.5],[99,-16],[102.5,-23],[106.5,-29],[112,-33],[120,-35],[180,-36]],float)
at=PC(HL[:,0],HL[:,1]);A_=np.linspace(0,180,1441);LD=cKDTree(np.concatenate([dirv(A_,at(A_)),dirv(-A_,at(A_))]))
def hd_(d):      # 헤어라인에서 안쪽으로 들어온 각도(밖은 음수)
    a,e=azel(d);q=np.degrees(2*np.arcsin(np.clip(LD.query(d.reshape(-1,3))[0]/2,0,1))).reshape(a.shape);return np.where(e>at(np.abs(a)),q,-q)
def thick(d):      # 머리 두께: 앞이 가장 높고 옆은 붙고 뒤로 흘러내린다
    a,e=azel(d);la=np.degrees(np.arcsin(np.clip(d[...,0],-1,1)));ph=np.degrees(np.arctan2(d[...,1],d[...,2]));ph=np.where(ph<-90,ph+360,ph)
    t=V_.get('side',.030)+V_.get('top',.032)*ss(0,48,e)+V_.get('pomp',.088)*np.exp(-(np.maximum(0,ph-V_.get('pc',56))/40)**2)*np.exp(-(np.minimum(0,ph-V_.get('pc',56))/30)**2)*ss(50,14,np.abs(la))*ss(8,30,e)
    t=t+V_.get('occ',.014)*np.exp(-((ph-158)/34)**2)*ss(62,25,np.abs(la))
    h=hd_(d);fr=ss(62,46,np.abs(a));edge=(1-fr)*(.10+.90*ss(0,15,h))+fr*(.04+.96*np.sin(np.pi/2*np.clip(h/V_.get('rise',17),0,1))**.85);return t*edge*(h>-60)
HM=lambda d:skin(d)+thick(d)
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
def petal(name,F,Bk,tip,q,off=0.,cr=(),bulge=.017,edge=.012,wrap=.022,nr=30,nc=13,dep=.0032,sg=1,sw=0.,rt=.10):
    a=curve(list(F)+[tip],nr);c=curve(list(Bk)+[tip],nr);t=np.linspace(0,1,nr);tt=np.where(t>.6,.6+.4*(1-(1-(t-.6)/.4)**1.3),t);a,c=[un(np.stack([np.interp(tt,t,z[:,i]) for i in range(3)],1)) for z in(a,c)];t=tt
    s=(1-np.cos(np.linspace(0,np.pi,nc)))/2*.5+np.linspace(0,1,nc)*.5;d=un(a[:,None]*(1-s)[None,:,None]+c[:,None]*s[None,:,None])*np.array([sg,1,1]);T=t[:,None];wf=np.clip(np.linalg.norm(a-c,axis=1)/.26,0,1)[:,None]
    h=HM(d);pr=1-np.abs(2*s-1)**2.2;lay=ss(.0,rt,T);ee=np.zeros(nc);ee[0]=ee[-1]=1
    r=h+off*lay+bulge*pr[None]*wf*ss(0,.16,T)-edge*.4*ee[None]*np.maximum(wf,.35)*lay;r[-1]-=edge*.3
    for s0,g0 in cr:r=r-g0*np.exp(-((s-s0)/.055)**2)[None]*ss(.04,.2,T)*ss(1,.7,T)      # 큰 가닥 안의 얕은 골
    dd=d.reshape(-1,3);rr=r.ravel().copy()
    for m in UP:      # 뒤 가닥(rt>.2)은 뿌리까지 누른다 — 안 그러면 위 가닥을 뚫고 나온다
        x=cast(m,dd);dist,ix=m['rim'].query(dd);ang=np.degrees(dist);hit=x>0;lim=np.where(hit,x-.0045-dep*ss(0,4,ang),m['rr'][ix]-.004);w=np.where(hit,1.,ss(6,1,ang));w=w*(1. if rt>.2 else np.repeat(ss(0,.05,T),nc,1).ravel());rr=rr+(np.minimum(rr,lim)-rr)*w
    r=np.maximum(rr.reshape(r.shape),skin(d)+.0008);P=C+d*r[...,None];ring=lambda x:np.concatenate([x[:,0],x[::-1,-1][1:]]);rd=ring(d);md=np.concatenate([d[:,nc//2],d[::-1,nc//2][1:]]);rh=ring(r-h);t2=np.concatenate([t,t[::-1][1:]]);rw=.25+.75*ss(.0,.2,t2);rows=[ring(P)]
    for g,dp in((.04,.4),(.18,.85),(.44,1.)):e=un(rd*(1-g)+md*g);rows.append(C+e*np.maximum(HM(e)+rh-wrap*dp*rw,skin(e)+.0004)[:,None])
    X=np.stack(rows,1);sy=sw*ss(.4,1,T)**1.4*np.ones((1,nc));us=s if sg>0 else 1-s;side=np.r_[np.zeros(nr),np.ones(nr-1)]
    qd=grid(P,0);V=P.reshape(-1,3);f=np.cross(V[qd[:,2]]-V[qd[:,0]],V[qd[:,3]]-V[qd[:,1]]);qd=qd[:,::-1] if (f*(V[qd].mean(1)-C)).sum()<0 else qd
    M.append(dict(name=name,kind=0,P=V,U=np.stack(np.broadcast_arrays(.5+(us-.5)[None]*(.35+.65*ss(0,.2,T)),.30+.70*T),-1).reshape(-1,2),A=np.ones(len(V)),S=sy.ravel()*255,I=tri(qd),Q=np.full(len(V),q),d=dd,T=np.repeat(T,nc,1).ravel()))
    m=dict(P=V,I=tri(qd),rim=cKDTree(rd),rr=ring(r));UP.append(m)
    ue=np.where((side>.5)==(sg>0),.93,.07);W=X.reshape(-1,3);qe=grid(X,0);f=np.cross(W[qe[:,2]]-W[qe[:,0]],W[qe[:,3]]-W[qe[:,1]]);qe=qe[:,::-1] if (f*(W[qe].mean(1)-V.mean(0))).sum()<0 else qe
    M.append(dict(name=name,kind=1,P=W,U=np.repeat(np.stack([.5+(ue-.5)*(.35+.65*ss(0,.2,t2)),.30+.70*t2],-1)[:,None],4,1).reshape(-1,2),A=np.stack([1-(1-v)*ss(.0,.2,t2) for v in(1.,.88,.74,.66)],1).ravel(),S=np.repeat(ring(sy)[:,None],4,1).ravel()*255,I=tri(qe),Q=np.full(len(W),20),d=np.repeat(rd[:,None],4,1).reshape(-1,3),T=np.repeat(t2[:,None],4,1).ravel()))
TOP=[('가운데',[R(-16,24.5),R(-15,45),R(-8,75),R(-2,112),R(2,145)],[R(12,24),R(16,45),R(20,75),R(19,112),R(15,143)],R(9,174),240,dict(off=.009,nr=36,nc=17,cr=((.36,.005),(.70,.003)),bulge=.020)),
('왼큰',[R(-35,30),R(-38,49),R(-35,78),R(-27,114),R(-18,148)],[R(-12,24),R(-11,45),R(-4,75),R(1,110),R(4,142)],R(-7,182),225,dict(off=.004,nr=36,nc=17,cr=((.55,.005),))),
('오른큰',[R(8,24),R(12,45),R(16,75),R(15,110),R(11,142)],[R(33,29.5),R(39,49),R(43,78),R(39,113),R(30,146)],R(23,183),220,dict(off=.003,nr=36,nc=17,cr=((.50,.004),))),
('왼끝',[R(-41,34),R(-49,54),R(-53,82),R(-48,116),R(-38,150)],[R(-31,28.5),R(-34,49),R(-31,78),R(-24,112),R(-16,146)],R(-30,188),205,dict(bulge=.013)),
('오른끝',[R(29,28),R(35,49),R(39,78),R(36,112),R(27,144)],[R(41,34),R(51,54),R(56,82),R(51,116),R(40,150)],R(36,186),200,dict(bulge=.013))]
SIDE=[('옆하나',[(41,31),(54,40),(80,47),(113,45),(140,28)],[(54,14),(65,24),(85,30),(108,28),(132,16)],(159,3),180,dict(off=-.001,bulge=.013,cr=((.5,.0035),))),
('옆둘',[(55,20),(64,27),(84,33),(108,31),(131,19)],[(63.5,5),(71,12),(90,16),(114,10),(137,-2)],(157,-13),165,dict(off=-.002,bulge=.012)),
('옆셋',[(63,8.5),(70,16),(90,19),(114,13),(137,1)],[(68,-3.5),(74.5,-.5),(86,2),(99,0),(114,-8),(128,-17)],(147,-26),150,dict(off=-.003,bulge=.013))]
BACK=[('뒤하나',[(131,32),(138,13),(143,-6),(149,-22)],[(169,40),(168,20),(169,0),(171,-18)],(161,-35),120,dict(off=-.003,rt=.3)),
('뒤둘',[(110,-4),(116,-9),(122,-17),(128,-25)],[(141,22),(145,9),(149,-6),(154,-22)],(142,-34.5),110,dict(off=-.005,bulge=.013,rt=.3))]
for n,F,Bk,t,q,o in TOP:petal(n,F,Bk,t,q,**o)
for n,F,Bk,t,q,o in SIDE:
    for sg in(1,-1):petal(n,F,Bk,t,q,sg=sg,**o)
petal('뒤가운데',[(163,40),(164,20),(165,0),(168,-18)],[(197,40),(196,20),(195,0),(192,-18)],(182,-35.5),130,off=-.002,rt=.3)
for n,F,Bk,t,q,o in BACK:
    for sg in(1,-1):petal(n,F,Bk,t,q,sg=sg,**o)
# ---- 밑머리: 헤어라인까지 딱 맞는 한 장(관자놀이·구레나룻·귀 둘레는 이게 보인다)
x_=np.concatenate([np.linspace(0,42,12)[:-1],np.linspace(42,116,60)[:-1],np.linspace(116,180,16)]);a=np.concatenate([-x_[::-1],x_[1:]]);U,VV=len(a)-1,28;f=np.linspace(0,1,VV+1);f=1-(1-f)**1.35;e=90-(90-at(np.abs(a)))[:,None]*f[None];d=dirv(np.repeat(a[:,None],VV+1,1),e);dd=d.reshape(-1,3);r=(skin(d)+.0006+np.minimum(thick(d)*.72,.030)*ss(0,3,hd_(d)+.4)).ravel()
for m in UP:
    x=cast(m,dd);dist,_=m['rim'].query(dd);r=np.where(x>0,np.minimum(r,x-.003-.004*ss(0,4,np.degrees(dist))),r)
r=np.maximum(r,skin(dd)+.0006);P=C+dd*r[:,None];q=grid(d,0);n=np.cross(P[q[:,2]]-P[q[:,0]],P[q[:,3]]-P[q[:,1]]);q=q[:,::-1] if (n*(P[q].mean(1)-C)).sum()<0 else q
M.insert(0,dict(name='밑머리',kind=2,P=P,U=np.tile([.5,.62],(len(P),1)),A=np.ones(len(P)),S=np.zeros(len(P)),I=tri(q),Q=np.full(len(P),5),d=dd,T=np.ones(len(P))))
# ---- 이마로 흘러내린 잔가닥
def lock(name,pts,w,q,th=.010,nr=22,nc=7,sw=.8):      # pts: (방위, 높이각, 살 위 높이)
    p=np.array([(*dirv(a,e),h) for a,e,h in pts]);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,:3],axis=0),axis=1))];x=PC(l,p,axis=0)(np.linspace(0,l[-1],nr));dc=un(x[:,:3]);c=C+dc*(skin(dc)+x[:,3])[:,None];t=np.linspace(0,1,nr)
    tg=un(np.gradient(c,axis=0));sd=un(np.cross(tg,dc));nn=un(np.cross(sd,tg));nn*=np.sign((nn*dc).sum(1))[:,None];wd=w*(.06+.94*ss(0,.42,t))*(1-t**2.6)**.8+.0004;s=np.linspace(-1,1,nc)
    for k,(sgn,kd) in enumerate(((1,0),(-1,1))):
        P=c[:,None]+sd[:,None]*(s[None,:,None]*wd[:,None,None])+nn[:,None]*((sgn*th*(1-s**2)[None]*(wd/w)[:,None]*(1. if sgn>0 else .45))[...,None]);V=P.reshape(-1,3);qd=grid(P,0);f=np.cross(V[qd[:,2]]-V[qd[:,0]],V[qd[:,3]]-V[qd[:,1]]);o=np.repeat(sgn*nn[:,None],nc,1).reshape(-1,3)[qd[:,0]];qd=qd[:,::-1] if (f*o).sum()<0 else qd
        M.append(dict(name=name,kind=3+kd,P=V,U=np.stack(np.broadcast_arrays(.5+s[None]*.48,.30+.70*t[:,None]),-1).reshape(-1,2),A=np.full(len(V),1. if kd==0 else .6),S=np.repeat(sw*ss(.15,1,t)**1.3,nc)*255,I=tri(qd),Q=np.full(len(V),q),d=un(V-C),T=np.repeat(t,nc)))
if V_.get('lock',1):
    lock('잔가닥하나',[(-2,46,.060),(-8,42,.086),(-16,35,.084),(-22.5,26,.056),(-25.5,16,.027),(-25,6.5,.012),(-21.5,-1.5,.009),(-19,-6,.009)],.031,250,th=.011,nr=32)
    lock('잔가닥둘',[(0,46,.060),(-4,41,.084),(-9.5,34,.074),(-14,25,.042),(-16,16,.019),(-14.5,8,.010),(-11.5,3,.009)],.019,248,th=.008,nr=28)
    lock('잔가닥셋',[(3,46,.060),(7,40,.078),(12.5,32,.060),(16.5,24,.030),(18.5,16.5,.013),(18,11,.010)],.014,246,th=.006,nr=24)
# ---- 면 방향: 제 면 + 매끈한 부피
def hn(d):
    q=.03;t=un(np.cross(d,[0,1.,.013]));v=np.cross(d,t);f=lambda x:un(x)*HM(un(x))[:,None];n=un(np.cross(f(d+t*q)-f(d-t*q),f(d+v*q)-f(d-v*q)));return n*np.sign((n*d).sum(1))[:,None]
X=[]
for i,m in enumerate(M):
    N=vn(m['P'],m['I'])
    if m['kind']<3:H=hn(m['d']);k=(.5*ss(0,.7,(N*H).sum(1)) if m['kind']==0 else np.full(len(N),.3 if m['kind']==1 else .6))[:,None];N=un(N*(1-k)+H*k)
    X.append(dict(P=m['P'],N=N,U=m['U'],S=m['S'],K=np.full(len(N),i),A=m['A'],Q=m['Q'],I=m['I']))
J={k:np.concatenate([m[k] for m in X]) for k in('P','N','U','S','K','A','Q')};o=np.cumsum([0]+[len(m['P']) for m in X]);J['I']=np.concatenate([m['I']+k for m,k in zip(X,o)]);ed=np.concatenate([J['I'][:,[0,1]],J['I'][:,[1,2]],J['I'][:,[2,0]]])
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
keep=np.where(J['K'][J['I'][:,0]]==0,g,g0)      # 밑머리는 여유를 더 남긴다(가닥 틈으로 비친다)
print('삼각형',len(J['I']),'→',keep.sum())
AO=np.asarray(igl.ambient_occlusion(J['P'],J['I'].astype(np.int64),J['P']+un(J['N'])*.005,un(J['N']),300)).ravel()
for _ in range(2):
    y=np.zeros(len(AO));c=np.zeros(len(AO));np.add.at(y,ed[:,0],AO[ed[:,1]]);np.add.at(y,ed[:,1],AO[ed[:,0]]);np.add.at(c,ed[:,0],1);np.add.at(c,ed[:,1],1);AO=.6*AO+.4*y/np.maximum(c,1)
J['A']=J['A']*(1-.42*np.clip((AO-.35)/.6,0,1))*250;J['I']=J['I'][keep];v=np.unique(J['I']);mp=np.full(len(J['P']),-1);mp[v]=np.arange(len(v));J={k:(mp[J[k]] if k=='I' else J[k][v]) for k in J}
for k in 'ASQK':J[k]=np.round(J[k]).clip(0,255).astype('u1')
P=J['P'];print('점',len(P),'높이',P[:,1].max().round(3),'앞',P[:,2].max().round(3),'뒤',P[:,2].min().round(3),'폭',np.abs(P[:,0]).max().round(3))
dn=next(h for h in D['hairs'] if h['id'].startswith('dandy'));h=dict(p=b(np.round(P*16384).astype('<i2')),n=b(np.round(un(J['N'])*127).astype('i1')),i=b(J['I'].astype('<u2')),uv=b(np.round(J['U'].clip(0,1)*65535).astype('<u2')),sw=b(J['S']),k=b(J['K']),lk=[],col=dn['col'],tex=dn['tex'],id='regent',name='리젠트',fy=dn['fy'],f=0,inn=b(J['Q']),ro=dn['ro'],kc=dn['kc'],ts=dn['ts'],ao=b(J['A']))
D['hairs']=[x for x in D['hairs'] if x['id']!='regent']+[h];s=json.dumps(D,separators=(',',':'),ensure_ascii=False);open(OUT,'w').write(s);print(OUT,len(s))
