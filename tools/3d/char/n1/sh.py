import asyncio,sys,json
from playwright.async_api import async_playwright
# sh.py W H out.png cols [[state,t],...]
async def main():
  W,H,out,cols=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],int(sys.argv[4]);L=json.loads(sys.argv[5])
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=await b.new_page(viewport={'width':W,'height':H});err=[];pg.on('pageerror',lambda e:err.append(str(e)));pg.on('console',lambda m:err.append(m.text) if m.type=='error' else None)
    async def rt(r):
      u=r.request.url
      if 'three@0.160.0/' in u:return await r.fulfill(path='/home/claude/float/tools/3d/node_modules/three/'+u.split('three@0.160.0/')[1],content_type='application/javascript')
      if u.startswith('http://l/'):return await r.fulfill(path='/home/claude/new/index.html',content_type='text/html')
      await r.abort()
    await pg.route('**/*',rt);await pg.add_init_script('window.__T=1');await pg.goto('http://l/');await pg.wait_for_function('window.__ok===1',timeout=60000);await pg.wait_for_timeout(400)
    from PIL import Image;import io
    ims=[]
    for s,t in L:
      await pg.evaluate("([s,t])=>{Object.assign(__S,s);__ap();__draw(t);}",[s,t])
      full=s.get('_full')
      if full:ims.append(Image.open(io.BytesIO(await pg.screenshot())).convert('RGB'))
      else:ims.append(Image.open(io.BytesIO(await pg.locator('#v').screenshot())).convert('RGB'))
    w,h=ims[0].size;r=-(-len(ims)//cols);o=Image.new('RGB',(w*cols,h*r))
    for i,m in enumerate(ims):o.paste(m,(i%cols*w,i//cols*h))
    o.save(out);print(err[:4]);await b.close()
asyncio.run(main())
