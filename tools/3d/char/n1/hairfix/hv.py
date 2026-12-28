"""머리 보기: python에서 render(out, meshes, cams, modes). 색: look=게임 비슷, k=가닥 번호, back=뒷면 빨강·살 노랑"""
import json,base64,asyncio,os,numpy as np,cv2,sys
from playwright.async_api import async_playwright
G=json.load(open(sys.argv[1]))
u=lambda s,t:np.frombuffer(base64.b64decode(s),t).copy();un=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
C=np.array([0,1.10,.05])
def load(id_,D=G):
    h=next(x for x in D['hairs'] if x['id'].startswith(id_));m=dict(P=u(h['p'],'<i2').reshape(-1,3)/16384,N=un(u(h['n'],'i1').reshape(-1,3)/127.),I=u(h['i'],'<u2').reshape(-1,3).astype(int),U=u(h['uv'],'<u2').reshape(-1,2)/65535,S=u(h['sw'],'u1').astype(float),K=u(h['k'],'u1').astype(int),A=u(h['ao'],'u1').astype(float),Q=(u(h['inn'],'u1').astype(float) if h.get('inn') else None),fl=h.get('fl'),h=h);return m
hd=G['head'];hc=np.array(hd['c']);HR=u(hd['r'],'<i2').reshape(hd['nv'],hd['nu'])/32768
def hgt(P):
    o=np.array([0,.80,.10]);v=P-o;l=np.linalg.norm(v,axis=-1)+1e-9;w=(1-(v[...,2]*.893-v[...,1]*.45)/l)/2;q=o+v*(1-.065*w*np.minimum(1,l/.25))[...,None]-hc;l=np.linalg.norm(q,axis=-1)
    fu=(np.arctan2(q[...,0],q[...,2])/(2*np.pi)%1)*hd['nu'];fv=np.arccos((q[...,1]/l).clip(-1,1))/np.pi*(hd['nv']-1);i=np.floor(fu).astype(int);j=np.floor(fv).astype(int).clip(0,hd['nv']-2);f=fu-i;g=fv-j;i1=(i+1)%hd['nu'];i=i%hd['nu']
    return l-((HR[j,i]*(1-f)+HR[j,i1]*f)*(1-g)+(HR[j+1,i]*(1-f)+HR[j+1,i1]*f)*g)
def skin(d):
    r=np.full(d.shape[:-1],.36)
    for _ in range(12):r=r-hgt(C+d*r[...,None])
    return r
def ball(n=90):
    a=np.linspace(0,2*np.pi,2*n+1);e=np.linspace(-np.pi/2,np.pi/2,n+1);A,E=np.meshgrid(a,e);d=np.stack([np.sin(A)*np.cos(E),np.sin(E),np.cos(A)*np.cos(E)],-1);P=C+d*skin(d)[...,None];I=np.arange(P.shape[0]*P.shape[1]).reshape(P.shape[:2]);q=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4);return P.reshape(-1,3),d.reshape(-1,3),np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])
BL=ball();S_=520
H='''<body style="margin:0"><canvas id=c width=%d height=%d></canvas><script type="importmap">{"imports":{"three":"http://l/three/build/three.module.js"}}</script><script type=module>
import * as T from 'three';const r=new T.WebGLRenderer({canvas:c,antialias:true,preserveDrawingBuffer:true});const s=new T.Scene();s.background=new T.Color('#dde7ec');let H,B;
const g_=(p,n,i,k)=>{const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('normal',new T.Float32BufferAttribute(n,3));if(k)g.setAttribute('color',new T.Float32BufferAttribute(k,3));g.setIndex(i);return g;};
window.ball=(p,n,i)=>{B=new T.Mesh(g_(p,n,i),new T.MeshStandardMaterial({color:'#eac2a3',roughness:.85}));s.add(B);};
window.hair=(p,n,i,k,ck)=>{if(H)s.remove(H);H=new T.Mesh(g_(p,n,i,k),new T.MeshStandardMaterial({color:'#ffffff',vertexColors:true,roughness:.9,side:T.DoubleSide}));H.userData.ck=ck;H.userData.c=k;s.add(H);};
const BM=new T.ShaderMaterial({side:T.DoubleSide,vertexShader:'varying vec3 n;void main(){n=normalMatrix*normal;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec3 n;void main(){gl_FragColor=gl_FrontFacing?vec4(vec3(.3+.5*abs(normalize(n).z)),1.):vec4(1.,0.,0.,1.);}'});
s.add(new T.HemisphereLight('#d6e8f4','#b8a296',1.4));const d=new T.DirectionalLight('#fff',2.2);d.position.set(-1,1.8,2);s.add(d);let M0;
window.go=(cam,mode)=>{M0=M0||H.material;const old=H.material;if(mode==='back')H.material=BM;H.geometry.attributes.color.array.set(mode==='k'?H.userData.ck:H.userData.c);H.geometry.attributes.color.needsUpdate=true;const C=new T.PerspectiveCamera(cam.f||24,1,.05,20);C.position.set(...cam.p);C.lookAt(...cam.t);r.render(s,C);H.material=old;return c.toDataURL('image/jpeg',.94);};window.ok=1;</script>'''%(S_,S_)
def cam(yaw,pit,t,f,dist=3.):
    a,e=np.radians(yaw),np.radians(pit);t=np.array(t,float);return dict(p=(t+dist*np.array([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)])).tolist(),t=t.tolist(),f=f)
async def _r(out,ms,cams,modes):
    N=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../node_modules/three/')
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=await b.new_page();pg.on('pageerror',lambda e:print(e))
        async def rt(r):
            z=r.request.url
            if '/three/' in z:await r.fulfill(body=open(N+z.split('/three/',1)[1],'rb').read(),content_type='application/javascript')
            else:await r.fulfill(body=H,content_type='text/html')
        await pg.route('**/*',rt);await pg.goto('http://l/');await pg.wait_for_function('window.ok');L=lambda a:np.asarray(a).ravel().round(5).tolist()
        await pg.evaluate('([a,b,c])=>ball(a,b,c)',[L(BL[0]),L(BL[1]),L(BL[2])]);R=[]
        for m in ms:
            base=np.array([.42,.245,.15])**1.6;ck=np.random.RandomState(3).rand(256,3)*.75+.2;await pg.evaluate('([a,b,c,d,e])=>hair(a,b,c,d,e)',[L(m['P']),L(m['N']),L(m['I']),L(base[None]*(m['A']/250)[:,None]),L(ck[m['K']])])
            for md in modes:
                row=[]
                for c in cams:row.append(cv2.imdecode(np.frombuffer(base64.b64decode((await pg.evaluate('([c,m])=>go(c,m)',[c,md])).split(',')[1]),np.uint8),1))
                R.append(np.hstack(row))
        cv2.imwrite(out,np.vstack(R));await b.close()
def render(out,ms,cams,modes=('look','k','back')):asyncio.run(_r(out,ms,cams,modes))
