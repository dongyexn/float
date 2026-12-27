"""시안 그림에서 눈·눈썹·입·홍조·코 그늘을 그대로 떠서 얼굴 판에 놓는다(그리지 않는다)"""
import json,cv2,numpy as np,cairocffi as C,art
K=8;A=cv2.imread('/tmp/w/ref_front.png');A=cv2.bilateralFilter(A,5,9,1.6)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
X0,Y0_,W_,H_=455,300,200,200                                  # 잘라 쓰는 구역
def poly(segs,f):
    sf=C.ImageSurface(C.FORMAT_ARGB32,W_*K,H_*K);c=C.Context(sf);c.scale(K,K);c.translate(-X0,-Y0_);[ (c.new_path(),art.spline(c,s,f),c.set_source_rgba(1,1,1,1),c.fill()) for s in segs];return np.frombuffer(sf.get_data(),np.uint8).reshape(H_*K,W_*K,4)[...,3]/255.
LA=poly([art.LASH],art.E);WI=poly([art.WHITE,art.IRIS],art.E);IR=poly([art.INN],art.E);BR=poly([art.BROW],art.E)
_t=[(107,230),(200,241),(330,250),(460,241),(553,230)];_b=[(553,230),(540,288),(478,338),(330,361),(182,338),(120,288),(107,230)];MO=poly([[_t,_b]],lambda X,Y:(465+X/7-1.6,425+Y/7))
crop=A[Y0_:Y0_+H_,X0:X0+W_];U=np.clip(cv2.resize(crop.astype(np.float32),None,fx=K,fy=K,interpolation=cv2.INTER_LANCZOS4),0,255)
U=np.clip(U+.32*(U-cv2.GaussianBlur(U,(0,0),5)),0,255)        # 키우며 무뎌진 가장자리만 살짝 되살린다
gx,gy=np.meshgrid(X0+(np.arange(W_*K)+.5)/K,Y0_+(np.arange(H_*K)+.5)/K)
el=lambda cx,cy,rx,ry:np.hypot((gx-cx)/rx,(gy-cy)/ry)
feat=((cv2.dilate(np.maximum.reduce([LA,WI,BR,MO]),np.ones((25,25)))>.05)|(el(600,443,36,19)<1)|(el(516,434,14,13)<1)|((gx>545)&(gx<640)&(gy>340)&(gy<375))|(gx>634)).astype(np.uint8)
sm=cv2.resize(feat,(W_,H_),interpolation=cv2.INTER_AREA);sm=(cv2.resize(feat.astype(np.float32),(W_,H_),interpolation=cv2.INTER_AREA)>.02).astype(np.uint8);B=cv2.inpaint(crop,sm,7,cv2.INPAINT_TELEA);B=cv2.GaussianBlur(B,(0,0),5);B=cv2.resize(B.astype(np.float32),None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC)
def lay(op,win,Fm=(32,36,58)):
    """살 위의 것은 살색을 뺀 투명한 색으로(Fm: 그 부위의 가장 진한 색), 눈·이는 불투명하게"""
    _a=np.clip(((B-U)/np.maximum(B-np.array(Fm,float),8)).max(-1),0,1);_a=_a*ss(.03,.08,_a)
    a=_a*win;op=op*(win>0);F=np.clip((U-(1-_a[...,None])*B)/np.maximum(_a[...,None],.02),0,255);al=np.maximum(a,op);col=(F*(a*(1-op))[...,None]+U*op[...,None])/np.maximum(a*(1-op)+op,1e-4)[...,None];return np.dstack([col*al[...,None],al]).astype(np.float32)   # 곱해 둔 색
over=lambda a,b:a+b*(1-a[...,3:])
soft=lambda m,e=2,s=2.2:cv2.GaussianBlur(cv2.erode(m,np.ones((2*e+1,2*e+1))),(0,0),s).astype(np.float32)
_er=np.maximum(LA,WI);_ds=cv2.distanceTransform((_er<.5).astype(np.uint8),2,5)/K;_fr=ss(618,630,gx)*ss(408,402,gy);eyew=(ss(8,5,_ds)*(1-_fr)+ss(.9,.3,_ds)*_fr)*ss(646,644,gx);pass
def _cm():
    sf=C.ImageSurface(C.FORMAT_ARGB32,W_*K,H_*K);c=C.Context(sf);c.scale(K,K);c.translate(-X0,-Y0_);c.set_source_rgba(1,1,1,1)
    for p,w in(([(125,590),(205,505),(320,460),(430,452),(540,460),(640,482),(742,514)],30),([(128,470),(165,408),(225,366),(350,343)],34)):art.taper(c,p,w,art.E,9.);c.fill()
    return cv2.GaussianBlur(np.frombuffer(sf.get_data(),np.uint8).reshape(H_*K,W_*K,4)[...,3].astype(np.float32)/255,(0,0),3)
crw=_cm()*ss(620,606,gx)
low=ss(431,428,gy)
EYE=lay(np.maximum(soft(WI),soft(LA,3,3.)),eyew*low);EYE=over(EYE,lay(LA*0,crw*(1-LA)*ss(0,1.2,_ds),(78,104,172)));
# 왼눈: 뒤집되 눈동자 안(빛점)은 뒤집지 않는다
IC=535+430/9;_ic=int(round((IC-X0)*K));fl=lambda M:cv2.warpAffine(M,np.float32([[-1,0,2*_ic],[0,1,0]]),(W_*K,H_*K))
_hl=ss(1.,.72,np.hypot((gx-598.4)/8.2,(gy-410.4)/6.))[...,None].astype(np.float32);EYL=fl(EYE*(1-_hl)+fl(EYE)*_hl);_m=soft(np.minimum(IR,fl(IR.astype(np.float32)))*(1-np.maximum(LA,fl(LA.astype(np.float32)))),3,2.5)[...,None];EYL=EYL*(1-_m)+EYE*_m
BRW=lay(soft(BR,1,3.),ss(4,1.5,cv2.distanceTransform((BR<.5).astype(np.uint8),2,5)/K)*ss(637,634,gx))
def blush():
    r=np.hypot((gx-599)/27,(gy-443)/18);g=.42*(1-np.clip(r,0,1)**2)**2;v=poly([],art.E) if 0 else None
    sf=C.ImageSurface(C.FORMAT_ARGB32,W_*K,H_*K);c=C.Context(sf);c.scale(K,K);c.translate(-X0,-Y0_);c.set_source_rgba(1,1,1,1)
    for p,q in(((780,182),(835,78)),((843,195),(908,67)),((905,195),(970,73)),((972,193),(1035,70)),((1040,185),(1085,94))):art.taper(c,[p,((p[0]+q[0])/2,(p[1]+q[1])/2),q],9,art.M_,7.);c.fill()
    h=cv2.GaussianBlur(np.frombuffer(sf.get_data(),np.uint8).reshape(H_*K,W_*K,4)[...,3].astype(np.float32)/255,(0,0),3.0)*.46;al=h+g*(1-h);col=np.array([112,122,222.])*h[...,None]+np.array([140,152,240.])*(g*(1-h))[...,None];return np.dstack([col,al]).astype(np.float32)
BLU=blush()
MOU=lay(soft(MO,5,3.),ss(4.5,1.5,cv2.distanceTransform((MO<.5).astype(np.uint8),2,5)/K),(50,62,140))
NOS=lay(BR*0,ss(1.,.35,el(516,435,13,12)),(100,130,195))
def place(cv,M,pc,wc,k,mir=0,W=2048,H=1536):
    """그림 px → 얼굴 판. pc 그림 중심, wc 세계 (x,y), k 배율"""
    sx=.0024*k/.8*W/K;sy=.0025*k/.6*H/K;cx=(pc[0]-X0)*K;cy=(pc[1]-Y0_)*K;tx=(.5+wc[0]/.8)*W;ty=(1-(wc[1]-.55)/.6)*H;s=-1 if mir else 1
    im=cv2.warpAffine(M,np.float32([[s*sx,0,tx-s*sx*cx],[0,sy,ty-sy*cy]]),(W,H),flags=cv2.INTER_AREA if sx<1 else cv2.INTER_LINEAR);return im+cv*(1-im[...,3:])
PL=dict(eye=(.219,.848,1.06),brow=(.212,1.022,1.08),blush=(.226,.722,1.06),mouth=(.0,.667,1.06),nose=(0,.737,1.0))
LG=[0,25,40,60,80,105,130,160,190,215,240,255];LO=[49,56,66,85,116,148,181,205,222,233,240,244]
def tex(brow=None,mo=1,P=None,cal=None):
    P=P or PL;cv=np.zeros((1536,2048,4),np.float32)
    if mo:cv=place(cv,MOU,(513,466),P['mouth'][:2],P['mouth'][2])
    else:
        s=np.zeros_like(MOU);sf=C.ImageSurface(C.FORMAT_ARGB32,W_*K,H_*K);c=C.Context(sf);c.scale(K,K);c.translate(-X0,-Y0_);art.taper(c,[(484,459),(492,465.5),(502,469),(513,470),(524,469),(534,465.5),(542,459)],2.0,lambda x,y:(x,y),1);c.set_source_rgba(1,1,1,1);c.fill();a=cv2.GaussianBlur(np.frombuffer(sf.get_data(),np.uint8).reshape(H_*K,W_*K,4)[...,3].astype(np.float32)/255,(0,0),3)*.95;s=np.dstack([np.full_like(a,64)*a,np.full_like(a,84)*a,np.full_like(a,146)*a,a]);cv=place(cv,s,(513,466),P['mouth'][:2],P['mouth'][2])
    cv=place(cv,NOS,(516,434),P['nose'][:2],P['nose'][2])
    for m in(0,1):
        s=-1 if m else 1;f=lambda k:(s*P[k][0],P[k][1]);cv=place(cv,BLU,(599,443),f('blush'),P['blush'][2])
        b=BRW
        if brow:b=BRW.copy();b[...,:3]*=np.array(brow,np.float32)
        cv=place(cv,b,(593,325),f('brow'),P['brow'][2],m)
        if m:ex=2*IC-595.5;cv=place(cv,EYL,(ex,393),f('eye'),P['eye'][2])
        else:cv=place(cv,EYE,(595.5,393),f('eye'),P['eye'][2])
    al=cv[...,3:];col=np.where(al>.004,cv[...,:3]/np.maximum(al,.004),170);J=json.load(open('/tmp/w/cal3.json')) if cal is None else None
    if J:col=np.dstack([np.interp(np.clip(col[...,i],0,255),J['bgr'][i],J['g']) for i in range(3)])
    else:col=np.interp(np.clip(col,0,255),*cal)
    return np.dstack([col,np.clip(al,0,1)*255]).round().astype(np.uint8)
if __name__=='__main__':
    t=tex(cal=([0,255],[0,255]));a=t[...,3:]/255.;v=t[...,:3]*a+np.array([190,212,232.])*(1-a);cv2.imwrite('t3.png',v[150:1400,150:1900].astype(np.uint8))
