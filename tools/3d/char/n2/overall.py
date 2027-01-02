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
def make():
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
    N=un(N);R['몸']=out(join([sheet(G+N*.0024,N,[wt(x) for x in G.reshape(-1,3)],TH,1)]),TB)
    def ku(q,A,u):   # 줄무늬 눈금(기관사복): 겉면을 따라 잰 가로 거리
        P=U(q['p'],'<i2').reshape(-1,3)/16384.;v=np.asarray(u)[cKDTree(A).query(P)[1]];q['u']=b64(np.round(np.stack([v,0*v],1)*30000),'<i2')
    gx=(G+N*.0054);dl=np.linalg.norm(np.diff(gx,axis=1),axis=2);n_=gx.shape[1]//2;ul=np.concatenate([np.zeros((len(gx),1)),np.cumsum(dl[:,:n_],1)],1);ur=np.concatenate([np.linalg.norm(gx[:,:1]-gx[:,-1:],axis=2),np.linalg.norm(gx[:,:1]-gx[:,-1:],axis=2)+np.cumsum(dl[:,::-1],1)[:,:gx.shape[1]-n_-2]],1)[:,::-1];ku(R['몸'],gx.reshape(-1,3),np.concatenate([ul,ur],1).reshape(-1))
    # 천 겉면(주머니·박음질·단추가 앉는 자리)
    P_=G+N*(.0024+TH);m=2*M;I=np.array([[a*m+i,(a+1)*m+i,(a+1)*m+(i+1)%m,a*m+i,(a+1)*m+(i+1)%m,a*m+(i+1)%m] for a in range(len(G)-1) for i in range(m)]).reshape(-1,3);p=P_.reshape(-1,3)
    if (np.cross(p[I[:,1]]-p[I[:,0]],p[I[:,2]]-p[I[:,0]])*N.reshape(-1,3)[I[:,0]]).sum()<0:I=I[:,::-1]
    w=np.array([wt(x) for x in G.reshape(-1,3)]);jj=np.argsort(-w,1)[:,:4];F_=Tee(dict(p=p.ravel(),n=N.ravel(),i=I.ravel(),j=jj.ravel(),w=np.take_along_axis(w,jj,1).ravel()));F_.g=np.zeros(len(p));F_=exact(O.full(F_))
    # 박음질: 윗선에서 6mm 안쪽
    t=np.gradient(np.stack([c[:,0]*.10,c[:,1]],1),axis=0);t/=np.hypot(*t.T)[:,None];q=c+np.stack([t[:,1]/.10,-t[:,0]],1)*.0062;q=np.stack([gf(q[:,k],1,mode='nearest') for k in(0,1)],1);q=np.vstack([q,(q[1:-1]*[-1,1])[::-1],q[:1]]);X=np.array([cs(*p) for p in q])
    zz=lambda L,w,of,K=TB:ribbon(K,L,w,of,.0011);S_=[zz(X,.0009,.0004,F_)]
    BP=(.0540,.0500);yb=.4500;pts=lambda x0,x1,ya,yb_,n=15:np.array([F_.at(a,b)[0] for a,b in zip(np.linspace(x0,x1,n),np.linspace(ya,yb_,n))])
    P=[patch(F_,0,yb,BP[0]*1.25,BP[1],th=.0030,rd=.16,band=.0085,nu=19)];S_+=[zz(pts(.0120,.0120,yb+.0150,yb-.0225),.0009,.0029,F_)]
    R['주머니']=out(join(P),TB);_p=U(R['주머니']['p'],'<i2').reshape(-1,3)/16384.;ku(R['주머니'],_p,np.abs(_p[:,0]))
    # 멜빵: 가슴받이 모서리 → 어깨 → 등에서 엇갈려 등판으로
    L=[];K=[];B=[];SA=[];SU=[]
    for s in(1,-1):
        ph=np.radians(np.linspace(12,176,60));k=np.linspace(0,1,60);xx=np.interp(k,[0,.16,.36,.52,.64,.78,.92,1],[.0415,.0510,.0740,.0730,.0500,.0080,-.0230,-.0250]);xx=gf(xx,3,mode='nearest');X=cast(T,np.stack([s*xx,np.full(60,.4550),np.full(60,ZC)],1),np.stack([0*ph,np.sin(ph),np.cos(ph)],1));g=~np.isnan(X[:,0]);X=np.stack([np.interp(k,k[g],X[g,j]) for j in range(3)],1)
        X=np.stack([gf(X[:,j],2,mode='nearest') for j in range(3)],1);X=X[(X[:,1]>np.where(X[:,2]>ZC,.4900,.4690))]
        n=len(X);h=np.zeros(n)
        for i,x in enumerate(X):
            f=x[2]>ZC;h[i]=.0012+(TH+.0020)*sm(.5240,.5120,x[1]) if f else .0012+(TH+.0016)*sm(.5020,.4880,x[1])
            if s<0 and not f:h[i]+=.0032*np.exp(-(abs(x[0])/.016)**2)*sm(.50,.51,x[1])
        N_=np.array([T.near(x)[1] for x in X]);N_=np.stack([gf(N_[:,j],2,mode='nearest') for j in range(3)],1);N_=un(N_);tt=un(np.gradient(X,axis=0));b=un(np.cross(tt,N_));w=.0098;row=[]
        for a in(-1,-.93,-.5,0,.5,.93,1):
            r=np.array([(lambda q:q[0])(T.near(x+bb*w*a+nn*.004))+nn*hh for x,nn,bb,hh in zip(X,N_,b,h)]);row.append(np.stack([gf(r[:,j],1.5,mode='nearest') for j in range(3)],1))
        g=np.array(row);SA.append(g.reshape(-1,3));SU.append(np.repeat(np.array([-1,-.93,-.5,0,.5,.93,1])*w,g.shape[1]));L.append(sheet(g,np.repeat(N_[None],7,0),[T.wt(x) for x in g.reshape(-1,3)],.0030))
        # 앞 고리(둥근 네모 테)와 단추
        q,n=TB.at(s*.0445,.4930);n=un(n);ux=un(np.cross([0,1,0],n));uy=np.cross(n,ux);q=q+n*(.0024+TH+.0052);a=np.linspace(0,2*np.pi,29)[:-1];sq=lambda v:np.sign(v)*np.abs(v)**.55;F=np.array([q+ux*.0138*sq(np.cos(t))+uy*.0112*sq(np.sin(t))+uy*.0030 for t in a]);F=np.vstack([F,F[:1]]);rr=pipe(F,.0021,8);K.append(solid(TB,ends(rr,F,.0017),[1]*(len(rr)+0) if False else [1]*len(ends(rr,F,.0017)),wt(q)))
        B.append(solid(TB,disc(q-uy*.0045,n,[(.0062,-.004),(.0066,.0008),(.0054,.0026),(.0024,.0032)],16),[.7,1,1,1],wt(q)))
        for y in(.3840,.3640):   # 옆트임 단추
            q,n=F_.near(cs(s*1.42,y));B.append(solid(F_,disc(q,n,[(.0052,-.002),(.0056,.0008),(.0046,.0022),(.0020,.0028)],14),[.7,1,1,1],wt(q)))
    R['멜빵']=out(join(L),T);ku(R['멜빵'],np.vstack(SA),np.concatenate(SU));R['고리']=out(join(K),TB);R['단추']=out(join(B),TB);R['박음']=out(join(S_),TB);return R
if __name__=='__main__':
    A=make();J_=json.load(open(GJ));J_['one']['멜빵복']=A;T_=mk('긴팔티');A_=armsplit(exact(T_),'긴팔티')[0];J_['one']['기관사복']={'스카프':scarf(T_,A_,.0035,.0005)};json.dump(J_,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print({k:len(U(b['i'],'<u2'))//6 for k,b in A.items()})
