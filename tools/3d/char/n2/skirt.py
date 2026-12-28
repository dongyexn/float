"""치마(2026-12-27): 롱·숏은 A라인(부드러운 주름), 테니스는 칼주름. 완성 자리에 한 바퀴를 바로 그린다. 허리~엉덩이는 바지(jeans)와 같은 단면이라 윗옷·넣어 입기가 그대로 맞는다.
 python3 skirt.py → ../n1game.json의 n2.skirts. 모양은 SK의 숫자만 고친다"""
import numpy as np,json,base64
from body import sm
from pants import FIT,GJ,ZC
b64=lambda a,t:base64.b64encode(np.asarray(a).astype(t).tobytes()).decode()
T=FIT['jeans']
# 단면(높이별): hx 옆 반폭, F 앞, B 뒤
# 2026-12-28 사용자: 스커트 전체적으로 통 줄이기
SK={'숏스커트':dict(hem=.2060,y=[.340,.318,.290,.255,.2060],hx=[.1212,.1232,.1280,.1345,.1425],F=[.1862,.1870,.1876,.1880,.1885],B=[.0072,.0064,.0054,.0044,.0034],fold=(8,.0010),box=tuple((k+.5)*np.pi/4 for k in range(8)),dy=.0095),   # 요크 + 넓은 박스 주름 여덟
 '롱스커트':dict(hem=.1330,y=[.340,.318,.290,.240,.180,.1330],hx=[.1212,.1242,.1295,.1385,.1475,.1555],F=[.1862,.1882,.1908,.1948,.1990,.2025],B=[.0072,.0054,.0020,-.0025,-.0072,-.0110],fold=(14,.0080),tuck=1,dy=.0090),   # 핀턱에서 풀리는 롱 플레어
 '티어드 스커트':dict(hem=.1330,y=[.340,.318,.290,.240,.180,.1330],hx=[.1212,.1236,.1280,.1360,.1435,.1500],F=[.1862,.1878,.1900,.1935,.1970,.2000],B=[.0072,.0058,.0030,-.0008,-.0050,-.0085],fold=(9,.0045),tier=(.2830,.2080),dy=.0090),   # 3단 셔링(롱스커트로만 부르기엔 다른 스타일). 윗단은 윗옷 밑단이 놓이는 자리라 차분하게
 '테니스 스커트':dict(hem=.2080,y=[.340,.318,.290,.255,.2080],hx=[.1214,.1256,.1328,.1420,.1520],F=[.1862,.1892,.1932,.1980,.2030],B=[.0072,.0042,.0002,-.0050,-.0105],pleat=(24,.0084),dy=.0100)}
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
        t=np.clip((.338-y)/(.338-q['hem']),0,1);o=-.45*q['pleat'][1]*(.10+.90*t**.85)*(y<.339) if 'pleat' in q else -.9*q['fold'][1]*t**1.15-(.0068*t if 'box' in q else 0);nx=S/hx*np.abs(S/hx)**(e-2);nz=C/b*np.abs(C/b)**(e-2);l=np.hypot(nx,nz);L.append(np.stack([r*S+nx/l*o,0*th+y,zc+r*C+nz/l*o],1))
    return ys,np.array(L)
def build(nm):
    q=SK[nm];hem=q['hem'];ys=np.r_[np.linspace(.392,.340,7)[:-1],np.linspace(.340,hem,int(round((.340-hem)/q['dy']))+1)]
    BT,TR,TK='box' in q,'tier' in q,'tuck' in q
    ins=lambda a,near:np.sort(np.r_[[v for v in ys if min(abs(v-w) for w in a)>near],a])[::-1]
    if BT:ys=ins([.3672,.3660,.3648,.3636,.3166,.3154,.3142,.3130,.3120,.3106,.3080,hem+.0125,hem+.0113,hem+.0101],.0024)   # 허리단 · 넓은 단
    if TK:ys=ins([.3672,.3660,.3648,.3636,.3600,hem+.0125,hem+.0113,hem+.0101],.0022)
    if TR:ys=ins([.3672,.3660,.3648,.3636]+[t+d for t in q['tier'] for d in(.0016,.0004,-.0008,-.0030,-.0062)]+[hem+.0100,hem+.0088,hem+.0076],.0022)
    if 'pleat' in q:
        n,dp=q['pleat'];u=np.array([0,.30,.62,.90,.965]);of=np.array([-1.,-.60,-.26,0,-.62]);kk=np.array([.72,.93,1.,1.,.74]);th=(np.arange(n)[:,None]+u-.45).ravel()/n*2*np.pi;of=np.tile(of,n);kk=np.tile(kk,n)
    elif BT:
        n,dp=q['fold'];SM=[]   # 맞주름은 다섯 줄(BX)이 밑으로 갈수록 벌어진다
        wr=lambda a:(np.asarray(a)+np.pi)%(2*np.pi)-np.pi;BX=[-1.6,-1.3,-1.,-.86,0,.86,1.,1.3,1.6];pa=[(float(wr(a)),c) for a in q['box'] for c in BX];ad=np.array([wr(a+d) for a in SM for d in(-.014,0,.014)])
        base=wr(np.arange(84)/84*2*np.pi);base=np.array([v for v in base if np.abs(wr(v-np.array(q['box']))).min()>.185])
        al=sorted([(v,v,9.) for v in np.r_[base,ad]]+[(a+c*.03,a,c) for a,c in pa]);th=np.array([v[0] for v in al]);ta=np.array([v[1] for v in al]);tc=np.array([v[2] for v in al]);kk=None
        near=lambda a:np.abs(wr(th-a));of=np.cos(n*(th-np.pi/6))*(.7+.3*np.cos(th))
    else:
        n,dp=q['fold'];m=152;th=np.arange(m)/m*2*np.pi;kk=None;a=n*th+.55*np.sin(2*th+.6)+.35*np.sin(3*th);of=np.cos(a)
        ga=lambda s_:np.cos(30*th+1.1*np.sin(3*th+s_)+.7*np.sin(5*th+2*s_))*(.75+.25*np.sin(4*th+s_))   # 셔링: 폭이 고르지 않은 잔주름
    P=[];K=[];m=len(th);TH=[]
    for y in ys:
        if BT:bx=np.clip((.3125-y)/(.3125-hem),0,1);ed=.150 if y>.3136 else .010+.150*bx**.85;th=np.where(tc<5,ta+np.where(np.abs(tc)<=1,tc*ed,np.sign(tc)*(ed+(.185-ed)*(np.abs(tc)-1)/.9)),ta)
        S,C=np.sin(th),np.cos(th);TH.append(th)
        hx,F,B=[float(v) for v in sec(q,np.array(y))];zc,b=(F+B)/2,(F-B)/2;e=2.55-.30*float(sm(.33,.24,y));r=(np.abs(S/hx)**e+np.abs(C/b)**e)**(-1/e);t=np.clip((.338-y)/(.338-hem),0,1)
        nx=S/hx*np.abs(S/hx)**(e-2);nz=C/b*np.abs(C/b)**(e-2);l=np.hypot(nx,nz);nx,nz=nx/l,nz/l;k=np.ones(m)
        if 'pleat' in q:d=dp*(.10+.90*t**.85)*(y<.341);o=(of+.55)*d;k=1-(1-kk)*min(1,t*5)
        elif BT:
            o=of*dp*t**1.2;k=1-.06*t*np.clip(-of,0,1)
            if y>.3642:o=o+.0010;k=k*(.70 if abs(y-.3648)<.0004 else 1)     # 허리단
            elif y>.3630:k=k*.72
            else:
                yk=y>.3136;inn=(np.abs(tc)<.9)&(not yk);o=o+(.0005 if yk else 0)-inn*(.0010+.0078*bx**.7)-(.0008 if abs(y-.3130)<.0003 else 0)
                k=k*np.where(inn,.66-.10*(1-bx),1)*np.where((np.abs(np.abs(tc)-1)<.01)&(not yk),.90,1)*(.70 if abs(y-.3130)<.0003 else .84 if abs(y-.3154)<.0003 else 1)*(1 if yk else 1-.16*np.exp(-(.3130-y)/.006))   # 요크 · 맞주름 안쪽
            if abs(y-hem-.0113)<.0003:k=k*.76
        elif TK:
            g=n*th/2;val=np.exp(-(np.abs(np.sin(g))/.26)**2);u=np.clip((.3636-y)/(.3636-hem),0,1);tk=np.clip(1-u/.34,0,1)**.7*(y<.3634)   # 핀턱: 위 3할에서 끝난다
            a=11*th+.80*np.sin(2*th+.9)+.55*np.sin(3*th+2.1);am=.62+.38*np.sin(4*th+1.3)*np.cos(th+.4);vl=np.exp(-(np.sin(a/2)/.42)**2)*am;fl=dp*np.clip((u-.06)/.94,0,1)**.95   # 그 아래는 폭과 깊이가 고르지 않은 주름: 골은 좁고 등은 넓다
            o=-.0019*val*tk+(.25-1.55*vl)*fl;k=1-.46*val*tk-.40*vl*np.clip(u*2.2,0,1)
            k=k*(1-.20*np.exp(-(.3636-y)/.0060)*(y<.3634))
            if y>.3642:o=0*th+.0010;k=np.ones(m)*(.70 if abs(y-.3648)<.0004 else 1)
            if abs(y-hem-.0113)<.0003:k=k*.74
        else:
            tops=[.3636]+list(q['tier']);bots=list(q['tier'])+[hem];i=0
            while i<2 and y<q['tier'][i]-.0002:i+=1
            top,bot=tops[i],bots[i];v=np.clip((top-y)/(top-bot),0,1);G=ga(1.7*i+.4);am=.0024*np.exp(-v*2.0)+.0007;am*=np.clip((top-y)/.0028,0,1);ts=[.30,.90,1.][i];w=(.0008+.0050*v**1.2*(.55+.45*t))*(.5 if i==0 else 1)
            o=G*am*ts+of*w*min(1,t*3)+.0020*(i-1+np.clip((top-y)/.0060,0,1) if i else 0)-(.0010 if i else 0)*np.clip(v*3,0,1);k=1-ts*(.34*np.exp(-v*1.3)+.12)*np.clip(-G,0,1)**1.2*np.clip((top-y)/.002,0,1)-.24*np.clip(-of,0,1)*v
            k=k*(1-(.30 if i else .16)*np.exp(-(top-y)/.0065))*(y<.3636)+(y>=.3636)*1.
            if y>.3642:o=0*th+.0010;k=np.ones(m)*(.70 if abs(y-.3648)<.0004 else 1)
            for tt in q['tier']:
                if abs(y-tt-.0004)<.0003:k=k*.76   # 단 사이 이음 골
            if abs(y-hem-.0088)<.0003:k=k*.78
        yy_=0*th+y-(.0105*np.abs(C)**1.6*np.exp(-((y-.3130)/.020)**2) if BT else 0)   # 요크선: 앞뒤 가운데가 내려온 곡선
        P.append(np.stack([r*S+nx*o,yy_,zc+r*C+nz*o],1));K.append(k*np.ones(m)*(.80 if 'pleat' in q and abs(y-.3660)<.003 else 1))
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
    ly,L_=lattice(q);TH=[TH[0]]*3+TH+[TH[-1]]*5;uu=(np.concatenate(TH)/(2*np.pi)*M)%M;yy=y
    vv=np.interp(-np.clip(yy,ly[-1],ly[0]),-ly,np.arange(len(ly)))
    return dict(M=M,L=b64(np.round(L_.ravel()*16384),'<i2'),uv=b64(np.round(np.stack([uu,vv],1).ravel()*1024),'<u2'),T=[T[k] for k in 'xfb'],p=b64(np.round(X.ravel()*16384),'<i2'),n=b64(np.round(N.ravel()*127),'i1'),i=b64(np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]],1).ravel(),'<u2'),j=b64(J,'u1'),w=b64(wi,'u1'),k=b64(np.round(np.clip(np.concatenate([np.ravel(v) for v in K]),0,1)*255),'u1'))
if __name__=='__main__':
    G=json.load(open(GJ));G['n2']['skirts']={k:build(k) for k in SK};json.dump(G,open(GJ,'w'),ensure_ascii=False,separators=(',',':'))
