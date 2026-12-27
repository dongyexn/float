import asyncio,sys,json;from serve import *
async def m():
    async with async_playwright() as p:
        b,pg=await open_page(p,'http://l/t.html',1600,1000);await pg.wait_for_function('window.ok',timeout=60000)
        for a in sys.argv[1:]:
            f,js=a.split('::',1);print(f,await pg.evaluate(js));await pg.screenshot(path=f)
        await b.close()
asyncio.run(m())
