"""바람막이·트렌치코트·떡볶이 코트에 얹는 조각(2027-01-02). 몸판은 jacket.py 바람막이·트렌치·떡볶이. 순서: jacket.py 바람막이 · jacket.py 트렌치 → coats.py
   바람막이: 목까지 올린 지퍼, 스탠드칼라, 등 뒤로 넘긴 얇은 후드와 조임끈, 비스듬한 주머니, 왼가슴 구름. 배색은 char.js jkSh(oW<0)가 칠한다.
트렌치·떡볶이 코트: 덧댄 천은 plate()가 얇고 또렷한 모서리로 짓고, 박음선·모서리는 몸판과 같은 재질(char.js bzMat)이 긋는다."""
import sys;sys.argv=sys.argv[:1]
from rain import *
from clergy import mid,tail,relax,even
from lapel import *
LOGO=(.0880,.5240)
def welt(TB,s,a,b,w,th=.0040,of=.0004,n=16):
    """비스듬한 입술 주머니: a(위) → b(아래)를 따라 곧은 띠"""
    a,b=np.array(a),np.array(b);d=un(b-a);e=np.array([-d[1],d[0]]);vs=np.r_[-1,-.9,-.4,.4,.9,1];G=[];N=[]
    for t in np.r_[0,.03,np.linspace(.1,.9,n-4),.97,1]:r=[TB.at(s*(a+(b-a)*t+e*w/2*v)[0],(a+(b-a)*t+e*w/2*v)[1]) for v in vs];G.append([q for q,_ in r]);N.append([m for _,m in r])
    G,N=np.array(G),np.array(N);return sheet(G+N*of,N,[TB.wt(x) for x in G.reshape(-1,3)],th)
def rod(T,X,r,w,k=8):X=np.array(X);e=ends(pipe(X,r,k),X,r*.6);return solid(T,e,[1]*len(e),w)
def wind():
    T,TB,TA=skin('바람막이');O={}
    O['지퍼']=out(join([strip(TB,.6060,.3275,.0072,.0024)]),T);q,n=mid(TB,.5760);w=TB.wt(TB.at(.008,.5760)[0])
    u=np.array([1.,0,0]);v=un(np.cross(n,u));R=[q+n*(.0034+d)+u*(.0042*k)*np.cos(a)[:,None]+v*(.0105*k*np.sin(a)[:,None]-.0060) for a in[np.arange(20)/20*2*np.pi] for k,d in((.9,-.001),(1.,.0006),(.9,.0022),(.5,.0026))];O['손잡이']=out(join([solid(T,R,[.8,1,1,1],w)]),T)
    O['깃']=out(join([stand(T,.0260)]),T);O['후드']=hood(T,e=.0005)
    O['주머니']=out(join([welt(TB,s,(.0800,.4420),(.1060,.3780),.0110) for s in(1,-1)]),T)
    L=[]
    for s in(1,-1):
        y=np.linspace(.5930,.5350,16);X=np.array([TB.at(s*(.0200+.0030*np.sin((.593-a)*60)),a) for a in y]);P=X[:,0]+X[:,1]*.0050;L.append(rod(T,P,.0021,TB.wt(P[6])));e=P[-1];L.append(rod(T,[e+[0,.002,0],e-[0,.004,0],e-[0,.010,0]],.0038,TB.wt(e)))
    O['끈']=out(join(L),T)
    O['구름']=out(join([emblem(TB,*LOGO,1.15,of=.0006,iso=1)]),T);return O
Ek=lambda e:float(np.clip((e+.004)/.0142,0,1))   # 가장자리까지의 거리 → 밝기 자리(char.js bzG)
def mend(TB,hm=0):
    """앞 가운데 틈(겹이 갈라진 자리)은 양옆에서 받아 잇는다: 그대로 재면 앞판에 울퉁불퉁한 줄이 선다"""
    at0=TB.at
    def low(x,y,back):   # 밑단에서 겉면이 안으로 말린다: 그 위 결대로 곧게 내려 잰다
        if not hm or y>hm+.0060:return at0(x,y,back)
        (a,n),(b,_)=at0(x,hm+.0060,back),at0(x,hm+.0160,back);return a+(a-b)*((hm+.0060-y)/.0100),n
    def at(x,y,back=0):
        if abs(x)>.0100:return low(x,y,back)
        (a,n),(b,m)=low(.0100,y,back),low(-.0100,y,back);k=(x+.0100)/.0200;q=b*(1-k)+a*k;return np.array([x,y,q[2]]),un(m*(1-k)+n*k)
    TB.at=at
def grid(P,N,E,w,wrap=0):
    """점 격자 → (점, 면, 무게, 거리). 첫·끝 줄은 겉면에 묻힌 테"""
    P,N,E=np.array(P),np.array(N),np.array(E);n,m=P.shape[:2];Q=[[a*m+i,(a+1)*m+i,(a+1)*m+(i+1)%m,a*m+(i+1)%m] for a in range(n-1) for i in range(m if wrap else m-1)];p=P.reshape(-1,3);mm=m if wrap else m-1;q=Q[(n//2)*mm+m//2];nn=np.cross(p[q[2]]-p[q[0]],p[q[3]]-p[q[1]])
    if nn@N[n//2,m//2]<0:Q=[f[::-1] for f in Q]
    return p,Q,[w(x) for x in p],[Ek(e) for e in E.ravel()]
def plate(TB,xl,xr,yt,yb,th=.0024,of=.0004,fl=0,fr=0,ft=0,fb=0,nu=15,nv=17,back=0,rc=0.,fw=.55,sb=1):
    """몸판에 덧댄 천 한 장: 모서리는 얇고 또렷하게, 박음선은 셰이더가 긋는다. xl·xr = f(v), yt·yb = f(x). fl·fr·ft·fb: 그 끝은 떨어지지 않고 몸판 속으로 스민다(이어진 천, fw: 스미는 너비의 몫). sb=0: 아래 끝에는 박음선을 긋지 않는다(밑단은 몸판 접음선이 이어진다). rc: 아래 모서리 둥글기"""
    f=lambda c:c if callable(c) else (lambda _:c);xl,xr,yt,yb=map(f,(xl,xr,yt,yb));W_=abs(xr(.5)-xl(.5));H_=abs(yt((xl(.5)+xr(.5))/2)-yb((xl(.5)+xr(.5))/2))
    def ax(L,n,a,b):
        A=[(0,-1)]+[(d/L,0) for d in(0,.0011,.0038)] if not a else [(0,0)];B=[(0,-1)]+[(d/L,0) for d in(0,.0011,.0038)] if not b else [(0,0)];lo,hi=A[-1][0],1-B[-1][0];return A+[(t,0) for t in np.linspace(lo,hi,n)[1:-1]]+[(1-t,k) for t,k in B[::-1]]
    U_,V_=ax(W_,nu,fl,fr),ax(H_,nv,ft,fb);P=[];N=[];E=[]
    for v,kv in V_:
        r=[];nr=[];er=[]
        for u,ku in U_:
            x=xl(v)+(xr(v)-xl(v))*u;dx=[9 if fl else u*W_,9 if fr else (1-u)*W_];y0,y1=yt(x),yb(x)
            if rc and min(dx)<rc:y1=y1+(rc-np.sqrt(max(0,rc*rc-(rc-min(dx))**2)))
            y=y0+(y1-y0)*v;dy=[9 if ft else v*H_,9 if fb else (1-v)*H_];ee=min(dx+[dy[0],dy[1] if sb else 9]);e=min(dx+dy)
            if rc and dx and min(dx)<rc and dy[1]<rc:e=min(e,max(0,rc-np.hypot(rc-min(dx),rc-min(dy[1],rc))))
            k=1.
            if fl:k*=float(sm(0,fw,u))
            if fr:k*=float(sm(1,1-fw,u))
            if ft:k*=float(sm(0,.35,v))
            if fb:k*=float(sm(1,.65,v))
            q,n=TB.at(x,y,back);h=-.0012 if ku<0 or kv<0 else -.0006+(of+.0006+th*min(1,.30+.70*min(1,e/.0011)))*k;r.append(q+n*h);nr.append(n);er.append(-.004 if ku<0 or kv<0 else min(ee,.0102) if k>.97 else .0102)
        P.append(r);N.append(nr);E.append(er)
    return grid(P,N,E,TB.wt)
def ring(TB,y0,y1,th=.0026,m=128,side=.0022,bump=None):
    """몸통을 도는 띠: 위아래 모서리가 또렷하고 박음선이 선다"""
    h=y1-y0;ys=[(y0,-1),(y0,0),(y0+.0010,0),(y0+.0036,0),((y0+y1)/2,0),(y1-.0036,0),(y1-.0010,0),(y1,0),(y1,-1)];a=np.arange(m)/m*2*np.pi;d=np.stack([np.sin(a),0*a,np.cos(a)],1);P=[];N=[];E=[];sd=side*np.clip((np.abs(np.sin(a))-.75)/.2,0,1)
    for y,k in ys:
        G=cast(TB,np.stack([0*a,y+0*a,0*a+ZC],1),d);n=un(np.array([TB.near(v)[1] for v in G])*[1,.3,1]);e=min(y-y0,y1-y);o=-.0012 if k<0 else th*(.30+.70*min(1,e/.0010));x=o+(sd if k==0 else 0)
        if bump is not None and k==0:x=x+np.array([bump(p) for p in G])
        P.append(G+n*np.reshape(x,(-1,1)) if np.ndim(x) else G+n*x);N.append(n);E.append([-.004 if k<0 else e]*m)
    return grid(P,N,E,TB.wt,1)
def cuff(TA,t0,t1,th=.0026,m=40):
    from body import AX
    L=[]
    for s in(1,-1):
        u=np.arange(m)/m*2*np.pi;P=[];N=[];E=[]
        for t,k in((t0,-1),(t0,0),(t0+.0010,0),(t0+.0036,0),(t1-.0036,0),(t1-.0010,0),(t1,0),(t1,-1)):
            c=AX.at(t);r=un(AX.ring(np.full(m,t),u,np.full(m,.02))-c)*[s,1,1];G=cast(TA,np.tile(c*[s,1,1],(m,1)),r);e=min(t-t0,t1-t);P.append(G+r*(-.0012 if k<0 else th*(.30+.70*min(1,e/.0010))));N.append(r);E.append([-.004 if k<0 else e]*m)
        L.append(grid(P,N,E,TA.wt,1))
    return L
def epau(T,s,x0=.1080,x1=.1500,w=.0150,zc=.0960,th=.0026):
    """견장: 목 쪽 끝이 뾰족한 납작한 띠"""
    L=x1-x0;us=[(0,-1)]+[(d/L,0) for d in(0,.0011,.0038)]+[(t,0) for t in np.linspace(.2,.95,7)]+[(1,0)];ds=(0,.0011,.0038);vs=[(-1,-1)]+[(-1+d/w,0) for d in ds]+[(0,0)]+[(1-d/w,0) for d in ds[::-1]]+[(1,-1)];P=[];N=[];E=[]
    for u,ku in us:
        x=x0+L*u;ww=w*min(1,.42+.58*(u*L/.0130));r=[];nr=[];er=[]
        for v,kv in vs:
            q,n=topAt(T,s*x,zc+v*ww);e=min((1-abs(v))*ww,u*L);b=ku<0 or kv<0;r.append(q+n*(-.0012 if b else th*(.30+.70*min(1,e/.0011))));nr.append(n);er.append(-.004 if b else e)
        P.append(r);N.append(nr);E.append(er)
    return grid(P,N,E,T.wt)
def button(T,x,y,r,of,back=0):
    """테가 도드라진 넓적한 단추"""
    q,n=T.at(x,y,back);return solid(T,disc(q+n*of,n,[(r*.94,-.0020),(r,-.0002),(r*.97,.0012),(r*.84,.0017),(r*.74,.0010),(r*.40,.0008)],20),[.62,.9,1,1.,.80,.90],T.wt(q))
def trench():
    """레퍼런스: 넓게 벌어진 더블 단추, 한쪽이 덮는 곧은 앞선, 어깨의 건플랩과 등판, 견장, 조인 허리띠와 네모 버클, 비스듬한 입술 주머니, 소매 띠. 깃과 몸판은 블레이저(jacket.py suit)의 것 그대로"""
    T,TB,TA=skin('트렌치');mend(TB,.1840);mend(T,.1840);O={};Y0,Y1=.3860,.4080
    le=lambda x:float(np.interp(abs(x),[0,.004,.036,.072,.101,.117],[.4562,.4562,.4690,.4890,.5130,.5390]))   # 라펠 아랫선
    O['앞판']=out(join([plate(TB,-.0500,.0300,lambda x:le(x)+.0035,.1842,th=.0028,sb=0,fr=1,ft=1,nu=13,nv=44)]),T)
    O['건플랩']=out(join([plate(T,.0300,lambda v:.1225+.0070*v,lambda x:le(min(x,.114))+.0006,lambda x:float(PI([.030,.060,.090,.1265],[.4560,.4560,.4640,.4860])(x)),th=.0024,fl=1,ft=1,fr=1,nu=26,nv=14,fw=.10)]),T)
    O['등판']=out(join([plate(T,lambda v:-.1180-.0095*v,lambda v:.1180+.0095*v,lambda x:.5960-.0140*(abs(x)/.118)**4,lambda x:.4560+.0300*(abs(x)/.118)**2.2,th=.0028,ft=1,fl=1,fr=1,nu=40,nv=24,back=1,fw=.06)]),T)
    O['큰단추']=out(join([button(TB,s*.0300,y,.0078,.0040) for y in(.4330,.3480,.2900) for s in(1,-1)]),T)
    O['띠']=out(join([ring(TB,Y0,Y1,bump=lambda p:.0030*float(sm(-.075,-.045,p[0])*sm(.062,.040,p[0]))*(p[2]>.13))]),T)
    yc=(Y0+Y1)/2;q,n=mid(TB,yc);n=un(n);u=np.array([1.,0,0]);v=np.cross(n,u);w=TB.wt(TB.at(.008,yc)[0]);m=32;a=np.arange(m)/m*2*np.pi;r=(np.abs(np.cos(a))**7+np.abs(np.sin(a))**7)**(-1/7);h=(Y1-Y0)/2
    fr=lambda hw,hh,d:q+n*d+u*(hw*r*np.cos(a))[:,None]+v*(hh*r*np.sin(a))[:,None]
    R=[fr(.0168,h+.0034,.0062),fr(.0172,h+.0038,.0080),fr(.0166,h+.0032,.0096),fr(.0134,h+.0002,.0096),fr(.0128,h-.0004,.0080),fr(.0134,h+.0002,.0062)];P=np.vstack(R);k=6;Q=[[i*m+b,i*m+(b+1)%m,((i+1)%k)*m+(b+1)%m,((i+1)%k)*m+b] for i in range(k) for b in range(m)];z=Q[m];nn=np.cross(P[z[2]]-P[z[0]],P[z[3]]-P[z[1]])
    if nn@n<0:Q=[z[::-1] for z in Q]
    O['버클']=out(join([(P,Q,[w]*len(P),[1]*len(P)),rod(T,[q+n*.0088+u*x for x in(-.0010,.0060,.0136)],.0013,w)]),T)
    tl=lambda c:lambda v:.0440+c*.0098+.0140*v
    O['띠끝']=out(join([plate(TB,tl(-1),tl(1),Y0+.0060,.3130,th=.0026,of=.0036,ft=0,nu=5,nv=22)]),T)
    O['고리']=out(join([plate(TB,s*.0960-.0056,s*.0960+.0056,Y1+.0045,Y0-.0045,th=.0018,of=.0052,nu=3,nv=9) for s in(1,-1)]),T)
    O['견장']=out(join([epau(T,s) for s in(1,-1)]),T);L=[]
    for s in(1,-1):q,n=topAt(T,s*.1250,.0960);L.append(solid(T,disc(q+n*.0036,n,[(.0046,-.0016),(.0050,0),(.0046,.0012),(.0020,.0014)],16),[.7,1,1,.9],T.wt(q)))
    from body import AX
    for s in(1,-1):
        c=AX.at(.1665);x=cast(TA,[c*[s,1,1]],[un(np.array([s*.55,.1,.83]))])[0];nn=TA.near(x)[1];L.append(solid(T,disc(x+nn*.0036,nn,[(.0046,-.0016),(.0050,0),(.0046,.0012),(.0020,.0014)],16),[.7,1,1,.9],TA.wt(x)))
    O['잔단추']=out(join(L),T);O['소매띠']=out(join(cuff(TA,.1600,.1725)),T)
    sl=lambda s,c:lambda v:s*(.0820+.0230*v)+c*.0066
    O['주머니']=out(join([plate(TB,sl(s,-1),sl(s,1),.3560,.2960,th=.0026,nu=5,nv=18) for s in(1,-1)]),T);return O
def slab(T,q,n,u,v,X,th,w,K=(.62,.9,1,1.)):
    """윤곽 X(u,v 좌표)대로 오린 납작한 조각"""
    X=np.array(X);c=X.mean(0);S_=lambda k:c+(X-c)*k;return solid(T,[q+n*d+np.outer(S_(k)[:,0],u)+np.outer(S_(k)[:,1],v) for k,d in((.97,-.0016),(1.,.0004),(.95,th),(.5,th+.0002))],K,w)
def duffle():
    """레퍼런스: 두꺼운 모직, 어깨 요크 한 장(셰이더), 곧은 앞선, 가죽 조각에서 나온 두 줄 끈과 나무 토글, 덮개 달린 큰 주머니, 뒤로 넘긴 후드, 소매 띠"""
    T,TB,TA=skin('떡볶이');mend(TB,.2020);O={}
    O['앞판']=out(join([plate(TB,-.0190,.0400,.6040,.2022,th=.0034,sb=0,fr=1,ft=1,nu=11,nv=46)]),T)
    O['주머니']=out(join([plate(TB,s*.0840-.0345,s*.0840+.0345,.3420,.2640,th=.0034,nu=13,nv=14,rc=.0140) for s in(1,-1)]),T)
    O['뚜껑']=out(join([plate(TB,s*.0840-.0370,s*.0840+.0370,.3520,.3230,th=.0050,of=.0024,nu=13,nv=8,rc=.0080) for s in(1,-1)]),T)
    O['소매띠']=out(join(cuff(TA,.1590,.1715,th=.0030)),T)
    G=[];C_=[];B=[]
    for y in(.4900,.4250,.3600):
        q,n=mid(TB,y);n=un(n);ux=np.array([1.,0,0]);vx=np.cross(n,ux);w=TB.wt(TB.at(.012,y)[0])
        for s in(1,-1):   # 가죽: 바깥이 둥근 잎 모양, 안쪽은 곧다
            p,m=TB.at(s*.0430,y);uu=un(np.array([s,0,0])-m*(m[0]*s));vv=np.cross(m,uu);a=np.linspace(-np.pi/2,np.pi/2,15);X=[(-.0110+.0290*np.cos(t)**.85,.0132*np.sign(np.sin(t))*abs(np.sin(t))**.80) for t in a]+[(-.0130,.0074),(-.0135,0),(-.0130,-.0074)];B.append(slab(T,p+m*.0034*(s<0 or 1),m,uu,vv,X,.0024,TB.wt(p)))
        for s in(1,-1):   # 끈 두 줄: 가죽에서 나와 가운데에서 토글을 감는다
            pts=[]
            for k in(1,-1):
                X=[]
                for x in np.linspace(.0420,.0030,9):p,m=TB.at(s*x,y+k*(.0036-.0006*(x<.008)));X.append(p+m*(.0060+.0026*float(sm(.030,.006,x))))
                pts.append(X)
            C_.append(rod(T,pts[0]+pts[1][::-1],.0019,w,6))
        d=un(ux*.97+vx*.17);X=[];R=[];e1=un(np.cross(d,n));e2=np.cross(e1,d);a=np.arange(14)/14*2*np.pi   # 토글: 뿔처럼 한쪽이 굵고 가운데가 파였다
        for t,rr in((-.0212,.0010),(-.0206,.0030),(-.0184,.0045),(-.0120,.0053),(-.0030,.0054),(-.0016,.0049),(.0016,.0048),(.0030,.0052),(.0110,.0045),(.0190,.0034),(.0222,.0024),(.0232,.0008)):R.append(q+n*.0128+d*t*1.12+(e1*np.cos(a)[:,None]+e2*np.sin(a)[:,None])*rr*1.36)
        G.append(solid(T,R,[.9,.95,1,1,1,.72,.72,1,1,1,.95,.9],w))
    O['토글']=out(join(G),T);O['끈']=out(join(C_),T);O['가죽']=out(join(B),T);O['깃']=out(join([stand(T,.0240)]),T);O['후드']=hood(T,e=.0015,sink=.0100);return O
if __name__=='__main__':
    K=os.environ.get('ONLY','바람막이,트렌치,떡볶이').split(',');R={k:dict(바람막이=wind,트렌치=trench,떡볶이=duffle)[k]() for k in K};J=json.load(open(GJ))
    for k,o in R.items():J['one'][k]=o
    json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print({k:{a:len(U(b['i'],'<u2'))//6 for a,b in o.items()} for k,o in R.items()})
