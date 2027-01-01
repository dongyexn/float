# 옷마다 한 장: 20품종 x 앉기·엎드리기·걷기 → 10열 6줄
import asyncio,sys;sys.path.insert(0,'.')
from serve import *
Ks=[int(x) for x in sys.argv[1].split(',')];pre=sys.argv[2]
async def one(p,L):
    b,pg=await open_page(p,'http://l/pets/n2/test/w.html',1600,1000);er=[];pg.on('pageerror',lambda e:er.append(str(e)));await pg.wait_for_function('window.ok',timeout=120000)
    while L:
        k=L.pop(0)
        await pg.evaluate("k=>shots(['sit','lie','walk'].flatMap((a,j)=>Object.keys(D).map((n,i)=>({n,c:0,a,v:a=='walk'?.5:0,ry:[.4,1.1,2.4,1.9][(i+j)%4],el:.16,ds:2.3,ty:a=='lie'?.3:.42,w:{st:[k,i%3]}}))),10,{asp:1.04})",k)
        await pg.screenshot(path=f'{pre}{k}.png',timeout=280000)
    print(er);await b.close()
async def m():
    async with async_playwright() as p:await asyncio.gather(*[one(p,Ks) for _ in range(1)])
asyncio.run(m())
