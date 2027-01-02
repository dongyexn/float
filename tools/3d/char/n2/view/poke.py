"""자켓 뚫림 검사: 이너 조합 × 동작 × 각도로 그려 '이너(자홍)가 자켓 겉면(초록) 앞에 보이는 화소'를 센다. python3 poke.py <보기 페이지 html> [바시티|데님|블레이저|숏패딩|롱패딩] [three 폴더]
깃은 자켓 위로 꺼내 입으므로 뺀다. 머리·손은 그대로 두어 실제로 보이는 것만 센다. 살은 손이 앞을 지나가 구별이 안 되어 세지 않는다(눈으로 본다)."""
import sys,os,base64,itertools,json
import numpy as np,cv2
from playwright.sync_api import sync_playwright
PG=sys.argv[1];KD=sys.argv[2] if len(sys.argv)>2 else '바시티';TH=sys.argv[3] if len(sys.argv)>3 else '/tmp/three'
IN=[(t,0,v) for t in('니트','목폴라','맨투맨','후드티') for v in('없음',)]+[('셔츠',1,'니트조끼'),('긴팔티',0,'니트조끼')] if os.environ.get('NEW') else [(t,k,v) for (t,k) in(('반팔티',0),('긴팔티',0),('민소매',0),('셔츠',0),('셔츠',1),('반팔셔츠',0),('반팔셔츠',1),('없음',0)) for v in('없음','안전조끼')]
AC=[('가만히',[0]),('걷기',[.1,.3,.5,.7]),('달리기',[.1,.28,.46,.64]),('인사',[.6]),('만세',[.3,.5,.8]),('에어로빅',[.5,2.8]),('꾸벅',[.8]),('박수',[.3]),('부끄',[1]),('앉기',[.5]),('벤치 앉기',[1])]
JS='''(()=>{const V=window.__AV,S=V.S;window.__PK=(t,k,v)=>{S.outer='KIND';S.top=t==='꽈배기'?'니트':t;S.kp=t==='꽈배기'?t:'무지';S.tuck=k;S.vest=v;S.c='#ff00ff';S.zc={vest:'#ff00ff',vknit:'#ff00ff',tbtn:'#ff00ff',outer:{body:'#00ff00',arm:'#00ff00',band:'#00ff00',rib:'#00ff00',line:'#00ff00',snap:'#00ff00'},denim:{body:'#00ff00',st:'#00ff00',snap:'#00ff00'},blazer:{body:'#00ff00',lin:'#00ff00',snap:'#00ff00'},gown:{body:'#00ff00',lin:'#00ff00',snap:'#00ff00'},cardi:{body:'#00ff00',rib:'#00ff00',btn:'#00ff00'},fleece:{body:'#00ff00',k:'#00ff00'},puffer:{body:'#00ff00',zip:'#00ff00',snap:'#00ff00'}};V.dress();V.o().g.traverse(m=>{const n=m.userData.cn||'';if(!m.isMesh)return;if(/깃|니트_후드|니트_끈/.test(n))m.visible=false;if(n==='아우터'){const f=m.material.onBeforeCompile;m.material=m.material.clone();m.material.onBeforeCompile=s=>{f(s);s.fragmentShader=s.fragmentShader.replace('#include <dithering_fragment>','#include <dithering_fragment>\\nif(vJb.w>.02||!gl_FrontFacing)gl_FragColor=vec4(0.,0.,1.,1.);');};m.material.customProgramCacheKey=()=>'pk';}});};
window.__PS=(n,t,y,p)=>{S.i=V.L.findIndex(q=>q[0]===n);S.t=t;S.yaw=y;S.pit=p;S.z=0;S.dist=1;V.poseOnly();/* 자세는 한 번만 잡고 두 번 그린다 — 다시 잡으면 몸 높이가 달라져 엉뚱한 화소를 센다 */return[true,false].map(inn=>{V.o().g.traverse(m=>{const n=m.userData.cn||'';if(/^(티|셔츠_앞단|셔츠_단추|셔츠_소매단|니트_꽈배기|니트_주머니)$/.test(n)||m.userData.vest)m.visible=inn;});V.draw();return V.rr.domElement.toDataURL('image/png');});};})()'''.replace('KIND',KD)
dec=lambda u:cv2.imdecode(np.frombuffer(base64.b64decode(u.split(',')[1]),np.uint8),1).astype(int)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'),args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=b.new_page(viewport={'width':312+300,'height':300})
    def rt(r):
        u=r.request.url;f=TH+'/'+u.split('three@0.160.0/')[-1].split('?')[0]
        if 'three@0.160.0' in u and os.path.exists(f):r.fulfill(path=f,content_type='text/javascript',headers={'access-control-allow-origin':'*'})
        elif u.startswith('file'):r.continue_()
        else:r.abort()
    pg.route('**/*',rt);pg.add_init_script('window.__AVSTILL=1');pg.goto('file://'+os.path.abspath(PG));pg.wait_for_function('window.__ready===1',timeout=180000);pg.evaluate(JS);W=[]
    for c in IN:
        pg.evaluate('c=>__PK(...c)',list(c));tot=0;mx=(0,)
        for a,ts in AC:
            for t in ts:
                for y,pt in((.3,.05),(1.5,.1),(2.8,.05),(-1.2,.3)):
                    A,B=map(dec,pg.evaluate('a=>__PS(...a)',[a,t,y,pt]))
                    m=(A[...,2]>A[...,1]+60)&(A[...,0]>A[...,1]+60)&(B[...,1]>B[...,0]+60)&(B[...,1]>B[...,2]+60);k=int(m.sum());tot+=k;mx=max(mx,(k,a,t,y))
                    if k:W.append((k,c,a,t,y,pt))
        print(c,'합계',tot,'최대',mx,flush=True)
    W.sort(key=lambda w:-w[0]);R=[]
    for w in W[:6]:
        pg.evaluate('c=>__PK(...c)',list(w[1]));A,B=map(dec,pg.evaluate('a=>__PS(...a)',list(w[2:])));m=(A[...,2]>A[...,1]+60)&(A[...,0]>A[...,1]+60)&(B[...,1]>B[...,0]+60)&(B[...,1]>B[...,2]+60);M=A.copy();M[m]=(0,255,255);R.append(np.hstack([A,B,M]))
    if R:cv2.imwrite('/tmp/poke.png',np.vstack([np.hstack(R[k:k+2]) for k in range(0,len(R)-1,2)]))   # 많이 잡힌 장면(노랑 = 뚫린 곳)
    json.dump(W[:40],open('/tmp/poke.json','w'),ensure_ascii=False)
