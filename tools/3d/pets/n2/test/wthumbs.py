"""옷·액세서리 칸 그림(wearthumbs.webp): 8칸 × n줄, 한 칸 120. 차례 = 옷·목·머리·안경·리드줄(play/37-pets.js의 WTH). wear.js 목록이 바뀌면 다시 굽는다"""
import asyncio,sys,base64,io;from serve import *
from PIL import Image
JS="""()=>{const S=240,L=['st','nk','hd','fc','ld'].flatMap(k=>WEAR[k].map((q,i)=>[k,i])),r=new THREE.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});r.setSize(S,S);r.toneMapping=THREE.ACESFilmicToneMapping;r.toneMappingExposure=1.3;const c=document.createElement('canvas');c.width=S*8;c.height=S*Math.ceil(L.length/8);const x=c.getContext('2d');
L.forEach(([k,i],j)=>{const n=k==='fc'?'malt':'corgi',p=K.make(D,n,0);PW.fix(1/60);PW.wear(p,{[k]:[i,0]});p.S=1;p.g.scale.setScalar(1);const sc=new THREE.Scene();sc.add(new THREE.HemisphereLight('#fff','#d8c8a4',2.2));const s=new THREE.DirectionalLight('#fff3dd',2.2);s.position.set(1.4,2.8,2.4);sc.add(s,p.g);for(let t=0;t<40;t++){p.lookT=9;p.look=0;p.bk=9;p.tick(1/60,{x:0,y:0,z:0,hd:0,gy:()=>0,d:1});}p.g.updateMatrixWorld(true);
 const [a,ds,ty,e]={st:[/turtle|hotdog|angel|wizard/.test(WEAR.st[i].k)?2.2:.62,3.15,.46,.18],nk:[.35,2.5,.45,.08],hd:[.4,2.7,.70,.10],fc:[.28,2.0,.60,.05],ld:[-.9,3.9,.62,.12]}[k],cm=new THREE.PerspectiveCamera(22,1,.02,20);cm.position.set(Math.sin(a)*ds*Math.cos(e),ty+ds*Math.sin(e),Math.cos(a)*ds*Math.cos(e)+(k==='st'?-.02:.05));cm.lookAt(0,ty,k==='hd'||k==='fc'?.18:k==='nk'?.08:0);r.setClearColor(0,0);r.render(sc,cm);r.render(sc,cm);x.drawImage(r.domElement,(j%8)*S,(j>>3)*S);p.mat.dispose();});return [L.length,c.toDataURL('image/png')];}"""
async def m():
    async with async_playwright() as p:
        b,pg=await open_page(p,'http://l/pets/n2/test/w.html',400,300);await pg.wait_for_function('window.ok',timeout=60000);L,u=await pg.evaluate(JS);im=Image.open(io.BytesIO(base64.b64decode(u.split(',')[1])));im=im.resize((im.width//2,im.height//2),Image.LANCZOS);im.save(sys.argv[1],'WEBP',quality=84);im.save('/tmp/w/wth.png');print(L,im.size);await b.close()
asyncio.run(m())
