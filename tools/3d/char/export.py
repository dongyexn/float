# 캐릭터 수정 에디터(cloth-editor/index.html)를 헤드리스로 열어 게임 주민 데이터(pack.json)를 뽑는다.
# 몸(쉬는 자세)·뼈·옷 껍데기(상의 4 × 하의 7 조합, 같은 모양은 한 번)·덮인 몸 면·옷 셰이더 조각·꾸미기 목록. 에디터를 고친 뒤 다시 돌린다.
# python3 tools/3d/char/export.py [three.min.js 경로(r128)]
import asyncio,os,sys,json
from playwright.async_api import async_playwright
D=os.path.dirname(os.path.abspath(__file__));ED=os.path.join(os.path.dirname(D),'cloth-editor','index.html')
TH=sys.argv[1] if len(sys.argv)>1 else None
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=await b.new_page(viewport={'width':700,'height':700});pg.on('pageerror',lambda e:print('ERR',str(e)[:400]))
    if TH: await pg.route('**/three.min.js',lambda r:r.fulfill(path=TH,content_type='application/javascript'))
    await pg.route('https://cdn.jsdelivr.net/npm/@fontsource/**',lambda r:r.abort())
    await pg.route('http://e/**',lambda r:r.fulfill(path=ED,content_type='text/html'));await pg.goto('http://e/index.html');await pg.wait_for_function('window.__ready===1',timeout=90000)
    r=await pg.evaluate('async()=>{'+open(os.path.join(D,'export.js'),encoding='utf-8').read()+'}')
    open(os.path.join(D,'pack.json'),'w').write(r);print('pack.json',len(r))
    await b.close()
asyncio.run(main())
