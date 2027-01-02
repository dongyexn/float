"""선장복(2027-01-02): 정복(두 줄 단추 상의, 견장과 소매에 금줄 넷, 닻 표지)과 여름(반팔 흰 셔츠, 견장). 속셔츠·넥타이·깃·앞 여밈·덮개 주머니는 역무원 정복의 조각을 그대로 쓴다(char.js가 합친다).
 여기서 짓는 것: 단추 여섯, 견장과 금줄 넷, 소매 금줄 넷(맨 윗줄은 고리 하나), 닻 표지. python3 onep.py 역무원복 뒤에: python3 captain.py. 모두 사각형"""
import sys;sys.argv=sys.argv[:1]
from onep import *
from body import AX
LOGO=(.0880,.5240)
def bars(T,xs,w=.0192,wx=.0048,zc=.0960,of=.0050):
    """견장을 가로지르는 금줄"""
    L=[];vs=np.r_[-1,-.96,-.6,0,.6,.96,1]
    for s in(1,-1):
        for x in xs:
            G=[];N=[]
            for u in(-.5,-.42,0,.42,.5):
                r=[topAt(T,s*(x+u*wx),zc+v*w) for v in vs];G.append([q+n*of for q,n in r]);N.append([n for _,n in r])
            G,N=np.array(G),np.array(N);L.append(sheet(G,N,[T.wt(x_) for x_ in G.reshape(-1,3)],.0016))
    return L
def boards(T,x0,x1):return out(join([strap(T,s,x0=x0,x1=x1,w=.0205,th=.0054) for s in(1,-1)]),T),out(join(bars(T,[x1-.0060-.0092*i for i in range(4)])),T)
def anchor(T,x,y,s):
    """(바탕 원판, 금 테와 닻)"""
    c,n=T.at(x,y);n=un(n);ux=un(np.cross([0,1.,0],n));uy=np.cross(n,ux);w=T.wt(c);R=.0158*s;S=.0092*s;p=lambda u,v,h=.0032:c+ux*u*S+uy*v*S+n*h
    D=solid(T,disc(c+n*.0006,n,[(R,-.0016),(R,.0008),(R*.9,.0016),(R*.4,.0019)],40),[.7,1,1,1],w);L=[];rod=lambda X,r:L.append((lambda G,Z:solid(T,ends(pipe(Z,r,8),Z,r*.9),[1]*len(G),w))(ends(pipe(np.array(X),r,8),np.array(X),r*.9),np.array(X)))
    t=np.linspace(0,1,25);a=-1.22+2.44*t;r=.00105*s
    rod([p(0,.58-1.50*k) for k in np.linspace(0,1,7)],r);rod([p(-.44+.88*k,.30) for k in np.linspace(0,1,6)],r*.9);rod([p(np.sin(q)*.86,-.10-np.cos(q)*.80) for q in a],r)
    for m in(1,-1):rod([p(m*.58,-.30),p(m*.80,-.28),p(m*.92,-.50)],r*.85)
    def loop(f,rr,k=34):
        X=np.array([f(q) for q in np.arange(k+1)/k*2*np.pi]);e=ends(pipe(X,rr,8),X,rr*.3);L.append(solid(T,e,[1]*len(e),w))
    loop(lambda q:p(.20*np.sin(q),.78+.20*np.cos(q)),r*.8);loop(lambda q:c+(ux*np.sin(q)+uy*np.cos(q))*R*.97+n*.0016,.0013*s,48)
    return out(join([D]),T),out(join(L),T)
VB=.4960;V=lambda y:max(.0008,.0385*max(0,(y-VB)/(.598-VB))**.92)   # onep.station과 같은 V
def knot(T):
    """코디 창 넥타이의 매듭만(ourtie). 날은 blade로 따로: 잘라 쓰면 흰 깃 옆에서 가장자리가 톱니로 보였다"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components as CC
    q=ourtie(T,V,VB);P=U(q['p'],'<i2').reshape(-1,3)/16384.;I=U(q['i'],'<u2').reshape(-1,3);e=np.vstack([I[:,:2],I[:,1:]]);l=CC(coo_matrix((np.ones(len(e)),e.T),shape=(len(P),)*2),directed=False)[1];print('넥타이 덩어리',[(int((l==k).sum()),P[l==k][:,1].min().round(4),P[l==k][:,1].max().round(4)) for k in np.unique(l) if (l==k).sum()>3])
    q['i']=b64(I[l[I[:,0]]!=l[P[:,1].argmin()]].ravel(),'<u2');return q
def blade(T):
    G=[];N=[]
    for y in np.linspace(.5700,VB+.0030,21):
        w=min(.0118+.0040*(.5640-y)/.06,V(y)+.0006);r=[T.at(u*w,y) for u in(-1,-.94,-.5,0,.5,.94,1)];G.append([a+n*(.0016-.0006*abs(u)) for (a,n),u in zip(r,(-1,-.94,-.5,0,.5,.94,1))]);N.append([n for _,n in r])
    G,N=np.array(G),np.array(N);return out(join([sheet(G,N,[T.wt(x) for x in G.reshape(-1,3)],.0022)]),T)
def main():
    T=exact(mk('오버긴'));TB,TA=armsplit(T);O={};O['금단추']=out(join(studs(TB,[(s*.0300,y) for y in(.4600,.4120,.3640) for s in(1,-1)],r=.0078)),T)
    O['견장'],O['견장줄']=boards(T,.0880,.1400);L=[]
    for i in range(4):L+=sleeve(TA,.1375+.0068*i,.1409+.0068*i,.0020)
    for s in(1,-1):   # 맨 윗줄 바깥쪽의 고리
        u=np.linspace(0,2*np.pi,73);c=AX.at(.13);r=un(AX.ring(np.full(73,.13),u,np.full(73,.02))-c);u0=u[r[:,1].argmax()];X=[]
        for q in np.linspace(0,2*np.pi,33):
            t=.1300+.0086*np.cos(q);v=u0+.0082*np.sin(q)/.041;c=AX.at(t);d=un(AX.ring(np.array([t]),np.array([v]),np.array([.02]))-c)[0]*[s,1,1];x=cast(TA,[c*[s,1,1]],[d])[0];X.append(x+d*.0012)
        X=np.array(X);e=ends(pipe(X,.0017,8),X,.0005);P,Q,_,K=solid(TA,e,[1]*len(e));L.append((P,Q,[TA.wt(x) for x in P],K))
    O['소매줄']=out(join(L),T);O['타이']=knot(T);O['넥타이날']=blade(T);O['표지'],O['닻']=anchor(TB,*LOGO,1.10)
    T=exact(mk('반팔티'));O['견장여'],O['견장줄여']=boards(T,.0830,.1340);O['표지여'],O['닻여']=anchor(T,*LOGO,1.0);return O
if __name__=='__main__':
    O=main();j=json.load(open(GJ));j['one']['선장복']=O;json.dump(j,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print({k:len(U(b['p'],'<i2'))//3 for k,b in O.items()})
