"""속옷(반바지꼴): 새 몸의 골반·허벅지 줄을 그대로 밖으로 띄워 짠다. 허리단은 한 턱 올라온 띠, 다리 끝은 접힌 단."""
from cloth import *
YW,YB,YL=.3735,.3600,.2330   # 허리 끝, 허리단 턱, 다리 끝
def brief():
    f0,X0,N0,Q0,I=body();fb=field(BODY,AR0,AR1,arms=False,hand=False)
    # 가랑이를 덜 파고든다: 몸 겉면 + 천 두께, 허벅지로 갈수록 조금 넉넉하게
    fc=lambda p:smin(fb(p),capsule(p*[.55,1,1],np.array([0,.300,.062]),np.array([0,.300,.130]),.030,.030),.050)
    f=lambda p:fc(p)-(.0062+.0022*sm(.300,.235,p[...,1]))
    G=[r for r in I['G'] if min(r)>=0 and X0[r][:,1].mean()<YB-.004];LR=I['lr'];LR=[r for r in LR if X0[r][:,1].mean()>YL+.006]
    use=set(i for r in G+LR for i in r);Qk=[q for q in Q0 if all(int(i) in use for i in q)]
    M=Mesh();mp={}
    for i in sorted(use):mp[i]=M.add(X0[i],'t')
    M.Q=[[mp[int(i)] for i in q] for q in Qk]
    top=[mp[i] for i in G[-1]];leg=[mp[i] for i in LR[-1]];V=lambda r:np.array([M.V[i] for i in r])
    def row(prev,P,close,tag='t'):
        r=[M.add(q,tag) for q in P];n=len(prev)
        for k in range(n if close else n-1):M.Q.append([prev[k],prev[(k+1)%n],r[(k+1)%n],r[k]])
        return r
    def lev(r,y):
        P=V(r);P[:,1]=y;w=np.abs(P[:,0])<1e-6
        for _ in range(8):g=grad(f,P);g[:,1]=0;P-=f(P)[:,None]*g/((g*g).sum(1)[:,None]+1e-9);P[:,1]=y
        P[w,0]=0;return P
    tb=row(top,lev(top,YB),False);lb=row(leg,lev(leg,YL),True)
    for v in lb:M.V[v][0]=max(M.V[v][0],.0010)
    relax(M,f,set(tb)|set(lb),it=160)
    for i,v in enumerate(M.V):
        if v is None or M.tag[i]!='t' or i in lb:continue
        if v[0]<1e-6:v[1]=max(v[1],YL+.013)   # 가랑이 가운데 솔기는 다리 끝보다 위에
        elif v[1]<.285:v[0]=max(v[0],.0010);v[1]=max(v[1],YL+.0035+.0095*sm(.008,.0,v[0]))
    P=V(tb);g=grad(f,P);g[:,1]=0;g/=np.linalg.norm(g,axis=1)[:,None];g[[0,-1],0]=0;W0=lev(tb,YW)
    r=tb;WR=[tb]
    for q in(P+g*.0016+[0,.0006,0],P+g*.0018+[0,.0026,0],(P+W0)/2+g*.0018,W0+g*.0012-[0,.0010,0],W0-g*.0006,W0-g*.0034,W0-g*.0044-[0,.0016,0],W0-g*.0044-[0,.012,0]):r=row(r,q,False,'k');WR.append(r)
    P=V(lb);g=grad(f,P);g[:,1]=0;g/=np.linalg.norm(g,axis=1)[:,None];r=lb;HR_=[lb]
    for q in(P-g*.0008-[0,.0014,0],P-g*.0036-[0,.0014,0],P-g*.0044,P-g*.0044+[0,.012,0]):
        q[:,0]=np.maximum(q[:,0],.0010);r=row(r,q,True,'b');HR_.append(r)
    u=sorted({i for q in M.Q for i in q});m2={k:i for i,k in enumerate(u)};X=np.array([M.V[i] for i in u]);Q=np.array([[m2[i] for i in q] for q in M.Q]);tag=np.array([M.tag[i] for i in u])
    N=grad(f,X);N/=np.linalg.norm(N,axis=1)[:,None]+1e-12;Q=orientfix(X,N,Q,tag=='t');gN=geoN(X,Q);gN[X[:,0]<1e-5,0]=0;gN/=np.linalg.norm(gN,axis=1)[:,None]+1e-12
    near=(tag!='t')|np.isin(np.arange(len(X)),[m2[i] for i in tb+lb]);N=np.where(near[:,None],gN,N)
    W,_=weights(X,Q,None,legs=True);W=midsym(X,W)
    for R in(WR,HR_):
        for r in R[1:]:
            for k,i in enumerate(r):W[m2[i]]=W[m2[R[0][k]]]
    n=len(X);rp=np.stack([X[:,0],0*X[:,1]+.25,X[:,2]],1);XX,(NN,PP),QQ,o,sg=mirror(X,[N,rp],Q);J,V_=pack4(W,o,sg);z=np.zeros(len(XX));c=edges(Q);print('속옷 반쪽 점',n,'면',len(Q),'셋 이상',sum(v>2 for v in c.values()))
    return dict(p=XX,n=NN,q=QQ,j=J,w=V_,rp=PP,dnk=z+.05,dcf=z+.2,arms=z+1.5,armf=z,half=n)
if __name__=='__main__':
    from pv import *;f,X,N,Q,I=body();X,(N,),Q,o,s=mirror(X,[N],Q);t=brief();draw([(X,N,Q,SK),(t['p'],t['n'],t['q'],(.95,.95,.94))],'/tmp/b.png',angs=(0,35,90,180),cy=.29,hh=.14)
