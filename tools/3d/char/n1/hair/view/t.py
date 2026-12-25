import asyncio,os
from playwright.async_api import async_playwright
D='/home/claude/new/view'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=await b.new_page(viewport=dict(width=900,height=900));L=[]
    pg.on('console',lambda m:L.append(m.text[:400]));pg.on('pageerror',lambda e:L.append('ERR '+str(e)[:400]))
    async def h(r):
      u=r.request.url
      f=D+'/package/'+u.split('three@0.160.0/')[1] if 'three@' in u else D+'/'+(u.split('/')[-1] or 'index.html')
      if os.path.exists(f):await r.fulfill(body=open(f,'rb').read(),content_type='text/javascript' if f.endswith('.js') else 'application/json' if f.endswith('.json') else 'text/html')
      else:await r.fulfill(status=404,body='')
    await pg.route('**/*',h);await pg.goto('http://x.test/index.html')
    await pg.wait_for_function("window.__v||!document.getElementById('w').textContent.includes('불러오는')",timeout=120000)
    async def shot(n,js):
      await pg.evaluate(js);await pg.wait_for_timeout(1500);await pg.screenshot(path='/tmp/vw_%s.png'%n,timeout=120000)
    S="(o)=>{Object.assign(__v.S,o);__v.look();__v.sync()}"
    for n,o in(('a','{cam:"q",far:"all"}'),('b','{cam:"back",far:"head"}'),('c','{cam:"side",pose:"walk",far:"all"}'),('d','{cam:"front",far:"head",pose:"stand",hc:"#e0c070"}')):await shot(n,"(%s)(%s)"%(S,o))
    await pg.set_viewport_size(dict(width=390,height=760));await shot('e','(%s)({cam:"q",far:"all",hc:"#523629",pose:"turn"})'%S)
    await pg.click('#cam button[data-v=back]');await pg.mouse.move(200,300);await pg.mouse.down();await pg.mouse.move(260,310);await pg.mouse.up();await pg.click('#far button[data-v=head]');await shot('f','1')
    print(L)
asyncio.run(main())
