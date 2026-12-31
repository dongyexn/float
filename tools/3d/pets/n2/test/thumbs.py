"""지금 그림은 게임 안 petShot(37-pets.js)으로 굽는다(192×168 × 20칸, 2026-12-30). 아래는 옛 방법.
펫숍 품종 그림 한 장(thumbs.webp): 20칸 × 1줄, 한 칸 128×112. /tmp/w의 시험 서버(serve.py)로 굽는다"""
import asyncio,sys,base64,io;sys.path.insert(0,'/tmp/w')
from serve import *
from PIL import Image
JS="""()=>{const L=Object.keys(PETC2),w=256,h=224,r=new THREE.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});r.setSize(w,h);r.toneMapping=THREE.ACESFilmicToneMapping;r.toneMappingExposure=1.08;const c=document.createElement('canvas');c.width=w*L.length;c.height=h;const x=c.getContext('2d');
L.forEach((n,i)=>{const p=K.make(D,n,n==='kshort'?0:0),sc=new THREE.Scene();sc.add(new THREE.HemisphereLight('#fff','#d8c8a4',2.1));const s=new THREE.DirectionalLight('#fff3dd',2.3);s.position.set(1.4,2.4,1.9);sc.add(s,p.g);p.g.rotation.y=.38;p.lookT=9;p.bk=9;for(let k=0;k<30;k++){p.lookT=9;p.tick(1/60,{x:0,y:0,z:0,hd:.42,gy:()=>0,d:1.2});}const q=D[n],H=(q.J._hc[1])*q.scale,cm=new THREE.PerspectiveCamera(22,w/h,.02,9);k=q.scale/.186;cm.position.set(0,H+.045*k,.56*k);cm.lookAt(0,H+.004*k,0);r.setClearColor(0,0);r.render(sc,cm);x.drawImage(r.domElement,i*w,0);});return [L,c.toDataURL('image/png')];}"""
async def m():
    async with async_playwright() as p:
        b,pg=await open_page(p,'http://l/t.html',1600,1000);await pg.wait_for_function('window.ok',timeout=60000);L,u=await pg.evaluate(JS);im=Image.open(io.BytesIO(base64.b64decode(u.split(',')[1])));im=im.resize((im.width//2,im.height//2),Image.LANCZOS);im.save(sys.argv[1],'WEBP',quality=86);im.save('/tmp/w/th.png');print(L,im.size);await b.close()
asyncio.run(m())
