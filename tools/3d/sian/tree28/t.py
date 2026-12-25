import sys
from playwright.sync_api import sync_playwright
D='/home/claude/float/tools/3d/node_modules/three'
W,H=(390,844) if 'm' in sys.argv else (1500,760)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':W,'height':H},device_scale_factor=2 if 'x2' in sys.argv else 1);E=[]
    pg.on('pageerror',lambda e:E.append(str(e)[:400]));pg.on('console',lambda m:E.append(m.text[:300]) if m.type=='error' else None);pg.add_init_script('window.__T=1')
    def h(r):
        u=r.request.url
        if 'three@0.160.0/' in u:r.fulfill(body=open(D+'/'+u.split('three@0.160.0/')[1],'rb').read(),content_type='application/javascript')
        elif u.startswith('http://l/'):r.fulfill(body='<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><style>[hidden]{display:none!important}</style>'+open('index.html').read(),content_type='text/html')
        else:r.abort()
    pg.route('**/*',h);pg.goto('http://l/')
    try:
        pg.wait_for_function('window.__ok',timeout=60000)
        for a in [x for x in sys.argv[1:] if x not in('m','x2')]:
            a,_,s=a.partition('.');k='숲' if a[0]=='S' else a[0];i=int(a[1:] or 0)-1;a+=s;print(a,pg.evaluate(f"__s('{k}',{i},{s or 1})"));pg.screenshot(path=f'/home/claude/wk/t_{a}.png',timeout=90000)
    except Exception as e:print(str(e)[:400])
    print(E[:5])
