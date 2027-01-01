"""수영복(2027-01-01): 탱키니(민소매에 밑단 프릴, 짧은 바지나 치마)와 래시가드. 순서는 pajama.py 뒤. 민소매의 완성 자리는 apron_tops.npz '수영/티/*'(떠 오는 법은 README 잠옷과 같다)"""
import sys;sys.argv=sys.argv[:1]
import pajama as PJ
from pajama import *
import apron as A,networkx as nx
from collections import Counter
def loops(T):   # 열린 가장자리마다, 안으로 접힌 단을 거슬러 겉에서 보이는 둘레를 찾는다
    E=Counter()
    for t in T.I.tolist():
        for a in range(3):E[tuple(sorted((t[a],t[(a+1)%3])))]+=1
    q=cKDTree(T.P).query_pairs(1e-7,output_type='ndarray');f=np.arange(len(T.P))
    for a,b in q:f[max(a,b)]=min(f[a],f[b])
    E=Counter()
    for t in f[T.I].tolist():
        for a in range(3):
            if t[a]!=t[(a+1)%3]:E[tuple(sorted((t[a],t[(a+1)%3])))]+=1
    G=nx.Graph(list(E));B=nx.Graph([e for e,c in E.items() if c==1]);return G,[list(c) for c in nx.connected_components(B)]
def rim(T,G,c,ax):   # ax: 구멍의 축. 축에서 가장 가까운 둘레 = 드러난 끝
    o=T.P[c].mean(0);lv=dict(nx.multi_source_dijkstra_path_length(G,set(c)));best=None
    for k in range(0,8):
        v=[i for i,d in lv.items() if d==k];
        if len(v)<20:continue
        p=T.P[v]-o;h=p@ax;r=np.linalg.norm(p-np.outer(h,ax),axis=1).mean()
        if best is None or h.mean()>best[0]:best=(h.mean(),k,v)
    h,k,v=best;p=T.P[v]-o;e1=un(np.cross(ax,[0,0,1.] if abs(ax[1])>.5 else [0,1.,0]));e2=np.cross(ax,e1);a=np.arctan2(p@e2,p@e1);s=np.argsort(a);a,X=a[s],T.P[v][s];print('둘레',k,len(v),X.min(0).round(3),X.max(0).round(3))
    t=np.linspace(-np.pi,np.pi,97)[:-1];return np.stack([np.interp(t,a,X[:,i],period=2*np.pi) for i in range(3)],1)
def bind(T,X,r,out):
    for _ in range(3):X=(np.roll(X,1,0)+2*X+np.roll(X,-1,0))/4
    m=len(X);tn=un(np.roll(X,-1,0)-np.roll(X,1,0));R=[]
    for x,t in zip(X,tn):
        u=un(out-t*(out@t));w=np.cross(t,u);R.append([x+u*np.cos(b)*r*1.0+w*np.sin(b)*r*1.15 for b in np.arange(10)/10*2*np.pi])
    R=np.array(R);P=R.reshape(-1,3);Q=[[i*10+j,((i+1)%m)*10+j,((i+1)%m)*10+(j+1)%10,i*10+(j+1)%10] for i in range(m) for j in range(10)];c=X[0];f=Q[0];n=np.cross(P[f[2]]-P[f[0]],P[f[3]]-P[f[1]])
    if n@(P[f].mean(0)-X[:2].mean(0))<0:Q=[q[::-1] for q in Q]
    return P,Q,[T.wt(x) for x in P],[1.]*len(P)
def frill(T,y0,h=.0400,a=.0062,k=13,m=300):   # 밑단 프릴: 윗옷 끝에서 물결치며 벌어진다
    t=np.arange(m)/m*2*np.pi;D=np.stack([np.sin(t),0*t,np.cos(t)],1);X=np.array([T.near(np.array([d[0]*.24,y0,ZC+d[2]*.24]))[0] for d in D]);X[:,1]=y0
    for _ in range(4):X=(np.roll(X,1,0)+2*X+np.roll(X,-1,0))/4
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];s=s/s[-1]*(m-1)/m;n=un(np.cross(np.roll(X,-1,0)-np.roll(X,1,0),[0,-1.,0]));n=np.where(((n*D).sum(1)<0)[:,None],-n,n);R=[]
    w=np.array([T.wt(x) for x in X]);V=[];U_=np.r_[0,.06,.2,.4,.6,.8,.95,1.]
    def row(u,d):
        o=.0030+.0130*u**.9+a*u**.8*np.cos(s*2*np.pi*k)+d;return X+n*o[:,None]-np.outer(np.ones(m),[0,1.,0])*(h*u)
    R=[row(u,.0011) for u in U_]+[row(u,-.0011) for u in U_[::-1]];c=len(R);P=np.array(R).reshape(-1,3);Q=[[i*m+q,i*m+(q+1)%m,((i+1)%c)*m+(q+1)%m,((i+1)%c)*m+q] for i in range(c) for q in range(m)]
    f=Q[2*m];nn=np.cross(P[f[2]]-P[f[0]],P[f[3]]-P[f[1]])
    if nn@n[0]<0:Q=[q[::-1] for q in Q]
    sh=.86+.14*(.5+.5*np.cos(s*2*np.pi*k));return P,Q,list(np.tile(w,(c,1))),list(np.tile(sh,c))
def suit():
    T=A.worn('수영');print('밑단',T.P[:,1].min());G,C=loops(T);L=[]
    for c in C:
        o=T.P[c].mean(0)
        if o[1]<.45:continue
        ax=np.array([0,1.,0]) if abs(o[0])<.03 else np.array([np.sign(o[0]),0,0]);L.append(bind(T,rim(T,G,c,ax),.0046,ax))
    return dict(단=out(join(L),T),프릴=out(join([frill(T,T.P[:,1].min()+.0080)]),T))
def rash(k,sf):
    T=exact(mk(k));O={};O['깃'+sf]=out(join([stand(T,.0150)]),T)
    X=[T.at(0,y)[0]+T.at(0,y)[1]*.0012 for y in np.linspace(.5960,.5200,22)];O['지퍼'+sf]=out(join([ribbon(T,X,.0050,.0022,.0026)]),T)
    x,n=T.at(0,.5130);O['고리'+sf]=out(join([patch(T,0,.5120,.0070,.0160,th=.0026,rd=.45,nu=7,nv=9)]),T)
    O['표지'+sf]=out(join([emblem(T,.0740,.5230,1.4,th=.0016,of=.0010)]),T);return O
if __name__=='__main__':
    O={'탱키니':suit(),'래시가드':{**rash('긴팔티',''),**rash('반팔티','반')}}
    G=json.load(open(GJ));G['one'].update(O);G['n2'].pop('long2',0);G['one'].pop('수영복',0);json.dump(G,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print({k:{a:len(U(b['p'],'<i2'))//3 for a,b in v.items()} for k,v in O.items()})
