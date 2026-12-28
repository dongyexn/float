"""시험 서버: 브라우저와 play.html을 한 번만 띄워 두고 명령(runp.py와 같은 단계 목록)을 받아 실행한다.
   python3 tools/3d/tsrv.py [--port 8765] [--w 1280 --h 800]   (백그라운드로 띄운다)
   폰: --mob [--w 844 --h 390 --dpr 2] — 손가락 입력·폰 화면. 단계에 tap x y · fingers 종류 [[번호,x,y],…]가 더 있다. 어디서나 peek <경로>(다시 그리지 않고 찍기) · heap(남은 메모리).
   python3 tools/3d/tcli.py '<단계 JSON>' | @파일 | --reload | --stop   — tcli.py 설명 참고.
   값만 볼 때는 그리지 않는다(window.__NOREND). 'shot' 단계에서만 한 장 그린다 — GPU 없는 헤드리스에서 한 장이 수십 초라서."""
import asyncio,os,sys,json,time,base64,argparse
from playwright.async_api import async_playwright
D=os.path.dirname(os.path.abspath(__file__))
A=argparse.ArgumentParser();A.add_argument('--port',type=int,default=8765);A.add_argument('--w',type=int,default=1280);A.add_argument('--h',type=int,default=800);A.add_argument('--hash',default='#still');A.add_argument('--mob',action='store_true');A.add_argument('--dpr',type=float,default=2);a=A.parse_args()
if a.mob:a.w,a.h=(844,390) if (a.w,a.h)==(1280,800) else (a.w,a.h);a.hash+='noframe'  # 폰: 손가락·폰 화면 크기·겉 틀 없이
EXE=next((x for x in ('/usr/bin/google-chrome','/usr/bin/chromium') if os.path.exists(x)),None) if not os.path.isdir(os.path.expanduser('~/.cache/ms-playwright')) else None
ERR=[]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=EXE,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=await (await b.new_context(viewport={'width':a.w,'height':a.h},screen={'width':a.w,'height':a.h},has_touch=True,is_mobile=True,device_scale_factor=a.dpr)).new_page() if a.mob else await b.new_page(viewport={'width':a.w,'height':a.h})
        cdp=await pg.context.new_cdp_session(pg)
        if a.mob:await pg.add_init_script("Object.defineProperty(navigator,'maxTouchPoints',{get:()=>5})")  # 에뮬레이션은 1이라 게임이 폰으로 보지 않는다
        pg.on('pageerror',lambda e:(ERR.append('ERR '+str(e.stack)[:900]),print('ERR',str(e),e.name,str(e.stack)[:900],flush=True)))
        pg.on('console',lambda m:ERR.append('C '+m.text[:300]) if m.type=='error' else None)
        async def h(route):
            u=route.request.url
            path=os.path.join(D,'node_modules/three',u.split('three@0.160.0/')[1]) if 'three@0.160.0/' in u else os.path.join(D,u.split('http://l/')[1].split('?')[0])
            body=open(path,'rb').read()
            if path.endswith('play.html'):body=b'<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>'+body+b'</body></html>'
            await route.fulfill(body=body,content_type='application/javascript' if path.endswith('.js') else 'text/html')
        await pg.route('**/*',h)
        async def load():
            t=time.time();await pg.goto('http://l/play.html?'+str(int(t*1000))+a.hash,timeout=300000)  # 주소가 같으면 다시 열리지 않으므로 매번 다른 주소
            await pg.wait_for_function('window.__ready===1',timeout=300000);await pg.evaluate('window.__NOREND=1');return round(time.time()-t,1)
        lt=await load();print('READY',lt,flush=True)
        lock=asyncio.Lock()
        async def run(steps):
            out=[]
            for st in steps:
                k=st[0];t=time.time()
                try:
                    if k=='eval':r=await pg.evaluate(st[1],timeout=900000) if False else await pg.evaluate(st[1]);out.append(r)
                    elif k=='shot':
                        await pg.evaluate("(async()=>{window.__NOREND=0;__dbg.step(.01);await new Promise(r=>setTimeout(r,"+str(int(st[2]) if len(st)>2 else 300)+"));})()")
                        await pg.screenshot(path=st[1],timeout=600000);await pg.evaluate('window.__NOREND=1');out.append('shot '+st[1])
                    elif k=='peek':await pg.screenshot(path=st[1],timeout=600000);out.append('peek '+st[1])  # 다시 그리지 않고 지금 화면만(창·단추 볼 때)
                    elif k=='save':u=await pg.evaluate(st[1]);open(st[2],'wb').write(base64.b64decode(u.split(',',1)[1]));out.append('saved '+st[2])
                    elif k=='click':
                        await pg.evaluate('window.__NOREND=0');await pg.get_by_role('button',name=st[1],exact=True).click(timeout=240000);await pg.evaluate('window.__NOREND=1');out.append('click')
                    elif k=='key':await pg.keyboard.press(st[1]);out.append('key')
                    elif k=='mouse':
                        # ["mouse", "move|down|up", x, y, "left|right"] — 실제 마우스(합성 이벤트는 포인터 잡기가 실패한다)
                        b=st[4] if len(st)>4 else 'left'
                        if st[1]=='move':await pg.mouse.move(st[2],st[3],steps=4)
                        elif st[1]=='down':await pg.mouse.move(st[2],st[3]);await pg.mouse.down(button=b)
                        else:await pg.mouse.move(st[2],st[3]);await pg.mouse.up(button=b)
                        out.append('mouse')
                    elif k=='wheel':await pg.mouse.move(st[1],st[2]);await pg.mouse.wheel(st[3],st[4]);out.append('wheel')
                    elif k=='touch':
                        # ["touch", x0,y0, x1,y1] — 손가락 하나로 끌기(브라우저의 실제 스크롤까지)
                        c=await pg.context.new_cdp_session(pg);await c.send('Emulation.setTouchEmulationEnabled',{'enabled':True});await c.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':st[1],'y':st[2]}]})
                        for i in range(1,11):await c.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':st[1]+(st[3]-st[1])*i/10,'y':st[2]+(st[4]-st[2])*i/10}]});await asyncio.sleep(.03)
                        await c.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});await c.send('Emulation.setTouchEmulationEnabled',{'enabled':False});out.append('touch')
                    elif k=='tap':await pg.touchscreen.tap(st[1],st[2]);out.append('tap')
                    elif k=='fingers':
                        # ["fingers","touchStart|touchMove|touchEnd",[[id,x,y],…]] — 여러 손가락(뗄 땐(touchEnd) 떼는 손가락만 적는다)
                        await cdp.send('Input.dispatchTouchEvent',{'type':st[1],'touchPoints':[{'id':q[0],'x':q[1],'y':q[2]} for q in st[2]]});out.append('fingers')
                    elif k=='heap':  # 쓰레기를 치운 뒤 남은 자바스크립트 메모리(MB)
                        await cdp.send('HeapProfiler.collectGarbage');q=await cdp.send('Runtime.getHeapUsage');out.append({'heap':round(q['usedSize']/1e6),'buf':round(q.get('backingStorageSize',0)/1e6)})
                    elif k=='wait':await asyncio.sleep(st[1]/1000);out.append('wait')
                    elif k=='reload':out.append('reload '+str(await load()))
                    elif k=='viewport':await pg.set_viewport_size({'width':st[1],'height':st[2]});out.append('viewport')
                    else:out.append('?'+k)
                except Exception as e:out.append('EXC '+str(e)[:900])
                out[-1]=[round(time.time()-t,1),out[-1]]
            return out
        async def cli(r,w):
            try:
                req=json.loads((await r.readline()).decode())
                if req=='stop':w.write(b'"bye"\n');await w.drain();w.close();await b.close();os._exit(0)
                async with lock:
                    ERR.clear();res=await run(req);e=list(ERR)
                w.write((json.dumps({'out':res,'err':e},ensure_ascii=False)+'\n').encode());await w.drain()
            except Exception as e:
                w.write((json.dumps({'out':[],'err':['SRV '+str(e)[:600]]})+'\n').encode());await w.drain()
            w.close()
        srv=await asyncio.start_server(cli,'127.0.0.1',a.port,limit=1<<26)
        async with srv:await srv.serve_forever()
asyncio.run(main())
