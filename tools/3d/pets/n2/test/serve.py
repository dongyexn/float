import asyncio,sys,json,base64
from playwright.async_api import async_playwright
import os
ROOTS=['/tmp/w','/home/claude/float/tools/3d']
async def open_page(p,url,w=1280,h=800,**k):
    b=await p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=await b.new_page(viewport={'width':w,'height':h},**k)
    pg.on('pageerror',lambda e:print('ERR',str(e)[:600])); pg.on('console',lambda m:print('C',m.text[:400]) if m.type in('error','log') else None)
    async def h(route):
        u=route.request.url.split('?')[0]
        if 'three@0.160.0/' in u: path='/tmp/w/node_modules/three/'+u.split('three@0.160.0/')[1]
        else:
            r=u.split('http://l/')[-1]; r=r.replace('./','');path=next((x+'/'+r for x in ROOTS if os.path.exists(x+'/'+r)),None)
        if not path: return await route.fulfill(status=404,body='')
        await route.fulfill(body=open(path,'rb').read(),content_type='application/javascript' if path.endswith('.js') else 'text/html' if path.endswith('html') else 'application/octet-stream')
    await pg.route('**/*',h); await pg.goto(url); return b,pg
