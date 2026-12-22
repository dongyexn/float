"""네 면 시안(앞·옆·뒤·위) → 머리. 윤곽으로 부피를 맞추고, 골 지도로 다발을 부풀리고, 머리 영역으로 끝을 자른다."""
import os,time,sys;t0=time.time()
import numpy as np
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
WP['F']=(.975,1.);WP['B']=(.975,1.);WP['S']=(1.115,1.)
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
fa,fe=np.meshgrid(np.arange(-180,180,2.),np.arange(-50,89,2.));fa,fe=fa.ravel(),fe.ravel();fd=dirv(fa,fe);fR=R(fd);pI=np.arange(0,len(fd),7);pw=np.cos(np.radians(fe[pI]))*np.where(np.abs(fa[pI])<75,1.,.35);pw*=float(os.environ.get('PRI','26'))/pw.sum();pr_=np.log(np.where(fe>-8,.400,fR)+.085*ss(-45,5,fe)*np.where(np.abs(fa)>95,.75,1)+.012);B_,lam=YB(fa,fe);co=np.linalg.lstsq(B_,np.log(fR+.06),rcond=None)[0];REG=float(os.environ.get('REG','4e-5'))
for it in range(25):
    rr_=np.exp(B_@co);P=HOx+fd*rr_[:,None];rows,rhs,wt=[],[],[];e=[]
    for k,(c,th,o) in tg.items():
        if k=='T':continue
        u,v=pr(P,k);x=u-c[0];y=c[1]-v;an=np.degrees(np.arctan2(y,x))%360;q=np.hypot(x,y);b=np.round(an/3).astype(int)%120
        for i in range(120):
            I=np.nonzero(b==i)[0]
            if np.isnan(o[i]) or len(I)==0:continue
            jj=I[np.argsort(-q[I])[:3]];dl=np.log(o[i]/q[jj[0]]);e.append(abs(o[i]-q[jj[0]])/2);rows.append(B_[jj].mean(0));rhs.append((B_[jj]@co).mean()+np.clip(dl,-.1,.1));wt.append(.5 if k=='T' else 1.)
    A_=np.array(rows);w_=np.array(wt);lowm=(fe<-20)&(np.abs(fa)>70);A2_=B_[lowm][::6];r2=np.log(fR[lowm][::6]+.02)
    M=(A_*w_[:,None]).T@A_+.15*A2_.T@A2_+REG*np.diag(lam)+(B_[pI]*pw[:,None]).T@B_[pI];co=.4*co+.6*np.linalg.solve(M,(A_*w_[:,None]).T@np.array(rhs)+.15*A2_.T@r2+(B_[pI]*pw[:,None]).T@pr_[pI])
def out(k,f=lambda u,v:(u,v)):
    c,th,o=tg[k];P=HOx+fd*np.exp(B_@co)[:,None];u,v=f(*pr(P,k));x=u-c[0];y=c[1]-v;b=np.round((np.degrees(np.arctan2(y,x))%360)/3).astype(int)%120;q=np.hypot(x,y);return np.array([q[b==i].max() if (b==i).any() else np.nan for i in range(120)])
for k in 'FSB':
    d_=out(k)-tg[k][2];print(k,'각도별 차이',[int(x/2) if x==x else None for x in d_[::6]])
# 위 그림: 이마 V를 기준으로 위쪽을 늘려 부피의 뒤쪽 윤곽·옆 폭에 맞춘다
hv=lambda a,e:(HOx+dirv(np.array([a]),np.array([e]))*np.exp(YB(np.array([a]),np.array([e]))[0]@co)[:,None])
PT_=HOx+fd*np.exp(B_@co)[:,None];u,v=pr(PT_,'T');c,th,o=tg['T'];top_=c[1]-np.nanmax(np.where(np.abs(th-90)<20,o*np.sin(np.radians(th)),np.nan));wd=np.nanmedian(np.r_[o[(th<25)|(th>350)],o[(th>155)&(th<190)]]);
# F 그림의 이마 V(화소)와 같은 방향을 T에서 찾는다
Uf,Vf=pj(PT_,'F');jv=np.argmin((Uf-864)**2+(Vf-236*2)**2);vT=v[jv];V0['T']=(864.,562*2.);sh_=vT-562*2
bw=np.percentile(np.abs(u-864),99.7);WP['T']=((562*2-(v.min()-sh_))/(562*2-top_),float(np.clip(bw/wd,.95,1.1)));print('위 그림: V 어긋남',sh_/2,'세로',round(WP['T'][0],3),'가로',round(WP['T'][1],3))
_pj=pj
def pj(P,k):
    if k!='T':return _pj(P,k)
    u,v=pr(P,k);sv,su=WP['T'];v=v-sh_;return 864+(u-864)/su,np.where(v<1124,1124-(1124-v)/sv,v)
print('윤곽 오차(px)',round(float(np.mean(e)),2),round(float(np.percentile(e,90)),2))
def Hh(a,e):
    o=np.zeros(len(a))
    for i in range(0,len(a),80000):o[i:i+80000]=np.exp(YB(a[i:i+80000],np.clip(e[i:i+80000],-50,89.9))[0]@co)
    return o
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
def mix(rad,p=7.):
    P=HOx+D*rad[:,None];Pm=P*[-1,1,1];W={};X={}
    for k in 'FBTS':
        for s in((0,) if k!='S' else (0,1)):
            Q=Pm if s else P;Dn=D*[-1,1,1] if s else D;vd=vw.campos(k)-Q;vd/=np.linalg.norm(vd,axis=1)[:,None];f=np.clip((Dn*vd).sum(1),0,1)
            if k=='S':f=np.where(Q[:,0]>.0,f*1.02,0)
            if k=='T':f=f*np.where(E2.ravel()<8,.6,1.0)
            W[(k,s)]=f**(p*2)+1e-9;X[(k,s)]=pj(Q,k)
    T=sum(W.values());return {q:w/T for q,w in W.items()},X
W,X=mix(H0);samp=lambda F,W,X:sum(W[q]*smp(F[q[0]],*X[q]) for q in W)
M_={k:G(MP[k]['m'].astype('f4'),1.5) for k in 'FSBT'};det=samp(EK,W,X);wu={q:(w if q[0] in 'SB' else 0*w) for q,w in W.items()};tu=sum(wu.values())+1e-6;und=samp(UK,wu,X)/tu*ss(.02,.3,tu);hair=samp(M_,W,X);arch=W[('F',0)]*smp(ARCH,*X[('F',0)])+W[('T',0)]*0
# 두피 위 머리 영역(구레나룻·귀 둘레·목덜미)
W2,X2=mix(RR+.012);hb=samp(M_,W2,X2)
HL=np.array([[0,31],[5,32],[12,32],[24,30],[38,24],[52,14],[60,7],[90,-90],[180,-90]],float);hl=PC(HL[:,0],HL[:,1]);az=np.abs(A2.ravel());el=E2.ravel();fr=ss(66,58,az)
base_ok=np.where(az<62,el>hl(az),(hb>.5));low=RR+.006+.009*np.clip(edt(base_ok.reshape(ne,na)).ravel()*.229/3.,0,1)
hair=np.where((el>45)|((el>22)&(az>50)),1,hair);und=ss(.36,.64,G(und.reshape(ne,na),3.,mode=('nearest','wrap'))).ravel();ud_=edt((und.reshape(ne,na)<.5)).ravel()*.23;thk=(.016+.030*ss(0,22,ud_))*(1-ss(.05,.9,und))*ss(-40,-20,el)*ss(50,80,az);H0=RR+.012+(lambda x,m:m+.012*np.log1p(np.exp(np.clip((x-m)/.012,-30,30))))(H0-RR-.012,thk);H0=H0-(H0-RR-.012)*.55*(1-ss(0,20,ud_))*(1-und)*ss(60,95,az);H0=H0-.024*ss(32,2,el)*ss(58,28,az)      # 앞머리 끝은 이마 쪽으로 감긴다
sx=np.abs((D*H0[:,None])[:,0]);pt_=ss(34,48,el)*np.where(az>90,ss(38,62,el),1);H0=H0+pt_*(.012*np.exp(-((sx-.13)/.085)**2)-.030*np.exp(-(sx/.030)**1.5));top=H0+det;top=top*(1-und*ss(40,70,az))+(RR+.010+.25*det)*und*ss(40,70,az);top=np.where(arch>.0,top*(1-ss(.2,.8,arch))+(RR+.030+det*.5)*ss(.2,.8,arch),top)
np.savez('/tmp/r4.npz',det=det.reshape(ne,na),hair=hair.reshape(ne,na),hb=hb.reshape(ne,na),und=und.reshape(ne,na),arch=arch.reshape(ne,na),H0=H0.reshape(ne,na),RR=RR.reshape(ne,na),top=top.reshape(ne,na))
sg=lambda ok:G((edt(~ok.reshape(ne,na))-edt(ok.reshape(ne,na))),1.2)*np.radians(EL[1]-EL[0])*.45
okT=((hair>.5)&(el>-38)).reshape(ne,na);lb_,_n=label(~okT);sz_=np.bincount(lb_.ravel());okT=(okT|(sz_[lb_]<2500)).ravel();SD=dict(top=sg(okT),base=sg(base_ok));h=top.reshape(ne,na);lo_=low.reshape(ne,na)
def rl(F,a,e):return mc(F,[(e+75)/(EL[1]-EL[0]),(a+180)/360*na],order=1,mode='grid-wrap')
def field(p,rr,dd):
    a=np.degrees(np.arctan2(dd[:,0],dd[:,2]));e=np.clip(np.degrees(np.arcsin(np.clip(dd[:,1],-1,1))),-74.9,89.8);hh=rl(h,a,e);l=rl(lo_,a,e);sT=rl(SD['top'],a,e);sB=rl(SD['base'],a,e)
    c=.022;q=np.maximum(sT+c,0);z=np.maximum((rr-hh)*.85+c,0);ft=np.minimum(np.maximum(sT+c,(rr-hh)*.85+c),0)+np.hypot(q,z)-c      # 끝단은 둥글게
    ft=np.maximum(ft,np.minimum(hh-.058,l+.02)-rr) if False else np.maximum(ft,(hh-.055)-rr);fb=np.maximum(np.maximum((rr-l)*.9,(l-.035)-rr),sB)
    fill=np.maximum(np.maximum(sT,sB)+.004,np.maximum(rr-hh+.03,l-.03-rr));return clay.smin(clay.smin(ft,fb,.006),fill,.004)
flow.LK.clear()
if os.path.exists('tips4.py') and os.environ.get('TIPS','1')=='1':exec(open('tips4.py').read())
OUT=os.environ.get('OUT','/tmp/perm.npz');clay.clay(OUT,None,None,field=field)
# ---------- 4) 결은 그림으로: 시안의 명암을 두상 위에서 내려다본 원판(정수리가 가운데)으로 펴서 칠한다
PM={}
for k in 'FSBT':
    a=np.asarray(Image.open(f'ref/h{k}.png').convert('RGB').resize((1728,2304),Image.LANCZOS)).astype('f4').mean(2);m=MP[k]['m'];ix=edt(~(edt(m)>12),return_distances=False,return_indices=True);L=np.log(a+6)[tuple(ix)];Lo=G(L,95.);PM[k]=(G(L,1.0)-Lo)+.55*(Lo-Lo[m].mean())
Z=1536;q=(np.arange(Z)+.5)/Z*2-1;X_,Y_=np.meshgrid(q,q);rh=np.hypot(X_,Y_)*np.sin(np.radians(77));ok_=rh<1;ta=np.degrees(np.arctan2(X_,Y_));te=90-2*np.degrees(np.arcsin(np.clip(rh,0,1)));I=np.nonzero((te>-66).ravel())[0]
D=dirv(ta.ravel()[I],te.ravel()[I]);A2,E2=ta.ravel()[I][None],te.ravel()[I][None];rad=np.array([mc(H0.reshape(ne,na),[(E2.ravel()-EL[0])/(EL[1]-EL[0]),(A2.ravel()+180)/360*na],order=1,mode='grid-wrap')])[0];W,X=mix(rad,9.);v_=samp(PM,W,X);tx=np.zeros(Z*Z);tx[I]=v_;tx=tx.reshape(Z,Z);np.save('/tmp/paint.npy',tx.astype('f4'));print('칠',np.percentile(v_,[1,20,50,80,99]).round(2))
# 음영용 법선은 매끈한 바탕에서 빌린다(가장자리만 제 법선)
z=dict(np.load(OUT));V=z['V']-HOx;rr=np.linalg.norm(V,axis=1);dd=V/rr[:,None];a_=np.degrees(np.arctan2(dd[:,0],dd[:,2]));e_=np.degrees(np.arcsin(np.clip(dd[:,1],-1,1)))
def hp(a,e):d=dirv(a,e);return d*Hh(a,e)[:,None]
t1=hp(a_+1.5,e_)-hp(a_-1.5,e_);eu=np.minimum(e_+1.5,89.5);t2=hp(a_,eu)-hp(a_,e_-1.5);n=np.cross(t1,t2);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9;n*=np.sign((n*dd).sum(1))[:,None];n=np.where((e_>84)[:,None],dd,n);k=ss(.15,.75,(z['N']*n).sum(1))[:,None]*.85;N=n*k+z['N']*(1-k);z['N0']=z['N'];z['N']=N/np.linalg.norm(N,axis=1)[:,None]
rh=np.sin(np.radians((90-e_)/2))/np.sin(np.radians(77));z['uv']=np.stack([.5+.5*rh*np.sin(np.radians(a_)),.5+.5*rh*np.cos(np.radians(a_))],1);np.savez(OUT,**z);print('전체',round(time.time()-t0,1),'초')
