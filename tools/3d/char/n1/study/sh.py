import sys,json,base64,io
from playwright.sync_api import sync_playwright
from PIL import Image
# sh.py out.png W H cols  k,ry,zoom,cy,toon,rx ...
o,W,H,c=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);I=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);g=b.new_page(viewport=dict(width=W,height=H));g.on('pageerror',lambda e:print('ERR',e));g.on('console',lambda m:print(m.text[:200]) if m.type=='error' else 0)
    g.goto('file:///home/claude/new/pp/out.html?shot=1');g.wait_for_function('window.READY',timeout=90000)
    for a in sys.argv[5:]:k,r,z,y,t,x=a.split(',');u=g.evaluate('a=>go(...a)',[k,float(r),float(z),float(y),t=='1',float(x)]);I.append(Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))))
    b.close()
s=Image.new('RGB',(W*c,H*((len(I)+c-1)//c)))
for i,a in enumerate(I):s.paste(a,(i%c*W,i//c*H))
s.save(o)
