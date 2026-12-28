import sys
from playwright.sync_api import sync_playwright
from PIL import Image
E=[]
def tap(g,q):
    q,_,n=q.partition(' >> ');x,y=g.evaluate("q=>{const r=document.querySelector(q).getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}",q);g.mouse.click(x,y)
with sync_playwright() as p:
    B=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for n,W,H in(('pc',1280,800),('ph',844,390)):
        g=B.new_page(viewport={'width':W,'height':H},device_scale_factor=1.5 if n=='pc' else 2);g.on('pageerror',lambda e:E.append(str(e)));g.goto('file:///tmp/w/pub/index.html');g.wait_for_timeout(1500)
        for a in('home','isl','new','me','set'):
            g.evaluate("__show('%s')"%a);g.wait_for_timeout(1500);g.screenshot(path=f'/tmp/w/{n}_{a}.png')
    # 실제로 눌러 보기
    g=B.new_page(viewport={'width':844,'height':390},has_touch=True,device_scale_factor=2);g.on('pageerror',lambda e:E.append(str(e)));g.goto('file:///tmp/w/pub/index.html');g.wait_for_timeout(1200)
    st=lambda:g.evaluate("[cur,sel,typ]");R=[]
    tap(g,'.R .on [data-a=isl]');g.wait_for_timeout(330);g.screenshot(path='/tmp/w/t1.png');g.wait_for_timeout(1400);R.append(st())
    tap(g,'.L .on [data-a=pick1] >> nth=0');g.wait_for_timeout(1300);R.append(st());g.screenshot(path='/tmp/w/t2.png')
    tap(g,'.L .on .sl[data-a=pick2]');g.wait_for_timeout(1200);R.append(st());g.screenshot(path='/tmp/w/t3.png');tap(g,'.R .on [data-a=new]');g.wait_for_timeout(1500);tap(g,'.R .on [data-a=t2]');g.wait_for_timeout(900);R.append(st());g.screenshot(path='/tmp/w/t4.png')
    tap(g,'#bk button');g.wait_for_timeout(900);tap(g,'#bk button');g.wait_for_timeout(1300);R.append(st());tap(g,'.R .on [data-a=load]');g.wait_for_timeout(1500);g.screenshot(path='/tmp/w/t5.png');g.wait_for_timeout(2600);g.screenshot(path='/tmp/w/t6.png');g.wait_for_timeout(3000);R.append(st());print(R)
    g=B.new_page(viewport={'width':390,'height':844},has_touch=True);g.goto('file:///tmp/w/pub/index.html');g.wait_for_timeout(1500);g.screenshot(path='/tmp/w/t7.png');tap(g,'.R .on [data-a=me]');g.wait_for_timeout(1500);print('세로',g.evaluate('cur'))
    B.close()
print('오류',E)
A=Image.new('RGB',(5*640,400+296));
for r,(n,h) in enumerate((('pc',400),('ph',296))):
    for c,a in enumerate(('home','isl','new','me','set')):A.paste(Image.open(f'/tmp/w/{n}_{a}.png').convert('RGB').resize((636,h-4)),(c*640,r*400))
A.crop((0,0,1920,696)).save('/tmp/w/v1.png');A.crop((1280,0,3200,696)).save('/tmp/w/v2.png')

A=Image.new('RGB',(1920,900))
for i in range(6):A.paste(Image.open(f'/tmp/w/t{i+1}.png').convert('RGB').resize((636,294)),((i%3)*640,(i//3)*300))
A.paste(Image.open('/tmp/w/t7.png').convert('RGB').resize((138,298)),(0,600));A.save('/tmp/w/v3.png')
