"""긴 생머리: 보브컷의 부피·두피 바탕을 같이 쓰고, 뒷머리는 귀 뒤에서 허리 밑까지 곧게 내려오는 커튼. 모든 끝은 일자(뾰족하게 모으지 않는다)"""
import sys;sys.path.insert(0,'/home/claude/new/bob')
src=open('/home/claude/new/bob/bob.py').read();exec(src[:src.index("# ---- 뒷머리 한 덩어리")])
i=src.index("ed=np.array([[");j=src.index("BL=[-158");exec(src[i:j]);i=src.index("def elof");j=src.index("AH=[0]");exec(src[i:j])
C0=CR(0);GN=[]                                                          # GN: 꼭짓점마다 매끈한 바탕 면 방향
YE=.215                                                                  # 뒷머리 끝 높이(허리 아래)
_Xl=PC([.15,.22,.3,.4,.5,.6,.7,.8,.92,1.0],[.424,.424,.424,.426,.430,.437,.447,.456,.462,.458])
_Zl=PC([.15,.22,.3,.4,.5,.6,.7,.8,.92,1.0],[.396,.396,.398,.404,.417,.438,.463,.483,.492,.492])
def rho(az,y,n=2.15):
    a=np.radians(az);return ((np.abs(np.sin(a))/_Xl(y))**n+(np.abs(np.cos(a))/_Zl(y))**n)**(-1/n)
_ph=PC([.15,.40,.52,.64,.78,.90,1.0],[118,116,111,104,97.5,92,89])      # 앞 가장자리 방위: 귀 뒤 → 어깨 뒤로 물러난다(팔이 지나는 자리를 비운다)
LV=[('e',e) for e in(89.6,84,78,71,64,56,48,40,32,24,16,8)]+[('y',y) for y in(.955,.92,.88,.82,.755,.69,.625,.56,.49,.42,.35,.285,.24,YE+.014,YE+.005,YE)]
_lv=np.array([v if k=='e' else -(.99-v)*110 for k,v in LV]);_p0=np.array([max(float(A0(v)),88.) if k=='e' else float(_ph(v)) for k,v in LV])
_q=np.linspace(_lv.min(),_lv.max(),400);_f=g1(np.interp(_q,_lv[::-1],_p0[::-1]),20,mode='nearest');P0=lambda i:float(np.interp(_lv[i],_q,_f))      # 앞 가장자리 방위를 정수리~끝까지 한 곡선으로
def sheet(us,ye=YE):
    """us: 가로 자리 0(왼 앞 가장자리)~1(오른 앞 가장자리) → 점(줄×칸)"""
    G=[];E=[]
    for i_,(k,v) in enumerate(LV):
        a0=P0(i_)
        if k=='e':
            az=a0+us*(360-2*a0);d=dirv(np.where(az>180,az-360,az),np.full(len(us),v));G.append(HO+d*H(d)[:,None]);E.append(v)
        else:
            y=ye+(v-YE) if v<.3 else v;w=float(ss(1.04,.74,y));az=a0+us*(360-2*a0);z_=np.where(az>180,az-360,az);r=rho(az,y)
            if w<1:
                e=elof(z_,y);d=dirv(z_,e);p=HO+d*H(d)[:,None];r=r*w+np.hypot(p[:,0],p[:,2])*(1-w)
            a=np.radians(az);G.append(np.stack([r*np.sin(a),np.full(len(us),y),r*np.cos(a)],1));E.append(-10-(1-y)*60)
    return np.array(G),np.array(E)
_u=np.linspace(-.02,1.02,209);SG,SE=sheet(_u)
def nrmg(G):
    a=np.gradient(G,axis=0);b=np.gradient(G,axis=1);n=un(np.cross(a,b));o=G-HO;n*=np.sign((n*o).sum(-1))[...,None];return n
SN=nrmg(SG);_w=ss(80,50,SE)[:,None,None];SN=un(SN*_w+un(SG-HO)*(1-_w));_l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(SG[:,104],axis=0),axis=1))];_K=np.exp(-((_l[:,None]-_l[None])/.055)**2)*np.gradient(_l)[None];SN=un(np.einsum('ij,jkc->ikc',_K/_K.sum(1)[:,None],SN))      # 줄 간격이 달라도 음영에 띠가 안 생기게
SG=SG-SN*(.007*(ss(.045,-.01,_u)+ss(.955,1.01,_u)))[None,:,None]*ss(-20,20,SE)[:,None,None]      # 옆머리 밑으로 들어가는 자리
def at(us):      # 결이 같은 바탕에서 뽑아 이웃 가닥의 경계가 딱 맞는다
    f=np.interp(us,_u,np.arange(len(_u)));i=np.clip(f.astype(int),0,len(_u)-2);w=(f-i)[None,:,None];return SG[:,i]*(1-w)+SG[:,i+1]*w,un(SN[:,i]*(1-w)+SN[:,i+1]*w)
def rib(name,G,N,t,ek,off=0.,bulge=.016,edge=.012,wrap=.026,layer=1,rnd=.003,tuck=.011,sw=1.,z0=0.,hem=0.):
    """끝이 일자인 다발. G·N: 바탕 점·면 방향(줄×칸), t: 줄마다 뿌리→끝 0~1, ek: 줄마다 입체감(위쪽은 0 = 모두 같은 면)"""
    nr,nc=G.shape[:2];s=np.linspace(0,1,nc) if not hasattr(rib,'s') else rib.s
    c=1-np.abs(2*s-1)**2.4;w=np.linalg.norm(G[:,0]-G[:,-1],axis=1);wf=np.clip(w/.13,0,1)[:,None];ek=ek[:,None]
    e=np.abs(2*s-1)**6
    hf=1-hem*ss(.90,1,t)[:,None];P=G+N*(z0*(1-ek)+off*ek*hf+(bulge*c[None]*wf-edge*e[None]*wf)*ek*hf)[...,None]
    P=P-N*(tuck*ss(.93,1,t)[:,None]**2)[...,None]                       # 끝만 살짝 안으로
    dn=un(P[-1]-P[-3]);P[-1]-=dn*(rnd*e)[:,None]                          # 모서리만 아주 조금 둥글게
    U=np.stack(np.broadcast_arrays(s[None],t[:,None]),-1);sway=sw*ss(.30,1,t)[:,None]**1.4*np.ones((1,nc))
    M.grid(P,U,np.ones((nr,nc)),name,sway,layer);GN.append(N.reshape(-1,3))
    k0=max(0,int(np.argmax(ek[:,0]>.03))-1);P,N,t,ek,U,wf,sway=[a[k0:] for a in(P,N,t,ek,U,wf,sway)];nr=len(P);G_=P
    ring=np.concatenate([P[:,0],P[-1,1:],P[::-1,-1][1:]]);rn=np.concatenate([N[:,0],N[-1,1:],N[::-1,-1][1:]])
    # 뒷면까지 막은 도톰한 판: 겉 → 둥근 옆면 → 속면(어둡게)
    wr=wrap*np.maximum(ek,.12)*np.maximum(wf,.5);Q=P-N*wr[...,None];cx=Q[:,nc//2:nc//2+1];Q=cx+(Q-cx)*(1-.05*ek)[...,None];Q[-1]-=dn*(-.004)
    rk=np.concatenate([Q[:,0],Q[-1,1:],Q[::-1,-1][1:]]);wv=np.concatenate([wr[:,0],np.full(nc-1,wr[-1,0]),wr[::-1,0][1:]])[:,None]
    o_=ring-np.concatenate([P[:,1],P[-2,1:-1],P[-2:-1,-2],P[::-1,-2][1:]]);o_-=rn*(o_*rn).sum(1)[:,None];o_=un(o_);tt=np.concatenate([t,np.ones(nc-1),t[::-1][1:]])
    bt=np.zeros(len(ring));bt[nr-1:nr+nc-1]=1;ow=(wv*(.10+.16*bt[:,None]));S=np.stack([ring,ring-rn*wv*.30+o_*ow,ring*.35+rk*.65+o_*ow,rk],1);us=np.concatenate([np.full(nr,.04),s[1:-1],np.full(nr,.96)]);uv=np.stack([np.repeat(us[:,None],4,1),np.repeat(tt[:,None],4,1)],-1)
    ao=np.stack([np.ones(len(tt)),np.full(len(tt),.9),np.full(len(tt),.8),np.full(len(tt),.74)],1);sr=np.concatenate([sway[:,0],sway[-1,1:],sway[::-1,-1][1:]])
    M.grid(S,uv,ao,name+'_턱',np.stack([sr]*4,1),layer);GN.append(np.repeat(rn[:,None],4,1).reshape(-1,3))
    kc=np.unique(np.r_[0,2,nc//2,nc-3,nc-1]);M.grid(Q[:,kc],U[:,kc]*[.0,1]+[.5,0],np.full((nr,len(kc)),.74),name+'속',sway[:,kc],layer);GN.append(N[:,kc].reshape(-1,3));return P
arc=lambda G:(lambda l:l/l[-1])(np.r_[0,np.cumsum(np.linalg.norm(np.diff(G[:,G.shape[1]//2],axis=0),axis=1))])
cosp=lambda n:.5*np.linspace(0,1,n)+.5*(1-np.cos(np.linspace(0,np.pi,n)))/2
n0=M.n;GN.append(np.full((n0,3),np.nan))
# ---- 속 한 장(골 사이가 비치지 않게)
u=np.linspace(.012,.988,33);G,N=at(u);t=arc(G);ek=ss(50,4,SE);P=G-N*(.004+.018*ek)[:,None,None];P[-2:]+=[0,.012,0]
M.grid(P,np.stack(np.broadcast_arrays(np.full((1,len(u)),.5),t[:,None]*.84),-1),np.ones(P.shape[:2]),'뒷머리',ss(.30,1,t)[:,None]**1.4*np.ones((1,len(u))),1);GN.append(N.reshape(-1,3))
# ---- 겉 가닥 일곱: 넓은 가닥이 맞닿아 얕은 골만 남는다
B=[0,.125,.255,.415,.625,.735,.895,1.]
for n_,a,b,o,nc in zip(('뒤1L','뒤2L','뒤3L','뒤0','뒤3R','뒤2R','뒤1R'),B[:-1],B[1:],(.001,.004,.0,.004,.001,.003,.0),(8,9,9,12,8,10,8)):
    rib.s=cosp(nc);G,N=at(a+(b-a)*rib.s);rib(n_,G,N,arc(G),ss(46,2,SE),off=o,hem=.65)
# ---- 방향 곡선 두 개로 만드는 다발(앞머리·옆머리). ext: 끝에서 아래로 더 늘일 길이
def strip(HH,L,Rr,nr,s,ext=0.,ne=0,inw=0.):
    a=curve(L,nr);b=curve(Rr,nr);d=un(a[:,None]*(1-s)[None,:,None]+b[:,None]*s[None,:,None]);G=HO+d*HH(d)[...,None]
    e=1e-3
    q=.03;a_=un(np.cross(d,[0,1.,.013]));b_=np.cross(d,a_);f=lambda x:un(x)*HH(un(x))[...,None];N=un(np.cross(f(d+a_*q)-f(d-a_*q),f(d+b_*q)-f(d-b_*q)));N*=np.sign((N*d).sum(-1))[...,None];E=azel(d)[1].mean(1)
    if ext:
        T=un(G[-1]-G[-2]);dn=np.array([0,-1.,0]);h=ext/ne;p=G[-1];n=N[-1];g=[];m=[]
        for k in range(ne):
            v=un(T*(1-ss(0,.8,(k+.5)/ne))+(dn+np.array([-np.sign(p[:,0].mean())*inw,0,0]))*ss(0,.8,(k+.5)/ne));p=p+v*(h/np.maximum(-v[:,1:2],.3));n=un(n-v*(n*v).sum(1)[:,None]);g.append(p);m.append(n)
        p=g[-1];p[:,1]=p[:,1].mean();G=np.concatenate([G,g]);N=np.concatenate([N,m]);E=np.r_[E,np.full(ne,E[-1])]
    return G,N,E
HA[0]=H2;PB=CR(0)
def mid(u,v):return [un(np.array([0,yS(v),.41-(u-65)*.001478])-HO)]
X=lambda x:[(350+(x-350)*.42,115),(350+(x-350)*.68,165),(x,235)]
# ---- 앞머리: 넓은 다발, 끝은 평평. 사이에 이마가 살짝 비친다
def bang(name,xl,el,xr,er,off,nc=8,L=None,Rr=None):
    rib.s=cosp(nc);G,N,E=strip(H2,PB+(L or F_(*X(xl),*el)),PB+(Rr or F_(*X(xr),*er)),22,rib.s);return rib(name,G,N,np.linspace(0,1,22),ss(52,28,E),off=off,bulge=.018,edge=.010,wrap=.022,layer=2,rnd=.006,tuck=.012,z0=.0006)
so=[(256,100),(264,200),(262,300),(256,360),(248,428)]
bang('앞1라',0,0,150,[(118,320),(113,416)],-.005,L=mx(S_(*so)))
bang('앞7라',558,[(588,320),(592,414)],0,0,-.005,Rr=S_(*so))
bang('앞1나',150,[(118,320),(121,405)],222,[(196,310),(213,396)],-.003,9)
bang('앞1다',221,[(196,310),(216,380)],272,[(258,305),(259,370)],.000,7)
bang('앞4',271,[(258,305),(271,380)],372,[(376,305),(373,383)],.002,11)
bang('앞5',371,[(376,305),(376,379)],424,[(428,305),(417,373)],-.002,7)
bang('앞7다',423,[(428,305),(430,381)],512,[(520,312),(512,397)],.002,10)
bang('앞7나',511,[(520,312),(516,401)],560,[(590,320),(586,410)],-.003,8)
# ---- 옆머리: 앞머리 옆을 덮고 볼을 따라 어깨까지 곧게, 끝은 일자
PF=mid(306,57)
for sg,q in((1,'L'),(-1,'R')):
    m=(lambda L:L) if sg>0 else mx
    for n_,L,Rr,off,nc in(('옆뒤',C0+S_((284,110),(306,210),(310,330),(300,440),(286,540)),C0+S_((372,110),(390,210),(394,330),(386,385),(364,440),(338,540)),-.004,8),('옆겉',PF+S_((212,110),(200,200),(194,310),(198,430),(210,540)),C0+S_((300,110),(326,210),(332,330),(322,440),(300,540)),.005,11)):
        rib.s=cosp(nc);G,N,E=strip(H2,m(L),m(Rr),25,rib.s,ext=.155,ne=6,inw=.42);t=arc(G)
        rib(n_+q,G,N,t,ss(60,25,E),off=off,bulge=.032,edge=.016,wrap=.034,layer=3,rnd=.012,tuck=.016,sw=.8,z0=.0012)
import os
z=finish(M,H,H2=H2,crown=(CR(0)[0],.50,.16),gn=np.concatenate(GN));np.savez('/tmp/long0.npz',**z)
import opt;z=opt.cull(z,keep=('뒷머리',.55));np.savez('/tmp/long.npz',**z);print('점',len(z['V']),'사각형',len(z['Q']),np.isnan(z['V']).sum(),z['V'].min(0),z['V'].max(0))
