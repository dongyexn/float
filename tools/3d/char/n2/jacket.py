"""바시티 자켓(아우터, 2026-12-27). 티 위에 덧입는 앞 열린 겉옷: 몸판(오버핏·짧은 기장) + 시보리(목·소매·밑단) + 어깨 흰 띠.
   겉면은 옷과 같은 식(body.field)·같은 격자(body.grid). 앞 가운데 줄을 좌우로 벌려 연 뒤, 바깥 겹과 안 겹을 둘레 한 줄(밑단→앞단→목)로 잇는다.
   무게는 티와 같은 식(weights.py)을 자켓 모양에서 다시 풀고, 보조 뼈 움직임은 몸의 것(n2.arm)을 그대로 쓴다. 결과: char/n1game.json의 outer. 실행: python3 jacket.py (무게 다듬기에 torch 필요, 모양이 같으면 smooth_cache.npz에서 읽는다)"""
import numpy as np,json,os,base64,sys
from scipy.spatial import cKDTree
from body import *
from weights import FL,midsym,pack4
H=os.path.dirname(os.path.abspath(__file__));GJ=H+'/../n1game.json'
KIND=sys.argv[1] if len(sys.argv)>1 and __name__=='__main__' else '바시티';TR=KIND=='트렌치';GW=KIND=='가운' or TR;BZ=KIND=='블레이저' or GW;DN=KIND=='데님' or BZ;NM={'바시티':'jacket','데님':'denim','블레이저':'blazer','숏패딩':'puffer','롱패딩':'longpuffer','가운':'gown','장삼':'robe','우비':'rain','수단':'cassock','가디건':'cardigan','바람막이':'windbreaker','트렌치':'trench','떡볶이':'duffle'}[KIND];LG=KIND=='롱패딩';DF=KIND=='떡볶이';WB=KIND=='바람막이';RC=KIND=='우비' or DF;ST=KIND=='수단';CD=KIND=='가디건';RB=KIND=='장삼' or RC or ST;LH=LG or GW or RB;PD=LG or KIND=='숏패딩'   # python3 jacket.py [바시티|데님|블레이저|숏패딩|롱패딩|가운]. GW = 의사 가운(블레이저 깃 + 무릎 기장), LH = 자락이 긴 것. DN = 깃·덮개 같은 조각이 붙는 자켓, BZ = 그중 블레이저
P_=dict(hem=.3330,rib=.3560,open=[(.33,.0400),(.38,.0370),(.50,.0310),(.60,.0270),(.66,.0250)],th=.0052,sl=.0445,cuff=.0405,te=.1815,cl=.0225)
if DN:P_.update(rib=.3585,open=[(.33,.0380),(.38,.0350),(.50,.0300),(.60,.0270),(.66,.0260)],th=.0056,sl=.0450,cuff=.0420)
if BZ:   # 세미 오버핏 싱글 투버튼. 앞단은 첫 단추(.426)부터 꺾임선을 따라 벌어지고, 밑단 앞 귀는 둥글다(반지름 RD)
    RD=.022 if GW else .027;HM=.1920 if GW else .3035;_c=np.deg2rad(np.arange(0,91,15));P_.update(hem=HM,rib=HM+.004,th=.0052,sl=.0440,cuff=.0408,open=[(HM+RD*(1-np.cos(a)),.0330+RD*(1-np.sin(a))) for a in np.deg2rad(np.arange(0,91,7.5))]+[(.400,.0330),(.428,.0335),(.46,.0390),(.52,.0505),(.58,.0615),(.610,.0655),(.66,.0665)])
if RB:   # 장삼(2026-12-31): 어깨부터 발목·소매 끝까지 한 장. 앞은 명치 위만 벌어지고(여밈은 onep.py가 깃으로 덮는다), 소매는 손목으로 갈수록 밑으로 크게 처진다
    HM=.0880;P_.update(te=.1930,hem=HM,rib=HM+.004,th=.0040,sl=.0450,cuff=.0450,open=[(.05,.0012),(.535,.0012),(.560,.0140),(.600,.0400),(.625,.0560),(.660,.0600)])
if RC:   # 우비(2027-01-01): 장삼처럼 앞까지 이어진 한 장이되 무릎 위 A라인, 소매는 곧은 통. 앞단·단추·주머니·후드는 onep.py 우비가 얹는다
    HM=.1960;P_.update(te=.1845,hem=HM,rib=HM+.004,th=.0046,sl=.0482,cuff=.0482,open=[(.05,.0012),(.70,.0012)])
if CD:   # 가디건(2027-01-02): 바시티 몸판에 V로 파인 앞. 단추로 여며 입고, 앞단은 cardigan.py가 한 줄로 두른다
    P_.update(hem=.3240,rib=.3480,th=.0048,sl=.0440,cuff=.0402,open=[(.30,.0012)]+[(y,min(.0685,max(.0012,.0860*((y-.454)/.154)**1.22-.0045+.006*min(1,max(0,(y-.565)/.022))))) for y in np.linspace(.456,.608,20)]+[(.66,.0690)])
if WB:   # 바람막이(2027-01-02): 바시티 몸판을 목까지 닫고 고무 밑단은 좁게
    P_.update(hem=.3260,rib=.3420,th=.0044,sl=.0452,cuff=.0400,open=[(.30,.0012),(.70,.0012)])
if TR:   # 트렌치코트(2027-01-02, 둘째 판): 블레이저·가운의 깃과 몸판 그대로, 앞은 가운데까지 여미고 꺾임선만 단추 줄에서 목까지 곧게
    HM=.1840;P_.update(hem=HM,rib=HM+.004,open=[(.05,.0012),(.4560,.0012),(.4700,.0062),(.5200,.0275),(.5800,.0530),(.6100,.0655),(.66,.0665)])
if DF:   # 떡볶이 코트: 우비와 같은 길. 허벅지까지 곧게 떨어진다
    HM=.2020;P_.update(hem=HM,rib=HM+.004,th=.0056,sl=.0478,cuff=.0478)
if ST:   # 수단·수도복(2027-01-02): 목까지 닫힌 채 발목까지 한 장, 소매는 곧은 통
    HM=.0880;P_.update(te=.1845,hem=HM,rib=HM+.004,th=.0042,sl=.0455,cuff=.0455,open=[(.05,.0012),(.70,.0012)])
if PD:   # 패딩: 누빔 칸(SEAM)마다 겉면이 봉긋하다(puff). 칸 높이 SP, 밑단은 BH부터 고무 단
    SP=.0730 if LG else .0620;BH=.600-SP*(6 if LG else 4);HM=.1430 if LG else .3340;SV_=.0450
    P_.update(hem=HM,rib=BH,th=.0070,sl=.0440,cuff=.0398,open=[(.10,.0330),(.33,.0310),(.45,.0290),(.60,.0270),(.70,.0270)])
import cloth as C
T0=C.TEE;_y=np.array([.300,.330,.350,.3565,.3610,.3680,.3800,.4000,.4300,.4600,.4900,.5200,.5500,.5750,.5980,.6170,.6320,.6470])
_b=np.interp(_y,[.33,.3565,.3610,.3680,.380,.40,.46,.55,.60,.65],[.0120,.0120,.0165,.0215,.0235,.0235,.0205,.0150,.0110,.0090])
if DN:_b=np.interp(_y,[.33,.3565,.3610,.3680,.380,.40,.46,.55,.60,.65],[.0150,.0152,.0172,.0192,.0204,.0212,.0205,.0155,.0118,.0095])   # 데님: 시보리로 조이지 않는 네모난 통
if BZ:_b=np.interp(_y,[.30,.345,.38,.42,.46,.55,.60,.65],[.0185,.0185,.0178,.0168,.0172,.0148,.0114,.0092])   # 허리가 아주 살짝 들어간 곧은 통
if GW:   # 가운: 허리를 조이지 않고 밑단으로 아주 조금 퍼진다
    _y=np.r_[.185,.220,.260,_y];_b=np.interp(_y,[.18,.25,.33,.38,.46,.55,.60,.65],[.0285,.0245,.0200,.0185,.0178,.0150,.0114,.0092])
if RB:
    _y=np.r_[.070,.100,.140,.180,.220,.260,_y];_b=np.interp(_y,[.07,.14,.20,.26,.33,.40,.46,.55,.60,.65],[.0540,.0480,.0410,.0340,.0265,.0205,.0190,.0155,.0115,.0092])
if RC:
    _y=np.r_[.185,.220,.260,_y[6:]];_b=np.interp(_y,[.185,.26,.33,.40,.46,.55,.60,.65],[.0520,.0400,.0315,.0255,.0225,.0175,.0125,.0095])
if TR:_b=np.interp(_y,[.185,.25,.31,.36,.397,.43,.47,.55,.60,.65],[.0480,.0375,.0285,.0205,.0160,.0175,.0190,.0155,.0114,.0092])   # 허리띠 자리(.397)가 가장 좁고 밑단은 퍼진다
if DF:_b=np.interp(_y,[.185,.26,.33,.40,.46,.55,.60,.65],[.0345,.0310,.0280,.0255,.0232,.0178,.0126,.0095])
if WB:_b=np.interp(_y,[.32,.345,.3560,.3680,.380,.40,.46,.55,.60,.65],[.0125,.0135,.0200,.0238,.0248,.0245,.0215,.0160,.0115,.0092])
if ST:
    _b=np.interp(_y,[.07,.14,.20,.26,.33,.40,.46,.55,.60,.65],[.0520,.0445,.0365,.0295,.0235,.0195,.0180,.0150,.0115,.0092])
if PD:
    _y=np.r_[.140,.180,.220,.260,_y] if LG else _y
    _b=np.interp(_y,[.14,.25,.33,.38,.46,.55,.60,.65],[.0270,.0215,.0170,.0165,.0165,.0135,.0110,.0092])
_ba=_b-.008*np.exp(-((_y-.51)/.055)**2)   # 겨드랑이 높이의 옆 품만(앞뒤까지 줄이면 빼 입은 셔츠가 가슴을 뚫는다) 줄여 골을 올린다: 골이 낮으면 소매 밑면이 옆구리에 붙은 채 팔꿈치까지 이어져 팔을 굽힐 때 뒤집힌다
_t=np.clip(_y,.345,.70)
JK=Torso(_y,T0.A(_t)+_ba*.92,T0.F(_t)+_b*.80,T0.B(_t)-_b*.72,np.full(len(_y),2.45))
def geoN(X,Q):
    N=np.zeros_like(X);fn=np.cross(X[Q[:,2]]-X[Q[:,0]],X[Q[:,3]]-X[Q[:,1]])
    for k in range(4):np.add.at(N,Q[:,k],fn)
    return N/(np.linalg.norm(N,axis=1)[:,None]+1e-12)
LOOPN=14;PITN=16   # 40이면 띠에 가시가 돋는다
BAND=dict(xt=.1265,y1=.530,e=.034,w=(.0165,.0125,.0065),off=(0.,-.0010,-.0035),
    vis=((0,.20,.42,.60,.74,.86,1.),(.0165,.0162,.0128,.0085,.0050,.0026,.0014)))   # 띠: 어깨 위 자리, 겨드랑이로 꺾이는 높이·부드러움, 반폭(어깨 위·가슴·겨드랑이), 몸판 쪽으로 미는 양
if DN:BAND.update(xt=.1300,w=(.0115,.0110,.0098))   # 어깨선이 살짝 떨어진다. 띠는 없고 가운데 고리가 소매 솔기
if BZ:BAND.update(xt=.1275)
if RB:BAND.update(xt=.1290,w=(.0100,.0095,.0085))
if PD:BAND.update(xt=.1300,w=(.0100,.0095,.0085))
def bandloops(f,m):
    """어깨 띠의 세 고리(몸판 쪽 끝·가운데·소매 쪽 끝). 진동선 = 면 x=c(y)가 자켓 겉면과 만나는 닫힌 선.
    c는 어깨 끝에서 곧게 내려와 겨드랑이 골(P0)을 정확히 지난다 — 골을 비켜 가면 띠가 겨드랑이에서 끊기거나 소매 밑으로 번진다"""
    import weights as WT
    B=BAND;xp,yp=WT.crease(f).P0;g=lambda y:(B['y1']-y)+np.hypot(B['y1']-y,B['e']);k=(xp-B['xt'])/g(yp);c=lambda y:B['xt']+k*g(y)
    th=np.linspace(0,2*np.pi,721)[:-1];r=np.linspace(.01,.16,1500);y0,z0=(yp+.615)/2,HC[2];L=[]
    for a in th:   # a=0 위, π 겨드랑이
        y=y0+np.cos(a)*r;z=z0+np.sin(a)*r;v=f(np.stack([c(y),y,z],1));q=np.nonzero((v[:-1]<0)&(v[1:]>=0))[0];q=q[0] if len(q) else 0;t=r[q]+(r[1]-r[0])*v[q]/(v[q]-v[q+1]);L.append([c(y0+np.cos(a)*t),y0+np.cos(a)*t,z0+np.sin(a)*t])
    L=np.array(L);sm_=lambda A,n:[A:=(np.roll(A,1,0)+2*A+np.roll(A,-1,0))/4 for _ in range(n)][-1];L=sm_(L,20);L=proj(f,L,2)
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([L,L[:1]]),axis=0),axis=1))];s0=s[np.argmin(np.abs(th-np.deg2rad(135)))]   # 격자 구멍의 첫 모서리(앞 아래)
    # 구멍 둘레 번호는 앞 아래 → 뒤 아래 → 뒤 위 → 앞 위로 돈다
    u=(s0+np.arange(m)*s[-1]/m)%s[-1];LL=np.vstack([L,L[:1]]);tt=np.r_[th,2*np.pi];P=np.stack([np.interp(u,s,LL[:,q]) for q in range(3)],1);a=np.interp(u,s,tt);v=np.abs((a+np.pi)%(2*np.pi)-np.pi)/np.pi
    w=np.interp(v,[0,.22,.55,.85,1.],np.array(B['w'])[[0,0,1,2,2]]);o=np.interp(v,[0,.55,.88,1.],np.array(B['off'])[[0,1,2,2]]);w,o=sm_(w,3),sm_(o,3)
    tg=np.roll(P,-1,0)-np.roll(P,1,0);tg/=np.linalg.norm(tg,axis=1)[:,None];n=grad(f,P);n/=np.linalg.norm(n,axis=1)[:,None];e=np.cross(tg,n);e/=np.linalg.norm(e,axis=1)[:,None];e*=np.sign(e[:,0].mean()) if abs(e[:,0].mean())>.1 else 1
    def shift(d):   # 겉면을 따라 d만큼(+ 소매)
        q=P.copy();N=8
        for _ in range(N):
            nn=grad(f,q);nn/=np.linalg.norm(nn,axis=1)[:,None];ee=e-nn*(e*nn).sum(1)[:,None];ee/=np.linalg.norm(ee,axis=1)[:,None];q=proj(f,q+ee*(d/N)[:,None],2)
        return proj(f,sm_(q,1),2)
    print('진동 고리: 겨드랑이 골',np.round([xp,yp],4),'맨 밑',L[360].round(4),'맨 위',L[0].round(4));return [shift(o-w),shift(o),shift(o+w)],w,np.interp(v,*B['vis'])
FLAT=0   # 1이면 누빔 없는 민무늬: 같은 점·면에 모양만 다르다(main이 두 번 짓는다)
def puff(X,N,rw,rows,G,po,py):
    """누빔: 봉제선 사이를 완만하게 부풀린다(굴곡 H를 낮게, 사용자 2026-12-28 "너무 굴곡 심하지 않게", "굴곡 더 줄여"; 부피는 바탕을 .0075 띄워 남긴다). 진동·앞단·겨드랑이로 갈수록 납작해진다"""
    X=X.copy();n=len(X);arm=np.zeros(n,bool);arm[[i for r in rows[1:] for i in r]]=1;lp=X[rows[1]];dl=np.min(np.linalg.norm(X[:,None]-lp[None],axis=2),axis=1);t,_=AX.q(X);lobe=lambda u:np.maximum(0,1-np.abs(2*u-1)**2.4)**.90;y=X[:,1]
    H=.0060 if LG else .0064;s=(.600-y)/SP;hb=H*lobe(s-np.floor(s));nk=X[[v for v in rw[G-1] if v>=0]];dn=np.min(np.linalg.norm(X[:,None]-nk[None],axis=2),axis=1)
    hb=np.where(y>.600,H*.70*np.maximum(0,1-np.exp(-(y-.600)/.010))*(1-np.exp(-dn/.010)),hb);hb=np.where(y<BH,.0030*lobe((y-P_['hem'])/(BH-P_['hem'])),hb)
    te=P_['te'];q=(te-t-.0220)/SV_;ha=H*.95*lobe(q-np.floor(q));ha=np.where(te-t<.0220,.0026*lobe((te-t)/.0220),ha)
    if FLAT:ha,hb=np.where(te-t<.0220,ha,.0030),np.where(y<BH,hb,.0034*(1-np.exp(-dn/.014)))
    h=(np.where(arm,ha,hb)+np.where(arm,.0068*sm(.022,.036,te-t),.0076*sm(BH,BH+.016,y)*(1-np.exp(-dn/.012))))*(1-np.exp(-(dl/.0080)**1.4))
    pit=np.exp(-(np.maximum(0,dl-.004)/.030)**2)*sm(.515,.470,y);h*=1-.72*pit          # 겨드랑이 속
    fe=X[:,0]-np.interp(y,py,po);h=np.where(~arm&(X[:,2]>ZC),h*(.10+.90*sm(-.002,.017,fe)),h)     # 지퍼 옆
    h*=1-np.exp(-(dn/.013)**1.6)*sm(1.1,.5,np.arctan2(X[:,0],X[:,2]-ZC))*(~arm)     # 깃 밑 앞쪽은 깃에 턱이 지지 않게 눕힌다
    for r in rw[G:]:h[[v for v in r if v>=0]]=0
    return X+N*h[:,None]
def build():
    p=P_;nh=40;hs=14;ht=14;te=p['te'];ra=lambda t:0*t+p['sl'];kf=lambda q:.010+.030*sm(-.036,.036,AX.side(q))
    f=field(JK,p['sl'],p['sl'],0.,False,False,yoke=(.0500,.0580),kb=kf)
    ya,yb=.600-2*SP if PD else .466,.600;low=np.r_[p['hem'],p['hem']+.0030,p['hem']+.0080,p['hem']+.0200] if RB else np.r_[p['hem']+RD*(1-np.cos(_c)),.2270] if GW else np.r_[p['hem'],p['hem']+.0035,p['hem']+(BH-p['hem'])*.45,p['hem']+(BH-p['hem'])*.75,BH] if PD else np.r_[p['hem']+RD*(1-np.cos(_c)),.3430,.3575,.3725] if BZ else np.array([p['hem'],.3300,.3362,.3422,p['rib'],.3545,.3625,.3725]) if CD else np.array([p['hem'],.3300,.3340,.3380,p['rib'],.3500,.3600,.3725]) if WB else np.array([p['hem'],.3388,.3446,.3504,p['rib'],.3600,.3655,.3725]);j1=22 if RC else 30 if RB else (28 if LG else 12) if PD else 18 if GW else 6
    ys=np.r_[low,np.linspace(low[-1],ya,j1+1)[1:-1],np.linspace(ya,yb,ht+1)];j0=len(low)+j1-1
    # 목: 솔기 고리 O(옷 겉면) → 시보리 윗선 T(티 목 시보리 바깥)
    O=C.ncurve(f,.5895,.6230,.6170,p=0) if PD else C.ncurve(f,.5895,.6300,.6180)   # 패딩: 옆에서 솟지 않는 완만한 곡선(목선이 갑자기 꺾인다는 사용자 지적 2026-12-28)
    sk=C._SK;T=C.ncurve(sk,.6230 if LG else .6350,.6500 if LG else .6620,.6480 if LG else .6600,p=0,gap=.0200) if PD else C.ncurve(sk,.6085,.6425 if DN else .6480,.6345 if DN else .6360,gap=.0126)   # 데님은 옆 목선을 낮춘다: 깃 위로 목단 끝이 비쳤다
    def ev(L):s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))];u=np.linspace(0,s[-1],nh+1);q=np.stack([np.interp(u,s,L[:,k]) for k in range(3)],1);q[[0,-1],0]=0;return q
    O,T=ev(O),ev(T)
    if CD or WB:T=O*.62+T*.38   # 목단은 낮게: 앞단이 덮는다
    ts=np.r_[.040,.047,np.linspace(.0545,.1520,14) if PD else np.linspace(.060,.148,8),.1560,.1592,.1625,.1690,.1755,te]
    BL,BW_,BV=bandloops(f,2*(hs+ht));M,G,rows,dr=grid(f,JK,nh,hs,ys,None,ts,ra,[O],j0=j0,upn=6,ht=ht,loop=BL[0])
    for r,l in zip(rows[1:3],BL[1:]):
        for i,q in zip(r,l):M.V[i]=q.copy()
    # 띠 조각: 진동에 두른 두 줄. 가장자리 세 고리를 붙박아 띠 끝이 늘 격자 줄과 겹치게 한다(팔을 들어도 톱니가 안 진다)
    nlow=4 if RB else 7 if BZ else 5 if PD else 6
    fix=set(G[-1])|set(rows[-1])|{i for r in rows[:3] for i in r}|{i for r in rows[-7:] for i in r}
    for r in range(nlow):
        fix|=set(G[r])
    PH=np.deg2rad(-45)-np.arange(len(dr))*2*np.pi/len(dr)
    relax(M,f,fix)
    if PD:   # 다듬으면서 어긋난 가로줄을 제 높이로 되돌린다: 봉제선이 격자 줄과 겹쳐야 골이 곧다
        lp=np.array([M.V[i] for i in rows[1]]);us={i for q in M.Q for i in q}
        for _ in range(3):
            for r,yy in zip(G,ys):
                I=[i for i in r if i in us];P=np.array([M.V[i] for i in I]);k=sm(.004,.016,np.min(np.linalg.norm(P[:,None]-lp[None],axis=2),axis=1));P[:,1]+=(yy-P[:,1])*k;q=proj(f,P,2)
                for i,v,c in zip(I,q,P):M.V[i]=np.array([0. if abs(c[0])<1e-9 else v[0],v[1],v[2]])
    # 소매: 시보리 위로 살짝 부푼다
    def rs(t):return p['sl']+np.interp(t,[.06,.10,.135,.150,.1560,.1592,.1625,.20],[0,-.0008,-.0004,-.0006,-.0016,p['cuff']-p['sl']+.0006,p['cuff']-p['sl'],p['cuff']-p['sl']] if DN and not BZ else [0,-.0010,-.0018,-.0024,-.0027,-.0029,-.0030,p['cuff']-p['sl']] if BZ else [0,-.0010,.0012,.0008,-.0030,p['cuff']-p['sl']+.0004,p['cuff']-p['sl'],p['cuff']-p['sl']])
    fl=lambda t,un_:0*un_   # 소매가 벌어지는 양: un_ = 팔 밑쪽(1) → 위쪽(-1)
    if RB:rs=lambda t:p['sl']+0*np.asarray(t,float);fl=lambda t,un_:(.0035+0*un_ if RC or ST else .012+.060*np.clip(.5+.5*un_,0,1)**1.35)*np.clip((np.asarray(t,float)-.050)/(te-.050),0,1)**1.25;sh=lambda t,un_:(0 if RC or ST else .050)*np.clip(.5+.5*un_,0,1)**1.35*np.clip((np.asarray(t,float)-.050)/(te-.050),0,1)**1.25   # sh: 밑쪽 끝이 손끝 쪽으로 더 길다
    PRE={}   # 벌어지기 전 소매: 무게는 여기서 푼다(처진 소매 밑은 몸통에 가까워 몸통 무게를 받고 주름이 진다)
    UN=lambda V_,t:-(V_*AX.up(t)).sum(-1)/(np.linalg.norm(V_,axis=-1)+1e-9)
    for a,r in enumerate(rows[1:]):
        if a<2:continue
        P=np.array([M.V[i] for i in r]);t,_=AX.q(P);k=sm(.055,.090,t)*(1 if RB else sm(.010,.034,JK.d(P)))
        for q,i in enumerate(r):
            v=M.V[i];c=AX.at(t[q]);d=v-c;l=np.linalg.norm(d);PRE[i]=c+d/l*(l*(1-k[q])+rs(t[q])*k[q]);M.V[i]=c+d/l*(l*(1-k[q])+rs(t[q])*k[q]+fl(t[q],UN(d,t[q]))*(k[q] if RB else 0))+((AX.at(t[q]+.01)-c)/.01*sh(t[q],UN(d,t[q]))*k[q] if RB else 0)
    for r,t in zip(rows[-7:],ts[-7:]):
        q=AX.ring(t,PH,rs(t)+0*PH)
        for k,i in enumerate(r):PRE[i]=q[k]
        if RB:c=AX.at(t);uu_=UN(q-c,np.full(len(q),t));q=AX.ring(t,PH,rs(t)+fl(t,uu_))+(AX.at(t+.01)-c)/.01*sh(t,uu_)[:,None]
        for k,i in enumerate(r):M.V[i]=q[k]
    # 목 시보리 줄
    d=T-O;tg=np.gradient(O,axis=0);tg[[0,-1],1:]=0;n=np.cross(d,tg);n/=np.linalg.norm(n,axis=1)[:,None];ph=np.linspace(0,np.pi,nh+1);out=np.stack([np.sin(ph),0*ph+.4,np.cos(ph)],1);n*=np.sign((n*out).sum(1))[:,None];CR=[]
    for s,h in(((.04,.0010),(.12,.0056),(.26,.0088),(.42,.0100),(.50,.0102),(.58,.0100),(.74,.0086),(.88,.0056),(1.,0.)) if PD and FLAT else ((.04,.0010),(.12,.0056),(.26,.0086),(.42,.0084),(.50,.0064),(.58,.0082),(.74,.0084),(.88,.0056),(1.,0.)) if PD else [(s_,h_*(.35 if RB else 1)) for s_,h_ in((.03,.0030),(.12,.0042),(.34,.0046),(.58,.0040),(.80,.0024),(1.,0.))]):
        CR.append([M.add(q,'k') for q in O+d*s+n*h*((.30+.70*sm(.18,.62,ph))[:,None] if PD else .40 if DN else 1)])   # 패딩 깃은 지퍼 쪽에서 납작해진다(물결 방지)
    rw=[list(r) for r in G]+CR
    for A,B in zip(rw[len(G)-1:],rw[len(G):]):
        for i in range(nh):M.Q.append([A[i],A[i+1],B[i+1],B[i]])
    NR=len(rw);hol=lambda j,i:j0<j<j0+ht and i0<i<i0+hs;i0=nh//2-hs//2
    # 앞을 연다: 앞쪽 줄을 겉면을 따라 옆으로 모은다
    kc=i0-1;py,po=np.array(p['open']).T
    for j in range(NR):
        L=np.array([M.V[rw[j][i]] for i in range(kc+1)]);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))];x0=np.interp(L[0,1],py,po);so=np.interp(x0,L[:,0],s);u=s/s[-1];u=so+(s[-1]-so)*u
        for i in range(kc+1):M.V[rw[j][i]]=np.array([np.interp(u[i],s,L[:,k]) for k in range(3)])
    used=sorted({i for q in M.Q for i in q});mp={k:i for i,k in enumerate(used)};X=np.array([M.V[i] for i in used]);Q=np.array([[mp[i] for i in q] for q in M.Q]);tag=[M.tag[i] for i in used];rw=[[mp.get(i,-1) for i in r] for r in rw];rows=[[mp[i] for i in r] for r in rows]
    # 방향: 겉이 밖
    XP=X.copy()
    if RB:
        for i,v in PRE.items():
            if i in mp:XP[mp[i]]=v
    N=grad(f,XP);Q=C.orientfix(X,N,Q,np.array([t[:1] in('t','a','h') for t in tag]));mid=np.zeros(len(X),bool);mid[[r[-1] for r in rw]]=1
    def nrm(X,Q):
        g=np.zeros_like(X);fn=np.cross(X[Q[:,2]]-X[Q[:,0]],X[Q[:,3]]-X[Q[:,1]])
        for k in range(4):np.add.at(g,Q[:,k],fn)
        g[np.abs(X[:,0])<1e-6,0]=0;return g/(np.linalg.norm(g,axis=1)[:,None]+1e-12)
    Xf=XP.copy()   # 부풀리기 전 모양: 무게는 여기서 푼다(부푼 옆구리는 팔에 가까워 팔을 들 때 날개처럼 끌려 올라간다)
    if PD:X=puff(X,nrm(X,Q),rw,rows,len(G),po,py)
    No=nrm(X,Q);Qo=Q.copy();X=list(X);Q=Q.tolist();n0=len(X)
    # 접힌 단: 둘레 한 줄(뒤 가운데 밑단 → 앞 → 뒤 가운데 목) 바깥 → 안
    path=[rw[0][i] for i in range(nh,-1,-1)]+[rw[j][0] for j in range(1,NR)]+[rw[NR-1][i] for i in range(1,nh+1)]
    PX=np.array([X[i] for i in path]);tg=np.gradient(PX,axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None];PN=No[path];e=np.cross(tg,PN);e/=np.linalg.norm(e,axis=1)[:,None]
    c=np.array([.10,.46,ZC]);e*=np.sign((e*(PX-np.array([[.07,.46,ZC]]))).sum(1))[:,None]
    for a in(0,-1):PN[a,0]=0;e[a,0]=0
    src=list(range(n0));inner=[0.]*n0;th=p['th'];S=[path]
    for de,dn,nn_ in((.0014,.0010,0),(.0014,th-.0014,0),(0.,th,1.)):
        r=[]
        for k,i in enumerate(path):X.append(PX[k]+e[k]*de-PN[k]*dn);src.append(i);inner.append(nn_);r.append(len(X)-1)
        S.append(r)
    for A,B in zip(S,S[1:]):
        for k in range(len(path)-1):Q.append([A[k],A[k+1],B[k+1],B[k]])
    # 안 겹: 앞단 안쪽 여섯 줄, 밑단·목 안쪽
    inn={i:S[-1][k] for k,i in enumerate(path)}
    def iv(j,i):
        v=rw[j][i]
        if v not in inn:X.append(np.array(X[v])-No[v]*th);src.append(v);inner.append(1.);inn[v]=len(X)-1
        return inn[v]
    for j in range(NR-1):
        for i in range(nh):
            if (i<6 or j<(9 if BZ else 7) or j>=NR-4) and not any(rw[a][b]<0 for a,b in((j,i),(j,i+1),(j+1,i),(j+1,i+1))) and not(j0<=j<j0+ht and i0<=i<i0+hs):Q.append([iv(j,i),iv(j,i+1),iv(j+1,i+1),iv(j+1,i)])
    # 소매 끝
    pr=rows[-1]
    for t,rr in((te+.0014,-.0012),(te+.0014,-.0044),(te-.0008,-.0056),*(((te-.018,-.0060),(te-.040,-.0060),(te-.062,-.0060)) if RB else ((te-.022,-.0050),))):
        q=AX.ring(t,PH,p['cuff']+rr+0*PH);r=[]
        if RB:c=AX.at(t);uu_=UN(q-c,np.full(len(q),t));q=AX.ring(t,PH,p['cuff']+rr*.7+fl(min(t,te),uu_))+(AX.at(t+.01)-c)/.01*(sh(min(t,te),uu_))[:,None]
        for k in range(len(pr)):X.append(q[k]);src.append(rows[-1][k]);inner.append(.0 if t>te else 1.);r.append(len(X)-1)
        for k in range(len(pr)):Q.append([pr[k],pr[(k+1)%len(pr)],r[(k+1)%len(pr)],r[k]])
        pr=r
    X=np.array(X);Q=np.array(Q);src=np.array(src);inner=np.array(inner);NN=np.vstack([No,np.zeros((len(X)-n0,3))]);Q=C.orientfix(X,NN,Q,np.arange(len(X))<n0);N=nrm(X,Q)
    # 칠할 자리
    t,rr=AX.q(X);arm=np.zeros(len(X),bool);arm[[i for r in rows[1:] for i in r]]=1;arm=arm[src]
    dc=np.where(arm,te-t,.2);dc[n0:]=np.where(arm[n0:],np.minimum(dc[n0:],np.maximum(te-t[n0:],0)),.2)
    b_w=BW_;hv=X[rows[1]];XD=np.vstack([Xf,Xf[src[n0:]]]) if RB else X;D=np.min(np.linalg.norm(XD[:,None]-hv[None],axis=2),axis=1);Ds=np.where(arm,D,-D)   # 진동선에서 잰 거리(+ 소매)
    cv=np.full(len(X),-.05);zz=len(G)-1
    for j in range(NR):
        for i in range(nh+1):
            v=rw[j][i]
            if v>=0:
                b=rw[zz][i];cv[v]=(1 if j>zz else -1)*np.linalg.norm(X[v]-X[b]) if abs(j-zz)<5 else -.05
    cv=cv[src]
    cs=(X-AX.at(t));up=AX.up(t);ang=np.stack([cs[:,2],(cs*up).sum(1)],1);ang/=np.linalg.norm(ang,axis=1)[:,None]+1e-9
    return dict(Xf=Xf,BL=BL,bw=BW_,bv=BV,Qo=Qo,X=X,N=N,Q=Q,src=src,inner=inner,arm=arm,dc=dc,Ds=Ds,cv=cv,ang=ang,rw=rw,rows=rows,n0=n0,G=len(G),f=f,j0=j0)

b64=lambda a,t:base64.b64encode(np.asarray(a).astype(t).tobytes()).decode();P16=lambda a:b64(np.round(np.asarray(a).ravel()*16384),'<i2');N8=lambda a:b64(np.round(np.asarray(a).ravel()*127),'i1');W8=lambda a:b64(np.round(np.asarray(a).ravel()*255),'u1');tri=lambda Q:np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]],1).reshape(-1)
U=lambda s,t:np.frombuffer(base64.b64decode(s),t)
def cloth(t):   # n1game.json에 담긴 옷·몸 읽기
    n=len(U(t['p'],'<i2'))//3;W=np.zeros((n,27));np.add.at(W,(np.arange(n)[:,None],U(t['j'],'u1').reshape(-1,4)),U(t['w'],'u1').reshape(-1,4)/255.);return U(t['p'],'<i2').reshape(-1,3)/16384.,U(t['n'],'i1').reshape(-1,3)/127.,W/W.sum(1)[:,None],U(t['g'],'u1')/255.,(U(t['arms'],'<i2')/8192. if 'arms' in t else None)
def weightsOf(b,J):
    """티와 같은 무게 식을 자켓 모양에서 다시 푼다. 가까운 티 점에서 받아 쓰면 겨드랑이에서 팔 쪽과 옆구리 쪽 무게가 섞여 팔을 들 때 찢긴다"""
    import weights as WT
    q=J['n2']['body'];bx=U(q['p'],'<i2').reshape(-1,3)/16384.;m=bx[:,0]>=-1e-5;WT.GB.update(X=bx[m],N=(U(q['n'],'i1').reshape(-1,3)/127.)[m],g=(U(q['g'],'u1')/255.)[m]);WT.ARMC['C']=np.array(J['n2']['arm'])
    n0=b['n0'];X,N=(np.vstack([b['Xf'],b['X'][n0:]]) if PD or RB else b['X']),b['N'];arm={i for r in b['rows'][1:] for i in r};W,_=WT.weights(X[:n0],b['Qo'],WT.crease(b['f']),b['rows'][0],arm,tend=P_['te']-.0095,pit=.050,al=.036,name=NM);g=WT.GA[NM]
    # 진동 둘레는 위팔·겨드랑이·가슴·어깨 뼈만으로 섞는다(아래팔→위팔, 허리·척추→가슴). 뼈가 다섯을 넘으면 넷으로 줄이는 자리에서 띠가 꺾인다
    dl=np.min(np.linalg.norm(X[:n0][:,None]-X[b['rows'][1]][None],axis=2),axis=1);km=sm(.060,.028,dl);ta=AX.q(X[:n0])[0];av=np.zeros(n0,bool);av[[i for r in b['rows'][3:] for i in r]]=1;km=np.where(av,km*sm(.125,.085,ta),km)   # 소매는 뿌리만: 팔을 내리면 소매 끝도 겨드랑이와 가까워 거리만 보면 시보리가 휜다
    for u_,v_ in((7,6),(0,1),(1,2),(3,2)):q=W[:,u_]*km;W[:,v_]+=q;W[:,u_]-=q
    # 겨드랑이 둘레는 모든 뼈 몫을 이웃끼리 더 편다: 다듬기(smooth.py)는 팔을 옆으로 드는 자세만 봐서, 팔을 앞으로 모으면(꾸벅) 천이 접혀 터진 듯 보인다
    d=np.min(np.linalg.norm(X[:n0][:,None]-X[b['rows'][1]][None],axis=2),axis=1);k_=(sm(.050,.018,d)*sm(.560,.500,X[:n0,1]))[:,None]*.5;E=np.array(sorted(edges(b['Qo'])));c_=np.bincount(E.ravel(),minlength=n0)[:,None]
    for _ in range(PITN):S=np.zeros_like(W);np.add.at(S,E[:,0],W[E[:,1]]);np.add.at(S,E[:,1],W[E[:,0]]);W=W+(S/np.maximum(c_,1)-W)*k_
    # 띠 세 고리는 둘레를 따라 무게를 고르게: 이웃 점의 몫이 급하게 바뀌면 그 마디에서 띠가 꺾여 각져 보인다
    for r in b['rows'][:3]:
        w=W[r].copy()
        for _ in range(LOOPN):w=(np.roll(w,1,0)+2*w+np.roll(w,-1,0))/4
        W[r]=w
    # 소매 시보리는 한 고리가 한 무게로 움직인다
    for r in b['rows'][-6:]:W[r]=W[r]*.3+W[r].mean(0)*.7
    # 엉덩이에 걸친 밑단: 허벅지를 조금 따라간다
    y,x=X[:n0,1],X[:n0,0];k_=sm(.392,.350,y)[:,None];pel=np.interp(y,[.15,.20,.26,.31,.36,.39],[.34,.40,.52,.70,.94,1.]) if LH else np.interp(y,[.30,.33,.36,.39],[.50,.70,.90,1.] if BZ else [.86,.86,.96,1.]);pel=pel*(1-.88*sm(-.115,.105,X[:n0,2]-ZC)*sm(.330,.250,y)) if LG else pel
    if GW:pel=np.interp(y,[.19,.215,.24,.27,.30,.335,.37,.392],[.50,.56,.64,.76,.88,.96,1.,1.]);pel=pel*(1-GWF*sm(-.115,.105,X[:n0,2]-ZC)*sm(.385,.200,y)**.85)   # 가운: 엉덩이 한 자리에서 꺾여 앞자락이 판처럼 들리지 않게 배에서 밑단까지 길게 나눠 휜다
    if TR:pel=np.interp(y,[.19,.23,.27,.31,.35,.392],[.44,.50,.62,.78,.93,1.]);pel=pel*(1-.55*sm(-.075,.085,X[:n0,2]-ZC)*sm(.392,.235,y)**.8)   # 앞자락은 허벅지를 반만 따른다: 다 따르면 앉을 때 허리띠 위로 판처럼 선다
    if RB:pel=np.interp(y,[.09,.205,.26,.32,.385],[0,0,.28,.68,1.])
    if RC:pel=np.interp(y,[.19,.23,.27,.31,.35,.392],[.44,.50,.62,.78,.93,1.]);pel=pel*(1-(.60 if DF else .94)*sm(-.075,.085,X[:n0,2]-ZC)*sm(.392,.235,y)**.8)
    # 무릎 밑은 다리 뼈 넷뿐이어야 한다(다섯이면 넷으로 자를 때 앞 가운데에 턱이 진다)
   
    cr=sm(-.095,.095,x) if RB or TR else .5+.5*sm(0,.030,x);B=np.zeros_like(W);B[:,0]=pel;B[:,13]=(1-pel)*cr;B[:,16]=(1-pel)*(1-cr);am=W[:,[6,7,8,23,25]].sum(1)[:,None];k_=k_*(1-np.clip(am*3,0,1));W=W*(1-k_)+B*k_
    # 목 시보리와 그 밑 몇 줄은 티 목과 한 몸으로 움직인다(따로 풀면 팔을 들 때 시보리가 구겨지고 티 목선이 드러난다)
    R_=b['rw'];zz=b['G']-1;tp_=J['n2']['tops']['긴팔티'];TP_,TN_,TW_,_,_=cloth(tp_);m_=(TP_[:,0]>=-1e-5)&(TP_[:,1]>.59);kt=cKDTree(TP_[m_]);kc=np.zeros(n0)
    for j in range(zz-4,len(R_)):
        for v in R_[j]:
            if v>=0:kc[v]=max(kc[v],np.interp(j,[zz-4,zz],[0,1]))
    kc*=sm(.012,.026,dl);d_,j_=kt.query(X[:n0],10);w_=1/(d_+.004)**2;w_/=w_.sum(1)[:,None];C_=(TW_[m_][j_]*w_[:,:,None]).sum(1)
    for j in range(zz,len(R_)):   # 목 둘레를 따라 고르게(같은 자리 위아래 줄은 같은 무게)
        q=[v for v in R_[j] if v>=0]
        if j==zz:
            w=C_[q].copy()
            for _ in range(10):w[1:-1]=(w[:-2]+2*w[1:-1]+w[2:])/4
        if len(q)==len(w):C_[q]=w
    W=W*(1-kc[:,None])+C_*kc[:,None];b['neck']=kc
    lw=W[np.concatenate(b['rows'][:3])];print('띠에서 다섯째 뼈 몫 최대',np.sort(lw,1)[:,-5].max().round(4),'섞인 뼈',np.nonzero(lw.max(0)>.02)[0])
    # 뼈 넷만 남길 때 다섯째 몫을 모두에게서 뺀다: 그냥 자르면 남는 뼈가 바뀌는 점에서 자리가 튀어 띠에 턱이 진다
    W=midsym(X[:n0],W/W.sum(1)[:,None]);W=np.maximum(W-np.sort(W,1)[:,-5][:,None],0);W/=W.sum(1)[:,None]
    W=hang(X[:n0],refine(b,J,W,dl))
    return W[b['src']],g[b['src']]
def hang(X,W):
    """자켓은 어깨에 걸려 있다: 밑단이 골반이 아니라 윗몸(등뼈 1)을 따라간다. 골반에 두면 윗몸을 숙이는 달리기에서 넣어 입은 옷처럼 허리에서 꺾이고 등 아래가 튀어나온다(2026-12-27 사용자: 달리는 모습이 웃기다).
    앞판의 골반 몫은 가슴 아래(.53)부터 밑단까지 조금씩 는다 — 허리 4cm 안에서 바뀌면 앞섶·절개선이 거기서만 구부러지고(2026-12-27 사용자), 아예 없애면 숙일 때 앞 밑단이 바지에 묻힌다"""
    W=W.copy();bk=sm(.150,.040,X[:,2]);y=X[:,1]
    for j in(13,16):m=W[:,j]*bk*(.35 if LH else 1)*sm(.475,.415,y)*(sm(.250,.360,y) if RB else 1);W[:,j]-=m;W[:,1]+=m   # 뒷밑단은 뒤로 뻗은 허벅지에도 안 끌린다
    u=np.clip((.53-y)/(.53-.35),0,1.05);h=(HANG[0]+(HANG[1]-HANG[0])*bk)*u**1.25;h=h+((1. if RB else .94)-h)*sm(.330,.240,y) if LH else h   # 롱: 골반 아래는 골반을, 앞자락은 허벅지를 따라간다(앉으면 무릎 위에 덮인다)
    T=W[:,:3].sum(1);c=W[:,1]+W[:,2];r=np.where(c>1e-6,W[:,2]/np.maximum(c,1e-6),0)
    W[:,0]=T*h;W[:,2]=T*(1-h)*r;W[:,1]=T*(1-h)*(1-r)
    if LH:   # 무릎 아래는 종아리도 조금 따라간다
        for a,c_ in((13,14),(16,17)):m=W[:,a]*(.50 if RB else .40)*(sm(.205,.128,y) if RB else sm(.205,.155,y));W[:,a]-=m;W[:,c_]+=m
    return W
GWF=float(os.environ.get('GWF','.70'))
HANG=[float(v) for v in os.environ.get('HANG','.60,.08').split(',')]   # 밑단에서의 골반 몫: 앞, 뒤
def refine(b,J,W,dl):
    """게임 동작 자세에 맞춰 진동 둘레·소매·목의 무게를 다듬는다(posefit.py). 소매 시보리·밑단·앞뒤 가운데는 그대로 둔다. 입력이 같으면 jacket_fit.npz에서 읽는다"""
    if os.environ.get('NOFIT'):return W
    import posefit,hashlib;X=b['Xf'] if PD or RB else b['X'][:b['n0']];t,_=AX.q(X);tee=J['n2']['tops']['긴팔티'];P,N,TW,_,_=cloth(tee);h_=P[:,0]>=-1e-5
    on=(X[:,1]>.385)&(X[:,0]>.030)&((dl<.085)|b['arm'][:b['n0']]|(X[:,1]>.56));on[np.concatenate(b['rows'][-6:])]=False;on[b['neck']>.9]=False
    F=H+'/%s_fit.npz'%NM;key=hashlib.md5(b''.join(np.round(a,5).tobytes() for a in(X,W,on*1.,TW))+open(H+'/posefit.py','rb').read()+open(H+'/poses.npz','rb').read()).hexdigest()
    if os.path.exists(F):
        D=np.load(F)
        if str(D['h'])==key:return D['w'].astype(float)
    w=posefit.fit(X,b['Qo'],W,on,b['rows'][:5],(P[h_],N[h_],TW[h_]));np.savez_compressed(F,h=key,w=w.astype('f4'));return w
def snaps(b,W,g,ys,r=.0072,ex=()):
    """앞단 똑딱단추(입은 사람 왼쪽)"""
    X,N=b['X'],b['N'];n0=b['n0'];t=cKDTree(X[:n0]);py,po=np.array(P_['open']).T;V=[];Q=[];WW=[];G=[];K=[];NA=14
    f=b['near']
    for q,n,r,mr in [(*f(np.array([np.interp(y,py,po)+.0100,y])),r,0) for y in ys]+[(*e,0) for e in ex]+[(e[0]*[-1,1,1],e[1]*[-1,1,1],e[2],1) for e in ex]:
        u=np.cross([0,1.,0],n);u/=np.linalg.norm(u);v=np.cross(n,u);w=t.query(q*[-1,1,1] if mr else q)[1];o=len(V)
        pr=[(1.04,-.10,.62),(1.04,.20,.90),(.92,.34,1.),(.70,.30,.80),(.30,.34,.96)] if DN else [(1.05,-.05,.60),(1.05,.16,.86),(.90,.34,1.),(.62,.47,1.),(.25,.52,1.)]
        for a,h,kk in pr:
            for i in range(NA):s=i/NA*2*np.pi;V.append(q+(u*np.cos(s)+v*np.sin(s))*r*a+n*r*h);WW.append(W[w][FL] if mr else W[w]);G.append(g[w]);K.append(kk)
        for j in range(len(pr)-1):
            for i in range(NA):a,c=o+j*NA+i,o+j*NA+(i+1)%NA;Q.append([a,c,c+NA,a+NA])
        l=o+(len(pr)-1)*NA
        for i in range(NA//2-1):Q.append([l+i,l+i+1,l+NA-2-i,l+NA-1-i])
    return np.array(V),np.array(Q),np.array(WW),np.array(G),np.array(K)
# ---- 데님 전용 조각: 깃 · 가슴 주머니 덮개 · 단추 자리
FLAP=dict(x=(.0470,.1110),y=.3500,h=(.0700,.0700),of=.0040) if GW else dict(x=(.0640,.1120),y=.3960,h=(.0170,.0170),of=.0034) if BZ else dict(x=(.0505,.1165),y=.5372,h=(.0250,.0355),of=.0036)   # 2026-12-27 사용자: 앞주머니 크게
def zf(f,x,y,z0=.32,z1=.10):
    """앞에서 본 겉면: (x,y)에서 z"""
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float));sh=x.shape;x,y=x.ravel(),y.ravel();a,b=np.full(len(x),z1),np.full(len(x),z0)
    for _ in range(40):m=(a+b)/2;v=f(np.stack([x,y,m],1));a=np.where(v<0,m,a);b=np.where(v<0,b,m)
    return np.stack([x,y,(a+b)/2],1).reshape(*sh,3)
def un(v):return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def flapPt(b,u,v):
    """덮개 위의 점: u 0..1 앞섶 쪽→겨드랑이 쪽, v 0..1 위→아래(아래 끝은 가운데가 뾰족하되 둥글게)"""
    x0,x1=FLAP['x'];h0,h1=FLAP['h'];t=np.abs(2*u-1);h=h1-(h1-h0)*(np.sqrt(t*t+.05)-.05**.5)/(1.05**.5-.05**.5);h=h-.0110*np.clip((t-.70)/.30,0,1)**2.2 if GW else h;return zf(b['f'],x0+(x1-x0)*u,FLAP['y']-h*v-.0012*u)
def extraButtons(b):
    if GW:return []   # 가운 소매에는 단추가 없다
    if BZ:   # 소매 단추 둘
        E=[]
        for t in(.1735,.1630):ph=np.deg2rad(-62.);q=AX.ring(np.array([t]),np.array([ph]),P_['cuff']+0*np.array([ph]))[0];n=un(q-AX.at(np.array([t]))[0]);E.append((q+n*.0004,n,.0044))
        return E
    f=b['f'];q=flapPt(b,np.array([.5]),np.array([.70]));n=un(grad(f,q));E=[(q[0]+n[0]*(FLAP['of']+.0006),n[0],.0062)]
    t=.1690;ph=np.deg2rad(-62.);q=AX.ring(np.array([t]),np.array([ph]),P_['cuff']+0*np.array([ph]))[0];n=q-AX.at(np.array([t]))[0];E.append((q+un(n)*.0004,un(n),.0052));return E
# 블레이저 깃: 앞에서 본 자리(x,y). GE 고지 끝(노치 안쪽 꼭지), CT 윗깃 끝, PK 아랫깃 봉우리. 꺾임선에서 그 끝으로 가는 줄의 높이 YA
GE,CT,PK=(.0855,.5640),(.1078,.5830),(.1085,.5480)
YA=(.5380,.5900);YB=.4300;EL=[(.0375,.4305),(.0580,.4560),(.0790,.4890),(.0965,.5205)]
if TR:GE,CT,PK,YB,EL=(.0930,.5590),(.1165,.5790),(.1170,.5390),.4560,[(.0040,.4562),(.0360,.4690),(.0720,.4890),(.1010,.5130)]   # 더블: 가운데서 시작하는 넓은 깃
def suit(b,T,O,F,oh,h,Em,WT_,nn_):
    """윗깃과 아랫깃을 한 장으로: 실제 옷도 고지선에서 꿰매 한 면으로 이어진다. 따로 만들어 얹으면 윗깃 앞이 떠서 두 겹으로 보인다(2026-12-27 사용자 지적).
    행 = 꺾임선을 따라 첫 단추 위 → 목 앞 → 목 뒤, 열 = 안쪽 접힘 → 꺾임선 → 바깥 끝. 노치는 바깥 끝줄이 PK → GE → CT로 들어갔다 나오는 것뿐이고 고지선은 셰이더가 긋는다"""
    from scipy.interpolate import PchipInterpolator as PI,CubicSpline
    f=b['f'];th=P_['th'];eg=b['X'][[q[0] for q in b['rw']]];eg=eg[eg[:,1]>.40];yb=YB;yt=T[0,1];m=len(T)
    ln=lambda a,c,n:np.linspace(a,c,n,endpoint=False)
    y1=yb+(YA[0]-yb)*np.linspace(0,1,22)[:-1];yl=np.r_[y1,ln(YA[0],YA[1],8),ln(YA[1],yt,7)];nl=len(yl);n1,n2=len(y1),len(y1)+8
    L3=np.stack([np.interp(yl,eg[:,1],eg[:,k]) for k in range(3)],1)
    e=np.array(EL+[PK]);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(e,axis=0),axis=1))];s/=s[-1]
    u1=(y1-yb)/(YA[0]-yb);E1=np.stack([PI(s,e[:,k])(u1) for k in(0,1)],1);t2=ln(0,1,8)[:,None];t3=ln(0,1,7)[:,None];E2=np.array(PK)*(1-t2)+np.array(GE)*t2;E3=np.array(GE)*(1-t3)+np.array(CT)*t3
    El=np.vstack([E1,E2,E3]);El=zf(f,El[:,0],El[:,1]);nr_=lambda P:un(grad(f,P))
    # 옷 겉면 위의 시작점: 아랫깃은 앞단, 목 솔기 위쪽은 솔기 점(목단은 겉면 식 밖이다)
    Bl=np.where((yl<O[0,1])[:,None],L3,O[0]);Bl=proj(f,Bl,2);En=np.vstack([El,Em]);Bs=np.vstack([Bl,O]);n=nl+m;lam=np.r_[np.linspace(0,1,nl),np.ones(m)]
    K_=14;S=np.array([proj(f,Bs+(En-Bs)*k/K_,3) for k in range(K_+1)]);S[:,-1,0]=0;NS=np.array([nr_(q) for q in S])
    am=sm(0,.20,np.r_[(yl-yb)/(yt-yb),np.ones(m)])[:,None];ne=nr_(Bl);ot=np.array([-1.,0,0])
    # 안쪽 접힘 둘과 꺾임선
    ti=th+.0008;mid=np.r_[np.linspace(0,1,nl)**6,np.ones(m)][:,None];TT=np.vstack([L3,T]);OH=np.vstack([un(ne*(1-mid[:nl])+oh[0]*mid[:nl]),oh]);hh=np.r_[np.full(nl,h[0]),h][:,None]
    dl=L3-ne*(th+.0004)+ot*.0002;ml=L3-ne*.0022+ot*(.0008+.0022*am[:nl]);fl=L3+ne*(.0036*am[:nl]+.0006)+ot*(.0010+.0030*am[:nl])
    dc=T-oh*ti-[0,.0120,0];mc_=T-oh*ti+[0,1,0]*(h*.30)[:,None];
    IN=[np.vstack([dl,dc]),np.vstack([ml,mc_])];FF=np.vstack([fl,F]);lo=nl-15;hi=nl+11   # 앞단에서 목둘레로 넘어가는 모서리를 길게 둥글린다(각이 졌다)
    for A in IN+[FF]:
        for _ in range(170):A[lo:hi]=A[lo:hi]*.5+(A[lo-1:hi-1]+A[lo+1:hi+1])*.25
    # 안에 입은 옷에 파묻히지 않게: 둥글린 꺾임선이 티 속으로 들어가면 그 경계가 톱니처럼 각진다(2026-12-27 사용자 지적)
    J_=json.load(open(GJ));pt,nt,_,_,_=cloth(J_['n2']['tops']['긴팔티']);kt_=cKDTree(pt)
    def off(A,mg,a0,a1):
        for _ in range(260):   # 팽팽하게 당긴 줄: 매번 곧게 펴고, 티에 닿는 데서만 밀려난다
            A[a0+1:a1-1]=A[a0+1:a1-1]*.4+(A[a0:a1-2]+A[a0+2:a1])*.3
            d_,k_=kt_.query(A[a0:a1],14);w_=1/(d_+.004)**2;w_/=w_.sum(1)[:,None];q_=(pt[k_]*w_[...,None]).sum(1);n_=un((nt[k_]*w_[...,None]).sum(1));s_=((A[a0:a1]-q_)*n_).sum(1);A[a0:a1]+=n_*np.maximum(mg-s_,0)[:,None]*.5
    off(FF,.0062,nl-26,nl+18)
    # 꺾임선은 목 옆(i1)에서 가슴(i0)까지 정면에서(원근까지 쳐서) 자로 그은 직선이다(2026-12-27 사용자가 그어 준 선). 체형을 옮기면 다시 휘므로 char.js btG가 rl로 한 번 더 편다
    i0,i1=nl-28,nl+11;q_=1/(.52-FF[i0:i1+1,2]+ZC);yy_=(FF[i0:i1+1,1]-.60)*q_;xx_=FF[i0:i1+1,0]*q_;FF[i0:i1+1,0]=(xx_[0]+(xx_[-1]-xx_[0])*(yy_-yy_[0])/(yy_[-1]-yy_[0]))/q_;b['rlp']=FF[i0:i1+1].copy()
    # 안쪽 접힘은 꺾임선 바로 뒤로 말아 넣는다: 따로 두면 목 앞에서 꺾임선보다 목 쪽으로 뾰족하게 나와 구겨진 안감처럼 보인다(2026-12-27 사용자 지적)
    a0,a1=nl-30,nl+26;A=FF[a0:a1];d_,k_=kt_.query(A,14);w_=1/(d_+.004)**2;w_/=w_.sum(1)[:,None];nF=un((nt[k_]*w_[...,None]).sum(1));rd=un(S[5][a0:a1]-A);rd=un(rd-nF*(rd*nF).sum(1)[:,None]);u_=np.linspace(0,1,a1-a0);bw=(sm(0,.22,u_)*sm(1.,.72,u_))[:,None]
    for q,(dn_,dr_) in zip((1,0),((.0030,.0048),(.0058,.0095))):IN[q][a0:a1]=IN[q][a0:a1]*(1-bw)+(A-nF*dn_+rd*dr_)*bw
    b['roll']=FF[:nl+10].copy()
    # 옷에서 뜨는 높이: 바깥 끝은 어디나 같고(고지선에서 턱이 지지 않게), 꺾임선 쪽만 뒷목으로 갈수록 높다
    ph=np.arctan2(T[:,0],T[:,2]-ZC);hc=np.r_[np.full(nl,.0032)+.0010*sm(.7,1,lam[:nl]),.0042+.0046*sm(.45,1.6,ph)][:,None]*am;g0=(.0040-.0018*np.r_[np.zeros(nl),sm(.30,1.1,ph)][:,None])*(.45+.55*am);nv=14
    KP=[FF,FF+OH*(.0016+.0036*np.r_[np.zeros(nl),sm(.45,1.6,ph)])[:,None]*am]+[S[int(round(v*K_))]+NS[int(round(v*K_))]*(g0+hc*(1-v)**1.5) for v in(.24,.5,.75,1.)];KP=np.array(KP)
    fall=np.zeros((nv,n,3));vv=np.linspace(0,1,nv)**.92
    for i in range(n):q=np.r_[0,np.cumsum(np.linalg.norm(np.diff(KP[:,i],axis=0),axis=1)+1e-7)];fall[:,i]=CubicSpline(q,KP[:,i])(vv*q[-1])
    w=.5*(1-vv**4)[:,None,None]   # 끝줄(노치 모서리)은 그대로 두고 안쪽만 고르게
    for _ in range(16):fall[:,1:-1]+=w*((fall[:,:-2]+fall[:,2:])*.5-fall[:,1:-1])
    fall[:,-1,0]=0;eD=un(fall[-1]-fall[-2]);eD[-1,0]=0;nE=NS[-1]
    R=np.array(IN+list(fall)+[fall[-1]-nE*.0016+eD*.0006,fall[-1]-nE*.0030-eD*.0004,S[int(K_*.80)]+NS[int(K_*.80)]*.0003]);R[:,-1,0]=0;nr=len(R)
    ed=fall[-1];sg_=np.linspace(0,1,6)[:-1,None];ED=np.vstack([ed[i]*(1-sg_)+ed[i+1]*sg_ for i in range(n-1)]+[ed[-1:]]);d=cKDTree(ED).query(R.reshape(-1,3))[0].reshape(nr,n);d[:3]=.05;d[-3]=0;d[-2]=-.002;d[-1]=-.01
    # 맨 아래 줄은 앞단 속으로 접어 넣는다
    lo_=R[:,:1]-np.array([0,.0010,0])-ne[0]*.0030;R=np.concatenate([lo_,R],1);d=np.concatenate([d[:,:1],d],1);N_=n+1;P=R.reshape(-1,3)
    Q=[[a*N_+i,a*N_+i+1,(a+1)*N_+i+1,(a+1)*N_+i] for a in range(nr-1) for i in range(N_-1)]
    Wn,gn=nn_(P,8);k=np.zeros((nr,N_));k[:,nl+1:]=1;k[:,nl-7:nl+1]=np.linspace(0,1,8);vq=np.r_[0,0,vv,1,1,.7];k*=(1-.55*sm(.25,1.,vq))[:,None];k=k.reshape(-1,1);Wc=np.vstack([np.repeat(WT_[:1],nl+1,0),WT_]);Wc=np.tile(Wc,(nr,1));return P,Q,Wc*k+Wn*(1-k),gn,d.ravel(),((2+nv//2)*N_+n1//2,np.array([.2,.1,1.]))
def parts(b,X,N,Q,W,g,ja,jb):
    f=b['f'];n0=b['n0'];ct=cKDTree(X[:n0]);rw=b['rw'];zz=b['G']-1;nn_=lambda P,k=6:(lambda d,j:(lambda w:((W[:n0][j]*w[:,:,None]).sum(1),(g[:n0][j]*w).sum(1)))((lambda w:w/w.sum(1)[:,None])(1/(d+.003)**2)))(*ct.query(P,k))
    out=[]
    def add(P,Qp,Wp,gp,part,e,ref):
        P=np.asarray(P);Qp=np.array(Qp);nr=np.zeros_like(P);fn=np.cross(P[Qp[:,2]]-P[Qp[:,0]],P[Qp[:,3]]-P[Qp[:,1]])
        for k in range(4):np.add.at(nr,Qp[:,k],fn)
        if (nr[ref[0]]*ref[1]).sum()<0:Qp=Qp[:,::-1];nr=-nr
        nr[np.abs(P[:,0])<1e-6,0]=0;a=np.zeros((len(P),4));a[:,1]=part*.1;a[:,2]=np.clip(e,-.05,.05);a[:,3]=.2;a[:,0]=.15;c=np.zeros((len(P),4));c[:,2]=.3;out.append((P,un(nr),Qp,Wp,gp,a,c))
    # 깃: 목 줄(T)에서 접혀 옷 위로 눕는 한 장. 열은 자켓 목 줄의 점과 1:1이라 목과 한 몸으로 움직인다
    iT=rw[-1];iO=rw[zz];T,O=X[iT],X[iO];m=len(T);cn=np.array([0,0,ZC]);oh=(T-cn)*[1,0,1];oh=un(oh);ph=np.arctan2(T[:,0],T[:,2]-ZC);fr=sm(1.35,.30,ph);bk=sm(1.9,2.9,ph);h=.0040*fr+.0088*(1-fr)+.0002*bk
    if BZ:h=h+.0012*(1-fr)
    F=T+[0,1,0]*h[:,None]+oh*(.0022+(.0050*(1-fr)[:,None] if BZ else 0));
    for _ in range(45):   # 목 줄은 어깨 옆에서 뾰족하게 꺾인다: 접힌 선은 둥글게 편다(뒤 가운데는 거울)
        e_=F[-2]*[-1,1,1];F[1:]=F[1:]*.5+(F[:-1]+np.vstack([F[2:],e_]))*.25
    F[-1,0]=0;F[:,1]=np.maximum(F[:,1],T[:,1]+.0012)
    # 블레이저 윗깃은 어깨에서 아랫깃만큼 넓게(좁다는 사용자 지적 2026-12-27)
    L=.0235+.0205*sm(1.00,.12,ph)-.0045*bk+(.0095*sm(.20,.75,ph)*(1-.55*bk) if BZ else 0);gap=.0046;dn=np.array([0,-1.,0]);d0=oh*(1-fr)[:,None]+dn*(fr*1.0+.25*bk)[:,None]+np.array([1.,0,0])*(fr*.62)[:,None]
    S=[O.copy()];K_=14
    for k in range(K_):
        q=S[-1];nq=un(grad(f,q));d=un(d0-nq*(d0*nq).sum(1)[:,None]);q=proj(f,q+d*(L/K_)[:,None],2);q[-1,0]=0;S.append(q)
    if BZ:   # 깃 끝줄: 앞 세 칸은 고지 끝 → 깃 끝(노치의 윗변), 그 뒤로 어깨를 돌아 뒷목 깃 폭으로
        E_=S[-1].copy();nk=0;nj=15;p1=zf(f,*CT);E_[0]=p1
        m1=(E_[nj+1]-E_[nj-1])*.5*(nj-nk);m0=(E_[nj]-p1)*1.15-m1*.15
        for i in range(nk+1,nj):t=(i-nk)/(nj-nk);E_[i]=p1*(2*t**3-3*t*t+1)+m0*(t**3-2*t*t+t)+E_[nj]*(3*t*t-2*t**3)+m1*(t**3-t*t)
        for _ in range(30):E_[nk+1:nj+4]=E_[nk+1:nj+4]*.5+(E_[nk:nj+3]+E_[nk+2:nj+5])*.25
        E_=proj(f,E_,3);E_[-1,0]=0;P,Qc,Wc,gc,ef,rf=suit(b,T,O,F,oh,h,E_,W[iT],nn_);add(P,Qc,Wc,gc,3,ef,rf)
        S=[O.copy()]+[proj(f,O+(E_-O)*(k+1)/K_,3) for k in range(K_)]
        for q in S:q[-1,0]=0
    S=np.array(S);NS=np.array([un(grad(f,q)) for q in S])
    from scipy.interpolate import CubicSpline
    vs=[.22,.5,.75,1.];KP=[F,F+oh*.0052-[0,.0022,0]]+[S[int(round(v*K_))]+NS[int(round(v*K_))]*((gap+.0020*fr[:,None] if BZ else gap)+.0085*(1-v)**1.4) for v in vs];KP=np.array(KP);nv=11;fall=np.zeros((nv,m,3));dist=np.zeros((nv,m))
    for i in range(m):
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(KP[:,i],axis=0),axis=1))];u=np.linspace(0,s[-1],nv);fall[:,i]=CubicSpline(s,KP[:,i])(u);dist[:,i]=s[-1]-u
    for _ in range(14):fall[:,1:-1]=fall[:,1:-1]*.5+(fall[:,:-2]+fall[:,2:])*.25
    if BZ:   # 윗깃 앞선은 꺾임선에서 고지 끝까지 곧게(안으로 파이면 아랫깃이 띠처럼 드러난다)
        k_=np.linspace(0,1,nv)[:,None]
        for i,w in((0,1.),(1,.65),(2,.3)):fall[:,i]=fall[:,i]*(1-w)+w*((fall[0,i]*(1-k_)+fall[-1,i]*k_)*[1,0,0]+fall[:,i]*[0,1,1])
    fall[:,-1,0]=0;e1=S[-1];nE=NS[-1];ed=un(S[-1]-S[-2])
    ti=P_['th']+.0008;R=[T-oh*ti-[0,.0120,0],T-oh*ti+[0,1,0]*(h*.30)[:,None],F-oh*(ti*.55)-[0,.0006,0]]+list(fall)+[fall[-1]-nE*.0017+ed*.0007,fall[-1]-nE*.0031-ed*.0006,S[int(K_*.78)]+NS[int(K_*.78)]*.0004]   # 안쪽은 옷 겉면까지 닿게: 떠 있으면 깃 끝 밑으로 어두운 조각이 보인다
    E=[np.full(m,.05),np.full(m,.05),np.full(m,.05)]+list(dist)+[np.zeros(m),np.zeros(m)-.002,np.zeros(m)-.01];R=np.array(R);E=np.array(E);nr=len(R)
    # 앞 끝: 두께만큼 접어 넣는 두 열
    along=un(R[:,1]-R[:,0]);nrm=np.array([oh[0]]*3+[NS[min(K_,int(k/(nv-1)*K_)),0] for k in range(nv)]+[nE[0]]*3);c1=R[:,0]-along*.0006-nrm*.0014;c2=R[:,0]+along*.0004-nrm*.0030;
    # 앞 끝을 자켓 목선·겉면까지 접어 내려 닫는다: 깃이 목선 위에 떠 있어 앞에서 보면 삼각 틈이 벌어졌다(2026-12-27 사용자 지적)
    pa_=np.vstack([T[0],T[0]*.5+O[0]*.5,S[1:,0]]);na_=np.vstack([oh[0],un(oh[0]+NS[0,0]),NS[1:,0]]);sa_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pa_,axis=0),axis=1))];u_=np.linspace(0,1,nv)*sa_[-1];al_=np.array([1.,0,0])
    for k in range(nv):
        q_=np.array([np.interp(u_[k],sa_,pa_[:,c]) for c in range(3)]);n_=np.array([np.interp(u_[k],sa_,na_[:,c]) for c in range(3)]);w_=1-.75*k/(nv-1);c2[3+k]=q_-n_*.0030-al_*.0016*w_;c1[3+k]=R[3+k,0]-al_*.0012*w_-nrm[3+k]*.0012
    c2[-3:-1]=S[-1,0]-NS[-1,0]*.0010
    if BZ:c1=R[:,0]-along*.0006-nrm*.0014;dp=np.r_[0,0,0,.15+.85*sm(.0,.3,np.linspace(0,1,nv)),1,.5,0][:,None];R[0,0]=R[0,1]*.8+R[0,0]*.2;R[1,0]=R[1,1]*.8+R[1,0]*.2;R[2,0]=R[2,1]*.35+R[2,0]*.65;R[-1,0]=R[-1,1];R[-2,0]=R[-2,0]*.5+R[-2,1]*.5;c1=R[:,0]-along*.0006*dp-nrm*.0014*dp;c2=R[:,0]+along*.0018*dp-nrm*.0042*dp
    if not BZ:c1[:3]=R[:3,0]-al_*.0012;c2[:3]=R[:3,0]-al_*.0016-[0,.0012,0];c2[-1]=R[-1,0]-nrm[-1]*.0010
    ep=np.minimum(E,np.linalg.norm(R-R[:,:1],axis=2)+0);ep[:3]=.05;ep[nr-3:]=E[nr-3:]
    G=np.concatenate([c2[:,None],c1[:,None],R],1);Ep=np.concatenate([np.zeros((nr,2)),ep],1);mc=m+2;P=G.reshape(-1,3);Qc=[[a*mc+i,a*mc+i+1,(a+1)*mc+i+1,(a+1)*mc+i] for a in range(nr-1) for i in range(mc-1)]
    WT_=W[iT];ci=np.r_[0,0,np.arange(m)];vv=np.r_[0,0,0,np.linspace(0,1,nv),1,1,.6];Wn,gn=nn_(P);k=np.repeat(.55*sm(.25,1.,vv),mc)[:,None];Wc=WT_[np.tile(ci,nr)]*(1-k)+Wn*k;gc=g[iT][np.tile(ci,nr)]*(1-k[:,0])+gn*k[:,0];rf=(3+nv//2)*mc+mc//2;add(P,Qc,Wc,gc,1,Ep.ravel(),(rf,np.array([.5,.6,-.2])));out.pop() if BZ else 0;print('깃 앞 끝',fall[-1,0].round(4),'뒤 끝',fall[-1,-1].round(4))
    # 가슴 주머니 덮개
    us=np.r_[0,.035,.12,.25,.38,.5,.62,.75,.88,.965,1];vv=np.r_[0,.06,.3,.55,.78,.95,1];UU,VV=np.meshgrid(us,vv);GW and (us:=np.r_[0,.03,.10,.2,.3,.4,.5,.6,.7,.8,.9,.97,1],vv:=np.r_[0,.05,.14,.25,.37,.5,.62,.74,.85,.95,1],);UU,VV=np.meshgrid(us,vv);S_=flapPt(b,UU,VV);ns=un(grad(f,S_.reshape(-1,3))).reshape(S_.shape);x0,x1=FLAP['x'];ex=np.minimum(np.minimum(UU,1-UU)*(x1-x0),(1-VV)*FLAP['h'][0]);of=FLAP['of']*np.minimum(1,.35+ex/.0014*.65);of=of if GW else np.where(VV==0,.0004,np.where(VV<.1,FLAP['of']*.8,of));   # 가운 앞주머니는 위가 트이고 옆·아래가 박혀 있다
    P=S_+ns*of[...,None];a_,c_=P.shape[:2];P=list(P.reshape(-1,3));Qf=[[r_*c_+i,r_*c_+i+1,(r_+1)*c_+i+1,(r_+1)*c_+i] for r_ in range(a_-1) for i in range(c_-1)];ef=list((ex if GW else np.where(VV<.02,.05,ex)).ravel())
    rim=[r_*c_ for r_ in range(a_)]+[(a_-1)*c_+i for i in range(1,c_)]+[r_*c_+c_-1 for r_ in range(a_-2,-1,-1)]+([i for i in range(c_-2,-1,-1)] if GW else []);o=len(P);sf=S_.reshape(-1,3);nf=ns.reshape(-1,3)
    for i in rim:P.append(sf[i]-nf[i]*.0012);ef.append(-.004)
    for k_ in range(len(rim)-1):Qf.append([rim[k_],rim[k_+1],o+k_+1,o+k_])
    P=np.array(P);Qf=np.array(Qf);
    c0=P[Qf];fnn=np.cross(c0[:,2]-c0[:,0],c0[:,3]-c0[:,1]);mid=P[:a_*c_].mean(0);want=np.where(np.arange(len(Qf))[:,None]<(a_-1)*(c_-1),np.array([[0,0,1.]]),c0.mean(1)-mid);fl=(fnn*want).sum(1)<0;Qf[fl]=Qf[fl][:,::-1];Wn,gn=nn_(P);add(P,Qf,Wn,gn,2,np.array(ef),((a_//2)*c_+c_//2,np.array([0,0,1.])));TR and out.pop()   # 트렌치의 건플랩은 coats.py가 얹는다
    if BZ:   # 몸판 목 끝의 앞 귀는 깃 사이로 가시처럼 내민다 — 아랫깃 뒤로 내린다
        X=X.copy();sr=b['src'];Xb=b['X']
        Q=Q[~np.isin(sr[Q],[v for r_ in rw[b['G']:] for v in r_ if v>=0]).any(1)]   # 목 솔기 위의 목띠는 뗀다: 깃이 다 덮는 자리인데 꺾임선보다 목 쪽에 있어 구겨진 안감처럼 비어져 나왔다
        rl=b['roll'];oy=np.argsort(rl[:,1]);rl=rl[oy]
        for r_ in rw:   # 앞단 모서리는 꺾임선보다 안쪽·바깥쪽으로 물린다: 그대로 두면 라펠을 뚫고 나와 안감이 구겨진 듯 보인다(2026-12-27 사용자 지적)
            v0=r_[0]
            if v0<0 or Xb[v0,1]<.45:continue
            y=min(Xb[v0,1],rl[-1,1]);tg=np.array([np.interp(y,rl[:,1],rl[:,k]) for k in range(3)])+[.0060,0,0]-un(b['N'][v0])*.0062;D_=(tg-Xb[v0])*float(sm(.45,.50,Xb[v0,1]))
            for c_,q_ in((0,1.),(1,.85),(2,.60),(3,.32),(4,.12)):
                v=r_[c_]
                if v>=0:X[sr==v]+=D_*q_
            pd=float(sm(.52,.56,Xb[v0,1]))*.0055
            for c_ in range(1,11):
                v=r_[c_]
                if v>=0:X[sr==v]-=un(b['N'][v])*pd*(1-.3*max(0,c_-7))   # 라펠에 덮이는 몸판은 눌러 둔다
    if BZ:   # 몸판은 어디서도 꺾임선보다 목 쪽으로 나오지 않는다
        lim=np.interp(X[:,1],rl[:,1],rl[:,0])+.0055;k_=(X[:,1]>.46)&(X[:,2]>ZC+.02)&(X[:,1]<rl[-1,1]+.01)&(X[:,0]<lim);X[k_,0]=lim[k_]
    for P,nr,Qp,Wp,gp,a,c in out:Q=np.vstack([Q,Qp+len(X)]);X=np.vstack([X,P]);N=np.vstack([N,nr]);W=np.vstack([W,Wp]);g=np.r_[g,gp];ja=np.vstack([ja,a]);jb=np.vstack([jb,c])
    return X,N,Q,W,g,ja,jb
def p4(W):i=np.argsort(-W,1)[:,:4];v=np.take_along_axis(W,i,1);return i,v/v.sum(1)[:,None]
def pull(b,W,g):
    """지퍼 손잡이: 앞단 왼쪽 가장자리에 매달린 납작한 고리 하나"""
    X=b['X'][:b['n0']];y0=.4350;q,n=b['near'](np.array([np.interp(y0,*np.array(P_['open']).T)+.0022,y0]));w=cKDTree(X).query(q)[1];V=[];K=[];NA=10
    for dy,rx,rz,k in((.0030,.0018,.0014,.8),(.0022,.0036,.0022,1.),(-.0010,.0038,.0022,1.),(-.0030,.0020,.0014,.75),(-.0060,.0024,.0014,.9),(-.0130,.0032,.0015,1.),(-.0165,.0030,.0014,1.),(-.0180,.0016,.0008,.85)):
        for i in range(NA):a=2*np.pi*i/NA;V.append(q+np.array([np.cos(a)*rx,dy,np.sin(a)*rz])+n*.0022);K.append(k)
    Q=[[j*NA+i,j*NA+(i+1)%NA,(j+1)*NA+(i+1)%NA,(j+1)*NA+i] for j in range(7) for i in range(NA)]
    for o in(0,7*NA):Q+=[[o+i,o+i+1,o+NA-2-i,o+NA-1-i] for i in range(NA//2-1)]
    V=np.array(V);Q=np.array(Q);c=V[Q].mean(1);fn=np.cross(V[Q[:,2]]-V[Q[:,0]],V[Q[:,3]]-V[Q[:,1]]);m=(fn*(c-V.mean(0)*[1,0,1]-c*[0,1,0])).sum(1)<0;Q[m]=Q[m][:,::-1];return V,Q,np.repeat(W[w][None],len(V),0),np.full(len(V),g[w]),np.array(K)
def hoodG():
    """뒤로 넘긴 후드의 단면들(둘레 × 34점). 후드티(knit.hood)의 처음 모양을 옮겨 둔 것 — 후드티를 고쳐도 롱패딩은 그대로다"""
    from scipy.interpolate import PchipInterpolator as PCHIP
    NV=34;P=[];C0=np.array([0,0,ZC]);AN=np.r_[np.linspace(.0,.20,13)[:-1],np.linspace(.20,2*np.pi-.20,85),2*np.pi-np.linspace(.20,.0,13)[1:]]+.0;NU=len(AN)
    for u in range(NU):
        a=AN[u];sa=a if a<np.pi and u<NU//2 else a-2*np.pi;d=abs(sa)/np.pi;e=np.array([np.sin(a),0,np.cos(a)])
        I=lambda *v:float(PCHIP([0,.12,.30,.50,.68,.84,1.],v)(d))
        ri=I(.066,.066,.063,.060,.058,.056,.055)
        w=I(.0235,.0290,.0370,.0440,.0560,.0680,.0730)
        yt=I(.6080,.6260,.6490,.6590,.6620,.6600,.6590)
        yb=I(.5800,.5840,.5950,.5880,.5300,.4990,.4930)
        o_=I(.0040,.0085,.0125,.0140,.0155,.0165,.0165);ri+=o_*.55;w+=o_*.75;yt+=.0020*float(sm(.1,.4,d));yb+=I(.0040,.0060,.0110,.0150,.0140,.0120,.0110)
        tp=np.exp(-(abs(sa)/.062)**1.5);yb+=.0075*tp;yt-=.0105*tp;w-=.0085*tp;ri+=.0010*tp
        for v in range(NV):
            b=2*np.pi*v/NV;co,si=np.cos(b),np.sin(b);bk=float(sm(.45,.80,d));k=2.35-.30*bk;s_=(abs(co)**k+abs(si)**k)**(-1/k);r=ri+w*(.5-.5*co*s_);y=(yt+yb)/2+(yt-yb)/2*si*s_;ou=max(0,-co)
            r-=(.006+.016*sm(.45,.9,d))*max(0,-si)**1.5
            y-=.0360*bk*np.exp(-((b-np.pi/2+.16)/.40)**2)
            g=np.exp(-((1-d)*np.pi*.10/.0050)**2)*(ou+.2);r-=.0024*g
            q=(y-yb)/(yt-yb);h=np.exp(-((q-.74)/.060)**2)*ou*float(sm(.40,.62,d));r-=.0042*h;r+=.0030*np.exp(-((q-.93)/.085)**2)*ou*bk;y-=.0100*float(sm(.80,1.,d))*max(0,si);r+=.0060*bk*ou*np.exp(-((q-.32)/.22)**2);y-=.0090*bk*ou*max(0,si)
            P.append(C0+e*r+[0,y,0])
    P=np.array(P)

    G=P.reshape(NU,NV,3)
    for _ in range(3):
        D=(np.roll(G,1,1)+np.roll(G,-1,1))/2-G;D[1:-1]=(D[1:-1]+(G[:-2]+G[2:])/2-G[1:-1])/2;G=G+.35*D
    return G
def hoodL(b,X,N,Q,W,g,ja,jb):
    """롱패딩 후드: 뒤로 넘긴 후드(hoodG)를 키우고, 앞은 열린 지퍼 양옆에서 끝나게 돌린다. 오른쪽 반만 만든다(mirror가 왼쪽을 만든다)"""
    n0=b['n0'];ct=cKDTree(X[:n0]);G=hoodG();NU=len(G);G=G[:NU//2+1][:,::2];nu,nv=G.shape[:2]
    A=np.arctan2(G[...,0],G[...,2]-ZC);R=np.hypot(G[...,0],G[...,2]-ZC);a0=.50;s=np.linspace(0,1,nu)[:,None];cen=G.mean(1)
    # 단면 각을 다시 매긴다: 앞 0 → a0
    am=np.arctan2(cen[:,0],cen[:,2]-ZC);am=np.maximum.accumulate(am);na=a0+(np.pi-a0)*(am-am[0])/(am[-1]-am[0]);d=(na/np.pi)[:,None];rc=R.mean(1)[:,None];sc=1.+.16*sm(.10,.6,d);R=rc+(R-rc)*sc+.0100+.0080*sm(.2,.7,d);yc=G[...,1].mean(1)[:,None];Y=yc+(G[...,1]-yc)*sc*(1+.05*sm(.5,1,d))+.0060
    P=np.stack([np.sin(na)[:,None]*R,Y,np.cos(na)[:,None]*R+ZC],2);P[-1,:,0]=0
    P=P[::2] if (nu-1)%2==0 else np.concatenate([P[:-1:2],P[-1:]]);nu=len(P);q=P.reshape(-1,3);Qh=[[u*nv+v,(u+1)*nv+v,(u+1)*nv+(v+1)%nv,u*nv+(v+1)%nv] for u in range(nu-1) for v in range(nv)]
    # 앞 끝은 둥글게 막는다
    c=P[0].mean(0);o=len(q);e=un(P[0].mean(0)-P[1].mean(0));r1=c+(P[0]-c)*.72+e*.0045;r2=c+(P[0]-c)*.30+e*.0065;q=np.vstack([q,r1,r2]);Qh+=[[v,(v+1)%nv,o+(v+1)%nv,o+v] for v in range(nv)]+[[o+v,o+(v+1)%nv,o+nv+(v+1)%nv,o+nv+v] for v in range(nv)]
    l=o+nv;Qh+=[[l+i,l+i+1,l+nv-2-i,l+nv-1-i] for i in range(nv//2-1)]
    Qh=np.array(Qh);cc=np.vstack([np.repeat(P.mean(1),nv,0),np.repeat((c-e*.01)[None],2*nv,0)]);fn=np.cross(q[Qh[:,2]]-q[Qh[:,0]],q[Qh[:,3]]-q[Qh[:,1]]);m=(fn*(q[Qh].mean(1)-cc[Qh].mean(1))).sum(1)<0;Qh[m]=Qh[m][:,::-1];nr=np.zeros_like(q);fn[m]*=-1
    for k in range(4):np.add.at(nr,Qh[:,k],fn)
    nr[np.abs(q[:,0])<1e-6,0]=0
    dd,j=ct.query(P.reshape(-1,3),24);w=1/(dd+.004)**2;w/=w.sum(1)[:,None];Wh=(W[:n0][j]*w[...,None]).sum(1).reshape(nu,nv,27).mean(1);gh=(g[:n0][j]*w).sum(1).reshape(nu,nv).mean(1)
    for _ in range(8):Wh[1:-1]=(Wh[:-2]+2*Wh[1:-1]+Wh[2:])/4
    ar=[5,6,7,8,23];mm=Wh[:,ar]*.75;Wh[:,2]+=mm.sum(1);Wh[:,ar]-=mm;ix=np.r_[np.repeat(np.arange(nu),nv),np.zeros(2*nv,int)];a=np.zeros((len(q),4));a[:,0]=.15;a[:,1]=.3;a[:,3]=.2;a[:,2]=.05*np.r_[np.tile(np.arange(nv)/nv,nu),np.tile(np.arange(nv)/nv,2)];c_=np.zeros((len(q),4));c_[:,2]=.3
    return np.vstack([X,q]),np.vstack([N,un(nr)]),np.vstack([Q,Qh+len(X)]),np.vstack([W,Wh[ix]]),np.r_[g,gh[ix]],np.vstack([ja,a]),np.vstack([jb,c_])
def rl_(b,XX,g):
    """꺾임선 점 번호(아래 → 위, 오른쪽·왼쪽)와 그 선을 따라 움직일 몫"""
    if 'rlp' not in b:return {}
    F=b['rlp'];t=cKDTree(XX);I=[t.query(F*[s,1,1])[1].tolist() for s in(1,-1)];y=XX[:,1];xr=np.interp(y,F[:,1],F[:,0]);w=(1-sm(0,.036,np.abs(XX[:,0])-xr))*(XX[:,2]>ZC)*(1-np.clip(g*2-.4,0,1))*sm(0,.004,y-F[0,1]+.004)*(y<F[-1,1]+.02)
    return {'rl':{'i':I,'w':b64(np.round(np.clip(w,0,1)*255),'u1')}}
def main():
    b=build();X,N,Q=b['X'],b['N'],b['Q'];q=X[Q];n1=np.cross(q[:,1]-q[:,0],q[:,3]-q[:,0]);n2=np.cross(q[:,3]-q[:,2],q[:,1]-q[:,2]);print('반쪽',len(X),len(Q),'뒤집힘',int(((n1*n2).sum(1)<0).sum()),X[Q[(n1*n2).sum(1)<0]].mean(1).round(3).tolist())
    J=json.load(open(GJ));TP=J['n2']['tops'];W,g=weightsOf(b,J)
    rw_=b['rows'];m_=len(rw_[0]);a1=np.zeros(b['n0']);a2=np.full(b['n0'],.012);o0=X[:b['n0']];lo=[cKDTree(o0[r]) for r in(rw_[0],rw_[2])];armv=b['arm'][:b['n0']]
    dI,kI=lo[0].query(o0);dO,kO=lo[1].query(o0);a1=np.where(armv,1+dO/b['bw'][kO],-1-dI/b['bw'][kI])*.1;ro=np.minimum(b['bv']/b['bw'],.985)*.1;a2=np.where(armv,ro[kO],ro[kI])   # 띠 자리는 조각 반폭으로 나눈 비율로 담는다: 길이로 담으면 폭이 변하는 겨드랑이 쪽에서 두 삼각형이 다르게 보간돼 가장자리가 물결친다
    for r,q in zip(rw_[:3],(-1,0,1)):a1[r]=q*.1;a2[r]=ro
    if DN:a2=0*a2   # 데님에서 ja.y는 조각 번호(0 몸판, .1 깃, .2 주머니 덮개), ja.z는 깃·덮개의 가장자리에서 잰 거리
    a1=np.clip(a1,-.15,.15)[b['src']];a2=a2[b['src']]
    lv=np.full(len(X),-.05);rows=b['rw'];zz=b['G']-1;cf=np.full(b['n0'],-1.)
    for j,s in zip(range(zz-4,len(rows)),[-1,-.8,-.5,-.25,0]+([.04,.12,.26,.42,.50,.58,.74,.88,1.] if PD else [.03,.12,.34,.58,.80,1.])):
        for v in rows[j]:
            if v>=0:cf[v]=s
    cf=cf[b['src']];py,po=np.array(P_['open']).T;fe=X[:,0]-np.interp(X[:,1],py,po);fe=np.where((X[:,2]>ZC)&~b['arm'],np.clip(fe,-.01,.3),.3)
    ja_=np.stack([a1,a2,cf*.05,np.minimum(b['dc'],.2)],1);jb_=np.stack([b['ang'][:,0]*.5,b['ang'][:,1]*.5,fe,b['inner']],1)
    if LG:X,N,Q,W,g,ja_,jb_=hoodL(b,X,N,Q,W,g,ja_,jb_)
    if DN:X,N,Q,W,g,ja_,jb_=parts(b,X,N,Q,W,g,ja_,jb_)
    P2={}
    if PD:   # 민무늬: 점·면·무게는 그대로, 자리와 방향만 하나 더 담는다
        global FLAT;FLAT=1;b2=build();FLAT=0;X2,N2,Q2=b2['X'],b2['N'],b2['Q']
        if LG:X2,N2,Q2,*_=hoodL(b2,X2,N2,Q2,W[:len(X2)],g[:len(X2)],ja_[:len(X2)],jb_[:len(X2)])
        assert X2.shape==X.shape and (np.sort(Q2,1)==np.sort(Q,1)).all();print('민무늬에서 면 방향이 다른 사각형',int((Q2!=Q).any(1).sum()));XB,(NB,),_,o2,_=mirror(X2,[N2],Q)
    XX,(NN,),QQ,o,sg=mirror(X,[N],Q);
    if PD:assert (o2==o).all();P2=dict(p2=P16(XB),n2=N8(NB))
    J4,V4=pack4(W,o,sg);ja=ja_[o];jb=jb_[o]
    if os.environ.get('JKDBG'):np.savez(os.environ['JKDBG'],o=o,sg=sg,rows=np.array(b['rows'][:3]))
    # 단추 자리: 겉면(바깥 겹) 앞쪽에서 x,y로 찾는다
    fr=np.nonzero((X[:b['n0'],2]>ZC+.02))[0];ft=cKDTree(X[fr][:,:2])
    def near(xy):d,k=ft.query(xy,8);w=1/(d+1e-4)**2;w/=w.sum();z=(X[fr[k],2]*w).sum();n=(N[fr[k]]*w[:,None]).sum(0);return np.array([*xy,z+.0002]),n/np.linalg.norm(n)
    b['near']=near
    if DN:EX=extraButtons(b)
    SV,SQ,SW,SG,SK=pull(b,W,g) if PD else snaps(b,W,g,[.4235,.3640,.3040,.2440] if GW else [.4235,.3690] if BZ else [.5620,.5130,.4640,.4150,.3455] if DN else [.5700,.5120,.4540,.3960,.3440],**(dict(r=.0072 if BZ else .0062,ex=EX) if DN else {}));from weights import vnorm;SN=vnorm(SV,SQ);sj,sw=p4(SW)
    # 가릴 것: 자켓에 덮이고 가장자리(앞 트임·목·밑단·소매 끝)에서 mg 넘게 들어간 곳. 이너마다 다르다. 속옷부터 셔츠 깃·조끼까지 여기 목록에 없는 이너는 자켓을 뚫는다
    n0=b['n0'];half=X[:n0];ct=cKDTree(half);R=b['rw'];tp=np.array([X[v] for v in R[-1]]);fp=np.arctan2(tp[:,0],tp[:,2]-ZC);so=np.argsort(fp)
    def hide(P,mg,mn=None,sl=0.,hm=.022,hand=False):
        A=np.abs(P);mn=mn or mg;ph=np.arctan2(A[:,0],P[:,2]-ZC);t,r=AX.q(A);arm=(r<.056)&(t>.045);op=np.interp(P[:,1],py,po)
        cv=(ct.query(A)[0]<.060)&(P[:,1]>P_['hem']+hm)&~((P[:,2]>ZC)&(A[:,0]<op+mg*(1-.6*sm(.420,.380,P[:,1]))));cv&=~((r<.080)&(t>.100)&hand);cv&=P[:,1]<np.interp(ph,fp[so],tp[so,1])-mn
        return np.where(arm,t<P_['te']-sl,cv)
    pk=lambda h:base64.b64encode(np.packbits(h.astype('u1'),bitorder='little').tobytes()).decode();hd={};PT=lambda q:U(q['p'],'<i2').reshape(-1,3)/16384.
    def put(k,q,*a,**w):
        h=hide(PT(q),*a,**w)
        if k.endswith('/깃'):i_=np.arange(len(h));h=h&~((i_<880)&(i_%16<6))   # 목을 두르는 안쪽·접힌 줄은 늘 그린다: 위에서 보면 뜯긴 듯 보였다
        if k.endswith('|o/앞단'):h=h&(PT(q)[:,1]<.598)   # 깃을 푼 셔츠의 목 안쪽 안단도 마찬가지
        hd[k]=pk(h);print('가린',k,int(h.sum()),'/',len(h))
    put('body',J['n2']['body'],.030,.010,sl=.012,hand=True)
    if LH and not RB:   # 롱: 앞섶 틈으로 두 다리 안쪽이 보인다 — 앉으면 바깥쪽도 보이므로 다리는 지우지 않는다
        P=PT(J['n2']['body']);h=hide(P,.030,.010,sl=.012,hand=True)&~(P[:,1]<.340);hd['body']=pk(h);print('가린 몸(롱)',int(h.sum()))
    for k in('반팔티','긴팔티','민소매'):put(k,TP[k],.024,.006)
    for k in('오버반','오버긴'):put(k,TP[k],.016,.006,hm=-.003)   # 자락이 다리에 밀려 흔들려도 시보리를 덮지 않게 밑단 바로 아래까지 가린다
    put('조끼',TP['조끼'],.012,-.004,hm=-.003)
    for k in('니트','맨투맨','폴라','반팔니트'):   # 도톰한 이너: 밑단 시보리도 자켓 밑단 속에 든다
        if k in TP:put(k,TP[k],.020,.006,hm=.004)
    if '니트조끼' in TP:put('니트조끼',TP['니트조끼'],.016,-.004,hm=.004)
    for k in('주머니','끈'):
        if k in J['n2'].get('knit',{}):put('니트_'+k,J['n2']['knit'][k],.006,.0)
    for k,q in J['shirt2'].items():
        for a_ in[a for a in('앞단','단추','소매단') if a in q]:put(k+'/'+a_,q[a_],.010,.006)
        if DN or PD:put(k+'/깃',q['깃'],.0110,.004)   # 셔츠 깃은 데님 깃 안에: 앞섶에 덮이는 자리는 그리지 않는다
    # 무게는 16비트: 255단계로 반올림하면 팔을 든 자세에서 점이 .0008쯤 어긋나 가는 띠가 물결친다
    J.setdefault('outer',{})[KIND]=dict(**P2,p=P16(XX),n=N8(NN),i=b64(tri(QQ),'<u2'),j=b64(J4,'u1'),w=b64(np.round(V4*65535),'<u2'),g=b64(np.round(np.clip(g[o],0,1)*255),'u1'),ja=P16(ja),jb=P16(jb),**rl_(b,XX,g[o]),snap=dict(p=P16(SV),n=N8(SN),i=b64(tri(SQ),'<u2'),j=b64(sj,'u1'),w=W8(sw),g=b64(np.round(np.clip(SG,0,1)*255),'u1'),k=b64(np.round(SK*255),'u1')),hide=hd)
    json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print('점',len(XX),'사각형',len(QQ)+len(SQ),'크기',len(json.dumps(J['outer'][KIND])))
if __name__=='__main__':main()

