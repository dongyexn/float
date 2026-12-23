# 손·발·얼굴과 벽 사이 거리(벽타기), 박수 때 두 손 사이(페이지 안에서 잰다)
import asyncio,json
from playwright.async_api import async_playwright
JS="""()=>{const o=[],A=F=>{const g=F.m.bodyD.m.geometry.attributes.position.array,J=F.m.bodyD.J,W=F.m.bodyD.W,h=F.m.head.m.geometry.attributes.position.array,s=F.m.shoe.m.geometry.attributes.position.array,ix=F.ix,mx=(a,f)=>{let m=-9;for(let i=0;i<a.length/3;i++)if(f(i))m=Math.max(m,a[i*3+2]);return m;};const hand=n=>mx(g,i=>J[i*4]===ix[n]&&W[i*4]>200);let hi=9,ho=-9;for(let i=0;i<g.length/3;i++){if(J[i*4]===ix.handL&&W[i*4]>200)hi=Math.min(hi,g[i*3]);if(J[i*4]===ix.handR&&W[i*4]>200)ho=Math.max(ho,g[i*3]);}const sj=F.m.shoe.J;return{hL:hand('handL'),hR:hand('handR'),face:mx(h,()=>true),fL:mx(s,i=>s[i*3]>0),fR:mx(s,i=>s[i*3]<0),gap:hi-ho};};
const F=__F[1];Object.assign(__S,{mv:'climb',dress:true});__ap();for(let k=0;k<10;k++){__draw(k/10/1.12);const a=A(F);o.push(['climb',k/10,...['hL','hR','fL','fR','face'].map(n=>+(.205-a[n]).toFixed(3))]);}
__S.mv='clap';__ap();for(let k=0;k<10;k++){__draw(k/10/2.6);o.push(['clap',k/10,+A(F).gap.toFixed(3)]);}return o;}"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=await b.new_page(viewport={'width':300,'height':300})
    async def rt(r):
      u=r.request.url
      if 'three@0.160.0/' in u:return await r.fulfill(path='/home/claude/float/tools/3d/node_modules/three/'+u.split('three@0.160.0/')[1],content_type='application/javascript')
      if u.startswith('http://l/'):return await r.fulfill(path='/home/claude/new/index.html',content_type='text/html')
      await r.abort()
    await pg.route('**/*',rt);await pg.add_init_script('window.__T=1');await pg.goto('http://l/');await pg.wait_for_function('window.__ok===1',timeout=60000)
    for r in await pg.evaluate(JS):print(*r)
    await b.close()
asyncio.run(main())
