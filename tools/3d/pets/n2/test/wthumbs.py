"""코스튬·액세서리 칸 그림(wearthumbs.webp): 펫 없이 물건만(2027-01-01 사용자), 모든 색. 16칸 × n줄, 한 칸 112. 차례 = 코스튬·목·머리·안경·리드줄 × 모양 × 색(play/37-pets.js의 WTH와 같다). wear.js가 바뀌면 다시 굽는다
  둘레에는 사람 옷장 칸(75-dress.js czInk)처럼 그 자리 색을 짙게 한 얇은 선을 두른다"""
import asyncio,sys,base64,io,numpy as np;from serve import *
from PIL import Image
from scipy import ndimage as ndi
JS="""([k,i])=>{const S=640,r=window.TR||(window.TR=(()=>{const r=new THREE.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});r.setSize(S,S);r.toneMapping=THREE.ACESFilmicToneMapping;r.toneMappingExposure=1.18;return r;})()),q=WEAR[k][i],O=[];PW.Bld.np=1;
q.c.forEach((_,c)=>{const n=k==='fc'?'malt':'corgi',p=K.make(D,n,0);PW.fix(1/60);PW.wear(p,{[k]:[i,c]});if(k==='ld')p.lead={len:.46,to:new THREE.Vector3(0,.78,.56)};p.S=1;p.g.scale.setScalar(1);const sc=new THREE.Scene();sc.add(new THREE.HemisphereLight('#fff','#d8c8a4',2.1));const s=new THREE.DirectionalLight('#fff3dd',2.0);s.position.set(1.4,2.8,2.4);sc.add(s,p.g);for(let t=0;t<40;t++){p.lookT=9;p.look=0;p.bk=9;p.tick(1/60,{x:0,y:0,z:0,hd:0,gy:()=>0,d:1});}p.g.traverse(m=>{if(m===p.m||m===p.f)m.layers.set(5);});p.m.layers.set(5);if(p.f)p.f.layers.set(5);
 p.g.updateMatrixWorld(true);const [a,ds,ty,e]={st:[/turtle|hotdog|angel/.test(q.k)?2.25:/wizard/.test(q.k)?.9:.70,3.3,.50,.20],nk:[.30,3.0,.44,.16],hd:[.42,2.4,.84,.12],fc:[.32,2.9,.60,.05],ld:[-1.25,3.4,.66,.10]}[k],cm=new THREE.PerspectiveCamera(22,1,.02,20);cm.position.set(Math.sin(a)*ds*Math.cos(e),ty+ds*Math.sin(e),Math.cos(a)*ds*Math.cos(e));cm.lookAt(0,ty,k==='hd'||k==='fc'?.16:k==='nk'?.06:0);r.setClearColor(0,0);r.render(sc,cm);r.render(sc,cm);O.push(r.domElement.toDataURL('image/png'));p.mat.dispose();});return O;}"""
C=112;B=C*3
def cell(u,ld=0):
    a=np.asarray(Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGBA')).astype(np.float32);A=a[...,3]>40
    if not A.any():return Image.new('RGBA',(C,C))
    rw=A.any(1);r0,r1=np.where(rw)[0][[0,-1]];g=[y for y in range(r0,r1) if not rw[y]]
    if len(g)>8:# 모자와 옷 사이 빈 줄을 좁혀 둘 다 크게 보이게
        a=np.delete(a,g[6:-2] if len(g)>12 else g[4:],0);A=a[...,3]>40
    ys,xs=np.where(A);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1;im=Image.fromarray(a[y0:y1,x0:x1].astype(np.uint8))
    if ld:im=im.crop((0,0,int(im.width*.655),int(im.height*.615)))# 목에 거는 고리는 빼고 줄과 걸쇠만
    k=min((B-22)/im.width,(B-22)/im.height);im=im.resize((max(1,round(im.width*k)),max(1,round(im.height*k))),Image.LANCZOS);o=Image.new('RGBA',(B,B));o.paste(im,((B-im.width)//2,(B-im.height)//2))
    a=np.asarray(o).astype(np.float32);al=a[...,3]/255;w=ndi.gaussian_filter(al,7)+1e-4;c=np.stack([ndi.gaussian_filter(a[...,i]*al,7)/w for i in range(3)],-1);d=ndi.distance_transform_edt(al<.5);ln=np.clip(4.2-d,0,1)
    lum=(c@np.array([.3,.59,.11]))[...,None];ink=np.where(lum>190,c*.30+np.array([.48,.40,.32])*0.55*200,c*.44);A2=np.maximum(al,ln);rgb=a[...,:3]*al[...,None]+ink*(1-al[...,None]);return Image.fromarray(np.dstack([rgb,A2*255]).clip(0,255).astype(np.uint8)).resize((C,C),Image.LANCZOS)
async def m():
    async with async_playwright() as p:
        b,pg=await open_page(p,'http://l/pets/n2/test/w.html',400,300);await pg.wait_for_function('window.ok',timeout=60000);N=await pg.evaluate("['st','nk','hd','fc','ld'].flatMap(k=>WEAR[k].map((q,i)=>[k,i]))");L=[]
        for q in N:L+=[cell(u,q[0]=='ld') for u in await pg.evaluate(JS,q)]
        await b.close();R=-(-len(L)//16);im=Image.new('RGBA',(C*16,C*R))
        for i,c in enumerate(L):im.paste(c,(i%16*C,i//16*C))
        im.save(sys.argv[1],'WEBP',quality=82,method=6);bg=Image.new('RGBA',im.size,'#F3DFBA');bg.alpha_composite(im);bg.convert('RGB').save('/tmp/w/wth.png');print(len(L),im.size)
asyncio.run(m())
