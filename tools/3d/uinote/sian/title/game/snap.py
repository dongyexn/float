import asyncio,base64,sys,json,re
from playwright.async_api import async_playwright
R='/home/claude/float/tools/3d/'
async def main(jobs):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=await b.new_page()
        g.on('pageerror',lambda e:print('ERR',str(e.stack)[:500]));g.on('console',lambda m:print('C',m.text[:300]) if m.type=='error' else None)
        async def h(rt):
            u=rt.request.url.split('http://l/')[-1] if 'http://l/' in rt.request.url else ''
            if u=='ALLEY':body=re.sub(r'return \{N,AU,LT,LC,R,has','window.__X={Bd,C,V3,hs,bushAt,five,FLW,K3,sub};return {N,AU,LT,LC,R,has',open('/tmp/w/gm/alley_old.js').read(),count=1).encode()
            elif u.startswith('three/'):body=open(R+'node_modules/'+u,'rb').read()
            elif u.startswith('g/'):body=open(R+u[2:],'rb').read()
            elif u in('page.html','logo.json','lock.json','font.json','orb.json'):body=open('/tmp/w/gm/'+u,'rb').read()
            else:return await rt.fulfill(status=404)
            await rt.fulfill(body=body,content_type='text/html' if u.endswith('html') else 'application/json' if u.endswith('json') else 'application/javascript')
        await g.route('**/*',h);await g.goto('http://l/page.html');await g.wait_for_function('window.ok===1',timeout=60000)
        for n,js in jobs:
            u=await g.evaluate(js);open(f'/tmp/w/gm/{n}.png','wb').write(base64.b64decode(u.split(',')[1]));print('OK',n,flush=True)
        await b.close()
C1="{F:'#ee7f55',L:'#6fb545',O:'#f2bd45',A:'#ef8fae',T:'#5fa6dd'}"
BX=dict(m='[-2.45,2.45,-.80,.98]',a='[-.92,.92,-.86,.90]',b='[-.92,.92,-.86,.90]',c='[-.92,.92,-.86,.90]',s='[-.62,.62,-.62,.62]',h='[-2.45,2.45,-.80,2.20]',n='[-2.35,2.35,-1.40,1.40]',i='[-2.35,2.35,-.56,.56]')
J={}
for v in(1,2):
    for k in'mabcsnih':J[f'g{v}{k}']=f"(window.GND=window.FR=window.SUN=0,window.SF='saturate(.94) contrast(.88) brightness(1.07)',window.SM=SMV,0)||snap(sign('{k}',{v}),{BX[k]},300)"
LB='[-.70,5.12,-.76,1.66]'
J['l1']=f"(window.SUN=[-1.8,5,9],0)||logo({{c:{C1}}}).then(G=>snap(G,{LB},280,6))";J['l2']=f"(window.SUN=[-1.8,5,9],0)||logo({{c:{C1},p:'#5b3a28'}}).then(G=>snap(G,{LB},280,6))";J['l3']=f"(window.SUN=[-1.8,5,9],0)||logo({{c:{C1},p:'#fbf1da',pk:'P1'}}).then(G=>snap(G,{LB},280,6))"
KB='[-.30,5.46,-.42,2.0]'
for n,c,sd in(('k1',"'#fff0d2'","'#6d4128'"),('k2',"'#ffc53d'","'#a85a24'"),('k3',"'#f57f5b'","'#8f3a2c'"),('k4',C1,"'#6b422b'")):J[n]=f'(window.GND="#a08a78",window.SUN=[-2.2,6,8],0)||lock({c},{sd}).then(G=>snap(G,{KB},290,5))'
SG='(window.GND="#b8a898",window.FR=2.3,window.SUN=[-2.2,6,8],0)||'
WB="w:[[0,-.03,.05],[0,.07,-.03],[0,-.05,.03],[0,.05,-.04],[0,-.03,.05]]"
J['n1']=SG+"word3('a','#fff2d6','#f59a6a',{"+WB+"}).then(G=>snap(G,[-2.6,2.6,-1.25,1.15],310,-13))"
J['n2']=SG+"word3('b','#ffd15c','#e59a4e',{rz:.045}).then(G=>snap(G,[-2.6,2.6,-1.45,1.35],310,-13))"
J['n3']=SG+"word3('c','#ffffff','#3f7fc4',{isle:1,w:[0,0,[0,.10,0],0,0]}).then(G=>snap(G,[-2.75,2.75,-1.05,1.75],300,9))"
J['n4']=SG+"word3('d','#fff2d6','#ea6a3c',{ry:.46,rx:.10}).then(G=>snap(G,[-3.5,3.5,-1.5,1.5],270,6))"
J['n5']=SG+"word3('c','#fff2d6','#7a4a2c',{isle:1,w:[0,0,[0,.10,0],0,0]}).then(G=>snap(G,[-2.75,2.75,-1.05,1.75],300,9))"
J['w1']="(window.GND='#b8a898',window.FR=1.5,window.SUN=[-3.2,6,7],0)||vil({ry:-.22}).then(G=>snap(G,[-3.6,3.6,-1.45,1.95],290,10))"
# 빛 단계: 낮은 그대로, 아침·저녁은 금빛, 밤은 달빛+전구빛
LQ={'dawn':"{sc:'#ffc2a0',si:3.7,sp:[-6,4.2,5.5],hc:'#f0ccda',hg:'#b98f80',hi:1.15,fi:.6}",'dusk':"{sc:'#ff9f58',si:4.2,sp:[6,3.8,5.5],hc:'#e8b6d0',hg:'#b08068',hi:1.05,fi:.6}",'night':"{sc:'#b9c0ff',si:1.0,sp:[-3.2,7,6.4],hc:'#8f92ea',hg:'#46507a',hi:1.15,fc:'#9aa4f0',fi:.25,ei:.35,pl:[['#ffb457',7,0,1.2,1.7,7]]}"}
BXS=dict(m='1',a='1',b='1',c='1',s='1')
for st,q in LQ.items():
    for k in 'mabcsnih':J[f'{st}_{k}']=f"(window.GND=window.FR=window.SUN=0,window.LQ={q},window.SF='saturate(.94) contrast(.88) brightness(1.07)',window.SM=SMV,0)||snap(sign('{k}',1),{BX[k]},300)"
for k in('s1','s2','s3','m1','m2','m3'):J['o_'+k]=f"orb('{k}')"
import os
for _k in J:J[_k]=J[_k].replace('SMV',os.environ.get('SM','1')) if isinstance(J[_k],str) else J[_k]
if __name__=='__main__':asyncio.run(main([(k,J[k]) for k in(sys.argv[1:] or J)]))
