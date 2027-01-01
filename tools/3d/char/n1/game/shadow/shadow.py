"""쉐도우펌(shadow) — python3 shadow.py [n1game.json] [나갈 파일]. 가르마 없이 눈썹까지 내린 앞머리, 가마에서 나와 S로 휘고 끝이 꼬이는 굵은 컬 다발 세 층, 귀 위는 짧게 붙는 옆머리.
 속머리(구렛나루·목덜미)와 부피는 댄디컷 것. 겉 다발은 모두 lockS() 하나로 짓는다. 좌표는 '게임에 나온 뒤' 자리(seethru/warp.py), 저장할 때 거꾸로 푼다."""
import sys,os,json,base64
D0=os.path.dirname(os.path.abspath(__file__));SRC=sys.argv[1] if len(sys.argv)>1 else D0+'/../../../n1game.json';OUT=sys.argv[2] if len(sys.argv)>2 else SRC;os.environ['HSRC']=SRC
sys.path[:0]=[D0,D0+'/..',D0+'/../seethru']
from petal import *
import warp,opt,igl
from scipy.ndimage import gaussian_filter as G2,map_coordinates as mc,distance_transform_edt as edt,maximum_filter as MX,minimum_filter as MN
J=json.load(open(SRC));u_=lambda s,t:np.frombuffer(base64.b64decode(s),t);dn=next(h for h in J['hairs'] if h['id']=='dandy')
Pd=warp.fwd(u_(dn['p'],'<i2').reshape(-1,3)/16384);Id=u_(dn['i'],'<u2').reshape(-1,3).astype(int);Kd=u_(dn['k'],'u1')
A_,E_=np.meshgrid(np.linspace(-180,180,361),np.linspace(-85,90,351));DD=dirv(A_,E_);RS=R(DD.reshape(-1,3)).reshape(A_.shape)
class Hl:
    def __init__(s,T):s.T=T
    def __call__(s,d):a,e=azel(d);return mc(s.T,[((e+85)*2).ravel(),(a+180).ravel()],order=1,mode='nearest').reshape(a.shape)
def rmap(P,I):      # 방향마다 가장 바깥 높이
    w=np.array([(i,j,8-i-j) for i in range(9) for j in range(9-i)])/8.;q=np.einsum('sk,tkc->tsc',w,P[I]).reshape(-1,3)-HO;l=np.linalg.norm(q,axis=1);a,e=azel(q/l[:,None]);m=np.zeros(A_.shape);np.maximum.at(m,(np.round((e+85)*2).astype(int).clip(0,350),np.round(a+180).astype(int)),l);m[:,0]=m[:,-1]=np.maximum(m[:,0],m[:,-1]);return m
def fill(m):b=m<.1;return m[tuple(edt(np.hstack([b,b,b]),return_distances=False,return_indices=True)[:,:,361:722]%np.array([10**6,361])[:,None,None])]
# ---- 부피: 댄디컷 겉면을 매끈하게 편 것 + 윗머리 볼륨. 머리끼리 볼륨 차이가 없어야 한다
H0=fill(rmap(Pd,Id[Kd[Id[:,0]]>1]));H0=G2(H0,(12,8),mode=('nearest','wrap'));H0=(H0+H0[:,::-1])/2;H0[-10:]=H0[-10:].mean(1)[:,None]
aa=np.abs(A_)
VOL=.016*ss(0,16,E_)*ss(150,90,aa)+.010*ss(4,24,E_)*ss(90,150,aa)      # 뿌리부터 띄운다(롯드를 눕혀 만 자리). 귀 둘레는 그대로 붙인다
_h=G2(H0+VOL,(5,5),mode=('nearest','wrap'));_rh=G2(_h[np.newaxis,int((16+85)*2)],(0,6),mode='wrap');_e=np.radians(np.clip(E_,0,90));_n=2.18;_el=((np.cos(_e)/(_rh*1.0))**_n+(np.sin(_e)/.395)**_n)**(-1/_n);_w=ss(8,34,E_)*.88;_h=_h*(1-_w)+_el*_w      # 윗머리 겉선은 둥근 타원(댄디컷 부피는 어깨가 네모나다)
H=Hl(np.maximum(G2(_h,(4,4),mode=('nearest','wrap')),RS+.02))
HT=np.zeros(A_.shape)      # 지금까지 놓인 가닥의 높이 지도: 새 가닥은 언제나 그 위에 얹는다(서로 뚫지 않는다)
# 속머리: 댄디컷 밑머리 그대로(겉 다발에 비치지 않게 조금 낮춘다)
sel=Kd[Id[:,0]]<2;gi=np.unique(Id[sel]);mp=np.full(len(Pd),-1);mp[gi]=np.arange(len(gi));vb=Pd[gi]-HO;lb=np.linalg.norm(vb,axis=1);db=vb/lb[:,None];eb=azel(db)[1];ab=np.abs(azel(db)[0]);cap=H(db)-.034;lb=np.where((eb>12)|((ab<70)&(eb>-4)),np.minimum(lb,np.maximum(cap,R(db)+.006)),lb);Vb=HO+db*lb[:,None];Ib=mp[Id[sel]]
_,wv=np.unique(np.round(Vb*2e4).astype(np.int64),axis=0,return_inverse=True);wv=wv.ravel();nb=np.zeros((wv.max()+1,3));fb=np.cross(Vb[Ib[:,1]]-Vb[Ib[:,0]],Vb[Ib[:,2]]-Vb[Ib[:,0]]);[np.add.at(nb,wv[Ib[:,j]],fb) for j in range(3)]
Nd=un(u_(dn['n'],'i1').reshape(-1,3)/127.)[gi];nb=un(nb)[wv];nb*=np.sign((nb*Nd).sum(1)+1e-9)[:,None]
HT[:]=rmap(Vb,Ib)
M=Mesh();W=dirv(np.array(180.),np.array(74.));_tx=np.array([1.,0,0]);_ty=un(np.cross(W,_tx));_ty=_ty*np.sign(_ty[2])      # 가마: 정수리 조금 뒤. _ty가 앞
one=lambda *s:np.ones(s);rg=np.random.default_rng(7)
def lockS(nm,tip,w,S=5.,ph=0.,hook=0.,t0=0.,tier=1,em=(0,0),dz=0.,lift=.012,tuck=.0,sp=10.,nr=40,nc=11,gv=(),th=.022,f=1.15,bow=0.,sw=1.,tw=.35,pk=.62,gap=.0055,tp=1.6):
    """가마→끝(tip: 방위,높이각). w 가장 넓은 폭(도), S 물결 폭(도), ph 물결 시작, hook 끝이 옆으로 꼬이는 양(도, +는 방위가 커지는 쪽), t0 뿌리가 시작하는 자리(0=가마), em=(가려진 자리 끝, 다 드러나는 자리), lift 휘는 자리마다 들리는 높이, tuck 끝이 안으로 말리는 깊이(-면 밖으로 뻗침)"""
    q=dirv(np.array(float(tip[0])),np.array(float(tip[1])));an=np.arccos(W@q);g=un(q-W*(W@q));t=np.linspace(0,1,nr);t=t0+(1-t0)*np.where(t>.55,.55+.45*np.clip(np.sin((t-.55)/.45*np.pi/2),0,1)**.85,t);l=(t-t0)/(1-t0)
    c=W*np.cos(an*t)[:,None]+g*np.sin(an*t)[:,None];b=un(np.cross(c,un(np.gradient(c,axis=0))));b=-b      # b: 왼쪽(방위가 커지는 쪽)
    if (b[-1]@(dirv(np.array(tip[0]+5.),np.array(float(tip[1])))-q))<0:b=-b
    k=np.radians(S*np.sin(2*np.pi*(f*t+ph))*ss(.08,.55,t)+hook*ss(pk,1,l)**1.35+bow*np.sin(np.pi*l))*1.;c=un(c+b*np.tan(k)[:,None])
    for _ in range(2):c=un(np.concatenate([c[:1],g1(c,1.,axis=0,mode='nearest')[1:-1],c[-1:]]))
    tg=un(np.gradient(c,axis=0));n=c;b2=un(np.cross(tg,n));b2=b2*np.sign((b2*b).sum(1))[:,None]
    fan=np.radians(sp)*np.sin(an*t)*.5;wd=np.radians(w)*.5*(ss(-.25,.40,l) if tier!=2 else ss(-.03,.45,l))*np.clip(1-np.clip((l-.48)/.52,0,1)**tp,.004,1);wd=np.maximum(wd,np.minimum(fan,np.radians(w)*.5)*(1-ss(.35,.62,l)) if tier==1 else 0)      # 위는 이웃과 맞닿는 부채꼴, 아래는 잎
    x=np.linspace(-1,1,nc-2);x=np.r_[-1,-.965,x[1:-1]*1.0,.965,1]
    if gv:x=np.sort(np.r_[[q for q in x if min(abs(q-g_) for g_ in gv)>.07],[g_-.03 for g_ in gv],[g_+.03 for g_ in gv]]);nc=len(x)      # 턱마다 줄 둘
    d=un(c[:,None]+b2[:,None]*(x[None]*np.tan(wd)[:,None])[...,None]);T=l[:,None];wn=np.clip(wd/np.radians(7.),.05,1)[:,None]
    cv=-np.gradient(np.gradient(k,t),t);cv=cv/(np.abs(cv).max()+1e-9)      # 물결이 도는 쪽
    cov=1-ss(em[0],em[1],t)[:,None] if em[1]>em[0] else 0*T
    base=H(d)-(.014+.006*(tier>2))*cov-.003*(tier>2)+dz*ss(.1,.5,T)
    wav=lift*(.5-.5*np.cos(2*np.pi*(f*t+ph)*1.0))[:,None]*ss(.25,.6,T)*(1-cov)      # 컬이 도는 자리는 들리고 다시 내려앉는다
    c_=1-np.abs(x)[None]**2.6;r=base+wav+.012*wn*(c_-.6)*(ss(.22,.50,T) if tier==1 else ss(.05,.4,T))+tw*.020*wn*x[None]*cv[:,None]*ss(.2,.5,T)-tuck*ss(.62,1,T)**1.6
    e=np.r_[-1,sorted(gv),1]
    if gv:
        o=np.zeros(nc)
        for a_,b_ in zip(e[:-1],e[1:]):m=(x>=a_-1e-9)&(x<=b_+1e-9);o[m]=((x[m]-a_)/(b_-a_)-.5)*(1 if hook>0 else -1)
        r=r+.0068*o[None]*wn*ss(.15,.45,T)*ss(1,.9,T)
    lo=mc(np.where(HT>0,HT,0),[((azel(d)[1]+85)*2).ravel(),(azel(d)[0]+180).ravel()],order=0,mode='nearest').reshape(r.shape);mk=ss(.2,.8,g1((lo>0).astype(float),1.2,axis=0,mode='nearest'));ng=np.maximum(lo+gap-r,0)*(lo>0);ng=MX(ng,(3,5));ng=g1(g1(ng,2.2,axis=0,mode='nearest'),1.6,axis=1,mode='nearest');ng=np.minimum(ng,.045)*(ss(.10,.38,T) if tier==1 else ss(.02,.30,T) if tier==2 else ss(-.02,.10,T));r=r+ng
    if tier==2:r=r-.016*ss(.24,0,T)      # 덧컬 뿌리는 윗머리 속에서 나온다
    sn=np.zeros(nc);sn[[0,-1]]=1;up_=ss(.16,.34,T) if tier==1 else ss(0,.1,T);snap=sn[None]*up_*mk;lg=np.where(lo>0,lo-.004,r-.010);lg=g1(MN(lg,(5,1)),1.6,axis=0,mode='nearest');r=r*(1-snap)+np.minimum(r,lg)*snap      # 가장자리는 아래 면에 내려앉는다(떠 있으면 틈이 검게 보인다)
    r[:,1:-1]=np.maximum(r,np.where(lo>0,lo+.0012,0)*ss(.25,.45,T) if tier<3 else np.where(lo>0,lo+.0012,0))[:,1:-1]
    r=np.maximum(r,R(d)+.010);tk=th*(.30+.70*ss(.05,.4,T))*(1-.62*ss(.62,1,T))*np.clip(wn*1.5,.12,1);ri=np.maximum(r-tk*np.sqrt(np.clip(1-np.abs(x)[None]**2.6,0,1))*.9-tk*.1,R(d)+.005);ri[:,[0,-1]]=r[:,[0,-1]]
    s=(x+1)/2;up=.12+.88*(ss(.20,.50,l) if tier==1 else ss(.02,.35,l))[:,None];uv=np.stack([.5+(s-.5)[None]*up*.96,np.broadcast_to(.10+.88*T,r.shape)],-1);sy=sw*ss(.35,1,T)**1.5*one(1,nc)*.8
    P_=(HO+d*r[...,None]).reshape(-1,3);I_=np.arange(nr*nc).reshape(nr,nc);q_=np.stack([I_[:-1,:-1],I_[1:,:-1],I_[1:,1:],I_[:-1,1:]],-1).reshape(-1,4);HT[:]=np.maximum(HT,rmap(P_,np.r_[q_[:,[0,1,2]],q_[:,[0,2,3]]]))
    M.grid(HO+d*r[...,None],uv,one(*r.shape),nm,sy,tier);i0=int(np.searchsorted(l,.22)) if tier==1 else 0;M.grid((HO+d*ri[...,None])[i0:],np.stack([.5+(s-.5)[None]*.7*one(nr,1),uv[...,1]],-1)[i0:],np.full(r.shape,.8)[i0:],nm+'_턱',sy[i0:],tier)
exec(open(D0+'/locks.py').read())
# ---- 마무리
V=np.concatenate(M.V);Q=np.concatenate(M.Q);K=np.concatenate(M.K);UV=np.concatenate(M.UV);SW=np.concatenate(M.SW);nm=np.array(M.names);tk=np.array(['_턱' in n for n in nm])[K]
for k in range(len(nm)):
    I=np.nonzero(K[Q[:,0]]==k)[0];q=Q[I];n=np.cross(V[q[:,2]]-V[q[:,0]],V[q[:,3]]-V[q[:,1]]);o=(V[q].mean(1)-HO)*(-1 if '_턱' in nm[k] else 1)
    if (un(n)*un(o)).sum()<0:Q[I]=q[:,::-1]
fn=np.cross(V[Q[:,2]]-V[Q[:,0]],V[Q[:,3]]-V[Q[:,1]]);N=np.zeros_like(V);[np.add.at(N,Q[:,j],fn) for j in range(4)];N=un(N)
d=un(V-HO);e=.03;a=un(np.cross(d,[0,1.,.013]));b=np.cross(d,a);f=lambda x:un(x)*H(un(x))[:,None];hn=un(np.cross(f(d+a*e)-f(d-a*e),f(d+b*e)-f(d-b*e)));hn*=np.sign((hn*d).sum(1))[:,None]
aw=np.arccos(np.clip(d@W,-1,1));tv=(UV[:,1]-.10)/.88;k=np.where(tk,0,SOFT*ss(0,.6,(N*hn).sum(1)));k=np.where(tk,0,np.maximum(k,ss(.55,.24,aw)))[:,None];N1=un(hn*k+N*(1-k));y=N1[:,1];N1=un(np.stack([N1[:,0],np.where(y<-.05,-.05+(y+.05)*.5,y),N1[:,2]],1))
T_=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]);Hh,hq,_=hd.head(12);Va=np.concatenate([V,Vb,Hh]);Fa=np.concatenate([T_,Ib+len(V),hq[:,[0,1,2]]+len(V)+len(Vb),hq[:,[0,2,3]]+len(V)+len(Vb)])
AO=np.asarray(igl.ambient_occlusion(Va,Fa.astype(np.int64),np.r_[V+N*.005,Vb+nb*.005],np.r_[N,nb],300)).ravel();Ab=AO[len(V):];AO=AO[:len(V)];E=np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)])
for _ in range(2):
    s_=np.zeros(len(V));c_=np.zeros(len(V));np.add.at(s_,E[:,0],AO[E[:,1]]);np.add.at(s_,E[:,1],AO[E[:,0]]);np.add.at(c_,E[:,0],1);np.add.at(c_,E[:,1],1);AO=.6*AO+.4*s_/np.maximum(c_,1)
AO=np.minimum(AO,.74);wC=ss(.50,.24,aw);AO=AO*(1-wC)+.33*wC;UV=np.stack([UV[:,0]*(1-wC)+.5*wC,UV[:,1]*(1-wC)+.3*wC],1)
z=opt.cull(dict(V=V,Q=Q,N=N1,UV=UV,AO=AO,SW=SW,K=K,names=nm),extra=(Vb,Ib),must=(aw[Q].max(1)<.35)&~tk[Q[:,0]]);tk=np.array(['_턱' in n for n in nm])[z['K']]
o=1-.46*np.clip((z['AO']-.30)/.6,0,1);o=np.where(tk,o*.74,o);ob=(1-.46*np.clip((Ab-.30)/.6,0,1))*.92
v_=un(z['V']-HO);z['SW']=ss(42,-18,azel(v_)[1])**1.3*(1-.72*ss(58,82,np.abs(azel(v_)[0])))*.9      # 흔들림은 높이 하나로(겹친 가닥끼리 세기가 다르면 흔들릴 때 서로 뚫는다)
n0=len(z['V']);P=np.r_[z['V'],Vb];N_=np.r_[z['N'],nb];I=np.r_[z['F'],Ib+n0];U=np.r_[z['UV'],np.tile([.5,.80],(len(Vb),1))];S=np.r_[z['SW'],np.zeros(len(Vb))];KK=np.r_[z['K']+2,np.zeros(len(Vb),int)];o=np.r_[o,ob]
Pi=warp.inv(P);print('되돌림 오차',np.abs(warp.fwd(Pi)-P).max(),'자리',P.min(0).round(3),P.max(0).round(3),'삼각형',len(I),'점',len(P),'가닥',len(nm)//2)
b_=lambda v:base64.b64encode(np.ascontiguousarray(v).tobytes()).decode();h=dict(next(h for h in J['hairs'] if h['id']=='seethru'))
h.update(id='shadow',name='쉐도우펌',lg=0,ec=1,f=1,inn='',bb=1,p=b_(np.round(Pi*16384).astype('<i2')),n=b_(np.round(N_*127).astype('i1')),i=b_(I.astype('<u2')),uv=b_(np.round(np.clip(U,0,1)*65535).astype('<u2')),sw=b_(np.uint8(np.clip(S,0,1)*255)),k=b_(KK.astype('u1')),ao=b_(np.uint8(np.clip(o,0,1)*250)),lk=[]);h.pop('lg')
J['hairs']=[x for x in J['hairs'] if x['id']!='shadow']+[h];json.dump(J,open(OUT,'w'),separators=(',',':'),ensure_ascii=False)
if os.environ.get('HOUT'):json.dump(h,open(os.environ['HOUT'],'w'))
