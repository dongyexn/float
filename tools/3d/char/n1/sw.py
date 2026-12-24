# sw.py out mv ry rx t0 t1 n cx cy half cols : 같은 동작을 실제 시간대로 이어 돌리며 촬영 + 흔들림 양 기록
import asyncio,sys,json,io
from playwright.async_api import async_playwright
from PIL import Image
async def main():
  out,J,cols=sys.argv[1],json.loads(sys.argv[2]),int(sys.argv[3]);W=560;ims=[]
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=await b.new_page(viewport={'width':W*2+330,'height':W});err=[];pg.on('pageerror',lambda e:err.append(str(e)))
    async def rt(r):
      u=r.request.url
      if 'three@0.160.0/' in u:return await r.fulfill(path='/home/claude/float/tools/3d/node_modules/three/'+u.split('three@0.160.0/')[1],content_type='application/javascript')
      if u.startswith('http://l/'):return await r.fulfill(path='/home/claude/new/index.html',content_type='text/html')
      await r.abort()
    await pg.route('**/*',rt);await pg.add_init_script('window.__T=1');await pg.goto('http://l/');await pg.wait_for_function('window.__ok===1',timeout=60000);await pg.wait_for_timeout(300)
    for j in J:
      await pg.evaluate("j=>{Object.assign(__S,{dress:true,head:'hair',hs:'hair',face:'F12'},j.s);window.__Z=[j.c,j.h];__ap();const F=__F[1],p=F.pose;F.sp=null;}",j)
      m=await pg.evaluate("""j=>{const F=__F[1];let mx=[0,0,0,0];const sv=F.sway;/* 그리지 않고 뼈·추만 앞서 돌린다 */const vis=[];for(const k in F.m){vis.push([k,F.m[k].m.visible]);F.m[k].m.visible=false;}window.__adv=(a,b)=>{};for(const[k,v]of vis)F.m[k].m.visible=v;return 0;}""",j)
      T=j['t'];t=T[0]-1.2
      while t<T[0]-1e-6:await pg.evaluate('t=>__draw(t)',t);t+=.06
      mx=0
      for x in T:
        while t<x-1e-6:await pg.evaluate('t=>__draw(t)',t);t+=.05
        await pg.evaluate('t=>__draw(t)',x);t=x+.05;mx=max(mx,await pg.evaluate('()=>Math.max(...__F[1].so.map(o=>Math.hypot(...o)))'))
        im=Image.open(io.BytesIO(await pg.locator('#v').screenshot())).convert('RGB');w,hh=im.size;ims.append(im.crop((w//2,0,w,hh)))
      print(j['s']['mv'],'최대 흔들림',round(mx,3),flush=True)
    w,h=ims[0].size;r=-(-len(ims)//cols);o=Image.new('RGB',(w*cols,h*r))
    for i,m in enumerate(ims):o.paste(m,(i%cols*w,i//cols*h))
    o.save(out);print(err);await b.close()
asyncio.run(main())
