"""네 면 시안(앞·옆·뒤·위) → 머리. 윤곽으로 부피를 맞추고, 골 지도로 다발을 부풀리고, 머리 영역으로 끝을 자른다."""
import os,time,sys;t0=time.time()
import numpy as np
from scipy.spatial import cKDTree as KT_
PB=float(os.environ.get('PB','1'))
SBE=float(os.environ.get('SBE','-8'))
from scipy.ndimage import gaussian_filter as G,map_coordinates as mc,distance_transform_edt as edt,median_filter,label,binary_opening,gaussian_filter1d as g1,binary_dilation
from PIL import Image,ImageDraw
from flow import *
import flow,clay,view4 as vw
AMP=float(os.environ.get('AMP','.009'));SH=float(os.environ.get('SH','0'))
MP={k:np.load(f'/tmp/mp{k}.npz') for k in 'FSBT'};HOx=hd.HO
WP=dict(F=(1.,1.),B=(1.,1.),S=(1.,1.),T=(1.,1.));V0={}   # 그림마다 세로·가로 늘림(기준선 위쪽만): 시안끼리 어긋난 높이를 맞춘다
def pr(P,k):u,v,_=vw.project(P,k);return u*2,v*2
def pj(P,k):
    u,v=pr(P,k);sv,su=WP[k]
    if k not in V0:return u,v
    u0,v0=V0[k];return u0+(u-u0)/su,np.where(v<v0,v0-(v0-v)/sv,v)
def fw(u,v,k):sv,su=WP[k];u0,v0=V0[k];return u0+(u-u0)*su,np.where(v<v0,v0-(v0-v)*sv,v)
      # 
def smp(I,u,v,o=1):return mc(I.astype('f4'),[np.clip(v,0,I.shape[0]-1),np.clip(u,0,I.shape[1]-1)],order=o)
# ---------- 1) 윤곽 → 매끈한 부피
for k in 'FBS':V0[k]=tuple(float(x[0]) for x in pr(HOx[None],k))
WP['F']=(.935,1.);WP['B']=(.92,1.);WP['S']=(1.055,1.);WT=float(os.environ.get('WT','1'))
ga,ge=np.meshgrid(np.arange(-180,180,3.),np.arange(-60,90,3.));gd=dirv(ga.ravel(),ge.ravel());gR=R(gd);r=gR+.05;tg={}
for k in 'FSBT':
    m=MP[k]['m'];a=np.asarray(Image.open(f'ref/h{k}.png').convert('RGB').resize((1728,2304)));bg=(a.min(2)>190)&(a[...,2].astype(int)>=a[...,0]-4);c=[float(x[0]) for x in pj(HOx[None],k)];th=np.arange(0,360,3.);o=[]
    for t in th:
        q=np.arange(60,1100.);x=c[0]+q*np.cos(np.radians(t));y=c[1]-q*np.sin(np.radians(t));on=smp(m,x,y,0)>.5;i=np.nonzero(on)[0];bb=smp(bg,x,y,0)>.5;o.append(q[i[-1]] if len(i) and bb[min(i[-1]+14,len(q)-1)] else np.nan)
    o=np.array(o);bad=np.isnan(o);f=median_filter(np.where(bad,np.nanmedian(o),o),5,mode='wrap');f=np.minimum(f,np.where(bad,f,o)+0*f) if False else f;f=g1(f,1.,mode='wrap')
    if k in 'FBS':      # 늘린 좌표에서 다시 각도별 거리로
        x,y=fw(c[0]+f*np.cos(np.radians(th)),c[1]-f*np.sin(np.radians(th)),k);x,y=x-c[0],c[1]-y;an=np.degrees(np.arctan2(y,x))%360;q_=np.hypot(x,y);oi=np.argsort(an);f=np.interp(th,np.r_[an[oi]-360,an[oi],an[oi]+360],np.r_[q_[oi],q_[oi],q_[oi]])
    tg[k]=(c,th,np.where(bad,np.nan,f))
from scipy.special import lpmv
def YB(a,e,Lm=9):
    x=np.sin(np.radians(e));B,lam=[],[]
    from math import factorial as F_
    for l in range(Lm+1):
        for m in range(l+1):B.append(lpmv(m,l,x)*np.sqrt((2*l+1)*F_(l-m)/F_(l+m))*np.cos(m*np.radians(a))*(-1)**m);lam.append((l*(l+1))**2)
    return np.stack(B,1),np.array(lam,float)
# 고른 방향 표본 위에서 윤곽에 닿는 점만 골라 계수(좌우 대칭 구면조화)를 푼다
fa,fe=np.meshgrid(np.arange(-180,180,2.),np.arange(-50,89,2.));fa,fe=fa.ravel(),fe.ravel();W3=float(os.environ.get('W3','6'));fd=dirv(fa,fe);fR=R(fd);pI=np.arange(0,len(fd),7);pw=np.cos(np.radians(fe[pI]))*np.where(np.abs(fa[pI])<75,1.,PB);pw*=float(os.environ.get('PRI','50'))/pw.sum();pr_=np.log(np.where(fe>-8,.400+(np.maximum(fR,.400)-.400)*ss(70,110,np.abs(fa))*ss(-10,10,fe),fR)+(.040+.045*ss(15,50,fe))*ss(-45,5,fe)*np.where(np.abs(fa)>95,.75,1)+.012);B_,lam=YB(fa,fe);co=np.linalg.lstsq(B_,np.log(fR+.06),rcond=None)[0];REG=float(os.environ.get('REG','4e-5'))
# 앞·옆 그림에 함께 보이는 같은 점 → 두 시선이 만나는 깊이
PAIR=[((552,320),(168,325)),((555,220),(182,240)),((606,300),(222,325)),((590,230),(218,230)),((690,320),(313,300)),((655,205),(316,190)),((570,402),(165,380)),((654,413),(239,400)),((728,410),(369,413)),((512,300),(142,300)),((762,325),(459,327)),((778,262),(531,264))]
from scipy.optimize import least_squares
ta_,te_,tr_=[],[],[]
for (fu,fv),(su_,sv_) in PAIR:
    def g_(x):a=pj(x[None],'F');b=pj(x[None],'S');return [a[0][0]-2*fu,a[1][0]-2*fv,b[0][0]-2*su_,b[1][0]-2*sv_]
    o_=least_squares(g_,HOx+dirv(40.,15.)*.44);p_=o_.x-HOx;l_=np.linalg.norm(p_);ta_.append(np.degrees(np.arctan2(p_[0],p_[2])));te_.append(np.degrees(np.arcsin(p_[1]/l_)));tr_.append(l_);print('점',(fu,fv),'방위 %.0f 고도 %.0f 반지름 %.3f 두피 %.3f 어긋남 %.0fpx'%(ta_[-1],te_[-1],l_,R(p_[None]/l_)[0],np.abs(o_.fun).max()/2))
ta_,te_,tr_=map(np.array,(ta_,te_,tr_));ok3=tr_>R(dirv(ta_,te_))+.0;B3=YB(ta_,te_)[0];tr_=np.maximum(tr_,R(dirv(ta_,te_))+.036+.030*ss(0,30,te_));tr_[-2:]-=.02
for k,(c,th,o) in tg.items():   # 시안 윤곽이 두피에 너무 붙은 곳은 두피+머리 두께까지 밀어낸다
    P=HOx+fd*(fR+.024*ss(-25,5,fe))[:,None];u,v=pr(P,k);x=u-c[0];y=c[1]-v;b=np.round((np.degrees(np.arctan2(y,x))%360)/3).astype(int)%120;q=np.hypot(x,y);m_=np.array([q[b==i].max() if (b==i).any() else 0 for i in range(120)]);print(k,'두피보다 안쪽',int(np.nansum(o<m_)),int(np.nanmax(np.where(o==o,m_-o,-99))/2));tg[k]=(c,th,np.where(o==o,np.maximum(o,m_),o))
for it in range(25):
    rr_=np.exp(B_@co);P=HOx+fd*rr_[:,None];rows,rhs,wt=[],[],[];e=[]
    for k,(c,th,o) in tg.items():
        u,v=pr(P,k);x=u-c[0];y=c[1]-v;an=np.degrees(np.arctan2(y,x))%360;q=np.hypot(x,y);b=np.round(an/3).astype(int)%120
        for i in range(120):
            I=np.nonzero(b==i)[0]
            if np.isnan(o[i]) or len(I)==0:continue
            jj=I[np.argsort(-q[I])[:3]];dl=np.log(o[i]/q[jj[0]]);e.append(abs(o[i]-q[jj[0]])/2);rows.append(B_[jj].mean(0));rhs.append((B_[jj]@co).mean()+np.clip(dl,-.1,.1));wt.append(WT if k=='T' else 1.)
    A_=np.array(rows);w_=np.array(wt);lowm=(fe<-20)&(np.abs(fa)>70);A2_=B_[lowm][::6];r2=np.log(fR[lowm][::6]+.02)
    M=(A_*w_[:,None]).T@A_+W3*B3.T@B3+.15*A2_.T@A2_+REG*np.diag(lam)+(B_[pI]*pw[:,None]).T@B_[pI];co=.4*co+.6*np.linalg.solve(M,(A_*w_[:,None]).T@np.array(rhs)+W3*B3.T@np.log(tr_)+.15*A2_.T@r2+(B_[pI]*pw[:,None]).T@pr_[pI])
def out(k,f=lambda u,v:(u,v)):
    c,th,o=tg[k];P=HOx+fd*np.exp(B_@co)[:,None];u,v=f(*pr(P,k));x=u-c[0];y=c[1]-v;b=np.round((np.degrees(np.arctan2(y,x))%360)/3).astype(int)%120;q=np.hypot(x,y);return np.array([q[b==i].max() if (b==i).any() else np.nan for i in range(120)])
for k in 'FSBT':
    d_=out(k)-tg[k][2];print(k,'각도별 차이',[int(x/2) if x==x else None for x in d_[::6]])
print('윤곽 오차(px)',round(float(np.mean(e)),2),round(float(np.percentile(e,90)),2))
def Hh(a,e):
    o=np.zeros(len(a))
    for i in range(0,len(a),80000):o[i:i+80000]=np.exp(YB(a[i:i+80000],np.clip(e[i:i+80000],-50,89.9))[0]@co)
    b=np.abs((np.asarray(a)+180)%360-180);e_=np.asarray(e);return o+LIFT*ss(74,44,b)*(.15+.85*ss(5,21,b))*ss(56,30,e_)*(1-.55*ss(14,-7,e_))-.009*ss(46,76,e_)      # 앞머리: 뿌리는 붙고 가운데가 앞으로 솟았다가 끝은 다시 이마 쪽으로
LIFT=float(os.environ.get('LIFT','.034'))
# ---------- 2) 면마다 결 높이
from skimage.segmentation import watershed
def region(k,lowb,upb):   # 짧게 친 밑부분: 아래 씨앗과 위 씨앗이 골(다발 끝 선)에서 만나게 한다
    m=MP[k]['m'];v=G(MP[k]['v'],2.);mk=np.zeros(m.shape,np.int32);im=Image.new('L',(1728,2304));d=ImageDraw.Draw(im)
    d.polygon([(x*2,y*2) for x,y in lowb],fill=1)
    for q in upb:d.polygon([(x*2,y*2) for x,y in q],fill=2)
    mk=np.asarray(im).astype(np.int32);w=watershed(v+.0,mk,mask=m,compactness=0);return w==1
EK,UK={}, {}
for k in 'FSBT':
    m,v,d=[MP[k][x] for x in('m','v','d')];inn=edt(m);v=v*ss(10,34,inn);g=np.zeros(m.shape,'f4');lv=[.022,.04,.065,.1,.15];wt=[.20,.22,.22,.20,.16]
    for t,w in zip(lv,wt):
        b=binary_opening(v>t,iterations=1);lb,n=label(b);sz=np.bincount(lb.ravel());b=(sz[lb]>260)&b;D=edt(~b);g+=w*(1-np.clip(D/62.,0,1))**2.3
    L=np.clip((G(d,1)-G(d,34))/.16,-1.,1.);E=-AMP*g+SH*L;EK[k]=G(E,1.5);UK[k]=np.zeros(m.shape,'f4')
for k,sd in dict(B=([(150,440),(190,520),(432,545),(680,520),(720,430),(735,470),(640,640),(432,690),(230,640),(130,480)],[[(200,470),(222,470),(235,330),(180,330)],[(290,495),(312,495),(325,330),(255,330)],[(405,510),(428,510),(470,330),(360,330)],[(540,498),(562,498),(600,330),(510,330)],[(630,470),(650,470),(690,330),(635,330)],[(120,330),(150,400),(170,330)],[(712,330),(735,400),(750,330)],[(150,320),(720,320),(600,130),(260,130)]]),S=([(545,560),(575,470),(640,500),(720,500),(600,660),(530,600)],[[(575,400),(590,408),(600,330),(520,310)],[(662,455),(680,462),(705,360),(640,340)],[(745,480),(765,480),(790,350),(740,340)],[(430,400),(470,330),(700,300),(400,150)]])).items():u=region(k,*sd);UK[k]=G(u.astype('f4'),3.);print(k,'밑부분',int(u.sum()));Image.fromarray(np.uint8(u*255)).resize((432,576)).save(f'/tmp/un{k}.png')
im=Image.new('L',(1728,2304));pl=[(347,240),(350,205),(360,181),(377,167),(395,169),(412,186),(425,214),(432,240)];ImageDraw.Draw(im).polygon([(x*2,y*2) for x,y in pl],fill=255);ImageDraw.Draw(im).polygon([((864-x)*2,y*2) for x,y in pl],fill=255);ARCH=G(np.asarray(im)/255.,3.)
# ---------- 3) 방향마다 합치기
na,ne=1440,720;AZ=np.linspace(-180,180,na,endpoint=False);EL=np.linspace(-75,89.9,ne);A2,E2=np.meshgrid(AZ,EL);D=dirv(A2.ravel(),E2.ravel());RR=R(D);H0=np.maximum(Hh(A2.ravel(),E2.ravel()),RR+.012)
# 네 그림의 같은 골·끝을 한 기준선에 모은다(위 그림이 중심). 방향마다 각 그림에서 읽을 자리를 휜다
exec(open('curves.py').read())
_a,_e=np.meshgrid(np.arange(0,150,.5),np.arange(-30,89,.5));_a,_e=_a.ravel(),_e.ravel();_d=dirv(_a,_e);_P=HOx+_d*np.maximum(Hh(_a,_e),R(_d)+.012)[:,None];_X={k:pj(_P,k) for k in 'FST'};_V={k:(_d*(vw.campos(k)-_P)).sum(1)>0 for k in 'FST'}
def _loc(k,q):j=np.where(_V[k],np.hypot(_X[k][0]-2*q[0],_X[k][1]-2*q[1]),1e9).argmin();return np.array([_a[j],_e[j]])
def _ln(c,n=60):c=np.array(c,float);t=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))];from scipy.interpolate import PchipInterpolator as _Pc;return _Pc(t,c,axis=0)(np.linspace(0,t[-1],n))
def _nr(q,c,lim=20):
    w=np.cos(np.radians(q[1]));z=np.hypot((c[:,0]-q[0])*w,c[:,1]-q[1]);i=z.argmin()
    return c[i] if z[i]<lim and (0<i<len(c)-1 or z[i]<5) else None
CT={k:[] for k in 'FST'};BG={}
for n_,g_ in GR.items():
    L_={k:_ln([_loc(k,q) for q in c]) for k,c in g_.items()};B0=[]
    for q in L_['T'][::6]:
        f_=_nr(q,L_['F']);B0.append(q if f_ is None else .6*q+.4*f_)
    B0=_ln(B0);BG[n_]=B0
    for q in B0[::5]:
        for k in 'FST':
            v_=_nr(q,L_[k])
            if v_ is not None:CT[k].append(np.r_[q,v_-q])
TD_={}
for n_,g_ in TP.items():
    l_={k:_loc(k,q) for k,q in g_.items()};w_=dict(L1=(.35,.45,.2),L2=(.35,.4,.25),L3=(.35,.35,.3),L4=(.0,.3,.7),L5=(0,0,1))[n_];q=sum(w*l_[k] for w,k in zip(w_,'TFS'));TD_[n_]=q
    for k,w in zip('TFS',w_):
        if w>0 or k=='S':CT[k]+=[np.r_[q,l_[k]-q]]*2
from scipy.interpolate import RBFInterpolator
RB={}
for k,am in (('F',105),('S',118),('T',118)):
    c=np.array(CT[k]);an=[(a_,e_,0,0) for a_ in(am,am+20) for e_ in(-20,0,20,40,60)]+[(a_,88,0,0) for a_ in(0,40,80,120)]+[(72,-24,0,0),(82,-24,0,0)];c=np.r_[c,np.array(an,float)]
    c[:,:2]+=np.random.default_rng(1).normal(0,.05,(len(c),2));gg=np.stack(np.meshgrid(np.arange(0,181,4.),np.arange(-76,93,4.),indexing='ij'),-1)
    W_=RBFInterpolator(c[:,:2]/20.,c[:,2:],kernel='linear',smoothing=.25)(gg.reshape(-1,2)/20.).reshape(gg.shape);f=ss(am+15,am-5,gg[...,0])*ss(-34,-20,gg[...,1]);W_[...,0]*=ss(0,8,gg[...,0]);RB[k]=W_*f[...,None];print('휘기',k,np.abs(c[:,2:]).max(0).round(0))
def warp(k,a,e):
    a_=(a+180)%360-180;sg_=np.where(a_<0,-1,1);a_=np.abs(a_);I=[a_/4,(e+76)/4];return sg_*(a_+mc(RB[k][...,0],I,order=1)),np.minimum(e+mc(RB[k][...,1],I,order=1),89.9)
def unwarp(k,d):   # 그림에서 읽은 방향 → 기준 방향
    a=np.degrees(np.arctan2(d[:,0],d[:,2]));e=np.degrees(np.arcsin(np.clip(d[:,1],-1,1)));x,y=a.copy(),e.copy()
    for _ in range(8):u_,v_=warp(k,x,y);x,y=x+.7*(a-u_),y+.7*(e-v_)
    return dirv(x,y)
def mix(rad,p=7.,bs=1.02,bf=1.,bt=1.,wp=True):
    DW,PW={},{}
    for k in 'FST':
        if wp:x_,y_=warp(k,A2.ravel(),E2.ravel());DW[k]=dirv(x_,y_);PW[k]=HOx+DW[k]*np.maximum(Hh(x_,y_),R(DW[k])+.012)[:,None]
        else:DW[k]=D;PW[k]=HOx+D*rad[:,None]
    DW['B']=D;PW['B']=HOx+D*rad[:,None];HM=np.array([-1,1,1])
    W={};X={}
    for k in 'FBTS':
        for s in((0,) if k!='S' else (0,1)):
            side_=(D[:,0]<0)==bool(s);sg_=np.where(DW[k][:,:1]<0,HM,1.) if k=='S' else 1.;Q=PW[k]*sg_;Dn=DW[k]*sg_;vd=vw.campos(k)-Q;vd/=np.linalg.norm(vd,axis=1)[:,None];f=np.clip((Dn*vd).sum(1),0,1)
            if k=='S':f=np.where(side_,f*(1.02+(bs-1.02)*ss(18,34,np.abs(A2.ravel()))*ss(100,75,np.abs(A2.ravel()))*ss(64,52,E2.ravel())),0)
            if k=='F':f=f*bf
            if k=='T':f=f*np.where(E2.ravel()<8,.6,1.0)*(1+(bt-1)*ss(34,52,E2.ravel())*ss(125,100,np.abs(A2.ravel())))
            W[(k,s)]=f**(p*2)+1e-9;X[(k,s)]=pj(Q,k)
    T=sum(W.values());return {q:w/T for q,w in W.items()},X
W,X=mix(H0,9.,bt=1.3);samp=lambda F,W,X:sum(W[q]*smp(F[q[0]],*X[q]) for q in W)
M_={k:G(MP[k]['m'].astype('f4'),1.5) for k in 'FSBT'};det=samp(EK,W,X);wu={q:(w if q[0] in 'SB' else 0*w) for q,w in W.items()};tu=sum(wu.values())+1e-6;und=samp(UK,wu,X)/tu*ss(.02,.3,tu);Wm,_=mix(H0,14.,1.02,float(os.environ.get('BF','1.1')));hair=samp(M_,Wm,X);arch=W[('F',0)]*smp(ARCH,*X[('F',0)])+W[('T',0)]*0
# 두피 위 머리 영역(구레나룻·귀 둘레·목덜미)
W2,X2=mix(RR+.012,wp=False);hb=samp(M_,W2,X2)
HL=np.array([[0,31],[5,32],[12,32],[24,30],[38,24],[52,14],[60,7],[90,-90],[180,-90]],float);hl=PC(HL[:,0],HL[:,1]);az=np.abs(A2.ravel());el=E2.ravel();fr=ss(66,58,az)
base_ok=np.where(az<62,el>hl(az),(hb>.5));_ed=edt(base_ok.reshape(ne,na)).ravel()*.229;low=RR+.004+.011*np.clip(_ed/3.,0,1)+.010*ss(0,5,_ed)*ss(50,60,az)*ss(100,90,az)*ss(8,-2,el)
hair=np.where((el>45)|((el>22)&(az>50)),1,hair);und=ss(.36,.64,G(und.reshape(ne,na),3.,mode=('nearest','wrap'))).ravel();ud_=edt((und.reshape(ne,na)<.5)).ravel()*.23;thk=(.014+.016*ss(0,22,ud_))*(1-ss(.05,.9,und))*ss(-40,-20,el)*ss(50,80,az)*ss(48,22,el);H0=RR+.012+(lambda x,m:m+.006*np.log1p(np.exp(np.clip((x-m)/.006,-30,30))))(H0-RR-.012,thk);H0=H0-(H0-RR-.012)*.55*(1-ss(0,20,ud_))*(1-und)*ss(60,95,az);H0=H0-.004*ss(22,2,el)*ss(58,28,az)      # 앞머리 끝은 이마 쪽으로 감긴다
sx=np.abs((D*H0[:,None])[:,0]);pt_=ss(34,48,el)*np.where(az>90,ss(38,62,el),1);H0=H0+pt_*(.007*np.exp(-((sx-.13)/.085)**2)-.030*np.exp(-(sx/.030)**1.5));det=det*(1-ss(36,50,el)*ss(62,88,az));top=H0+det*(1+1.5*ss(75,55,az)*ss(62,45,el));top=top*(1-und*ss(40,70,az))+(RR+.010+.25*det)*und*ss(40,70,az);top=np.where(arch>.0,top*(1-ss(.2,.8,arch))+(RR+.030+det*.5)*ss(.2,.8,arch),top)
np.savez('/tmp/r4.npz',det=det.reshape(ne,na),hair=hair.reshape(ne,na),hb=hb.reshape(ne,na),und=und.reshape(ne,na),arch=arch.reshape(ne,na),H0=H0.reshape(ne,na),RR=RR.reshape(ne,na),top=top.reshape(ne,na))
sg=lambda ok:G((edt(~ok.reshape(ne,na))-edt(ok.reshape(ne,na))),2.3)*np.radians(EL[1]-EL[0])*.45
okT=((hair>.5)&(el>-38)&~((az>56)&(az<96)&(el<SBE))).reshape(ne,na);lb_,_n=label(~okT);sz_=np.bincount(lb_.ravel());okT=(okT|(sz_[lb_]<2500)|((el>hl(az)-1.5)&(az>25)&(az<62)).reshape(ne,na)).ravel();_q=ss(60,76,az)*ss(9,-10,el)*ss(125,105,az);top=top*(1-_q)+np.minimum(top,RR+.020)*_q;SD=dict(top=sg(okT),base=sg(base_ok));h=top.reshape(ne,na);lo_=low.reshape(ne,na)
def rl(F,a,e):return mc(F,[(e+75)/(EL[1]-EL[0]),(a+180)/360*na],order=1,mode='grid-wrap')
def field(p,rr,dd):
    a=np.degrees(np.arctan2(dd[:,0],dd[:,2]));e=np.clip(np.degrees(np.arcsin(np.clip(dd[:,1],-1,1))),-74.9,89.8);hh=rl(h,a,e);l=rl(lo_,a,e);sT=rl(SD['top'],a,e);sB=rl(SD['base'],a,e)
    c=.013;q=np.maximum(sT+c,0);z=np.maximum((rr-hh)*.85+c,0);ft=np.minimum(np.maximum(sT+c,(rr-hh)*.85+c),0)+np.hypot(q,z)-c      # 끝단은 둥글게
    ft=np.maximum(ft,(hh-.016-.038*ss(0,.075,-sT))-rr);fb=np.maximum(np.maximum((rr-l)*.9,(l-.035)-rr),sB)
    fill=np.maximum(np.maximum(sT,sB)+.004,np.maximum(rr-hh+.03,l-.03-rr));return clay.smin(clay.smin(ft,fb,.006),fill,.004)
flow.LK.clear()
if os.path.exists('tips4.py') and os.environ.get('TIPS','1')=='1':exec(open('tips4.py').read())
OUT=os.environ.get('OUT','/tmp/perm.npz')
if os.environ.get('QUAD','1')=='1':exec(open('quad.py').read())
else:
    clay.clay(OUT,None,None,field=field,kc=.008)
    # 촘촘히 뜬 뒤 줄인다: 끝선은 매끈하게, 면 수는 적게
    import fast_simplification as fs_
    z=dict(np.load(OUT));NT=int(os.environ.get('NT','42000'));V2,F2=fs_.simplify(z['V'].astype('f4'),z['F'].astype('i4'),target_count=NT,agg=3)
    V2=V2.astype(float);_d,_i=KT_(z['V']).query(V2,k=4);_w=1/(_d+1e-5);_w/=_w.sum(1)[:,None];bl_=lambda A:(A[_i]*(_w[...,None] if A.ndim==2 else _w)).sum(1)
    N2=bl_(z['N']);N2/=np.linalg.norm(N2,axis=1)[:,None]+1e-9
    z.update(V=V2,F=F2,Q=np.c_[F2,F2[:,2]],N=N2,**{k:bl_(z[k]) for k in('T','U','AO','cv')},**{k:z[k][_i[:,0]] for k in('G','K')});np.savez(OUT,**z);print('줄인 뒤 점',len(V2),'삼각형',len(F2))

# ---------- 4) 결은 그림으로: 시안의 명암을 두상 위에서 내려다본 원판(정수리가 가운데)으로 펴서 칠한다
PM={}
for k in 'FSBT':
    a=np.asarray(Image.open(f'ref/h{k}.png').convert('RGB').resize((1728,2304),Image.LANCZOS)).astype('f4').mean(2);m=MP[k]['m'];gy=G(a,1.5);ix=edt(~((edt(m)>12)&(edt(gy<np.percentile(gy[edt(m)>30],99.7)*1.12)>7)),return_distances=False,return_indices=True);L=np.log(a+6)[tuple(ix)];Lo=G(L,95.);PM[k]=(G(L,1.0)-Lo)+.55*(Lo-Lo[m].mean())
Z=1536;q=(np.arange(Z)+.5)/Z*2-1;X_,Y_=np.meshgrid(q,q);rh=np.hypot(X_,Y_)*np.sin(np.radians(77));ok_=rh<1;ta=np.degrees(np.arctan2(X_,Y_));te=90-2*np.degrees(np.arcsin(np.clip(rh,0,1)));I=np.nonzero((te>-66).ravel())[0]
D=dirv(ta.ravel()[I],te.ravel()[I]);A2,E2=ta.ravel()[I][None],te.ravel()[I][None];rad=np.array([mc(H0.reshape(ne,na),[(E2.ravel()-EL[0])/(EL[1]-EL[0]),(A2.ravel()+180)/360*na],order=1,mode='grid-wrap')])[0];W,X=mix(rad,7.,float(os.environ.get('BS','1.4')),bt=1.4);v_=samp(PM,W,X);tx=np.zeros(Z*Z);tx[I]=v_;tx=tx.reshape(Z,Z)
if 'W0' in globals():
    # 정수리 뒤쪽은 위·뒤 시안 어느 쪽에서도 비스듬히만 보인다. 옆·뒤 그림의 결을 격자 세로선(가닥 방향)을 따라 가르마까지 끌어올려 잇는다
    from scipy.interpolate import LinearNDInterpolator as LN_
    wn={q:w for q,w in W.items() if q[0]!='T'};tn=sum(wn.values());vb=sum(w*smp(PM[q[0]],*X[q]) for q,w in wn.items())/tn;tb=np.zeros(Z*Z);tb[I]=vb;tb=tb.reshape(Z,Z)
    def dsc(d):a=np.radians(ae(d)[...,0]);e=ae(d)[...,1];k=np.sin(np.radians((90-e)/2))/np.sin(np.radians(77));return k*np.sin(a),k*np.cos(a)
    dx,dy=dsc(W0);cg,tg_=np.meshgrid(np.arange(nc),tt,indexing='ij');ct=LN_(np.c_[dx.ravel(),dy.ravel()],np.c_[cg.ravel(),tg_.ravel()])(np.c_[np.abs(X_.ravel()[I]),Y_.ravel()[I]]);ok2=np.isfinite(ct[:,0]);c_=np.where(ok2,ct[:,0],0);t_=np.where(ok2,ct[:,1],1)
    eg=ae(W0)[...,1];tS=np.array([np.interp(-float(os.environ.get('ELS','46')),-np.minimum.accumulate(eg[c]),tt) for c in range(nc)]);tS=g1(tS,2,mode='nearest');ts_=np.interp(c_,np.arange(nc),tS);w_=ss(u[4]+.5,u[4]+4.5,c_)*ok2
    acc=np.zeros(len(I));tf=np.maximum(t_,ts_+.35*(t_-ts_).clip(-.12,0)*0);rw=np.interp(np.arange(0,1.0001,.0025),tt,np.arange(nr))
    sgn=np.sign(X_.ravel()[I]);n_=7;far=np.clip((ts_-t_)/.12,0,1)
    for j in range(n_):
        t2=np.clip(tf+j*.014*far,0,1);ri_=np.interp(t2,tt,np.arange(nr));px=mc(dx,[c_,ri_],order=1)*sgn;py=mc(dy,[c_,ri_],order=1);acc+=mc(tb,[(py+1)/2*Z-.5,(px+1)/2*Z-.5],order=1)/n_
    acc=acc-.30*np.exp(-(np.abs(X_.ravel()[I])/.011)**1.3)*ss(-.34,-.08,Y_.ravel()[I]);v_=v_*(1-w_)+acc*w_;tx=np.zeros(Z*Z);tx[I]=v_;tx=tx.reshape(Z,Z)
np.save('/tmp/paint.npy',tx.astype('f4'));print('칠',np.percentile(v_,[1,20,50,80,99]).round(2))
# 음영용 법선은 매끈한 바탕에서 빌린다(가장자리만 제 법선)
z=dict(np.load(OUT));V=z['V']-HOx;rr=np.linalg.norm(V,axis=1);dd=V/rr[:,None];a_=np.degrees(np.arctan2(dd[:,0],dd[:,2]));e_=np.degrees(np.arcsin(np.clip(dd[:,1],-1,1)))
def hp(a,e):d=dirv(a,e);return d*Hh(a,e)[:,None]
t1=hp(a_+1.5,e_)-hp(a_-1.5,e_);eu=np.minimum(e_+1.5,89.5);t2=hp(a_,eu)-hp(a_,e_-1.5);n=np.cross(t1,t2);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9;n*=np.sign((n*dd).sum(1))[:,None];n=np.where((e_>84)[:,None],dd,n);k=(ss(.15,.75,(z['N']*n).sum(1))*(.85-.35*ss(75,55,np.abs(a_))*ss(62,45,e_)))[:,None];N=n*k+z['N']*(1-k);z['N0']=z['N'];z['N']=N/np.linalg.norm(N,axis=1)[:,None]
rh=np.sin(np.radians((90-e_)/2))/np.sin(np.radians(77));z['uv']=np.stack([.5+.5*rh*np.sin(np.radians(a_)),.5+.5*rh*np.cos(np.radians(a_))],1);np.savez(OUT,**z);print('전체',round(time.time()-t0,1),'초')
