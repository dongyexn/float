# python3 tools/3d/flt_bake.py -> tools/3d/flt/atlas.webp
# 상점 그림 간판 묶음(업종 모형 26종을 정면에서 찍은 그림)을 굽는다. 모형(play_game.js fltGeo의 그림용 모양)을 고친 뒤 한 번 돌린다.
import asyncio,os,subprocess,sys,base64,io
from playwright.async_api import async_playwright
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__))
env=dict(os.environ,FLTBAKE='1');subprocess.run([sys.executable,os.path.join(D,'mkplay.py')],check=True,stdout=subprocess.DEVNULL,env=env)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport={'width':1280,'height':800})
        async def h(route):
            u=route.request.url
            path=os.path.join(D,'node_modules/three',u.split('three@0.160.0/')[1]) if 'three@0.160.0/' in u else os.path.join(D,u.split('http://l/')[1].split('?')[0])
            body=open(path,'rb').read()
            if path.endswith('play.html'):body=b'<!doctype html><html><head><meta charset="utf-8"></head><body>'+body+b'</body></html>'
            await route.fulfill(body=body,content_type='application/javascript' if path.endswith('.js') else 'text/html')
        await pg.route('**/*',h);await pg.add_init_script('window.__FLTBAKE=1;')
        await pg.goto('http://l/play.html');await pg.wait_for_function('window.__ready===1',timeout=300000)
        d=await pg.evaluate('__FLTAU()');await b.close()
    im=Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGBA')
    os.makedirs(os.path.join(D,'flt'),exist_ok=True);out=os.path.join(D,'flt','atlas.webp');im.save(out,'WEBP',quality=92,method=6);print(out,im.size,os.path.getsize(out))
asyncio.run(main())
subprocess.run([sys.executable,os.path.join(D,'mkplay.py')],check=True,stdout=subprocess.DEVNULL)
