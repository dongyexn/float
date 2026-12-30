"""레이어드컷 = 가르마 + 댄디컷. python3 mix.py [n1game.json] [나갈 파일] — 'layer' 하나만 바꾼다.
 바탕·뒷머리·정수리·가르마 골·가닥 틀은 가르마를 만든 bang.py 그대로 돌리고(뒷머리는 원래 댄디컷 다발), 앞·윗 가닥의 자리(LK)만 시안에서 딴 선으로 준다."""
import sys,os,json,subprocess
D0=os.path.dirname(os.path.abspath(__file__));SRC=sys.argv[1] if len(sys.argv)>1 else D0+'/../../../n1game.json';OUT=sys.argv[2] if len(sys.argv)>2 else SRC;_a=sys.argv;sys.argv=[_a[0]]
os.environ['HSRC']=SRC;sys.path[:0]=[D0+'/../layer',D0+'/../seethru']
import base,warp,numpy as np
C=np.array([0,1.10,.05]);DK=[0,1,16,17,18,19]+list(range(24,46))
def g2r(k,P):
    P=np.asarray(P,float).reshape(-1,2);x,y=P[:,0],P[:,1];S=base.S_
    if k=='top':t=base.CAM['top'];return np.stack([(x-500)/t['s']+t['u0'],(y-50-t['v1'])/t['s']+t['v0']],-1)
    return np.stack([(x-50-base.CAM['sx'])/S+78 if k=='side' else (x-500)/S+(491 if k=='front' else 490),(y-640)/S+655],-1)
def A(k,*P):
    """그림 화소 → 저장 자리의 (방위, 높이각)"""
    d=np.array(base.pk(k,g2r(k,P)) if k!='top' else base.pick(k,g2r(k,P)));q=warp.inv(base.HO+d*base.H(d)[:,None])-C;return [(float(a),float(e)) for a,e in zip(np.degrees(np.arctan2(q[:,0],q[:,2])),np.degrees(np.arcsin(q[:,1]/np.linalg.norm(q,axis=1))))]
mr=lambda L:[(-a,e) for a,e in L]      # 오른쪽(그림 왼쪽) 가닥은 왼쪽 자리로 뒤집어 적는다
F=lambda *P:A('front',*P);S=lambda *P:A('side',*P);T=lambda *P:A('top',*P);B=lambda *P:[(a%360,e) for a,e in A('back',*P)]
FR=lambda *P:mr(F(*P));TR=lambda *P:mr(T(*P));BR=lambda *P:[((-a)%360,e) for a,e in A('back',*P)]
def r(y):return [(-1,F((500,y))[0][1])]      # 가르마 위 뿌리(앞)
def q(e):return [(-1,e)] if e<=90 else [(181,180-e)]      # 가르마 위 뿌리(각도, 90을 넘으면 뒤)
bg=dict(bulge=.010,edge=.013,grow=.035,ly=.62,flare=.004,tap=.45);tp=dict(bulge=.014,edge=.010,grow=.045,nr=28,nc=11,hb=1,dep=.006,zi=.0012);bk=dict(bulge=.017,edge=.014,grow=.035,nr=30,nc=11,hb=1,dep=.007,zi=.0012,off=.003)
c1=F((518,231),(570,240),(647,294),(735,376),(776,447));c1R=FR((453,200),(400,212),(329,265),(253,353),(218,418))
Z=lambda *P:S(*[(x/1.9+20,y/1.9+60) for x,y in P])      # 옆 시안을 1.9배로 키운 그림에서 딴 화소
sp=('뻗침',q(70)+Z((750,50),(830,180),(905,330)),q(86)+Z((890,45),(985,170),(1035,320)),Z((1010,455))[0],dict(tp,q=235,flare=.095,fe=3.2,bulge=.016,edge=.006,off=.004,grow=.0,wrap=.06))      # 먼저 지어야 이웃에 눌리지 않고 뻗친다
sd=[
 ('윗둘',q(37)+Z((345,240),(380,370),(430,500),(500,600)),q(51)+Z((440,140),(530,220),(578,380),(588,560)),Z((625,682))[0],dict(tp,q=206,off=.004,hb=0,flare=.012)),
 ('윗셋',q(48)+Z((500,90),(560,230),(610,380),(680,480),(760,590),(850,660)),q(68)+Z((605,60),(720,140),(810,280),(860,450),(930,590)),Z((1010,690))[0],dict(tp,q=212,off=.004,flare=.014)),
 ('옆넷',q(57)+Z((640,60),(790,180),(930,320),(1010,460),(1090,580),(1180,660)),q(88)+Z((880,30),(1000,110),(1100,270),(1160,420),(1220,570)),Z((1310,699))[0],dict(tp,q=220,off=.004,flare=.014)),
 ('뒤셋',q(91)+Z((980,60),(1120,260),(1230,480),(1330,700)),q(102)+Z((1150,90),(1290,260),(1380,450),(1425,700)),Z((1410,895))[0],dict(bk,q=218,bulge=.014))]
# 위에 놓인 것부터. 뒤 다발이 앞 다발을 기와처럼 덮는다
L_=[sp,('뒤하나',q(107)+B((435,118),(365,182),(329,282),(329,376),(365,471),(406,518)),q(117)+B((465,130),(432,220),(418,300),(409,359),(421,447),(445,520)),B((452,542))[0],dict(bk,q=230)),
 ('뒤둘',q(98)+B((412,91),(318,141),(253,206),(212,294),(206,382),(229,465),(265,512)),q(109)+B((430,120),(355,200),(312,290),(300,353),(299,418),(304,494)),B((305,541))[0],dict(bk,q=226))]+sd+[
 ('윗하나',r(200)+c1,q(43)+F((600,190),(700,245),(772,330),(796,430)),F((777,506))[0],dict(tp,q=202,off=.004,hb=0)),
 ('귀위',r(150)+Z((480,380),(570,560),(620,700),(680,835),(760,908),(850,942)),r(80)+Z((640,350),(730,520),(840,700),(890,820)),Z((965,926))[0],dict(q=150,off=-.008,flare=.022,grow=.05,bulge=.013,edge=.010,nr=28,nc=11,dep=.013)),
 ('앞하나',r(338)+F((507,352),(530,392),(545,450),(540,522)),r(250)+F((548,310),(580,380),(585,450),(562,525)),F((526,576))[0],dict(bg,q=190,off=.006,zi=.0036)),
 ('앞둘가',r(268)+F((545,322),(578,395),(592,480),(604,540)),r(248)+F((572,300),(612,380),(632,470),(628,535)),F((613,572))[0],dict(bg,q=184,off=.003,zi=.0030,nc=8)),
 ('앞둘나',r(256)+F((566,300),(606,380),(626,470),(634,540)),r(236)+F((595,282),(645,370),(668,460),(664,528)),F((647,574))[0],dict(bg,q=178,off=.001,zi=.0020,nc=8)),
 ('앞셋',r(240)+F((588,298),(642,382),(670,470),(692,543)),r(212)+F((625,262),(702,350),(737,440),(728,528)),F((708,575))[0],dict(bg,q=170,off=-.002,zi=.0012)),
 ('앞넷',r(222)+F((620,280),(692,362),(727,450),(752,548),(782,592)),r(200)+F((650,235),(750,320))+S((262,400),(302,505)),S((318,602))[0],dict(bg,q=160,off=-.006,nc=13,tap=0.)),
 ('앞다섯',r(175)+Z((330,640),(430,830),(530,955)),r(110)+Z((600,500),(655,740),(688,880)),Z((655,1018))[0],dict(bg,q=140,off=-.010,nc=11,tap=0.)),
 ('귀앞',S((235,330),(238,480),(250,585),(262,630)),S((345,330),(335,520),(314,610),(296,646)),S((278,674))[0],dict(q=100,hb=2,off=.006,bulge=.010,edge=.008,sw=0.))]
R_=[sp,('뒤하나',q(107)+BR((559,100),(624,176),(665,271),(662,365),(629,447)),q(117)+BR((530,130),(562,200),(582,259),(597,341),(588,435),(580,480)),BR((575,501))[0],dict(bk,q=230)),
 ('뒤둘',q(98)+BR((647,118),(729,188),(782,282),(800,376),(759,476)),q(109)+BR((570,120),(645,200),(690,290),(700,365),(703,435),(702,482)),BR((705,516))[0],dict(bk,q=226))]+sd+[
 ('윗하나',r(196)+c1R,q(43)+FR((430,160),(340,185),(255,260),(200,345),(184,425)),FR((202,493))[0],dict(tp,q=202,off=.004,hb=0)),L_[-8],
 ('앞하나',r(338)+FR((493,354),(462,392),(446,455),(440,530)),r(250)+FR((455,310),(420,390),(404,480),(420,540)),FR((448,594))[0],dict(bg,q=190,off=.006,zi=.0036)),
 ('앞둘',r(262)+FR((452,315),(410,395),(388,480),(362,548)),r(236)+FR((415,295),(362,385),(336,480),(332,535)),FR((340,571))[0],dict(bg,q=180,off=.002,zi=.0024)),
 ('앞셋',r(240)+FR((412,298),(362,385),(338,480),(300,558)),r(212)+FR((370,258),(296,345),(252,450),(248,545)),FR((264,588))[0],dict(bg,q=170,off=-.002,zi=.0012)),
 ('앞넷',r(222)+FR((380,275),(300,362),(262,450),(236,555),(212,594)),r(200)+FR((350,230),(250,320))+S((262,400),(302,505)),S((318,602))[0],dict(bg,q=160,off=-.006,nc=13,tap=0.)),*L_[-2:]]
LK=[(n,sg,tuple(a),tuple(b),t,o) for sg,Q in((1,L_),(-1,R_)) for n,a,b,t,o in Q]
s=open(D0+'/../bang.py').read();i=s.index('LK=[(');j=s.index('UP=[]      #');s=s[:i]+'LK='+repr(LK)+'\n'+s[j:]
def rp(a,b):
    global s
    assert a in s,a
    s=s.replace(a,b)
# 가르마의 겉 한 장은 빼고 그 자리에 댄디컷 속머리(구렛나루·목덜미까지)와 옆 가닥을 그대로 심는다
rp("# 겉면은 가닥이 덮는 만큼 내리고",'''_d=dict(H['dandy']);_d['inn']=_d['ao'];E=ld(_d);ke=E['K'][E['I'][:,0]];sel=np.isin(ke,DK);E['Q']=np.where(E['K']<2,10,np.where(E['K']<24,90,130)).astype('u1');E['Kd']=E['K'];E['K']=np.where(E['K']<2,44,46+E['K']%2).astype('u1');G['U']=G['U']*0+[.5,.86]
_e=sph(G['P'])[1];_a=np.abs(sph(G['P'])[0]);_lo=(_e<44)[G['I']].all(1);G=cat(sub(G,~(sheet&_lo)&~wing&~back),sub(E,sel));kg=G['K'][G['I'][:,0]];sheet=kg<2;wing=kg<0;back=np.isin(kg,(46,47))
# 겉면은 가닥이 덮는 만큼 내리고''')
rp("tg=tg*(1-b2)+np.minimum(tg,smp(fill(k0),a,e)-.004)*b2;w=np.maximum(w,b2);","")
rp("*(smp(distance_transform_edt(np.concatenate([np.isnan(k0)]*3,1))[:,NA:2*NA],a,e)<1.5)","*0")
rp("G=ld(H['garma']);","DK=%r;G=ld(H['garma']);"%(list(DK),))
rp("for v in(1.,.75,.5,.4)","for v in(1.,.86,.72,.62)")
# 좌우를 따로 짓는다(시안의 앞머리·가르마 선이 좌우로 다르다)
rp('''for n,F,Bk,t,o in LK[::-1]:
    k=len(M)
    for sg in(1,-1):petal(n+('L' if sg>0 else 'R'),F,Bk,t,sg,1,**o)
    UP.append((M[k]['P'],M[k]['I']))''','''UPS={1:[],-1:[]}
for n,sg,F,Bk,t,o in LK:
    k=len(M);UP=UPS[sg];petal(n+('L' if sg>0 else 'R'),F,Bk,t,sg,1,**o);UP.append((M[k]['P']*[sg,1,1],M[k]['I']))''')
rp("zi=0.,hb=0,","zi=0.,hb=0,ly=.38,tap=0.,fe=1.5,");rp("s=(1-np.cos(np.linspace(0,np.pi,nc)))","_m=a+c_;_t=(tap*ss(.62,.95,t))[:,None]*.5;a,c_=un(a*(1-_t)+c_*_t),un(c_*(1-_t)+a*_t);s=(1-np.cos(np.linspace(0,np.pi,nc)))");rp("ue=np.where((side>.5)==(sg>0),.985,.015)","ue=np.where((side>.5)==(sg>0),.80,.20)");rp("lay=ss(.02,.38,T)","lay=ss(.02,ly,T)");rp("ss(.55,1,T)**1.5","ss(.55,1,T)**fe");rp("ub=ss(0,.40,T)","ub=ss(0,ly+.02,T)");rp("HX=HB if hb else HM","HX=(HM,HB,HE)[hb]")
rp("def curve(P,n):",'''_de=dict(H['dandy']);_de['inn']=_de['ao'];_de=ld(_de);HE=blur(fill(rmap(_de['P'],_de['I'][_de['K'][_de['I'][:,0]]<2])),1.)
def curve(P,n):''')
rp("G['U']=G['U']*0+[.5,.86]",'''G['U']=G['U']*0+[.5,.86]
# 댄디컷 뒷가닥은 아랫단이 되도록 끝을 내리고, 목덜미 밑선은 시안의 톱니로
_a,_e,_r=sph(E['P']);_k=E['Kd'];_v=E['U'][:,1].copy();_st=(_k>=24)*(9+5*ss(150,80,np.abs(_a)))*ss(.30,1.,_v)**1.3;_e2=_e-_st
_bs=_k<2;_bt=np.array([_e[_bs&(np.abs(np.abs(_a)-q)<5)].min() if (_bs&(np.abs(np.abs(_a)-q)<5)).any() else -60 for q in range(0,181,3)]);_b0=np.interp(np.abs(_a),range(0,181,3),_bt);_tg=np.interp(np.abs(_a),NX,NY);_w=ss(104,120,np.abs(_a))*_bs*ss(-28,-52,_e);_e2=_e2+(_tg-12-_b0)*_w;_v=E['U'][:,1].copy();E['U'][:,1]=np.where(_v>.78,.78+(_v-.78)*np.where(_k<2,.15,.45),_v)
E['P']=C+dirv(_a,_e2)*(np.where(_k>=24,_r-smp(HM,_a,_e)+smp(HM,_a,_e2),_r-smp(HE,_a,_e)+smp(HE,_a,_e2)+.010*_w))[:,None]''')
_n=A('back',(490,800),(462,842),(424,808),(384,838),(338,800),(300,812),(262,775));_n=sorted((abs(a),e) for a,e in _n);_n=[(a,-59+(e+59)*1.5) for a,e in _n]
rp("DK=[0,","NX,NY=%r;DK=[0,"%(([104]+[x[0] for x in _n],[_n[0][1]+6]+[x[1] for x in _n]),))
rp("pr-.006-(E_.get('gap',.018)-.006)*ss(1,8,dn)","pr-.006-.010*ss(.06,.17,np.abs(G['P'][:,0]))-.006*ss(1,8,dn)");rp("else np.maximum(.3,rt)[:,None]","else np.maximum(.7,rt)[:,None]");rp("in_=(dn>4.5)","in_=(dn>2.2)")
rp("np.minimum(r,pr-.006-.006*ss(1,8,dn))","np.minimum(r,pr-.012-.010*ss(1,6,dn))")
rp("gw=grow*ss(0,.10,t)*ss(1,.55,t)","gw=grow*ss(0,.10,t)*ss(1,.70,t)")
rp("print('구레나룻 점'","0 and print('구레나룻 점'")
rp("for m in X:m['U']=np.stack([(X0","for m in ():m['U']=np.stack([(X0")
s=s.replace("D0=os.path.dirname(os.path.abspath(__file__))","D0=%r"%os.path.abspath(D0+'/..'));t='/tmp/_mix.py';open(t,'w').write(s)
B=json.load(open(D0+'/base.json'));B['hairs']+=[h for h in json.load(open(SRC))['hairs'] if h['id']=='dandy'];json.dump(B,open('/tmp/_mb.json','w'));r_=subprocess.run([sys.executable,t,'/tmp/_mb.json','/tmp/_mix.json'],capture_output=True,text=True);print(r_.stdout[-300:],r_.stderr[-900:])
if r_.returncode:sys.exit(1)
h=next(x for x in json.load(open('/tmp/_mix.json'))['hairs'] if x['id']=='garma');J=json.load(open(SRC))
# ---- 부피를 시안 겉선에 맞춘다: 방향마다 부드러운 배율 하나(가닥·결은 그대로, vol.py와 같은 생각)
def fit(h,n=5):
    import base64,importlib.util as iu;sp=iu.spec_from_file_location('lay_outline',D0+'/../layer/outline.py');o=iu.module_from_spec(sp);sp.loader.exec_module(o);from base import HO,R,ss,un,G2,g1,dirv,A_,E_,mc,azel
    u=lambda s,t:np.frombuffer(base64.b64decode(s),t);b=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
    P=warp.fwd(u(h['p'],'<i2').reshape(-1,3)/16384);I=u(h['i'],'<u2').reshape(-1,3).astype(int);N=u(h['n'],'i1').reshape(-1,3)/127.;Q=np.c_[I,I[:,2]];P0=P.copy()
    def vn(P):
        m=np.zeros_like(P);f=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);[np.add.at(m,I[:,k],f) for k in range(3)];return un(m)
    from scipy.ndimage import distance_transform_edt as edt,maximum_filter
    wt=np.array([(i,j,6-i-j) for i in range(7) for j in range(7-i)])/6.
    def d_out(P,sg=2.5):      # 방향마다 가장 바깥 겉면
        q=np.einsum('sk,tkc->tsc',wt,P[I]).reshape(-1,3)-HO;l=np.linalg.norm(q,axis=1);a,e=azel(q/l[:,None]);m=np.full((90,180),-1.);np.maximum.at(m,(np.clip(np.round((e+90)/2).astype(int),0,89),np.round((a+180)/2).astype(int)%180),l);bad=m<0;ix=edt(np.concatenate([bad]*3,1),return_distances=False,return_indices=True);m=np.concatenate([m]*3,1)[tuple(ix)][:,180:360];return G2(maximum_filter(m,3,mode=('nearest','wrap')),(sg,sg),mode=('nearest','wrap'))
    smp=lambda m,a,e:mc(np.concatenate([m,m[:,:1]],1),[np.clip((e+90)/2,0,89),(a+180)/2],order=1,mode='nearest')
    for _ in range(2):      # 정수리: 가르마 가닥과 댄디컷 뒷가닥이 만나는 자리의 턱을 부피째 고른다
        v=P-HO;l=np.linalg.norm(v,axis=1);d=v/l[:,None];a,e=azel(d);x=d[:,0];P=P+d*((smp(d_out(P,4.5),a,e)-smp(d_out(P,1.),a,e))*ss(50,64,e)*ss(.02,.09,np.abs(x)+.25*(d[:,2]<.06)))[:,None]
    for it in range(n+1):
        md={k:o.polar(o.mm(P,Q,k),o.cen[k]) for k in o.VK};md={k:o.from_(v,23) if k!='side' else v for k,v in md.items()};print(it,{k:(round(float(np.nanmean(np.abs(md[k]-o.tg[k])[o.RG[k]])),1),round(float(np.nanmax(np.abs(md[k]-o.tg[k])[o.RG[k]])),1)) for k in o.VK})
        if it==n:break
        q={}
        for k in o.VK:
            r_=np.where(o.RG[k],o.tg[k]/md[k],np.nan);i=np.isfinite(r_);q[k]=np.clip(g1(np.interp(o.TH,o.TH[i],r_[i]),3 if k!='side' else 6),.85,1.15)
        q['side']=np.where(o.TH>90,np.maximum(q['side'],1-.02*0),q['side']);TH=o.TH;d=dirv(A_,E_);el=E_;x,y,z=d[...,0],d[...,1],d[...,2];fb=(q['front']+q['back'])/2;fb=(fb+fb[::-1])/2;h_=np.sqrt(x*x+z*z)+1e-9;wx=(x/h_)**2
        f=wx*np.interp(el,TH,fb)+(1-wx)*np.where(z>0,np.interp(180-el,TH,q['side']),np.interp(el,TH,q['side']));f=G2(f,(8,10),mode=('nearest','wrap'));top=ss(48,66,el);fx=np.interp(np.degrees(np.arctan2(y,x)),TH,fb);fz=np.interp(np.degrees(np.arctan2(y,-z)),TH,q['side']);f=f*(1-top)+top*(1+(fx-1)*.8+(fz-1)*.4)
        v=P-HO;l=np.linalg.norm(v,axis=1);dd=v/l[:,None];a,e=azel(dd);k_=mc(f,[(e+85)*2,a+180],order=1,mode='nearest');hh=l-R(dd);k_=1+(k_-1)*ss(-38,-12,e);rs=R(dd);lo=smp(d_out(P),a,e);g=np.clip((lo*(1+(k_-1)*.8)-rs)/np.maximum(lo-rs,.02),.55,1.6);P=HO+dd*(rs+np.maximum(hh,0)*g+np.minimum(hh,0))[:,None]      # 살갗에서 뜬 높이를 비율로: 층 순서가 그대로다
    N=un(N+(vn(P)-vn(P0)));h['p']=b(np.round(warp.inv(P)*16384).astype('<i2'))
    kk=u(h['k'],'u1');v=P-HO;e=np.degrees(np.arcsin(v[:,1]/np.linalg.norm(v,axis=1)));w=np.where(kk==44,.42,np.where((kk==46)|(kk==47),.75,0))*ss(5,-25,e);N[:,1]+=w*np.maximum(.10-N[:,1],0);N=un(N)      # 목덜미는 아래를 봐서 검게 죽는다: 빛 받는 방향만 세운다
    h['n']=b(np.round(N*127).astype('i1'))
if not os.environ.get('NOFIT'):fit(h)
dn=next(x for x in J['hairs'] if x['id']=='dandy');h.update({k:dn[k] for k in('tex','fy','kc','ts','ro','col')});h.update(ec=1,id='layer',name='레이어드컷',bang=1)
json.dump(h,open(os.environ.get('HOUT','/tmp/w/layer_h.json'),'w'))
if OUT!='/dev/null':J['hairs']=[x for x in J['hairs'] if x['id']!='layer']+[h];json.dump(J,open(OUT,'w'),separators=(',',':'),ensure_ascii=False)
