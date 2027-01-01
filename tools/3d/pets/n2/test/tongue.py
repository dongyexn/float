"""혀 비율 재기(OpenCV): python3 tongue.py — 입 벌린 정면을 품종마다 찍어 입안(빨강)과 혀(분홍)의 화소로 [혀 윗선, 혀 끝, 혀 폭] / 입안 폭을 잰다. 기준은 리트리버(2027-01-01 사용자)"""
import asyncio,sys;from serve import *;import cv2,numpy as np
N=['golden','mix','shiba','jindo','corgi','poodle','bichon','malt','pom','shih','dachs','chi','beagle','husky']
def meas(im):
    h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV).astype(int);H,S,V=h[...,0],h[...,1],h[...,2];rd=((H<7)|(H>172))&(S>150)&(V>95)&(V<215);pk=((H<8)|(H>168))&(S>50)&(S<125)&(V>190)
    f=lambda m:(lambda n,l,s,c:l==1+np.argmax(s[1:,4]) if n>1 else m*0)(*cv2.connectedComponentsWithStats(m.astype(np.uint8)))
    pk=f(pk);yy,xx=np.nonzero(pk);cx=int(np.median(xx)) if len(xx) else 0;w=xx.max()-xx.min()+1 if len(xx) else 1;rd=cv2.morphologyEx(rd.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))>0;rd[:, :max(0,cx-int(w*2.2))]=0;rd[:,cx+int(w*2.2):]=0;ry,rx=np.nonzero(rd)
    if not len(yy) or not len(ry):return None
    E=np.array([(np.nonzero(r)[0].max()-np.nonzero(r)[0].min()) if r.any() else 0 for r in rd]);W=E.max()+1;y0=np.median(np.nonzero(E>=W*.96)[0])# 기준 높이: 입안이 가장 넓은 줄
    return [(yy.min()-y0)/W,(yy.max()-y0)/W,w/W,(ry.max()-y0)/W,W]
async def run(pg,N):
    o={}
    for n in N:
        await pg.evaluate("n=>shots([.44,.5,.56].map(ty=>({n,c:0,a:'happy',v:0,sec:1.3,ry:0,el:0,ds:1.3,ty})),3,{asp:1})",n);im=cv2.imdecode(np.frombuffer(await pg.screenshot(),np.uint8),1)
        R=[x for x in (meas(im[:533,k*533:(k+1)*533]) for k in range(3)) if x];o[n]=max(R,key=lambda r:r[4]) if R else None
    return o
async def m():
    """python3 tongue.py fit → 리트리버 비율이 되도록 [올림, 폭, 길이]를 푼다"""
    async with async_playwright() as p:
        b,pg=await open_page(p,'http://l/pets/n2/test/w.html',1600,1000);await pg.wait_for_function('window.ok',timeout=180000)
        g=(await run(pg,['golden']))['golden'];print('golden',g);T={'poodle':[.025,1,1]};T={n:T.get(n,[.008,1,1]) for n in N[1:]}
        if 'fit' in sys.argv:
            for it in range(6):
                await pg.evaluate('t=>{globalThis.TGX=t}',T);o=await run(pg,N[1:])
                for n,r in o.items():
                    if not r:print('?',n);continue
                    U=2850/r[4];ds=(g[1]-g[0])/(r[1]-r[0]);T[n][1]*=(g[2]/r[2])**.9;T[n][2]*=ds**.9;e=(r[0]-g[0])/U;T[n][0]+=e*.8
                print(it,{n:[round(float(v),2) for v in r[:3]] for n,r in o.items() if r})
            print('{'+','.join('%s:[%.4f,%.2f,%.2f]'%(n,*v) for n,v in T.items())+'}')
        else:
            o=await run(pg,N[1:]);[print(n,[round(float(v),3) for v in r] if r else None) for n,r in o.items()]
        await b.close()
asyncio.run(m())
