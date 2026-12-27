import asyncio,sys;from serve import *
async def m():
    async with async_playwright() as p:
        b,pg=await open_page(p,'http://l/pub/index.html',1280,760)
        await pg.wait_for_function('window.__v',timeout=120000);await pg.evaluate('__v.stop=1')
        async def go(f,js,sec=1.5,w=None):
            if w:await pg.set_viewport_size({'width':w[0],'height':w[1]})
            await pg.evaluate('(async()=>{'+js+f';for(let i=0;i<{int(sec*40)};i++)__v.step(1/40);for(let i=0;i<60;i++){{__v.cam.a=__v.cam.ta;__v.cam.e=__v.cam.te;__v.cam.d=__v.cam.td}}__v.draw(.05)}})()');await pg.screenshot(path=f)
        await go('v1.png','');await go('v2.png',"__v.S.m='all';await __v.setup()");await go('v3.png',"__v.S.m='cmp';await __v.setup()")
        await go('v4.png',"__v.S.a='sit';__v.ui()");await go('v5.png',"__v.pick('kshort');__v.S.a='paw';__v.ui()");await go('v6.png',"__v.hill(1);__v.pick('corgi');__v.S.a='walk';__v.ui()",3)
        await go('v7.png',"__v.pick('persian')",1.5,(390,844));await go('v8.png',"__v.S.m='all';await __v.setup()",1.5,(844,390))
        await b.close()
asyncio.run(m())
