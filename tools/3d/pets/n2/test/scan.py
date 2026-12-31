"""전수 검사: python3 scan.py 결과.json all 또는 차림들(st0,st15.1,nk2,fc0,..) [품종들] — 품종 × 동작 열 가지 × 네 방향. 값 = 몸이 비치는 구멍 화소 + 평소보다 늘어난 조각 수 x 2"""
import asyncio,sys,json,time;from serve import *
P=lambda x:(x[:2],int(x[2:].split('.')[0]),int((x[2:]+'.0').split('.')[1]))
ALL=[f'st{i}' for i in range(22)]+['st4.1','st15.1','st15.2','st19.1','st19.2']+[f'nk{i}' for i in range(5)]+[f'hd{i}' for i in range(14)]+[f'fc{i}' for i in range(6)]
Ks=ALL if sys.argv[2]=='all' else [x if x[0].isalpha() else 'st'+x for x in sys.argv[2].split(',')];NS=sys.argv[3].split(',') if len(sys.argv)>3 else None
async def one(p,L,out):
    while L:
        b,pg=await open_page(p,'http://l/pets/n2/test/w.html',400,300);await pg.wait_for_function('window.ok',timeout=180000)
        for _ in range(20):# 메모리가 쌓이지 않게 스무 번마다 새 창
            if not L:break
            k,n=L.pop(0)
            try:out[f'{k}|{n}']=await pg.evaluate('([t,i,c,n])=>scan(n,{[t]:[i,c]})',[*P(k),n])
            except Exception as e:out[f'{k}|{n}']=str(e)[:200]
        await b.close()
async def m():
    async with async_playwright() as p:
        b,pg=await open_page(p,'http://l/pets/n2/test/w.html',400,300);await pg.wait_for_function('window.ok',timeout=180000);N=NS or await pg.evaluate('Object.keys(D)');nm={k:await pg.evaluate('([t,i,c])=>WEAR[t][i].n+(c?"("+WEAR[t][i].c[c][0]+")":"")',list(P(k))) for k in Ks};await b.close()
        L=[(k,n) for k in Ks for n in N];out={};t=time.time();await asyncio.gather(*[one(p,L,out) for _ in range(2)])
    json.dump(out,open(sys.argv[1],'w'));A=[]
    for q,R in out.items():
        k,n=q.split('|')
        if isinstance(R,str):print('실패',q,R);continue
        md={v:sorted(r[4] for r in R if r[1]==v)[len(R)//8] for v in range(4)}# 조각 수는 그 옷의 보통 값에서 얼마나 늘었는지로 본다
        hd={v:sorted(r[2] for r in R if r[1]==v)[len(R)//10] for v in range(4)}# 귀 구멍·리본 고리처럼 늘 있는 틈은 뺀다
        for r in R:A.append((r[2]-hd[r[1]]+2*max(0,r[4]-md[r[1]]-8),nm[k],n,*r[:2],r[2],r[4]-md[r[1]],r[5],k))
    A.sort(key=lambda r:-r[0]);print('검사',len(A),'장면 %.0f초'%(time.time()-t))
    json.dump(A[:400],open(sys.argv[1]+'.top','w'),ensure_ascii=False)
    for k in Ks:
        S=[a for a in A if a[8]==k];print(nm[k],'평균 %.1f'%(sum(a[0] for a in S)/len(S)),'30넘음',sum(a[0]>30 for a in S),' '.join(f'{a[2]}/{a[3]}/{a[4]}:{a[5]}+{a[6]}' for a in S[:9]))
asyncio.run(m())
