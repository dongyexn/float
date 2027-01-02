"""우비(2027-01-01): jacket.py 우비(어깨부터 무릎 위까지 한 장) 겉면에 얹는 조각. 순서: jacket.py 우비 → rain.py
   앞단(속단추를 덮는 넓은 덮개)·똑딱단추 넷·덮개 달린 주머니 둘·뒤로 넘긴 모자. 머리에 쓴 모자는 play/34-rainhood.js가 머리마다 짓는다"""
import sys;sys.argv=sys.argv[:1]
from onep import *
def skin(k):
    q=J['outer'][k];p=U(q['p'],'<i2').reshape(-1,3)/16384.;jb=U(q['jb'],'<i2').reshape(-1,4)/16384.;I=U(q['i'],'<u2').reshape(-1,6);I=I[(jb[I][:,:,3].max(1)<.3)&((U(q['ja'],'<i2').reshape(-1,4)[I][:,:,1].max(1)<820) if k=='트렌치' else True)].reshape(-1,3)
    def sub(m):
        t=I[m];u,v=np.unique(t,return_inverse=True);g=lambda k,T_,w,s_:(U(q[k],T_).reshape(-1,w)[u]/s_);T=Tee(dict(p=p[u].ravel(),n=g('n','i1',3,127.).ravel(),i=v.reshape(-1),j=g('j','u1',4,1).astype(int).ravel(),w=g('w','<u2',4,65535.).ravel()));T.g=g('g','u1',1,255.).ravel();return full(T)
    wj=U(q['w'],'<u2').reshape(-1,4)/65535.;aw=(wj*np.isin(U(q['j'],'u1').reshape(-1,4),[5,6,7,8,9,10,11,12,23,24,25,26])).sum(1);I6=I.reshape(-1,6);arm=((aw[I6].mean(1)>.40)&(np.abs(p[I6][:,:,0]).mean(1)>.10)).repeat(2);return sub(np.ones(len(I),bool)),sub(~arm),sub(arm)
def strip(T,y0,y1,hw,th,of=.0004,n=54,x0=0.,nar=0.):
    """세로 덮개: 네모난 끝. 가운데 줄이 아니라 겉면 전체에서 자리를 받는다"""
    us=(-1,-.93,-.55,0,.55,.93,1);G=[];N=[]
    for y in np.linspace(y0,y1,n):h_=hw/(1+nar*sm(.325,.235,y));r=[T.at(x0+h_*u if u else .0080,y) for u in us];r[3]=((r[2][0]+r[4][0])/2+un(r[2][1]+r[4][1])*.0006,un(r[2][1]+r[4][1]));G.append([q*[1,1,1] for q,_ in r]);N.append([m for _,m in r])
    G,N=np.array(G),np.array(N);G[:,3,0]=x0
    for _ in range(3):G[1:-1]=(G[:-2]+2*G[1:-1]+G[2:])/4;N[1:-1]=(N[:-2]+2*N[1:-1]+N[2:])/4
    N=un(N);W=np.array([T.wt(x) for x in G.reshape(-1,3)]).reshape(len(G),len(us),-1);return sheet(G+N*of,N,list(W.reshape(-1,W.shape[2])),th)   # nar: 게임 체형은 허벅지 높이에서 옆으로 벌어져 덮개 밑이 퍼진다. 그만큼 미리 좁힌다
def rain():
    T,TB,TA=skin('우비');O={}
    O['앞단']=out(join([strip(TB,.6060,.1975,.0168,.0044,nar=.62)]),T)
    S_=[]
    for y in(.5450,.4680,.3910,.3140):
        (a,n),(b,m)=TB.at(.0090,y),TB.at(-.0090,y);n=un(n+m);q=(a+b)/2;S_.append(solid(T,disc(q+n*.0056,n,[(.0084,-.0030),(.0090,.0006),(.0078,.0026),(.0040,.0034)],18),[.7,1,1,1],TB.wt(a)))
    O['단추']=out(join(S_),T)
    O['주머니']=out(join([patch(TB,s*.0830,.3290,.0620,.0560,th=.0044,rd=.26) for s in(1,-1)]),T)
    O['뚜껑']=out(join([patch(TB,s*.0830,.3580,.0680,.0210,th=.0080,rd=.30) for s in(1,-1)]),T)
    O['깃']=out(join([stand(T,.0230)]),T)
    O['후드']=hood(T,sink=.0100)
    return O
def hood(T,e=.0015,sink=0.):
    """벗어서 등 뒤로 넘긴 모자: 후드티의 후드(knit.hood, 자켓 위로 꺼낸 것)를 이 옷 겉면까지 넓혀 얹는다. 앞은 두 자락이 가운데를 지나 엇갈려 겹친다 — 두 끝을 벌려 두면 목 앞에 소시지 두 개가 뜬다(2027-01-01 사용자)"""
    q=dict(J['n2']['knit']['후드겉']);p=U(q['p'],'<i2').reshape(-1,3)/16384.;NV=44;G=p.reshape(-1,NV,3).copy();t=cKDTree(T.P);mv=[]
    for r in G:   # 고리마다: 안쪽 아래가 겉면에 1~2mm 묻히는 자리까지 밖으로
        c=r.mean(0);d=np.array([c[0],0,c[2]-ZC]);d/=np.linalg.norm(d)+1e-9;k=r[:,1]<c[1];x=r[k];_,i=t.query(x);mv.append((d,np.percentile(((T.P[i]-x)*T.N[i]).sum(1),55)+e))
    D=np.array([m for _,m in mv]);D=np.clip(D,-.004,.030)
    for _ in range(12):D[1:-1]=(D[:-2]+2*D[1:-1]+D[2:])/4;D[0],D[-1]=D[1],D[-2]
    k=np.arange(len(D));D=D-sink*(sm(9,0,k)+sm(len(D)-10,len(D)-1,k))   # 앞 두 끝은 겉면 속으로 묻는다(끝이 뜨면 매듭처럼 구겨져 보인다)
    print('후드 밀기 mm',(D[::12]*1000).round(1))
    for r,(d,_),m in zip(G,mv,D):r+=d*m
    P=G.reshape(-1,3);q['p']=b64(np.round(P.ravel()*16384),'<i2');return q
if __name__=='__main__':
    o=rain();J=json.load(open(GJ));J['one']['우비']=o;json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print({a:len(U(b['i'],'<u2'))//6 for a,b in o.items()})
