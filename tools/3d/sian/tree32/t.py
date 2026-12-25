import sys,json
from playwright.sync_api import sync_playwright
D='/home/claude/float/tools/3d/node_modules/three'
A=sys.argv[1:];W,H=(390,844) if 'm' in A else (1280,860);A=[a for a in A if a!='m']
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':W,'height':H},has_touch=W<500,is_mobile=W<500);E=[]
    pg.on('pageerror',lambda e:E.append(str(e)[:400]));pg.on('console',lambda m:E.append(m.text[:500]) if m.type in('error','warning') and 'ReadPixels' not in m.text else None);pg.add_init_script('window.__T=1')
    def h(r):
        u=r.request.url
        if 'three@0.160.0/' in u:r.fulfill(body=open(D+'/'+u.split('three@0.160.0/')[1],'rb').read(),content_type='application/javascript')
        elif u.startswith('http://l/'):r.fulfill(body='<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><style>[hidden]{display:none!important}</style>'+open('index.html').read(),content_type='text/html')
        else:r.abort()
    pg.route('**/*',h);pg.goto('http://l/')
    try:
        pg.wait_for_function('window.__ok',timeout=60000)
        if A and A[0]=='tr':print(pg.evaluate('__tr()'));A=A[1:]
        for a in A:
            n,o=a.split('=',1);print(n,pg.evaluate(f'__s({o})'),flush=True);pg.screenshot(path=f'/home/claude/wk/v_{n}.png',timeout=90000)
    except Exception as e:print(str(e)[:500])
    print(E[:4])
