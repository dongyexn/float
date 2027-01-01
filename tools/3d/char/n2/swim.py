"""수영복(2027-01-01): 프릴 수영복(짧은 민소매에 프릴 세 단 + 세 단 물치마, 배가 드러난다)와 래시가드. 순서는 pajama.py 뒤. 민소매의 완성 자리는 apron_tops.npz '수영/티/*'(떠 오는 법은 README 잠옷과 같다)"""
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
def strips(R,wrap=0):   # 층(행)마다 한 바퀴 도는 얇은 천 → 점과 사각형
    c,m=len(R),len(R[0]);P=np.array(R).reshape(-1,3);return P,[[p*m+q,p*m+q+1,((p+1)%c)*m+q+1,((p+1)%c)*m+q] for p in range(c) for q in range(m-1)]
def edge(X,back):   # 진동 둘레의 앞(뒤) 가장자리: 높이 → 가로 자리
    X=X*[np.sign(X[:,0].mean()),1,1];o=X.mean(0);q=X[(X[:,2]<o[2]) if back else (X[:,2]>o[2])];q=q[np.argsort(q[:,1])];return lambda y:np.interp(y,q[:,1],q[:,0])
def tier(T,y0,h,xm=None,back=0,a=.0036,k=7,m=150,fl=.0125):
    """가로로 도는 프릴 한 단. xm(높이→가로)이면 진동 배색 단 사이를 꽉 채우고 양 끝은 단 밑으로 들어간다, 없으면 한 바퀴"""
    U_=np.r_[0,.06,.18,.36,.56,.76,.92,1.];H=[]
    if xm:
        x=np.linspace(-1,1,m)*(-1 if back else 1);tp=np.clip((1-np.abs(x))/.16,0,1)**.8
        at=lambda y:[T.at(v*(float(xm(y_))-.0012),y_,back) for v,y_ in zip(x,y)]
    else:
        th=np.linspace(0,2*np.pi,m);tp=np.ones(m);d=np.stack([np.sin(th),0*th,np.cos(th)],1)
        def at(y):
            G=cast(T,np.stack([0*th,y,0*th+ZC],1),d);ok=~np.isnan(G).any(1);G=np.stack([np.interp(th,th[ok],G[ok,c]) for c in range(3)],1);return [(g,T.near(g)[1]) for g in G]
    G=[];NN=[]
    for u in U_:g=at(y0-h*u*(.90+.10*tp));G.append([q for q,_ in g]);NN.append([n for _,n in g])
    G=np.array(G);N=un(np.array(NN)*[1,.15,1]);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G[3],axis=0),axis=1))];s/=s[-1];wv=np.cos(s*2*np.pi*round(k))*(.82+.18*np.sin(s*2*np.pi*2+1));g2=np.cos(s*2*np.pi*round(k)*2)
    lay=lambda e:[G[i]+N[i]*((.0034+fl*u**.85+(a*u**.9*wv+.0008*g2*np.exp(-u*5)))*(.10+.90*tp)+e)[:,None]-np.outer(.0022*wv*u**3,[0,1.,0]) for i,u in enumerate(U_)]
    R=lay(.0011)+lay(-.0011)[::-1];P,Q=strips(R);f=np.array(Q)[:(len(U_)-1)*(m-1)];n=np.cross(P[f[:,2]]-P[f[:,0]],P[f[:,3]]-P[f[:,1]])
    if (n*N[2][f[:,0]%m]).sum()<0:Q=[q[::-1] for q in Q]
    w=np.array([T.wt(q) for q in G[0]]);c=.84+.16*np.clip(.5+.5*wv,0,1);K=[c*(1-.25*np.exp(-u*7)) for u in U_];return P,Q,list(np.tile(w,(len(R),1))),list(np.concatenate(K+K[::-1]))
def lit(b,m=150,h=8):   # 얇은 프릴의 밑면도 윗면과 같은 방향으로 빛을 받게(아니면 벌어진 틈이 회색으로 보인다)
    n=np.array(b['n'],float).reshape(-1,2*h,m,3);n[:,h:]=n[:,:h][:,::-1]*.9+n[:,h:]*.1;b['n']=un(n.reshape(-1,3)).ravel().tolist();return b
def bow(T,y,x0=0.):   # 가슴 앞 리본: 가운데로 주름이 모이는 고리 둘, 끝이 비스듬한 꼬리 둘, 매듭
    c,n=T.at(x0,y);n=un(n*[1,.6,1]);c=c+n*.0062;w=T.wt(c);L=[]
    def leaf(f,l,hw,th,ang,dn=0.,cr=0.,m=28,cut=0.):
        d=np.array([f*np.cos(ang),np.sin(ang),0]);e=np.array([-d[1],d[0],0]);e=e*np.sign(e[1] or 1);R=[]
        for u in np.r_[0,.06,np.linspace(.14,.90,11),.955,.985,1.]:
            h=hw(u);b=np.arange(m)/m*2*np.pi;v=np.cos(b);g=(np.exp(-(v/.17)**2)+.7*np.exp(-((np.abs(v)-.62)/.15)**2))*cr*(1-u)**.8*np.sin(np.pi*min(1,u*1.2+.08))
            R.append(np.array([c+d*(l*u+cut*h*v_*u)+e*h*v_+n*(np.sin(t)*th*min(1,h/.004)-np.sign(np.sin(t))*q+dn(u) if callable(dn) else np.sin(t)*th*min(1,h/.004)-np.sign(np.sin(t))*q+dn) for t,v_,q in zip(b,v,g)]))
        P,Q,W_,K=PJ.shell(R,w);return P,Q,W_,K
    for f in(1,-1):
        L.append(leaf(f,.0330,lambda u:.0040+.0100*np.sin(np.pi*.5*min(1,u*1.18))**1.3*(1 if u<.86 else max(.30,1-((u-.86)/.14)**2.2*.70)),.0052,.13,cr=.0024))
        L.append(leaf(f,.0400,lambda u:.0030+.0046*u,.0013,-1.02,dn=lambda u:.0020+.0085*np.sin(np.pi*.5*min(1,u*1.6)),cut=f*.35))
    L.append(PJ.ball(T,c+n*.0026,.0060,w,sc=(.95,1.15,.80)));return L
def frilly():
    T=A.worn('수영');TB=exact(T);G,C=loops(T);L=[];AX=None
    for c in C:
        o=T.P[c].mean(0)
        if o[1]<.45:continue
        ax=np.array([0,1.,0]) if abs(o[0])<.03 else np.array([np.sign(o[0]),0,0]);X=rim(T,G,c,ax);L.append(bind(T,X,.0046,ax));AX=X if o[0]>.03 else AX
    R=dict(단=out(join(L),T))
    R['프릴1']=out(lit(join([tier(T,.5740,.0430,edge(AX,b),b,k=8) for b in(0,1)])),T)
    R['프릴2']=out(lit(join([tier(T,.5360,.0500,edge(AX,b),b,k=9,fl=.0145) for b in(0,1)])),T)
    R['프릴3']=out(lit(join([tier(TB,.4870,.0440,k=17,m=150,fl=.0190)])),TB);R['리본']=out(join(bow(T,.5800)),T);return R
def rash(k,sf):
    T=exact(mk(k));O={};O['깃'+sf]=out(join([stand(T,.0150)]),T)
    X=[T.at(0,y)[0]+T.at(0,y)[1]*.0012 for y in np.linspace(.5960,.5200,22)];O['지퍼'+sf]=out(join([ribbon(T,X,.0050,.0022,.0026)]),T)
    x,n=T.at(0,.5130);O['고리'+sf]=out(join([patch(T,0,.5120,.0070,.0160,th=.0026,rd=.45,nu=7,nv=9)]),T)
    O['표지'+sf]=out(join([emblem(T,.0690,.5225,1.6,th=.0016,of=.0010,iso=1)]),T);return O
if __name__=='__main__':
    O={'프릴수영복':frilly(),'래시가드':{**rash('긴팔티',''),**rash('반팔티','반')}}
    G=json.load(open(GJ));G['one'].update(O);G['n2'].pop('long2',0);G['one'].pop('스윔드레스',0);G['n2']['pants'].pop('swim',0);json.dump(G,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print({k:{a:len(U(b['p'],'<i2'))//3 for a,b in v.items()} for k,v in O.items()})
