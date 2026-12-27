"""눈 리터칭(2026-12-26 사용자: 누끼·생성 흠이 많다, 한쪽만 잘 그리고 좌우 반전): 한쪽 눈을 흰자·눈동자·잉크(속눈썹·선) 세 겹으로 나눠 다시 세우고 뒤집어 쌍을 만든다.
   흰자 = 볼록 껍질로 구멍을 메우고 잔선·얼룩을 지움 / 잉크 = 둘레의 붉은 실선을 제 색으로 / 눈동자 = 제 그림 그대로"""
from fixeye import *
import refine as RF                                          # 2차 다듬기(2026-12-27)
E.update({'M01L':[430,478,744,840],'M02L':[437,540,716,768],'M04L':[508,560,698,740],'M19L':[480,520,744,780],'M23L':[460,500,750,764],'M28L':[474,490,750,797],'M30L':[572,560,702,718],'M34L':[467,465,766,848],'M39L':[488,540,730,775],'M40L':[533,545,720,711],'M43L':[478,520,735,773],'M47L':[576,547,743,775],'M48L':[450,520,750,802],'F07L':[442,505,755,803],'F18L':[450,560,733,828],'F22L':[434,520,756,818],'F42L':[470,550,738,815],'U17L':[480,560,722,733]})
E['F12L']=D(3,4,1223,668,1366,836);E['F26L']=[468,480,787,826];E['U07L']=[436,517,772,815];E['F20L'][1]=525
E.update({'F17L':[446,505,776,848],'F19L':[446,513,768,762],'F31L':[442,505,764,760],'F35L':[452,502,772,758],'F40L':[448,560,770,812],'U14L':[422,502,776,800]});E['F43L']=[450,484,772,862];E['M43L'][1]=572
RMAX={'M12':1.0,'F14':1.0,'F36':1.02,'F25':1.0}
SIDEOF={'F21':'R'}
# 눈꺼풀이 눈동자를 덮는 눈: 눈동자 왼끝·가운데·오른끝에서 속눈썹 아랫선의 높이. 없는 눈은 눈동자가 다 보인다
LID={'M02':(632,630,632),'M04':(638,642,668),'M19':(592,602,632),'M23':(632,606,603),'M28':(557,560,605),'M30':(626,637,648),'M39':(645,634,643),'M40':(581,583,603),'M43':(584,606,646),'M48':(578,585,615),'F07':(597,556,570),'F18':(635,650,690),'F22':(590,562,585),'F42':(610,628,668),'M01':(565,497,560),'M45':(572,520,565),'M46':(576,528,580),'M09':(553,548,627),'M12':(658,655,655),'M13':(650,604,617),'M18':(543,548,630),'M24':(606,602,608),'M38':(573,590,624),'M42':(524,512,593),'F26':(605,560,600),'F14':(580,550,555),'F20':(607,557,623),'F24':(590,596,627),'F33':(598,537,574),'F37':(581,598,640),'F41':(676,673,676),'U07':(677,640,638),'U17':(647,643,625)}
g1=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
def nblur(c,w,s):
    """가중 번짐. 가까이에 본이 없으면 더 넓게, 그래도 없으면 평균색"""
    w=w.astype(np.float32);o=np.zeros_like(c);left=np.ones(w.shape,np.float32);q=cv2.resize(c*w[...,None],(512,384),interpolation=cv2.INTER_AREA);v=cv2.resize(w,(512,384),interpolation=cv2.INTER_AREA)
    for S in(s,s*4):
        G=g1(v,S/4);C=g1(q,S/4)/np.maximum(G,1e-5)[...,None];a=np.clip(cv2.resize(G,(2048,1536))/.02,0,1)*left;o+=cv2.resize(C,(2048,1536))*a[...,None];left-=a
    m=c[w>.5];m=m.mean(0) if len(m) else np.zeros(3);return (o+m*left[...,None]).astype(np.float32)
def comp(m):return cv2.connectedComponentsWithStats(m.astype(np.uint8),connectivity=8)
def smooth(m,s):
    """덩어리의 테두리를 매끈하게(반은 부드러운 0~1)"""
    a=g1(m,s);return np.clip((a-.5)*s*1.9+.5,0,1)
def side(k,s,z=None):
    z,o=fix(k) if z is None else z;p=o.get(s,z['e'+s]);return p,E[k+s]
def layers(p,e,k=''):
    f=flat(p);A=p[...,3].astype(np.float32)/255;L=f@LU;mx=f.max(2);mn=f.min(2);sat=mx-mn;rb=f[...,0]-f[...,2];r=rho(e);cx,cy=(e[0]+e[2])/2,(e[1]+e[3])/2
    if k=='F26':o=cv2.morphologyEx((A>.5).astype(np.uint8),cv2.MORPH_OPEN,el(3));A=np.where(cv2.dilate(o,el(3))>0,A,0)   # 긁힌 자국 같은 부스러기
    solid=A>.5
    # --- 눈동자 자리: 가운데에서 이어진, 흰자가 아닌 곳
    white=(~solid)|((mn>188)&(sat<66))|((L>150)&(r>.92)&(YY<cy));n,l,_,_=comp(white);q=np.unique(l[white&(r>1.08)&(r<1.6)]);W=np.isin(l,q[q>0])
    I=(r<RMAX.get(k,1.07))&~W;I=cv2.morphologyEx(I.astype(np.uint8),cv2.MORPH_OPEN,el(9))>0;n,l,st,_=comp(I)
    if n>1:I=l==1+np.argmax(st[1:,4])
    I|=(r<.8)&solid;I=cv2.erode(I.astype(np.uint8),el(1))>0
    # --- 눈꺼풀이 눈동자를 덮는 줄: 눈동자 바로 옆 칸에서 속눈썹의 아래 끝을 재어 잇는다
    if k in LID:t=np.clip((XX-e[0])/(e[2]-e[0]),-.1,1.1);ya,yb,yc=LID[k];lid=(ya*(1-t)*(1-2*t)+yb*4*t*(1-t)+yc*t*(2*t-1)).astype(np.float32)
    else:lid=np.full_like(XX,-1.)
    iris=I&(YY>lid)
    if k=='M12':iris&=~((r>.8)&(rb>22)&(L>90)&(L<155)&(YY<cy)&(XX<cx))
    # --- 잉크
    if k=='M12':sh=solid&~iris&(L>94)&(L<150)&(rb>24)&(YY<cy);A=np.where(sh,0,A)
    C=cv2.morphologyEx((solid&(L<92)&~iris).astype(np.uint8),cv2.MORPH_OPEN,el(1))>0;n,l,st,ce=comp(C);keep=np.zeros(n,bool);big=0
    for q in range(1,n):
        if st[q,4]>120:keep[q]=True
    C=keep[l];near=cv2.distanceTransform((~C).astype(np.uint8),cv2.DIST_L2,5)
    mr=float(np.median(rb[C])) if C.any() else 20;red=(rb>max(40,mr+26))&(L>84)                                   # 붉은·주황 실선
    low=YY>cy+(e[3]-e[1])*.12;ai=A*np.where(low,np.clip((182-L)/60,0,1),np.clip((146-L)/44,0,1)*np.where(red,np.clip((3.2-near)/2,0,1),1))*(~iris)
    cov=solid&(r<1.05)&(YY<=lid)&(YY>lid-60)&((L<150)|(r<.97));ai=np.where(cov,1,ai);gap=solid&(L>96)&(r>.985)&(r<1.2)&(YY<e[1]+26)&(YY>e[1]-26) if k=='F25' else np.zeros_like(solid);ai=np.where(gap,0,ai)
    base=nblur(f,C&(rb<max(34,mr+12))&(L<92),26);w=np.clip((L-84)/14,0,1);w=np.maximum(w,np.clip((rb-max(30,mr+16))/14,0,1))[...,None];w=np.where((cov&(L>110))[...,None],1,w);ci=f*(1-w)+base*w
    # 속눈썹 안에 갇힌 밝은 얼룩은 메운다
    hole=(~(ai>.5))&~iris&(near<60);n,l,st,_=comp(~((ai>.5)|iris));f0=np.zeros(p.shape[:2],bool)
    for q in range(1,n):
        if st[q,4]<2600 and st[q,0]>2:
            x,y,w0,h0=st[q,:4];x-=5;y-=5;b=(l[y:y+h0+10,x:x+w0+10]==q);rim=(cv2.dilate(b.astype(np.uint8),el(4))>0)&~b
            if (ai[y:y+h0+10,x:x+w0+10][rim]>.5).mean()>(.55 if k=='F43' else .8):f0|=l==q
    f0=cv2.dilate(f0.astype(np.uint8),el(3))>0;f0&=~iris;ai=np.where(f0,1,ai);ci=np.where(f0[...,None],base,ci)
    # 작은 부스러기
    n,l,st,ce=comp(ai>.35)
    for q in range(1,n):
        if st[q,4]<(900 if k=='F43' and ce[q][1]>cy else 170):ai[cv2.dilate((l==q).astype(np.uint8),el(5))>0]=0
    # --- 쌍꺼풀 줄: 속눈썹과 떨어진 위쪽의 가는 줄은 잉크색 하나로
    n,l,st,_=comp(C);cr=np.zeros_like(A)
    if n>1:
        q0=1+np.argmax([st[q,4]*(st[q,1]<cy) for q in range(1,n)]);nb=cv2.dilate(iris.astype(np.uint8),el(26))>0;main=(l==q0)|(cv2.dilate(iris.astype(np.uint8),el(8))>0)
        for q in range(1,n):
            if st[q,4]>1200 and (nb&(l==q)).any():main|=l==q
        dm=cv2.distanceTransform((~main).astype(np.uint8),cv2.DIST_L2,5);yt=np.where(main.any(0),main.argmax(0),1536);above=YY<yt[None,:]+6
        c=(A>.3)&(dm>3)&(L<178)&(YY<cy-60)&above;n,l,st,ce=comp(c)
        for q in range(1,n):
            m=l==q
            if st[q,4]>170 and st[q,2]>60 and st[q,2]>st[q,3]*1.3 and np.percentile(dm[m],70)>9 and np.median(L[m])<165:cr=np.maximum(cr,A*(cv2.dilate(m.astype(np.uint8),el(2))>0)*np.clip((205-L)/40,0,1)*np.clip((dm-3)/3,0,1))
        ai=np.where((cr>.02)&(dm>3),0,ai);ai=np.where(above&(dm>9)&(L>92)&(cr<.02),0,ai)
    ext=None
    if k in('F18','U17'):
        b=solid&~iris&(L>104)&(rb<66)&((YY<yt[None,:]+30)&(XX>330)&(YY<640) if k=='F18' else (YY>cy+110)&(L<196));b=cv2.morphologyEx(b.astype(np.uint8),cv2.MORPH_OPEN,el(5));n,l,st,_=comp(b);b=(l==1+np.argmax(st[1:,4]));b=cv2.morphologyEx(b.astype(np.uint8),cv2.MORPH_CLOSE,el(9))>0;bs=smooth(cv2.dilate(b.astype(np.uint8),el(3)),9);ec=nblur(f,b&(rb<60),9);ext=np.concatenate([ec,bs[...,None]*255*(1 if k=='F18' else .85)],2);ai=np.where(b,0,ai);cr=np.where(b,0,cr);solid=solid&~b
    # --- 흰자: 볼록 껍질
    if k=='M12':A=p[...,3].astype(np.float32)/255
    S=solid&~iris&((L>135)|gap|(sh if k=='M12' else False))&(rb<62)&(sat<74)&(ai<.4)&(YY>e[1]-90)&(np.abs(XX-cx)<470);S=cv2.morphologyEx(S.astype(np.uint8),cv2.MORPH_OPEN,el(4));n,l,st,ce=comp(S);U=np.zeros_like(S)
    for q in range(1,n):
        if st[q,4]>700 and ce[q][1]>e[1]-40:U[l==q]=1
    U=((U>0)|(iris&(r<1.02))).astype(np.uint8);pts=cv2.findNonZero(U);h=cv2.convexHull(pts);H=np.zeros_like(U);cv2.fillConvexPoly(H,h,1);hs=smooth(H,5)
    good=(U>0)&~iris&(rb<34)&(cv2.erode(S,el(3))>0);base2=nblur(f,good,22);g=np.where(good[...,None],f,base2);x0,x1=max(0,int(h[:,0,0].min())-40),int(h[:,0,0].max())+40;y0,y1=int(h[:,0,1].min())-40,int(h[:,0,1].max())+40
    sub=g[y0:y1,x0:x1].clip(0,255).astype(np.uint8)
    for _ in range(3):sub=cv2.medianBlur(sub,35)
    sc=g.copy();sc[y0:y1,x0:x1]=cv2.GaussianBlur(sub,(0,0),2.5).astype(np.float32);l2=sc@LU;d=sc-l2[...,None];k2=np.minimum(1,17/np.maximum(sc.max(2)-sc.min(2),1))[...,None];sc=l2[...,None]+d*k2+np.array((1.5,0,-2),np.float32)
    # 속눈썹 윗선의 이 빠진 자국을 메운다
    n,l,st,ce=comp(ai>.5)
    if n>1:
        q=1+np.argmax(st[1:,4]);b=l==q;c=cv2.morphologyEx((b|(iris&(YY<cy))).astype(np.uint8),cv2.MORPH_CLOSE,el(15))>0;add=c&~b&~iris&(H==0)&(YY<cy)&(YY<yt[None]+3)&(cv2.erode((cr>.05).astype(np.uint8),el(1))==0);ai=np.maximum(ai,smooth(add|b,2)*(cv2.dilate(add.astype(np.uint8),el(4))>0));ci=np.where((add|(A<.6))[...,None],base,ci)
    # 흰자 안에 떠 있는 작은 자국은 지운다
    n,l,st,ce=comp(ai>.3);inn=cv2.erode(H,el(10))>0
    for q in range(1,n):
        m=l==q
        if st[q,4]<5000 and (inn&m).sum()>.8*st[q,4] and not (cv2.dilate(m[max(0,st[q,1]-6):st[q,1]+st[q,3]+6,max(0,st[q,0]-6):st[q,0]+st[q,2]+6].astype(np.uint8),el(4))[...]>0)[iris[max(0,st[q,1]-6):st[q,1]+st[q,3]+6,max(0,st[q,0]-6):st[q,0]+st[q,2]+6]].any():ai[m]=0
    if k=='F22':ai=np.maximum(ai,cv2.morphologyEx(ai.astype(np.float32),cv2.MORPH_CLOSE,el(11))*(H==0));ci=np.where(((L>110)|~solid)[...,None],base,ci)
    if k=='U17':low_=np.where((ai>.5).any(0),1536-np.argmax((ai>.5)[::-1],0),1536);hs=hs*(YY<low_[None]-2)
    return dict(cov=cov,ext=ext,k=k,iris=iris,f=f,ai=ai,ci=ci,cr=cr,cc=base,hs=hs,sc=sc,e=e,lid=lid)
def tidy(ai):
    """속눈썹 테두리의 이 빠진 자국·돌기를 고른다. 가는 끝과 가는 선은 그대로"""
    b=(ai>.5).astype(np.uint8);k=cv2.dilate(cv2.morphologyEx(b,cv2.MORPH_OPEN,el(7)),el(5))>0;c=cv2.morphologyEx(b,cv2.MORPH_CLOSE,el(5));s1=smooth(cv2.morphologyEx(c,cv2.MORPH_OPEN,el(4))|(b&(~k)),3.4);w=g1(k,2.5);return ai*(1-w)+s1*w
def build(D):
    """겹을 쌓아 한 장으로. 돌려주는 것: 완성 그림, 눈동자 조각(색 바꾸기용)"""
    im=D['iris'];ia=smooth(im,1.6);under=(cv2.dilate(im.astype(np.uint8),el(7))>0)&(D['ai']>.6)&(D['f']@LU<120)&((D['f'][...,0]-D['f'][...,2]<46)|D['cov']);ib=np.maximum(ia,smooth(im|under,1.2)*(under|im));O=np.zeros((1536,2048,4),np.float32)
    def lay(c,a):
        nonlocal O
        a=np.clip(a,0,1)[...,None];B=O[...,3:];o=a+B*(1-a);O[...,:3]=np.where(o>1e-4,(c*a+O[...,:3]*B*(1-a))/np.maximum(o,1e-4),c);O[...,3:]=o
    if D['ext'] is not None:lay(D['ext'][...,:3],D['ext'][...,3]/255.)
    lay(D['sc'],D['hs']);lay(D['f'],ib);ai=tidy(D['ai']);ai=np.maximum(np.clip((g1(ai,1.1)-.5)*1.7+.5,0,1),g1(ai,.7)*.95);lay(D['ci'],ai);lay(D['cc'],np.clip(g1(D['cr'],.9)*1.05,0,1)*.88)
    P=O.copy();P[...,3]*=255;q=np.concatenate([D['f'],(ia*(1-ai))[...,None]*255],2);return P.clip(0,255).astype(np.uint8),q.clip(0,255).astype(np.uint8)
def one(k):
    b={'F27':'F36'}.get(k,k);s=SIDEOF.get(k,'L');y0,y1,x0,x1=RF.Y0,RF.Y1,RF.X0,RF.X1
    if k=='U01':D=RF.u01(fix(k)[0]);e=D['e']
    else:p,e=side(b,s);D=layers(p,e,b)
    D['s']=s;D={a:(v[y0:y1,x0:x1] if isinstance(v,np.ndarray) and v.ndim>1 and k!='U01' else v) for a,v in D.items()};o=[];opt=RF.OPT.get(k,{});V=RF.refine(D,k,opt);V+=RF.other(D,k,opt) if k not in RF.PATK else ()
    for v in V:w=np.zeros((1536,2048,4),np.uint8);w[y0:y1,x0:x1]=v;o.append(w)
    return s,e,D,*o
LIST='M01 M02 M04 M09 M12 M13 M19 M23 M24 M25 M26 M28 M30 M34 M36 M38 M39 M40 M42 M43 M44 M45 M46 M47 M48 F06 F07 F12 F13 F14 F16 F20 F21 F22 F24 F25 F26 F33 F34 F36 F37 F39 F41 F42 F43 U07 U17 F15 F23 M18 F18'.split()
SHUT='M46 F16 F21 F28 F29 U08 U11 U23'.split();TEARS='F17 F19 F31 F35 F40 U14'.split();FLIP='F27 U06 U10 U20 U02 U12 U18 U19 U22 U03'.split()
def radii(m,e):
    """눈동자 가운데에서 본 테두리까지의 거리(각도 720칸). 눈꺼풀에 가린 쪽은 타원으로"""
    cx,cy=(e[0]+e[2])/2,(e[1]+e[3])/2;a,b=(e[2]-e[0])/2,(e[3]-e[1])/2;T=np.arange(720)*np.pi/360;R=np.arange(0,1.25,.004);x=cx+np.outer(np.cos(T),R*a);y=cy+np.outer(np.sin(T),R*b);v=cv2.remap(m.astype(np.float32),x.astype(np.float32),y.astype(np.float32),cv2.INTER_LINEAR)>.5
    r=np.array([R[np.nonzero(q)[0].max()] if q.any() else 1. for q in v]);up=np.sin(T)<.35;r=np.where(up&(r<.93),np.nan,r);k=~np.isnan(r);r=np.interp(np.arange(720),np.r_[np.nonzero(k)[0]-720,np.nonzero(k)[0],np.nonzero(k)[0]+720],np.tile(r[k],3));w=np.r_[r[-20:],r,r[:20]];return cv2.GaussianBlur(w[None].astype(np.float32),(0,0),4)[0][20:-20]
def twin(p,q,e,k):
    """다듬은 한쪽 → 다른 쪽. 모양은 뒤집고, 눈동자는 윤곽에 맞춰 옮겨 빛점 방향을 그대로 둔다. (그림, 눈동자 조각)"""
    return plant(mirx_(p),mirx_(q),[2*MID-e[2],e[1],2*MID-e[0],e[3]],q,e,k)
def plant(P,mq,t,q,e,k):
    """눈동자 조각 q(타원 e)를 그림 P의 눈동자 자리(조각 mq, 타원 t)에 윤곽을 맞춰 심는다"""
    a=q[...,3].astype(np.float32)/255;b=mq[...,3].astype(np.float32)/255;f=flat(q)
    # 눈꺼풀에 가린 윗부분은 가장 가까운 눈동자 색을 위로 이어 둔다
    if k in LID:
        ok=a>.97;ok=cv2.erode(ok.astype(np.uint8),el(3))>0;top=np.where(ok.any(0),ok.argmax(0),-1);xs=np.nonzero(top>=0)[0];tx=np.interp(np.arange(2048),xs,top[xs]);tx=cv2.GaussianBlur(tx[None].astype(np.float32),(0,0),6)[0]+3;ys=np.maximum(YY,tx[None]);hh=cv2.dilate(((f@LU>150)&(a>.9)).astype(np.uint8),el(6))>0;fh=np.where(hh[...,None],nblur(f,ok&~hh,10),f);wd=e[2]-e[0];xc=np.clip(XX,e[0]+.24*wd,e[2]-.24*wd);yc=np.interp(xc[0],np.arange(2048),tx).astype(np.float32);g=cv2.remap(fh,xc.astype(np.float32),np.broadcast_to(yc[None]+4,XX.shape).astype(np.float32).copy(),cv2.INTER_LINEAR);g=np.where((YY>tx[None])[...,None],f,g);u=cv2.GaussianBlur(g,(0,0),9);wu=np.clip((tx[None]-YY)/10,0,1)[...,None];g=g*(1-wu)+u*wu
    else:g=f.astype(np.float32)
    rd,rt=radii(a>.5,e),radii(b>.5,t);X=(XX-(t[0]+t[2])/2)/((t[2]-t[0])/2);Y=(YY-(t[1]+t[3])/2)/((t[3]-t[1])/2);an=(np.degrees(np.arctan2(Y,X))*2)%720;sc=np.interp(an,np.arange(721),np.r_[rd,rd[:1]])/np.interp(an,np.arange(721),np.r_[rt,rt[:1]]);w=np.clip(np.hypot(X,Y),0,1)**1.5;sc=1+(sc-1)*w
    hi=(f@LU>212)&(a>.9);J=b>.5
    for dy in range(0,64,6):    # 빛점이 눈꺼풀에 잘리면 조금 내린다
        d=dy*np.clip(1-np.hypot(X,Y),0,1)**.6 if dy else 0;mx=((X*sc)*(e[2]-e[0])/2+(e[0]+e[2])/2).astype(np.float32);my=((Y*sc)*(e[3]-e[1])/2+(e[1]+e[3])/2-d).astype(np.float32);H=cv2.remap(hi.astype(np.float32),mx,my,cv2.INTER_LINEAR);cut=(H>.5)&~J&(np.hypot(X,Y)<1);upc=cut&(Y<0)
        if upc.sum()<60:break
    s=cv2.remap(g.astype(np.float32),mx,my,cv2.INTER_CUBIC).clip(0,255);J&=(np.hypot(X,Y)<.84)|(Y>-.1) if k=='M01' else True;m=g1(cv2.erode(J.astype(np.uint8),el(2)),1.6)[...,None]
    O=P.astype(np.float32);O[...,:3]=flat(P)*(1-m)+s*m;Q=mq.astype(np.float32);Q[...,:3]=flat(mq)*(1-m)+s*m;return O.clip(0,255).astype(np.uint8),Q.clip(0,255).astype(np.uint8)
def mirx_(p):return shift(mir(p),2*MID-2047)
def shut(p,close=12):
    """감은 눈: 붉은 실선·밝은 얼룩을 제 색으로"""
    f=flat(p);A=p[...,3].astype(np.float32)/255;L=f@LU;rb=f[...,0]-f[...,2];C=(A>.9)&(L<92)&(rb<36);base=nblur(f,C,20);w=np.maximum(np.clip((L-84)/14,0,1),np.clip((rb-30)/12,0,1))[...,None];c=f*(1-w)+base*w;m=A>.5;h=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,el(8))>0
    n,l,st,ce=comp(m);big=1+np.argmax(st[1:,4]);a=smooth(cv2.morphologyEx((l==big).astype(np.uint8),cv2.MORPH_CLOSE,el(close))>0,2.2)
    for q in range(1,n):
        if q!=big and st[q,4]>150:a=np.maximum(a,g1(l==q,.9)*.88)
    return np.concatenate([np.where((A<.5)[...,None],base,c),a[...,None]*255],2).clip(0,255).astype(np.uint8)
def tear(p,e):
    """우는 눈: 흰자의 주황 기만 뺀다(눈물은 그대로)"""
    f=flat(p);L=f@LU;rb=f[...,0]-f[...,2];r=rho(e);w=np.clip((rb-14)/10,0,1)*np.clip((L-120)/30,0,1)*np.clip((r-.98)/.05,0,1)*(YY<e[3]+30);n=L[...,None]+np.array((5,0,-7),np.float32);n=np.minimum(255,n*1.03);o=p.astype(np.float32);o[...,:3]=np.where((w>0)[...,None],f*(1-w[...,None])+n*w[...,None],f);C=(p[...,3]>230)&(L<92)&(rb<36);base=nblur(f,C,20);w=(np.clip((rb-34)/14,0,1)*np.clip((150-L)/30,0,1)*(r>1.06)*(YY<(e[1]+e[3])/2+90))[...,None];o[...,:3]=o[...,:3]*(1-w)+base*w;return o.clip(0,255).astype(np.uint8)
def eyes(k):
    """얼굴 k의 눈 조각들: {eL,eR(완성), iL,iR(눈동자만), 그리고 윙크 얼굴은 o·c 쌍}"""
    z,o=fix(k);z={**z,**{'e'+s:v for s,v in o.items()}};out={}
    def pairof():
        s,e,D,p,q,*w=one(k);a,b=(mirx_(w[0]),mirx_(w[1])) if w else (mirx_(p),shift(q,2*MID-(e[0]+e[2])));t='LR'['LR'.index(s)^1];return {'e'+s:p,'i'+s:q,'e'+t:a,'i'+t:b}
    if k in LIST:out[k]=pairof()
    if k in SHUT:
        s={'M46':'R','F16':'R','F21':'L'}.get(k,'L');c=shut(z['e'+s]);m={'e'+s:c,'e'+'LR'['LR'.index(s)^1]:mirx_(c)}
        if k in LIST:out[k+'o']=out[k];out[k+'c']=m;t='LR'['LR'.index(s)^1];out[k]={'e'+t:out[k+'o']['e'+t],'i'+t:out[k+'o']['i'+t],'e'+s:c}
        else:out[k]=m
    if k in TEARS:
        out[k]=pairof()
    if k=='F27':p=one(k)[3];out[k]={'eL':p,'eR':mirx_(p)}
    elif k in FLIP:out[k]={'eL':z['eL'],'eR':mirx_(z['eL'])}
    if k=='U01':out[k]=pairof()
    if k in('U06','U09'):
        for s in 'L' if k=='U06' else 'LR':b,i=RF.disc(z['e'+s],k);out.setdefault(k,{});out[k].update({'e'+s:b,'i'+s:i});
        if k=='U06':out[k].update(eR=mirx_(b),iR=mirx_(i))
    if k not in out:out[k]={t:z[t] for t in('eL','eR') if t in z}      # U04·U24: 두 눈이 일부러 다르다
    return out
if __name__=='__main__':
    from seg import KEEP
    T=[]
    for k in sys.argv[2:] or KEEP:
        for n,d in eyes(k).items():
            if not d:continue
            o=np.full((1536,2048,3),(238,212,186),np.float32)
            for t in('eL','eR'):
                if t in d:a=d[t][...,3:]/255.;o=o*(1-a)+d[t][...,:3]*a
            c=cv2.resize(np.hstack([o[400:920,220:880],o[400:920,1200:1860]])[...,::-1].astype(np.uint8),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);cv2.putText(c,n,(6,20),0,.6,(0,0,200),2,16);T.append(c)
    while len(T)%3:T.append(T[0]*0+255)
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(T[i:i+3]) for i in range(0,len(T),3)]))
