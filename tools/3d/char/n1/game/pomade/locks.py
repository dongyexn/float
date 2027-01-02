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
HE=np.array([(120,520),(150,500),(165,460),(177,425),(180,400),(188,375),(205,350),(235,327),(270,313),(274,304),(312,304),(345,298),(356,298),(399,310),(403,300),(422,312),(471,293),(475,303),(510,297),(545,294),(600,302),(640,318),(688,351),(700,380),(704,420),(716,455),(735,500),(760,530)],float)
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
    f=ss(0,.16,t);r=Hl(RS)(D)+.003+.013*f;r=np.maximum(r,IN(D)*ss(.10,.45,t)+r*(1-ss(.10,.45,t)));r=r+(np.maximum(r,lo+.003)-r)*ss(.04,.34,t)*ss(pt-1,pt,u)[None]+A*g[None]*ss(.02,.30,t)*wl_
    li_=np.clip(np.floor(u).astype(int)-sm,-1,4);LA=np.array([.019,.016,.008,0.,0.,0.]);LE=np.array([.80,.56,.50,.3,.3,.95]);BL.append((D[:,u>=min(sm-1,k-1)],np.maximum(ss(.18,.72,t)*one(*D.shape[:2]),ss(k-2.2,k-1.2,u)[None]*one(m,1))[:,u>=min(sm-1,k-1)]));pk=ss(pt-1,pt,u)[None];q_=(1-g)[None]*.42*pk;e_=.10+(end-.10)*pk;sd_=ss(sm-1,sm,u)[None];b=ss(1-e_-q_,1-q_*.9,t)
    lb=G2(np.maximum(mc(HB,[((azel(D)[1]+85)*2).ravel(),(azel(D)[0]+180).ravel()],order=1,mode='nearest').reshape(D.shape[:2]),Hl(RS)(D)+.011),(3,3),mode='nearest');g2=s**.8*ss(1,.90,s);r2=Hl(RS)(D)+.003+.011*f;r2=r2+(np.maximum(r2,lb+.0015)-r2)*ss(.04,.30,t);b2=ss(.30,.60,t);r2=r2*(1-b2)+(lb+.0035)*b2+g2[None]*LA[li_][None]*ss(.0,.14,t)*(1-np.clip(t/LE[li_][None],0,1)**1.6)-(np.maximum(.0075*ss(.74,1,t),.022*ss(k-2.0,k-1.35,u)[None]*ss(-.05,.2,t))+(.010*ss(.62,.90,t))*ss(sm+1.7,sm+2.6,u)[None])      # 옆: 위 가닥이 아래 가닥을 덮고, 골은 뒤로 갈수록 얕아져 밑머리 면과 하나가 된다
    r=r*(1-b)+((lo-.010)*pk+(Hl(RS)(D)+.02)*(1-pk))*b;r=r*(1-sd_)+r2*sd_;r=np.maximum(r,Hl(RS)(D)+.003)
    od=np.floor(u).astype(int)%2;su=np.where(od==1,1-s,s);P=HO+D*r[...,None];uv=np.stack([np.broadcast_to(.5+(su-.5)*.84,r.shape),np.broadcast_to(.16+.7*t,r.shape)],-1)
    nn=np.cross(P[m//3,1:]-P[m//3,:-1],P[m//3+1,:-1]-P[m//3,:-1]);flip=(nn*D[m//3,:-1]).sum()<0
    if nm=='?':return
    if SF*(1 if flip else -1)<0:P,uv=P[:,::-1],uv[:,::-1]
    c=r.shape[1];M.grid(P,uv,one(*r.shape),nm,one(*r.shape)*ss(.3,1,t),3);I_=np.arange(m*c).reshape(m,c);q_=np.stack([I_[:-1,:-1],I_[1:,:-1],I_[1:,1:],I_[:-1,1:]],-1).reshape(-1,4);HT[:]=np.maximum(HT,rmap(P.reshape(-1,3),np.r_[q_[:,[0,1,2]],q_[:,[0,2,3]]]))
# 바탕 머리에서 시안 헤어라인보다 내려온 부분을 잘라 낸다(경계는 위 판이 덮는다)
_v=Vb-HO;_p=Fpx(un(_v));_x,_y=_p.T;_f=(_v[:,2]>-.05)&(_x>120)&(_x<762)&(_y<505);_cut=lambda k,a,b:_f&np.where(_y<350,(_y>np.interp(_x,HE[:,0],HE[:,1])-34-a)&(_x>XL(350)-20-b)&(_x<XR(350)+20),(_x>XL(_y)-k)&(_x<XR(_y)+k));_k=20*ss(500,440,_y)-3;_in=_cut(_k,0,0)
_dn=_cut(_k+28*ss(430,370,_y)*(_x<440),46*ss(345,315,_x),30)&~_in;_r=np.linalg.norm(_v,axis=1);_q=_r.copy();_q[_dn]=np.minimum(_r,Hl(RS)(un(_v))+.004)[_dn];Vb[:]=HO+_v*(_q/_r)[:,None]      # 자른 자리 둘레는 두피 쪽으로 눌러 앉힌다 — 더 자르면 가르마 끝에 살이 비치고, 그냥 두면 판 위로 턱이 비친다
Ib=Ib[~_in[Ib].any(1)];HT[:]=rmap(Vb,Ib);HB=rmap(Vb[:nVb],Ib[Ib.max(1)<nVb]);SF=1
# 밑: 큰 가닥 사이로 속이 비치지 않게 까는 넓고 납작한 판
put('밑',[(dd(('T',[(430,560),(640,500),(860,520)]),('S',[(400,235),(480,300)])),250)],3,bg=.002,th=.010,fl=0.,tp=1.5,rb=.2,dz=-.022)
# 옆: 헤어라인에서 나와 45도로 휘어 내려간다. 끝은 보이지 않는 곳에 둔다 — 위 세 줄은 댄디컷 뒷가닥 밑, 아래 줄은 귀 뒤. 양쪽이 같다(반대쪽은 좌우를 뒤집는다)
m=lambda D:D*[-1,1,1];SD=[[(209,350),(300,357),(420,394),(545,452),(655,506)],[(217,398),(300,404),(410,440),(515,497),(615,560)],[(244,450),(300,464),(376,488),(455,512),(550,560)],[(262,482),(300,500),(340,514),(374,528)],[(302,545),(312,555),(322,569)]]
sheet('안',[dd(('F',[(296,303),(278,240),(300,160),(360,112)])),dd(('F',[(330,294),(318,225),(350,155),(420,112)])),dd(('F',[(366,301),(364,236),(400,178),(480,136)])),dd(('F',[(401,309),(408,246),(452,194),(540,160)])),dd(('F',[(424,311),(438,258),(490,212),(590,192)])),dd(('F',[(474,300),(500,266),(556,238),(650,240)])),dd(('F',[(545,294),(582,278),(640,276),(705,300)])),dd(('F',[(610,304),(645,306),(695,322)]),('S',[(300,345)]))]+[dd(('S',q)) for q in SD],pt=8,sm=8)
sheet('안ㄱ',[dd(('F',[(352,300),(330,240),(290,190),(230,170)])),dd(('F',[(322,304),(296,252),(250,215),(185,210)])),dd(('Q',[(430,310),(385,296),(312,312),(236,362)])),dd(('Q',[(374,328),(316,338),(242,376),(165,422)]))]+[m(dd(('S',q))) for q in SD],pt=3,sm=3)
# 윗머리 뒤: 결이 모두 가마(가르마 끝)에서 퍼져 나와 뒤 윗단 끝까지 한 가닥으로 이어진다
# 초승달 가닥: 뿌리는 모두 가마, 바깥으로 부풀었다가 가운데로 모인다. 바깥부터 놓는다
def cres(P):      # 가마 → 시안 뒷그림 점들
    d=pick('B',fx(P,1));o=np.vstack([WP,un(WP*.55+d[0]*.45),d]);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1))];from scipy.interpolate import PchipInterpolator as Pc
    q=Pc(l,o)(np.linspace(0,l[-1],41));return un(G2(np.pad(q,((12,12),(0,0)),mode='reflect',reflect_type='odd'),(3.,0))[12:-12][::4])
put('뒤ㅁ',[(cres(p),w) for p,w in(([(238,135),(150,215),(124,330),(188,462)],100),([(525,120),(665,205),(712,310),(680,466)],104),([(290,142),(228,225),(236,340),(322,492)],100),([(455,126),(578,215),(606,330),(545,492)],104),([(372,136),(408,225),(430,340),(434,520)],112))],3,nr=26,nc=9,w0=.3,tp=1.9,bg=.008,th=.013,fl=0.,rb=.35,root=.08)
put('뒤',[(cres(p),w) for p,w in(([(215,135),(118,215),(84,320),(132,418)],98),([(560,118),(700,205),(752,305),(748,412)],104),([(262,135),(188,215),(176,325),(258,424)],96),([(490,122),(625,205),(664,315),(604,428)],100),([(312,140),(272,215),(292,335),(392,460)],92),([(425,130),(520,215),(546,325),(466,460)],98))],2,nr=32,nc=11,w0=.16,tp=2.1,bg=.011,th=.016,fl=.003,rb=.35,root=.08)
# 가르마 왼쪽(사람 오른쪽): 오른쪽과 같은 짜임(가르마에서 솟아 넘어가 끝이 들린다), 길이만 짧다. 뒤에서 앞으로
def tops(nm,lanes,n=12,m=30,A=.012):      # 가르마에서 나와 옆으로 넘어가는 이어진 결 한 장. 줄은 뒤→앞, 앞 가닥이 뒤 가닥을 덮고 끝은 밑으로 묻고 그 자리는 낱 가닥('왼끝')으로 덮는다(판의 끝을 드러내면 격자가 톱니로 보인다)
    from scipy.interpolate import PchipInterpolator as Pc
    C=un(np.array([[np.interp(np.linspace(0,1,m),np.linspace(0,1,len(c)),c[:,j]) for j in range(3)] for c in lanes]).transpose(0,2,1));k=len(C);u=np.linspace(0,k-1,(k-1)*n+1);D=un(Pc(np.arange(k),C,axis=0)(u)).transpose(1,0,2);t=np.linspace(0,1,m)[:,None]
    s=u-np.floor(u);s[-1]=1;g=s**.75*ss(1,.90,s);i0=np.floor(u).astype(int).clip(0,k-2);wl=np.clip(G2(np.linalg.norm(D[:,i0*n]-D[:,(i0+1)*n],axis=-1),(1,n*.5),mode='nearest')/.16,.35,1.15)
    lo=G2(mc(HT,[((azel(D)[1]+85)*2).ravel(),(azel(D)[0]+180).ravel()],order=1,mode='nearest').reshape(D.shape[:2]),(1,1),mode='nearest');lw=G2(MX(lo,(9,21)),(6,12),mode='nearest');r=np.maximum(np.maximum(H(D)-.004,lw+.001),lo+.003);b=ss(.62,.92,t);r=r*(1-b)+(lo-.012)*b+A*g[None]*wl*ss(.0,.14,t)*ss(.95,.55,t)-.024*(1-np.sin(np.clip(t/.07,0,1)*np.pi/2))
    od=np.floor(u).astype(int)%2;su=np.where(od==1,1-s,s);P=HO+D*r[...,None];uv=np.stack([np.broadcast_to(.5+(su-.5)*.84,r.shape),np.broadcast_to(.16+.7*t,r.shape)],-1);nn=np.cross(P[m//3,1:]-P[m//3,:-1],P[m//3+1,:-1]-P[m//3,:-1])
    if (nn*D[m//3,:-1]).sum()>=0:P,uv=P[:,::-1],uv[:,::-1]
    c=P.shape[1];M.grid(P,uv,one(m,c),nm,one(m,c),2);I_=np.arange(m*c).reshape(m,c);q_=np.stack([I_[:-1,:-1],I_[1:,:-1],I_[1:,1:],I_[:-1,1:]],-1).reshape(-1,4);HT[:]=np.maximum(HT,rmap(P.reshape(-1,3),np.r_[q_[:,[0,1,2]],q_[:,[0,2,3]]]))
LT=[[(486,374),(410,275),(310,225)],[(458,446),(330,380),(205,360)],[(426,560),(310,495),(175,480)],[(428,850),(345,780),(240,735)]]
LL=[dd(('T',q),('Z',z)) for q,z in zip(LT,[[(-146,24),(-142,2)],[(-122,18),(-121,-2)],[(-104,14),(-110,-4)],[(-67,13),(-84,6)]])]
tops('왼판',LL)
put('왼끝',[(un(LL[a]*(1-q)+LL[a+1]*q),w,*k_) for a,q,w,*k_ in((0,.5,158,dict(w0=.35,rd=.004)),(1,.5,152),(2,.36,150))],1,nr=34,w0=.9,tp=1.9,bg=.011,th=.026,fl=.003,rb=.8,root=.06,rd=.022,gv=(-.4,.45),cm=6)
put('왼',[
 (dd(('Q',[(462,258),(428,216),(376,198),(318,198),(250,234),(194,286),(148,324),(98,324)])),92,dict(fl=.009,fw=.003,w0=.8)),
 (dd(('Q',[(472,286),(436,248),(374,234),(302,254),(244,304),(198,350),(146,366)])),70,dict(fl=.009,th=.022,rb=.75,w0=.8,lim=1,fw=.007))],1,root=.06,rb=.8,w0=1.05,rd=.02,gv=(-.1,),bg=.012,cm=5)
# 가르마 오른쪽: 탑뷰의 나란한 큰 가닥. 뒤에서 앞으로 놓아 앞 가닥이 덮는다
put('위',[(dd(('T',[(496,366),(600,318),(780,250)]),('S',[(585,180),(680,290),(752,400)])),165,dict(w0=.2,rd=.006)),(dd(('T',[(436,446),(590,384),(780,378)]),('S',[(440,172),(550,290),(672,384)])),172)],1,root=.06,rb=.8,w0=1.05,rd=.02,cm=6)
put('앞',[(dd(('T',[(412,580),(550,518),(720,520)]),('S',[(330,142),(436,160)])),150,dict(fl=.008,fw=.006)),(dd(('T',[(402,715),(535,664),(690,668),(860,725)]),('S',[(230,230),(338,244),(446,192)])),158,dict(fl=.009,fw=.018)),
 (dd(('F',[(326,298),(303,236),(318,172),(374,130),(458,118),(570,175),(668,264)]),('S',[(215,326),(300,340),(400,318),(458,272)])),128,dict(fl=.009,th=.025,rb=.75,w0=.5,lim=1,fw=.022))],1,nr=42,root=.06,rb=.8,w0=1.05,rd=.02,cm=7)

