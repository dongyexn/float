"""꽃목걸이(펫과 커플, 2027-01-01): 줄의 자리만 겉옷마다 구워 둔다(자리·겉면 방향·무게 쉰한 곳). 하와이 레이처럼 줄이 꿰뚫은 꽃송이를 char.js leiG가 촘촘히 꽂는다.
   결과: n1game.json tie['꽃목걸이|겉옷']. 실행: python3 lei.py (beads.py와 같은 때)"""
import beads as B
from beads import *
B.RB=.0160;N_=51   # 줄이 겉면에서 뜨는 높이(꽃 두께만큼)와 꽃 수
B.LN=[((0,.4460,.21),(0,0,1)),((.0290,.4510,.21),(0,0,1)),((.0540,.4700,.21),(0,0,1)),((.0720,.5020,.205),(.02,.03,1)),((.0840,.5380,.195),(.05,.12,.98)),((.0930,.5720,.170),(.14,.46,.87)),((.0995,.5950,.137),(.25,.84,.47)),((.1010,.6030,.100),(.28,.96,0)),((.0930,.6050,.062),(.25,.85,-.45)),((.0690,.6030,.028),(.16,.55,-.82)),((.0360,.5990,.010),(.06,.38,-.92)),((0,.5970,.004),(0,.34,-.94))]
def lei(o):
    P,N,W=cov(o);T=cKDTree(P);X=B.line(P)
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];q=np.linspace(0,s[-1],N_+1)[:-1];C=np.stack([np.interp(q,s,X[:,k]) for k in range(3)],1);t=un(np.roll(C,-1,0)-np.roll(C,1,0))
    def av(A,p,k=14):d,j=T.query(p,k);w=1/(d+.006)**2;w/=w.sum(-1)[...,None];return (A[j]*w[...,None]).sum(-2)
    n=un(av(N,C));w=av(W,C)
    for _ in range(8):n=un(np.roll(n,1,0)+2*n+np.roll(n,-1,0));w=(np.roll(w,1,0)+2*w+np.roll(w,-1,0))/4
    n=un(n-t*(n*t).sum(1)[:,None]);j=np.argsort(-w,1)[:,:4];v=np.take_along_axis(w,j,1);v/=v.sum(1)[:,None];return dict(c=C.round(4).ravel().tolist(),n=n.round(3).ravel().tolist(),t=t.round(3).ravel().tolist(),j=j.ravel().tolist(),w=v.round(3).ravel().tolist())
def back(o):
    """날개가 붙는 등 자리: 겉면 깊이와 무게(등뼈 한 점)"""
    P,N,W=cov(o);m=(np.abs(P[:,0])<.055)&(np.abs(P[:,1]-.530)<.035)&(P[:,2]<ZC);w=W[m].mean(0);j=np.argsort(-w)[:4];return dict(z=round(float(np.percentile(P[m,2],12)),4),j=j.tolist(),w=(w[j]/w[j].sum()).round(3).tolist())
if __name__=='__main__':
    B.J=json.load(open(GJ));R={}
    for o in('','오버','니트','장삼','가사','가운','바시티','데님','블레이저','숏패딩'):R['꽃목걸이'+('|'+o if o else '')]=lei(o);R['등'+('|'+o if o else '')]=back(o);print(o or '윗옷','ok')
    G=json.load(open(GJ));G['tie'].update(R);json.dump(G,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print(len(json.dumps(R)))
