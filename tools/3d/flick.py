"""동작 연속 화면 깜빡임 찾기: python3 flick.py 춤,걷기 60 이름표 — char/dress_view.py로 만든 페이지(O 폴더)를 가짜 시계로 1/60초씩 넘기며 모두 찍는다"""
import asyncio,sys,os,time,base64,json,cv2,numpy as np
from playwright.async_api import async_playwright
O='/home/claude/dressview';N='/home/claude/float/tools/3d/node_modules/three';ACT=sys.argv[1].split(',');NF=int(sys.argv[2]);TAG=sys.argv[3];PRE=sys.argv[4] if len(sys.argv)>4 else ''
INIT="""(()=>{const pn=performance.now.bind(performance),ra=window.requestAnimationFrame.bind(window);window.__vt=null;performance.now=()=>window.__vt==null?pn():window.__vt;let Q=[],id=1e6;window.requestAnimationFrame=f=>{if(window.__vt==null)return ra(f);Q.push([++id,f]);return id;};const ca=window.cancelAnimationFrame.bind(window);window.cancelAnimationFrame=i=>{Q=Q.filter(q=>q[0]!==i);ca(i);};
window.__vgo=()=>{window.__vt=pn();};window.__vf=(ms)=>{window.__vt+=ms;const q=Q;Q=[];for(const [,f] of q)f(window.__vt);};})();"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport={'width':900,'height':520});pg.on('pageerror',lambda e:print('ERR',str(e)[:300]));await pg.add_init_script(INIT)
        async def rt(r):
            u=r.request.url
            f=os.path.join(N,u.split('three@0.160.0/')[1]) if 'three@' in u else os.path.join(O,u.split('http://l/')[1].split('?')[0] or 'index.html')
            if not os.path.exists(f):return await r.fulfill(status=404,body='')
            await r.fulfill(body=open(f,'rb').read(),content_type='text/html' if f.endswith('html') else 'application/javascript' if f.endswith('js') else 'application/json')
        await pg.route('**/*',rt);await pg.goto('http://l/',timeout=120000)
        await pg.wait_for_function('window.__DVB&&window.__DV.cz()',timeout=150000,polling=1000);await pg.wait_for_timeout(8000)
        if PRE:await pg.evaluate(PRE)
        await pg.evaluate("__vgo()");await pg.wait_for_timeout(1500)
        for a in ACT:
            await pg.evaluate("n=>{const b=[...document.querySelectorAll('.czact button')].find(b=>b.getAttribute('aria-label')===n);if(b)b.click();}",a)
            F=[];M=[];t=time.time()
            for i in range(NF):
                r=await pg.evaluate("""async()=>{__vf(16.7);const cv=document.querySelector('canvas#cv')||document.querySelector('canvas'),c=window.__c2||(window.__c2=document.createElement('canvas'));const k=cv.width/innerWidth;c.width=330;c.height=330;c.getContext('2d').drawImage(cv,130*k,60*k,330*k,330*k,0,0,330,330);const p=__DV.me(),fm=p.b15.g.getObjectByName('face01'),h=p.b15.g.getObjectByName('head');await new Promise(r=>setTimeout(r,0));return [c.toDataURL('image/png'),fm.material.id,fm.geometry.id,h.quaternion.toArray().map(v=>+v.toFixed(4)),p.b15.g.visible];}""")
                F.append(cv2.imdecode(np.frombuffer(base64.b64decode(r[0].split(',')[1]),np.uint8),1));M.append(r[1:])
            np.savez_compressed(f'/tmp/w/{TAG}_{a}.npz',f=np.array(F));json.dump(M,open(f'/tmp/w/{TAG}_{a}.json','w'))
            G=np.array(F).astype(np.int16);d1=np.abs(G[1:-1]-(G[:-2]+G[2:])//2).max(3);nb=np.abs(G[2:]-G[:-2]).max(3)
            # 앞뒤 장은 같은데 가운데 장만 튄 점
            sp=((d1>18)&(nb<8)).sum((1,2));print(a,round(time.time()-t),'튄 점',sp.tolist());q=[m[2] for m in M];print('  머리 되튐',max((abs(q[i][k]-q[i-1][k])*(1 if (q[i][k]-q[i-1][k])*(q[i+1][k]-q[i][k])<0 else 0) for i in range(1,len(q)-1) for k in range(4))),'재질',[m[0] for m in M][::4],len(set(m[1] for m in M)))
            await pg.evaluate("n=>{const b=[...document.querySelectorAll('.czact button')].find(b=>b.getAttribute('aria-label')===n);if(b)b.click();}",a)
            for i in range(6):await pg.evaluate("__vf(100)")
        await b.close()
asyncio.run(main())
