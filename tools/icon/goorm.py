# 앱 아이콘·파비콘(2026-12-29 사용자 확정: 3-2 '구름이 꽉 차게'). 게임의 구름이(uinote/cloud3d.js)를 맑은 빛으로 찍어 icons/에 굽는다.
# python3 tools/icon/goorm.py <three@0.160이 든 node_modules 폴더>   (playwright·opencv·scipy 필요)
# 둥근 모서리·유리 테두리는 폰이 입히므로 그리지 않는다. 파비콘만 스스로 둥글고, 작아도 읽히게 눈을 1.4배로 키운다.
import sys,os,base64,tempfile,threading,functools,http.server,shutil
import cv2,numpy as np
from scipy.ndimage import gaussian_filter as gf
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));U=os.path.join(R,'tools/3d/uinote');W=tempfile.mkdtemp()
def sub(s,a,b):
    assert s.count(a)==1,(s.count(a),a);return s.replace(a,b)
s=open(os.path.join(U,'cloud3d.js'),encoding='utf-8').read()
s=sub(s,"mix('#ffffff','#8cc2e5');add(o,skin(sd,[0,0,0],(x,y,z,a)=>wt(a)))","mix('#ffffff','#74bfff');add(o,skin(sd,[0,0,0],(x,y,z,a)=>wt(.6*a)))")   # 오목한 곳: 회색 얼룩 대신 옅은 하늘색
s=sub(s,'return {dry:','window.__H={o,cm,hl,dl,bl,parse,paintAll,Q0,lev,acc,accOf,eye};\nreturn {dry:')
open(W+'/cloud.js','w',encoding='utf-8').write(s);shutil.copy(os.path.join(U,'skyobj.js'),W);shutil.copy(os.path.join(sys.argv[1],'three/build/three.module.js'),W)
open(W+'/p.html','w').write('''<!doctype html><script type="importmap">{"imports":{"three":"./three.module.js"}}</script><script src="skyobj.js"></script><script src="cloud.js"></script><script type="module">
import * as THREE from 'three';
window.shot=ek=>{const r=new THREE.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});r.setSize(2048,2048);r.setPixelRatio(1);window.__CLD(THREE);
 const H=window.__H,a=H.parse('0clear3'),q=H.Q0(),L=H.lev(a);q.e='open';L.sun=0;for(const x of H.o.hatK)H.o.hat(x,0,0,0);H.acc(0,H.accOf(a),q);
 H.cm.position.set(0,.15,7.4);H.cm.lookAt(0,0,0);H.hl.groundColor.set('#cfe8ff');H.dl.intensity=1.15;H.bl.intensity=.4;
 H.o.G.traverse(m=>{const c=m.material;if(c&&c.color&&c.color.getHexString()==='ff9f94'){c.color.set('#ff8f96');c.opacity=1;c.emissive.set('#ff7f8a');c.emissiveIntensity=.35;}});
 H.paintAll({render:(s,k)=>{H.hl.intensity=2.45;for(const e of H.eye)e.scale.setScalar(ek);r.render(s,k);}},q,0,0,L,a,a,0);return r.domElement.toDataURL();};window.ok=1;</script>''')
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=W));threading.Thread(target=sv.serve_forever,daemon=True).start()
def shot(ek):
    g=b.new_page();g.goto('http://127.0.0.1:%d/p.html'%sv.server_port);g.wait_for_function('window.ok');d=g.evaluate('k=>shot(k)',ek);g.close()
    return cv2.imdecode(np.frombuffer(base64.b64decode(d.split(',')[1]),np.uint8),-1).astype(np.float32)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);G,GF=shot(1),shot(1.4);b.close()
sv.shutdown();shutil.rmtree(W)
N=1024;hx=lambda h:np.array([int(h[i:i+2],16) for i in(5,3,1)],float)
bg=lambda a,c:np.repeat((hx(a)+(hx(c)-hx(a))*np.linspace(0,1,N)[:,None])[:,None],N,1)
def seat(i,w,cy,B,sh):# 구름 폭 w, 가운데 (512,cy)
    a=i[...,3:]/255;pm=np.dstack([i[...,:3]*a,a]);ys,xs=np.where(a[...,0]>.5);k=w/(xs.max()-xs.min())
    if k<1:pm=gf(pm,(.32/k,.32/k,0))
    pm=cv2.warpAffine(pm,np.float32([[k,0,512-k*(xs.max()+xs.min())/2],[0,k,cy-k*(ys.max()+ys.min())/2]]),(N,N));A=np.clip(pm[...,3],0,1)
    q=np.roll(A,26,0);q[:26]=0;q=(gf(q,26)*sh)[...,None];return np.clip((B*(1-q)+hx('#1558B8')*q)*(1-A[...,None])+pm[...,:3],0,255)
def rnd(i,s):
    v=np.abs((np.arange(N)+.5)/512-1);X,Y=np.meshgrid(v,v);m=((X**4.6+Y**4.6)<=1).astype(np.float32);p=cv2.resize(np.dstack([i*m[...,None],m]).astype(np.float32),(s,s),interpolation=cv2.INTER_AREA);a=p[...,3:]
    return np.dstack([np.clip(p[...,:3]/np.maximum(a,1e-3),0,255),a*255])
rs=lambda i,s:cv2.resize(i,(s,s),interpolation=cv2.INTER_AREA);SKY=bg('#8ED4FF','#3F97F6')
A=seat(G,1220,655,SKY,.18);K=seat(G,900,560,SKY,.2)# K: 안드로이드가 둥글게 자르는 판(가운데 80%만 안전)
F=seat(GF,1330,600,bg('#6FC6FF','#2F8BF2'),.2)
for n,i in {'icon-512':rs(A,512),'icon-192':rs(A,192),'apple-touch-icon':rs(A,180),'icon-maskable-512':rs(K,512),'favicon-96':rnd(F,96),'favicon-32':rnd(F,32),'favicon-16':rnd(F,16)}.items():
    cv2.imwrite(os.path.join(R,'icons',n+'.png'),i.round().astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,9])
