from playwright.sync_api import sync_playwright
E=[]
def tap(g,q):
    x,y=g.evaluate("q=>{const r=document.querySelector(q).getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}",q);g.mouse.click(x,y)
with sync_playwright() as p:
    B=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for vp in({'width':844,'height':390},{'width':390,'height':844},{'width':1280,'height':800}):
        g=B.new_page(viewport=vp);g.on('pageerror',lambda e:E.append(str(e)));g.goto('file:///tmp/w/pub/index.html');g.wait_for_timeout(1500);R=[];st=lambda t:R.append((t,g.evaluate("[cur,AT.isl,AT.new,siz,OE.dataset.k].join()")))
        w,h=vp['width'],vp['height'];por=h>w and w<700
        tap(g,'.R .on [data-a=isl]');g.wait_for_timeout(1200);st('섬고르기')
        a,b=((w/2,h*.7),(w/2,h*.35)) if por else ((w*.6,h*.45),(w*.3,h*.45))
        g.mouse.move(*a);g.mouse.down();g.mouse.move(*b,steps=8)
        if w==844:g.screenshot(path='/tmp/w/drag.png')
        g.mouse.up();g.wait_for_timeout(900);st('밀기')
        tap(g,'.car[data-c=isl] .it[data-i="2"] img');g.wait_for_timeout(900);st('옆섬 누르기')
        tap(g,'.sc[data-c=isl] [data-a=new]');g.wait_for_timeout(1300);st('새섬')
        g.evaluate("go('new',3)");g.wait_for_timeout(900);tap(g,'.sc[data-c=new] .sz input');g.wait_for_timeout(300);st('유형·크기')
        tap(g,'#bk button');g.wait_for_timeout(1200);st('뒤로');tap(g,'#bk button');g.wait_for_timeout(1300);st('뒤로2')
        tap(g,'#pk [data-k="2"]');g.wait_for_timeout(1000);st('해달2')
        if por:g.screenshot(path='/tmp/w/por.png')
        tap(g,'.R .on [data-a=load]');g.wait_for_timeout(800);st('이어하기');g.wait_for_timeout(5600);st('끝');print(R)
print('오류',E)
