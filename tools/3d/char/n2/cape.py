"""마법사 망토(펫과 커플, 2027-01-01): 어깨를 덮는 케이프 깃 + 등 뒤로 떨어지는 자락. 겉옷마다 그 겉면 밖에 짓는다. 팔 무게는 받지 않고 등뼈·골반·다리를 장삼 등판에서 물려받는다.
   결과: n1game.json tie['망토|겉옷/자락'|'/단'|'/깃'|'/깃단'|'/별'|'/브로치']. 실행: python3 cape.py (lei.py와 같은 때)"""
import beads as B,onep as O
from beads import *
from scipy.ndimage import gaussian_filter as GF
SET={'':[''],'오버':['오버','니트'],'겉':['바시티','데님','블레이저','가운','숏패딩']}   # 겉옷끼리는 한 벌로 같이 쓴다(자락에 가려 차이가 안 보인다)
ARM=[5,6,7,8,9,10,11,12,23,24,25,26]
class FT:
    def __init__(s,P):s.P=P;s.ga=lambda x:0.
def shell(G,H,W,K):
    """바깥 격자 G와 안 격자 H를 둘레에서 이은 천"""
    n,m=G.shape[:2];P=np.vstack([G.reshape(-1,3),H.reshape(-1,3)]);o=n*m;Q=[[a*m+i,(a+1)*m+i,(a+1)*m+i+1,a*m+i+1] for a in range(n-1) for i in range(m-1)];Q+=[[o+v for v in q[::-1]] for q in Q]
    rim=[i for i in range(m)]+[a*m+m-1 for a in range(1,n)]+[(n-1)*m+i for i in range(m-2,-1,-1)]+[a*m for a in range(n-2,0,-1)];Q+=[[a,b,b+o,a+o] for a,b in zip(rim,rim[1:]+rim[:1])];Q=np.array(Q)
    f=lambda q:np.einsum('ij,ij->i',np.cross(P[q[:,2]]-P[q[:,0]],P[q[:,3]]-P[q[:,1]]),P[q].mean(1)-P.mean(0)).sum()
    if f(Q)<0:Q=Q[:,::-1]
    return P,Q.tolist(),list(np.vstack([W,W])),list(np.r_[K.ravel(),K.ravel()*.72])
def star(c,n,r,w,up=(0,1.,0),th=.0026):
    n=un(n);u=un(np.cross(up,n));v=np.cross(n,u);a=np.arange(20)/20*2*np.pi;q=np.where(np.arange(20)%4==0,1,np.where(np.arange(20)%4==2,.50,.72));L=[np.stack([c+n*h+(u*np.sin(t)+v*np.cos(t))*r*s*k for t,s in zip(a,q)]) for k,h in((.97,-.0015),(1,th*.5),(.88,th),(.05,th*1.25))]
    P=np.vstack(L);Q=[[i*20+j,i*20+(j+1)%20,(i+1)*20+(j+1)%20,(i+1)*20+j] for i in range(3) for j in range(20)];f=Q[20];
    if np.cross(P[f[2]]-P[f[0]],P[f[3]]-P[f[1]])@(P[f].mean(0)-c)<0:Q=[q[::-1] for q in Q]
    return P,Q,[w]*80,[.8]*20+[1]*60
def cape(o):
    P,N,W=[np.vstack(l) for l in zip(*[cov(q) for q in SET[o]])];T=cKDTree(P);R={};kp=lambda *L:O.out(O.join(list(L)),FT(P))
    PJ,NJ,WJ=outer('장삼');b=(WJ[:,ARM].sum(1)<.25)&(PJ[:,2]<ZC);PJ,WJ=PJ[b],WJ[b].copy();WJ[:,ARM]=0;WJ/=WJ.sum(1)[:,None];TJ=cKDTree(PJ[:,:2])
    def wj(p):d,j=TJ.query([p[0]*.72,max(p[1],.10)],12);w=1/(d+.008)**2;return (WJ[j]*w[:,None]).sum(0)/w.sum()
    def ws(p,k=12):d,j=T.query(p,k);w=1/(d+.008)**2;x=(W[j]*w[:,None]).sum(0)/w.sum();return x
    # 깃: 안쪽 고리(목)와 바깥 고리(어깨). 방향마다 겉면을 재서 얹는다
    def loopof(L):B.LN=L;B.RB=.0040;X=B.line(P,129);return X
    IN=[((0,.5860,.19),(0,.25,.97)),((.0240,.5910,.18),(.02,.30,.95)),((.0440,.5990,.160),(.10,.60,.79)),((.0560,.6080,.130),(.14,.90,.40)),((.0610,.6120,.100),(.16,.98,0)),((.0560,.6130,.066),(.14,.90,-.40)),((.0380,.6120,.040),(.10,.70,-.70)),((.0180,.6100,.028),(.04,.6,-.8)),((0,.6090,.026),(0,.56,-.83))]
    OU=[((0,.5330,.21),(0,0,1)),((.0330,.5350,.21),(0,.03,1)),((.0640,.5450,.20),(.04,.10,.99)),((.0900,.5640,.180),(.16,.38,.91)),((.1080,.5830,.145),(.34,.80,.50)),((.1150,.5900,.100),(.40,.92,0)),((.1060,.5860,.056),(.32,.76,-.57)),((.0820,.5700,.024),(.18,.40,-.90)),((.0440,.5560,.004),(.06,.16,-.98)),((0,.5510,.000),(0,.12,-.99))]
    A,C=loopof(IN),loopof(OU);tt=np.linspace(0,1,9);m=len(A)
    def closed(X):return X
    G=np.array([A*(1-t)+C*t for t in tt]);n=np.zeros_like(G)
    for _ in range(2):
        for i in range(len(tt)):
            d,j=T.query(G[i],10);q=(N[j]*(1/(d+.005)**2)[...,None]).sum(1);n[i]=un(q);h=((P[j]-G[i][:,None])*n[i][:,None]).sum(2).max(1);h=np.maximum(h+.0050,0);h=np.convolve(np.r_[h[-7:-1],h,h[1:7]],np.ones(9)/9,'same')[6:-6];G[i]+=n[i]*h[:,None]
    for _ in range(6):G[1:-1]=(G[:-2]+2*G[1:-1]+G[2:])/4;G[:,1:-1]=(G[:,:-2]+2*G[:,1:-1]+G[:,2:])/4
    n=np.array([un(np.cross(np.gradient(g,axis=0),np.gradient(G,axis=0)[i])) for i,g in enumerate(G)]);s=np.sign((n*un(G-[0,.50,ZC])).sum(2).mean());n*=s
    ph=np.linspace(0,2*np.pi,m);G+=n*(.0022+.0030*np.sin(np.pi*tt)[:,None,None]**1)+n*(.0016*np.cos(ph*16)*1)[None,:,None]*tt[:,None,None]**2
    wt=np.array([ws(p) for p in G.reshape(-1,3)]);wt[:,ARM]*=.55;wt/=wt.sum(1)[:,None]
    th=.0042;K=np.ones(G.shape[:2])*(1-.10*(1-np.cos(ph*16))[None,:]/2*tt[:,None]**2);R['깃']=kp(shell(G,G-n*th,wt,K))
    def tube(X,r,w,k=6,sq=1.):
        t=un(np.gradient(X,axis=0));up=un(np.cross(t,np.roll(t,1,1)+[.1,.2,.3]));L=[];u=up[0]
        for x,q in zip(X,t):u=un(u-q*(u@q));v=np.cross(q,u);a=np.arange(k)/k*2*np.pi;L.append(x+(np.cos(a)[:,None]*u+np.sin(a)[:,None]*v)*r)
        Pn=np.vstack(L);Q=[[i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j] for i in range(len(X)-1) for j in range(k)];Q+=[[e+z for z in q] for e in(0,(len(X)-1)*k) for q in [[i,i+1,k-2-i,k-1-i] for i in range(k//2-1)]];f=Q[0]
        if np.cross(Pn[f[2]]-Pn[f[0]],Pn[f[3]]-Pn[f[1]])@(Pn[f].mean(0)-X[0])<0:Q=[q[::-1] for q in Q]
        return Pn,Q,list(np.repeat(w,k,0)),[1.]*len(Pn)
    e=G[-1]-n[-1]*th/2;R['깃단']=kp(tube(e,.0042,wt.reshape(len(tt),m,-1)[-1]),tube(G[0]-n[0]*th/2,.0042,wt.reshape(len(tt),m,-1)[0]))
    # 자락: 뒤 어깨에서 종아리까지. 행마다 등에서 가장 뒤로 나온 자리보다 밖, 내려가며 다시 붙지 않는다
    nv,nu=38,49;us=np.linspace(-1,1,nu);vs=np.linspace(0,1,nv);X=np.zeros((nv,nu,3))
    hw=np.interp(vs,[0,.12,.3,.6,1],[.086,.118,.146,.176,.208])
    low=G[5]                         # 깃 밑에 숨는 첫 줄
    bk=low[low[:,2]<.115];bk=bk[np.argsort(bk[:,0])]
    for i,v in enumerate(vs):
        x=us*hw[i];yt=np.interp(us*.104,bk[:,0],bk[:,1]);y=yt*(1-v)+.1150*v+.012*v*us**2;zt=np.interp(us*.104,bk[:,0],bk[:,2]);z=np.zeros(nu)
        for k in range(nu):
            m_=(np.hypot(P[:,0]-x[k],P[:,1]-y[k])<.020);z[k]=P[m_,2].min() if m_.any() else np.nan
        g=np.isnan(z);z[g]=.060 if g.all() else np.interp(us[g],us[~g],z[~g]);z=np.minimum(z,.055)-.0075-.030*v;X[i]=np.stack([x,y,z],1);X[i,:,2]=np.minimum(z,zt+.01) if v<.06 else z
        if i==0:X[i,:,2]=zt;X[i,:,0]=us*.104
    Z=X[:,:,2];Z[:]=(Z+Z[:,::-1])/2
    for i in range(2,nv):Z[i]=np.minimum(Z[i],Z[i-1]+.0006)
    Z0=Z.copy();Z[2:]=np.minimum(GF(Z,(4,3))[2:],Z0[2:]+.0015);Z[1]=(Z[0]+Z[2])/2
    fo=np.clip((vs-.10)/.9,0,1)[:,None]**1.1;w_=us*np.pi*3.5;Z-=fo*.0170*(.5+.5*np.cos(w_*2))[None]*1.;X[:,:,0]+=fo*.0040*np.sin(w_*2)[None];Z+=fo*.030*np.abs(us)[None]**4
    X[-1,:,1]+=.0;nx=un(np.cross(np.gradient(X,axis=1),np.gradient(X,axis=0)));nx*=np.sign(-nx[:,:,2].mean());wt=np.array([wj(p) for p in X.reshape(-1,3)]);a=np.clip((vs-.02)/.16,0,1);tw=np.array([ws(p) for p in X[:9].reshape(-1,3)]);tw[:,ARM]*=.2;tw/=tw.sum(1)[:,None];a_=np.repeat(a[:9],nu)[:,None];wt[:9*nu]=wt[:9*nu]*a_+tw*(1-a_)
    wt=GF(wt.reshape(nv,nu,-1),(2,2,0)).reshape(-1,wt.shape[1]);K=1-.20*fo*(.5-.5*np.cos(w_*2))[None];R['자락']=kp(shell(X,X-nx*.0040,wt,K))
    Wg=wt.reshape(nv,nu,-1);ed=np.vstack([X[3:,0],X[-1,1:-1],X[3:][::-1,-1]]);en=np.vstack([nx[3:,0],nx[-1,1:-1],nx[3:][::-1,-1]]);R['단']=kp(tube(ed-en*.0020,.0044,np.vstack([Wg[3:,0],Wg[-1,1:-1],Wg[3:][::-1,-1]])))
    S=[]
    for u,v,r in((-.30,.26,.0150),(.34,.34,.0125),(-.02,.44,.0165),(-.55,.50,.0120),(.58,.56,.0155),(-.28,.66,.0140),(.20,.70,.0125),(-.66,.80,.0155),(.52,.86,.0130),(-.06,.88,.0150)):
        i,j=int(round(v*(nv-1))),int(round((u+1)/2*(nu-1)));S.append(star(X[i,j]+nx[i,j]*.0012,nx[i,j],r,Wg[i,j]))
    for p,r in((.10,.0085),(.20,.0070),(.31,.0085),(.42,.0065)):
        for s in(p,1-p):j=int(s*(m-1));S.append(star(G[5,j]+n[5,j]*.0008,n[5,j],r,wt[0]*0+ws(G[5,j]),th=.0018))
    R['별']=kp(*S);c=(G[6,0]+G[6,-1])/2;q=un(n[6,0]*[0,1,1]);R['브로치']=kp(star(c+q*.0030,q,.0240,ws(c),th=.0085));return R
if __name__=='__main__':
    B.J=json.load(open(GJ));R={};sv=(B.LN,B.RB)
    for o in SET:
        q=cape(o)
        for k,v in q.items():R['망토'+('|'+o if o else '')+'/'+k]=v
        print(o or '윗옷',{k:len(U(v['p'],'<i2'))//3 for k,v in q.items()})
    G=json.load(open(GJ));[G['tie'].pop(k) for k in list(G['tie']) if k.startswith('망토')];G['tie'].update(R);json.dump(G,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print(len(json.dumps(R))//1000,'KB')
