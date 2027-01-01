"""안쪽 보임 검사: python3 inner.py 결과.json [옷 번호들] — 옷 × 20품종 × 동작 × 각도에서 천의 안면이 보이는 화소"""
import asyncio,sys,json;from serve import *
KS=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else list(range(22))
V=[[.5,.1],[1.57,.35],[3.14,.9],[-2.2,-.05],[-.7,.55]];A=['stand','sit','happy','lie','sleep','stretch','paw','eat','sniff','walk']
async def one(p,L,out):
    while L:
        b,pg=await open_page(p,'http://l/pets/n2/test/w.html',400,300);await pg.wait_for_function('window.ok',timeout=180000)
        for _ in range(20):
            if not L:break
            k,n=L.pop(0);out[f'{k}|{n}']=await pg.evaluate('([k,n,V,A])=>inner(n,{st:[k,0]},V,A)',[k,n,V,A])
        await b.close()
async def m():
    async with async_playwright() as p:
        b,pg=await open_page(p,'http://l/pets/n2/test/w.html',400,300);await pg.wait_for_function('window.ok',timeout=180000);N=await pg.evaluate('Object.keys(D)');nm=await pg.evaluate('WEAR.st.map(x=>x.k)');await b.close()
        L=[(k,n) for k in KS for n in N];out={};await asyncio.gather(*[one(p,L,out) for _ in range(2)])
    json.dump(out,open(sys.argv[1],'w'))
    for k in KS:
        R=sorted([(r[3],n,*r[:3]) for n in N for r in out[f'{k}|{n}']],reverse=True);Q=sorted([(r[4],n,*r[:3]) for n in N for r in out[f'{k}|{n}']],reverse=True);print(k,nm[k],'뚫림',' '.join('%s/%s/%.1f:%d'%(r[1],r[2],r[3],r[0]) for r in Q[:4]),'| 안쪽 평균 %.1f'%(sum(r[0] for r in R)/len(R)),' '.join('%s/%s/%.1f,%.1f:%d'%(r[1],r[2],r[3],r[4],r[0]) for r in R[:5]))
asyncio.run(m())
