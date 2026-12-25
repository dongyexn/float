import asyncio,sys,io,re
from playwright.async_api import async_playwright
from PIL import Image,ImageDraw
D='/mnt/user-data/outputs/facepng/v2/';S=(243,199,166)
# 원본 홍채 중심(500칸)
C=dict(M09=(303,240),M23=(308,215),M31=(303,235),M40=(321,215),F06=(274,271),F12=(306,262),F14=(308,240),F25=(309,251),F33=(306,240),F34=(309,251),F41=(307,262),F42=(306,280),F43=(311,251))
K=list(C)
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-sandbox']);pg=await b.new_page(viewport=dict(width=2048,height=1536));pg.on('pageerror',lambda e:print(e))
    await pg.set_content('<body style="margin:0;background:rgb(243,199,166)"><div id=a style="width:2048px;height:1536px"></div>')
    for f in('face2.js','presets.js'):await pg.add_script_tag(content=open('/home/claude/fp/'+f).read())
    R={}
    for k in K:
      await pg.evaluate("k=>a.innerHTML=FACE.el(FACE.F[k])",k);R[k]=Image.open(io.BytesIO(await pg.screenshot())).convert('RGB')
    def org(k):
      im=Image.open(D+k+'.png').convert('RGBA');bg=Image.new('RGBA',im.size,S+(255,));bg.alpha_composite(im);return bg.convert('RGB')
    ks=sys.argv[2:] or K
    if sys.argv[1]=='eye':
      n=2;w=500;h=590;o=Image.new('RGB',(4*w,-(-len(ks)//2)*h),S);d=ImageDraw.Draw(o)
      for i,k in enumerate(ks):
        x=i%2*2*w;y=i//2*h;ox=200;oy=120;cx,cy=C[k];X=200+cx*1.32;Y=330+cy*1.32;dx=605-X;dy=662-Y
        o.paste(org(k).crop((ox,oy,ox+660,oy+780)).resize((w,h),Image.LANCZOS),(x,y));q=R[k].crop((int(ox+dx),int(oy+dy),int(ox+dx)+660,int(oy+dy)+780)).resize((w,h),Image.LANCZOS);o.paste(q,(x+w,y));d.text((x+4,y+4),k,fill=0)
      o.save('/tmp/pe.png')
    else:
      w=500;h=375;o=Image.new('RGB',(4*w,-(-len(ks)//2)*h),S);d=ImageDraw.Draw(o)
      for i,k in enumerate(ks):
        x=i%2*2*w;y=i//2*h;o.paste(org(k).resize((w,h),Image.LANCZOS),(x,y));o.paste(R[k].resize((w,h),Image.LANCZOS),(x+w,y));d.text((x+4,y+4),k,fill=0)
      o.save('/tmp/pf.png')
asyncio.run(main())
