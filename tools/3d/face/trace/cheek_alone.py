import asyncio,io
from playwright.async_api import async_playwright
from PIL import Image
D='/home/claude/fp/'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-sandbox']);pg=await b.new_page(viewport=dict(width=1024,height=768));await pg.set_content('<body style="margin:0;background:#eeddcb"><div id=a></div>')
    for f in('tr.js','face3.js','presets3.js'):await pg.add_script_tag(content=open(D+f).read())
    o=Image.new('RGB',(2000,1100))
    for i,k in enumerate(['F34','F43']):
      for j,m in enumerate(['{...FACE.F[k],sh:"",gag:"점눈"}','{...FACE.F.M31,c:FACE.F[k].c}']):
        await pg.evaluate("k=>{a.innerHTML='<svg xmlns=\"http://www.w3.org/2000/svg\" width=1024 viewBox=\"0 0 2048 1536\">'+FACE.svg("+m+")+'</svg>'}",k)
        im=Image.open(io.BytesIO(await pg.screenshot())).convert('RGB').crop((120,340,904,640));o.paste(im.resize((1000,383)).resize((1000,383)),(j*1000,i*400))
    o.crop((0,0,2000,800)).save('/tmp/ck.png')
asyncio.run(main())
