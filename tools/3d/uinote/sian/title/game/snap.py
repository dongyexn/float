import asyncio,base64,sys,json,re
from playwright.async_api import async_playwright
R='/home/claude/float/tools/3d/'
async def main(jobs):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=await b.new_page()
        g.on('pageerror',lambda e:print('ERR',str(e.stack)[:500]));g.on('console',lambda m:print('C',m.text[:300]) if m.type=='error' else None)
        async def h(rt):
            u=rt.request.url.split('http://l/')[-1] if 'http://l/' in rt.request.url else ''
            if u=='ALLEY':body=re.sub(r'return \{N,AU,LT,LC,R,has','window.__X={Bd,C,V3,hs,bushAt,five,FLW,K3,sub};return {N,AU,LT,LC,R,has',open(R+'alley.js').read(),count=1).encode()
            elif u.startswith('three/'):body=open(R+'node_modules/'+u,'rb').read()
            elif u.startswith('g/'):body=open(R+u[2:],'rb').read()
            elif u in('page.html','logo.json','lock.json'):body=open('/tmp/w/gm/'+u,'rb').read()
            else:return await rt.fulfill(status=404)
            await rt.fulfill(body=body,content_type='text/html' if u.endswith('html') else 'application/json' if u.endswith('json') else 'application/javascript')
        await g.route('**/*',h);await g.goto('http://l/page.html');await g.wait_for_function('window.ok===1',timeout=60000)
        for n,js in jobs:
            u=await g.evaluate(js);open(f'/tmp/w/gm/{n}.png','wb').write(base64.b64decode(u.split(',')[1]));print('OK',n,flush=True)
        await b.close()
C1="{F:'#ee7f55',L:'#6fb545',O:'#f2bd45',A:'#ef8fae',T:'#5fa6dd'}"
BX=dict(m='[-2.45,2.45,-.80,.98]',a='[-.92,.92,-.86,.90]',b='[-.92,.92,-.86,.90]',c='[-.92,.92,-.86,.90]',s='[-.62,.62,-.62,.62]')
J={}
for v in(1,2):
    for k in'mabcs':J[f'g{v}{k}']=f"snap(sign('{k}',{v}),{BX[k]},300)"
LB='[-.70,5.12,-.76,1.66]'
J['l1']=f"(window.SUN=[-1.8,5,9],0)||logo({{c:{C1}}}).then(G=>snap(G,{LB},280,6))";J['l2']=f"(window.SUN=[-1.8,5,9],0)||logo({{c:{C1},p:'#5b3a28'}}).then(G=>snap(G,{LB},280,6))";J['l3']=f"(window.SUN=[-1.8,5,9],0)||logo({{c:{C1},p:'#fbf1da',pk:'P1'}}).then(G=>snap(G,{LB},280,6))"
KB='[-.30,5.46,-.42,2.0]'
for n,c,sd in(('k1',"'#fff0d2'","'#6d4128'"),('k2',"'#ffc53d'","'#a85a24'"),('k3',"'#f57f5b'","'#8f3a2c'"),('k4',C1,"'#6b422b'")):J[n]=f'(window.GND="#a08a78",window.SUN=[-2.2,6,8],0)||lock({c},{sd}).then(G=>snap(G,{KB},290,5))'
if __name__=='__main__':asyncio.run(main([(k,J[k]) for k in(sys.argv[1:] or J)]))
