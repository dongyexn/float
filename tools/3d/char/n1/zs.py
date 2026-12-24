# zs.py out.png '[[state,t,[cx,cy,cz],half],...]' cols  : 새 설계만 크게(카메라 직접)
import asyncio,sys,json,io
from playwright.async_api import async_playwright
from PIL import Image
async def main():
  out,L,cols=sys.argv[1],json.loads(sys.argv[2]),int(sys.argv[3]);W=700
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=await b.new_page(viewport={'width':W*2+330,'height':W});err=[];pg.on('pageerror',lambda e:err.append(str(e)))
    async def rt(r):
      u=r.request.url
      if 'three@0.160.0/' in u:return await r.fulfill(path='/home/claude/float/tools/3d/node_modules/three/'+u.split('three@0.160.0/')[1],content_type='application/javascript')
      if u.startswith('http://l/'):return await r.fulfill(path='/home/claude/new/index.html',content_type='text/html')
      await r.abort()
    await pg.route('**/*',rt);await pg.add_init_script('window.__T=1');await pg.goto('http://l/');await pg.wait_for_function('window.__ok===1',timeout=60000);await pg.wait_for_timeout(300);ims=[]
    for s,t,c,h in L:
      await pg.evaluate("([s,t,c,h])=>{Object.assign(__S,s);window.__Z=[c,h];__ap();__draw(t);}",[s,t,c,h]);im=Image.open(io.BytesIO(await pg.locator('#v').screenshot())).convert('RGB');w,hh=im.size;k=0 if s.get('_old') else 1;ims.append(im.crop((k*w//2,0,(k+1)*w//2,hh)))
    w,h=ims[0].size;r=-(-len(ims)//cols);o=Image.new('RGB',(w*cols,h*r))
    for i,m in enumerate(ims):o.paste(m,(i%cols*w,i//cols*h))
    o.save(out);print(err);await b.close()
asyncio.run(main())
