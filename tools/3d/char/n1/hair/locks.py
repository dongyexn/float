# 다발을 하나씩 떼어 앞·옆·끝 세 방향으로 찍는다 → 검사표
import asyncio,io,json,sys,math
from playwright.async_api import async_playwright
from PIL import Image,ImageDraw,ImageFont
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=await b.new_page(viewport={'width':300*2+330,'height':900});err=[];pg.on('pageerror',lambda e:err.append(str(e)))
    async def rt(r):
      u=r.request.url
      if 'three@0.160.0/' in u:return await r.fulfill(path='/home/claude/float/tools/3d/node_modules/three/'+u.split('three@0.160.0/')[1],content_type='application/javascript')
      if u.startswith('http://l/'):return await r.fulfill(path='/home/claude/new/index.html',content_type='text/html')
      await r.abort()
    await pg.set_viewport_size({'width':930,'height':300});await pg.route('**/*',rt);await pg.add_init_script('window.__T=1');await pg.goto('http://l/');await pg.wait_for_function('window.__ok===1',timeout=60000)
    L=await pg.evaluate("__F[1].m[__S.hs].lk");await pg.evaluate("()=>{for(const k in __F[1].m)if(!k.startsWith('hair'))__F[1].m[k].m.material.visible=false;}")
    ids=[i for i,l in enumerate(L) if l['g']>=0 and '왼쪽 밑층' not in l['n'] and l['n'][:4]!='왼쪽 컬'];T=[]
    fo=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',18) if __import__('os').path.exists('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc') else None
    for i in ids:
      c=L[i]['c'];az=math.atan2(c[0],c[2]);row=Image.new('RGB',(600,300))
      for k,(da,rx) in enumerate(((0,.35),(1.35,.1))):
        ry=-az+da;await pg.evaluate("([i,ry,rx,y,x])=>{Object.assign(__S,{lk:i,ry,rx,ex:0,view:'hd'});window.__Z=[[x,y,0],.30];__ap();__draw(0);}",[i,ry,rx,c[1]-.02,c[0]*math.cos(ry)+c[2]*math.sin(ry)])
        im=Image.open(io.BytesIO(await pg.locator('#v').screenshot())).convert('RGB');row.paste(im.crop((300,0,600,300)),(k*300,0))
      d=ImageDraw.Draw(row);d.text((6,4),f"{i} "+(L[i]['n'] if fo else str(L[i]['g'])),fill=(200,20,20),font=fo);T.append(row)
    n=4;h=-(-len(T)//n);o=Image.new('RGB',(600*n,300*h),'white')
    for j,m in enumerate(T):o.paste(m,(j%n*600,j//n*300))
    o.save('/home/claude/new/hair/locks.png');print(len(T),err);await b.close()
asyncio.run(main())
