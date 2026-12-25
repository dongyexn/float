"""긴 생머리(3판: 사용자 시안 — 넓은 일자 앞머리에 V자 틈, 어깨로 뾰족하게 모이는 옆머리, 좁아지지 않고 떨어지는 뒷머리): 보브컷의 부피·두피 바탕을 같이 쓰고, 뒷머리는 귀 뒤에서 허리 밑까지 곧게 내려오는 커튼. 모든 끝은 일자(뾰족하게 모으지 않는다)"""
import sys;sys.path.insert(0,'/home/claude/new/bob')
src=open('/home/claude/new/bob/bob.py').read();exec(src[:src.index("# ---- 뒷머리 한 덩어리")])
i=src.index("ed=np.array([[");j=src.index("BL=[-158");exec(src[i:j]);i=src.index("def elof");j=src.index("AH=[0]");exec(src[i:j])
C0=CR(0);GN=[]                                                          # GN: 꼭짓점마다 매끈한 바탕 면 방향
YE=.246                                                                  # 뒷머리 끝 높이(허리 아래)
# 뒤 시안: 귀 밑에서 한 번 좁아진 뒤(머리 폭의 .86) 곧게 떨어진다
_Xl=PC([.10,.24,.30,.35,.40,.45,.50,.55,.60,.65,.70,.77,.83,.88,.93,1.0],[.39,.400,.436,.450,.455,.452,.445,.434,.424,.420,.425,.428,.430,.440,.452,.457])
_Zl=PC([.10,.24,.30,.40,.50,.60,.66,.72,.80,.88,.94,1.0],[.40,.415,.435,.447,.443,.435,.433,.440,.455,.470,.482,.488])      # 옆 시안: 뒤통수에서 거의 곧게 떨어지고 끝만 살짝 안으로
def rho(az,y,n=2.15):
    a=np.radians(az);return ((np.abs(np.sin(a))/_Xl(y))**n+(np.abs(np.cos(a))/_Zl(y))**n)**(-1/n)
_ph=PC([.10,.25,.32,.40,.55,.62,.68,.75,.83,.90,.95,1.0],[99,99.5,100.5,101,98.5,96,93.5,91.8,90.2,88.2,86,82.5])      # 옆 시안: 귀 바로 뒤에서 시작해 뒤로 물러나며 떨어지다 끝에서 몸 쪽으로 돌아온다
LV=[('e',e) for e in(89.6,84,78,71,64,56,48,40,33,27,21,14.5,8)]+[('y',y) for y in(.985,.95,.92,.88,.82,.755,.69,.625,.56,.50,.44,.40,.365,.340,.319,.300,.282,.264,YE)]
_lv=np.array([v if k=='e' else -(.99-v)*110 for k,v in LV]);_p0=np.array([77. if k=='e' else float(_ph(v))-5.*float(ss(.93,1.02,v)) for k,v in LV])
_q=np.linspace(_lv.min(),_lv.max(),400);_f=g1(np.interp(_q,_lv[::-1],_p0[::-1]),20,mode='nearest');P0=lambda i:float(np.interp(_lv[i],_q,_f))      # 앞 가장자리 방위를 정수리~끝까지 한 곡선으로
def sheet(us,ye=YE):
    """us: 가로 자리 0(왼 앞 가장자리)~1(오른 앞 가장자리) → 점(줄×칸)"""
    G=[];E=[]
    for i_,(k,v) in enumerate(LV):
        a0=P0(i_)
        if k=='e':
            az=a0+us*(360-2*a0);d=dirv(np.where(az>180,az-360,az),np.full(len(us),v));G.append(HO+d*H(d)[:,None]);E.append(v)
        else:
            y=v;w=float(ss(1.02,.86,y));az=a0+us*(360-2*a0);z_=np.where(az>180,az-360,az);r=rho(az,y)
            if w<1:
                e=elof(z_,y);d=dirv(z_,e);p=HO+d*H(d)[:,None];r=r*w+np.hypot(p[:,0],p[:,2])*(1-w)
            a=np.radians(az);G.append(np.stack([r*np.sin(a),np.full(len(us),y),r*np.cos(a)],1));E.append(float(np.degrees(np.arctan2(y-.958,.46))))
    return np.array(G),np.array(E)
_u=np.linspace(-.02,1.02,209);SG,SE=sheet(_u)
_l0=np.r_[0,np.cumsum(np.linalg.norm(np.diff(SG[:,104],axis=0),axis=1))];_k0=np.exp(-((_l0[:,None]-_l0[None])/.075)**2)*np.gradient(_l0)[None];_k0/=_k0.sum(1)[:,None]      # 뒤통수에서 아래로 넘어가는 자리를 둥글게(가로 음영 띠 방지). 높이는 그대로, 가로 반지름만 고른다
_h0=SG[...,[0,2]];_wk=ss(1.30,1.05,SG[...,1])[...,None]*ss(.30,.40,SG[...,1])[...,None];SG[...,[0,2]]=_h0*(1-_wk)+np.einsum('ij,jkc->ikc',_k0,_h0)*_wk
def nrmg(G):
    a=np.gradient(G,axis=0);b=np.gradient(G,axis=1);n=un(np.cross(a,b));o=G-HO;n*=np.sign((n*o).sum(-1))[...,None];return n
SN=nrmg(SG);_w=ss(80,50,SE)[:,None,None];SN=un(SN*_w+un(SG-HO)*(1-_w));_l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(SG[:,104],axis=0),axis=1))];_K=np.exp(-((_l[:,None]-_l[None])/.105)**2)*np.gradient(_l)[None];SN=un(np.einsum('ij,jkc->ikc',_K/_K.sum(1)[:,None],SN))      # 줄 간격이 달라도 음영에 띠가 안 생기게
SG=SG-SN*(.007*(ss(.045,-.01,_u)+ss(.955,1.01,_u)))[None,:,None]*ss(-20,20,SE)[:,None,None]      # 옆머리 밑으로 들어가는 자리
def at(us):      # 결이 같은 바탕에서 뽑아 이웃 가닥의 경계가 딱 맞는다
    f=np.interp(us,_u,np.arange(len(_u)));i=np.clip(f.astype(int),0,len(_u)-2);w=(f-i)[None,:,None];return SG[:,i]*(1-w)+SG[:,i+1]*w,un(SN[:,i]*(1-w)+SN[:,i+1]*w)
LC=.19
_RWy=[.80,.85,.882,.91,.939,.968,.996,1.024,1.053,1.082,1.11,1.139,1.167,1.196,1.224,1.252,1.281,1.31,1.338,1.367,1.395,1.42]      # 정면 바깥선: 시안/게임 폭 비율(cont.py)
_RWv=[1.,1.005,1.009,1.007,1.005,1.006,1.009,1.011,1.013,1.013,1.0135,1.0135,1.014,1.0145,1.015,1.0165,1.0185,1.020,1.016,1.007,1.,1.]
rw_=lambda y:np.interp(y,_RWy,_RWv)
YD=lambda y:y-.032*np.clip((y-1.12)/.332,0,None)**1.5                      # 정수리를 시안 높이로 낮춘다(1.452→1.420)
_fy=np.array([.86,.90,.935,.958,.981,1.004,1.026,1.049,1.072,1.095,1.118,1.140,1.163,1.186,1.209,1.232,1.254,1.277,1.300,1.323,1.346,1.368,1.391,1.42])
_fz=PC(np.interp(_fy,YD(np.linspace(.8,1.452,400)),np.linspace(.8,1.452,400)),[.392,.400,.415,.432,.448,.459,.465,.468,.469,.468,.464,.457,.451,.442,.432,.421,.408,.393,.374,.350,.322,.285,.232,.03])
def gl(N,P,name):      # 목 아래 면은 곧게 서서 빛을 못 받는다: 음영용 면 방향만 살짝 위로 눕혀 시안의 둘째 광을 만든다
    return un(N+np.array([0,1.,0])*(.34*np.exp(-((P[...,1:2]-.56)/.13)**2))) if name.startswith('뒤') else N
def outer(d):
    """머리 가운데에서 d 쪽으로 쏘아 이미 놓인 다발의 가장 바깥 면까지 거리(없으면 0)"""
    from embreex.mesh_construction import TriangleMesh
    from embreex import rtcore_scene as rs
    V=np.concatenate(M.V);Q=np.concatenate(M.Q);T=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]);sc=rs.EmbreeScene();TriangleMesh(sc,V[T].astype(np.float32));sh=d.shape[:-1];d=d.reshape(-1,3);o=HO+d*1.2
    h=sc.run(o.astype(np.float32),(-d).astype(np.float32),query='DISTANCE');h=np.where(h>1.19,1.2,h);return (1.2-h).reshape(sh)
def rib(name,G,N,t,ek,off=0.,bulge=.016,edge=.012,wrap=.026,layer=1,rnd=.003,tuck=.011,sw=1.,z0=0.,hem=0.,tp=None,sm=None,ue=(0.,1.),dive=0.,pull=0.,gv=0.):
    """끝이 일자인 다발. G·N: 바탕 점·면 방향(줄×칸), t: 줄마다 뿌리→끝 0~1, ek: 줄마다 입체감(위쪽은 0 = 모두 같은 면)"""
    if pull:      # 앞머리 볼륨: 옆에서 본 윤곽(_fz: 높이→앞으로 나온 거리)을 직접 그린다 — 가마에서 볼록하게 넘어와 이마 위에서 가장 부풀고 끝은 눈썹 쪽으로 감긴다. 앞뒤만 옮기므로 정면 모양은 그대로
        G=G.copy();q_=G.reshape(-1,3).copy();y_=q_[:,1];w_=ss(1.44,1.30,y_)*ss(.10,.27,q_[:,2])
        zt=_fz(y_)*np.clip(1-(np.abs(q_[:,0])/np.maximum(np.interp(y_,Y,XW)*(1.04-.035*ss(1.25,1.08,y_)),.05))**2.08,.02,1)**(1/2.08);p_=q_.copy();p_[:,2]=zt
        for _ in range(6):      # 이마 살보다 .030은 앞에
            v_=p_-HO;l_=np.linalg.norm(v_,axis=1);p_[:,2]+=np.clip((R(v_/l_[:,None])+.036-.019*ss(1.0,.885,y_)-l_)*l_/np.maximum(v_[:,2],.15),0,.05)
        G.reshape(-1,3)[:,2]+=(p_[:,2]-q_[:,2])*w_
        a_=np.gradient(G,axis=0);b_=np.gradient(G,axis=1);n_=np.cross(a_,b_);n_=un(n_*np.sign((n_*N).sum(-1))[...,None]);from scipy.ndimage import gaussian_filter1d as g1d;n_=un(g1d(n_,1.2,axis=0,mode='nearest'));N=un(N*.35+n_*.65)
    if tp:      # (시작 t, 끝 폭, 모이는 쪽 0~1, 둥근 끝, 말림, 길이 차)
        t0,we,cx_,rd,cu,dy=tp[:6];k=np.clip((t-t0)/(1-t0),0,1);s_=np.linspace(0,1,G.shape[1]) if not hasattr(rib,'s') else rib.s
        G=G.copy();G[...,1]+=dy*ss(.45,1,t)[:,None];w0=1-(1-we)*k**1.7;c0=(G[:,:1]*(1-cx_)+G[:,-1:]*cx_);G=c0+(G-c0)*w0[:,None,None]
        G[...,1]+=rd*(np.abs(2*(s_-cx_)/max(cx_*2,2-cx_*2))**2.2)[None]*(k**2.2)[:,None]                    # 둥근 혀 모양 끝
        # 끝 구간을 진짜 원호로 안쪽에 만다(그냥 안으로 밀면 말린 게 아니라 오므라든 것처럼 보인다)
        mc=G.shape[1]//2;l_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G[:,mc],axis=0),axis=1))];Lc=min(LC,l_[-1]*.5);th=cu*10.;Rc=Lc/th;b0=l_[-1]-Lc;i0=int(np.searchsorted(l_,b0));T0=un(G[i0]-G[max(i0-2,0)]);N0=N[i0];x_=np.clip(l_-b0,0,None)
        G=G+(T0[None]*(Rc*np.sin(x_/Rc)-x_)[:,None,None]-N0[None]*(Rc*(1-np.cos(x_/Rc)))[:,None,None])
        if len(tp)>6:G[...,1]+=(YE+tp[6]-G[-1,:,1])[None]*np.clip((t-t0+.10)/(1-t0+.10),0,1)[:,None]**1.5      # 끝은 한 높이로 반듯하게
        d_=np.gradient(G,axis=0);d_=un(d_);N=un(N-d_*(N*d_).sum(-1,keepdims=True)*1.)
    nr,nc=G.shape[:2];s=np.linspace(0,1,nc) if not hasattr(rib,'s') else rib.s
    m_=np.ones(nc) if sm is None else sm[0]+(sm[1]-sm[0])*ss(.35,.65,s)      # 가장자리마다 골의 세기
    c=1-np.abs(2*s-1)**2.4*m_-gv*(np.exp(-((s-.36)/.07)**2)+.8*np.exp(-((s-.68)/.07)**2));w=np.linalg.norm(G[:,0]-G[:,-1],axis=1);wf=np.clip(w/.13,0,1)[:,None];ek=ek[:,None]
    e=np.abs(2*s-1)**6*m_;e_l=e if e.ndim==1 else e[-1]
    hf=1-hem*ss(.55 if pull else .90,1,t)[:,None];P=G+N*((z0*(.2+.8*ss(0,.12,t))[:,None]-dive*(np.abs(2*s-1)**5)[None])*(1-ek)+off*ek*hf+(bulge*c*wf-edge*e*wf)*ek*hf)[...,None]
    P=P-N*(tuck*ss(.93,1,t)[:,None]**2)[...,None]                       # 끝만 살짝 안으로
    if name.startswith('옆전'):
        from scipy.ndimage import gaussian_filter,maximum_filter
        for _ in range(7):
            v_=P-HO;l_=np.linalg.norm(v_,axis=-1);ro=outer(v_/l_[...,None]);gp=((.0008+.0036*ss(.06,.28,t))*ss(0,.05,t))[:,None];nd=np.clip(ro+gp-l_,0,.03)*ss(.76,.90,P[...,1]);nd=gaussian_filter(maximum_filter(nd,(3,3),mode='nearest'),(1.,.8),mode='nearest');P=P+v_/l_[...,None]*nd[...,None]
    dn=un(P[-1]-P[-3]);P[-1]-=dn*(rnd*e_l)[:,None]                          # 모서리만 아주 조금 둥글게
    U=np.stack(np.broadcast_arrays((ue[0]+(ue[1]-ue[0])*s)[None],t[:,None]),-1);sway=sw*ss(.30,1,t)[:,None]**1.4*np.ones((1,nc))
    M.grid(P,U,np.ones((nr,nc)),name,sway,layer);GN.append(gl(N,P,name).reshape(-1,3))
    _cl=name.startswith(('옆','앞'));k0=0 if _cl else max(0,int(np.argmax(ek[:,0]>.03))-1);P,N,t,ek,U,wf,sway=[a[k0:] for a in(P,N,t,ek,U,wf,sway)];nr=len(P);G_=P
    ring=np.concatenate([P[:,0],P[-1,1:],P[::-1,-1][1:]]);rn=np.concatenate([N[:,0],N[-1,1:],N[::-1,-1][1:]])
    # 뒷면까지 막은 도톰한 판: 겉 → 둥근 옆면 → 속면(어둡게)
    wr=wrap*np.maximum(ek,.12)*np.maximum(wf,.22 if name.startswith('옆') else .5)
    if _cl:wr=np.maximum(wr,(.010 if name[0]=='옆' else .007)*(ss(1.,.80,t)*(.15+.85*ss(0,.12,t)))[:,None])*(1-.75*ss(.82,1,t)[:,None]*(name[0]=='옆'))      # 정수리에서도 옆면이 아래 다발에 닿는다(실틈 방지)
    Q=P-N*wr[...,None];cx=Q[:,nc//2:nc//2+1];Q=cx+(Q-cx)*(1-.05*ek)[...,None];Q[-1]-=dn*(-.004)
    rk=np.concatenate([Q[:,0],Q[-1,1:],Q[::-1,-1][1:]]);wv=np.concatenate([wr[:,0],np.full(nc-1,wr[-1,0]),wr[::-1,0][1:]])[:,None]
    o_=ring-np.concatenate([P[:,1],P[-2,1:-1],P[-2:-1,-2],P[::-1,-2][1:]]);o_-=rn*(o_*rn).sum(1)[:,None];o_=un(o_);tt=np.concatenate([t,np.ones(nc-1),t[::-1][1:]])
    bt=np.zeros(len(ring));bt[nr-1:nr+nc-1]=1;ow=(wv*(.10+(.02 if tp and len(tp)>6 else .16)*bt[:,None]))*(ss(1.36,1.18,ring[:,1:2]) if _cl else 1.);S=np.stack([ring,ring-rn*wv*.30+o_*ow,ring*.35+rk*.65+o_*ow,rk],1);us=np.concatenate([np.full(nr,max(ue[0],.04)),(ue[0]+(ue[1]-ue[0])*s)[1:-1],np.full(nr,min(ue[1],.96))]);uv=np.stack([np.repeat(us[:,None],4,1),np.repeat(tt[:,None],4,1)],-1)
    ao=np.stack([np.full(len(tt),q_) for q_ in((.96,.84,.76,.72) if name.startswith('옆') else (1.,.9,.8,.74))],1);sr=np.concatenate([sway[:,0],sway[-1,1:],sway[::-1,-1][1:]])
    M.grid(S,uv,ao,name+'_턱',np.stack([sr]*4,1),layer);rg_=np.repeat(gl(rn,ring,name)[:,None],4,1)
    if name.startswith('뒤'):rg_[:,2:]*=-1      # 안쪽에서 보이는 옆면이 밝은 세로줄로 뜨지 않게
    GN.append(rg_.reshape(-1,3))
    kc=np.unique(np.r_[0,2,nc//2,nc-3,nc-1]);M.grid(Q[:,kc],U[:,kc]*[.0,1]+[.5,0],np.full((nr,len(kc)),.74),name+'속',sway[:,kc],layer);GN.append(N[:,kc].reshape(-1,3));return P
def at2(a0,a1,b0,b1,s):      # 가닥 경계가 아래로 가며 흐른다: a0→a1, b0→b1
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(SG[:,104],axis=0),axis=1))];f=ss(.18,.92,l/l[-1])[:,None];ua=a0+(a1-a0)*f;ub=b0+(b1-b0)*f;us=ua+(ub-ua)*s[None];x=np.interp(us,_u,np.arange(len(_u)));i=np.clip(x.astype(int),0,len(_u)-2);w=(x-i)[...,None];R_=np.arange(len(SG))[:,None];return SG[R_,i]*(1-w)+SG[R_,i+1]*w,un(SN[R_,i]*(1-w)+SN[R_,i+1]*w)
arc=lambda G:(lambda l:l/l[-1])(np.r_[0,np.cumsum(np.linalg.norm(np.diff(G[:,G.shape[1]//2],axis=0),axis=1))])
cosp=lambda n:.5*np.linspace(0,1,n)+.5*(1-np.cos(np.linspace(0,np.pi,n)))/2
n0=M.n;GN.append(np.full((n0,3),np.nan))
# ---- 속 한 장: 갈라지기 시작하는 높이까지만 받친다
_ls0=np.r_[0,np.cumsum(np.linalg.norm(np.diff(SG[:,104],axis=0),axis=1))];u=np.linspace(.012,.988,33);G,N=at(u);nb=[k_ for k_,q_ in enumerate(LV) if q_==('y',.69)][0]+1;G,N=G[:nb],N[:nb];t=arc(G);ek=ss(50,4,SE[:nb]);P=G-N*(.004+.018*ek)[:,None,None]
M.grid(P,np.stack(np.broadcast_arrays(np.full((1,len(u)),.5),t[:,None]*_ls0[nb-1]/_ls0[-1]),-1),np.ones(P.shape[:2]),'뒷머리',ss(.30,1,t)[:,None]**1.4*np.ones((1,len(u))),1);GN.append(N.reshape(-1,3))
# ---- 겉 가닥 아홉(뒤 시안): 가운데 넓은 것, 양옆으로 넓은 것과 좁은 것. 골은 거의 곧고 얕다. 끝은 한 높이로 자르고 사이만 짧고 가는 V로 벌어진다
_fx=[]                                                                   # 줄마다: 뒤 가운데(0)~옆 끝(1) 가로 비율 → 가로 자리
for k_ in range(len(SG)):
    x=SG[k_,:,0]*-1;c_=len(_u)//2;L_=x[:c_+1][::-1];m_=int(np.abs(L_).argmax());R0=np.maximum.accumulate(np.abs(L_[:m_+1]))+np.arange(m_+1)*1e-9;_fx.append((R0/R0[-1],np.abs(_u[c_::-1][:m_+1]-.5)))
def uf(k,f):
    if 1.2<abs(f)<1.8:g=.5*np.interp(.94,*_fx[k])+.25;return .5-np.sign(f)*g      # 옆면 한가운데(가로 비율로는 못 나누는 자리)
    return .5-np.sign(f)*np.interp(abs(f),*_fx[k]) if abs(f)<1 else (0. if f>0 else 1.)
_ls=np.r_[0,np.cumsum(np.linalg.norm(np.diff(SG[:,104],axis=0),axis=1))];_KS=np.exp(-((_ls[:,None]-_ls[None])/.13)**2)*np.gradient(_ls)[None];_KS/=_KS.sum(1)[:,None]      # 가장자리 선을 길이 방향으로 고르게
def at3(a0,a1,b0,b1,s):      # a·b: 가장자리의 가로 비율(위→아래), +는 왼쪽
    f=ss(40,-40,SE);us=np.array([(lambda a,b:a+(b-a)*s)(uf(k,a0+(a1-a0)*f[k]),uf(k,b0+(b1-b0)*f[k])) for k in range(len(SG))]);us=np.einsum('ij,jk->ik',_KS,us);x=np.interp(us,_u,np.arange(len(_u)));i=np.clip(x.astype(int),0,len(_u)-2);w=(x-i)[...,None];R_=np.arange(len(SG))[:,None];return SG[R_,i]*(1-w)+SG[R_,i+1]*w,un(SN[R_,i]*(1-w)+SN[R_,i+1]*w)
E0=[1.01,1.5,.935,.755,.52,.318,-.318,-.52,-.755,-.935,-1.5,-1.01];E1=[1.01,1.5,.915,.735,.545,.255,-.245,-.535,-.735,-.915,-1.5,-1.01]
F_a=.16                                                                 # 희미한 골의 세기(또렷한 골은 1)
S_m=[1.,.75,.6,1.,F_a,1.,1.,F_a,1.,.6,.75,1.];S_u=lambda m,lo:(.03 if m>.5 else .17) if lo else (.97 if m>.5 else .83)
TP=[(.86,.42,.70,.010,.030,.0,.008),(.90,.62,.70,.008,.030,.0,.002),(.885,.50,.68,.008,.032,.0,.000),(.88,.42,.72,.010,.034,.0,.000),(.89,.54,.68,.010,.036,.0,.000),(.88,.66,.50,.018,.040,.0,-.004),(.89,.54,.32,.010,.036,.0,.000),(.88,.42,.28,.010,.034,.0,.002),(.885,.50,.32,.008,.032,.0,.002),(.90,.62,.30,.008,.030,.0,.004),(.86,.42,.30,.010,.030,.0,.008)]
for i_,(n_,nc) in enumerate(zip(('뒤1L','뒤1ㄴL','뒤2L','뒤3L','뒤4L','뒤0','뒤4R','뒤3R','뒤2R','뒤1ㄴR','뒤1R'),(7,7,8,7,8,13,8,7,8,7,7))):
    rib.s=cosp(nc);G,N=at3(E0[i_]+.009,E1[i_]+.009,E0[i_+1]-.009,E1[i_+1]-.009,rib.s);a_,b_=S_m[i_],S_m[i_+1];rib(n_,G,N,arc(G),ss(46,2,SE),off=.002 if n_=='뒤0' else 0.,bulge=.011,edge=.006,wrap=.018,rnd=.0008,tuck=0.,tp=TP[i_],sm=(a_,b_),ue=(S_u(a_,1),S_u(b_,0)))
# ---- 방향 곡선 두 개로 만드는 다발(앞머리·옆머리). ext: 끝에서 아래로 더 늘일 길이
def strip(HH,L,Rr,nr,s,ext=0.,ne=0,inw=0.,fz=0.):
    tt=getattr(strip,'tt',None);a,b=(curve(L,nr),curve(Rr,nr)) if tt is None else [curve(q_,481)[np.round(tt*480).astype(int)] for q_ in(L,Rr)]
    d=un(a[:,None]*(1-s)[None,:,None]+b[:,None]*s[None,:,None]);G=HO+d*HH(d)[...,None]
    e=1e-3
    q=.03;a_=un(np.cross(d,[0,1.,.013]));b_=np.cross(d,a_);f=lambda x:un(x)*HH(un(x))[...,None];N=un(np.cross(f(d+a_*q)-f(d-a_*q),f(d+b_*q)-f(d-b_*q)));N*=np.sign((N*d).sum(-1))[...,None];E=azel(d)[1].mean(1)
    if ext:
        T=un(G[-1]-G[-2]);dn=np.array([0,-1.,0]);h=ext/ne;p=G[-1];n=N[-1];g=[];m=[]
        for k in range(ne):
            v=un(T*(1-ss(0,.8,(k+.5)/ne))+(dn+np.array([-np.sign(p[:,0].mean())*inw,0,fz*((k+.5)/ne-.35)]))*ss(0,.8,(k+.5)/ne));p=p+v*(h/np.maximum(-v[:,1:2],.3));n=un(n-v*(n*v).sum(1)[:,None]);g.append(p);m.append(n)
        p=g[-1];p[:,1]=p[:,1].mean();G=np.concatenate([G,g]);N=np.concatenate([N,m]);E=np.r_[E,np.full(ne,E[-1])]
    return G,N,E
HA[0]=H2;PB=CR(0)
def mid(u,v):return [un(np.array([0,yS(v),.41-(u-65)*.001478])-HO)]
X=lambda x:[(350+(x-350)*.52,100),(350+(x-350)*.76,150),(350+(x-350)*.93,205)]
# ---- 앞머리: 가운데 넓은 다발 + 양옆 넓은 다발, 끝은 일자. 사이 두 곳만 V자로 벌어져 이마가 보인다
def bang(name,xl,el,xr,er,off,nc=8,L=None,Rr=None,**k):
    rib.s=cosp(nc);strip.tt=1-(1-np.linspace(0,1,30))**1.45;G,N,E=strip(H2,PB+(L or F_(*X(xl),*el)),PB+(Rr or F_(*X(xr),*er)),30,rib.s);t_=strip.tt;strip.tt=None;return rib(name,G,N,t_,ss(62,30,E),**{**dict(off=off,bulge=.018,edge=.010,wrap=.015,layer=2,rnd=.008,tuck=.006,z0=.0006,pull=.078,hem=.55),**k})
F0_=F_;fw_=lambda v:np.interp(yF(v),[.80,.874,.952,1.03,1.108,1.186,1.264,1.342],[1.,.972,.949,.929,.911,.892,.882,.875])*rw_(yF(v));F_=lambda *P:F0_(*[(350+(u-350)/float(fw_(v)),v) for u,v in P])
so=[(256,100),(240,200),(222,300),(214,350),(210,402)]
mf=lambda P:[(700-u,v) for u,v in P]
gA=[(256,121),(215,169),(186,221),(169.5,260),(159.6,304),(156,332)]      # 두 가닥 사이 골
AR=[(307,100),(290.6,130),(280.5,150),(255.4,212),(233,274),(226.5,295),(220,309),(214,322),(207,334),(199,345),(190.5,354.5),(181,362),(169.5,367.5),(158,370.5)]      # 안쪽 가닥의 V자 쪽 선(픽셀로 잰 값)
kA=dict(bulge=.022,edge=.013,rnd=.0006,tuck=0.)
# 정수리에서는 골을 가마에서 본 각도로 고르게 편다(정면 좌표로만 놓으면 위에서 볼 때 가운데로 몰렸다가 끝에서만 벌어진다). 이마 아래(y 1.12~)는 시안 선 그대로
def fin_(d):      # 앞머리 볼륨(rib의 pull)까지 간 뒤의 점
    q=HO+d*H2(d)[:,None];y=q[:,1];w=ss(1.44,1.30,y)*ss(.10,.27,q[:,2]);zt=_fz(y)*np.clip(1-(np.abs(q[:,0])/np.maximum(np.interp(y,Y,XW)*(1.04-.035*ss(1.25,1.08,y)),.05))**2.08,.02,1)**(1/2.08);p=q.copy();p[:,2]+=(zt-q[:,2])*w;return p
_az=lambda p:np.degrees(np.arctan2(p[:,0],p[:,2]-.004))
def fan(P,az):
    c=curve(PB+list(P),61);h=np.hypot(c[:,0],c[:,2]);a=np.arctan2(c[:,0],c[:,2]);p=fin_(c);w=ss(*FY,p[:,1]);w[:3]=1;tg=_az(p)*(1-w)+az*w;D=lambda a:np.stack([h*np.sin(a),c[:,1],h*np.cos(a)],1)
    for _ in range(25):a=np.where(w>0,a+np.radians(tg-_az(fin_(D(a))))*.7,a)
    if DBG:print('%.1f'%az,' '.join('%.0f/%.0f/%.2f'%(u,v,y) for u,v,y in zip(_az(p)[4::4],_az(fin_(D(a)))[4::4],p[4::4,1])))
    return [q_ for q_ in D(a)[1:]]
FY=(1.06,1.20);DBG=0
AZ=dict(gA=38.,V=22.5,gl=10.6);_sl=np.sign(F_((250,200))[0][0])      # 바깥 골·V 골·가운데 골의 각도, 왼쪽의 x 부호
bang('앞1라',0,0,0,0,-.004,14,L=mx(S_(*so)),Rr=fan(F_(*[(u+d,v) for (u,v),d in zip(gA[:5],(20,18,14,9,6))],(155.5,333),(151.5,345),(147.5,353),(143.5,361),(137,369),(128,378),(116,387)),_sl*(AZ['gA']-2.2)),**{**kA,'gv':.12,'z0':.0004})
bang('앞7라',0,0,0,0,-.004,14,L=fan(F_(*mf([(u+d,v) for (u,v),d in zip(gA[:5],(20,18,14,9,6))]+[(155.5,333),(151.5,345),(147.5,353),(143.5,361),(137,369),(128,378),(116,387)])),-_sl*(AZ['gA']-2.2)),Rr=S_(*so),**{**kA,'gv':.12,'z0':.0004})
bang('앞1나',0,0,0,0,.001,12,L=fan(F_(*gA,(155,368)),_sl*AZ['gA']),Rr=fan(F_(*AR),_sl*(AZ['V']-1.4)),**{**kA,'z0':.0011})
bang('앞7나',0,0,0,0,.001,12,L=fan(F_(*mf(AR)),-_sl*(AZ['V']-1.4)),Rr=fan(F_(*mf(gA+[(155,368)])),-_sl*AZ['gA']),**{**kA,'z0':.0011})
oL=[(297,100),(289.4,130),(279.5,150),(254.6,212),(235,276),(237,296),(239.5,308),(242.5,321),(247,334),(253.5,346),(262,358),(271,363)]      # 넓은 V 쪽 선: 끝이 둥글게 말려 든다
kC=dict(bulge=.022,edge=.013,rnd=.0006,tuck=.004,z0=.0018)
c0=[(335,100),(321,122),(303,186),(295,229),(292,272),(291.5,318)];sh=lambda P,d:[(u+d*min(1,(v-100)/120),v) for u,v in P]
gl_=sh(c0,4.5);gr_=sh(mf(c0),4.);eL=[(294.5,335),(298,346),(301.5,354),(307,361),(318,366)];eR=mf([(u-8.5,v) for u,v in eL])
ov_=lambda P,d:[(u+d*max(.06,1-max(0,(v-100)/24)),v) for u,v in P]      # 정수리에서는 이웃 가닥과 겹친다(실틈 방지)
bang('앞3',0,0,0,0,.0032,10,L=fan(F_(*oL),_sl*(AZ['V']+.6)),Rr=fan(F_(*ov_(gl_,6),(295.5,343),(296,364)),_sl*(AZ['gl']-1.8)),**kC)
bang('앞5',0,0,0,0,.0032,10,L=fan(F_(*ov_(gr_,-6),(412.5,343),(412.5,364)),-_sl*(AZ['gl']-1.8)),Rr=fan(F_(*mf(oL)),-_sl*(AZ['V']+.6)),**kC)
bang('앞4',0,0,0,0,.0056,15,L=fan(F_(*gl_,*eL),_sl*AZ['gl']),Rr=fan(F_(*gr_,*eR),-_sl*AZ['gl']),**{**kC,'gv':.10,'z0':.0025})
# ---- 옆머리: 앞머리 옆을 덮고 볼을 따라 어깨까지 곧게, 끝은 일자
PF=mid(306,57)
def SZ(*P):      # 옆에서 본 (높이, 앞뒤) 점들 → 방향(옆면 H2 위)
    o=[]
    for y,z in P:
        x=.4
        for _ in range(12):
            d=un(np.array([x,y,z])-HO);x=.5*x+.5*float((HO+d*H2(d[None])[0])[0])
        o.append(un(np.array([x,y,z])-HO))
    return o
_iY=lambda y:np.interp(y,YD(np.linspace(.8,1.452,600)),np.linspace(.8,1.452,600))
_FX=PC([.55,.60,.65,.70,.80,.90,.95,1.0,1.1,1.2,1.3,1.42],[1.,1.,1.,1.01,1.02,.995,.97,.95,.935,.913,.90,.88])            # fit()이 높이마다 가로를 줄이는 비율(미리 되돌린다)
def SX(*P):      # 정면에서 본 (높이, 가로) → 옆면 H2 위의 방향
    o=[]
    for y,x in P:
        x=x/float(_FX(y))/float(rw_(y));y=_iY(y);z=.25
        for _ in range(30):
            d=un(np.array([x,y,z])-HO);z=.5*z+.5*float((HO+d*H2(d[None])[0])[2]);z=max(z,.02)
        o.append(un(np.array([x,y,z])-HO));print('앞선 y %.3f x %.3f z %.3f'%(y,x,z))
    return o
def lock(name,sg,fu,ru,fl,rl,nc,off,nu=17,nl=17,y0=.95,sag=1.15,**k):
    """위(y0까지)는 부피 면 위의 방향 곡선, 아래는 높이마다 앞선 fl·뒷선 rl = (높이, 가로, 앞뒤)를 그대로 잇는다"""
    m=(lambda L:L) if sg>0 else mx;s=cosp(nc);rib.s=s;G,N,E=strip(H2,m(C0+(fu if isinstance(fu,list) else SZ(*fu))),m(C0+SZ(*ru)),nu,s);A,B=G[-1,0],G[-1,-1]
    y=np.r_[y0-np.linspace(0,1,nl+1)[1:]*(y0-fl[-1][0])]
    def ed(col,p,top):
        q=np.array(p,float);q[:,1]*=sg;t_=G[[-6,-3,-1],col];Yk=np.r_[q[::-1,0],t_[::-1,1]];return np.stack([PC(Yk,np.r_[q[::-1,1],t_[::-1,0]])(y),y,PC(Yk,np.r_[q[::-1,2],t_[::-1,2]])(y)],1)
    a,b=ed(0,fl,A),ed(-1,rl,B);D=G[-1]-(A+(B-A)*s[:,None]);D[:,1]=0;yk=np.linspace(0,1,nl)[:,None,None];w=np.linalg.norm(a-b,axis=1)/np.linalg.norm(A-B);L=a[:,None]*(1-s)[None,:,None]+b[:,None]*s[None,:,None]+D[None]*(w*(1+(sag-1)*ss(0,.4,yk[:,0,0])))[:,None,None]
    G=np.concatenate([G,L]);from scipy.ndimage import gaussian_filter1d as g1d
    n=np.cross(np.gradient(G,axis=0),np.gradient(G,axis=1));c=G-np.array([0,0,.02])[None,None];c[...,1]*=.3;n=un(n*np.sign((n*c).sum(-1))[...,None]);n[nu:]=np.where(np.abs(n[nu:]).sum(-1,keepdims=True)>.1,n[nu:],n[nu:nu+1]);n=un(g1d(n,1.6,axis=0,mode='nearest'));w_=ss(.5,1.,np.linspace(0,1,nu))[:,None,None];n[:nu]=un(N*(1-w_)+n[:nu]*w_);E=np.r_[E,np.full(nl,E[-1])]
    return rib(name,G,n,arc(G),ss(54,26,E),off=off,**{**dict(rnd=.0008,tuck=0.,sw=.8,layer=3,z0=.0012),**k})
for sg,q in((1,'L'),(-1,'R')):
    e_=0.
    # 뒤 겹: 귀 앞을 덮고 한 뼘 짧게 안으로 쓸린다
    # 옆머리: 한 장의 면으로 만들어 골을 판 뒤, 골을 따라 둘로 잘라 끝만 갈라지게 한다(위쪽은 한 줄기로 이어진다)
    n0_=[len(getattr(M,a)) for a in('V','Q','UV','K','A','SW','names','LY')];m0_=M.n;g0_=len(GN)
    fx_=lambda L:tuple((y,x/float(_FX(y))/float(rw_(y)),z) for y,x,z in L)
    up_=[dirv(np.array([a_]),np.array([e__]))[0] for a_,e__ in((38.,80.),(45.,71.),(49.,61.),(51.,50.))]
    P=lock('옆전'+q,sg,up_+SX((1.223,.304),(1.16,.337),(1.097,.357),(1.033,.364),(.95,.359)),((1.41,.012),(1.385,.028),(1.33,.052),(1.23,.070),(1.10,.079),(.95,.085)),
      fx_(((.90,.346,.260),(.843,.336,.256),(.78,.320,.254),(.717,.301,.255),(.66,.281,.258))),
      fx_(((.90,.413,.082),(.83,.398,.081),(.75,.372,.090),(.70,.352,.106),(.66,.330,.131))),21,.007,nu=24,nl=14,bulge=.014,edge=.002,wrap=.014,gv=0.,sm=(1.,1.))
    for a,n_ in zip(('V','Q','UV','K','A','SW','names','LY'),n0_):del getattr(M,a)[n_:]
    M.n=m0_;del GN[g0_:]
    from scipy.ndimage import gaussian_filter1d as g1d_
    s0=cosp(21);y_=P[:,10,1];wk=(ss(1.25,1.10,y_)*ss(.66,.74,y_))[:,None,None]
    for _ in range(2):P=P*(1-wk)+g1d_(P,2.2,axis=0,mode='nearest')*wk      # 위(부피 면)와 아래(볼 옆)를 잇는 자리를 한 곡선으로
    from scipy.ndimage import gaussian_filter as gf_,maximum_filter as mf_
    for _ in range(4):      # 앞머리 옆자락보다 늘 위에 놓인다
        v_=P-HO;l_=np.linalg.norm(v_,axis=-1);nd=np.clip(outer(v_/l_[...,None])+.004*ss(1.42,1.36,P[...,1])-l_,0,.05)*ss(.80,.92,P[...,1]);nd=gf_(mf_(nd,(3,3),mode='nearest'),(2.2,1.2),mode='nearest');P=P+v_/l_[...,None]*nd[...,None]
    v_=P-HO;l_=np.linalg.norm(v_,axis=-1,keepdims=True);v_=v_/l_;wu=(ss(1.415,1.385,P[:,10,1])*ss(.98,1.08,P[:,10,1]))[:,None,None]
    vs_=v_
    for _ in range(3):vs_=un(vs_*(1-wu)+g1d_(vs_,2.2,axis=0,mode='nearest')*wu)      # 앞선·뒷선이 각지지 않게 방향을 길이 방향으로 고른다
    P=HO+vs_*np.maximum(g1d_(l_,1.6,axis=0,mode='nearest'),l_*(1-wu)+(l_-.0010)*wu)
    nf=lambda P_:(lambda n,c:un(n*np.sign((n*c).sum(-1))[...,None]))(np.cross(np.gradient(P_,axis=0),np.gradient(P_,axis=1)),(P_-[0,0,.02])*[1,.3,1])
    n_=nf(P);n_[:2]=n_[2];yr=P[:,10,1]
    for c_,w_,d_ in((.27,.060,.0026),):P=P-n_*(d_*ss(1.34,1.05,yr)[:,None]*np.exp(-((s0[None]-c_)/w_)**2))[...,None]      # 얕은 결 둘
    n_=un(g1d_(g1d_(nf(P),1.4,axis=0,mode='nearest'),.8,axis=1,mode='nearest'));rd_=lambda P_:un(P_*[1,0,1]-[0,0,.02]);n_=un(n_+rd_(P)*(1.1*ss(1.15,.90,yr)+1.6*ss(.72,.63,yr))[:,None,None]);n_[0]=[0,1,0];n_[1]=un(n_[1]+n_[2]+[0,.6,0]);n_[-2:]=n_[-3]      # 가장자리에서 면 방향이 접히지 않게 바깥쪽을 섞는다
    # 한 가닥이 끝에서만 둘로 갈라진다: 골을 따라 나눈 두 띠가 갈림목까지는 점과 면 방향을 같이 쓴다
    g_=.60;x_=(s0-g_);P=P-n_*((.0012*ss(1.25,.95,yr)+.0052*ss(.98,.64,yr))[:,None]*np.exp(-np.abs(x_/.060)**1.4)[None])[...,None]
    n_=un(g1d_(g1d_(nf(P),1.3,axis=0,mode='nearest'),.6,axis=1,mode='nearest')+rd_(P)*(1.1*ss(1.15,.90,yr))[:,None,None]);n_[0]=[0,1,0];n_[1]=un(n_[1]+n_[2]+[0,.6,0])
    cu_=lambda A,u:np.stack([np.stack([np.interp(u,s0,A[k_,:,c]) for c in range(3)],1) for k_ in range(len(A))])
    def her(p0,t0,p1,t1,ne):      # 갈림목의 방향을 그대로 이어받는 곡선
        t=np.linspace(0,1,ne+1)[1:,None];d=np.linalg.norm(p1-p0);t0=un(t0)*d;t1=un(t1)*d;return (2*t**3-3*t**2+1)*p0+(t**3-2*t**2+t)*t0+(-2*t**3+3*t**2)*p1+(t**3-t**2)*t1
    ne=11
    for nm_,nc,u0,u1,tip_,td in(('옆뒤',9,g_,1.,(.566,.2640,.212),((-.45,-1.,.22),(-.50,-.72,1.))),('옆겉',13,0.,g_,(.552,.2340,.276),((-.45,-1.,.20),(-.50,-.72,1.)))):
        u_=u0+(u1-u0)*cosp(nc);G=cu_(P,u_);n=un(cu_(n_,u_));tp_=np.array(fx_((tip_,))[0]);tp_=np.array([tp_[1]*sg,tp_[0],tp_[2]]);td=np.array(td)*[sg,1,1]
        dv=lambda c:G[-1,c]-G[-3,c];w0=np.linalg.norm(G[-1,0]-G[-1,-1]);eps=un(G[-1,-1]-G[-1,0])*.0012
        a=her(G[-1,0],dv(0),tp_-eps,td[0],ne);b=her(G[-1,-1],dv(-1),tp_+eps,td[1],ne);D=G[-1]-(G[-1,:1]*(1-cosp(nc)[:,None])+G[-1,-1:]*cosp(nc)[:,None]);w=np.linalg.norm(a-b,axis=1)/w0
        E_=a[:,None]*(1-cosp(nc))[None,:,None]+b[:,None]*cosp(nc)[None,:,None]+D[None]*w[:,None,None];G=np.concatenate([G,E_]);m=nf(G);m=un(g1d_(m,1.2,axis=0,mode='nearest')+rd_(G)*1.1);m[-2:]=m[-3];k_=np.linspace(0,1,5)[1:,None,None];nn=np.concatenate([n,m[len(n):]]);nn[len(n):len(n)+4]=un(n[-1:]*(1-k_)+m[len(n):len(n)+4]*k_)
        rib.s=cosp(nc);rib(nm_+q,G,nn,arc(G),np.ones(len(G)),off=0.,bulge=0.,edge=0.,wrap=.014,gv=0.,layer=3,rnd=0.,tuck=0.,sw=.8,ue=(u0,u1))
import os
_gn=np.concatenate(GN);z=finish(M,H,soft=.52,H2=H2,crown=(CR(0)[0],.50,.16),gn=np.concatenate(GN));
_ly=lambda n:un(np.stack([n[:,0],.35*n[:,1]+.65*.16*(np.logaddexp(0,n[:,1]/.16)-np.log(2)),n[:,2]],1));_rk=np.array([str(n).startswith('옆') and str(n).endswith('_턱') for n in z['names']])[z['K']];z['N'][_rk]=_ly(_gn[_rk])      # 옆머리 옆면: 겉면과 같은 빛을 받게(검은 실선·흰 테 방지)
for _k,_nm in enumerate(z['names']):      # 옆머리 옆면이 바깥을 보게: 같은 높이의 겉면 가운데에서 멀어지는 쪽
    if str(_nm).startswith('옆') and str(_nm).endswith('_턱'):
        _i=np.nonzero(z['K'][z['Q'][:,0]]==_k)[0];_q=z['Q'][_i];_w=z['V'];_c=_w[_q].mean(1);_sv=_w[z['K']==_k-1];_nn=np.cross(_w[_q[:,2]]-_w[_q[:,0]],_w[_q[:,3]]-_w[_q[:,1]]);_o=np.array([c_-_sv[np.abs(_sv[:,1]-c_[1])<.03].mean(0) if (np.abs(_sv[:,1]-c_[1])<.03).any() else c_*0 for c_ in _c])
        _fl=np.full(len(_i),(_nn*_o).sum()<0);_ff=(_c[:,2]>.17)&(_c[:,1]<.93)&((_q[:,0]-_q.min())//4<49);_fl=np.where(_ff,_nn[:,2]<0,_fl);z['Q'][_i[_fl]]=_q[_fl][:,::-1]
_rs=np.array([str(n).startswith('옆') and not str(n).endswith(('_턱','속')) for n in z['names']])[z['K']];z['N'][_rs]=_ly(_gn[_rs])      # 두 갈래가 한 면처럼 이어 보이게 면 방향을 같이 쓴다
_bi=np.array([str(n).startswith('뒤') and str(n).endswith('속') for n in z['names']])[z['K']];z['N'][_bi]=un(_gn[_bi]*.5-np.array([0,.25,.45]))      # 앞에서 보이는 뒷머리 안쪽: 시안처럼 중간 밝기
_ix=np.concatenate([np.arange((z['K']==k_).sum()) for k_ in range(len(z['names']))]) if (np.diff(z['K'])>=0).all() else None;assert _ix is not None
_rb=np.array([str(n).startswith('뒤') and str(n).endswith('_턱') for n in z['names']])[z['K']]&(_ix%4>=2);z['N'][_rb]=un(-_gn[_rb]*.6+np.array([0,.30,.60]));z['A'][_rb|_bi]=.62      # 안쪽에서 보이는 가닥 옆면: 속면과 같은 밝기
_bs=np.array([str(n)=='뒷머리' for n in z['names']])[z['K']];z['N'][_bs]=un(_gn[_bs]*.5-np.array([0,.25,.45]));z['A'][_bs]=.62
_bk2=np.array([str(n).startswith('옆') and str(n).endswith('속') for n in z['names']])[z['K']];z['N'][_bk2]=un(np.stack([-np.sign(z['V'][_bk2][:,0])*.55,np.full(_bk2.sum(),.12),np.full(_bk2.sum(),.75)],1))
_qi=np.nonzero(_bk2[z['Q'][:,0]])[0];_q=z['Q'][_qi];_w=z['V'];_nn=np.cross(_w[_q[:,2]]-_w[_q[:,0]],_w[_q[:,3]]-_w[_q[:,1]]);_fl=np.where(_nn[:,2]>np.abs(_nn[:,0]),False,_nn[:,0]*np.sign(_w[_q].mean(1)[:,0])>0);z['Q'][_qi[_fl]]=_q[_fl][:,::-1]      # 안쪽 면은 얼굴 쪽을 보게(비스듬히 볼 때 검게 죽지 않게)
_nr=np.full(len(z['K']),49);_fr=_ix//4<_nr;_rf=_rk&_fr&(z['V'][:,2]>.10)&(z['V'][:,1]<.93);z['N'][_rf]=un(z['N'][_rf]+np.array([0,.10,.75])*ss(.10,.20,z['V'][_rf][:,2])[:,None])      # 볼 쪽 옆면이 검은 틈으로 보이지 않게 앞을 보게
_br=np.array([str(n).startswith('앞') and str(n).endswith('_턱') for n in z['names']])[z['K']];z['N'][_br]=un(_gn[_br]+np.array([0,-.25,0]))      # 앞머리 끝 단면이 검은 실선으로 뜨지 않게
_GR=np.ones(len(z['V']))
for _k,_nm in enumerate(z['names']):      # 갈라지는 골의 옅은 그늘
    if str(_nm) in('옆뒤L','옆뒤R','옆겉L','옆겉R'):
        _i=np.nonzero(z['K']==_k)[0];_o='겉' in str(_nm);_nc=13 if _o else 9;_c=np.arange(len(_i))%_nc;_c=_nc-1-_c if _o else _c;_GR[_i]*=1-ss(1.0,.72,z['V'][_i,1])*np.array([.30,.20,.07]+[0]*12)[_c]
_ncs=dict(zip(('뒤1L','뒤1ㄴL','뒤2L','뒤3L','뒤4L','뒤0','뒤4R','뒤3R','뒤2R','뒤1ㄴR','뒤1R'),(7,7,8,7,8,13,8,7,8,7,7)),앞1라=14,앞7라=14,앞1나=12,앞7나=12,앞3=10,앞5=10,앞4=15)
for _k,_nm in enumerate(z['names']):      # 가닥 사이 골에 옅은 그늘 — 스케치로 땄을 때 시안과 같은 가닥선이 보이게
    if str(_nm) in _ncs:
        _i=np.nonzero(z['K']==_k)[0];_nc=_ncs[str(_nm)];assert len(_i)%_nc==0,_nm;_c=np.arange(len(_i))%_nc;_c=np.minimum(_c,_nc-1-_c);_f=str(_nm)[0]=='앞'
        _GR[_i]*=1-ss(1.38,1.20,z['V'][_i,1])*np.where(_c==0,.34 if _f else .26,np.where((_c==1)&(_nc>9),.16,0.))
z['GR']=_GR
_V=z['V'];_m=~np.array([str(n).startswith('밑머리') for n in z['names']])[z['K']]      # 관자놀이와 뒤통수 아래 부푼 곳을 조금 눌러 옆선이 어깨까지 순하게
_y=_V[:,1];_n=np.array([str(n) for n in z['names']]);_sd=np.array([n.startswith('옆') for n in _n])[z['K']]
# 정수리 높이 → 앞·뒤 폭(시안 넷을 잰 높이→값)을 그대로 맞춘다. 지금 윤곽은 꼭짓점이 아니라 변 위에서 잰다
_V[:,1]=_y=YD(_y);_q4=z['Q'][_m[z['Q'][:,0]]];_ep=np.concatenate([_V[_q4[:,a]]*(1-t_)+_V[_q4[:,b]]*t_ for a,b in((0,1),(1,2),(2,3),(3,0)) for t_ in np.linspace(0,1,9)])
def fit(ky,kv,val,lo,hi,y0,y1,top):      # 높이마다 (시안/지금) 비율
    yy=np.linspace(y0,y1,150);c=np.array([val[np.abs(_ep[:,1]-q)<.005].max() for q in yy]);c=g1(c,1.2,mode='nearest');o=np.argsort(ky);f=np.clip(PC(np.array(ky)[o],np.array(kv)[o])(yy)/c,lo,hi);f=1+(f-1)*ss(top[0],top[1],yy);f=g1(f,3.,mode='nearest');print('비율',np.c_[yy,c,f][::10].round(3).tolist());return np.interp(_y,yy,f)
_wy=[1.42,1.408,1.385,1.363,1.34,1.317,1.294,1.272,1.249,1.226,1.203,1.18,1.157,1.135,1.112,1.089,1.066,1.043,1.021,.998,.95,.88,.82,.77,.70,.65,.60,.55,.50,.45,.40,.35,.30,.265,.24]
_wx=[.06,.127,.197,.242,.275,.302,.322,.340,.357,.371,.383,.394,.403,.412,.419,.425,.430,.435,.438,.443,.449,.450,.452,.453,.452,.450,.452,.456,.463,.470,.470,.460,.430,.386,.360]
_fx_=fit(_wy,_wx,np.abs(_ep[:,0]),.85,1.18,.25,1.412,(1.415,1.38))
_by=[1.42,1.391,1.368,1.346,1.323,1.300,1.277,1.254,1.232,1.209,1.186,1.163,1.140,1.118,1.095,1.072,1.049,1.026,1.0,.95,.90,.86,.82,.78,.73,.68,.62,.55,.50,.45,.40,.35,.30,.27,.24]
_bz=[.05,.168,.219,.254,.283,.305,.326,.342,.358,.372,.386,.395,.406,.414,.419,.423,.427,.429,.431,.432,.430,.424,.419,.421,.421,.419,.417,.415,.415,.412,.414,.414,.406,.398,.388]
_bz=np.maximum(np.array(_bz)*np.interp(_by,[.3,.7,.95],[1.07,1.085,1.085]),np.interp(_by,[.90,.95,1.0,1.05,1.1,1.15,1.2,1.25,1.3,1.35,1.4],[.440,.452,.460,.460,.452,.437,.412,.374,.316,.207,0.]))
_fb_=fit(_by,_bz,-_ep[:,2],.85,1.15,.25,1.412,(1.415,1.36))
_V[:,0]*=_fx_*rw_(_y);_V[:,2]*=np.where(_V[:,2]<0,_fb_,1.)
_bk0=np.array([n.startswith('뒤') for n in _n])[z['K']];_sx=np.abs(_V[:,0])/np.maximum(np.interp(_y,_wy[::-1],_wx[::-1]),.1);_V[:,2]+=_bk0*.075*ss(.50,.24,_y)**1.5*ss(.45,.95,_sx)      # 양옆 끝이 앞으로 돌아와 몸을 감싼다
# 뒤 시안: 귀 밑에서 한 번 잘록하게 들어갔다가 어깨에서 살짝 퍼지고 끝은 안으로 모인다(스케치 겹침으로 잰 시안/게임 폭 비율, 뒷머리에만)
_bn=np.array([n.startswith('뒤') or n=='뒷머리' for n in _n])[z['K']];_ny=np.array([.24,.29,.32,.35,.38,.41,.44,.50,.56,.60,.63,.66,.69,.72,.75,.78,.82,.88,.95]);_nr=np.array([.80,.83,.855,.875,.893,.905,.913,.924,.922,.912,.905,.902,.907,.918,.934,.952,.973,.991,1.])
_V[_bn,0]*=PC(_ny,_nr)(np.clip(_y[_bn],.24,.95))
# 뒤통수: 겉면이 살보다 .026은 밖에 있도록, 방향마다 같은 만큼(가닥의 겉·옆·속이 함께) 부드럽게 민다
from scipy.ndimage import gaussian_filter as _gf,maximum_filter as _mf,map_coordinates as _mc
_bk=np.array([n.startswith('뒤') for n in _n])[z['K']];_qb=z['Q'][_bk[z['Q'][:,0]]];_A2,_E2=np.meshgrid(np.arange(60,301,2.),np.arange(-20,89,2.));_dd=dirv(_A2.ravel(),_E2.ravel())
class _T:V=[_V];Q=[_qb]
_M0=M;M=_T;_ro=outer(_dd);M=_M0;_ps=np.where(_ro>.2,np.clip(R(_dd)+.015-_ro,0,.05),0).reshape(_A2.shape);_ps=_gf(_mf(_ps,3),2.2,mode='nearest');print('뒤통수 밀기 최대',_ps.max().round(4))
_d=_V[_bk]-HO;_l=np.linalg.norm(_d,axis=1);_a,_e=azel(_d/_l[:,None]);_V[_bk]=HO+_d*(1+_mc(_ps,[(_e+20)/2,((_a%360)-60)/2],order=1,mode='nearest')/_l)[:,None]
_fs=np.array([n.startswith(('앞','옆')) for n in _n])[z['K']]&(_y>.62);_mg=np.array([.004 if n.endswith('속') else .010 if n.endswith('_턱') else .016 for n in _n])[z['K']][_fs]      # 살 밖에 둔다: 겉면은 넉넉히, 속면은 조금만
_d=_V[_fs]-HO;_l=np.linalg.norm(_d,axis=1);_V[_fs]=HO+_d*(1+(np.maximum(1,(R(_d/_l[:,None])+_mg)/_l)-1)*ss(.62,.74,_y[_fs]))[:,None]      # 턱선에서 갑자기 끊기지 않게 서서히 약해진다
_b=~_m;_d=_V[_b]-HO;_l=np.linalg.norm(_d,axis=1);_r3=R(_d/_l[:,None]);_hk=ss(.02,-.12,_V[_b][:,2])*ss(1.41,1.34,_V[_b][:,1]);_l2=np.maximum(_l-.004,_r3+.004);_l2=_l2*(1-_hk)+np.minimum(_l2,_r3+.004)*_hk;_V[_b]=HO+_d*(_l2/_l)[:,None]      # 두피 바탕은 살보다는 밖에
_ap=_bk&(np.hypot(_V[:,0],_V[:,2]-.004)<.0065)&(_V[:,1]>1.40);_V[_ap]=[0,1.4200,.0040]      # 가마: 뒷머리 첫 줄을 한 점으로 모아 틈 점을 없앤다
_ap=(np.hypot(_V[:,0],_V[:,2]-.004)<.0045)&(_V[:,1]>1.414)&np.array([n.startswith(('앞','옆')) and not n.endswith('속') for n in _n])[z['K']];_V[_ap]=[0,1.4204,.0040]      # 가마 꼭짓점을 한 점으로
_q=z['Q'];_kn=_n[z['K'][_q[:,0]]];_yy=_V[_q][:,:,1].min(1);_rw=_ix[_q].max(1)//4;_cut=np.array([n.startswith('옆뒤') for n in _kn])&(_rw<49)|np.array([n.startswith('옆겉') for n in _kn])&(_ix[_q].min(1)//4>=49)
_isr=np.array([n.startswith('옆') and n.endswith('_턱') for n in _kn]);_iss=np.array([n.startswith('옆') and n.endswith('속') for n in _kn])
z['Q']=_q[~((_isr&((_yy>1.375)|_cut&(_yy>.70)))|(_iss&(_yy>1.33)))]      # 정수리와 갈림목 위의 옆면·속면은 보일 일이 없다(실점의 원인)
z['F']=np.concatenate([z['Q'][:,[0,1,2]],z['Q'][:,[0,2,3]]])
# 정수리에서 옆가닥 바깥 가장자리를 이웃 가닥 속으로 살짝 묻는다(뒤에서 볼 때 들린 밑면이 검게 비치지 않게)
from collections import Counter as _C
_s0=np.array([n in('옆겉L','옆뒤L','옆겉R','옆뒤R') for n in _n]);_qs=z['Q'][_s0[z['K'][z['Q'][:,0]]]]
_key=lambda i:tuple(np.round(_V[i]*2e4).astype(int));_ed=_C();_vk={}
for q in _qs:
    k=[_key(i) for i in q]
    for i,kk in zip(q,k):_vk.setdefault(kk,set()).add(i)
    for a_,b_ in zip(k,k[1:]+k[:1]):
        if a_!=b_:_ed[tuple(sorted((a_,b_)))]+=1
_bv=sorted({i for e,c in _ed.items() if c==1 for kk in e for i in _vk[kk]}|set(np.where(np.array([n.startswith('옆') and n.endswith('_턱') for n in _n])[z['K']])[0]));_yb=_V[_bv][:,1]
_wd=.0045*ss(1.32,1.36,_yb)*(1-ss(1.417,1.4203,_yb));_rd=un(_V[_bv]-np.array([0,1.0,0]));_V[_bv]=_V[_bv]-_rd*_wd[:,None];print('묻은 가장자리',len(_bv),(_wd>0).sum())
_ou=~np.array([n.endswith('속') or n=='뒷머리' for n in _n])[z['K']];_cw=(.92*ss(1.16,1.36,_V[:,1]))[:,None]*_ou[:,None]
z['N']=un(z['N']*(1-_cw)+un((_V-[0,.90,-.01])*[1.,1.12,1.])*_cw)
np.savez('/tmp/long0.npz',**z)
# fine: 모서리까지 표본을 뽑아 골 사이 실틈이 구멍으로 지워지지 않게
import opt;z=opt.cull(z,nd=700,keep=('뒷머리',.55),fine=True);np.savez('/tmp/long.npz',**z);print('점',len(z['V']),'사각형',len(z['Q']),np.isnan(z['V']).sum(),z['V'].min(0),z['V'].max(0))
