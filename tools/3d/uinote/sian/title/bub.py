# 버블 글자 로고: 끝이 부푼 획(점마다 굵기가 다른 붓)을 이어 붙인 꼴 + 외곽선·두께·광택. 글꼴 파일 없이 직접 그린 꼴
import numpy as np,cv2,sys
K=620;SS=2
hx=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],np.float32)
def stroke(X,Y,p):  # p: [(x,y,r)...] 굵기가 변하는 붓
    d=np.full(X.shape,9.,np.float32)
    for(a,b,r),(c,e,q) in zip(p[:-1],p[1:]):
        dx,dy=c-a,e-b;t=np.clip(((X-a)*dx+(Y-b)*dy)/(dx*dx+dy*dy+1e-9),0,1);t2=t*t*(3-2*t);d=np.minimum(d,np.hypot(X-a-dx*t,Y-b-dy*t)-(r+(q-r)*t2))
    return d
def smin(a,b,k):h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
el=lambda X,Y,a,b,rx,ry,t=0:(np.hypot(((X-a)*np.cos(t)+(Y-b)*np.sin(t))/rx,(-(X-a)*np.sin(t)+(Y-b)*np.cos(t))/ry)-1)*min(rx,ry)
arc=lambda cx,cy,rx,ry,r,n=40:[(cx+rx*np.cos(a),cy+ry*np.sin(a),r(a) if callable(r) else r) for a in np.linspace(0,2*np.pi,n)]
# 글자: 획들, 매끈하게 잇는 정도, 구멍[(x,y,rx,ry,기울기)], 광택[획(x,y,r)], 가운데, 색(본색, 밝은 색, 짙은 색)
G=dict(
F=dict(s=[[(.02,1.02,.36),(-.02,.50,.30),(.0,.0,.41)],[(.04,1.04,.35),(.40,1.06,.29),(.70,1.08,.355)],[(.0,.40,.26),(.28,.40,.215),(.46,.40,.265)]],k=.06,h=[],g=[[(-.19,.92,.052),(-.17,1.09,.060),(-.03,1.21,.052)],[(.13,1.245,.040),(.14,1.245,.040)],[(.66,1.285,.038),(.80,1.25,.040)],[(.42,.555,.026),(.52,.53,.026)]],c=(.32,.52),q=('#ff7f45','#ffb27a','#ee5a2a')),
L=dict(s=[[(.0,1.04,.385),(.02,.55,.31),(.0,.02,.40)],[(.0,.02,.40),(.32,-.05,.31),(.62,.01,.375)]],k=.10,h=[],g=[[(-.21,.94,.052),(-.19,1.12,.062),(-.05,1.25,.052)],[(-.215,.74,.036),(-.214,.75,.036)],[(.60,.225,.036),(.76,.18,.038)]],c=(.28,.50),q=('#74cc3f','#b2ea78','#4fae2a')),
O=dict(s=[arc(.5,.5,.31,.37,lambda a:.40+.025*np.sin(a*2+.6))],k=.05,h=[(.51,.52,.066,.175,-.10)],g=[[(-.045,.66,.050),(.03,.92,.064),(.19,1.085,.054)],[(.355,1.155,.040),(.365,1.157,.040)]],c=(.5,.5),q=('#ffc72e','#ffe788','#f5a215')),
A=dict(s=[[(.0,.0,.385),(.24,.55,.30),(.44,.98,.365)],[(.44,.98,.365),(.66,.55,.30),(.90,.0,.385)],[(.22,.34,.20),(.68,.34,.20)]],k=.09,h=[(.45,.60,.055,.085,0)],g=[[(.235,.92,.050),(.28,1.08,.060),(.42,1.18,.050)],[(-.18,.09,.044),(-.10,.24,.050)],[(.92,.225,.034),(1.03,.17,.036)]],c=(.45,.5),q=('#ff8cbc','#ffc0dc','#f2629d')),
T=dict(s=[[(.0,1.02,.375),(.45,1.06,.29),(.92,1.02,.375)],[(.46,1.02,.30),(.45,.50,.30),(.46,.02,.415)]],k=.10,h=[],g=[[(-.20,1.0,.046),(-.14,1.14,.060),(.02,1.23,.050)],[(.17,1.225,.036),(.18,1.225,.036)],[(.90,1.235,.038),(1.05,1.17,.040)]],c=(.46,.55),q=('#56b8ff','#a9e0ff','#2f91ee')))
# x, y, 기울기(도), 크기, 쌓는 순서
G['V']=dict(s=[[(.0,.0,.03),(-.17,.13,.115),(-.36,.16,.018)],[(.0,.0,.03),(.18,.15,.125),(.40,.20,.018)]],k=.02,h=[],g=[],c=(0,0),q=('#6cc437','#a8e36c','#4a9f28'))
LAY=dict(F=(-.09,.08,8,1.0,1),L=(.95,-.10,-6,.96,2),O=(1.98,.05,4,1.02,0),A=(3.02,-.10,-3,1.0,3),T=(3.99,.09,-8,1.0,1),V=(2.50,1.38,4,1.0,-1))
def curve(p):  # 광택 획을 둥글게
    if len(p)<3:return p
    a,b,c=[np.array(q) for q in p];m=2*b-(a+c)/2;return [tuple((1-t)**2*a+2*t*(1-t)*m+t*t*c) for t in np.linspace(0,1,12)]
def poisson(M,h):  # 부푼 높이: 거친 격자에서 반복
    s=8;m=cv2.resize(M.astype(np.float32),(M.shape[1]//s,M.shape[0]//s),interpolation=cv2.INTER_AREA)>.5;u=np.zeros(m.shape,np.float32);ker=np.array([[0,1,0],[1,0,1],[0,1,0]],np.float32)/4
    for _ in range(2600):u=(cv2.filter2D(u,-1,ker)+.25)*m
    u=np.sqrt(np.maximum(u,0));u/=u.max();return cv2.GaussianBlur(cv2.resize(u,(M.shape[1],M.shape[0]),interpolation=cv2.INTER_CUBIC),(0,0),K*.012)
def make(line='#3a2a63',lw=.050,ext=.085,rim=None,mono=None):
    W,H=int(6.3*K),int(2.9*K);xs=np.arange(W)/K-.75;ys=2.10-np.arange(H)/K;X0,Y0=np.meshgrid(xs.astype(np.float32),ys.astype(np.float32));aa=lambda d:np.clip(.5-d*K,0,1)
    rgb=np.zeros((H,W,3),np.float32);al=np.zeros((H,W),np.float32)
    def over(c,m):
        nonlocal rgb,al
        m=m.astype(np.float32);o=m+al*(1-m);rgb=np.where(o[...,None]>1e-4,(c*m[...,None]+rgb*(al*(1-m))[...,None])/np.maximum(o,1e-4)[...,None],rgb);al=o
    D={}
    for ch,(x,y,r,s,z) in LAY.items():
        g=G[ch];a=-np.radians(r);cx,cy=g['c'];x+=cx;y+=cy;U=(X0-x)/s;V=(Y0-y)/s;X=U*np.cos(a)-V*np.sin(a)+cx;Y=U*np.sin(a)+V*np.cos(a)+cy;d=None
        for p in g['s']:q=stroke(X,Y,p);d=q if d is None else smin(d,q,g['k'])
        hol=None
        for h in g['h']:q=el(X,Y,*h);d=np.maximum(d,-q)
        D[ch]=(d*s,X,Y,z,g)
    L_=hx(line);allo=np.min([v[0] for v in D.values()],0)
    sh=lambda M_,dy:cv2.warpAffine(M_,np.float32([[1,0,0],[0,1,dy*K]]),(W,H))
    if rim:
        base=aa(allo-lw-.045);b=base.copy()
        for i in range(1,9):b=np.maximum(b,sh(base,ext*i/8))
        over(hx(rim),b)
    # 두께: 외곽선 꼴을 아래로 끌어 내린 짙은 띠
    base=aa(allo-lw);b=base.copy()
    for i in range(1,13):b=np.maximum(b,sh(base,ext*i/12))
    e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(K*.11)|1,)*2);b=np.maximum(b,cv2.GaussianBlur(cv2.morphologyEx(b,cv2.MORPH_CLOSE,e),(0,0),1.2))
    over(L_,b)
    for ch in sorted(D,key=lambda c:D[c][3]):
        d,X,Y,z,g=D[ch];over(L_,aa(d-lw));m=aa(d);c0,c1,c2=[hx(q) for q in(mono or g['q'])]
        u=poisson(d<0,0);gx=cv2.Sobel(u,cv2.CV_32F,1,0,ksize=5,scale=1/128)*K*.30;gy=-cv2.Sobel(u,cv2.CV_32F,0,1,ksize=5,scale=1/128)*K*.30;n=np.sqrt(gx*gx+gy*gy+1);lt=(-gx*-.42+-gy*.72+.62)/n
        up=np.clip((lt-.60)*1.5,0,1);dn=np.clip((.52-lt)*1.35,0,1);c=c0[None,None]*(1-up[...,None])+c1[None,None]*up[...,None];c=c*(1-dn[...,None])+c2[None,None]*dn[...,None]
        # 아래쪽 안쪽 되비침
        rf=np.exp(-((d+.075)/.026)**2)*np.clip((.35-lt)*2.2,0,1);c=c+(c1-c)*(rf*.55)[...,None]
        # 겹친 글자가 드리우는 그늘
        for o in D:
            if D[o][3]>z:c=c*(1-.20*np.clip(1-(D[o][0]-lw)/.13,0,1)[...,None]**1.5)
        over(c,m)
        hl=np.zeros((H,W),np.float32)
        for p in g['g']:hl=np.maximum(hl,aa(stroke(X,Y,curve(p))))
        over(np.array([255,255,255],np.float32),hl*.96*m)
    o=np.dstack([np.clip(rgb,0,255),al*255]).astype(np.uint8);ys_,xs_=np.where(o[...,3]>6);o=o[ys_.min():ys_.max()+1,xs_.min():xs_.max()+1]
    return cv2.resize(o,(1500,round(o.shape[0]*1500/o.shape[1])),interpolation=cv2.INTER_AREA)
if __name__=='__main__':
    V=dict(a=dict(line='#4a2c6e'),b=dict(line='#5a2f16',lw=.046),c=dict(line='#ffffff',lw=.075,ext=.05,rim='#2f6fd0'))
    for k,v in V.items():
        o=make(**v);print(k,o.shape);cv2.imwrite(f'/tmp/w/out/bub_{k}.png',cv2.cvtColor(o,cv2.COLOR_RGBA2BGRA))
