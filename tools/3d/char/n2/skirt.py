"""치마(2026-12-27): 롱·숏은 A라인(부드러운 주름), 테니스는 칼주름. 완성 자리에 한 바퀴를 바로 그린다. 허리~엉덩이는 바지(jeans)와 같은 단면이라 윗옷·넣어 입기가 그대로 맞는다.
 python3 skirt.py → ../n1game.json의 n2.skirts. 모양은 SK의 숫자만 고친다"""
import numpy as np,json,base64
from body import sm
from pants import FIT,GJ,ZC
b64=lambda a,t:base64.b64encode(np.asarray(a).astype(t).tobytes()).decode()
T=FIT['jeans']
# 단면(높이별): hx 옆 반폭, F 앞, B 뒤
SK={'숏스커트':dict(hem=.2060,y=[.340,.318,.290,.255,.2060],hx=[.1212,.1250,.1312,.1395,.1480],F=[.1862,.1895,.1938,.1990,.2045],B=[.0072,.0045,-.0010,-.0080,-.0145],fold=(9,.0100),dy=.0100),   # 통을 줄임(사용자 2026-12-27)
 '롱스커트':dict(hem=.1330,y=[.340,.318,.290,.240,.180,.1330],hx=[.1212,.1258,.1328,.1440,.1560,.1680],F=[.1862,.1900,.1945,.2020,.2105,.2190],B=[.0072,.0040,-.0015,-.0095,-.0185,-.0275],fold=(10,.0118),dy=.0110),
 '테니스 스커트':dict(hem=.2080,y=[.340,.318,.290,.255,.2080],hx=[.1218,.1290,.1410,.1560,.1710],F=[.1866,.1925,.2010,.2110,.2215],B=[.0068,.0010,-.0080,-.0190,-.0300],pleat=(24,.0098),dy=.0100)}
def sec(q,y):
    u=(.36-y)/.28;g=lambda a:a[0]+(a[1]-a[0])*u+a[2]*4*u*(1-u);t=sm(.347,.361,y);o=[]
    for k,w in(('x',.1130),('f',.1820),('b',.0135)):
        a=g(T[k]);a=a+(w-a)*t;b=np.interp(y,q['y'][::-1],q[{'x':'hx','f':'F','b':'B'}[k]][::-1]);o.append(np.where(y>.340,a,b))
    return o
M=24   # 천 격자(char.js skSim): 둘레 칸 수. 줄은 허리 세 줄(골반에 붙음) + 아래로
def lattice(q):
    n=max(5,int(round((.340-q['hem'])/.030)));ys=np.r_[.392,.366,np.linspace(.340,q['hem'],n+1)];th=np.arange(M)/M*2*np.pi;S,C=np.sin(th),np.cos(th);L=[]
    for y in ys:
        hx,F,B=[float(v) for v in sec(q,np.array(y))];zc,b=(F+B)/2,(F-B)/2;e=2.55-.30*float(sm(.33,.24,y));r=(np.abs(S/hx)**e+np.abs(C/b)**e)**(-1/e);
        # 격자는 주름의 가장 안쪽 면: 이 면이 다리에 부딪히면 주름 골이 다리를 파고들지 않는다
        t=np.clip((.338-y)/(.338-q['hem']),0,1);o=-.45*q['pleat'][1]*(.10+.90*t**.85)*(y<.339) if 'pleat' in q else -.9*q['fold'][1]*t**1.15;nx=S/hx*np.abs(S/hx)**(e-2);nz=C/b*np.abs(C/b)**(e-2);l=np.hypot(nx,nz);L.append(np.stack([r*S+nx/l*o,0*th+y,zc+r*C+nz/l*o],1))
    return ys,np.array(L)
def build(nm):
    q=SK[nm];hem=q['hem'];ys=np.r_[np.linspace(.392,.340,7)[:-1],np.linspace(.340,hem,int(round((.340-hem)/q['dy']))+1)]
    if 'fold' in q:ys=np.sort(np.r_[ys[:-2],hem+.0135,hem+.0122,hem+.0109,ys[-1]])[::-1]   # 밑단 박음질 한 줄
    if 'pleat' in q:
        n,dp=q['pleat'];u=np.array([0,.30,.62,.90,.965]);of=np.array([-1.,-.60,-.26,0,-.62]);kk=np.array([.72,.93,1.,1.,.74]);th=(np.arange(n)[:,None]+u-.45).ravel()/n*2*np.pi;of=np.tile(of,n);kk=np.tile(kk,n)
    else:
        n,dp=q['fold'];th=np.arange(88)/88*2*np.pi;a=n*th+.55*np.sin(2*th+.6)+.35*np.sin(3*th);of=np.cos(a)*(.80+.20*np.sin(2*th+1.));kk=None
    S,C=np.sin(th),np.cos(th);P=[];K=[];m=len(th)
    for y in ys:
        hx,F,B=[float(v) for v in sec(q,np.array(y))];zc,b=(F+B)/2,(F-B)/2;e=2.55-.30*float(sm(.33,.24,y));r=(np.abs(S/hx)**e+np.abs(C/b)**e)**(-1/e);t=np.clip((.338-y)/(.338-hem),0,1)
        nx=S/hx*np.abs(S/hx)**(e-2);nz=C/b*np.abs(C/b)**(e-2);l=np.hypot(nx,nz);nx,nz=nx/l,nz/l
        if 'pleat' in q:d=dp*(.10+.90*t**.85)*(y<.341);o=(of+.55)*d;k=1-(1-kk)*min(1,t*5)
        else:d=dp*t**1.15;o=of*d;k=1-.30*t**.7*np.clip(-of,0,1)**1.3
        P.append(np.stack([r*S+nx*o,0*th+y,zc+r*C+nz*o],1));K.append(k*np.ones(m)*(.80 if abs(y-.3660)<.003 or 'fold' in q and abs(y-hem-.0122)<.0003 else 1))
    P=np.array(P);nr=len(ys)
    # 단: 안으로 접는다
    L=P[-1];c=np.array([0,0,(L[:,2].max()+L[:,2].min())/2]);d=L-c;d[:,1]=0;d/=np.linalg.norm(d,axis=1)[:,None]
    P=np.concatenate([P,[L-d*.0009-[0,.0016,0],L-d*.0034-[0,.0024,0],L-d*.0058-[0,.0014,0],L-d*.0066+[0,.0030,0],L-d*.0066+[0,.0140,0]]]);K+=[K[-1]*1.,K[-1]*.90,K[-1]*.68,K[-1]*.60,K[-1]*.55]
    W0=P[0];d=W0-np.array([0,0,ZC]);d[:,1]=0;d/=np.linalg.norm(d,axis=1)[:,None];P=np.concatenate([[W0-d*.0046-[0,.014,0],W0-d*.0040+[0,.0010,0],W0-d*.0010+[0,.0012,0]],P]);K=[K[0]*.6,K[0]*.85,K[0]]+K;R=len(P)
    X=P.reshape(-1,3);Q=np.array([[a*m+i,(a+1)*m+i,(a+1)*m+(i+1)%m,a*m+(i+1)%m] for a in range(R-1) for i in range(m)])
    N=np.zeros_like(X);fn=np.cross(X[Q[:,2]]-X[Q[:,0]],X[Q[:,3]]-X[Q[:,1]])
    mid=Q[(R//2)*m+3];s=np.sign(fn[(R//2)*m+3]@(X[mid].mean(0)-[0,X[mid][:,1].mean(),ZC]))
    if s<0:Q=Q[:,::-1];fn=-fn
    for k in range(4):np.add.at(N,Q[:,k],fn)
    N/=np.linalg.norm(N,axis=1)[:,None]
    # 단면은 바로 아래를 보면 까맣게 죽어 두께가 아니라 선으로 보인다: 옆을 보게 기울여 천 색이 돌게
    e=np.arange(len(X)).reshape(-1,m)[-5:-2].ravel();o_=X[e]-[0,0,ZC];o_[:,1]=0;o_/=np.linalg.norm(o_,axis=1)[:,None];N[e]=N[e]*[1,.30,1]+o_*.45;N[e]/=np.linalg.norm(N[e],axis=1)[:,None]
    # 무게: 0 골반 1 허리 13·14 왼 허벅지·정강이 16·17 오른쪽
    x,y,z=X.T;y_=np.maximum(y,hem);W=np.zeros((len(X),18));pel=np.interp(y_,[.215,.25,.27,.29,.31,.33,.35,.37],[.10,.16,.26,.42,.60,.78,.92,1.]);wst=sm(.355,.40,y_)*.28;lf=sm(-.095,.095,x);kn=sm(.205,.128,y_)*.88
    W[:,0]=pel*(1-wst);W[:,1]=pel*wst
    for a,b,c_ in((13,14,lf),(16,17,1-lf)):W[:,a]=(1-pel)*c_*(1-kn);W[:,b]=(1-pel)*c_*kn
    J=np.argsort(-W,axis=1)[:,:4];w=np.take_along_axis(W,J,1);w/=w.sum(1)[:,None];wi=np.round(w*255).astype(int);wi[:,0]+=255-wi.sum(1)
    print(nm,'점',len(X),'사각형',len(Q))
    ly,L_=lattice(q);uu=np.tile((th/(2*np.pi)*M)%M,R);vv=np.interp(-np.clip(y,ly[-1],ly[0]),-ly,np.arange(len(ly)))
    return dict(M=M,L=b64(np.round(L_.ravel()*16384),'<i2'),uv=b64(np.round(np.stack([uu,vv],1).ravel()*1024),'<u2'),T=[T[k] for k in 'xfb'],p=b64(np.round(X.ravel()*16384),'<i2'),n=b64(np.round(N.ravel()*127),'i1'),i=b64(np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]],1).ravel(),'<u2'),j=b64(J,'u1'),w=b64(wi,'u1'),k=b64(np.round(np.array(K).ravel()*255),'u1'))
if __name__=='__main__':
    G=json.load(open(GJ));G['n2']['skirts']={k:build(k) for k in SK};json.dump(G,open(GJ,'w'),ensure_ascii=False,separators=(',',':'))
