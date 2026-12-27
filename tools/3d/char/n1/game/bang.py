"""앞머리 다듬기(2026-12-27). vol.py 다음에 한 번 돌린다: python3 bang.py [n1game.json] [out]
 · 가르마: 한 장이던 앞을 댄디컷 꽃잎 가닥과 같은 구조(볼록한 잎 + 안으로 만 턱, 아래·위 두 층)로. 자리는 지금 겉면의 (방위, 높이각) 지도에서 땄고 이마 창과 바깥선은 그대로.
 · 긴생머리: 보브컷 앞머리 가닥(31~48)을 형태 그대로 심는다."""
import json,base64,sys,os,numpy as np
from scipy.ndimage import gaussian_filter,distance_transform_edt
from scipy.interpolate import PchipInterpolator as PC
D0=os.path.dirname(os.path.abspath(__file__));SRC=sys.argv[1] if len(sys.argv)>1 else D0+'/../../n1game.json';OUT=sys.argv[2] if len(sys.argv)>2 else SRC
D=json.load(open(SRC));u=lambda s,t:np.frombuffer(base64.b64decode(s),t).copy();b=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
H={h['id'].split('_')[0]:h for h in D['hairs']}
if not H['garma'].get('vol') or H['garma'].get('bang'):sys.exit('vol.py 다음에 한 번만')
E_=json.loads(os.environ.get('BG','{}'));C=np.array([0,1.10,.05]);NA,NE=240,121
ss=lambda a,b_,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b_-a),0,1));un=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def ld(h):return dict(P=u(h['p'],'<i2').reshape(-1,3)/16384,N=u(h['n'],'i1').reshape(-1,3)/127.,I=u(h['i'],'<u2').reshape(-1,3).astype(int),U=u(h['uv'],'<u2').reshape(-1,2)/65535,S=u(h['sw'],'u1'),K=u(h['k'],'u1'),A=u(h['ao'],'u1'),Q=u(h['inn'],'u1'))
def sph(P):
    q=P-C;r=np.linalg.norm(q,axis=1);return np.degrees(np.arctan2(q[:,0],q[:,2])),np.degrees(np.arcsin(np.clip(q[:,1]/r,-1,1))),r
def rmap(P,I):
    w=np.array([(i,j,12-i-j) for i in range(13) for j in range(13-i)])/12.;a,e,r=sph(np.einsum('sk,tkc->tsc',w,P[I]).reshape(-1,3));g=np.full((NE,NA),-1.)
    np.maximum.at(g,(np.round((e+90)/1.5).astype(int),np.round(a/1.5).astype(int)%NA),r);return np.where(g<0,np.nan,g)
def fill(g):
    G=np.concatenate([g]*3,1);ix=distance_transform_edt(np.isnan(G),return_distances=False,return_indices=True);return G[tuple(ix)][:,NA:2*NA]
def blur(g,s):
    E=np.radians(np.arange(NE)*1.5-90);G=gaussian_filter(g,(s,0),mode='nearest');return gaussian_filter(np.stack([gaussian_filter(G[i],min(NA/3,s/max(.03,np.cos(E[i]))),mode='wrap') for i in range(NE)]),(s*.5,0),mode='nearest')
def smp(g,a,e):
    x=(a/1.5)%NA;y=np.clip((e+90)/1.5,0,NE-1.001);i=np.floor(x).astype(int);j=np.floor(y).astype(int);f=x-i;h=y-j;i1=(i+1)%NA;i=i%NA
    return (g[j,i]*(1-f)+g[j,i1]*f)*(1-h)+(g[j+1,i]*(1-f)+g[j+1,i1]*f)*h
def dirv(a,e):a,e=np.radians(a),np.radians(e);return np.stack([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)],-1)
azel=lambda d:(np.degrees(np.arctan2(d[...,0],d[...,2])),np.degrees(np.arcsin(np.clip(d[...,1],-1,1))))
def vn(P,I):
    n=np.zeros_like(P);f=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]])
    for k in range(3):np.add.at(n,I[:,k],f)
    return un(n)
def cat(*L):
    o={k:np.concatenate([m[k] for m in L]) for k in('P','N','U','S','K','A','Q')};n=np.cumsum([0]+[len(m['P']) for m in L]);o['I']=np.concatenate([m['I']+k for m,k in zip(L,n)])
    v=np.unique(o['I']);mp=np.full(len(o['P']),-1);mp[v]=np.arange(len(v));return {k:(mp[o[k]] if k=='I' else o[k][v]) for k in o}
def put(h,m):
    h['p']=b(np.round(m['P']*16384).astype('<i2'));h['n']=b(np.round(un(m['N'])*127).astype('i1'));h['i']=b(m['I'].astype('<u2'));h['uv']=b(np.round(m['U'].clip(0,1)*65535).astype('<u2'))
    for k,q in(('sw','S'),('k','K'),('ao','A'),('inn','Q')):h[k]=b(m[q].astype('u1'))
    h['bang']=1
sub=lambda m,f:{**m,'I':m['I'][f]}

# ==== 긴생머리: 보브컷 앞머리를 그대로
def cap(m,sel):      # 가마 한가운데 바늘구멍을 밑에서 막는 작은 판
    q=np.nonzero(sel&(m['U'][:,1]<.33))[0];c=m['P'][q][m['P'][q][:,1]>m['P'][q][:,1].max()-.004].mean(0);t=np.radians(np.arange(8)*45);P=np.r_[[c],c+np.stack([.022*np.sin(t),-.001+0*t,.022*np.cos(t)],1)]-[0,.0035,0]
    return dict(P=P,N=np.tile([0,1.,0],(9,1)),U=np.tile(m['U'][q].mean(0),(9,1)),S=np.zeros(9,'u1'),K=np.zeros(9,'u1'),A=np.full(9,255,'u1'),Q=np.full(9,5,'u1'),I=np.array([(0,1+i,1+(i+1)%8) for i in range(8)]))
L,B=ld(H['long']),ld(H['bob']);kl=L['K'][L['I'][:,0]];old=np.isin(kl,range(36,57));lock=np.isin(kl,(57,60,63,66));kb=B['K'][B['I'][:,0]];new=np.isin(kb,range(31,49))
gm=lambda m,f:rmap(m['P'],m['I'][f]);nv=np.unique(B['I'][new]);a,e,r=sph(B['P'][nv]);ro=smp(blur(fill(gm(L,old)),1.5),a,e);rb=smp(blur(fill(gm(B,new)),1.5),a,e)
import trimesh
def cast(m,F,P,dflt):      # 가운데에서 쏘아 실제 겉면까지 거리
    v=un(P-C);t=trimesh.Trimesh(m['P'],m['I'][F],process=False);loc,ir,_=t.ray.intersects_location(np.repeat(C[None],len(v),0),v,multiple_hits=True);o=np.full(len(v),-1.);np.maximum.at(o,ir,np.linalg.norm(loc-C,axis=1));return np.where(o>0,o,dflt)
wo=ss(38,60,e);wt=ss(60,72,e);cc=cast(L,old,B['P'][nv],ro);ro=ro*(1-wo)+(cc*(1-wt)+np.maximum(cc,cast(L,old|lock,B['P'][nv],ro))*wt)*wo      # 가마 둘레는 옆머리 겉면 높이까지 채운다
f=1+(ro/rb-1)*ss(E_.get('l0',15),E_.get('l1',42),e);r1=r*f;r1=r1*(1-wo)+(ro+.0022*ss(84,70,e))*wo                                    # 정수리 쪽은 긴생머리 높이로, 이마 앞은 보브컷 볼륨 그대로
gl=gm(L,lock);lk=smp(blur(fill(gl),.7),a,e);dl=distance_transform_edt(np.concatenate([np.isnan(gl)]*3,1))[:,NA:2*NA]*1.5;cov=ss(3,0,smp(dl,a,e));r1=np.where(cov>0,r1+(np.minimum(r1,lk-.012)-r1)*cov*ss(64,50,e),r1)      # 옆머리 밑으로
ol=smp(blur(fill(rmap(L['P'],L['I'][~np.isin(kl,(0,1))])),1.),*sph(L['P'])[:2]);al,el,rl=sph(L['P']);wk=ss(58,72,el)*(L['K']<2);L['P']=C+(L['P']-C)*((rl*(1-wk)+np.maximum(rl,ol-.0045)*wk)/rl)[:,None];L['A']=np.where(wk>.5,250,L['A']).astype('u1')      # 가닥 사이 실틈이 검게 보이지 않게
B['P'][nv]=C+(B['P'][nv]-C)*(r1/r)[:,None];LL=cat(sub(L,~old),{**sub(B,new),'K':B['K']+100},cap(L,np.isin(L['K'],(36,42,54,57,60))));print('긴생머리 삼각형',len(L['I']),'→',len(LL['I']));put(H['long'],LL)

# ==== 가르마
G=ld(H['garma']);kg=G['K'][G['I'][:,0]];sheet=np.isin(kg,(0,1));wing=np.isin(kg,(2,3,4,5));gs=rmap(G['P'],G['I'][sheet]);HM=blur(fill(gs),E_.get('hs',1.8));HS=blur(fill(gs),4.)
back=np.isin(kg,range(36,56));HB=blur(fill(rmap(G['P'],G['I'][sheet|back])),2.6)      # 뒷가닥까지 친 겉면(정수리 가닥용)
def curve(P,n):
    P=dirv(*np.array(P,float).T);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];return un(PC(l,P,axis=0)(np.linspace(0,l[-1],n)))
GV=lambda d:np.exp(-(d[...,0]/.036)**2)*ss(.995,.955,d[...,1])      # 가르마 골
M=[]
def petal(name,F,Bk,tip,sg,layer,off=0.,bulge=.018,edge=.018,wrap=.024,nr=24,nc=9,root=.012,grow=.012,flare=0.,zi=0.,hb=0,dep=.006,q=170,sw=1.):
    a=curve(list(F)+[tip],nr);c_=curve(list(Bk)+[tip],nr);t=np.linspace(0,1,nr);t=np.where(t>.6,.6+.4*(1-(1-(t-.6)/.4)**1.25),t);t=np.where(t<.3,.3*(t/.3)**1.5,t);f=np.linspace(0,1,nr)
    a,c_=[un(np.stack([np.interp(t,f,z[:,i]) for i in range(3)],1)) for z in(a,c_)];gw=grow*ss(0,.10,t)*ss(1,.55,t);x_=un(a-c_);c_=un(c_-x_*gw[:,None])      # 위 가장자리만 이웃 밑으로 넓힌다
    s=(1-np.cos(np.linspace(0,np.pi,nc)))/2*.5+np.linspace(0,1,nc)*.5;d=un(a[:,None]*(1-s)[None,:,None]+c_[:,None]*s[None,:,None]);d[...,0]*=1;w=np.linalg.norm(a-c_,axis=1);wf=np.clip(w/.24,0,1)[:,None]
    T=t[:,None];up=ss(0,.12,T);ub=ss(0,.40,T);az,el=azel(d);HX=HB if hb else HM;h=smp(HX,az,el);c=1-np.abs(2*s-1)**2.1
    lay=ss(.02,.38,T);lz=ss(.03,.20,T);r=h+zi*lz-.004*(1-lay)+off*lay+bulge*c[None]*wf*ub+flare*ss(.55,1,T)**1.5;ee=np.zeros(nc);ee[0]=ee[-1]=1;r=r-edge*.35*ee[None]*np.maximum(wf,.35)*lay;r[-1]-=edge*.3
    for uP,uI in UP:      # 위에 놓인 가닥마다 그보다 낮게(한꺼번에 가장 높은 것에 맞추면 중간 가닥을 뚫는다)
        gu=rmap(uP,uI);do=smp(distance_transform_edt(np.concatenate([np.isnan(gu)]*3,1))[:,NA:2*NA]*1.5,az,el);lim=h+smp(blur(fill(gu-HX),.6),az,el)-.0025*lz-dep*ss(.12,.34,T)-.0004;r=r+(np.minimum(r,lim)-r)*ss(5,2.5,do)*ss(.03,.14,T)
    r=r-E_.get('gv',.009)*GV(d)
    m=np.array([sg,1,1]);P=(C+d*r[...,None])*1.;ring=lambda x:np.concatenate([x[:,0],x[::-1,-1][1:]]);rd=ring(d);md=np.concatenate([d[:,nc//2],d[::-1,nc//2][1:]]);rr=ring(r);rw=.16+.84*ss(.02,.26,ring(np.repeat(T,nc,1)));rows=[ring(P)]
    rh=rr-ring(h)      # 턱도 바닥 면의 경사를 따라 말려 들어간다
    for g,dp in((.03,.4),(.16,.85),(.42,1.)):dd=un(rd*(1-g)+md*g);rows.append(C+dd*(smp(HX,*azel(dd))+rh-wrap*dp*rw)[:,None])
    R=np.stack(rows,1);tt=np.concatenate([t,t[::-1][1:]]);side=np.r_[np.zeros(nr),np.ones(nr-1)];sy=sw*ss(.45,1,T)**1.4*np.ones((1,nc))
    def add(X,uv,ao,sy,kind):
        a_,b_=X.shape[:2];I=np.arange(a_*b_).reshape(a_,b_);qd=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4);V=X.reshape(-1,3);n=np.cross(V[qd[:,2]]-V[qd[:,0]],V[qd[:,3]]-V[qd[:,1]]);ce=V[qd].mean(1)-(C if kind==0 else P.reshape(-1,3).mean(0))
        if (n*ce).sum()<0:qd=qd[:,::-1]
        if sg<0:qd=qd[:,::-1]
        M.append(dict(name=name,kind=kind,P=V*m,U=uv.reshape(-1,2),A=ao.ravel(),S=sy.ravel()*255,I=np.concatenate([qd[:,[0,1,2]],qd[:,[0,2,3]]]),Q=np.full(len(V),q if kind==0 else 20),T=np.broadcast_to(T if kind==0 else tt[:,None],X.shape[:2]).ravel(),d=(d if kind==0 else np.repeat(rd[:,None],4,1)).reshape(-1,3)*m))
    us=s if sg>0 else 1-s;add(P,np.stack(np.broadcast_arrays(.5+(us-.5)[None]*(.15+.85*ss(.04,.34,T)),.26+.74*T),-1),np.ones(P.shape[:2]),sy,0)
    ue=np.where((side>.5)==(sg>0),.985,.015);add(R,np.stack([np.stack([.5+(ue-.5)*(.15+.85*ss(.04,.34,tt)),.26+.74*tt],-1)]*4,1),np.stack([1-(1-v)*ss(.05,.30,tt) for v in(1.,.75,.5,.4)],1),np.repeat(ring(sy)[:,None],4,1),1)
# 아래층 끝은 바깥으로 휜다(끝 컬). 옆 가닥에 닿기 전에 멈춰야 갈라짐이 남는다
# (방위, 높이각): 앞/아래 가장자리, 뒤/위 가장자리, 끝. 결의 흐름은 원래 겉면 무늬를 따른다
LK=[('앞넷',((-1,50),(18,52),(35,43),(45,26),(51,8),(56.5,-6),(65,-17.5)),((-1,66),(22,68),(48,60),(67,44),(81,22),(89,3),(87,-9)),(83.5,-27),dict(flare=.010,q=160,off=-.006,nc=11)),
('앞셋',((-1,40),(14,41),(27,32),(34,16),(39.5,0),(43,-9.5),(49.5,-18)),((-1,56),(18,55),(36,45),(48.5,28),(57.5,8),(58.5,-4),(59.5,-12.5)),(69.5,-24),dict(flare=.014,q=170,off=-.002,zi=.0012)),
('앞둘',((-1,28),(10,29),(19,22),(24.5,8),(27.3,-4),(30,-11),(35.5,-17)),((-1,46),(14,44),(27,34),(35,18),(38.5,0),(39.8,-9.5)),(49.5,-21),dict(flare=.014,q=180,off=.002,zi=.0024)),
('앞하나',((-1,6.6),(5,6.8),(10,6.2),(12.3,2),(12.8,-3.5),(14.6,-9.5),(19.5,-15)),((-1,40),(9,36),(18,25),(24,9),(24.3,-1),(25.5,-9)),(33,-17.6),dict(flare=.014,q=190,off=.006,zi=.0036)),
('윗셋',((-1,54),(22,58),(42,52),(60,38),(72,23),(80,10)),((-1,86),(50,82),(80,69),(95,50),(102,31),(103,14)),(98,-4),dict(q=205,off=-.0005,zi=.0010,hb=1,dep=.005,bulge=.015,edge=.007,nr=28,nc=13)),
('윗둘',((-1,44),(17,48),(33,41),(45,29),(55,17),(66,8)),((-1,62),(22,64),(44,57),(60,43),(70,28),(78,15)),(88,4),dict(q=215,off=.004,flare=.030,zi=.0048)),
('윗하나',((-1,33),(10,35),(20,29),(29,18),(38,7),(50,-1)),((-1,50),(16,50),(31,43),(43,29),(52,15),(62,4)),(74,-6),dict(q=230,off=.010,flare=.026,zi=.0060))]
UP=[]      # 위층부터 짓는다(좌우 대칭이라 왼쪽 것 하나로 두 쪽을 본다)
for n,F,Bk,t,o in LK[::-1]:
    k=len(M)
    for sg in(1,-1):petal(n+('L' if sg>0 else 'R'),F,Bk,t,sg,1,**o)
    UP.append((M[k]['P'],M[k]['I']))
# 겉면은 가닥이 덮는 만큼 내리고, 이마 아래로 내려온 자락은 가닥이 대신한다
pI=[];pP=[];n=0
for m in M:
    if m['kind']==0:pI.append(m['I']+n);pP.append(m['P']);n+=len(m['P'])
gp=rmap(np.concatenate(pP),np.concatenate(pI));cm=~np.isnan(gp);din=distance_transform_edt(np.concatenate([cm]*3,1))[:,NA:2*NA]*1.5;a,e,r=sph(G['P']);dn=smp(din,a,e);pr=smp(HM,a,e)+smp(blur(fill(gp-HM),1.),a,e);top=G['K']<2
dou=smp(distance_transform_edt(np.concatenate([~cm]*3,1))[:,NA:2*NA]*1.5,a,e);w=ss(3.5,0,dou)*top;tg=np.minimum(r,pr-.006-(E_.get('gap',.018)-.006)*ss(1,8,dn))
bx=ss(62,70,np.abs(a))*ss(100,93,np.abs(a))*ss(20,14,e)*ss(-22,-14,e)*top;k0=rmap(G['P'],G['I'][kg==0]);b2=ss(58,64,np.abs(a))*ss(94,86,np.abs(a))*ss(-4,-12,e)*(G['K']==1)*(smp(distance_transform_edt(np.concatenate([np.isnan(k0)]*3,1))[:,NA:2*NA],a,e)<1.5);tg=tg*(1-b2)+np.minimum(tg,smp(fill(k0),a,e)-.004)*b2;w=np.maximum(w,b2);tg=tg*(1-bx)+np.minimum(tg,smp(HS,a,e)-.014)*bx;w=np.maximum(w,bx)      # 옛 삐침이 붙어 있던 볼록한 자리
P1=C+(G['P']-C)*((r*(1-w)+tg*w)/r)[:,None]
bk=np.isin(G['K'],range(36,56));w=np.where(bk,ss(0,3,dn),w);tg=np.where(bk,np.minimum(r,pr-.006-.006*ss(1,8,dn)),tg);P1=C+(G['P']-C)*((r*(1-w)+tg*w)/r)[:,None]
G['N']=un(G['N']+vn(P1,G['I'])-vn(G['P'],G['I']));G['P']=P1
cut=(np.abs(a)<E_.get('ca',66))&(e<np.where(np.abs(a)>8,E_.get('ce',9),-90))&(G['K']==1)&(P1[:,2]>.0);dr=(cut[G['I']].any(1)&sheet)|wing
in_=(dn>4.5)&(e>8);dr=dr|(in_[G['I']].all(1)&(sheet|back))      # 새 가닥에 깊이 덮인 옛 겉면은 뺀다
# 면 방향: 제 면 + 매끈한 부피
def hn(d):
    q=.03;t=un(np.cross(d,[0,1.,.013]));v=np.cross(d,t);f=lambda x:un(x)*smp(HS,*azel(un(x)))[:,None];n=un(np.cross(f(d+t*q)-f(d-t*q),f(d+v*q)-f(d-v*q)));return n*np.sign((n*d).sum(1))[:,None]
X=[]
for i,m in enumerate(M):
    N=vn(m['P'],m['I']);hh=hn(m['d']);soft=E_.get('soft',.55);rt=ss(.30,.06,m['T']);k=np.maximum(soft*ss(0,.7,(N*hh).sum(1)),rt)[:,None] if m['kind']==0 else np.maximum(.3,rt)[:,None];g=GV(m['d']);N=un(N*(1-k)+hh*k);N[:,0]-=np.sign(m['d'][:,0])*E_.get('gn',.38)*g*np.clip(np.abs(m['d'][:,0])/.012,0,1);m['N']=un(N);m['gv']=g;X.append(dict(P=m['P'],N=m['N'],U=m['U'],S=m['S'],K=np.full(len(m['P']),60+i),A=m['A'],Q=m['Q'],I=m['I'],T=m['T'],gv=g))
W=1024
from PIL import Image;import io
W=Image.open(io.BytesIO(base64.b64decode(H['garma']['tex'].split(',')[-1]))).size[0];TW,TH,X0,Y0,PD=560,212,488,10,10      # vol.py가 심어 둔 댄디 가닥 무늬 자리
for m in X:m['U']=np.stack([(X0+PD+.5+m['U'][:,0]*(TW-1))/W,1-(Y0+PD+.5+m['U'][:,1]*(TH-1))/W],1)
J=cat(sub(G,~dr),*[{k:m[k] for k in m if k not in('T','gv')} for m in X])
# 윗볼륨(v558): 정면에서 봉긋하게. 가운데일수록 더 올리고 이마 뿌리·옆·뒤통수로 갈수록 0
P0=J['P'].copy();x,y,z=P0.T;J['P'][:,1]+=E_.get('up',.034)*ss(1.20,1.45,y)*np.exp(-(x/.40)**2)*ss(-.44,-.10,z)*(1-.45*ss(.34,.50,z))
# 구레나룻(v558): 흔들리지 않고, 끝으로 갈수록 살에 붙게 얇아진다
hd=D['head'];c=np.array(hd['c']);HR=u(hd['r'],'<i2').reshape(hd['nv'],hd['nu'])/32768
def hgt(P):      # 두상 위 높이(char.js n1Head와 같은 셈)
    o=np.array([0,.80,.10]);v=P-o;l=np.linalg.norm(v,axis=1)+1e-9;w=(1-(v[:,2]*.893-v[:,1]*.45)/l)/2;q=o+v*(1-.065*w*np.minimum(1,l/.25))[:,None]-c;l=np.linalg.norm(q,axis=1)
    fu=(np.arctan2(q[:,0],q[:,2])/(2*np.pi)%1)*hd['nu'];fv=np.arccos((q[:,1]/l).clip(-1,1))/np.pi*(hd['nv']-1);i=np.floor(fu).astype(int);j=np.floor(fv).astype(int).clip(0,hd['nv']-2);f=fu-i;g=fv-j;i1=(i+1)%hd['nu'];i%=hd['nu']
    return (l-((HR[j,i]*(1-f)+HR[j,i1]*f)*(1-g)+(HR[j+1,i]*(1-f)+HR[j+1,i1]*f)*g))
a,e,r=sph(J['P']);sb=(J['K']<2)&(np.abs(a)>54)&(np.abs(a)<92)&(e<-10)&(J['P'][:,2]>.085);h0=hgt(J['P']);tp=ss(-14,-38,e);print('구레나룻 점',sb.sum(),'높이',h0[sb].min().round(4),np.median(h0[sb]).round(4),h0[sb].max().round(4))
h1=np.where(sb,h0*(1-.72*tp),h0);h1=np.where(sb&(h0>.0015),np.maximum(h1,.0015),h1);J['P']=C+(J['P']-C)*((r+h1-h0)/r)[:,None];J['S']=np.where(sb,0,J['S']);J['S']=J['S']*np.where((J['K']<2)&(e<4)&(np.abs(a)>54)&(np.abs(a)<92),ss(-10,4,e),1.)
J['N']=un(J['N']+vn(J['P'],J['I'])-vn(P0,J['I']))
import igl
AO=np.asarray(igl.ambient_occlusion(J['P'],J['I'].astype(np.int64),J['P']+un(J['N'])*.005,un(J['N']),300)).ravel();ed=np.concatenate([J['I'][:,[0,1]],J['I'][:,[1,2]],J['I'][:,[2,0]]])
for _ in range(2):
    y=np.zeros(len(AO));c=np.zeros(len(AO));np.add.at(y,ed[:,0],AO[ed[:,1]]);np.add.at(y,ed[:,1],AO[ed[:,0]]);np.add.at(c,ed[:,0],1);np.add.at(c,ed[:,1],1);AO=.6*AO+.4*y/np.maximum(c,1)
nw=J['K']>=60;kd=(J['K']-60)%2;a1=1-.40*np.clip((AO-.35)/.6,0,1);J['A']=J['A'].astype(float);J['A'][nw&(kd==0)]=(a1*255)[nw&(kd==0)];J['A'][nw&(kd==1)]=np.maximum(a1,.90)[nw&(kd==1)]*245
gq=GV(un(J['P']-C));J['A'][nw]*=(1-E_.get('ga',.20)*gq)[nw]
for k in 'ASQ':J[k]=np.round(J[k]).clip(0,255).astype('u1')
print('가르마 삼각형',len(G['I']),'→',len(J['I']),'점',len(J['P']));put(H['garma'],J)
s=json.dumps(D,separators=(',',':'),ensure_ascii=False);open(OUT,'w').write(s);print(OUT,len(s))
