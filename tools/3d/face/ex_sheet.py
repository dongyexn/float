# 꾸밈 시트(게임 머리 위)
import asyncio,os,io
from playwright.async_api import async_playwright
from PIL import Image,ImageDraw,ImageFont
D='/home/claude/fp/'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-sandbox']);pg=await b.new_page(viewport=dict(width=1100,height=900),device_scale_factor=2);pg.on('pageerror',lambda e:print(e))
    await pg.set_content('<body style="margin:0"><div id=a style="position:relative;width:720px;height:720px;overflow:hidden;background:#8fd6f5"></div>')
    for f in('face2.js','presets.js','assets.js'):await pg.add_script_tag(content=open(D+f).read())
    X=await pg.evaluate("[...Object.keys(FACE.EX).slice(0),'볼터치','볼터치 반짝','볼터치 클로버','빨간 빗금','얼굴 가득']");X=[x for x in X if x!='없음'];w=400;C=8;n=-(-len(X)//C);o=Image.new('RGB',(C*w,n*323));f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',18)
    for i,x in enumerate(X):
      await pg.evaluate("([x,i])=>{const [l,t,w,h]=HEADS.m,H=HEADS.h[i%2?3:0],F={...FACE.F[i%2?'F33':'M44'],...(x in FACE.EX?{x}:{c:x})};a.innerHTML=`<img src='${H[1]}' style='position:absolute;inset:0;width:100%'><div>${FACE.el(F)}</div><img src='${H[2]}' style='position:absolute;inset:0;width:100%'>`;Object.assign(a.querySelector('svg').style,{position:'absolute',left:l+'%',top:t+'%',width:w+'%',height:h+'%'})}",[x,i]);await pg.wait_for_timeout(60)
      im=Image.open(io.BytesIO(await (await pg.query_selector('#a')).screenshot())).convert('RGB').crop((150,520,1290,1440)).resize((w,323),Image.LANCZOS);o.paste(im,(i%C*w,i//C*323));ImageDraw.Draw(o).text((i%C*w+6,i//C*323+4),x,fill=(0,0,0),font=f)
    o.save('/tmp/xs.png')
asyncio.run(main())
