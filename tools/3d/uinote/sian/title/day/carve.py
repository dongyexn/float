# 팻말 글자 새기기: 게임 글꼴로 찍은 모양 → 거리장 → 둥근 홈의 빛·그늘 → 물감이 나뭇결 따라 닳은 덧그림(투명)
import re,base64,io,numpy as np,cv2
from scipy.ndimage import distance_transform_edt as edt
from PIL import Image
from playwright.sync_api import sync_playwright
U='/home/claude/float/tools/3d/uinote/';O=U+'title/';T=open(O+'title.html',encoding='utf-8').read()
IC=dict(re.findall(r"(\w+):'(<.*?)'(?:,|\})",re.search(r"IC=\{(.*?\})",T,re.S)[1]))
F=base64.b64encode(open(U+'MisoB.woff2','rb').read()).decode()
def box(p,w):return w/p[2]/p[4]*p[3]
M=[.0612,.236,.8776,.6292,2.7528];A=[.1304,.1591,.7391,.7045,1.0455];S=5
J=[('start','go','시작하기',1),('cont','go','이어하기',1),('in','go','들어가기',1),('make','add','만들기',1),('isl','isl','섬 고르기',0),('me','me','내 캐릭터',0),('set','set','설정',0)]
rng=np.random.default_rng(7)
def noise(h,w,sx,sy):
    n=cv2.resize(rng.random((max(2,int(h/sy)),max(2,int(w/sx)))).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);return np.clip(n,0,1)
def over(D,c,a):# D: 미리 곱한 RGBA
    a=a[...,None];D[...,:3]=np.array(c,np.float32)/255*a+D[...,:3]*(1-a);D[...,3:]=a+D[...,3:]*(1-a)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);g=b.new_page(viewport={'width':460,'height':160},device_scale_factor=S)
    for n,ic,t,big in J:
        w=440 if big else 122.7;h=box(M if big else A,w);fs=47 if big else 20.5
        g.set_content(f'''<style>@font-face{{font-family:M;src:url(data:font/woff2;base64,{F})}}body{{margin:0;background:#000}}.x{{position:absolute;left:0;top:0;width:{w}px;height:{h*(1.0 if big else .74)}px;display:flex;align-items:center;justify-content:center;gap:{'.42em' if big else '.18em'};flex-direction:{'row' if big else 'column'};font:400 {fs}px M;color:#fff;fill:#fff;white-space:nowrap}}svg{{width:{'1.05em' if big else '1.9em'};height:{'1.05em' if big else '1.9em'};overflow:visible;flex:none}}</style><div class=x><svg viewBox="0 0 48 48" fill="#fff" color="#fff">{IC[ic]}</svg><span>{t}</span></div>''');g.evaluate('document.fonts.ready');g.wait_for_timeout(250)
        im=cv2.imdecode(np.frombuffer(g.screenshot(clip=dict(x=0,y=0,width=int(w),height=int(h))),np.uint8),0).astype(np.float32)/255;H,W=im.shape
        im=np.clip((cv2.GaussianBlur(im,(0,0),2.2 if big else 1.4)-.5)*2.6+.5,0,1)# 모서리를 둥글게
        d=edt(im>.5).astype(np.float32);bv=(2.4 if big else 1.7)*S;q=np.clip(d/bv,0,1);dep=(1-(1-q)**2)*bv*.62;dep=cv2.GaussianBlur(dep,(0,0),1.6)
        gx=cv2.Sobel(dep,cv2.CV_32F,1,0,ksize=3)/8;gy=cv2.Sobel(dep,cv2.CV_32F,0,1,ksize=3)/8;N=np.dstack([gx,gy,np.ones_like(gx)]);N/=np.linalg.norm(N,axis=2,keepdims=True);L=np.array([-.38,-.66,.65]);sh=N@L-L[2]
        k=S*(.72 if big else .55);mv=lambda m,x,y:cv2.warpAffine(m,np.float32([[1,0,x],[0,1,y]]),(W,H))
        cast=im*(1-cv2.GaussianBlur(mv(im,1.6*k,3.0*k),(0,0),1.5*k))
        gr=noise(H,W,70*S/5*3,2.2*S)*.6+noise(H,W,30*S,1.1*S)*.4;wear=np.clip((gr-.60)/.2,0,1)*(.10 if big else .22)+np.clip((noise(H,W,9*S,3*S)-.78)/.1,0,1)*np.clip(1-d/(1.6*k*1.4),0,1)*(.12 if big else .35)
        D=np.zeros((H,W,4),np.float32);rim=np.clip(cv2.GaussianBlur(mv(im,.55*k,1.35*k),(0,0),.55*k)-im,0,1);over(D,(255,246,226),rim*(.42 if big else .80));rt=np.clip(cv2.GaussianBlur(mv(im,-.4*k,-1.0*k),(0,0),.6*k)-im,0,1);over(D,(70,42,24),rt*(.34 if big else .22))
        over(D,(255,244,221) if big else (122,84,58),im*((.95 if big else .86)-wear))
        over(D,(92,56,32) if big else (58,34,18),np.clip(-sh*(1.0 if big else .9),0,.62)*im);over(D,(255,255,250) if big else (214,176,138),np.clip(sh*(.9 if big else .75),0,.55)*im);over(D,(78,44,22) if big else (52,30,16),cast*(.50 if big else .42))
        a=D[...,3:];o=np.dstack([D[...,:3]/np.maximum(a,1e-4),a]);ow=1100 if big else 420
        pm=np.dstack([D[...,:3],a]);pm=cv2.resize(pm,(ow,round(ow*H/W)),interpolation=cv2.INTER_AREA);a=pm[...,3:];o=np.dstack([pm[...,:3]/np.maximum(a,1e-4),a]);Image.fromarray((np.clip(o,0,1)*255).round().astype(np.uint8)).save(O+f't_{n}.webp',quality=92,method=6)
