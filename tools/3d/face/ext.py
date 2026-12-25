# 얼굴 그림(2048×1536) → 부위별 코드(곡선·타원·색). 왼쪽(화면) 눈 하나를 재서 좌우로 뒤집어 쓴다
import numpy as np,json,cv2,potrace,sys
from PIL import Image
from scipy import ndimage as nd
from scipy.optimize import least_squares
D='/mnt/user-data/outputs/facepng/v2/'
# 눈동자 왼끝·오른끝·아래끝, 속눈썹 아랫선(눈동자 가운데), 동공 아래끝 — (548,742) 기준
G=dict(M09=(-90,194,102,-205,10),M10=(-91,207,120,-244,None),M12=(-79,206,84,-85,-20),M23=(-87,200,20,-130,-30),M25=(-96,215,107,-265,8),M31=(-116,220,68,-235,0),M40=(-16,152,-32,-155,-75),M43=(-71,187,27,-148,-30),M44=(-94,212,105,-258,18),M45=(-97,212,109,-231,4),M48=(-99,200,59,-153,-20),
F06=(-159,185,137,-250,35),F07=(-105,206,57,-183,-5),F08=(-82,202,52,-180,-22),F12=(-105,216,115,-250,22),F14=(-100,215,90,-191,32),F18=(-100,184,84,-92,20),F25=(-100,220,99,-258,18),F33=(-97,209,85,-205,12),F34=(-102,220,117,-265,None),F41=(-87,202,75,-83,16),F42=(-77,190,71,-118,4),F43=(-97,222,119,-262,14))
CUT=dict(M09=([-400,-20,60,200,320],[-300,-285,-258,-190,-165]),M10=([-400,100,240,320],[-310,-285,-232,-180]),M40=([-400,0,100,200,320],[-280,-235,-197,-150,-118]))      # 눈썹과 속눈썹이 붙은 얼굴: 이 선에서 가른다
W,H=700,760;OX,OY=548-370,742-440      # 눈 자르는 창
load=lambda k:np.asarray(Image.open(D+k+'.png').convert('RGBA')).astype(float)
hx=lambda c:'#%02x%02x%02x'%tuple(int(np.clip(round(v),0,255)) for v in c[:3])
lum=lambda a:a[...,:3]@[.299,.587,.114]
def trace(m,ox=0,oy=0,s=1.,tol=1.2,ts=40):      # 마스크 → 곡선(좌표는 원본 화소)
    if not m.any():return ''
    m=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.6)>.5
    o=[];f=lambda p:'%d %d'%(round(p.x/s+ox),round(p.y/s+oy))
    for c in potrace.Bitmap(~m).trace(turdsize=ts,alphamax=1.15,opttolerance=tol):
        o.append('M'+f(c.start_point))
        for q in c.segments:o.append(('L'+f(q.c)+'L'+f(q.end_point)) if q.is_corner else 'C'+f(q.c1)+' '+f(q.c2)+' '+f(q.end_point))
        o.append('Z')
    return ''.join(o)
YY,XX=np.mgrid[0:H,0:W];XX=XX+OX-548;YY=YY+OY-742      # 창 안의 기준 좌표
def eye(k):
    a=load(k)[OY:OY+H,OX:OX+W];A=a[...,3]>110;L=lum(a);A=A&(YY>np.interp(XX,*CUT[k])) if k in CUT else A;l,r,b,T,pb=G[k];cx=(l+r)/2;rx=(r-l)/2
    light=A&(L>165);pts=[]
    for y in range(int(max(T+15,b-1.7*rx)),int(b-8),4):      # 흰자 → 눈동자 경계
        row=light[y+742-OY];
        for sd,e in((-1,l),(1,r)):
            xs=np.arange(int(e)-34,int(e)+35);v=row[np.clip(xs+548-OX,0,W-1)];
            if sd<0:t=[x for x,p,q in zip(xs[1:],v[:-1],v[1:]) if p and not q]
            else:t=[x for x,p,q in zip(xs[1:],v[:-1],v[1:]) if q and not p]
            if t:pts.append((min(t,key=lambda x:abs(x-e)),y))
    P=np.array(pts,float) if pts else np.zeros((0,2));flat=k in('M23','M31','F07','F14','F33','M43','F41')
    def f(q):
        x0,y0,a_,b_=q;e=[] if not len(P) else list(np.tanh((np.hypot((P[:,0]-x0)/a_,(P[:,1]-y0)/b_)-1)*a_/8)*6);return e+[(x0-cx)*.6,(a_-rx)*.6,(b_/a_-1.2)*40,(0 if flat else (y0+b_-b))*1.5,(max(0,b-(y0+b_)))*2]
    x0,y0,a_,b_=least_squares(f,[cx,b-1.2*rx,rx,1.2*rx]).x;a_=abs(a_);b_=abs(b_);IR=np.hypot((XX-x0)/a_,(YY-y0)/b_)
    lab,n=nd.label(A);cc=np.bincount(lab[(IR<.8)&A],minlength=n+1);cc[0]=0;E=lab==cc.argmax()
    # 속눈썹: 어두운 곳 − 눈동자, 눈동자 위는 아랫선을 이어 채운다
    dark=A&(L<118);out=dark&E&(IR>1.05);out=nd.binary_opening(out,iterations=2);up=out&(YY<y0+.3*b_)
    col=lambda x:np.nonzero(up[:,int(np.clip(x+548-OX,0,W-1))])[0]
    ed=lambda xs:np.median([col(x).max()+OY-742 for x in xs if len(col(x))]) if any(len(col(x)) for x in xs) else T+20
    yl=ed(range(int(x0-a_-26),int(x0-a_-12),3));yr=ed(range(int(x0+a_+8),int(x0+a_+20),3));yl=min(yl,T+70);yr=min(yr,T+95)
    t=(XX-(x0-a_-14))/(2*a_+24);mid=2*T-.5*(yl+yr);low=(1-t)**2*yl+2*t*(1-t)*mid+t*t*yr
    top=np.array([(lambda c:c.min() if len(c) else H)(np.nonzero(E[:,i])[0]) for i in range(W)])[None]+OY-742
    band=E&(t>0)&(t<1)&(YY<low)&(L<150);La=nd.binary_fill_holes(nd.binary_closing(out|band,iterations=3));
    lab2,n2=nd.label(La);sz=np.bincount(lab2.ravel());La=np.isin(lab2,[i for i in range(1,n2+1) if sz[i]>140])
    # 눈구멍: 속눈썹을 뺀 나머지 + 눈동자. 위쪽은 속눈썹 속까지 넓힌다
    op=(E&~La&(L>0))|((IR<1)&(YY>low)&(YY<b+3));op&=~(E&(YY<low-4)&(t>-.02)&(t<1.02));lab3,n3=nd.label(nd.binary_opening(op,iterations=3));op=lab3==np.bincount(lab3[(IR<.7)&(lab3>0)]).argmax()
    op&=(YY<b+14)&~((YY>b-40)&(IR>1.3))
    if k=='F18':op&=~((YY<-95)&(XX>-220))
    op=nd.binary_fill_holes(nd.binary_closing(op,iterations=6));g=nd.binary_dilation(op,iterations=9)&(La|op)
    in_=(IR<.93)&op&A;hl=in_&(L>222)&(a[...,:3].min(2)>195);
    ang=lambda lo,hi:in_&(YY>=lo)&(YY<hi)&(IR>.62)&(IR<.86)&(L<222)
    ys=np.linspace(max(T,y0-b_),min(b,y0+b_),7);st=[]
    for u,v in zip(ys[:-1],ys[1:]):
        m=(in_&(YY>=u)&(YY<v)&(IR<.86)&(L<222)&((np.abs(XX-x0)>.5*a_)|(YY>(pb if pb is not None else 0)+12)))
        st.append(hx(np.median(a[m],0)) if m.sum()>40 else None)
    st=[s or next(x for x in st if x) for s in st]
    ln=a[op&A&(IR>.955)&(IR<1.01)&(YY>low+20)&(L<130)];ln=hx(np.percentile(ln,25,0)) if len(ln)>30 else '#2a1a1a'
    pm=in_&(np.hypot((XX-x0)/(.3*a_),(YY-((pb or 0)-.35*b_))/(.25*b_))<1)&(L<200);pu=hx(np.median(a[pm],0)) if pm.any() else '#2a1a1a'
    h=[];lh,nh=nd.label(nd.binary_opening(hl,iterations=2))
    for i in range(1,nh+1):
        m=(lh==i).astype(np.uint8);ar=m.sum()
        if ar<170:continue
        c,_=cv2.findContours(m,0,2);c=max(c,key=len)
        if len(c)<6:continue
        (ex,ey),(d1,d2),an=cv2.fitEllipse(c);h.append((ar,[round(ex+OX-548),round(ey+OY-742),round(d1/2),round(d2/2),round(an)]))
    h=[q for _,q in sorted(h,reverse=True)[:3]]
    lc=hx(np.median(a[La],0));sh=None
    if k=='F18':
        m=nd.binary_opening(E&~La&~op&(YY<-90)&(L>118),iterations=3);sh=[hx(np.median(a[m],0)),trace(m,OX-548,OY-742)]
    return dict(i=[round(v) for v in(x0,y0,a_,b_)],T=T,b=b,op=trace(g,OX-548,OY-742),la=trace(La,OX-548,OY-742),lc=lc,g=st,ln=ln,pu=pu,pb=pb,h=h,**({'sh':sh} if sh else {}))
def crop_trace(k,box,name):      # 눈썹·쌍꺼풀 등 단색 조각
    pass
def brow(k):
    a=load(k);A=a[...,3]>110;L=lum(a);yy,xx=np.mgrid[0:1536,0:2048]
    if k in CUT:A=A&(np.abs(yy-742-np.interp(xx-548,*CUT[k]))>3)
    lab,n=nd.label(A[:,:1024]);best=[];cr=[]
    for i in range(1,n+1):
        ys,xs=np.nonzero(lab==i)
        if len(ys)<250:continue
        cy=ys.mean();w=xs.max()-xs.min()
        if cy<742-190 and w>70 and ys.max()<742-(60 if k not in CUT else 90):best.append((len(ys),i,cy,w))
    if not best:return None
    best.sort(reverse=True);i=best[0][1];m=lab==i;ys,xs=np.nonzero(m);c=(xs.mean(),ys.mean())
    px=a[:,:1024][m];br=dict(d=trace(m,-548,-742),c=[round(c[0]-548),round(c[1]-742)],f=[hx(np.percentile(px,60,0)),hx(np.percentile(px,20,0))])
    ls=[q for q in best[1:] if q[2]>c[1]+20]
    if ls:m=lab==ls[0][1];br['cr']=trace(m,-548,-742);br['cc']=hx(np.median(a[:,:1024][m],0))
    return br
if __name__=='__main__':
    O={}
    for k in G:
        O[k]=dict(e=eye(k),b=brow(k));print(k,O[k]['e']['i'],len(O[k]['e']['la']),len(O[k]['e']['op']),O[k]['e']['g'],O[k]['e']['h'],bool(O[k]['b']),bool(O[k]['b'] and 'cr' in O[k]['b']))
    u=brow('U13');json.dump(O,open('eyes.json','w'))
