import asyncio;from serve import *
async def m():
    async with async_playwright() as p:
        b,pg=await open_page(p,'http://l/old.html',1500,900);await pg.wait_for_function('window.ok',timeout=60000)
        for k,st in(('dog',.096/.186),('cat',.105/.19)):
            for sp in(.05,.13,.16,.35,.5):
                S={'dog':.186,'cat':.19}[k];R=(await pg.evaluate(f"meas('{k}','Walk')"))['out'];ts=max(.9,min(4,sp/{'dog':.096,'cat':.105}[k]));v=sp/S/ts/24 # 한 칸(1/24바퀴)에 몸이 간 거리
                sl=tot=0
                for n in R[0]['f']:
                    f=[o['f'][n] for o in R];lo=min(y for y,_ in f)
                    for i in range(24):
                        a,c=f[i],f[(i+1)%24]
                        if c[1]<a[1] or a[0]<lo+.006: sl+=abs(c[1]-a[1]+v);tot+=v
                print(k,sp,'미끄럼 %.0f%%'%(sl/tot*100))
        await b.close()
asyncio.run(m())
