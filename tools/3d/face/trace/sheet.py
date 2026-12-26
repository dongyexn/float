# 원본 / 옮긴 얼굴 / 반반 겹침 시트 (엔진 그대로)
import asyncio,sys,io
from playwright.async_api import async_playwright
from PIL import Image,ImageDraw
import numpy as np
D='/home/claude/fp/';O='/mnt/user-data/outputs/facepng/v2/';K=sys.argv[2].split() if len(sys.argv)>2 else 'M09 M10 M12 M23 M25 M31 M40 M43 M44 M45 M48 F06 F07 F08 F12 F14 F18 F25 F33 F34 F41 F42 F43 U13'.split()
async def main(pre):
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-sandbox']);pg=await b.new_page(viewport=dict(width=2048,height=1536));pg.on('pageerror',lambda e:print('ERR',str(e)[:300]))
    await pg.set_content('<body style="margin:0;background:#eeddcb"><div id=a></div>')
    for f in('tr.js','face3.js','presets3.js'):await pg.add_script_tag(content=open(D+f).read())
    sh=[];er=[]
    for k in K:
      await pg.evaluate("k=>{a.innerHTML='<svg xmlns=\"http://www.w3.org/2000/svg\" style=\"display:block\" width=2048 viewBox=\"0 0 2048 1536\">'+FACE.svg({...FACE.F[k],hq:1})+'</svg>'}",k);im=Image.open(io.BytesIO(await pg.screenshot())).convert('RGB');im.save('/tmp/tr_%s.png'%k)
      q=Image.open(O+k+'.png').convert('RGBA');bg=Image.new('RGBA',q.size,(238,221,203,255));bg.alpha_composite(q);u=bg.convert('RGB');A=np.asarray(im).astype(int);B=np.asarray(u).astype(int);m=np.asarray(q)[...,3]>20;h=lambda z:np.asarray(Image.fromarray(z.astype(np.uint8)).resize((1024,768),Image.BOX)).astype(int);er.append((k,round(np.abs(h(A)-h(B))[h(m*255)>60].mean(),2)))
      box=(150,120,1898,1260);c=[x.crop(box).resize((640,417),Image.LANCZOS) for x in(u,im,Image.blend(u,im,.5))];r=Image.new('RGB',(1920,417));[r.paste(x,(i*640,0)) for i,x in enumerate(c)];d=ImageDraw.Draw(r);d.text((6,4),k+' ORIGINAL',fill=0);d.text((646,4),k+' NEW',fill=0);d.text((1286,4),k+' 50/50 OVERLAY',fill=0);sh.append(r)
    print(er)
    for i in range((len(sh)+5)//6):
      o=Image.new('RGB',(1920,6*420));[o.paste(x,(0,j*420)) for j,x in enumerate(sh[i*6:i*6+6])];o.save('%s_%d.png'%(pre,i+1))
asyncio.run(main(sys.argv[1]))
