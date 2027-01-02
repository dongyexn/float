"""멜빵 작업복(2027-01-01): 티 위에 입는 가슴받이 바지. 바지는 있는 것을 쓰고 허리 위만 짓는다 — 몸통을 한 바퀴 두르는 한 장(가슴받이~옆구리~높은 등판), 등에서 엇갈리는 멜빵, 고리와 단추, 주머니, 박음질.
   앞치마처럼 체형 보정을 거친 넣어 입은 티(apron_tops.npz '넣')에 맞춘다. 결과: n1game.json one['멜빵복']. 실행: python3 overall.py (onep.py 뒤). 모두 사각형"""
import numpy as np,json,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import onep as O
from onep import *
from apron import cover,legs,exact
from scipy.ndimage import gaussian_filter1d as gf
Y0=.3440;TH=.0034
# 윗선: (앞 0 → 등 π, 높이). 가슴받이 모서리 → 옆구리 → 높은 등판
TOP=np.array([(0,.5080),(.30,.5080),(.545,.5070),(.600,.4940),(.640,.4640),(.760,.4300),(1.00,.4140),(1.40,.4050),(1.80,.4060),(2.16,.4200),(2.42,.4460),(2.60,.4740),(2.70,.4830),(2.85,.4850),(np.pi,.4850)])
# 어부 물바지: 가슴받이가 넓고 옆이 겨드랑이 밑까지 높다
TOPF=np.array([(0,.5120),(.30,.5120),(.60,.5105),(.700,.5010),(.780,.4820),(.900,.4620),(1.10,.4480),(1.40,.4400),(1.80,.4410),(2.16,.4520),(2.42,.4690),(2.60,.4810),(2.70,.4850),(2.85,.4860),(np.pi,.4860)])
def pu(p):   # 바지 줄무늬 눈금(char.js VSG(1)과 같은 식)
    a=np.arctan2(p[...,2]-.096,np.abs(p[...,0])-.0705);t=(p[...,1]-.22)*8;A=[a,np.sin(a),np.sin(2*a),np.sin(3*a)];B=[1+0*a,np.cos(a),np.cos(2*a),np.cos(3*a)];C=[((.072294,-.006414,-.004829,.000572),(-.000266,.001854,-.000057,.000015)),((.002663,-.007608,-.002676,.002122),(.000254,-.001588,-.000141,.000072)),((.008811,-.016489,.004560,-.000831),(.000388,-.000531,.000046,-.000018)),((.006288,-.011676,.004956,-.002271),(.000242,-.000132,.000150,-.000075))]
    return sum(t**k*(sum(c*x for c,x in zip(u,A))+sum(c*x for c,x in zip(v,B))) for k,(u,v) in enumerate(C))
def dress(F_,G,N,wt,R,TB,zz,pts,yb,BP):
    """멜빵 원피스의 라벨과 박음선들"""
    P_=G+N*(.0024+TH);m=G.shape[1];S_=[]   # 허리단은 띠를 두르지 않는다(사용자: 일체형 옷이다): 한 장 위의 박음선 두 줄뿐
    for y in(.3895,.4070):
        q=np.array([[np.interp(y,P_[:,i,1],P_[:,i,0]),y,np.interp(y,P_[:,i,1],P_[:,i,2])] for i in range(m)]);S_.append(zz(np.vstack([q,q[:5]]),.0009,.0002,F_))
    w,h=BP[0]*1.25,BP[1];x0=w/2-.0034;yt,yl=yb+h/2-.0036,yb-h/2+.0038;r=.0060;a=np.linspace(0,np.pi/2,6)
    U_=[(-x0,y) for y in np.linspace(yt,yl+r,12)]+[(-x0+r-r*np.cos(t),yl+r-r*np.sin(t)) for t in a]+[(x,yl) for x in np.linspace(-x0+r,x0-r,16)[1:-1]]+[(x0-r+r*np.sin(t),yl+r-r*np.cos(t)) for t in a]+[(x0,y) for y in np.linspace(yl+r,yt,12)]
    S_.append(zz(np.array([F_.at(*p)[0] for p in U_]),.0009,.0029,F_));S_.append(zz(pts(-x0,x0,yt,yt,22),.0009,.0029,F_))
    for x in(-.0150,-.0126):S_.append(zz(pts(x,x,yt,yl,14),.0008,.0029,F_))
    R['라벨']=out(join([patch(F_,.0215,yb-.0125,.0130,.0098,th=.0042,rd=.10,rt=.10,nu=9,nv=9)]),TB);R['라벨구름']=out(join([emblem(F_,.0215,yb-.0125,.36,th=.0012,of=.0040,iso=1)]),TB);return S_
FL=.0085;OUT=lambda a:sm(.10,.75,np.abs(np.sin(a)))+.45*(1-sm(.10,.75,np.abs(np.sin(a))))*0   # 바지를 벌리는 양과 둘레 몫(가운데 가랑이는 그대로)
# 멜빵 원피스: 반듯한 가슴받이, 옆은 허리단까지 내려온다
TOPD=np.array([(0,.5100),(.30,.5100),(.625,.5090),(.690,.4960),(.755,.4740),(.880,.4470),(1.06,.4310),(1.34,.4200),(1.80,.4190),(2.16,.4240),(2.42,.4480),(2.60,.4740),(2.70,.4830),(2.85,.4850),(np.pi,.4850)])
def make(one=0,fs=0,dr=0):
    """one: 한 벌(기관사복). 허리 위 한 장을 엉덩이 아래까지 늘려 바지 겉에 녹여 넣는다 — 허리에 단이 없다. fs: 어부 물바지(넓은 가슴받이, 넓은 멜빵, 납작한 버클, 큰 주머니). dr: 멜빵 원피스(허리단까지만 내려오고 그 밑은 skirt.py '멜빵 스커트')"""
    Y0=.3830 if dr else .3440;fs=fs or dr;TOP=TOPD if dr else TOPF if fs else globals()['TOP']
    T,TB=cover('넣');T=exact(T);TB=exact(TB);R={};pw=pantw()
    def cs(th,y):
        th=(th+np.pi)%(2*np.pi)-np.pi
        for d in(0,.013,-.013,.03,-.03,.06,-.06,.10,-.10):
            q=cast(TB,np.array([[0,max(y,.3660),ZC]]),np.array([[np.sin(th+d),0,np.cos(th+d)]]))[0]
            if q[0]==q[0]:break
        r=np.hypot(q[0],q[2]-ZC)
        l=legs(th,min(y,.36));l=np.hypot(l[0],l[2]-ZC);b=l-.0022+.0062*sm(Y0,Y0+.012,y)   # 바지 겉에 붙어 시작해 벨트 두께를 넘는다
        if y<.400:r=max(r if y>.366 else 0,b)
        elif y<.428:r=max(r,r+(b-r)*sm(.428,.398,y))
        return np.array([np.sin(th)*r,y,ZC+np.cos(th)*r])
    wt=lambda x:(lambda s:TB.wt(x)*s+pw(x)*(1-s))(sm(.386,.408,x[1]))
    if dr:
        e0,e1=np.eye(27)[:2]   # 허리단은 치마 허리(skirt.py 무게)와 같이 움직인다
        wt=lambda x:(lambda s,k:TB.wt(x)*s+(e0*(1-k)+e1*k)*(1-s))(sm(.398,.430,x[1]),.28*sm(.355,.40,x[1]))
    # 윗선을 길이로 고르게
    d=np.r_[0,np.cumsum(np.hypot(np.diff(TOP[:,0])*.10,np.diff(TOP[:,1])))];u=np.linspace(0,d[-1],400);c=np.stack([np.interp(u,d,TOP[:,k]) for k in(0,1)],1)
    e=np.vstack([c[:0:-1]*[-1,1],c,(c[-2::-1]-[np.pi,0])*[-1,1]+[np.pi,0]]);e=np.stack([gf(e[:,k],7) for k in(0,1)],1)[399:799];d=np.r_[0,np.cumsum(np.hypot(np.diff(e[:,0])*.10,np.diff(e[:,1])))];M=62;u=np.linspace(0,d[-1],M+1);c=np.stack([np.interp(u,d,e[:,k]) for k in(0,1)],1)
    ring=np.vstack([c,(c[1:-1]*[-1,1])[::-1]]);bt=np.arange(2*M)/(2*M)*2*np.pi;bt=np.where(bt>np.pi,bt-2*np.pi,bt);bt=bt*.55+ring[:,0]*.45
    vs=np.r_[0,.012,np.linspace(.05,.95,20),.985,1];G=np.array([[cs(b+(t[0]-b)*v,Y0+(t[1]-Y0)*v) for b,t in zip(bt,ring)] for v in vs])
    ax=np.array([0,0,ZC])
    for _ in range(12):
        H=G.copy();H[1:-1]=(G[:-2]+2*G[1:-1]+G[2:])/4;H=(np.roll(H,1,1)+2*H+np.roll(H,-1,1))/4;r=np.hypot(H[...,0],H[...,2]-ZC);a=np.arctan2(G[...,0],G[...,2]-ZC);G=np.stack([np.sin(a)*r,G[...,1],ZC+np.cos(a)*r],-1)   # 반지름만 고른다
    for row in G:
        for i,x in enumerate(row):
            if x[1]<.372:continue
            q,n=TB.near(x);n=n*np.sign(n@(x-[0,x[1],ZC])+1e-9);h=(x-q)@n;row[i]=x+n*(max(h,.0004)*(1-(g:=sm(.396,.409,x[1])*(1-sm(.30,.80,abs(x[2]-ZC)/np.hypot(x[0],x[2]-ZC)))))+.0004*g-h)   # 옆구리는 벨트 위에서 티에 붙고, 앞뒤는 곧게 떨어진다
    for _ in range(2):G[1:-1]=(G[:-2]+2*G[1:-1]+G[2:])/4
    N=un(np.stack([G[...,0],0*G[...,0],(G[...,2]-ZC)],-1));n2=np.array([[TB.near(x)[1] for x in r] for r in G]);s=sm(.372,.395,G[...,1])[...,None];N=N*(1-s)+n2*s
    for _ in range(6):N[1:-1]=(N[:-2]+2*N[1:-1]+N[2:])/4;N=(np.roll(N,1,1)+2*N+np.roll(N,-1,1))/4
    N=un(N)
    if dr:   # 한 장으로 이어지게: 아래쪽은 치마와 같은 단면을 그대로 따른다
        from skirt import sec,SK
        q_=SK['멜빵 스커트'];t_=np.linspace(0,2*np.pi,721);S,C=np.sin(t_),np.cos(t_);A_=np.arctan2(G[...,0],G[...,2]-ZC);rs=np.zeros(A_.shape)
        for idx in np.ndindex(A_.shape):
            y=float(G[idx][1])
            if y>.436:continue
            hx,F,B=[float(v) for v in sec(q_,np.array(y))];zc,b_=(F+B)/2,(F-B)/2;e=2.55-.30*float(sm(.33,.24,y));r=(np.abs(S/hx)**e+np.abs(C/b_)**e)**(-1/e);x,z=r*S,zc+r*C-ZC;an=np.arctan2(x,z);o=np.argsort(an);rs[idx]=np.interp(A_[idx],an[o],np.hypot(x,z)[o],period=2*np.pi)
        k=sm(.434,.400,G[...,1]);r0=np.hypot(G[...,0],G[...,2]-ZC);r1=r0*(1-k)+(rs+.0005-.0024-TH)*k;G=np.stack([np.sin(A_)*r1,G[...,1],ZC+np.cos(A_)*r1],-1);n2=un(np.stack([np.sin(A_),0*A_+.12,np.cos(A_)],-1))
    R['몸']=out(join([sheet(G+N*.0024,N,[wt(x) for x in G.reshape(-1,3)],TH,1)]),TB)
    def ku(q,A,u):   # 줄무늬 눈금(기관사복): 겉면을 따라 잰 가로 거리
        P=U(q['p'],'<i2').reshape(-1,3)/16384.;v=np.asarray(u)[cKDTree(A).query(P)[1]];q['u']=b64(np.round(np.stack([v,0*v],1)*30000),'<i2')
    gx=(G+N*.0054);dl=np.linalg.norm(np.diff(gx,axis=1),axis=2);n_=gx.shape[1]//2;ul=np.concatenate([np.zeros((len(gx),1)),np.cumsum(dl[:,:n_],1)],1);ur=np.concatenate([np.linalg.norm(gx[:,:1]-gx[:,-1:],axis=2),np.linalg.norm(gx[:,:1]-gx[:,-1:],axis=2)+np.cumsum(dl[:,::-1],1)[:,:gx.shape[1]-n_-2]],1)[:,::-1];ku(R['몸'],gx.reshape(-1,3),np.concatenate([ul,ur],1).reshape(-1))
    if one:
        q=J['n2']['pants']['jeans'];p=U(q['p'],'<i2').reshape(-1,3)/65536.;I_=U(q['i'],'<u2').reshape(-1,3);p=np.vstack([p,p*[-1,1,1]]);I_=np.vstack([I_,I_[:,[0,2,1]]+len(p)//2]);PT=Tee(dict(p=p.ravel(),n=np.zeros(p.size),i=I_.ravel(),j=np.zeros(len(p)*4,int),w=np.tile([1.,0,0,0],len(p))))
        g0=G[0]+N[0]*.0024;an=np.arctan2(g0[:,0],g0[:,2]-ZC);r0=np.hypot(g0[:,0],g0[:,2]-ZC);X=[];ys=np.linspace(.2780,Y0,14)[:-1];d_=np.stack([np.sin(an),0*an,np.cos(an)],1)
        for y in ys:
            h=cast(PT,np.stack([0*an,0*an+y,0*an+ZC],1),d_);r=np.hypot(h[:,0],h[:,2]-ZC);ok=~np.isnan(r);r=np.interp(np.arange(len(r)),np.flatnonzero(ok),r[ok]);X.append(r)
        X=np.array(X);b0=np.hypot(*[(c_:=cast(PT,np.stack([0*an,0*an+Y0-.004,0*an+ZC],1),d_))[:,0],c_[:,2]-ZC]);b0=np.where(np.isnan(b0),r0-.004,b0);e0=r0-b0;print('허리 단차',e0.min().round(4),e0.max().round(4))
        L_=np.stack([np.sin(an)*X,np.repeat(ys[:,None],len(an),1),ZC+np.cos(an)*X],-1);XP=X.copy();n0=len(ys);G=np.concatenate([L_,G+N*.0024]);N=np.concatenate([np.repeat(un(np.stack([np.sin(an),0*an,np.cos(an)],1))[None],len(ys),0),N])
        # 옆선: 엉덩이(YH)에서 밑으로 기울기를 바꾸지 않고 곧게 내려가 벌린 바지(char.js flareG와 같은 FL)에 닿는다 — 허리께가 들어가는 굴곡 금지(사용자)
        YH,YL=(.4340 if fs else .4000),float(ys[0]);A_=np.arctan2(G[...,0],G[...,2]-ZC);R_=np.hypot(G[...,0],G[...,2]-ZC);tt=np.linspace(-np.pi,np.pi,181);rh=[]
        for i in range(G.shape[1]):
            o=np.argsort(G[:,i,1]);rh.append((np.interp(YH,G[o,i,1],A_[o,i]),np.interp(YH,G[o,i,1],R_[o,i])))
        rh=np.array(sorted(rh));rH=gf(np.interp(tt,rh[:,0],rh[:,1],period=2*np.pi),4,mode='wrap')
        # 벌린 바지(char.js flareG와 같은 식). 허리 위 한 장이 덮는 .300 위쪽 바지는 게임에서 그리지 않는다
        nn=U(q['n'],'i1').reshape(-1,3)/127.;nn=np.vstack([nn,nn*[-1,1,1]]);x,z=p[:,0],p[:,2]-ZC;sx=np.where(x<0,-1.,1.);dx=x-sx*.040;dl=np.hypot(dx,z)+1e-9;c_=(nn[:,0]*dx+nn[:,2]*z)/dl/(np.hypot(nn[:,0],nn[:,2])+1e-9);h_=np.where(c_<-.2,-1.,1.);w_=FL*sm(.100,.75,np.abs(x)/(np.hypot(x,z)+1e-9))*np.where((p[:,1]>.235)|(dx*sx>-.012),1.,0.);p2=p.copy();p2[:,0]+=dx/dl*w_;p2[:,2]+=z/dl*w_
        PF=Tee(dict(p=p2.ravel(),n=np.zeros(p.size),i=I_.ravel(),j=np.zeros(len(p)*4,int),w=np.tile([1.,0,0,0],len(p))))
        yt=np.linspace(.2700,.3000,8);TX=[]
        for y in yt:h=cast(PF,np.stack([0*tt,0*tt+y,0*tt+ZC],1),np.stack([np.sin(tt),0*tt,np.cos(tt)],1));r=np.hypot(h[:,0],h[:,2]-ZC);ok=~np.isnan(r);TX.append(np.interp(tt,tt[ok],r[ok],period=2*np.pi))
        from scipy.interpolate import RegularGridInterpolator as RG
        fx=RG((yt,tt),np.array(TX),bounds_error=False,fill_value=None);y_=G[...,1];xp=fx(np.stack([np.clip(y_,.27,.30),A_],-1));rE=gf(fx(np.stack([0*tt+YL,tt],1)),1,mode='wrap')
        q_=np.clip((YH-y_)/(YH-YL),0,None);r2=np.interp(A_,tt,rH);r2=r2+(np.interp(A_,tt,rE)-r2)*q_;t=sm(.3040,.2860,y_);r2=r2*(1-t)+np.maximum(r2,xp)*t;r2=r2+.0003+.0010*sm(.2880,.3120,y_)-.0017*sm(.2835,.2780,y_)   # 이음 자리는 바지와 단차 없이
        k=sm(YH+.004,YH-.010,y_);r2=R_*(1-k)+r2*k;G=np.stack([np.sin(A_)*r2,y_,ZC+np.cos(A_)*r2],-1)-N*(TH-.0024)*k[...,None]
        s_=sheet(G-N*.0024,N,[wt(x) for x in G.reshape(-1,3)],TH,1);k_=np.array(s_[3]);k_[:3*G.shape[1]]=1;b_=join([(*s_[:3],list(k_))]);pn=U(q['n'],'i1').reshape(-1,3)/127.;pn=np.vstack([pn,pn*[-1,1,1]]);bp=np.array(b_['p']).reshape(-1,3);bn=np.array(b_['n']).reshape(-1,3);dd,jj_=cKDTree(p).query(bp,6);ww=1/(dd+.002)**2;pn=un((pn[jj_]*ww[...,None]).sum(1));t=(1-sm(.300,.350,bp[:,1]))[:,None];b_['n']=un(bn*(1-t)+pn*t).ravel().tolist()   # 이음 자리의 빛을 바지와 맞춘다
        R['몸']=out(b_,TB);G=G-N*.0024
        gx=G+N*.0054;gs=G+N*.0010;dd,jj_=cKDTree(p2).query(gs[:n0].reshape(-1,3),5);ww=1/(dd+.001)**2;F=pu(gs);F[:n0]=pu(gs[:n0]-(((p2-p)[jj_]*ww[...,None]).sum(1)/ww.sum(1)[:,None]).reshape(gs[:n0].shape))   # 벌리기 전 자리로 되돌려 눈금을 읽는다
        iu=4;ab=np.abs(np.arctan2(gs[iu,:,0],gs[iu,:,2]-ZC));o=np.argsort(ab);F[iu:]=np.interp(np.abs(np.arctan2(gs[iu:,:,0],gs[iu:,:,2]-ZC)),ab[o],F[iu][o])   # 그 위로는 같은 각에서 곧게 올린다
        dl=np.linalg.norm(np.diff(gx,axis=1),axis=2);n_=gx.shape[1]//2;al=np.concatenate([np.zeros((len(gx),1)),np.cumsum(dl[:,:n_],1)],1);z_=np.linalg.norm(gx[:,:1]-gx[:,-1:],axis=2);ar=np.concatenate([z_,z_+np.cumsum(dl[:,::-1],1)[:,:gx.shape[1]-n_-2]],1)[:,::-1];al=np.concatenate([al,ar],1)
        i_=6;c_=np.polyfit(al[i_,:n_//2],F[i_,:n_//2],1);print('줄 눈금 기울기',c_.round(4));u=c_[1]+np.sign(c_[0])*al;t=sm(.282,.440,gx[...,1]);u=F*(1-t)+u*t;ku(R['몸'],gx.reshape(-1,3),u.reshape(-1));UC=c_
    # 천 겉면(주머니·박음질·단추가 앉는 자리)
    P_=G+N*(.0024+TH);m=2*M;I=np.array([[a*m+i,(a+1)*m+i,(a+1)*m+(i+1)%m,a*m+i,(a+1)*m+(i+1)%m,a*m+(i+1)%m] for a in range(len(G)-1) for i in range(m)]).reshape(-1,3);p=P_.reshape(-1,3)
    if (np.cross(p[I[:,1]]-p[I[:,0]],p[I[:,2]]-p[I[:,0]])*N.reshape(-1,3)[I[:,0]]).sum()<0:I=I[:,::-1]
    w=np.array([wt(x) for x in G.reshape(-1,3)]);jj=np.argsort(-w,1)[:,:4];F_=Tee(dict(p=p.ravel(),n=N.ravel(),i=I.ravel(),j=jj.ravel(),w=np.take_along_axis(w,jj,1).ravel()));F_.g=np.zeros(len(p));F_=exact(O.full(F_))
    # 박음질: 윗선에서 6mm 안쪽
    t=np.gradient(np.stack([c[:,0]*.10,c[:,1]],1),axis=0);t/=np.hypot(*t.T)[:,None];q=c+np.stack([t[:,1]/.10,-t[:,0]],1)*.0062;q=np.stack([gf(q[:,k],1,mode='nearest') for k in(0,1)],1);q=np.vstack([q,(q[1:-1]*[-1,1])[::-1],q[:5 if dr else 1]]);X=np.array([cs(*p) for p in q])
    zz=lambda L,w,of,K=TB:ribbon(K,L,w,of,.0011);S_=[zz(X,.0009 if dr else .0020 if fs else .0009,.0004,F_)]
    BP=(.0700,.0440) if fs else (.0540,.0500);yb=.4480 if fs else .4500;pts=lambda x0,x1,ya,yb_,n=15:np.array([F_.at(a,b)[0] for a,b in zip(np.linspace(x0,x1,n),np.linspace(ya,yb_,n))])
    if dr:BP,yb=(.0610,.0500),.4570
    P=[patch(F_,0,yb,BP[0]*1.25,BP[1],th=.0030,rd=.16,band=.0085,nu=19)];S_+=dress(F_,G,N,wt,R,TB,zz,pts,yb,BP) if dr else [] if fs else [zz(pts(.0120,.0120,yb+.0150,yb-.0225),.0009,.0029,F_)]
    R['주머니']=out(join(P),TB);_p=U(R['주머니']['p'],'<i2').reshape(-1,3)/16384.;ku(R['주머니'],_p,(UC[1]+np.sign(UC[0])*np.abs(_p[:,0])) if one else np.abs(_p[:,0]))
    # 멜빵: 가슴받이 모서리 → 어깨 → 등에서 엇갈려 등판으로
    L=[];K=[];B=[];SA=[];SU=[]
    for s in(1,-1):
        ph=np.radians(np.linspace(12,176,60));k=np.linspace(0,1,60);xx=np.interp(k,[0,.16,.36,.52,.64,.78,.92,1],[.0550,.0610,.0760,.0730,.0500,.0080,-.0230,-.0250] if dr else [.0415,.0510,.0740,.0730,.0500,.0080,-.0230,-.0250]);xx=gf(xx,3,mode='nearest');X=cast(T,np.stack([s*xx,np.full(60,.4550),np.full(60,ZC)],1),np.stack([0*ph,np.sin(ph),np.cos(ph)],1));g=~np.isnan(X[:,0]);X=np.stack([np.interp(k,k[g],X[g,j]) for j in range(3)],1)
        X=np.stack([gf(X[:,j],2,mode='nearest') for j in range(3)],1);X=X[(X[:,1]>np.where(X[:,2]>ZC,.4900,.4690))]
        n=len(X);h=np.zeros(n)
        for i,x in enumerate(X):
            f=x[2]>ZC;h[i]=.0012+(TH+.0020)*sm(.5240,.5120,x[1]) if f else .0012+(TH+.0016)*sm(.5020,.4880,x[1])
            if s<0 and not f:h[i]+=.0032*np.exp(-(abs(x[0])/.016)**2)*sm(.50,.51,x[1])
        N_=np.array([T.near(x)[1] for x in X]);N_=np.stack([gf(N_[:,j],2,mode='nearest') for j in range(3)],1);N_=un(N_);tt=un(np.gradient(X,axis=0));b=un(np.cross(tt,N_));w=.0130 if dr else .0118 if fs else .0098;row=[]
        for a in(-1,-.93,-.5,0,.5,.93,1):
            r=np.array([(lambda q:q[0])(T.near(x+bb*w*a+nn*.004))+nn*hh for x,nn,bb,hh in zip(X,N_,b,h)]);row.append(np.stack([gf(r[:,j],1.5,mode='nearest') for j in range(3)],1))
        g=np.array(row);SA.append(g.reshape(-1,3));SU.append(np.repeat(np.array([-1,-.93,-.5,0,.5,.93,1])*w,g.shape[1]));L.append(sheet(g,np.repeat(N_[None],7,0),[T.wt(x) for x in g.reshape(-1,3)],.0030))
        # 앞 고리(둥근 네모 테)와 단추
        if dr:   # 납작한 플라스틱 버클: 모서리가 선 판 하나와 그 위의 물림쇠
            for dy,hw,hh,t0,sh in((-.0010,.0150,.0098,.0006,1.),(.0125,.0118,.0036,.0004,.86),(-.0010,.0098,.0016,.0030,.62)):
                q,n=TB.at(s*.0565,.5010+dy);n=un(n);ux=un(np.cross([0,1,0],n));uy=np.cross(n,ux);q=q+n*(.0024+TH+.0030+t0);a=np.linspace(0,2*np.pi,41)[:-1];sq=lambda v:np.sign(v)*np.abs(v)**.30;B.append(solid(TB,[q+n*h+ux*(hw*e)*sq(np.cos(a))[:,None]+uy*(hh-hw*(1-e))*sq(np.sin(a))[:,None] for e,h in((1.,-.0040),(1.,.0012),(.96,.0020),(.80,.0021))],[.75*sh,sh,sh,sh],wt(q)))
            continue
        if fs:   # 플라스틱 버클: 둥근 네모 판 둘(위는 끈을 물고, 아래는 가슴받이에 붙는다)
            for dy,hw,hh,kk in((.0095,.0138,.0060,1.),(-.0035,.0120,.0078,.86)):
                q,n=TB.at(s*.0450,.4985+dy);n=un(n);ux=un(np.cross([0,1,0],n));uy=np.cross(n,ux);q=q+n*(.0024+TH+(.0042 if dy>0 else .0006));a=np.linspace(0,2*np.pi,33)[:-1];sq=lambda v:np.sign(v)*np.abs(v)**.5
                B.append(solid(TB,[q+n*h+np.cos(0)*(ux*(hw*e)*sq(np.cos(a))[:,None]+uy*(hh*e+(e-1)*.004)*sq(np.sin(a))[:,None]) for e,h in((.96,-.002),(1.,.0004),(1.,.0024),(.93,.0034),(.55,.0037))],[.8,1,1,1,1] if kk==1 else [.7,.86,.86,.86,.86],wt(q)))
            continue
        q,n=TB.at(s*.0445,.4930);n=un(n);ux=un(np.cross([0,1,0],n));uy=np.cross(n,ux);q=q+n*(.0024+TH+.0052);a=np.linspace(0,2*np.pi,29)[:-1];sq=lambda v:np.sign(v)*np.abs(v)**.55;F=np.array([q+ux*.0138*sq(np.cos(t))+uy*.0112*sq(np.sin(t))+uy*.0030 for t in a]);F=np.vstack([F,F[:1]]);rr=pipe(F,.0021,8);K.append(solid(TB,ends(rr,F,.0017),[1]*(len(rr)+0) if False else [1]*len(ends(rr,F,.0017)),wt(q)))
        B.append(solid(TB,disc(q-uy*.0045,n,[(.0062,-.004),(.0066,.0008),(.0054,.0026),(.0024,.0032)],16),[.7,1,1,1],wt(q)))
        for y in(.3840,.3640):   # 옆트임 단추
            q,n=F_.near(cs(s*1.42,y));B.append(solid(F_,disc(q,n,[(.0052,-.002),(.0056,.0008),(.0046,.0022),(.0020,.0028)],14),[.7,1,1,1],wt(q)))
    R['멜빵']=out(join(L),T);ku(R['멜빵'],np.vstack(SA),np.concatenate(SU));R.update({} if fs else {'고리':out(join(K),TB)});R['버클' if dr else '단추']=out(join(B),TB);R['박음']=out(join(S_),TB);return R
if __name__=='__main__':
    A=make(1);J_=json.load(open(GJ));J_['one']['멜빵복']=A;T_=mk('긴팔티');A_=armsplit(exact(T_),'긴팔티')[0];J_['one']['어부복']=make(1,1);J_['one']['멜빵원피스']=make(0,0,1);J_['one']['기관사복']={'스카프':scarf(T_,A_,.0035,.0005)};json.dump(J_,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print({k:len(U(b['i'],'<u2'))//6 for k,b in A.items()})
