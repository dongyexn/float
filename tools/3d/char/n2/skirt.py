"""치마(2026-12-27): 롱·숏은 A라인(부드러운 주름), 테니스는 칼주름. 완성 자리에 한 바퀴를 바로 그린다. 허리~엉덩이는 바지(jeans)와 같은 단면이라 윗옷·넣어 입기가 그대로 맞는다.
 python3 skirt.py → ../n1game.json의 n2.skirts. 모양은 SK의 숫자만 고친다"""
import numpy as np,json,base64
from body import sm
from pants import FIT,GJ,ZC
b64=lambda a,t:base64.b64encode(np.asarray(a).astype(t).tobytes()).decode()
T=FIT['jeans']
# 단면(높이별): hx 옆 반폭, F 앞, B 뒤
SK={'숏스커트':dict(hem=.2060,y=[.340,.318,.290,.255,.2060],hx=[.1212,.1250,.1312,.1395,.1480],F=[.1862,.1895,.1938,.1990,.2045],B=[.0072,.0045,-.0010,-.0080,-.0145],fold=(6,.0046),btn=1,dy=.0095),   # 통을 줄임(사용자 2026-12-27)
 '롱스커트':dict(hem=.1330,y=[.340,.318,.290,.240,.180,.1330],hx=[.1212,.1258,.1328,.1440,.1560,.1680],F=[.1862,.1900,.1945,.2020,.2105,.2190],B=[.0072,.0040,-.0015,-.0095,-.0185,-.0275],fold=(11,.0072),tier=(.2720,.2030),dy=.0090),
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
        t=np.clip((.338-y)/(.338-q['hem']),0,1);o=-.45*q['pleat'][1]*(.10+.90*t**.85)*(y<.339) if 'pleat' in q else -.9*q['fold'][1]*t**1.15-(.0012*t if 'btn' in q else 0);nx=S/hx*np.abs(S/hx)**(e-2);nz=C/b*np.abs(C/b)**(e-2);l=np.hypot(nx,nz);L.append(np.stack([r*S+nx/l*o,0*th+y,zc+r*C+nz/l*o],1))
    return ys,np.array(L)
def build(nm):
    q=SK[nm];hem=q['hem'];ys=np.r_[np.linspace(.392,.340,7)[:-1],np.linspace(.340,hem,int(round((.340-hem)/q['dy']))+1)]
    BT,TR='btn' in q,'tier' in q
    ins=lambda a,near:np.sort(np.r_[[v for v in ys if min(abs(v-w) for w in a)>near],a])[::-1]
    if BT:ys=ins([.3672,.3660,.3648,.3636,hem+.0205,hem+.0190,hem+.0182,hem+.0166,hem+.0154,hem+.0142],.0026)   # 허리단 · 넓은 단
    if TR:ys=ins([.3672,.3660,.3648,.3636]+[t+d for t in q['tier'] for d in(.0016,.0004,-.0008,-.0030,-.0062)]+[hem+.0100,hem+.0088,hem+.0076],.0022)
    if 'pleat' in q:
        n,dp=q['pleat'];u=np.array([0,.30,.62,.90,.965]);of=np.array([-1.,-.60,-.26,0,-.62]);kk=np.array([.72,.93,1.,1.,.74]);th=(np.arange(n)[:,None]+u-.45).ravel()/n*2*np.pi;of=np.tile(of,n);kk=np.tile(kk,n)
    elif BT:
        n,dp=q['fold'];PW=.150   # 앞단추 단의 반폭(라디안)
        SM=[.80,-.80,2.36,-2.36,np.pi];ad=[e*PW+d for e in(-1,1) for d in(-.012,0,.012)]+[e*(PW-.034)+d for e in(-1,1) for d in(-.009,0,.009)]+[a+d for a in SM for d in(-.014,0,.014)]
        wr=lambda a:(np.asarray(a)+np.pi)%(2*np.pi)-np.pi;base=wr(np.arange(84)/84*2*np.pi);ad=wr(np.array(ad));base=np.array([v for v in base if np.abs(wr(v-ad)).min()>.030]);th=np.sort(np.r_[base,ad]);kk=None
        near=lambda a:np.abs(wr(th-a));of=np.cos(n*(th-np.pi/6))*(.7+.3*np.cos(th))
    else:
        n,dp=q['fold'];m=152;th=np.arange(m)/m*2*np.pi;kk=None;a=n*th+.55*np.sin(2*th+.6)+.35*np.sin(3*th);of=np.cos(a)
        ga=lambda s_:np.cos(38*th+1.1*np.sin(3*th+s_)+.7*np.sin(5*th+2*s_))*(.75+.25*np.sin(4*th+s_))   # 셔링: 폭이 고르지 않은 잔주름
    S,C=np.sin(th),np.cos(th);P=[];K=[];m=len(th)
    for y in ys:
        hx,F,B=[float(v) for v in sec(q,np.array(y))];zc,b=(F+B)/2,(F-B)/2;e=2.55-.30*float(sm(.33,.24,y));r=(np.abs(S/hx)**e+np.abs(C/b)**e)**(-1/e);t=np.clip((.338-y)/(.338-hem),0,1)
        nx=S/hx*np.abs(S/hx)**(e-2);nz=C/b*np.abs(C/b)**(e-2);l=np.hypot(nx,nz);nx,nz=nx/l,nz/l;k=np.ones(m)
        if 'pleat' in q:d=dp*(.10+.90*t**.85)*(y<.341);o=(of+.55)*d;k=1-(1-kk)*min(1,t*5)
        elif BT:
            o=of*dp*t**1.2;k=1-.12*t*np.clip(-of,0,1)
            if y>.3642:o=o+.0010;k=k*(.70 if abs(y-.3648)<.0004 else 1)     # 허리단
            elif y>.3630:k=k*.72
            else:
                pk=np.clip((PW+.002-near(0))/.010,0,1);o=o+.0026*pk;k=k*np.where((near(0)>PW-.004)&(near(0)<PW+.016),.66,1)   # 앞단
                k=k*np.where(np.abs(near(0)-(PW-.034))<.004,.76,1)   # 앞단 박음질
                for a in SM:g=near(a)<.004;o=o-.0012*g;k=k*np.where(g,.62,1)   # 절개선
            if y<hem+.0196:o=o+.0014
            if abs(y-hem-.0182)<.0003:k=k*.66
            if abs(y-hem-.0154)<.0003:k=k*.76
        else:
            tops=[.3636]+list(q['tier']);bots=list(q['tier'])+[hem];i=0
            while i<2 and y<q['tier'][i]-.0002:i+=1
            top,bot=tops[i],bots[i];v=np.clip((top-y)/(top-bot),0,1);G=ga(1.7*i+.4);am=.0024*np.exp(-v*2.0)+.0007;am*=np.clip((top-y)/.0028,0,1);w=.0010+.0062*v**1.2*(.55+.45*t)
            o=G*am+of*w*min(1,t*3)+.0024*i-(.0016 if i else 0)*np.clip(v*3,0,1);k=1-(.36*np.exp(-v*1.1)+.16)*np.clip(-G,0,1)**1.2*np.clip((top-y)/.002,0,1)-.24*np.clip(-of,0,1)*v
            k=k*(1-.36*np.exp(-(top-y)/.0065))*(y<.3636)+(y>=.3636)*1.
            if y>.3642:o=0*th+.0010;k=np.ones(m)*(.70 if abs(y-.3648)<.0004 else 1)
            for tt in q['tier']:
                if abs(y-tt-.0004)<.0003:o=o-.0010;k=k*.66   # 단 사이 이음 골
            if abs(y-hem-.0088)<.0003:k=k*.78
        P.append(np.stack([r*S+nx*o,0*th+y,zc+r*C+nz*o],1));K.append(k*np.ones(m)*(.80 if 'pleat' in q and abs(y-.3660)<.003 else 1))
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
    nb=len(X);uvb=None
    if BT:   # 단추: 허리단 하나 + 앞단 셋. 자리마다 한 점(uv)에 붙어 천과 함께 움직인다
        Yb=[.3785]+list(np.linspace(.3330,hem+.0360,3));NA,XB,NBt,QB,UV=12,[],[],[],[]
        gi=np.argmin(np.abs(th));fr=X.reshape(-1,m,3)[3:3+len(ys),gi]
        for y in Yb:
            z=np.interp(-y,-fr[:,1],fr[:,2]);sl=(np.interp(-(y-.006),-fr[:,1],fr[:,2])-np.interp(-(y+.006),-fr[:,1],fr[:,2]))/.012;n_=np.array([0,sl,1.]);n_/=np.linalg.norm(n_);up=np.array([0,n_[2],-n_[1]]);c0=np.array([0,y,z]);st0=nb+len(XB)
            for rr,h,nr_ in((.0068,-.0004,.9),(.0070,.0016,.75),(.0058,.0028,.35),(.0046,.0024,-.15),(.0,.0022,0)):
                for a in range(NA):
                    A=a/NA*2*np.pi;d=np.array([np.cos(A),0,0])+up*np.sin(A);XB.append(c0+d*rr+n_*h);v=d*nr_+n_*(1-abs(nr_)*.6);NBt.append(v/np.linalg.norm(v));UV.append(y)
            for a in range(4):
                for i in range(NA):QB.append([st0+a*NA+i,st0+a*NA+(i+1)%NA,st0+(a+1)*NA+(i+1)%NA,st0+(a+1)*NA+i])
        X=np.concatenate([X,XB]);N=np.concatenate([N,NBt]);Q=np.concatenate([Q,QB]);K.append(np.ones(len(XB)));uvb=np.array(UV)
    # 무게: 0 골반 1 허리 13·14 왼 허벅지·정강이 16·17 오른쪽
    x,y,z=X.T;y_=np.maximum(y,hem);W=np.zeros((len(X),18));pel=np.interp(y_,[.215,.25,.27,.29,.31,.33,.35,.37],[.10,.16,.26,.42,.60,.78,.92,1.]);wst=sm(.355,.40,y_)*.28;lf=sm(-.095,.095,x);kn=sm(.205,.128,y_)*.88
    W[:,0]=pel*(1-wst);W[:,1]=pel*wst
    for a,b,c_ in((13,14,lf),(16,17,1-lf)):W[:,a]=(1-pel)*c_*(1-kn);W[:,b]=(1-pel)*c_*kn
    J=np.argsort(-W,axis=1)[:,:4];w=np.take_along_axis(W,J,1);w/=w.sum(1)[:,None];wi=np.round(w*255).astype(int);wi[:,0]+=255-wi.sum(1)
    print(nm,'점',len(X),'사각형',len(Q))
    ly,L_=lattice(q);uu=np.tile((th/(2*np.pi)*M)%M,R);yy=y
    if uvb is not None:uu=np.r_[uu,np.zeros(len(uvb))];yy=np.r_[y[:nb],uvb]
    vv=np.interp(-np.clip(yy,ly[-1],ly[0]),-ly,np.arange(len(ly)))
    return dict(nb=nb,M=M,L=b64(np.round(L_.ravel()*16384),'<i2'),uv=b64(np.round(np.stack([uu,vv],1).ravel()*1024),'<u2'),T=[T[k] for k in 'xfb'],p=b64(np.round(X.ravel()*16384),'<i2'),n=b64(np.round(N.ravel()*127),'i1'),i=b64(np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]],1).ravel(),'<u2'),j=b64(J,'u1'),w=b64(wi,'u1'),k=b64(np.round(np.clip(np.concatenate([np.ravel(v) for v in K]),0,1)*255),'u1'))
if __name__=='__main__':
    G=json.load(open(GJ));G['n2']['skirts']={k:build(k) for k in SK};json.dump(G,open(GJ,'w'),ensure_ascii=False,separators=(',',':'))
