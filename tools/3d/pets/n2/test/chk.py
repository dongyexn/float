"""이음부 검사: python3 chk.py 결과.json '{"이름":{"st":[0,0]},…}' [동시 몇 개] — 옷에 둘러싸인 틈을 만 분율로"""
import asyncio,sys,json;from serve import *
W=list(json.loads(sys.argv[2]).items());J=int(sys.argv[3]) if len(sys.argv)>3 else 4
async def one(p,L,out):
    b,pg=await open_page(p,'http://l/pets/n2/test/w.html',400,300)
    await pg.wait_for_function('window.ok',timeout=120000);N=await pg.evaluate('Object.keys(D)')
    while L:
        k,w,n=L.pop(0)
        try:out.update(await pg.evaluate('([k,w,n])=>chkAll([[k,w]],[n])',[k,w,n]))
        except Exception as e:out[k+'|'+n]=[9999,str(e)[:160]]
    await b.close()
async def m():
    async with async_playwright() as p:
        b,pg=await open_page(p,'http://l/pets/n2/test/w.html',400,300);await pg.wait_for_function('window.ok',timeout=120000);N=await pg.evaluate('Object.keys(D)');await b.close()
        L=[(k,w,n) for k,w in W for n in N];out={};await asyncio.gather(*[one(p,L,out) for _ in range(J)]);json.dump(out,open(sys.argv[1],'w'),ensure_ascii=False)
    for k,_ in W:
        r={x.split('|')[1]:v for x,v in out.items() if x.startswith(k+'|')};bad=sorted(r.items(),key=lambda q:-q[1][0])[:6]
        print(k,'평균 %.0f'%(sum(v[-1] if len(v)>5 else 999 for v in r.values())/len(r)),' 나쁜 순:',' '.join(f"{n}:{v[0]}({v[1]}{v[2] if len(v)>2 else ''})" for n,v in bad))
asyncio.run(m())
