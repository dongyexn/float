"""홍조: 원본에서 자리·크기·기울기·색·빗금을 재어, 가운데에서 바깥으로 천천히 옅어지는 면으로 다시 앉힌다(테두리·눈에 가려 파인 자국 없음). 늘 좌우 대칭(가운데 x=1040)"""
from fixeye import *
WIDE='U19'                                  # 얼굴을 가로지르는 볼은 하나만 쓴다
TOWIDE='M13 F26 F27 F31 F35 F37 U10'.split();DROP='U03 U18'.split();LINES='F39 F41 U23 F28'.split();SIDE={'F07':'R','M46':'R','U11':'R','F39':'R','F41':'R','F28':'R','U23':'R','U01':'R'}
TONE=np.array((250,158,138),np.float32)
def g(r):return np.where(r<1.62,.5+.5*np.cos(np.pi*np.clip(r/1.62,0,1)),0)
def mirx(p):return shift(mir(p),2*MID-2047)
def strokes(p):
    """빗금만: 둘레보다 짙은 가는 줄"""
    f=flat(p);G=f[...,1].astype(np.uint8);b=cv2.medianBlur(G,61).astype(np.float32);w=np.clip((b-G-9)/16,0,1)*(cv2.erode((p[...,3]>60).astype(np.uint8),el(7))>0);m=(w>.5).astype(np.uint8);n,l,s,c=cv2.connectedComponentsWithStats(m);ok=[i for i in range(1,n) if np.hypot(s[i,2],s[i,3])>34];k=cv2.dilate(np.isin(l,ok).astype(np.uint8),el(2)).astype(np.float32);return w*k
def stroke(L,cx,cy,ln,ang,w,Z=2):
    """빗금 하나: 양 끝이 가늘고 살짝 휜 선"""
    t=np.linspace(-.5,.5,60);c,s=np.cos(ang),np.sin(ang);bx=np.cos(np.pi*t)*ln*.05;X=cx+t*ln*c-bx*s;Y=cy+t*ln*s+bx*c;h=w*np.clip(np.cos(np.pi*(t+.06)),0,1)**.7/2
    P=np.r_[np.stack([X-s*h,Y+c*h],1),np.stack([X+s*h,Y-c*h],1)[::-1]];cv2.fillPoly(L,[np.round(P*Z*16).astype(np.int32)],255,cv2.LINE_AA,4)
def layer(a,col):
    o=np.zeros((1536,2048,4),np.float32);o[...,:3]=col;o[...,3]=a*255;return o
def over(b,t):
    A,B=t[...,3:]/255,b[...,3:]/255;O=A+B*(1-A);c=(t[...,:3]*A+b[...,:3]*B*(1-A))/np.maximum(O,1e-4);return np.concatenate([np.where(O>1e-3,c,b[...,:3]),O*255],2)
def soft(k,z):
    if k in DROP or k in TOWIDE:return {}
    line=lambda p,fade,col:layer(cv2.GaussianBlur(strokes(p),(0,0),.8)*fade*.62,col)
    if 'kW' in z:
        p=z['kW'];a=p[...,3].astype(np.float32)/255;m=a>.3
        if k!=WIDE:
            m&=np.abs(XX-MID)<290;m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,el(12))>0;e=ellm(m,a);r=rhoe(e);r=np.minimum(r,r);al=np.percentile(a[m],70);return {'kW':layer(al*g(r),tone(p,m)).clip(0,255).astype(np.uint8)}
        m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,el(14))>0;xs=np.nonzero(m.sum(0)>40)[0];x0,x1=xs.min(),xs.max();X=np.arange(x0+60,x1-60);cy=np.array([np.average(np.nonzero(m[:,x])[0]) for x in X]);q=np.polyfit(np.abs(X-MID),cy,2);T=np.median([m[:,x].sum() for x in X])/2;H=(x1-x0)/2
        yc=np.polyval(q,np.abs(XX-MID));r=np.hypot(np.maximum(np.abs(XX-MID)-(H-T),0),YY-yc)/T;al=np.percentile(a[m],70);b=layer(al*.92*g(r),tone(p,m));Z=2;L=np.zeros((1536*Z,2048*Z),np.uint8)
        for x in np.linspace(-H*.88,H*.88,13):stroke(L,MID+x,np.polyval(q,abs(x)),T*.95,np.radians(-52),12.5,Z)   # 빗금: 볼을 따라 고르게 13줄(2026-12-26 사용자가 시안 셋에서 고름)
        w=cv2.GaussianBlur(cv2.resize(L,(2048,1536),interpolation=cv2.INTER_AREA).astype(np.float32)/255,(0,0),1)*.6*np.clip(1.25-np.abs(XX-MID)/H*.35,0,1);return {'kW':over(b,layer(w,(232,100,92))).clip(0,255).astype(np.uint8)}
    if 'kL' not in z and 'kR' not in z:return {}
    best=None
    for s in ([SIDE[k]] if k in SIDE else 'LR'):
        if 'k'+s not in z:continue
        p=z['k'+s];a=p[...,3].astype(np.float32)/255;m=(a>max(.12,.45*np.percentile(a[a>.05],90)))&(YY>770);m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,el(14));n,l,st,c=cv2.connectedComponentsWithStats(m)
        if n<2:continue
        m=l==1+np.argmax(st[1:,4]);v=np.median(p[...,0][m])+m.sum()/4000
        if best is None or v>best[0]:best=(v,s,p,a,m)
    _,s,p,a,m=best;e=ellm(m,a);r=rhoe(e);al=float(np.clip(np.percentile(a[m],60),.34,.8));o=layer(al*g(r),tone(p,m))
    if k in LINES:o=over(o,line(p,g(r*.92),(228,98,90)))
    o=o.clip(0,255).astype(np.uint8);q=mirx(o);return {'k'+s:o,'k'+'LR'['LR'.index(s)^1]:q}
def tone(p,m):
    w=m&(strokes(p)<.05);c=np.median(p[...,:3][w],0).astype(np.float32);return c*.55+TONE*.45
def ellm(m,a):
    y,x=np.nonzero(m);cx,cy=x.mean(),y.mean();C=np.cov(np.stack([x,y]));v,V=np.linalg.eigh(C);A,B=2*np.sqrt(v[1]),2*np.sqrt(v[0]);t=np.arctan2(V[1,1],V[0,1]);return cx,cy,max(A,62),max(B,A*.55,46),t
def rhoe(e):
    cx,cy,A,B,t=e;c,s=np.cos(t),np.sin(t);X,Y=XX-cx,YY-cy;return np.hypot((X*c+Y*s)/A,(-X*s+Y*c)/B)
if __name__=='__main__':
    T=[]
    from seg import KEEP
    for k in KEEP:
        z=load(k)
        if not any(t in z for t in('kL','kR','kW')):continue
        n=soft(k,z);r=[]
        for q in(z,n):
            o=np.full((1536,2048,3),(238,222,203),np.float32)
            for t in('kL','kR','kW'):
                if t in q:a=q[t][...,3:]/255.;o=o*(1-a)+q[t][...,:3]*a
            r.append(cv2.resize(o[640:1120,240:1840,::-1],None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA))
        c=np.hstack(r).astype(np.uint8).copy();cv2.putText(c,k,(4,18),0,.6,(80,80,80),2,16);T.append(c)
    while len(T)%2:T.append(T[0]*0+255)
    cv2.imwrite('/tmp/bl.png',np.vstack([np.hstack(T[i:i+2]) for i in range(0,len(T),2)]))
