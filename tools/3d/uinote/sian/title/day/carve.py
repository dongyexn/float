# 팻말 글자: 베이글 팻 원으로 찍은 모양 → 거리장 → 로고처럼 부푼 글자(투명 덧그림)
import re,base64,io,numpy as np,cv2
from scipy.ndimage import distance_transform_edt as edt
from PIL import Image
from playwright.sync_api import sync_playwright
U='/home/claude/float/tools/3d/uinote/';O=U+'title/'
F=base64.b64encode(open(O+'bagel.woff2','rb').read()).decode()
S=5;WW=440;HH=WW/.8776/1.6333*.3733
# 단추 글자. 늘리면 여기에 더하고 다시 굽는다(title.html의 plank가 t_이름을 부른다)
J=[('first','첫 섬으로',60),('home','내 섬으로',60),('in','출발!',64),('make','섬 띄우기',60)]
rng=np.random.default_rng(7)
def noise(h,w,sx,sy):
    n=cv2.resize(rng.random((max(2,int(h/sy)),max(2,int(w/sx)))).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);return np.clip(n,0,1)
def over(D,c,a):# D: 미리 곱한 RGBA
    a=a[...,None];D[...,:3]=np.array(c,np.float32)/255*a+D[...,:3]*(1-a);D[...,3:]=a+D[...,3:]*(1-a)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);g=b.new_page(viewport={'width':460,'height':160},device_scale_factor=S)
    for n,t,fs in J:
        w,h=WW,HH;g.set_content(f"""<style>@font-face{{font-family:M;src:url(data:font/woff2;base64,{F})}}body{{margin:0;background:#000}}.x{{position:absolute;left:0;top:0;width:{w}px;height:{h-9}px;display:flex;align-items:center;justify-content:center;font:400 {fs}px M;color:#fff;letter-spacing:.03em;white-space:nowrap}}i{{font-style:normal;display:inline-block}}</style><div class=x>{''.join('<i>&nbsp;</i>' if c==' ' else f'<i style="transform:translateY({dy}px) rotate({r}deg)">{c}</i>' for c,dy,r in zip(t,(1.2,-1.4,1,-1,1.4),(-2.2,1.6,-1.2,2,-1.4)))}</div>""");g.evaluate('document.fonts.ready');g.wait_for_timeout(250)
        im=cv2.imdecode(np.frombuffer(g.screenshot(clip=dict(x=0,y=0,width=int(w),height=int(h))),np.uint8),0).astype(np.float32)/255;H,W=im.shape
        im=np.clip((cv2.GaussianBlur(im,(0,0),2.4)-.5)*2.6+.5,0,1)
        # 로고처럼 부푼 글자: 거리장 → 둥근 배, 로고와 같은 위쪽 빛
        d=edt(im>.5).astype(np.float32);R=5.2*S;q=np.clip(d/R,0,1);z=np.sqrt(np.clip(1-(1-q)**2,0,1))*R*.82;z=cv2.GaussianBlur(z,(0,0),2.2)
        gx=cv2.Sobel(z,cv2.CV_32F,1,0,ksize=3)/8;gy=cv2.Sobel(z,cv2.CV_32F,0,1,ksize=3)/8;N=np.dstack([-gx,-gy,np.ones_like(gx)]);N/=np.linalg.norm(N,axis=2,keepdims=True);L=np.array([-.30,-.72,.62]);sh=N@L;up=-N[...,1]
        mv=lambda m,x,y:cv2.warpAffine(m,np.float32([[1,0,x],[0,1,y]]),(W,H));bl=lambda m,s:cv2.GaussianBlur(m,(0,0),s*S)
        D=np.zeros((H,W,4),np.float32);over(D,(74,42,22),np.clip(bl(mv(im,1.0*S,3.4*S),2.0)*.80,0,1));over(D,(74,42,22),np.clip(bl(mv(im,.3*S,1.1*S),.7)*.75,0,1))# 널에 지는 그늘
        t_=np.clip((sh-.10)/.82,0,1)[...,None];col=np.array([224,204,188])*(1-t_)+np.array([255,253,247])*t_;a=im[...,None];D[...,:3]=col.astype(np.float32)/255*a+D[...,:3]*(1-a);D[...,3:]=a+D[...,3:]*(1-a)
        pm=cv2.resize(D,(1100,round(1100*H/W)),interpolation=cv2.INTER_AREA);a=pm[...,3:];o=np.dstack([pm[...,:3]/np.maximum(a,1e-4),a]);Image.fromarray((np.clip(o,0,1)*255).round().astype(np.uint8)).save(O+f't_{n}.webp',quality=92,method=6)
