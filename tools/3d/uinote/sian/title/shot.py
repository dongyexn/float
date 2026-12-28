import sys
from playwright.sync_api import sync_playwright
from PIL import Image
E=[]
with sync_playwright() as p:
    B=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for n,W,H in(('pc',1280,800),('ph',844,390)):
        g=B.new_page(viewport={'width':W,'height':H},device_scale_factor=1.5 if n=='pc' else 2);g.on('pageerror',lambda e:E.append(str(e)));g.goto('file:///tmp/w/pub/index.html');g.wait_for_timeout(1200);g.add_style_tag(content='#pk{display:none!important}')
        for a in('home','isl','new','me','set','load'):
            g.evaluate("__show('%s')"%a);g.wait_for_timeout(1500 if a!='load' else 4300);g.screenshot(path=f'/tmp/w/{n}_{a}.png')
        g.evaluate("clearTimeout(show.t);show('isl');go('isl',2)");g.wait_for_timeout(1200);g.screenshot(path=f'/tmp/w/{n}_emp.png')
        for k,z in(('2',"LO='b'"),('3',"LO='c'"),('4',"LO='d'")):g.evaluate(z+";cur='home';build();pks()");g.wait_for_timeout(1500);g.screenshot(path=f'/tmp/w/{n}_s{k}.png')
    B.close()
print('오류',E)
for o,L in(('v1',('home','isl','new')),('v2',('emp','me','load')),('v3',('s2','s3','set'))):
    A=Image.new('RGB',(1920,700))
    for c,a in enumerate(L):
        A.paste(Image.open(f'/tmp/w/pc_{a}.png').convert('RGB').resize((636,397)),(c*640,0));A.paste(Image.open(f'/tmp/w/ph_{a}.png').convert('RGB').resize((636,294)),(c*640,402))
    A.save(f'/tmp/w/{o}.png')
