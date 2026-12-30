"""우리 머리를 같은 자로 다시 잰다: pets2.json의 머리(귀 뺌)를 옆에서 본 윤곽 → 스톱(콧등과 이마 사이 가장 오목한 자리)·코끝·뒤통수 → 주둥이/두개, 스톱 각. python3 compare.py <measure 사진폴더> <렌더 폴더|-> <나올그림>"""
import cv2,numpy as np,sys,json,base64,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from measure import T,cut,line,A
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/..');from bake import anat,BREED
for k_ in BREED:BREED[k_]['_n']=k_
D=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/../pets2.json'));b=lambda s,t:np.frombuffer(base64.b64decode(s),t)
R,o=sys.argv[1],sys.argv[2]
def ours(n,Z=900):
    d=D[n];P=b(d['p'],'<u2').reshape(-1,3)/16383-1;I=b(d['i'],'u1').reshape(-1,4);W=b(d['w'],'u1').reshape(-1,4)/255;Q=b(d['t'],'<u2').reshape(-1,3);h=np.where(I==2,W,0).sum(1)
    hc=A(d['J']['_hc']);k=h[Q].min(1)>.55;p=lambda q:np.int32(np.c_[(q[:,2]-hc[2]+.5)*Z,(-(q[:,1]-hc[1])+.42)*Z]);m=np.zeros((int(Z*.84),int(Z*1.1)),np.uint8);u=p(P)
    for t in Q[k]:cv2.fillConvexPoly(m,u[t],1)
    c=max(cv2.findContours(m,0,1)[0],key=len)[:,0].astype(float);S0=np.interp(0,[0,1],[0,1]);N=c[c[:,0].argmax()]
    # 윗선만: 코끝에서 정수리까지, x마다 가장 위
    top=c[c[:,1].argmin()];xs=np.arange(int(top[0]),int(N[0])-int(.02*Z));y=A([np.argmax(m[:,x]) for x in xs],float)
    y=np.convolve(np.pad(y,12,'edge'),np.ones(25)/25,'valid');q=np.c_[xs,y];d1=np.unwrap(np.arctan2(np.gradient(y),1.));g=np.gradient(np.convolve(np.pad(d1,15,'edge'),np.ones(31)/31,'valid'));K=anat(BREED[n]);x0=(K['S'][2]+.5)*Z;k=abs(xs-x0)<.055*Z;S=q[np.where(k,g,9).argmin()]
    O=c[c[:,0].argmin()];O=A([O[0],S[1]+.02*Z]);bn=(q[:,0]>S[0]+12)&(q[:,0]<N[0]-.035*Z);fn=(q[:,0]<S[0]-6)&(q[:,1]>S[1]-.16*Z)
    f=lambda z:cv2.fitLine(z.astype(np.float32),cv2.DIST_HUBER,0,.01,.01).ravel()[:2] if len(z)>5 else A([1,0.])
    br,fo=f(q[bn]),f(q[fn]);br=br*np.sign(br[0]);fo=fo*np.sign(-fo[1]);st=np.degrees(np.arccos(np.clip(-br@fo,-1,1)));mu=np.linalg.norm(N-S);cr=np.linalg.norm(S-O)
    v=np.full((*m.shape,3),245,np.uint8);v[m>0]=(214,205,196);cv2.drawContours(v,[c.astype(np.int32)[:,None]],-1,(60,60,60),3);cv2.line(v,np.int32(S),np.int32(S+br*mu),(80,80,255),5);cv2.line(v,np.int32(S),np.int32(S+fo*cr*.45),(80,80,255),5)
    for z in(S,N,O):cv2.circle(v,np.int32(z),9,(255,120,40),-1)
    return v,mu/cr,st
def real(n):
    I=cv2.imread(f'{R}/{n}.jpg');t=T[n];p={k:A(v,float) for k,v in t.items() if v};flip=p['N'][0]<p['O'][0];cr=np.linalg.norm(p['S']-p['O']);mu=np.linalg.norm(p['N']-p['S']);ang=np.degrees(np.arctan2(*(p['N']-p['S'])[::-1]))
    fo=(p.get('H',p['S']+(p['C']-p['S'])*.55)-p['S']);fo/=np.linalg.norm(fo);br=(p['N']-p['S'])/mu;st=np.degrees(np.arccos(np.clip(-br@fo,-1,1)))
    # 콧등이 오른쪽 아래 20도를 보게 돌리고, 두개 길이를 우리 것과 같게
    for z in('S','N','O'):cv2.circle(I,np.int32(p[z]),max(3,int(cr*.018)),(255,120,40),-1)
    cv2.line(I,np.int32(p['S']),np.int32(p['N']),(80,80,255),max(2,int(cr*.012)));cv2.line(I,np.int32(p['S']),np.int32(p['S']+fo*cr*.45),(80,80,255),max(2,int(cr*.012)))
    M=np.eye(3)
    if flip:M=A([[-1,0,I.shape[1]],[0,1,0],[0,0,1.]]);
    s_=(M@np.r_[p['S'],1])[:2];n_=(M@np.r_[p['N'],1])[:2];a=np.degrees(np.arctan2(n_[1]-s_[1],n_[0]-s_[0]));sc=430/cr;G=np.vstack([cv2.getRotationMatrix2D(tuple(map(float,s_)),a-18,sc),[0,0,1]]);G[:2,2]+=A([640,370])-s_;return cv2.warpPerspective(I,G@M,(990,756),borderValue=(30,30,30)),mu/cr,st
L=[('shiba','shiba','시바견'),('jindo','jindo','진돗개'),('husky','husky','허스키'),('golden','golden','리트리버'),('corgi','corgi','코기'),('dachs','dachs','닥스훈트'),('sk_poodle','poodle','푸들'),('sk_bull','bull','불독'),('siam','siam','샴'),('tabby','kshort','코숏'),('persian','persian','페르시안')]
from PIL import Image,ImageDraw,ImageFont
import glob
F=[f for f in glob.glob('/usr/share/fonts/**/*',recursive=True) if ('CJK' in f or 'Nanum' in f) and f[-4:] in('.ttc','.ttf','.otf')];ft=ImageFont.truetype(F[0],21) if F else None;S=[]
for r,n,k in L:
    a,m1,s1=real(r);b_,m2,s2=ours(n);print(f'{n:8s} 실제 주둥이/두개 {m1:.2f} 스톱 {s1:.0f} → 우리 {m2:.2f} 스톱 {s2:.0f} (줄임 ×{m2/m1:.2f})')
    a,b_=[cv2.resize(x,(330,252),interpolation=cv2.INTER_AREA) for x in(a,b_)];z=np.vstack([np.hstack([a,b_]),np.full((36,660,3),245,np.uint8)]);im=Image.fromarray(z[...,::-1]);ImageDraw.Draw(im).text((8,256),f'{k}  실제 {m1:.2f} / {s1:.0f}°  →  우리 {m2:.2f} / {s2:.0f}°',fill=(40,40,40),font=ft);S.append(np.array(im)[...,::-1])
while len(S)%3:S.append(S[0]*0+245)
cv2.imwrite(o,np.vstack([np.hstack(S[i:i+3]) for i in range(0,len(S),3)]))
