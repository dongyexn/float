# 표정 원본과 새 표정 나란히(둘 다 게임 조명 곡선)
import asyncio,io,sys
from playwright.async_api import async_playwright
from PIL import Image,ImageDraw
import numpy as np,re
D='/home/claude/fp/';O='/mnt/user-data/outputs/facepng/v2/';S=(239,223,204)
T=[float(v) for v in re.search(r"LIT:'([^']+)'",open(D+'face2.js').read())[1].split()];LUT=np.round(np.interp(np.arange(256),np.linspace(0,255,18),np.array(T)*255)).astype('uint8')
M=[('활짝','F28','F25'),('뿌듯','F29','F14'),('윙크','F21','F25'),('화남','M04','M40'),('삐짐','F37','F42'),('질색','U18','M44'),('슬픔','F17','M31'),('울음','F35','M31'),('훌쩍','F05','F06'),('놀람','F11','F07'),('깜짝','U06','M44'),('부끄러움','F26','M31'),('졸림','U17','M12'),('잠','U08','M44'),('쿨쿨','U23','F14'),('시큰둥','M06','M23'),('능청','U01','M44'),('꺅','U19','M44'),('메롱','U22','M44'),('반짝','F15','F25'),('반함','U10','M44'),('땀 삐질','U21','M44'),('덜덜','U16','M44'),('멍','U20','M44'),('군침','U11','M44'),('어질','U04','M44')]
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-sandbox']);pg=await b.new_page(viewport=dict(width=1024,height=768));pg.on('pageerror',lambda e:print(e))
    await pg.set_content('<body style="margin:0;background:rgb(239,223,204)"><div id=a style="width:1024px;height:768px"></div>')
    for f in('face2.js','presets.js'):await pg.add_script_tag(content=open(D+f).read())
    w,h=480,360;n=len(M);C=4
    sh=[Image.new('RGB',(C*w,7*h),S),Image.new('RGB',(C*w,6*h),S)]
    for i,(e,o,k) in enumerate(M):
      await pg.evaluate("([e,k])=>a.innerHTML=FACE.el({...FACE.F[k],x:'없음',...FACE.FX[e]})",[e,k]);N=Image.open(io.BytesIO(await pg.screenshot())).convert('RGB').resize((w,h),Image.LANCZOS)
      im=np.array(Image.open(O+o+'.png').convert('RGBA').resize((w*2,h*2),Image.LANCZOS));im[...,:3]=LUT[im[...,:3]];im=Image.fromarray(im).resize((w,h),Image.LANCZOS);g=Image.new('RGBA',(w,h),S+(255,));g.alpha_composite(im)
      t=0 if i<14 else 1;j=i-14*t;x=j%2*2*w;y=j//2*h;sh[t].paste(g.convert('RGB'),(x,y));sh[t].paste(N,(x+w,y));d=ImageDraw.Draw(sh[t]);d.text((x+4,y+4),o+' ORIGINAL',fill=0);d.text((x+w+4,y+4),str(i+1)+' NEW',fill=0)
    sh[0].save('/tmp/fx1.png');sh[1].save('/tmp/fx2.png')
asyncio.run(main())
