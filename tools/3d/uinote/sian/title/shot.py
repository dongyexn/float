from playwright.sync_api import sync_playwright
from PIL import Image
E=[]
with sync_playwright() as p:
    B=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for n,W,H in(('pc',1280,800),('ph',844,390)):
        g=B.new_page(viewport={'width':W,'height':H},device_scale_factor=1.5 if n=='pc' else 2);g.on('pageerror',lambda e:E.append(str(e)));g.goto('file:///tmp/w/pub/index.html');g.wait_for_timeout(1500);g.screenshot(path=f'/tmp/w/{n}_bar.png');g.add_style_tag(content='#pk{display:none!important}')
        for t in(6.4,10,17.7,21.5):
            g.evaluate(f"__t({t})");g.wait_for_timeout(400);g.screenshot(path=f'/tmp/w/{n}_t{t}.png')
        
        for k in(2,3):
          g.evaluate(f"OE.dataset.k='{k}'")
          for t in(10,21.5):
            g.evaluate(f"__t({t})");g.wait_for_timeout(700);g.screenshot(path=f'/tmp/w/{n}_k{k}_{t}.png')
        for a,t in(('isl',17.7),('new',10),('me',21.5),('set',10),('load',10)):
            g.evaluate(f"__t({t});__show('{a}')");g.wait_for_timeout(1500 if a!='load' else 4300);g.screenshot(path=f'/tmp/w/{n}_{a}.png')
    B.close()
print('오류',E)
def sheet(o,L,w=636):
    A=Image.new('RGB',(w*3+12,(397+294+10)*((len(L)+2)//3)))
    for i,a in enumerate(L):
        x,y=i%3*(w+4),i//3*701;A.paste(Image.open(f'/tmp/w/pc_{a}.png').convert('RGB').resize((w,397)),(x,y));A.paste(Image.open(f'/tmp/w/ph_{a}.png').convert('RGB').resize((w,294)),(x,y+401))
    A.save(o)
sheet('/tmp/w/v1.png',['t10','k2_10','k3_10','t21.5','k2_21.5','k3_21.5']);sheet('/tmp/w/v2.png',['isl','new','me','set','load','bar'])
