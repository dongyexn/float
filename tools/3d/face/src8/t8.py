import asyncio,sys,io,json
from playwright.async_api import async_playwright
from PIL import Image,ImageDraw,ImageFont
D='/home/claude/float/tools/3d/face/'
async def main(items,out,C=5,lit=0,vb='100 120 1848 1200',w=420):
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-sandbox']);h=int(w*float(vb.split()[3])/float(vb.split()[2]));pg=await b.new_page(viewport=dict(width=w,height=h));E=[];pg.on('pageerror',lambda e:print('ERR',str(e)[:300]))
    await pg.set_content('<body style="margin:0;background:#eeddcb"><div id=a></div>')
    for f in('face.js','presets.js'):await pg.add_script_tag(content=open(D+f).read())
    n=-(-len(items)//C);o=Image.new('RGB',(C*w,n*h));f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',16)
    for i,(t,js) in enumerate(items):
      ms=await pg.evaluate("([j,vb,l])=>{const f=eval('('+j+')'),t=performance.now(),s=FACE.svg(f,l);const d=performance.now()-t;a.innerHTML='<svg xmlns=\"http://www.w3.org/2000/svg\" style=\"display:block\" width=\"100%\" viewBox=\"'+vb+'\">'+s+'</svg>';return d}",[js,vb,lit]);im=Image.open(io.BytesIO(await pg.screenshot())).convert('RGB');o.paste(im,(i%C*w,i//C*h));ImageDraw.Draw(o).text((i%C*w+6,i//C*h+3),t+' %.0fms'%ms,fill=(0,0,0),font=f)
    o.save(out)
if __name__=='__main__':
  K=sys.argv[1].split()
  it=[(k,"FACE.F.%s"%k) for k in K]
  if len(sys.argv)>2:it=eval(sys.argv[2])
  asyncio.run(main(it,'/tmp/t5.png'))
