import asyncio,base64
from playwright.async_api import async_playwright
R='/home/claude/float/tools/3d/'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);g=await b.new_page();g.on('pageerror',lambda e:print('ERR',e))
        async def h(rt):
            u=rt.request.url.split('http://l/')[-1]
            if u=='p':body='<script src="http://l/uinote/skyobj.js"></script><script type="module">import * as T from "http://l/node_modules/three/build/three.module.js";const r=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});r.setSize(576,576);const K=__SKO(T),O={};for(const k of ["body","rays","full","cres"]){const t=performance.now(),o=K[k]();O[k]=K.bake(r,o);console.log(k,Math.round(performance.now()-t));}{const t=performance.now();K.cres(.6,false);console.log("small",Math.round(performance.now()-t));}window.O=O;</script>'
            else:
                try:body=open(R+u,'rb').read()
                except Exception:return await rt.fulfill(status=404)
            await rt.fulfill(body=body,content_type='text/html' if u=='p' else 'application/javascript')
        g.on('console',lambda m:print(m.text));await g.route('**/*',h);await g.goto('http://l/p');await g.wait_for_function('window.O',timeout=60000)
        for k in('body','rays','full','cres'):open(f'/tmp/w/day/so_{k}.png','wb').write(base64.b64decode((await g.evaluate('O.'+k)).split(',')[1]))
        await b.close()
asyncio.run(main())
from PIL import Image
A=Image.new('RGB',(1152,576),(52,74,138))
for i,k in enumerate(('full','cres')):
    j=Image.open(f'/tmp/w/day/so_{k}.png');A.paste(j,(i*576,0),j)
A.save('/tmp/w/chk.png')
