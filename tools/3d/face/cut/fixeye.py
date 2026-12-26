"""눈 고치기: 잘못 오린 눈은 같은 얼굴의 멀쩡한 쪽 모양으로, 뭉개진 눈동자는 원본들의 깨끗한 눈동자 조각으로 메운다(색은 제 색).
   p_<k>.npz(cut.py) → 같은 파일의 eL·eR을 바꾼다. 눈동자는 뒤집지 않는다(빛 방향이 두 눈에서 같게)"""
import cv2,numpy as np,sys
# 눈동자 바깥 테두리 [왼,위,오,아래] (2048×1536)
def D(row,c,l,t,r,b):
    q=.4492;x=(280 if c%2==0 else 1160);return [(l-c*287.5)/q+x,(t-row*215.6)/q+440,(r-c*287.5)/q+x,(b-row*215.6)/q+440]
E={'M12L':D(0,0,84,62,219,182),'M12R':D(0,1,356,62,476,177),'M13L':D(0,2,642,58,787,190),'M13R':D(0,3,929,58,1070,190),'M18L':D(0,4,1230,40,1364,195),'M18R':D(0,5,1503,40,1639,195),
'M24L':D(1,0,126,280,189,349),'M24R':D(1,1,392,278,441,345),'M25L':D(1,2,652,228,793,400),'M25R':D(1,3,922,229,1064,402),'M26L':D(1,4,1228,231,1369,402),'M26R':D(1,5,1503,231,1646,399),
'M36L':D(2,0,75,443,216,617),'M36R':D(2,1,361,443,498,617),'M42L':D(2,2,658,450,786,609),'M42R':D(2,3,932,450,1060,610),'M44L':D(2,4,1230,447,1370,613),'M44R':D(2,5,1503,446,1641,614),
'M45L':D(3,0,77,672,217,831),'M45R':D(3,1,344,672,484,831),'F06L':D(3,2,623,670,775,844),'F06R':D(3,3,923,670,1078,844),'F12L':D(3,4,1231,672,1358,834),'F12R':D(3,5,1498,670,1641,834),
'F13L':D(4,0,75,880,222,1054),'F13R':D(4,1,344,877,495,1054),'F14L':D(4,2,650,890,793,1041),'F14R':D(4,3,924,890,1066,1043),'F15L':D(4,4,1222,876,1364,1052),'F15R':D(4,5,1501,874,1641,1050),
'F20L':D(5,0,77,1098,209,1254),'F20R':D(5,1,350,1098,494,1254),'F21R':D(5,3,929,1086,1073,1257),'F23L':D(5,4,1222,1080,1368,1262),'F23R':D(5,5,1501,1080,1652,1262),
'F24L':D(6,0,97,1335,222,1462),'F24R':D(6,1,405,1335,527,1462),'F25L':D(6,2,650,1311,793,1473),'F25R':D(6,3,924,1311,1069,1473),'F33L':D(6,4,1228,1316,1361,1470),'F33R':D(6,5,1503,1316,1639,1470),
'F34L':D(7,0,75,1520,219,1697),'F34R':D(7,1,352,1519,495,1696),'F36L':D(7,2,648,1524,801,1695),'F36R':D(7,3,915,1522,1069,1693),'F37L':D(7,4,1243,1545,1373,1680),'F37R':D(7,5,1553,1540,1680,1677),
'F39L':D(8,0,81,1742,218,1911),'F39R':D(8,1,346,1742,488,1911),'F41L':D(8,2,662,1775,790,1898),'F41R':D(8,3,929,1775,1059,1898),'F43L':D(8,4,1222,1737,1366,1914),'F43R':D(8,5,1497,1737,1638,1914),
'U07L':D(9,0,82,1975,218,2107),'U07R':D(9,1,348,1975,506,2103),'F16L':D(9,2,660,1959,803,2133),'M09L':D(9,4,1230,1965,1362,2122),'M09R':D(9,5,1503,1965,1636,2122)}
E['F26L']=[497,480,794,830];E['F26R']=[1371,480,1695,826];E['M46L']=[452,515,762,838];E['F16L']=[463,508,774,875];E['M38L']=[499,490,731,769];E['M36R'][2]-=11;E['M26R'][2]-=4
YY,XX=np.mgrid[:1536,:2048].astype(np.float32);el=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
def rho(e):return np.hypot((XX-(e[0]+e[2])/2)/((e[2]-e[0])/2),(YY-(e[1]+e[3])/2)/((e[3]-e[1])/2))
def flat(p):
    """투명한 가장자리에 색을 이어 둔다"""
    f=p.astype(np.float32);a=f[...,3:]/255;b=cv2.GaussianBlur(np.concatenate([f[...,:3]*a,a],2),(0,0),5);return np.where(a>.6,f[...,:3],b[...,:3]/np.maximum(b[...,3:],1e-3))
TOP={'F26':(.17,.17),'M46':(.12,.12),'M38':(.32,.42),'M12':(.3,.3),'M13':(.2,.2),'U07':(.36,.62),'M24':(.3,.3)}   # 반쯤 감은 눈: (이 위는 손대지 않음, 눈꺼풀로 보는 아래 끝)
def inner(p,e,m=12,rm=.93,k=''):
    """눈동자 안쪽(테두리 빼고, 눈꺼풀에 덮인 곳 빼고) 0~1"""
    r=rho(e);f=p[...,:3].astype(np.float32);L=f@np.array((.3,.59,.11),np.float32);mn=f.min(2);mx=f.max(2);A=p[...,3]>128
    dark=(((L<88)&A)*1).astype(np.uint8);dark=cv2.morphologyEx(dark,cv2.MORPH_OPEN,el(9));top=(e[1]+e[3])/2-(e[3]-e[1])*.18
    n,l,s,c=cv2.connectedComponentsWithStats(dark);seed=np.unique(l[(r>1.12)&(YY<top)&(dark>0)]);lid=np.isin(l,seed[seed>0])
    # 짙은 눈동자 윗부분까지 눈꺼풀로 번지지 않게: 눈꺼풀은 위에서부터 이어진 만큼만
    w=(~A)|((mn>198)&(mx-mn<60));n,l,_,_=cv2.connectedComponentsWithStats(w.astype(np.uint8));q=np.unique(l[w&(r>1.06)&(r<1.5)]);white=np.isin(l,q[q>0])&(r>.8);I=(r<1.06)&~white;I=cv2.morphologyEx(I.astype(np.uint8),cv2.MORPH_CLOSE,el(6));I=cv2.erode(I,el(m))>0
    tp,lm=TOP.get(k,(-9,.45));h=e[3]-e[1];lid&=(YY<e[1]+h*lm);lid|=YY<e[1]+h*tp;return I&(r<rm),lid
def samp(img,e,t):
    """e 눈동자의 그림을 t 자리로 옮겨 담는다"""
    sx=(e[2]-e[0])/(t[2]-t[0]);sy=(e[3]-e[1])/(t[3]-t[1]);return cv2.remap(img,((XX-t[0])*sx+e[0]).astype(np.float32),((YY-t[1])*sy+e[1]).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
LU=np.array((.3,.59,.11),np.float32)
def ramp(f,m):
    q=f[m];l=q@LU;sat=q.max(1)-q.min(1);k=~((l>205)|((l>170)&(sat<60)));q=q[k];l=l[k];o=np.argsort(l);q=q[o];n=len(q);T=[]
    for i in range(24):a=int(n*i/24);T.append(np.median(q[a:max(a+1,int(n*(i+1)/24))],0))
    T=np.array(T,np.float32);T=cv2.GaussianBlur(T,(1,5),1);return T
def recol(f,md,g,mt,hi=1):
    """눈동자 조각 f의 밝기 차례를 g의 색 차례로 바꾼다(흰 빛점은 그대로)"""
    S=ramp(f,md);T=ramp(g,mt);ls=S@LU;ls=np.maximum.accumulate(ls+np.arange(24)*1e-3);l=f@LU;o=np.stack([np.interp(l,ls,T[:,i]) for i in range(3)],2).astype(np.float32)
    sat=f.max(2)-f.min(2);w=np.clip((l-ls[-1]-6)/(238-ls[-1]),0,1)[...,None]
    return o*(1-w)+np.array((255,253,248),np.float32)*w if hi else o
def put(p,e,src,I,fe=2.2):
    m=cv2.GaussianBlur(I.astype(np.float32),(0,0),fe)[...,None];o=p.astype(np.float32).copy();o[...,:3]=flat(p)*(1-m)+src*m;o[...,3]=np.maximum(o[...,3],m[...,0]*255);return o.clip(0,255).astype(np.uint8)
mir=lambda p:p[:,::-1].copy()
def shift(p,dx):return cv2.warpAffine(p,np.float32([[1,0,dx],[0,1,0]]),(2048,1536))
def mirror(p,e,ex):
    """뒤집어 다른 쪽 눈 자리로. ex = 그쪽 눈동자 가운데 x"""
    cx=2047-(e[0]+e[2])/2;d=ex-cx;return shift(mir(p),d),[2047-e[2]+d,e[1],2047-e[0]+d,e[3]]
load=lambda k:dict(np.load(f'p_{k}.npz'))
# 얼굴: (모양을 가져올 쪽 | None 그대로, 눈동자 본 (얼굴+쪽) | None, 색 가져올 쪽)
FIX={'M12':('R','M12R'),'M13':('R','M13R'),'M18':('R','M18L'),'M24':('L','M24L'),'M25':(0,'M44L'),'M26':(0,'F06L'),'M36':(0,'M45L'),'M42':(0,'M09L'),'F13':('L','F13L'),'F15':('L','F15L'),'F20':(0,'F14L'),'F21':('R','F06L'),
'F23':('L','F23L'),'F24':(0,'F37L'),'F25':('L','M44L'),'F26':(0,'M44L'),'F33':(0,'F33L'),'F34':('L','F06L'),'F36':('L','F36L'),'F37':(0,'F37L'),'F39':('L','F39L'),'F43':(0,'F43L'),'U07':(0,'F41L')}
RM={'M24':(7,.78),'F43':(10,.88)}
DY={'F26':26,'M18':22,'F20':26,'U07':20,'M42':8}   # 빛점이 눈꺼풀에 잘리지 않게 본을 조금 내린다
def heart(p,e):
    """F36: 귀처럼 뭉개진 하트를 F27의 하트로. 바탕은 줄마다 눈동자 제 색"""
    f=flat(p);r=rho(e);I=(r<.88);h=I&(f[...,1]>150);h=cv2.dilate(h.astype(np.uint8),el(9))>0;o=f.copy();ys=np.nonzero(I.any(1))[0];C=[]
    for y in ys:
        m=I[y]&~h[y];C.append(np.median(f[y][m],0) if m.sum()>6 else [np.nan]*3)
    C=np.array(C,np.float32);
    for i in range(3):v=np.isnan(C[:,i]);C[v,i]=np.interp(np.nonzero(v)[0],np.nonzero(~v)[0],C[~v,i])
    C=cv2.GaussianBlur(C,(1,61),12,borderType=cv2.BORDER_REPLICATE);B=np.zeros_like(f);B[ys]=C[:,None];m=cv2.GaussianBlur((h&(r<.92)).astype(np.float32),(0,0),2)[...,None];o=o*(1-m)+B*m
    q=load('F27')['eL'].astype(np.float32);R_,G=q[...,0],q[...,1];red=((R_>150)&(R_-G>58)&(q[...,3]>200)).astype(np.uint8);red=cv2.morphologyEx(red,cv2.MORPH_OPEN,el(3));n,l,s_,c=cv2.connectedComponentsWithStats(red);j=1+np.argmax(s_[1:,4]);x,y,w,hh=s_[j,:4]
    M=cv2.morphologyEx((l==j).astype(np.uint8),cv2.MORPH_CLOSE,el(12));cs,_=cv2.findContours(M,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(M,cs,-1,1,-1);M=cv2.erode(M,el(15)).astype(np.float32);k=(e[2]-e[0])*.76/w;cx,cy=(e[0]+e[2])/2,(e[1]+e[3])/2+6;A=np.float32([[k,0,cx-k*(x+w/2)],[0,k,cy-k*(y+hh/2)]]);H=cv2.warpAffine(q[...,:3],A,(2048,1536),flags=cv2.INTER_AREA);M=cv2.GaussianBlur(cv2.warpAffine(M,A,(2048,1536)),(0,0),1.3)[...,None]
    H=H+(np.array((255,205,214))-H)*.62;o=o*(1-M)+H*M;out=p.astype(np.float32).copy();out[...,:3]=np.where((r<.95)[...,None],o,out[...,:3]);return out.clip(0,255).astype(np.uint8)
def flower(p,e,src):
    """F34: 왼눈 꽃잎 색으로 꽃잎 다섯을 고르게"""
    w,h=e[2]-e[0],e[3]-e[1];cx,cy=(e[0]+e[2])/2,(e[1]+e[3])/2+8;Z=4;c=np.zeros((400*Z,400*Z),np.uint8);R0=w*.145
    for i in range(5):
        t=np.pi*2*i/5-np.pi/2;cv2.ellipse(c,(int((200+np.cos(t)*R0*1.02)*Z),int((200+np.sin(t)*R0*1.02)*Z)),(int(R0*.86*Z),int(R0*.72*Z)),np.degrees(t),0,360,255,-1)
    cv2.circle(c,(200*Z,200*Z),int(R0*.6*Z),255,-1);m=cv2.resize(c,(400,400),interpolation=cv2.INTER_AREA).astype(np.float32)/255;M=np.zeros((1536,2048),np.float32);x,y=int(cx-200),int(cy-200);M[y:y+400,x:x+400]=m;ed=cv2.GaussianBlur(M,(0,0),5);d=np.hypot(XX-cx,YY-cy)
    o=p.astype(np.float32).copy();sh=np.clip(ed-M,0,1)[...,None]*.5;o[...,:3]=o[...,:3]*(1-sh)+np.array((70,96,58))*sh
    C=np.array((250,250,140),np.float32)*(1-np.clip(d/(R0*2.2),0,1)[...,None])+np.array((226,236,110),np.float32)*np.clip(d/(R0*2.2),0,1)[...,None];k=np.clip((R0*.42-d)/2+.5,0,1)[...,None];C=C*(1-k)+np.array((196,204,84),np.float32)*k
    o[...,:3]=o[...,:3]*(1-M[...,None])+C*M[...,None];return o.clip(0,255).astype(np.uint8)
def slit(p,box):
    """눈꼬리 속눈썹 사이에 낀 밝은 틈을 속눈썹 색으로 메운다"""
    x0,y0,x1,y1=box;f=p[...,:3].astype(np.float32);m=np.zeros(p.shape[:2],bool);m[y0:y1,x0:x1]=f[y0:y1,x0:x1]@LU>120;m=cv2.dilate(m.astype(np.uint8),el(4)).astype(np.float32);m[:,:x0-3]=0;C=np.zeros_like(f)
    C[:]=np.median(f[y0+20:y0+50,x1+8:x1+20].reshape(-1,3),0);m=cv2.GaussianBlur(m,(0,0),1.4)*np.clip((y1+6-YY)/14,0,1)*(p[...,3]>60);m=m[...,None];o=p.copy();o[...,:3]=(f*(1-m)+C*m).clip(0,255).astype(np.uint8);o[...,3]=np.maximum(p[...,3],m[...,0]*255);return o
MID=1040   # 두 눈의 가운데
def pair(p,e,k=''):
    """한쪽 눈으로 다른 쪽을 만든다: 모양은 뒤집고 눈동자 안쪽(빛점)은 그대로"""
    q=shift(mir(p),2*MID-2047);t=[2*MID-e[2],e[1],2*MID-e[0],e[3]];I,lid=inner(q,t,6,.955,k);d,ld=inner(p,e,k=k);J=I&~lid&(samp((~ld).astype(np.float32),e,t)>.5);return put(q,t,samp(flat(p),e,t),J)
SL={'F24R':(1694,560,1724,712),'F37R':(1688,575,1714,712)}
def clean(k,s,p):
    """오린 뒤 남은 자투리"""
    p=p.copy();f=p[...,:3].astype(np.int16);L=f@LU;A=p[...,3];rb=f[...,0]-f[...,2];rg=f[...,0]-f[...,1];peach=(L>120)&(rb>28)
    def cut(m):p[...,3]=np.where(cv2.dilate(m.astype(np.uint8),el(2))>0,0,A)
    B=lambda x0,y0,x1,y1:(XX>=x0)&(XX<x1)&(YY>=y0)&(YY<y1)
    q=k+s
    if q=='F37R':
        cut(B(1500,440,1680,505)&(rg>26)&(L>95));A=p[...,3];b=B(1286,614,1345,690);h=(cv2.morphologyEx((A>120).astype(np.uint8),cv2.MORPH_CLOSE,el(45))>0)&b&((A<250)|((L>150)&(rb<30)));h&=~((A>200)&(L<150));m=cv2.GaussianBlur(cv2.dilate(h.astype(np.uint8),el(4)).astype(np.float32),(0,0),2)*(~((A>200)&(L<140)));m=m[...,None];p[...,:3]=(p[...,:3]*(1-m)+np.array((243,231,224))*m).astype(np.uint8);p[...,3]=np.maximum(A,m[...,0]*255)
    if q=='F37L':
        m=B(290,430,640,535)&(A>40)&(rg>30)&(L>62);m=cv2.GaussianBlur(cv2.dilate(m.astype(np.uint8),el(3)).astype(np.float32),(0,0),1.5)[...,None];p[...,:3]=(p[...,:3]*(1-m)+np.array((80,57,55))*m).astype(np.uint8)
    if q=='F24R':cut(peach&(L>165)&(YY<512))
    if q=='F24L':cut(peach&(L>165)&(YY<560)&(XX>560))
    if k=='M40':cut((L>105)&(rb>45)&(YY<640))
    if q=='U06R':o=cv2.dilate(cv2.morphologyEx((A>60).astype(np.uint8),cv2.MORPH_OPEN,el(40)),el(4))>0;p[...,3]=np.where(o,A,0)
    return p
def fix(k):
    z=load(k)
    if k=='M38':a=clean(k,'L',z['eL']);return z,{'L':a,'R':pair(a,E['M38L'],'M38')}   # 흉터가 지나는 오른눈은 왼눈으로
    if k not in FIX:return z,{s:clean(k,s,z['e'+s]) for s in 'LR' if 'e'+s in z}
    sh,dn=FIX[k];dk,ds=dn[:3],dn[3];d=(z if dk==k else load(dk))['e'+ds];ed=E[dn];fd=flat(d);md,ld=inner(d,ed,k=dk);md&=~ld;out={}
    for s in 'LR':
        if k=='F21' and s=='L':continue
        o='LR'['LR'.index(s)^1]
        if sh and sh!=s:
            ex=(E[k+s][0]+E[k+s][2])/2 if k+s in E else 615;p,e=mirror(z['e'+sh],E[k+sh],ex);mirrored=1
        else:p,e=z['e'+s],E[k+s];mirrored=0
        if k+s in SL:p=slit(p,SL[k+s])
        if dn==k+s and not mirrored:out[s]=p;continue   # 이미 멀쩡한 제 눈
        I,lid=inner(p,e,*RM.get(k,(6,.955) if dk==k else (12,.93)),k=k)
        dy=DY.get(k,0);et=[e[0],e[1]+dy,e[2],e[3]+dy];src=samp(fd,ed,et)
        if dk!=k:
            c0=load(k)['e'+(sh or s)];ec=E[k+(sh or s)];mc,lc=inner(c0,ec,k=k);src=recol(src,I&(rho(e)<.9)&~lid,flat(c0),mc&~lc)
        have=samp((~ld).astype(np.float32),ed,et)>.5
        J=I&~lid&(YY<e[1]+(e[3]-e[1])*{'M13':.72}.get(k,9))
        out[s]=put(p,e,src,J&have if dk==k and k!='M18' else J)
    if k=='F36':
        a=heart(z['eL'],E['F36L']);out={'L':a};b,_=mirror(a,E['F36L'],(E['F36R'][0]+E['F36R'][2])/2);out['R']=b
    if k=='F34':
        for s in out:out[s]=flower(out[s],E['F34L'] if s=='L' else [E['F34R'][0],E['F34L'][1],E['F34R'][2],E['F34L'][3]],0)
    return z,{s:clean(k,s,out[s]) for s in out}
if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='try':
    T=[]
    for k in sys.argv[2:] or [*FIX,'M40','U06']:
        z,o=fix(k);r=[]
        for q in (z,{**z,**{'e'+s:o[s] for s in o}}):
            for t in 'LR':
                p=q['e'+t];a=p[...,3:]/255.;c=(np.array((238,222,203))*(1-a)+p[...,:3]*a).astype(np.uint8)[...,::-1];x=280 if t=='L' else 1160;r.append(cv2.resize(c[420:920,x:x+640],None,fx=.45,fy=.45,interpolation=cv2.INTER_AREA))
        c=np.hstack(r).copy();cv2.putText(c,k,(4,18),0,.6,(0,0,200),2,16);T.append(c)
    while len(T)%2:T.append(T[0]*0+255)
    cv2.imwrite('/tmp/t.png',np.vstack([np.hstack(T[i:i+2]) for i in range(0,len(T),2)]))
if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='show':
    T=[]
    for k in dict.fromkeys(q[:3] for q in E):
        z=np.load(f'p_{k}.npz');row=[]
        for t in 'LR':
            p=z['e'+t];a=p[...,3:]/255.;o=(np.array((238,222,203))*(1-a)+p[...,:3]*a).astype(np.uint8)[...,::-1].copy()
            if k+t in E:l,u,r,b=E[k+t];cv2.ellipse(o,(int((l+r)/2),int((u+b)/2)),(int((r-l)/2),int((b-u)/2)),0,0,360,(255,0,255),2,16)
            x=280 if t=='L' else 1160;c=o[440:920,x:x+640];cv2.putText(c,k+t,(6,470),0,.9,(0,0,200),2,16);row.append(cv2.resize(c,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
        T.append(np.hstack(row))
    while len(T)%3:T.append(T[0]*0+255)
    cv2.imwrite('/tmp/l2.png',np.vstack([np.hstack(T[i:i+3]) for i in range(0,len(T),3)]))
