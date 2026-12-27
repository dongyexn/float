import json,sys
sys.path.insert(0,'/tmp')
from playwright.sync_api import sync_playwright
import os
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=b.new_page(viewport={'width':500,'height':300})
    def rt(r):
        u=r.request.url;f='/tmp/three/'+u.split('three@0.160.0/')[-1].split('?')[0]
        if 'three@0.160.0' in u and os.path.exists(f):r.fulfill(path=f,content_type='text/javascript',headers={'access-control-allow-origin':'*'})
        elif u.startswith('file'):r.continue_()
        else:r.abort()
    pg.route('**/*',rt);pg.add_init_script('window.__AVSTILL=1');pg.goto('file:///tmp/jacket.html');pg.wait_for_function('window.__ready===1',timeout=180000)
    print(pg.evaluate("window.__AV.L.map(q=>q[0]).join(' ')"))
    d=pg.evaluate("""()=>{const V=window.__AV,O={};let m;const find=()=>{let r=null;V.o().g?V.o().g.traverse(q=>{if(q.isSkinnedMesh&&q.userData.cn==='아우터')r=q}):0;return r};
    const R=[];V.L.forEach((q,i)=>{for(const t of [0,.15,.3,.5,.8,1.2,1.8,2.4,3]){V.go(i,t,0,0);m=find();if(!m){R.push([q[0],t,null]);continue;}m.updateWorldMatrix(true,false);m.skeleton.update();R.push([q[0],t,[...m.skeleton.boneMatrices],m.matrixWorld.elements.slice(),m.bindMatrix.elements.slice(),m.bindMatrixInverse.elements.slice()])}});
    const g=m&&m.geometry;return {R,k:Object.keys(V.o()).slice(0,20),pos:g&&[...g.attributes.position.array],si:g&&[...g.attributes.skinIndex.array],sw:g&&[...g.attributes.skinWeight.array],idx:g&&[...g.index.array]}}""")
    json.dump(d,open('/tmp/pose.json','w'));print(d['k'],len(d['R']),sum(1 for r in d['R'] if r[2]),d['pos'] and len(d['pos'])//3)
    b.close()
