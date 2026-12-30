import asyncio,sys,json;from serve import *
async def m():
    async with async_playwright() as p:
        b,pg=await open_page(p,'http://l/t.html',1600,1000);await pg.wait_for_function('window.ok',timeout=60000);await pg.evaluate(open('test.js').read())
        for o in await pg.evaluate('verify()'):print(json.dumps(o))
        await b.close()
asyncio.run(m())
