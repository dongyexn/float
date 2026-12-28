"""python shot.py out.png mesh1.npz mesh2.npz ... : 각도 줄 × (면, 와이어)"""
import sys,json,asyncio,numpy as np,base64,cv2,os
from playwright.async_api import async_playwright
H='''<body style="margin:0"><canvas id=c width=520 height=520></canvas><script type="importmap">{"imports":{"three":"http://l/three/build/three.module.js"}}</script><script type=module>
import * as T from 'three';const r=new T.WebGLRenderer({canvas:c,antialias:true,preserveDrawingBuffer:true});r.setSize(520,520,false);
window.go=(m,cam,wire,mode)=>{const s=new T.Scene();s.background=new T.Color('#dde7ec');const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(m.p,3));g.setAttribute('normal',new T.Float32BufferAttribute(m.n,3));g.setIndex(m.i);
let M=new T.MeshStandardMaterial({color:mode==='clay'?'#b9b4ae':'#eac2a3',roughness:mode==='clay'?.45:.8});if(mode==='zebra')M=new T.ShaderMaterial({vertexShader:'varying vec3 n,p;void main(){n=normalMatrix*normal;vec4 q=modelViewMatrix*vec4(position,1.);p=q.xyz;gl_Position=projectionMatrix*q;}',fragmentShader:'varying vec3 n,p;void main(){vec3 r=reflect(normalize(p),normalize(n));float s=sin(r.y*22.);gl_FragColor=vec4(vec3(smoothstep(-.15,.15,s)*.85+.08),1.);}'});
if(mode==='back')M=new T.ShaderMaterial({side:T.DoubleSide,vertexShader:'varying vec3 n;void main(){n=normalMatrix*normal;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec3 n;void main(){gl_FragColor=gl_FrontFacing?vec4(vec3(.55+.4*normalize(n).z),1.):vec4(1.,0.,0.,1.);}'});s.add(new T.Mesh(g,M));if(wire){const e=new T.BufferGeometry();e.setAttribute('position',new T.Float32BufferAttribute(m.e,3));s.add(new T.LineSegments(e,new T.LineBasicMaterial({color:'#24506e',transparent:true,opacity:.75})));}
s.add(new T.HemisphereLight('#d6e8f4','#b8a296',1.3));const d=new T.DirectionalLight('#fff',2.4);d.position.set(-1.2,1.6,2);s.add(d);const C=new T.PerspectiveCamera(cam.f||24,1,.05,20);C.position.set(...cam.p);C.lookAt(...cam.t);r.render(s,C);return c.toDataURL('image/jpeg',.93);};window.ok=1;</script>'''
CAMS=[dict(p=[0,.85,3],t=[0,.9,0]),dict(p=[1.9,.95,2.3],t=[0,.9,0]),dict(p=[3,.9,.0],t=[0,.9,0]),dict(p=[.9,.75,2.2],t=[0,.74,.35],f=12),dict(p=[1.5,.1,2.3],t=[0,.8,.1])]
def pack(z,e=1e-3):
    p=z['p'];n=z['n'];E=z['e'];return dict(p=p.ravel().round(5).tolist(),n=n.ravel().round(4).tolist(),i=z['i'].ravel().tolist(),e=(p[E]+n[E]*e).reshape(-1).round(5).tolist())
async def main(out,files,cams=CAMS,modes=(('skin',0),('clay',1))):
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=await b.new_page();pg.on('pageerror',lambda e:print(e))
        async def rt(r):
            u=r.request.url
            if '/three/' in u:await r.fulfill(body=open('/home/claude/float/tools/3d/node_modules/three'+u.split('/three',1)[1].split('three/')[-1].join(['/','']) if 0 else '/home/claude/float/tools/3d/node_modules/three/'+u.split('/three/',1)[1],'rb').read(),content_type='application/javascript')
            else:await r.fulfill(body=H,content_type='text/html')
        await pg.route('**/*',rt);await pg.goto('http://l/');await pg.wait_for_function('window.ok',timeout=30000);R=[]
        for f in files:
            m=pack(np.load(f));await pg.evaluate('m=>{window.m=m}',m)
            for mode,w in modes:
                row=[]
                for c in cams:row.append(cv2.imdecode(np.frombuffer(base64.b64decode((await pg.evaluate('([c,w,o])=>go(window.m,c,w,o)',[c,w,mode])).split(',')[1]),np.uint8),1))
                R.append(np.hstack(row))
        cv2.imwrite(out,np.vstack(R));await b.close()
if __name__=='__main__':asyncio.run(main(sys.argv[1],sys.argv[2:],modes=(('skin',0),('clay',0),('clay',1),('zebra',0)) if os.environ.get('Z') else (('skin',0),('clay',1))))
