import asyncio,sys,json,base64,threading,http.server,functools
from playwright.async_api import async_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory='/home/claude'));threading.Thread(target=sv.serve_forever,daemon=True).start()
async def main(jobs):
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for old in sorted({j.get('old',0) for j in jobs}):
            g=await b.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)));g.on('console',lambda m:er.append(m.text) if m.type=='error' else None)
            if old:await g.add_init_script('window.__OLD=1')
            await g.goto('http://127.0.0.1:%d/new/game/v.html'%sv.server_port)
            try:await g.wait_for_function('window.__ok',timeout=60000)
            except Exception as e:print('no ok',er);return
            for j in jobs:
                if j.get('old',0)!=old:continue
                u=await (g.evaluate('([a,b,o,f])=>{window.__face=f;return hshot(a,b,o)}',[j['hair'],j['V'],j.get('o',{}),j.get('face')]) if 'hair' in j else g.evaluate('([L,o])=>shot(L,o)',[j['L'],j.get('o',{})]));open(j['f'],'wb').write(base64.b64decode(u.split(',')[1]))
            print('err',er[:4])
if __name__=='__main__':asyncio.run(main(json.loads(sys.argv[1]) if sys.argv[1][0]=='[' else json.load(open(sys.argv[1]))))
