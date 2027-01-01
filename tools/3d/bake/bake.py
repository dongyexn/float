# python3 tools/3d/bake/bake.py — 나무·붓결·강아지 나무를 미리 구워 bake/bake.json에 쓴다. 방법과 까닭은 README.md
import asyncio,base64,gzip,json,os,sys,subprocess
import numpy as np
from playwright.async_api import async_playwright
H=os.path.dirname(os.path.abspath(__file__));D=os.path.dirname(H);sys.path.insert(0,H)
from fp import GROUPS,fp
T3=os.environ.get('THREE_DIR') or os.path.join(D,'node_modules/three')
REC="""window.__BKL=new Map();window.__BKT={};window.__BKX=[];window.__BKS=[];{const S=[];window.__BAKE=()=>{S.push([performance.now(),0]);return null;};window.__BKE=(q)=>{const [t,c]=S.pop(),d=performance.now()-t;if(S.length)S[S.length-1][1]+=d;__BKT[q]=d-c;};}window.__BKREC=(g,k,v)=>{const q=g+'|'+k;__BKE(q);if(v&&v.isBufferGeometry){const u=v.userData,sub=Object.keys(u).filter(n=>u[n]&&u[n].isBufferGeometry);/* 강아지 나무가 물려받은 만드는 식(함수 f)은 게임에서 쓰지 않는다 */if(Object.keys(u).filter(n=>!(g==='dog'&&typeof u[n]==='function')).length>sub.length||v.groups.length||Object.keys(v.morphAttributes).length||Object.values(v.attributes).some(a=>!(a.array instanceof Float32Array)||a.normalized||a.isInterleavedBufferAttribute)){__BKX.push([q,Object.keys(v.userData),v.groups.length,Object.values(v.attributes).map(a=>a.array.constructor.name)]);return;}for(const n of sub){__BKS.push(q);__BKT[q+'#'+n]=0;const c=u[n].clone();c.userData={};__BKL.set(q+'#'+n,c);}const c=v.clone();c.userData={};c.SUB=sub;__BKL.set(q,c);}else if(v instanceof Float32Array)__BKL.set(q,v.slice());};"""
DUMP="""()=>{const b=a=>{const u=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s);};const o={};for(const [k,v] of __BKL)o[k]=v.isBufferGeometry?{v:v.attributes.position.count,a:Object.entries(v.attributes).map(([n,a])=>[n,a.itemSize,b(a.array)]),u:v.SUB&&v.SUB.length?v.SUB:null,i:v.index?[v.index.array.BYTES_PER_ELEMENT,b(v.index.array)]:null}:{f:b(v)};return [o,__BKT,__BKX];}"""
WANT="""async()=>{const K=__TREE3K;K.pre();while(K.work())await 0;for(const lo of [true,false])await 0;await __DOGW();}"""
async def grab():
    subprocess.run([sys.executable,os.path.join(D,'mkplay.py'),'11'],check=True,stdout=subprocess.DEVNULL)
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport={'width':480,'height':300})
        async def h(r):
            u=r.request.url;path=os.path.join(T3,u.split('three@0.160.0/')[1]) if 'three@0.160.0/' in u else os.path.join(D,u.split('http://l/')[1].split('?')[0])
            try:body=open(path,'rb').read()
            except Exception:return await r.abort()
            if path.endswith('play.html'):body=b'<!doctype html><html><head><meta charset="utf-8"></head><body>'+body+b'</body></html>'
            await r.fulfill(body=body,content_type='application/javascript' if path.endswith('.js') else 'text/html')
        await pg.route('**/*',h);await pg.add_init_script(REC);E=[];pg.on('pageerror',lambda e:E.append(str(e)))
        await pg.goto('http://l/play.html',timeout=300000);await pg.wait_for_function('window.__ready===1',timeout=400000)
        await pg.evaluate(WANT);o=await pg.evaluate(DUMP);await b.close();assert not E,E;return o
def enc(R,st):# 앞 값과의 차이 → zigzag → 바이트 층
    R=R.reshape(-1,st).astype(np.int64);d=np.diff(R,axis=0,prepend=np.zeros((1,st),np.int64)).reshape(-1);z=np.where(d<0,-2*d-1,2*d).astype(np.uint32);assert z.max(initial=0)<1<<24
    np_=1 if z.max(initial=0)<256 else 2 if z.max(initial=0)<65536 else 3
    return bytes([np_])+b''.join((z>>s&255).astype(np.uint8).tobytes() for s in (0,8,16)[:np_])
KEEP=.7# 1KB에 적어도 이만큼(ms) 아껴야 굽는다
STEP={'position':(1<<14)-1,'normal':1023,'uv':2047}
def main():
    O,TM,X=asyncio.run(grab());[print('뺀 것',x) for x in X if TM[x[0]]>5];out={};worst={};tot={}
    for q,v in sorted(O.items()):
        g,k=q.split('|',1);G=out.setdefault(g,{'fp':fp(g),'m':{},'d':bytearray()});B=G['d']
        if 'f' in v:
            A=np.frombuffer(base64.b64decode(v['f']),np.float32).astype(float)*255;n=len(A);r=n==512*512# 쓰는 쪽이 256짜리는 내림, 512짜리는 반올림
            G['m'][k]={'u':2 if r else 1,'n':n,'o':len(B)};tot[g]=tot.get(g,0)+TM.get(q,0);B+=np.clip(np.round(A) if r else np.floor(A),0,255).astype(np.uint8).tobytes();continue
        m={'v':v['v'],'a':[]};b0=len(B)
        if v['u']:m['ud']=v['u']# 품고 있는 모양의 이름(열쇠#이름)
        for n,s,b in v['a']:
            A=np.frombuffer(base64.b64decode(b),np.float32);U,R=np.unique(A,return_inverse=True);a={'n':n,'s':s,'o':len(B)}
            if len(U)<=400:a['t']=[float('%.9g'%x) for x in U]
            else:
                X=A.reshape(-1,s).astype(float);lo=X.min(0);st=STEP.get(n,4095);k_=np.where(X.max(0)>lo,(X.max(0)-lo)/st,1);R=np.round((X-lo)/k_).astype(np.int64);a['b']=[float('%.9g'%x) for x in lo];a['k']=[float('%.9g'%x) for x in k_]
                e=np.abs(lo+R*k_-X).max();worst[n]=max(worst.get(n,0),float(e));R=R.reshape(-1)
            B+=enc(R,s);m['a'].append(a)
        if v['i']:
            z,b=v['i'];I=np.frombuffer(base64.b64decode(b),np.uint16 if z==2 else np.uint32);m['i']=[len(I),len(B),z];B+=enc(I,1)
        kb=len(gzip.compress(bytes(B[b0:]),9))/1024;ms=TM.get(q,0)
        if '#' not in k and not v['u'] and ms<KEEP*kb:del B[b0:];continue# 받는 값에 견줘 아끼는 시간이 적은 것은 굽지 않는다
        G['m'][k]=m;tot[g]=tot.get(g,0)+ms
    for g in out:out[g]['d']=base64.b64encode(bytes(out[g]['d'])).decode()
    t=json.dumps(out,separators=(',',':'),allow_nan=False);open(os.path.join(H,'bake.json'),'w').write(t)
    print({g:len(x['m']) for g,x in out.items()},'글 %.1fMB · 받을 때 %.2fMB'%(len(t)/1e6,len(gzip.compress(t.encode(),9))/1e6),'아끼는 시간(ms)',{g:round(x) for g,x in tot.items()},'가장 큰 차이',worst)
main()
