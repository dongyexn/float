# 포마드 가닥 표. 뒷머리는 댄디컷 뒷가닥(pre.py의 GR). T=탑뷰 F=앞 S=옆(사람 왼쪽) Q·R=반측면(가르마 쪽·반대쪽) Z=(방위,높이각)
W[:]=WP
def dd(*T):      # 여러 그림에서 딴 점을 한 줄로: 되돌아가는 점은 버리고, 고르게 나눈 뒤 부드럽게 편다(이음매 꺾임 방지)
    o=[]
    for v,P in T:
        d=top(P) if v=='T' else np.array([dirv(np.array(float(a)),np.array(float(e))) for a,e in P]) if v=='Z' else pick(v,sx(P) if v=='S' else qx(P,v) if v in 'QR' else fx(P,v=='B'))
        if v=='S':d[:,0]=np.abs(d[:,0])
        for p in d:
            if len(o)>1 and (p-o[-1])@(o[-1]-o[-2])<.25*np.linalg.norm(p-o[-1])*np.linalg.norm(o[-1]-o[-2]):
                print('버림',v,np.round(np.ravel(azel(p[None]))).tolist());continue
            o.append(p)
    o=np.array(o);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1))];from scipy.interpolate import PchipInterpolator as Pc
    q=Pc(l,o)(np.linspace(0,l[-1],41));f=G2(np.pad(q,((12,12),(0,0)),mode='reflect',reflect_type='odd'),(2.6,0))[12:-12];return un(f[::4])
def put(nm,T,tier,**k):
    for i,(D,w,*kk) in enumerate(T):lock('%s%d'%(nm,i),'D',D,w,tier,**{**dict(gv=(-.4,.15),nr=40,nc=13,bg=.014,th=.016,tp=2.,w0=.6,tw=.08,root=.08,rb=.5,fl=.004),**k,**(kk[0] if kk else {})})
# 헤어라인과 이마 안쪽·관자놀이: 가닥을 낱개로 겹치지 않고 한 장으로 빗는다(겹치면 계단처럼 층지고 뿌리가 잘려 보인다).
# 밑단 = 시안 헤어라인(HE, 앞 그림), 세로줄 = 시안에서 딴 결. 줄 사이가 한 가닥이고 얕은 골로만 나뉜다
HE=np.array([(120,520),(145,500),(166,450),(168,395),(198,352),(235,325),(270,303),(332,293),(336,288),(388,297),(392,286),(440,302),(490,289),(494,297),(545,289),(600,297),(645,322),(690,358),(712,395),(714,450),(735,500),(760,530)],float)
HS=Hl(RS+.008)
def toF(d,h):q=(HO+d*h(d)[...,None])@PJ['F'].L.T+PJ['F'].t;return np.stack([(450+0*q[...,0]+q[...,0]-450)/SC,(q[...,1]-521)/SC+680],-1)      # 아래 fxi와 함께 앞 그림 화소로
_iL=HE[:,0]<206;_iR=HE[:,0]>687;XL=lambda y:np.interp(y,HE[_iL][::-1,1],HE[_iL][::-1,0]);XR=lambda y:np.interp(y,HE[_iR][:,1],HE[_iR][:,0])      # 옆 헤어라인: 높이 → 가로
def Fpx(d,h=HS):
    q=toF(d,h);u=(q[...,0]*SC-450)/SC+491;return np.stack([(u-491)/1.078+440,(q[...,1]-18)/1.078],-1)
BL=[]
def sheet(nm,lanes,n=13,m=34,A=.0085,end=.30,pt=0,sm=99):      # pt번째 줄부터는 끝이 드러나므로 한 가닥씩 뾰족하게 스러진다. 그 앞은 위 가닥 밑으로 이어져 숨는다
    C=np.array([G2(d,(0,0)) for d in lanes]);k=len(C);from scipy.interpolate import PchipInterpolator as Pc
    C=un(np.array([[np.interp(np.linspace(0,1,m),np.linspace(0,1,c.shape[0]),c[:,j]) for j in range(3)] for c in C]).transpose(0,2,1))
    u=np.linspace(0,k-1,(k-1)*n+1);D=un(Pc(np.arange(k),C,axis=0)(u)).transpose(1,0,2);t=np.linspace(0,1,m)[:,None]      # 줄(m)×칸
    p=Fpx(D[0]);q0=np.stack([np.interp(p[:,0],HE[:,0],HE[:,0]),np.interp(p[:,0],HE[:,0],HE[:,1])],1);hd=np.concatenate([np.linspace(a,b,24) for a,b in zip(HE[:-1],HE[1:])]);q1=hd[((p[:,None]-hd[None])**2).sum(-1).argmin(1)]      # 가운데는 바로 위아래로, 옆은 가장 가까운 헤어라인 점으로
    ws=np.maximum(ss(262,222,p[:,0]),ss(640,684,p[:,0]))[:,None];tg=q0*(1-ws)+q1*ws;wk=ss(545,520,p[:,1])[:,None];tg=p+(tg-p)*wk;mv=pick('F',fx(tg),HS)-pick('F',fx(p),HS)
    D=un(D+mv[None]*ss(.22,0,t)[...,None])
    s=u-np.floor(u);s[-1]=1;g=1-np.abs(2*s-1)**2.2;lo=mc(HT,[((azel(D)[1]+85)*2).ravel(),(azel(D)[0]+180).ravel()],order=1,mode='nearest').reshape(D.shape[:2])
    lo=G2(lo,(2,2),mode='nearest')
    w_=np.linalg.norm(D[:,(np.floor(u).astype(int)*n).clip(0,len(u)-1)]-D[:,((np.floor(u).astype(int)+1)*n).clip(0,len(u)-1)],axis=-1);wl_=np.clip(G2(w_,(1,n*.5),mode='nearest')/.16,.25,1.15)
    f=ss(0,.16,t);r=Hl(RS)(D)+.003+.003*f;r=np.maximum(r,IN(D)*ss(.40,.80,t)+r*(1-ss(.40,.80,t)))      # 앞머리 밑에 깔리는 속판: 뿌리 쪽은 두피에 붙여 이마선에 띠로 비치지 않게
    r=r;r=r+(np.maximum(r,lo+.003)-r)*ss(.04,.34,t)*ss(pt-1,pt,u)[None]+A*g[None]*ss(.02,.30,t)*wl_
    li_=np.clip(np.floor(u).astype(int)-sm,-1,4);LA=np.zeros(6);LE=np.array([.80,.56,.50,.3,.3,.95]);BL.append((D[:,u>=min(sm-1,k-1)],np.maximum(ss(.04,.34,t)*one(*D.shape[:2]),ss(k-2.2,k-1.2,u)[None]*one(m,1))[:,u>=min(sm-1,k-1)]));pk=ss(pt-1,pt,u)[None];q_=(1-g)[None]*.42*pk;e_=.10+(end-.10)*pk;sd_=ss(sm-1,sm,u)[None];b=ss(1-e_-q_,1-q_*.9,t)
    lb=G2(np.maximum(mc(HB,[((azel(D)[1]+85)*2).ravel(),(azel(D)[0]+180).ravel()],order=1,mode='nearest').reshape(D.shape[:2]),Hl(RS)(D)+.011),(3,3),mode='nearest');g2=s**.8*ss(1,.90,s);r2=Hl(RS)(D)+.003+.011*f;r2=r2+(np.maximum(r2,lb+.0015)-r2)*ss(.04,.30,t);b2=ss(.30,.60,t);r2=r2*(1-b2)+(lb+.0035)*b2+g2[None]*LA[li_][None]*ss(.0,.14,t)*(1-np.clip(t/LE[li_][None],0,1)**1.6)-(np.maximum(.0075*ss(.74,1,t),.022*ss(k-2.0,k-1.35,u)[None]*ss(-.05,.2,t))+(.010*ss(.62,.90,t))*ss(sm+1.7,sm+2.6,u)[None])      # 옆: 위 가닥이 아래 가닥을 덮고, 골은 뒤로 갈수록 얕아져 밑머리 면과 하나가 된다
    r=r*(1-b)+((lo-.010)*pk+(Hl(RS)(D)+.02)*(1-pk))*b;r=r*(1-sd_)+r2*sd_;r=np.maximum(r,Hl(RS)(D)+.003)
    od=np.floor(u).astype(int)%2;su=np.where(od==1,1-s,s);P=HO+D*r[...,None];uv=np.stack([np.broadcast_to(.5+(su-.5)*.84,r.shape),np.broadcast_to(.16+.7*t,r.shape)],-1)
    nn=np.cross(P[m//3,1:]-P[m//3,:-1],P[m//3+1,:-1]-P[m//3,:-1]);flip=(nn*D[m//3,:-1]).sum()<0
    if nm=='?':return
    if SF*(1 if flip else -1)<0:P,uv=P[:,::-1],uv[:,::-1]
    c=r.shape[1];M.grid(P,uv,one(*r.shape),nm,one(*r.shape)*ss(.3,1,t),3);I_=np.arange(m*c).reshape(m,c);q_=np.stack([I_[:-1,:-1],I_[1:,:-1],I_[1:,1:],I_[:-1,1:]],-1).reshape(-1,4);HT[:]=np.maximum(HT,rmap(P.reshape(-1,3),np.r_[q_[:,[0,1,2]],q_[:,[0,2,3]]]))
# 바탕 머리에서 시안 헤어라인보다 내려온 부분을 잘라 낸다(경계는 위 판이 덮는다)
# 옆 헤어라인: 판을 덧대지 않고 밑머리의 앞 가장자리를 시안 헤어라인(HE)까지 뒤로 당긴다(두께는 그대로 가져간다). 덧댄 판은 짧은 옆에서 얼룩과 턱이 비친다
w_m=rmap(Vb[:nVb],Ib[Ib.max(1)<nVb]);_va=un(Vb[:nVb]-HO);_a,_e=azel(_va);_la=np.linalg.norm(Vb[:nVb]-HO,axis=1)-R(_va)
for _sg,_k in((-1,slice(1,7)),(1,slice(15,21))):
    _ha,_he=azel(pick('F',fx(HE[_k]),HS));w_o=np.argsort(_he);w_row=E_[:,0];w_rg=(np.arange(181) if _sg>0 else -np.arange(181))+180;w_on=w_m[:,w_rg]>.1;w_b=np.where(w_on.any(1),w_on.argmax(1),0).astype(float);w_b=__import__('scipy.ndimage',fromlist=['x']).median_filter(w_b,9)
    w_s=np.where(w_b>12,np.clip(np.interp(w_row,_he[w_o],np.abs(_ha)[w_o])-w_b,0,30),0.)*ss(_he.min()-7,_he.min()+1,w_row);w_s=g1(w_s,2.,mode='nearest');w_q=(_a*_sg>0)&(_e>_he.min()-8);w_bb=np.interp(_e,w_row,w_b);w_t=np.clip((np.abs(_a)-w_bb)/46.,0,1)
    _a=np.where(w_q,_sg*(np.abs(_a)+np.interp(_e,w_row,w_s)*(1-w_t)**1.5),_a);print('헤어라인 당김',_sg,[(float(w_row[k]),float(w_b[k]),round(float(w_s[k]),1),round(float(np.interp(w_row[k],_he[w_o],np.abs(_ha)[w_o])),1)) for k in range(0,len(w_row),6) if w_s[k]>0])
_vd=dirv(_a,_e);_ch=np.linalg.norm(_vd-_va,axis=1)>1e-4;Vb[:nVb][_ch]=(HO+_vd*(R(_vd)+_la)[:,None])[_ch]
_v=Vb-HO;_p=Fpx(un(_v));_x,_y=_p.T;_f=(_v[:,2]>-.05)&(_x>120)&(_x<762)&(_y<505);_cut=lambda k,a,b:_f&np.where(_y<350,(_y>np.interp(_x,HE[:,0],HE[:,1])-34-a)&(_x>222)&(_x<668),False);_k=20*ss(500,440,_y)-3;_in=_cut(_k,0,0)
_dn=_cut(_k+28*ss(430,370,_y)*(_x<440),46*ss(345,315,_x),30)&~_in;_r=np.linalg.norm(_v,axis=1);_q=_r.copy();_q[_dn]=np.minimum(_r,Hl(RS)(un(_v))+.004)[_dn];Vb[:]=HO+_v*(_q/_r)[:,None]      # 자른 자리 둘레는 두피 쪽으로 눌러 앉힌다 — 더 자르면 가르마 끝에 살이 비치고, 그냥 두면 판 위로 턱이 비친다
Ib=Ib[~_in[Ib].any(1)];HT[:]=rmap(Vb,Ib);HB=rmap(Vb[:nVb],Ib[Ib.max(1)<nVb]);HB=G2(fill(HB),(5,5),mode=('nearest','wrap'));SF=1
# 밑: 큰 가닥 사이로 속이 비치지 않게 까는 넓고 납작한 판
put('밑',[(dd(('T',[(430,560),(640,500),(860,520)]),('S',[(400,235),(480,300)])),250)],3,bg=.002,th=.010,fl=0.,tp=1.5,rb=.2,dz=-.022)
# 옆: 헤어라인에서 나와 45도로 휘어 내려간다. 끝은 보이지 않는 곳에 둔다 — 위 세 줄은 댄디컷 뒷가닥 밑, 아래 줄은 귀 뒤. 양쪽이 같다(반대쪽은 좌우를 뒤집는다)
m=lambda D:D*[-1,1,1];SD=[[(209,350),(300,357),(420,394),(545,452),(655,506)],[(217,398),(300,404),(410,440),(515,497),(615,560)],[(244,450),(300,464),(376,488),(455,512),(550,560)],[(262,482),(300,500),(340,514),(374,528)],[(302,545),(312,555),(322,569)]]
sheet('안',[dd(('F',[(296,303),(278,240),(300,160),(360,112)])),dd(('F',[(330,294),(318,225),(350,155),(420,112)])),dd(('F',[(366,301),(364,236),(400,178),(480,136)])),dd(('F',[(401,309),(408,246),(452,194),(540,160)])),dd(('F',[(424,311),(438,258),(490,212),(590,192)])),dd(('F',[(474,300),(500,266),(556,238),(650,240)])),dd(('F',[(545,294),(582,278),(640,276),(705,300)])),dd(('F',[(610,304),(645,306),(695,322)]),('S',[(300,345)]))]+[dd(('S',q)) for q in [[(209,350),(240,352),(280,362)]]],pt=8,sm=99)
sheet('안ㄱ',[dd(('F',[(352,300),(330,240),(290,190),(230,170)])),dd(('F',[(322,304),(296,252),(250,215),(185,210)])),dd(('Q',[(430,310),(385,296),(312,312),(236,362)])),dd(('Q',[(374,328),(316,338),(242,376),(165,422)]))]+[m(dd(('S',q))) for q in [[(209,350),(240,352),(280,362)]]],pt=3,sm=99)
# 윗머리 뒤: 결이 모두 가마(가르마 끝)에서 퍼져 나와 뒤 윗단 끝까지 한 가닥으로 이어진다
# 초승달 가닥: 뿌리는 모두 가마, 바깥으로 부풀었다가 가운데로 모인다. 바깥부터 놓는다
def cres(P):      # 가마 → 시안 뒷그림 점들
    d=pick('B',fx(P,1));o=np.vstack([WP,un(WP*.55+d[0]*.45),d]);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1))];from scipy.interpolate import PchipInterpolator as Pc
    q=Pc(l,o)(np.linspace(0,l[-1],41));return un(G2(np.pad(q,((12,12),(0,0)),mode='reflect',reflect_type='odd'),(3.,0))[12:-12][::4])
put('뒤ㅁ',[(cres(p),w) for p,w in(([(238,135),(150,215),(124,330),(188,462)],100),([(525,120),(665,205),(712,310),(680,466)],104),([(290,142),(228,225),(236,340),(322,492)],100),([(455,126),(578,215),(606,330),(545,492)],104),([(372,136),(408,225),(430,340),(434,520)],112))],3,nr=26,nc=9,w0=.3,tp=1.9,bg=.008,th=.013,fl=0.,rb=.35,root=.08)
put('뒤',[(cres(p),w) for p,w in(([(235,135),(160,215),(138,320),(182,425)],98),([(560,118),(700,205),(752,305),(748,412)],104),([(262,135),(188,215),(176,325),(258,424)],96),([(490,122),(625,205),(664,315),(604,428)],100),([(312,140),(272,215),(292,335),(392,460)],92),([(425,130),(520,215),(546,325),(466,460)],98))],2,nr=32,nc=11,w0=.16,tp=2.1,bg=.011,th=.016,fl=.003,rb=.35,root=.08)
# 윗머리: 결은 모두 가마(탑뷰 590·290)에서 나온다. 뒤에서 앞으로 놓아 앞 가닥이 덮는다. S 좌표는 시안 옆 그림 칸에서 30을 뺀 것. 시안은 넓고 매끈한 잎이라 빗결은 거의 넣지 않는다
S_=lambda P:('S',[(x-30,y) for x,y in P])
def SM(P):d=pick('S',sx([(x-30,y) for x,y in P]));d[:,0]=-np.abs(d[:,0]);a,e=azel(d);return('Z',list(zip(a,e)))      # 반대쪽: 시안의 좌우 끝자리가 대칭이라 옆 그림을 뒤집어 쓴다
# 앞머리 뒤 바탕: 초승달 끝과 앞머리 사이가 빈 골로 보이지 않게 까는 이어진 면
put('밑앞',[(dd(('F',[(232,232),(300,190),(375,168),(450,160),(530,166),(610,186),(678,228)])),200)],3,nr=44,nc=13,bg=.001,th=.010,fl=0.,tp=6.,w0=.9,rb=.9,dz=.006)
put('옆위',[
 (dd(('T',[(645,300),(850,340),(1000,420)]),S_([(480,260),(560,362),(690,388)])),150),
 (dd(('T',[(545,296),(360,330),(215,410)]),SM([(480,260),(560,362),(680,388)])),150),
 (dd(('T',[(640,315),(790,400),(935,500)]),S_([(372,250),(415,328),(488,356)])),128),
 (dd(('T',[(545,312),(400,400),(270,500)]),SM([(372,250),(415,328),(482,358)])),128),
 (dd(('T',[(625,330),(750,450),(890,590)]),S_([(290,250),(325,345),(390,396)])),118),
 (dd(('T',[(553,330),(435,450),(325,590)]),SM([(290,250),(325,345),(386,396)])),118),
 (dd(('T',[(560,345),(475,520),(350,670)]),SM([(235,250),(250,335),(296,402)])),118),
 (dd(('T',[(610,350),(700,520),(860,670)]),S_([(235,250),(250,335),(298,402)])),118)],1,root=.06,rb=.8,w0=.5,rd=.006,bg=.013,th=.018,gv=(),cm=0,lim=1,tp=2.8)
# 앞으로 넘어오는 큰 초승달 셋(오른쪽 → 왼쪽 → 가운데가 맨 위). 끝은 앞머리 뒤까지 이어져 속이 비치지 않는다
put('위',[(dd(('T',[(605,300),(700,420),(830,550)]),('F',[(672,190),(724,274)])),150),(dd(('T',[(560,298),(474,370),(440,480),(464,592),(535,682),(625,724)])),150),(dd(('T',[(588,298),(574,400),(604,530),(686,645),(800,722)])),160)],1,root=.06,rb=.8,w0=.5,rd=.006,bg=.014,th=.020,gv=(),cm=0,fl=0.,lim=1,tp=2.6)
# 앞머리: 헤어라인에서 짧게 서고 끝이 오른쪽으로 눕는다. 양 끝은 관자놀이로 떨어진다
# 뿌리는 시안 헤어라인의 홈(334·390·492·546) 사이를 꽉 채우고 이마에서 바로 솟는다(cov). 처음 두 점은 같은 가로 — 뿌리 끝이 비스듬하면 이마에 삼각형이 줄지어 보인다
_f=dict(nr=40,root=.10,rb=.45,w0=.80,th=.022,bg=.013,gv=(),cm=0,lim=1,cov=.03)
put('앞ㄱ',[(dd(('F',[(345,278),(296,264),(248,282),(221,328),(211,390)])),66,dict(fl=.004)),(dd(('F',[(356,284),(322,238),(262,217),(196,250),(138,312)])),76,dict(fl=.006))],1,**_f,tp=2.4,fw=.010)
put('앞ㄴ',[(dd(('F',[(536,278),(586,262),(634,279),(661,326),(668,389)])),66,dict(fl=.004)),(dd(('F',[(520,297),(520,262),(540,224),(590,207),(680,246)])),78,dict(fl=.010))],1,**_f,tp=2.4,fw=.010)
put('앞',[(dd(('F',[(466,300),(464,262),(470,222),(506,186),(578,153)])),78,dict(fl=.046)),(dd(('F',[(414,301),(410,262),(414,222),(436,184),(482,152)])),78,dict(fl=.046)),(dd(('F',[(362,298),(355,258),(354,218),(376,178),(440,150)])),78,dict(fl=.046))],1,**_f,tp=2.,fw=.012)
