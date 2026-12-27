"""부위를 평균 자리·크기로 맞춘다(2026-12-26 사용자: 눈 F06이 너무 넓적하다, 다른 얼굴도 평균 위치에). 그림은 그대로 두고 놓는 네모 [x,y,w,h]만 고친다"""
import base64,cv2,numpy as np
CX=520                                                          # 얼굴 가운데(1024 자리)
EYE=dict(cx=288,w=216,y=335,ylow=343);BROW=dict(cx=300,y=172,w=262);MOUTH=dict(y=553);BLUSH=dict(cx=262,y=484)
ODD='U04 U09 U24 M46 F16 F21'.split();WET=['U12']
def dec(e):return cv2.imdecode(np.frombuffer(base64.b64decode(e[4]),np.uint8),-1)
def ball(p,s):
    """안구(흰자+눈동자) 네모. 속눈썹은 빼고 잰다"""
    e=p['e'+s];im=dec(e).astype(np.float32);a=im[...,3]/255;L=im[...,:3]@np.array((.11,.59,.3),np.float32);m=(a>.6)&(L>150);has='i'+s in p
    if has:
        z=p['i'+s];ia=dec(z)[...,3]>128;dy,dx=int(z[1]-e[1]),int(z[0]-e[0]);b=np.zeros_like(m);h,w=ia.shape;y0,x0=max(0,dy),max(0,dx);c=ia[y0-dy:y0-dy+b.shape[0]-y0,x0-dx:x0-dx+b.shape[1]-x0];b[y0:y0+c.shape[0],x0:x0+c.shape[1]]=c;m|=b&(a>.6)&(L>120)
    n,l,st,_=cv2.connectedComponentsWithStats(cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)));q=1+np.argmax(st[1:,4]) if n>1 else 0;x,y,w,h=st[q,:4]
    if not has or w<150:ys,xs=np.nonzero(a>.5);x,y,w,h=xs.min(),ys.min(),np.ptp(xs),np.ptp(ys);return e[0]+x,e[1]+y,w,h,False
    return e[0]+x,e[1]+y,w,h,True
def prof(e,kind):
    a=dec(e)[...,3]>110;h,w=a.shape;kx,ky=e[2]/w,e[3]/h;o=[-1]*64
    for j in range(64):
        x0,x1=(j*16-e[0])/kx,(j*16+16-e[0])/kx;c=a[:,max(0,int(x0)):max(0,int(np.ceil(x1)))]
        if c.size and (q:=np.nonzero(c.any(1))[0]).size>1:o[j]=round(e[1]+(q.min() if kind=='top' else q.max())*ky)
    return o
SHUT='M46c F28 F29 U23 U11 U08 U02 U18 U19 U22 U12'.split()
def lid(p,s,k=''):
    """아래 눈꺼풀 선(바깥 → 안쪽 9점): 눈물이 여기에 맺힌다. 안구가 있으면 그 아랫선, 하트·점·> < 같은 눈은 완만한 호"""
    e=p['e'+s];x,y,w,h,ok=ball(p,s);X=np.linspace(x,x+w,9)
    if not ok and w<150:x,w=x+w/2-75,150;X=np.linspace(x,x+w,9)
    if ok or k in SHUT:
        a=dec(e)[...,3]>190;H,W=a.shape;kx,ky=e[2]/W,e[3]/H;xs=np.arange(int((x-e[0])/kx)+2,min(W,int((x+w-e[0])/kx)-2));b=np.array([(q:=np.nonzero(a[:,i])[0]).size and q.max() or 0 for i in xs],float);g=b>H*.35;n=4 if ok else 2;c=np.polyfit(xs[g],b[g],n);r=np.abs(np.polyval(c,xs)-b);g&=r<max(4,np.median(r)*3);c=np.polyfit(xs[g],b[g],n);Y=e[1]+np.polyval(c,np.clip((X-e[0])/kx,xs[0],xs[-1]))*ky
    else:u=np.linspace(-1,1,9);a,b=(y+h*.62,y+h*.96) if h>90 else (y+h*.7,y+h+4);Y=b-(b-a)*u*u
    q=[[round(float(i),1),round(float(j),1)] for i,j in zip(X,Y)];return q if s=='L' else q[::-1]
def mv(e,cx,cy,s,dx,dy):
    """(cx,cy)를 가운데로 s배 하고 dx,dy 옮김"""
    e[0],e[1],e[2],e[3]=[round(v,2) for v in(cx+(e[0]-cx)*s+dx,cy+(e[1]-cy)*s+dy,e[2]*s,e[3]*s)]
def place(P):
    for k,p in P.items():
        got=None
        for s in 'LR':
            g=lambda x:x if s=='L' else 2*CX-x
            if 'e'+s in p:
                if s=='L' or k in ODD or got is None:
                    x,y,w,h,ok=ball(p,s);c=x+w/2;m=y+h/2
                    if ok and s=='L' and 'eR' in p and k not in ODD:      # 쌍이면 두 번 재어 넓은 쪽을 믿는다
                        q=ball(p,'R');
                        if q[4] and q[2]>w:w=q[2];c=2*CX-(q[0]+q[2]/2)
                    S=float(np.clip((EYE['w'] if ok else 232)/w,.8,1.08)) if ok or w>150 else 1.;T=EYE['ylow'] if h<135 else EYE['y'];dy=(T-m) if ok else float(np.clip(T-m,-14,14))
                    if k in WET:dy=0      # 눈물은 아래로 흐르므로 높이는 그대로
                    got=(g(c),m,S,dy)
                c,m,S,dy=got;c=g(c)
                for t in('e','i'):
                    if t+s in p:mv(p[t+s],c,m,S,g(EYE['cx'])-c,dy)
                p['e'+s][5]=prof(p['e'+s],'top')
            if 'b'+s in p:
                e=p['b'+s];a=dec(e)[...,3]>110;ys,xs=np.nonzero(a);c=e[0]+(xs.min()+xs.max())/2;m=e[1]+ys.mean();w=np.ptp(xs);S=float(np.clip((BROW['w']/w)**.6,.86,1.14));mv(e,c,m,S,(g(BROW['cx']-6)-c),(BROW['y']-m)*.75);e[5]=prof(e,'bot')
            if 'k'+s in p:
                e=p['k'+s];mv(e,0,0,1,(g(BLUSH['cx'])-(e[0]+e[2]/2))*.85,(BLUSH['y']-(e[1]+e[3]/2))*.7)
        if 'm' in p:e=p['m'];mv(e,0,0,1,(CX-2-(e[0]+e[2]/2))*(0 if k in('U11',) else .9),(MOUTH['y']-(e[1]+e[3]/2))*.75)
    return lids(P)
def lids(P):
    for k,p in P.items():
        for s in 'LR':
            if 'e'+s in p:p['e'+s][6:]=[lid(p,s,k) if s=='L' or k in ODD or 'eL' not in p else [[round(2*CX-x,1),y] for x,y in p['eL'][6]]]
    return P
