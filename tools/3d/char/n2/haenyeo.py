"""해녀복(2027-01-01): 전통(흰 물적삼 깃 + 한쪽 어깨끈의 검은 물소중이)과 고무옷(깃·납 벨트), 등에 메는 테왁 망사리. 순서는 swim.py 뒤.
결과: one['해녀복'], tie['테왁/…']. 물소중이는 멜빵복의 몸통(overall.py)을 같이 쓴다 — 끈 하나, 넓게. 모두 사각형"""
import sys;sys.argv=sys.argv[:1]
import os,swim as SW
from swim import *
HERE=os.path.dirname(os.path.abspath(__file__))
def sojungi():
    s=open(HERE+'/overall.py').read()
    for a,b in (("for s in(1,-1):\n        ph=","for s in(1,):\n        ph="),("w=.0098;","w=.0165;"),(";S_+=[zz(pts(.0120","#"),("g=np.array(row);L.append(","g=np.array(row);[S_.append(sheet(np.array([g[k]*(1-e)+g[k+1]*e+N_*(.0030+h_) for e,h_ in ((.30,-.0006),(.38,.0008),(.52,.0008),(.60,-.0006))]),np.repeat(N_[None],4,0),[T.wt(x) for e in range(4) for x in g[k]],.0002)) for k in(1,4)];L.append(")):
        assert s.count(a)==1,a;s=s.replace(a,b)
    g={'__name__':'sj','__file__':HERE+'/overall.py'};exec(compile(s,'overall','exec'),g);return g['make']()
def jeoksam():   # 물적삼의 맞깃: 목 뒤에서 내려와 가슴에서 엇갈린다(왼쪽이 위)
    T=exact(A.worn('넣'));G,C=loops(A.worn('넣'));L=[];T0=A.worn('넣')
    for c in C:
        o=T0.P[c].mean(0)
        if o[1]>.45 and abs(o[0])<.03:X=rim(T0,G,c,np.array([0,1.,0]))
    o=X.mean(0);a=np.arctan2(X[:,0],-(X[:,2]-o[2]));i=np.argsort(a);a,X=a[i],X[i]
    # 이음새 없는 한 줄: 오른 앞 밑 → 목 뒤 → 왼 앞(위에 겹친다). 두 끝은 물소중이 앞판 밑으로 들어간다
    t=np.linspace(-1.95,1.95,45);B=np.stack([np.interp(t,a,X[:,k],period=2*np.pi) for k in range(3)],1);u=np.linspace(0,1,24)[1:];fr=lambda s:np.array([T.at(s*(.0480-.0760*v),.6060-.1360*v)[0] for v in u])
    P=np.vstack([fr(-1)[::-1],B[1:-1],fr(1)])
    for _ in range(12):P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
    P=np.array([T.near(p)[0] for p in P]);tp=lambda q:.0006+.0026*sm(-.004,.020,q[0]+.25*(q[1]-.530))*sm(.600,.560,q[1])*(q[2]>.1)
    L.append(ribbon(T,P,.0140,tp,.0024));R=np.array([T.near(p)[0] for p in P]);return out(join(L),T)
def rubber():
    T,TB=A.cover('');T=exact(T);TB=exact(TB);R={'고무깃':out(join([stand(exact(mk('긴팔티')),.0190)]),T)};y0,y1=.3720,.3960;b=belt(TB,y0,y1,.0034,side=.0010);R['벨트']=out(join([b]),TB);L=[]
    for x,bk in((.046,0),(-.046,0),(.084,0),(-.084,0),(.022,1),(-.022,1),(.064,1),(-.064,1)):L.append(patch(TB,x,(y0+y1)/2,.0240,.0300,th=.0110,rd=.30,nu=9,nv=9,back=bk))
    R['납']=out(join(L),TB);x,n=TB.at(0,(y0+y1)/2);R['걸쇠']=out(join([patch(TB,0,(y0+y1)/2,.0260,.0270,th=.0075,rd=.25,nu=9,nv=9)]),TB);return R
def tube(X,r,w,m=7,k=1.,closed=False):
    X=np.array(X);t=un(np.roll(X,-1,0)-np.roll(X,1,0)) if closed else un(np.gradient(X,axis=0));u=np.cross(t[0],[0,1.,0] if abs(t[0][1])<.9 else [1.,0,0]);R=[]
    for x,q in zip(X,t):u=un(u-q*(u@q));v=np.cross(q,u);R.append([x+(u*np.cos(b)+v*np.sin(b))*r for b in np.arange(m)/m*2*np.pi])
    c=len(R);P=np.array(R).reshape(-1,3);Q=[[i*m+j,((i+1)%c)*m+j,((i+1)%c)*m+(j+1)%m,i*m+(j+1)%m] for i in range(c if closed else c-1) for j in range(m)];f=Q[0];n=np.cross(P[f[2]]-P[f[0]],P[f[3]]-P[f[1]])
    if n@(P[f].mean(0)-X[:2].mean(0))<0:Q=[q[::-1] for q in Q]
    return P,Q,[w]*len(P),[k]*len(P)
def tewak():
    """등에 멘 테왁(납작하고 둥근 부표)과 망사리(큰 테에 매단 깊은 그물 주머니). 등 한 점의 무게로 통째로 움직인다.
    줄을 십자로 두르고 바로 밑에 작은 그물을 달면 농구공과 골대로 보인다 — 나란한 두 줄, 공보다 넓은 테, 깊은 주머니로"""
    T=exact(A.cover('')[0]);q,n=T.at(0,.4900,1);w=T.wt(q);rx,ry,rz=.1060,.0620,.0800;c=q+np.array([0,.0220,-rz*.92]);R={}
    sp=lambda v:np.sign(v)*np.abs(v)**.86;B=[]
    for h in np.linspace(.10,np.pi-.10,19):a=np.arange(40)/40*2*np.pi;B.append(c+np.stack([np.sin(a)*np.sin(h)**.80*rx,0*a+sp(np.cos(h))*ry,np.cos(a)*np.sin(h)**.80*rz],1))
    R['공']=out(join([solid(T,B,[1]*len(B),w)]),T);L=[]
    for x in(-.44,.44):   # 나란한 두 줄: 공을 위아래로 감는다
        k=np.sqrt(1-x*x);L.append(tube([c+np.array([x*rx,sp(np.sin(p))*(ry*k**.5+.0030),np.cos(p)*(rz*k+.0030)]) for p in np.linspace(0,2*np.pi,49)[:-1]],.0042,w,8,closed=True))
    X=[c+np.array([x*rx,ry*.93+.0030+.0200*(1-(x/.44)**2),0]) for x in np.linspace(-.44,.44,15)];L.append(tube(X,.0040,w,8));R['줄']=out(join(L),T)   # 손잡이
    h=c+np.array([0,-ry*.94,-.0040]);hx,hz=.1120,.0880;R['테']=out(join([tube([h+np.array([np.sin(t)*hx,0,np.cos(t)*hz]) for t in np.linspace(0,2*np.pi,57)[:-1]],.0052,w,9,closed=True)]),T)
    dp=.1750;pf=lambda u:np.sqrt(max(0,1-u**3.2))*(1+.05*np.sin(np.pi*u))*(1-.10*u);bag=lambda t,u:h+np.array([np.sin(t)*hx*pf(u),-dp*u,np.cos(t)*hz*pf(u)]);N=[]
    for s in(1,-1):
        for t0 in np.arange(13)/13*2*np.pi:N.append(tube([bag(t0+s*u*2.1,u) for u in np.linspace(0,.985,22)],.0021,w,5))
    R['그물']=out(join(N),T);S=[];V=[]
    for t,u,z,cc in((.3,.80,.0400,1),(2.3,.78,.0420,.9),(4.3,.80,.0390,.95),(1.3,.50,.0380,.92),(3.3,.52,.0400,1),(5.4,.50,.0390,.9)):   # 소라
        p=h+np.array([np.sin(t)*hx*.46,-dp*u,np.cos(t)*hz*.42]);d=un(np.array([np.sin(t*2.3),.55,np.cos(t*1.7)]));e=un(np.cross(d,[0,0,1.]));f=np.cross(d,e);rr=[]
        for k in np.linspace(0,1,19):a=(1-k)**.85*(.76+.24*abs(np.cos(k*np.pi*3.2)))*min(1,k*7+.35);b_=np.arange(16)/16*2*np.pi;rr.append(np.array([p+d*z*(1.5*k-.6)+(e*np.cos(x)+f*np.sin(x))*z*.74*max(a,.05) for x in b_]))
        S.append(solid(T,rr,[cc*(.66+.34*abs(np.cos(k*np.pi*3.2))) for k in np.linspace(0,1,19)],w))
    for i,t in enumerate((.2,1.5,2.7,3.9,5.1)):   # 미역: 테 너머로 늘어지는 잎
        a=np.array([np.sin(t),0,np.cos(t)]);b_=np.array([np.cos(t),0,-np.sin(t)]);l=.055+.012*np.sin(i*2.1);rr=[]
        for k in np.linspace(0,1,13):
            p=h+a*[hx,0,hz]*(.55+.62*min(1,k*2.2))+np.array([0,.016*np.sin(np.pi*min(1,k*1.5))-l*max(0,k-.35)*1.6,0]);g=.0035+.0125*np.sin(np.pi*min(1,k*.95+.05))*(1+.16*np.sin(k*16));th_=np.arange(12)/12*2*np.pi;rr.append(np.array([p+b_*np.cos(x)*g+(a*.8+np.array([0,.6,0]))*(np.sin(x)*.0022+.0030*np.sin(np.cos(x)*3+k*9)) for x in th_]))
        V.append(PJ.shell(rr,w))
    T_=T;T=exact(mk('긴팔티'))   # 몸에 두르는 조각은 게임이 체형을 줄이므로 줄이기 전 윗옷에서 잰다
    # 메는 줄: 어깨끈 반대쪽 어깨에서 비스듬히 내려와 옆구리를 도는 한 가닥
    for key,e in(('끈',.0036),('끈전',.0125)):
        v=np.linspace(0,1,30);F=[];K=[]
        for q in v:
            x=-.0900+.1820*q;y=.6060-.2030*q;p,m=T.at(x,y);F.append(p+un(m)*(e if y<.520 else .0036));p,m=T.at(x,y,1);K.append(p+un(m)*(e if y<.500 else .0036))
        F,K=np.array(F),np.array(K);tp=topAt(T,-.0960,.096) if True else None;tp=np.array(tp[0] if isinstance(tp,tuple) else tp,float)+[0,.0036,0];sd=np.array([.1160,.3960,.0960])+[e,0,0]
        X=np.vstack([F,sd[None],K[::-1],tp[None]]);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([X,X[:1]]),axis=0),axis=1))];g_=np.linspace(0,d[-1],121)[:-1];X=np.stack([np.interp(g_,d,np.r_[X[:,k_],X[0,k_]]) for k_ in range(3)],1)
        for _ in range(14):X=(np.roll(X,1,0)+2*X+np.roll(X,-1,0))/4
        for x in X:
            p,m=T.near(x);m=un(m);hh=(x-p)@m;lo=e if x[1]<.510 else .0036
            if hh<lo:x+=m*(lo-hh)
        for _ in range(2):X=(np.roll(X,1,0)+2*X+np.roll(X,-1,0))/4
        P_,Q_,_w,K_=tube(X,.0042,w,8,closed=True);R[key]=out(join([(P_,Q_,[T.wt(x) for x in np.repeat(X,8,0)],K_)]),T)
    T=T_
    R['소라']=out(join(S),T);R['미역']=out(join(V),T);return R
if __name__=='__main__':
    a=sojungi();O_={'소중이':a['몸'],'어깨끈':a['멜빵'],'매듭':a['단추'],'수':a['박음'],'깃':jeoksam(),**rubber()};B=tewak();G=json.load(open(GJ));G['one']['해녀복']=O_
    for k,b in B.items():G['tie']['테왁/'+k]=b
    json.dump(G,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print({k:len(U(b['p'],'<i2'))//3 for k,b in {**O_,**B}.items()})
