"""마법사 망토(펫과 커플, 2027-01-01): 어깨를 덮는 케이프 깃 + 등 뒤로 떨어지는 자락. 겉옷마다 그 겉면 밖에 짓는다. 팔 무게는 받지 않고 등뼈·골반·다리를 장삼 등판에서 물려받는다.
   결과: n1game.json tie['망토|겉옷/자락'|'/단'|'/깃'|'/깃단'|'/별'|'/브로치']. 실행: python3 cape.py (lei.py와 같은 때)"""
import beads as B,onep as O
from beads import *
from scipy.ndimage import gaussian_filter as GF
SET={'':[''],'오버':['오버','니트'],'겉':['','바시티','데님','블레이저','가운','숏패딩']}   # 겉옷끼리는 한 벌로 같이 쓴다(자락에 가려 차이가 안 보인다)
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
def tube(X,r,w,k=6,closed=False):
    X=np.asarray(X,float);n=len(X);t=un(np.roll(X,-1,0)-np.roll(X,1,0)) if closed else un(np.gradient(X,axis=0));u=un(np.cross(t[0],[.13,.9,.31]));L=[];r=np.broadcast_to(r,n)
    for x,q,R in zip(X,t,r):u=un(u-q*(u@q));v=np.cross(q,u);a=np.arange(k)/k*2*np.pi;L.append(x+(np.cos(a)[:,None]*u+np.sin(a)[:,None]*v)*R)
    P=np.vstack(L);Q=[[i*k+j,i*k+(j+1)%k,((i+1)%n)*k+(j+1)%k,((i+1)%n)*k+j] for i in range(n if closed else n-1) for j in range(k)]
    if not closed:Q+=[[e+z for z in (q if e else q[::-1])] for e in(0,(n-1)*k) for q in [[i,i+1,k-2-i,k-1-i] for i in range(k//2-1)]]
    f=Q[0]
    if np.cross(P[f[2]]-P[f[0]],P[f[3]]-P[f[1]])@(P[f].mean(0)-X[:2].mean(0))<0:Q=[q[::-1] for q in Q]
    w=np.broadcast_to(w,(n,np.shape(w)[-1]));return P,Q,list(np.repeat(w,k,0)),[1.]*len(P)
def cr(P,t):
    """Catmull-Rom: P[k][...] 를 t(0~len-1)에서"""
    P=np.asarray(P);n=len(P);k=np.clip(t.astype(int),0,n-2);f=(t-k).reshape((-1,)+(1,)*(P.ndim-1));g=lambda i:P[np.clip(i,0,n-1)];a,b,c,d=g(k-1),g(k),g(k+1),g(k+2);return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3)
def cape(o):
    """한 장의 망토(2027-01-01 사용자: 목과 한 몸, 엉덩이 굴곡 없이): 목 둘레에서 잡힌 주름이 어깨를 넘어 밑단까지 곧게 떨어진다. 접은 깃을 달고 앞은 끈으로 묶는다"""
    P,N,W=[np.vstack(l) for l in zip(*[cov(q) for q in SET[o]])];T=cKDTree(P);R={};kp=lambda *L:O.out(O.join(list(L)),FT(P))
    PJ,NJ,WJ=outer('장삼');b=(WJ[:,ARM].sum(1)<.25)&(PJ[:,2]<ZC);PJ,WJ=PJ[b],WJ[b].copy();WJ[:,ARM]=0;WJ/=WJ.sum(1)[:,None];TJ=cKDTree(PJ[:,:2])
    def wj(p):d,j=TJ.query([p[0]*.72,max(p[1],.10)],12);w=1/(d+.008)**2;return (WJ[j]*w[:,None]).sum(0)/w.sum()
    def ws(p,k=14):d,j=T.query(p,k);w=1/(d+.008)**2;x=(W[j]*w[:,None]).sum(0)/w.sum();x[ARM]*=.25;return x/x.sum()
    B.LN=[((0,.5830,.19),(0,.25,.97)),((.0240,.5880,.18),(.02,.30,.95)),((.0440,.5970,.160),(.10,.60,.79)),((.0560,.6070,.130),(.14,.90,.40)),((.0610,.6120,.100),(.16,.98,0)),((.0560,.6130,.066),(.14,.90,-.40)),((.0380,.6120,.040),(.10,.70,-.70)),((.0180,.6100,.028),(.04,.6,-.8)),((0,.6090,.026),(0,.56,-.83))];B.RB=.0060
    Q=B.line(P,401)[:-1];a_=np.arctan2(Q[:,0],-(Q[:,2]-.095));k=np.argsort(a_);a_,Q=a_[k],Q[k]      # 뒤 가운데 0, 앞 ±π
    nu=65;us=np.linspace(-1,1,nu);au=np.abs(us);sg=np.sign(us);ring=np.stack([np.interp(us*2.72,a_,Q[:,q]) for q in range(3)],1)
    g=lambda v:np.interp(au,[0,.25,.5,.75,1],v)
    A=np.stack([sg*g([0,.040,.074,.094,.090]),g([.574,.581,.592,.600,.600]),g([.002,.010,.034,.074,.118])],1)
    M=np.stack([sg*g([0,.050,.094,.126,.140]),g([.515,.515,.517,.522,.530]),0*us],1);yh=.1180+.010*au**2;hx=sg*g([0,.058,.113,.163,.204])
    def depth(x,y,r=.022):
        m=np.hypot(P[:,0]-x,P[:,1]-y)<r;return P[m,2].min() if m.any() else np.nan
    z0=np.array([depth(*m[:2]) for m in M]);z0=np.where(np.isnan(z0),np.nanmax(z0),z0)-.0090;z0=np.minimum(z0,g([-.01,0,.01,.030,.052]));z0=GF((z0+z0[::-1])/2,3,mode='nearest');M[:,2]=z0
    # 밑단 깊이: 어깨에서 곧게 내린 선이 엉덩이를 스치지 않는 기울기 하나
    zh=np.zeros(nu)
    for k in range(nu):
        c=[z0[k]-.030]
        for y in np.linspace(.49,.24,26):
            d=depth(M[k,0]+(hx[k]-M[k,0])*(M[k,1]-y)/(M[k,1]-yh[k]),y)
            if d==d:c.append(z0[k]+(d-.0085-z0[k])*(M[k,1]-yh[k])/(M[k,1]-y))
        zh[k]=min(c)
    zh=np.minimum(GF((zh+zh[::-1])/2,5,mode='nearest'),zh.min()*(1-au**2)+zh*au**2+.0);H=np.stack([hx,yh,zh],1)
    nv1,nv2=13,26;U1=cr([ring,A,M,M+(H-M)*.35],np.linspace(0,2,nv1));U2=np.array([M+(H-M)*t for t in np.linspace(0,1,nv2)[1:]]);X=np.vstack([U1,U2]);nv=len(X)
    # 윗부분은 겉면 밖으로
    for it in range(3):
        for i in range(1,nv1):
            d,j=T.query(X[i],12);q=un((N[j]*(1/(d+.005)**2)[...,None]).sum(1));h=((P[j]-X[i][:,None])*q[:,None]).sum(2).max(1)+.0052;h=GF(np.maximum(h,0),2,mode='nearest');X[i]+=q*h[:,None]
        Y=X.copy();X[1:-1]=(Y[:-2]+2*Y[1:-1]+Y[2:])/4;X[:,1:-1]=(X[:,:-2]+2*X[:,1:-1]+X[:,2:])/4
    nx=lambda X:(lambda n:n*np.sign(-(n[nv//2:,:,2]).mean()))(un(np.cross(np.gradient(X,axis=1),np.gradient(X,axis=0))));n=nx(X)
    vs=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X[:,nu//2],axis=0),axis=1))];vs/=vs[-1];am=(.0016+.0105*vs**1.15)[:,None];wv=np.cos(us*np.pi*8);X+=n*(am*(.5+.5*wv))[...,None]   # 목에서 밑단까지 이어지는 같은 주름
    n=nx(X);wt=np.array([wj(p) for p in X.reshape(-1,3)]).reshape(nv,nu,-1);tw=np.array([ws(p) for p in X[:nv1+6].reshape(-1,3)]).reshape(nv1+6,nu,-1);a=sm(nv1-5,nv1+5,np.arange(nv1+6))[:,None,None];wt[:nv1+6]=wt[:nv1+6]*a+tw*(1-a);wt=GF(wt,(3.2,2.5,0),mode='nearest');wt/=wt.sum(2)[...,None];F=wt.reshape(nv*nu,-1)
    K=1-.17*np.clip(vs*1.6,.25,1)[:,None]*(.5-.5*wv)[None];R['자락']=kp(shell(X,X-n*.0040,F,K))
    R['단']=kp(tube(np.vstack([X[2:,0]-n[2:,0]*.002,X[-1,1:-1]-n[-1,1:-1]*.002,(X[2:]-n[2:]*.002)[::-1,-1]]),.0040,np.vstack([wt[2:,0],wt[-1,1:-1],wt[2:][::-1,-1]])))
    # 접은 깃: 목 둘레에서 서서 밖으로 접혀 어깨 위로 눕는다. 앞 끝은 뾰족하다
    c=ring.copy();c[:,0]*=1.0;rd=un((c-[0,0,.095])*[1,0,1]);t=np.linspace(0,1,11);L=[]
    wd=.040+.014*au**3
    for q in t:
        up=.0135*np.sin(np.pi*min(1,q*1.55))*(1 if q<.65 else 1);out_=wd*max(0,q-.16)/.84;dn=-.030*max(0,q-.38)**1.15/.62**1.15;L.append(c+rd*(.0015+out_)[:,None]+np.array([0,1,0])*(up+dn)[...,None] if np.ndim(up+dn) else c+rd*(.0015+out_)[:,None]+np.array([0,up+dn,0]))
    C=np.array(L);TX=cKDTree(np.vstack([P,X[:nv1+4].reshape(-1,3)]));PP=np.vstack([P,X[:nv1+4].reshape(-1,3)]);NN=np.vstack([N,n[:nv1+4].reshape(-1,3)])
    for _ in range(3):
        for i in range(3,len(t)):
            d,j=TX.query(C[i],12);q=un((NN[j]*(1/(d+.005)**2)[...,None]).sum(1));h=((PP[j]-C[i][:,None])*q[:,None]).sum(2).max(1)+.0042;C[i]+=q*GF(np.maximum(h,0),2,mode='nearest')[:,None]
        C[1:-1]=(C[:-2]+2*C[1:-1]+C[2:])/4;C[:,1:-1]=(C[:,:-2]+2*C[:,1:-1]+C[:,2:])/4
    m=un(np.cross(np.gradient(C,axis=1),np.gradient(C,axis=0)));m*=np.sign((m[5:]*[0,1,0]).sum(2).mean());cw=np.array([ws(p) for p in C.reshape(-1,3)]);E=cw.reshape(len(t),nu,-1);R['깃']=kp(shell(C+m*.0018,C-m*.0020,cw,np.ones(C.shape[:2])))
    R['깃단']=kp(tube(np.vstack([C[2:-1,0],C[-1],C[2:-1][::-1,-1]]),.0036,np.vstack([E[2:-1,0],E[-1],E[2:-1][::-1,-1]])))
    # 끈: 두 앞자락을 잇고 가운데서 나비로 묶는다. 끝에 작은 별
    def f(x,y,e):
        for r in(.012,.02,.03,.05):
            i=(np.hypot(P[:,0]-x,P[:,1]-y)<r)&(P[:,2]>ZC)
            if i.any():return np.array([x,y,P[i,2].max()+e])
    e0,e1=(C[2,0]+C[3,0])/2,(C[2,-1]+C[3,-1])/2;kn=f(0,.5660,.0100);wk=ws(kn);G=[]
    for e in(e0,e1):q=np.linspace(0,1,12)[:,None];mid=(e+kn)/2+[0,-.003,.006];G.append(tube((1-q)**2*e+2*q*(1-q)*mid+q*q*kn,.0042,wk,8))
    for s_ in(1,-1):
        q=np.linspace(0,2*np.pi,30)[1:-1];lp_=np.stack([s_*(.0265*(1-np.cos(q))),.0155*np.sin(q)*(1-.25*np.cos(q))-.0045*(1-np.cos(q)),.0045*np.sin(q/2)+.002],1);G.append(tube(kn+lp_,.0042,wk,8))
        q=np.linspace(0,1,14);tl=np.array([f(s_*(.004+.021*v),.5640-.058*v,.0070) for v in q]);tl[0]=kn;tl=np.vstack([tl[:1],(tl[:-2]+2*tl[1:-1]+tl[2:])/4,tl[-1:]]);G.append(tube(tl,.0038,wk,8));G.append(star(tl[-1]+[0,-.006,.0015],[s_*.1,0,1],.0165,ws(tl[-1]),th=.0060))
    bl=[kn+np.array([0,0,.003])+np.stack([np.cos(t_:=np.arange(12)/12*2*np.pi)*np.sin(h)*.0082,np.sin(t_)*np.sin(h)*.0078,0*t_-np.cos(h)*.0066],1) for h in np.linspace(.25,np.pi-.25,7)];Pn=np.vstack(bl);Qn=[[i*12+j,i*12+(j+1)%12,(i+1)*12+(j+1)%12,(i+1)*12+j] for i in range(6) for j in range(12)]+[[60+12+z for z in q] for q in [[i,i+1,10-i,11-i] for i in range(5)]];G.append((Pn,Qn,[wk]*len(Pn),[1.]*len(Pn)));R['끈']=kp(*G)
    S=[]
    for u,v,r in((-.30,.30,.0150),(.30,.38,.0125),(-.04,.50,.0165),(-.58,.50,.0125),(.56,.58,.0155),(-.30,.70,.0140),(.22,.74,.0125),(-.68,.80,.0150),(.52,.86,.0130),(-.06,.90,.0150)):
        i=int(np.abs(vs-v).argmin());k=int(round((u+1)/2*(nu-1)));S.append(star(X[i,k]+n[i,k]*.0012,n[i,k],r,wt[i,k]))
    R['별']=kp(*S);return R
if __name__=='__main__':
    B.J=json.load(open(GJ));R={};sv=(B.LN,B.RB)
    for o in SET:
        q=cape(o)
        for k,v in q.items():R['망토'+('|'+o if o else '')+'/'+k]=v
        print(o or '윗옷',{k:len(U(v['p'],'<i2'))//3 for k,v in q.items()})
    G=json.load(open(GJ));[G['tie'].pop(k) for k in list(G['tie']) if k.startswith('망토')];G['tie'].update(R);json.dump(G,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print(len(json.dumps(R))//1000,'KB')
