"""입힌 모습 찍기: python3 w.py 그림.png "shots([...],열,{asp})" … (그림과 식을 번갈아)"""
import asyncio,sys;from serve import *
async def m():
    async with async_playwright() as p:
        b,pg=await open_page(p,'http://l/pets/n2/test/w.html',1600,1000)
        await pg.wait_for_function('window.ok',timeout=120000)
        for i in range(1,len(sys.argv),2):
            try:print(sys.argv[i],str(await pg.evaluate(sys.argv[i+1]))[:1500])
            except Exception as e:print('E',str(e)[:900])
            await pg.screenshot(path=sys.argv[i],timeout=180000)
        await b.close()
asyncio.run(m())
