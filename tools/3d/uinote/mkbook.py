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
    h,e=leather();d=rr(X,Y,1.5,1.5,W0-1.5,H0-1.5,17);b=np.clip(-d,0,None);dome=7*np.sqrt(np.clip(1-(1-np.clip(b/6,0,1))**2,0,1))*S
    c=hx('#56795F')*np.ones((H,W,1))*(1-.13*(1-np.clip(e/2.2,0,1))+.04*nz(H,W,30,30,5))[...,None];c=c*np.clip(light(h*.95+dome*.55,.62,.56),.3,1.5)[...,None]
    # 책등: 가운데 둥근 골 두 줄
    for s in(-1,1):c=c*(1-.38*np.exp(-((X-CX-s*13)/2.4)**2)+.16*np.exp(-((X-CX-s*9)/2.6)**2))[...,None]
    # 실땀: 천 겉에 볼록 얹힌 한 땀씩
    th=np.where((Y<30)|(Y>H0-30),X,Y)%9;st=sm(1.15,.6,np.abs(b-5.6))*sm(0,1.1,th)*sm(6.6,5.5,th);c=c*(1-.35*np.exp(-((b-6.6)/1.2)**2)*(1-st))[...,None];c=mix(c,st*.92,hx('#E5D5A4')*(1.06-.12*np.abs(b-5.2))[...,None])
    sd=np.exp(-np.clip(pg(13,0),0,None)/5)*.5;c=c*(1-sd)[...,None]
    # 쌓인 책장: 낱장 끝이 옆과 아래로 계단처럼
    for i in range(9):
        k=sm(.35,-.35,pg(13+i*1.15,i*1.35));t=hx('#C4AE82') if i%2==0 else hx('#F1E5C6');c=mix(c,k,t*(1+.05*nz(H,W,2,30,60+i))[...,None])
    d=pg(23.5,12.5);k=sm(.5,-.5,d);P=page();c=mix(c,k,P);save('book',c,sm(.6,-.6,rr(X,Y,1.5,1.5,W0-1.5,H0-1.5,17)))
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
# 지도 이름표 둘(2027-01-01 사용자가 준 옛 게임 지도 사진의 짜임): 작은 것 = 왼쪽이 말리고 오른쪽 끝이 접혀 내려간 물결 띠, 큰 것 = 위아래가 봉에 감긴 두루마리. 색·무늬는 우리 것
Q=6;OUT=3
def done(n,c,a,sh=.42):
    """먹선은 이미 그렸고, 그림자를 깔고 줄여 저장"""
    k=N.gaussian_filter(np.roll(a,(int(1.9*Q),int(1.1*Q)),(0,1)),1.5*Q)*sh*(1-a);A=a+k;c=np.where(A[...,None]>0,(c*a[...,None]+hx('#2E2110')*k[...,None])/np.maximum(A,1e-4)[...,None],c)
    P=np.dstack([c*A[...,None],A]);r=OUT/Q;P=cv2.resize(P,None,fx=r,fy=r,interpolation=cv2.INTER_AREA);A=P[...,3];save(n,np.where(A[...,None]>0,P[...,:3]/np.maximum(A,1e-4)[...,None],0),A,90)
def parch(h,w,sd):
    c=hx('#F0DEB0')*np.ones((h,w,1));t=nz(h,w,5*Q,7*Q,sd);c=mix(c,np.clip(t-.2,0,1.6)*.20,hx('#C9AC78'));return c*(1+.012*nz(h,w,Q*.35,Q*.35,sd+1))[...,None]
INK=hx('#4A3022')
def tag(n,w,h=29,tr='#2B72AE',sd=5):
    P=6;W_,H_=(w+2*P)*Q,(h+2*P+4)*Q;y,x=np.mgrid[:H_,:W_].astype(float);x=x/Q-P;y=y/Q-P;hh=9.3;u=np.clip((x-5)/(w-5),0,1);c=parch(H_,W_,sd);a=np.zeros((H_,W_));b=hx(tr)
    wv=lambda u:-2.5*np.sin(np.pi*np.clip(u*1.12,0,1.12))+5.4*np.clip((u-.70)/.30,0,1)**2.1;mid=h/2+1.2+wv(u);du=(wv(u+.01)-wv(u-.01))/.02
    # 접혀 내려간 오른쪽 꼬리(띠 뒤)
    def put(d,col,line=.95):
        nonlocal c,a
        k=sm(.12,-.12,d);e=sm(line+.15,line-.15,-d)*k;c=c*(1-k[...,None])+col*k[...,None];c=mix(c,e*.92,INK);a=np.maximum(a,k)
    q=np.hypot((x-(w-3.6))/3.6,(y-(mid+hh+1.2))/3.1);put((q-1)*3,b*(.62+.3*np.clip(1-q,0,1))[...,None]*np.ones(3))
    d=np.maximum(np.abs(y-mid)-hh,np.maximum(3-x,x-w));e=hh-np.abs(y-mid);sl=np.clip(1.02-du*.021,.66,1.10)*(1-.14*sm(.78,1,u))*(1-.30*np.exp(-np.clip(x-8,0,None)/3.2));col=c*sl[...,None]
    t=sm(2.9,2.3,e);col=mix(col,t,b*(1.0+.35*np.exp(-((e-1.9)/.6)**2))[...,None]*sl[...,None]);col=mix(col,np.exp(-((e-2.9)/.35)**2)*.5,INK);put(d,col)
    # 왼쪽 말림: 세운 두루마리
    m0=h/2+1.2+wv(0.)-.6;r=4.1;X0=4.4;q=(x-X0)/r;n_=np.sqrt(np.clip(1-q*q,0,1));L=.52+.56*np.clip(n_*.75-q*.48,0,1.1);d=np.maximum((np.abs(q)-1)*r,np.abs(y-m0)-hh-2.3);e=hh+2.3-np.abs(y-m0);cc=parch(H_,W_,sd+3)*L[...,None]*1.04;cc=mix(cc,sm(2.9,2.3,e),b*(L*1.15)[...,None]);cc=mix(cc,np.exp(-((e-2.9)/.35)**2)*.45,INK);put(d,cc)
    o=np.hypot((x-X0)/r,(y-(m0-hh-2.2))/1.9);put((o-1)*1.9,b*(.55+.35*(np.abs(o-.55)<.16))[...,None]*np.ones(3),.55);done(n,c,a)
def scroll(n,w=134,h=86,tr='#D2614A',sd=21):
    P=6;W_,H_=(w+2*P)*Q,(h+2*P)*Q;y,x=np.mgrid[:H_,:W_].astype(float);x=x/Q-P;y=y/Q-P;c=parch(H_,W_,sd);a=np.zeros((H_,W_));b=hx(tr);R=7.6
    def put(d,col,line=.95):
        nonlocal c,a
        k=sm(.12,-.12,d);e=sm(line+.15,line-.15,-d)*k;c=c*(1-k[...,None])+col*k[...,None];c=mix(c,e*.92,INK);a=np.maximum(a,k)
    # 몸: 옆선은 붉은 단, 군데군데 해진 자리, 안쪽에 가는 점선
    rag=.35*nz(H_,W_,2.2*Q,40*Q,sd+5);nick=sum(1.7*np.exp(-((y-yy)/.9)**2) for yy in(h*.33,h*.70));sd_=np.minimum(x-8,w-8-x)+rag-nick*np.where(x<w/2,1,.7);d=np.maximum(-sd_,np.maximum(R-y,y-(h-R)));e=np.clip(sd_,0,None)
    s=1-.34*np.exp(-np.clip(y-2*R,0,None)/3.6)-.10*np.exp(-np.clip(h-2*R-y,0,None)/3)-.07*np.exp(-e/9);col=c*s[...,None];col=mix(col,sm(4.1,3.6,e),b*(s*(1+.05*nz(H_,W_,Q,Q,sd+6)))[...,None]);col=mix(col,np.exp(-((e-4.1)/.35)**2)*.7,INK);col=mix(col,np.exp(-((e-6.3)/.28)**2)*((y%3.2)<2.1)*.5,INK);put(d,col)
    for cy in(R+.3,h-R-.3):
        q=(y-cy)/R;n_=np.sqrt(np.clip(1-q*q,0,1));L=.50+.58*np.clip(n_*.74-q*.52,0,1.1)
        for sx in(-1,1):   # 나무 봉 머리: 둥근 마디 둘
            for ex,rx,ry,k in((2.9,3.0,R*.98,1.),(1.2,2.0,R*.62,1.12)):
                cx=ex if sx<0 else w-ex;o=np.hypot((x-cx)/rx,(y-cy)/ry);put((o-1)*rx,hx('#A8713A')*k*(.55+.62*np.clip(1-o*.55-q*.42,0,1))[...,None]*np.ones(3),.7)
        d=np.maximum((np.abs(q)-1)*R,np.maximum(4.2-x,x-(w-4.2)));e=np.minimum(x-4.2,w-4.2-x);cc=parch(H_,W_,sd+int(cy))*L[...,None]*1.05;cc=mix(cc,sm(4.0,3.5,e),b*(L*1.1)[...,None]);cc=mix(cc,np.exp(-((e-4)/.35)**2)*.7,INK);cc=mix(cc,np.exp(-((e-6.1)/.28)**2)*((y%3)<2)*.45,INK);put(d,cc)
    done(n,c,a)
if __name__=='__main__':
    scroll('sc');tag('t1',56);tag('t2',74,sd=9);tag('t3',102,sd=13)
    book();[ribbon(n,c,i*7+3) for i,(n,c) in enumerate((('r1','#D9745B'),('r2','#DDA73F'),('r3','#7FA86C'),('r4','#6FA3C0'),('r5','#C48397')))]
    for i,f in enumerate(sys.argv[1:5]):
        n,_,cy=f.partition('@');paint(n,'p%d'%(i+1),sd=10*i+3,cy=float(cy or .5),beach=i==2)
