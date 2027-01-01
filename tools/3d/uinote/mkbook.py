# 펫 사진첩 재료 굽기(2027-01-01, NumPy·SciPy·OpenCV). 짜임은 옛 온라인 게임 로그인의 펼친 책(둥글게 솟은 책장, 번진 그림, 옆으로 나온 천 갈피)에서, 그림·색은 우리 것
#   python3 mkbook.py [게임에서 찍은 780x1000 그림 넷: 풀밭 나무밑 해변 길가]  → album/*.webp  (그림을 안 주면 책과 갈피만)
import numpy as np,os,sys,cv2
from scipy import ndimage as N
from scipy.spatial import cKDTree
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__))+'/album/';hx=lambda s:np.array([int(s[i:i+2],16) for i in(1,3,5)],float)/255
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def nz(h,w,sy,sx,sd):
    g=N.gaussian_filter(np.random.default_rng(sd).standard_normal((h,w)),(sy,sx),mode='wrap');g-=g.mean();return g/(g.std()+1e-9)
def light(H,k=1.,amb=.62):
    gy,gx=np.gradient(H);n=np.stack([-gx*k,-gy*k,np.ones_like(H)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);L=np.array([-.38,-.66,.65]);L/=np.linalg.norm(L);return amb+(1-amb)*(n@L)/L[2]
def rr(x,y,x0,y0,x1,y1,r):
    qx=np.abs(x-(x0+x1)/2)-((x1-x0)/2-r);qy=np.abs(y-(y0+y1)/2)-((y1-y0)/2-r);return np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r
def save(n,c,a,q=84):
    Image.fromarray((np.clip(np.dstack([c,a]),0,1)*255).round().astype(np.uint8)).save(D+n+'.webp',quality=q,method=6);print(n,c.shape[1],c.shape[0],os.path.getsize(D+n+'.webp'))
mix=lambda c,k,t:c*(1-k[...,None])+t*k[...,None]
S=2;W0,H0=640,440;W,H=W0*S,H0*S;Yy,Xx=np.mgrid[:H,:W].astype(float);X,Y=Xx/S,Yy/S;CX=W0/2
# 책장 겉선: 가운데로 가라앉고 그 옆이 가장 높이 솟았다가 바깥으로 내려간다
def hump(x):
    u=np.clip(np.abs(x-CX)/(CX-18),0,1);return 9*np.sin(np.pi*np.clip(u,0,1)**.62)*np.exp(-.25*u)-7*np.exp(-np.abs(x-CX)/9)
def pg(ins,dy):return np.maximum(np.maximum(ins-X,X-(W0-ins)),np.maximum(24-hump(X)-Y,Y-(H0-18-dy-hump(X)*.72)))
def leather():
    R=np.random.default_rng(7);P=[]
    for gy in np.arange(0,H,9.2):
        for gx in np.arange(0,W,9.2):P.append([gy+R.uniform(0,7.5),gx+R.uniform(0,7.5)])
    wx=Xx+nz(H,W,5,5,2)*1.2;wy=Yy+nz(H,W,5,5,3)*1.2;d,_=cKDTree(np.array(P)).query(np.dstack([wy,wx]).reshape(-1,2),k=2);e=(d[:,1]-d[:,0]).reshape(H,W);h=N.gaussian_filter(1-np.exp(-e/1.6),.8)*1.1+nz(H,W,16,16,4)*.1;return h,e
def paper(sd):
    f=np.zeros((H,W));R=np.random.default_rng(sd)
    for _ in range(900):
        x,y=R.random()*W,R.random()*H;a=R.random()*6.28;k=R.normal()*.03;w=R.random()*.7+.25
        for t in range(int(6+R.random()*18)):f[int(y)%H,int(x)%W]+=w;x+=np.cos(a);y+=np.sin(a);a+=k
    f=N.gaussian_filter(f,.7);h=nz(H,W,1.2,1.2,sd+1)*.5+nz(H,W,3.2,3.2,sd+2)*.5;c=hx('#FBF3DF')*np.ones((H,W,1));c=c*(1+.012*nz(H,W,90,90,sd+3)+(light(h,.05)-1)*.5)[...,None];return c-f[...,None]*np.array([.07,.095,.14])
def book():
    """책등은 실제 제본 차례로: 판 두 장 → 눌린 홈 → 둥근 책등 가죽 → 위아래로 접어 넘긴 가죽 끝 → 어두운 속 → 책장을 묶은 줄무늬 머리띠"""
    h,e=leather();gx=X-CX;g=np.abs(gx);top=Y<H0/2
    # 겉선: 홈에서 살짝 파이고 책등 끝은 도톰하게 나온다
    off=2.3*np.exp(-((g-18.5)/3.4)**2)-.9*sm(15,9,g);Yw=np.where(top,Y-off,Y+off);d=rr(X,Yw,2.4,2.4,W0-2.4,H0-2.4,17);b=np.clip(-d,0,None)
    dome=7*np.sqrt(np.clip(1-(1-np.clip(b/6,0,1))**2,0,1))
    spine=11*np.sqrt(np.clip(1-(g/17)**2,0,1))*(g<17);joint=-6.5*np.exp(-((g-18.8)/2.5)**2);board=4*sm(20,26,g)
    lip=b+.012*gx**2;cap=(3.4*np.exp(-((lip-3.6)/2.5)**2)-3.0*np.exp(-((lip-8.6)/1.15)**2))*sm(17,13,g)   # 접어 넘긴 끝과 그 밑의 눌린 자국
    wr=nz(H,W,1.0*S,3.2*S,71)*.55*sm(22,15,g)*sm(3,10,b)   # 책등 가죽이 접히며 생긴 가로 잔주름
    hm=h*.95+(dome*.55+spine*.62+joint*.75+board*.5+cap*.55+wr)*S
    c=hx('#56795F')*np.ones((H,W,1))*(1-.13*(1-np.clip(e/2.2,0,1))+.04*nz(H,W,30,30,5))[...,None];c=c*np.clip(light(hm,.62,.50),.22,1.55)[...,None]
    c=c*(1-.46*np.exp(-((g-18.8)/2.3)**2))[...,None];rub=np.clip(cap/3.4,0,1)*.20+np.exp(-((g-23.5)/1.8)**2)*.10+np.clip(1-g/9,0,1)*.07;c=mix(c,rub*(.7+.3*np.clip(nz(H,W,2*S,2*S,73),-1,1)),hx('#9DB892'))   # 손때로 닳아 밝아진 등과 모서리
    # 실땀: 판마다 한 바퀴. 책등에는 없다
    G0=26.5;hz=np.where((Y<30)|(Y>H0-30),X,Y);ver=(g<G0+2.2)&(b>7.2);q=np.where(ver,np.abs(g-G0),np.abs(b-5.6));th=np.where(ver,np.where(top,b-5.6,b-5.6)-1,np.where((Y<30)|(Y>H0-30),g-G0-.4,hz))%9
    st=sm(1.15,.6,q)*sm(0,1.1,th)*sm(6.6,5.5,th)*(g>G0-1.2);c=c*(1-.35*np.exp(-((q-.6)/1.3)**2)*(g>G0-3)*(1-st))[...,None];c=mix(c,st*.92,hx('#E5D5A4')*(1.06-.12*q)[...,None])
    sd=np.exp(-np.clip(pg(13,0),0,None)/5)*.5;c=c*(1-sd)[...,None]
    # 머리띠: 책장 끝을 감싼 두 색 실. 책등 가죽과의 사이는 깊은 그늘
    hp=hump(CX+np.sqrt(gx**2+14));yt=24-hp-.4;yb=H0-18-hp*.72+.4
    for s_,y0 in((-1,yt),(1,yb)):
        t=(Y-y0)*s_;wd=15.5;hol=np.exp(-np.clip(t-3.2,0,None)/3.4)*sm(wd+3,wd-5,g)*(t>-3);c=c*(1-.80*hol)[...,None]
        r=4.4*np.sqrt(np.clip(1-(g/wd)**2,0,1));k=sm(.25,-.25,t-r)*(t>-4)*(g<wd);v=np.clip(t/np.maximum(r,.3),0,1);cy=np.sqrt(np.clip(1-(v*1.5-.62)**2,.06,1));str_=((gx+t*.55*s_)/4.6)%1;tw=.90+.10*np.sin((gx*5.2+t*3.)*1.3)
        col=np.where((str_<.5)[...,None],hx('#C4573F'),hx('#F0DFB4'))*(cy*tw*(.60+.40*np.sqrt(np.clip(1-(g/wd)**2,0,1))))[...,None];col=col*(1-.38*np.exp(-((np.abs(str_-.5)*4.6)/.32)**2)-.38*np.exp(-((np.minimum(str_,1-str_)*4.6)/.32)**2))[...,None];c=mix(c,k,col)
    # 쌓인 책장: 낱장 끝이 옆과 아래로 계단처럼
    d0=d
    for i in range(9):
        k=sm(.35,-.35,pg(13+i*1.15,i*1.35));t=hx('#C4AE82') if i%2==0 else hx('#F1E5C6');c=mix(c,k,t*(1+.05*nz(H,W,2,30,60+i))[...,None])
    d=pg(23.5,12.5);k=sm(.5,-.5,d);P=page();c=mix(c,k,P);save('book',c,sm(.5,-.5,d0),88)
    # 넘어가는 오른쪽 한 장
    a=(k*sm(-.2,.3,X-CX));x0,x1=int(CX*S),int((W0-23)*S);save('leaf',P[:,x0:x1],a[:,x0:x1])
def page():
    c=paper(40);g=np.abs(X-CX);u=g/(CX-24);e=np.clip(-pg(23.5,12.5),0,None)
    # 굽은 종이의 밝기: 골은 어둡고, 솟은 데가 가장 밝고, 바깥으로 살짝 진다
    s=1-.50*np.exp(-g/5.5)-.22*np.exp(-g/24)+.035*np.exp(-((g-82)/46)**2)-.055*sm(.72,1,u);c=c*s[...,None]**np.array([1.,1.12,1.3])
    ed=np.exp(-e/9)*(.5+.25*np.clip(nz(H,W,18,18,44),-1,1))*.42;return mix(c,ed,hx('#D3AE72'))
def ribbon(n,col,sd,w=74,h=46):
    P=5;w2,h2=(w+P)*S,(h+2*P)*S;y,x=np.mgrid[:h2,:w2].astype(float);x/=S;y/=S;wy=.35*nz(h2,w2,16,16,sd)
    d=rr(x,y+wy,-30,P,w,P+h,9);a=sm(.5,-.5,d);e=np.clip(-d,0,None);b=hx(col);wv=.5*(np.sin(x*S*1.57)*np.sin(y*S*1.57))
    c=b*(1+.07*wv+.03*nz(h2,w2,1.3,1.3,sd+1)+.03*nz(h2,w2,14,14,sd+2))[...,None];c=c*light(4*S*np.sqrt(np.clip(1-(1-np.clip(e/5,0,1))**2,0,1)),.75,.6)[...,None];t=np.where((y<P+10)|(y>P+h-10),x,y)%6
    st=sm(.85,.4,np.abs(e-4.6))*sm(0,.8,t)*sm(4.4,3.6,t);c=mix(c,st*.9,np.minimum(b*1.35+.16,1));c*=(1-.42*np.exp(-x/9))[...,None]
    sh=sm(.5,-.5,rr(x-.6,y-2.2,-30,P,w,P+h,9));sh=N.gaussian_filter(sh,2.4)*.38*(1-a);A=a+sh;save(n,np.where(A[...,None]>0,(c*a[...,None]+hx('#2E2414')*sh[...,None])/np.maximum(A,1e-4)[...,None],c),A,86)
def sea(im,hz=.161):
    """섬 밖은 하늘이라 해변에 바다가 없다: 수평선 아래의 하늘 자리에 바다와 밀려온 물거품을 그린다"""
    h,w=im.shape[:2];v=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);m=((v[...,0]>=86)&(v[...,0]<=112)&(v[...,2]>190)&(v[...,1]>25)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8));y,x=np.mgrid[:h,:w].astype(float);m=m*(y>hz*h);k=N.gaussian_filter(m.astype(float),.8)[...,None]
    sand=((v[...,0]>=12)&(v[...,0]<=28)&(v[...,1]>40)&(v[...,2]>120)).astype(np.uint8);sand=cv2.morphologyEx(sand,cv2.MORPH_OPEN,np.ones((25,25),np.uint8));d=cv2.distanceTransform(1-sand,cv2.DIST_L2,5)+5*nz(h,w,7,16,91)
    t=np.clip((y-hz*h)/(.2*h),0,1);c=(1-t)[...,None]*np.array([196,138,58.])+t[...,None]*np.array([206,186,96.]);sh=np.exp(-np.clip(d,0,None)/34)[...,None];c=c*(1-sh*.75)+np.array([222,222,160.])*sh*.75
    wv=np.sin(y*.42+2.2*nz(h,w,3,46,92))*nz(h,w,4,40,93);c=c+np.where(wv>.95,26,0)[...,None]*np.array([1,1,.9]);fo=(np.exp(-((d-9)/4.5)**2)+.7*np.exp(-((d-27)/3)**2))[...,None];c=c*(1-fo*.9)+np.array([250,252,250.])*fo*.9
    return np.clip(im*(1-k)+c*k,0,255).astype(np.uint8)
def paint(src,n,w=262,h=334,sd=3,cy=.5,beach=0):
    """게임에서 찍은 자리를 물감 그림으로: 색을 뭉개 면으로 묶고, 면 가장자리에 물감이 고이고, 종이에 번져 끝난다"""
    im=cv2.imread(src);im=sea(im) if beach else im;ih,iw=im.shape[:2];r=w/h;cw=min(iw,int(ih*r));chh=int(cw/r);y0=int((ih-chh)*cy);x0=(iw-cw)//2;im=cv2.resize(im[y0:y0+chh,x0:x0+cw],(w*S,h*S),interpolation=cv2.INTER_AREA)
    q=cv2.pyrMeanShiftFiltering(im,9,22,maxLevel=2);q=cv2.edgePreservingFilter(q,flags=1,sigma_s=26,sigma_r=.28);g=q.astype(float)[...,::-1]/255;hh,ww=g.shape[:2]
    # 붓이 지난 자리만큼 살짝 어긋나게
    yy,xx=np.mgrid[:hh,:ww].astype(float);dx,dy=nz(hh,ww,5,5,sd)*1.5,nz(hh,ww,5,5,sd+1)*1.5;g=np.dstack([N.map_coordinates(g[...,i],[yy+dy,xx+dx],order=1,mode='reflect') for i in range(3)])
    Lm=g.mean(-1);ed=np.hypot(N.gaussian_gradient_magnitude(g[...,0],1.1),N.gaussian_gradient_magnitude(g[...,2],1.1));g=g*(1-np.clip(ed*2.1,0,.30))[...,None]
    g=g*(1+.02*nz(hh,ww,22,22,sd+2)+.030*nz(hh,ww,1.1,1.1,sd+3))[...,None];g=1-(1-g)*.80;g=g*.86+hx('#FBF3DF')*.14  # 물을 탄 만큼 종이가 비친다
    x,y=xx/S,yy/S;nn=3.6*nz(hh,ww,15*S,15*S,sd+4)+1.7*nz(hh,ww,4.5*S,4.5*S,sd+5)+.7*nz(hh,ww,1.4*S,1.4*S,sd+6);d=rr(x,y,11,10,w-11,h-10,20)+nn;a=sm(1.6,-2.6,d);pool=np.exp(-((d+3.2)/2.2)**2)*.16;g=g*(1-pool)[...,None]
    save(n,g,a,80)
def sprig(w=58,h=20,k=3):
    """장 제목 옆 잎가지: 펜으로 그은 줄기에 그림과 같은 물감 잎. 가장자리에 물감이 고이고 종이 결에 걸려 끊긴다"""
    Hh,Ww=h*k,w*k;y,x=np.mgrid[:Hh,:Ww]/k;n1=nz(Hh,Ww,1.3*k,1.3*k,91);n2=nz(Hh,Ww,.45*k,.45*k,92);x0=x;x,y=x+n1*.16,y+nz(Hh,Ww,1.3*k,1.3*k,93)*.16
    stem=lambda t:10+2.1*np.sin(t/56*5.2+.5)*(t/56);C=np.ones((Hh,Ww,1))*hx('#6B4A2C');A=np.zeros((Hh,Ww))
    for bx,an,ln,wd,cl in((9,-.62,10,2.5,'#86A35C'),(17,.58,10.5,2.6,'#6F9457'),(26,-.66,9.5,2.3,'#93AB62'),(34,.56,8.5,2.1,'#7A9C5A'),(42,-.55,7,1.8,'#9CB16A')):
        dx,dy=x-bx,y-stem(bx);u=(dx*np.cos(an)+dy*np.sin(an))/ln;v=-dx*np.sin(an)+dy*np.cos(an)+1.1*np.sin(np.clip(u,0,1)*3.14)*np.sign(an)*.5;r=wd*np.sin(np.pi*np.clip(u,0,1)**.8)**.85;q=np.where((u>0)&(u<1),np.abs(v)-r,9.)
        a=sm(.22,-.22,q);e=np.exp(-((q+.35)/.4)**2);vein=np.exp(-(v/.28)**2)*sm(.95,.6,u);al=a*np.clip(.60+.10*n1+.28*e+.16*vein,0,1);C=mix(C,a,hx(cl)*np.clip(1-.22*e-.2*vein,0,1)[...,None]);A=A*(1-a)+al
    th=.62*sm(57,20,x0)*sm(0,4,x0)+.16;st=sm(.3,-.2,np.abs(y-stem(x))-th)*(x0>1)*(x0<55);C=mix(C,st,hx('#6B4A2C'));A=np.maximum(A,st*.82)
    save('sprig',C,A*np.clip(1-.16*np.clip(n2,0,2),0,1),90)
def ink(n=128):
    """글씨에 씌우는 잉크 얼룩: 종이 결에 걸려 군데군데 옅다"""
    a=.90+.05*nz(n*2,n*2,9,9,95)-.20*sm(1.1,2.3,nz(n*2,n*2,1.1,1.5,96));save('ink',np.zeros((n*2,n*2,3)),a,80)
if __name__=='__main__':
    book();sprig();ink();[ribbon(n,c,i*7+3) for i,(n,c) in enumerate((('r1','#D9745B'),('r2','#DDA73F'),('r3','#7FA86C'),('r4','#6FA3C0'),('r5','#C48397')))]
    for i,f in enumerate(sys.argv[1:5]):
        n,_,cy=f.partition('@');paint(n,'p%d'%(i+1),sd=10*i+3,cy=float(cy or .5),beach=i==2)
