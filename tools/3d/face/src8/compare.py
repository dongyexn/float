import asyncio,io,sys
from playwright.async_api import async_playwright
from PIL import Image,ImageDraw
D='/home/claude/fp/v8/';K=sys.argv[1].split();box=(180,150,1868,1260) if len(sys.argv)<3 else eval(sys.argv[2]);W=660
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-sandbox']);pg=await b.new_page(viewport=dict(width=2048,height=1536));await pg.set_content('<body style="margin:0;background:#eeddcb"><div id=a></div>')
    for f in('face.js','presets.js'):await pg.add_script_tag(content=open(D+f).read())
    R=[]
    for k in K:
      await pg.evaluate("k=>{a.innerHTML='<svg xmlns=\"http://www.w3.org/2000/svg\" style=\"display:block\" width=2048 viewBox=\"0 0 2048 1536\">'+FACE.svg(FACE.F[k])+'</svg>'}",k);im=Image.open(io.BytesIO(await pg.screenshot())).convert('RGB')
      q=Image.open('/mnt/user-data/outputs/facepng/v2/%s.png'%k).convert('RGBA');bg=Image.new('RGBA',q.size,(238,221,203,255));bg.alpha_composite(q);u=bg.convert('RGB');h=int(W*(box[3]-box[1])/(box[2]-box[0]));r=Image.new('RGB',(W*2,h))
      for i,x in enumerate((u,im)):r.paste(x.crop(box).resize((W,h),Image.LANCZOS),(i*W,0))
      ImageDraw.Draw(r).text((5,5),k+'  original | new',fill=(200,0,0));R.append(r)
    n=len(R);C=2 if n>4 else 1;h=R[0].size[1];o=Image.new('RGB',(W*2*C,h*(-(-n//C))));[o.paste(x,(i%C*W*2,i//C*h)) for i,x in enumerate(R)];o.save('/tmp/cmp8.png')
asyncio.run(main())
