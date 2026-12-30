import asyncio;from serve import *
async def m():
    async with async_playwright() as p:
        b,pg=await open_page(p,'http://l/t.html',900,600);await pg.wait_for_function('window.ok',timeout=60000);await pg.evaluate(open('sway.js').read());print(await pg.evaluate('sway()'));await b.close()
asyncio.run(m())
