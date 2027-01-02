"""뚫림 전수 검사(2027-01-01): 옷 한 벌마다 '서 있을 때 다른 옷에 덮여 있는 자리'(살·안쪽 옷)를 자홍으로 칠하고, 모든 동작 × 때 × 각도로 그려 자홍이 보이는 화소를 센다.
python3 skin.py <보기 페이지 html> <결과 폴더> [옷 이름…]   결과: <이름>.json(많은 순), <이름>.png(많이 잡힌 장면 확대). 소매·목 구멍으로 들여다보이는 것도 조금 세니 그림으로 가른다"""
import sys,os,base64,json,numpy as np,cv2
from scipy.spatial import cKDTree
from playwright.sync_api import sync_playwright
PG,OUT=sys.argv[1:3];TH=os.environ.get('THREE','/tmp/three');os.makedirs(OUT,exist_ok=True)
o=lambda k,v='',**q:dict({'one':k,'shoe':'db','zc':{'one':{'v':v}}},**q);A={'apron':{'a':'#5d8466','b':'#33363d'}}
SET={'간호치마':o('간호사복','치마'),'간호바지':o('간호사복','바지',nk='청진기'),'환자긴':o('환자복','긴팔',shoe='sl'),'환자반':o('환자복','반팔'),'경찰':o('경찰복',nk='무전기'),'경찰점퍼':o('경찰복',outer='경찰점퍼'),'방화':o('방화복',shoe='rb',bk='공기통'),
 '평상복':o('승복','평상복',nk='염주'),'장삼':o('승복','장삼',nk='염주',shoe='lf'),'가사':o('승복','장삼·가사',nk='염주',shoe='lf'),'정복':o('역무원복','정복'),'역무여름':o('역무원복','여름'),'멜빵반':o('멜빵복','반팔',shoe='bt'),'멜빵긴':o('멜빵복','긴팔',shoe='rb'),'조리복':o('요리사복','조리복'),'요리앞치마':o('요리사복','앞치마'),
 '앞치마티':{'top':'반팔티','bot':'스트레이트진','ap':'가슴','zc':A},'앞치마셔츠':{'top':'셔츠','bot':'슬랙스','ap':'가슴','zc':A},'앞치마넣':{'top':'셔츠','tuck':1,'bot':'슬랙스','ap':'허리','zc':A},'앞치마니트':{'top':'니트','bot':'조거팬츠','ap':'가슴','zc':A},'앞치마치마':{'top':'반팔티','bot':'체크 스커트','ap':'가슴','zc':A},
 '떡볶이':{'top':'목폴라','bot':'스트레이트진','outer':'떡볶이','shoe':'bt'},'떡볶이치마':{'top':'니트','bot':'체크 스커트','outer':'떡볶이'},'카라니트':{'top':'카라니트','bot':'코듀로이 바지','shoe':'lf'},'바람막이':{'top':'긴팔티','bot':'카고 바지','outer':'바람막이'},'바람막이치마':{'top':'긴팔티','bot':'체크 스커트','outer':'바람막이'},'트렌치':{'top':'셔츠','bot':'슬랙스','outer':'트렌치'},'트렌치치마':{'top':'니트','bot':'롱스커트','outer':'트렌치'},'트렌치후드':{'top':'후드티','bot':'스트레이트진','outer':'트렌치','shoe':'bt'},'카고':{'top':'긴팔티','bot':'카고 바지'},'카고부츠':{'top':'후드티','bot':'카고 바지','shoe':'bt'},'코듀로이':{'top':'셔츠','tuck':1,'bot':'코듀로이 바지','shoe':'lf'},'코듀로이샌들':{'top':'니트','bot':'코듀로이 바지','shoe':'sd'},'가디건티':{'top':'반팔티','bot':'스트레이트진','outer':'가디건'},'가디건셔츠':{'top':'셔츠','bot':'슬랙스','outer':'가디건','tuck':1,'tie':'넥타이'},'가디건니트':{'top':'목폴라','bot':'체크 스커트','outer':'가디건'},'가디건후드':{'top':'후드티','bot':'조거팬츠','outer':'가디건'},'후리스티':{'top':'긴팔티','bot':'스트레이트진','outer':'후리스'},'후리스후드':{'top':'후드티','bot':'체크 스커트','outer':'후리스'},'연미':o('연미복'),'선장':o('선장복','정복'),'선장여름':o('선장복','여름'),'신부':o('신부복',shoe='ox'),'수녀':o('수녀복',shoe='mj'),'어부':o('어부복','긴팔',shoe='rb'),'어부반':o('어부복','반팔',shoe='rb'),'멜빵원피스':o('멜빵원피스','반팔',shoe='sn'),'멜빵원피스긴':o('멜빵원피스','긴팔',shoe='bt'),'기관사':o('기관사복','긴팔',shoe='bt'),'기관사반':o('기관사복','반팔',shoe='bt'),'교복겉':o('교복','동복',shoe='lf'),'교복조끼':o('교복','춘추복',shoe='lf'),'교복여름':o('교복','하복',shoe='lf'),'하와셔츠':o('하와이안','셔츠',shoe='sd'),'하와치마':o('하와이안','원피스',shoe='sd',nk='꽃목걸이'),'도복':o('태권도복',shoe=False),'운동복':o('트레이닝복',shoe='sn'),'운동반':o('트레이닝복','반바지',shoe='sn'),'딸기':o('딸기잠옷',shoe='sl'),'사자':o('사자잠옷',shoe='sl'),'거북':o('거북잠옷',shoe='sl'),'산타코트':o('산타','코트',shoe='bt'),'산타치마':o('산타','원피스',shoe='bt'),'한복치마':o('한복','치마저고리',shoe='bf'),'한복바지':o('한복','바지저고리',shoe='bf'),'한복배자':o('한복','누비 배자',shoe='bf'),'마린치마':o('마린복','치마',shoe='mj',hat='마린 모자'),'마린바지':{'one':'마린복','shoe':'sn','zc':{'one':{'v':'바지','p':'반팔'}}},
 '망토':{'top':'반팔티','bot':'반바지','bk':'망토','hat':'마법사 모자'},'망토겉':{'top':'반팔티','bot':'슬랙스','bk':'망토','outer':'바시티'},'레이':{'top':'반팔티','bot':'반바지','nk':'꽃목걸이','bk':'날개'},
 '가운':{'top':'셔츠','tuck':1,'bot':'슬랙스','outer':'가운','nk':'청진기'},'공룡':o('공룡잠옷',shoe='sl'),'꿀벌':o('꿀벌잠옷',shoe='sl'),'펭귄':o('펭귄잠옷',shoe='sl'),'파자마':o('파자마','별',shoe='sl'),'해녀':o('해녀복','전통',bk='테왁',shoe='bf'),'해녀고무':o('해녀복','고무옷',bk='테왁',shoe='sl'),'프릴':o('프릴수영복',shoe='sl'),'수영맨몸':{'top':'없음','bot':'반바지','swb':'꽃','sx':'m','shoe':'sl'},'수영바지':{'top':'반팔티','bot':'반바지','swb':'꽃','shoe':'sl'},'래시':o('래시가드','긴팔',shoe='sl'),'래시반':o('래시가드','반팔',shoe='sl'),'우비':{'outer':'우비','top':'긴팔티','bot':'스트레이트진','shoe':'rb'},'우비벗':{'outer':'우비','top':'긴팔티','bot':'반바지','shoe':'sn','zc':{'rain':{'body':'#eeb92b','snap':'#fbf6e6','v':'벗음'}}},'우비치마':{'outer':'우비','top':'긴팔티','bot':'체크 스커트','shoe':'rb'},'반팔티':{'top':'반팔티','bot':'슬랙스'},'긴팔티':{'top':'긴팔티','bot':'슬랙스'},'민소매':{'top':'민소매','bot':'반바지'},'셔츠빼':{'top':'셔츠','bot':'슬랙스'},'셔츠넣':{'top':'셔츠','tuck':1,'bot':'슬랙스'},'니트':{'top':'니트','bot':'슬랙스'},'맨투맨':{'top':'맨투맨','bot':'슬랙스'},'후드티':{'top':'후드티','bot':'슬랙스'},'카라티':{'top':'카라티','bot':'슬랙스'}}
JS=r'''(()=>{const V=window.__AV,S=V.S,T=V.THREE;window.__DR=d=>{Object.assign(S,{vest:'없음',one:'',hat:'없음',outer:'없음',nk:'없음',hold:'',ap:'',bk:'',tie:'없음',tuck:0,shoe:'sn',c:'#a9c7e2',zc:{}},d);V.dress();window.__M=[];const R=[];V.o().g.traverse(m=>{if(!m.isSkinnedMesh)return;if(!/^chr/.test(m.name)){m.visible=false;return;}const n=m.name==='chrBody'?'몸':m.name==='chrShoe'||m.name==='chrSock'?'신':m.userData.cn||m.name,g=m.geometry,b=(a,k)=>{const r=new Float32Array(a.count*k);for(let i=0;i<a.count;i++)for(let q=0;q<k;q++)r[i*k+q]=a.getComponent(i,q);return r;},e=t=>{const u=new Uint8Array(t.buffer);let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s);};__M.push(m);R.push({n,p:e(b(g.attributes.position,3)),q:e(b(g.attributes.normal,3)),i:e(Uint32Array.from(g.index.array))});});return R;};
window.__CV=L=>L.forEach((s,k)=>{const m=__M[k],u=Uint8Array.from(atob(s),c=>c.charCodeAt(0)),g=m.geometry.clone();for(const a in m.geometry.attributes)g.setAttribute(a,m.geometry.attributes[a]);g.userData=m.geometry.userData;g.setAttribute('zcv',new T.BufferAttribute(Float32Array.from(u),1));m.geometry=g;const o=m.material,f=o.onBeforeCompile,key=o.customProgramCacheKey?o.customProgramCacheKey():'',c=o.clone();c.userData=o.userData;c.onBeforeCompile=(sh,r)=>{f&&f.call(c,sh,r);sh.vertexShader=sh.vertexShader.replace('void main() {','attribute float zcv;varying float vZcv;\nvoid main() {vZcv=zcv;');sh.fragmentShader=sh.fragmentShader.replace('void main() {','varying float vZcv;\nvoid main() {').replace(/\}\s*$/,'if(vZcv>.98)gl_FragColor=vec4(1.,0.,1.,1.);}');};c.customProgramCacheKey=()=>key+'zcv';m.material=c;});
const px=new Uint8Array(4e6);window.__GO=(i,t,y,p,img)=>{S.i=i;S.t=t;S.yaw=y;S.pit=p;S.z=0;S.dist=.34;S.py=-.06;S.px=0;V.poseOnly();V.draw();if(img)return V.rr.domElement.toDataURL('image/png');const g=V.rr.getContext(),w=g.drawingBufferWidth,h=g.drawingBufferHeight;g.readPixels(0,0,w,h,g.RGBA,g.UNSIGNED_BYTE,px);let n=0;for(let k=0;k<w*h*4;k+=4)if(px[k]>200&&px[k+1]<60&&px[k+2]>200)n++;return n;};})()'''
U=lambda s,t:np.frombuffer(base64.b64decode(s),t)
def cover(R):
    """서 있는 자세에서 겉에 다른 조각이 있는 점(가장자리 1.4cm는 뺀다)"""
    M=[(r['n'],U(r['p'],'<f4').reshape(-1,3),U(r['q'],'<f4').reshape(-1,3),U(r['i'],'<u4').reshape(-1,3)) for r in R];C=[]
    for k,(n,P,N,I) in enumerate(M):
        if n not in('몸','티','반바지'):C.append(np.zeros(len(P)));continue   # 장식끼리 겹친 것은 뺀다
        T=np.vstack([m[1][m[3]] for j,m in enumerate(M) if j!=k and m[0]!='몸']);tc=cKDTree(T.mean(1));N=N/np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None];hit=np.zeros(len(P),bool)
        for of in(.004,.016,.032):
            idx=tc.query(P+N*of,32)[1]
            for s in range(0,len(P),4000):
                q=slice(s,s+4000);a,b,c=(T[idx[q],z] for z in range(3));O=(P[q]-N[q]*.003)[:,None];D=N[q][:,None];e1,e2=b-a,c-a;h=np.cross(np.broadcast_to(D,e2.shape),e2);dt=(e1*h).sum(-1);dt=np.where(abs(dt)<1e-14,1e-14,dt);z=O-a;u=(z*h).sum(-1)/dt;w=np.cross(z,e1);v=(D*w).sum(-1)/dt;t=(e2*w).sum(-1)/dt;hit[q]|=((u>=-.01)&(v>=-.01)&(u+v<=1.01)&(t>.0005)&(t<.055)).any(1)
        ok=hit.copy()
        if (~hit).any():ok&=cKDTree(P[~hit]).query(P)[0]>float(os.environ.get('ER','.014'))
        C.append(ok.astype(float))
        if os.environ.get('DBG'):print(n,len(P),hit.mean().round(3),ok.mean().round(3),P.min(0),P.max(0),np.isnan(N).any())
    return C
if __name__=='__main__':
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'),args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=b.new_page(viewport={'width':300+312,'height':300})
        def rt(r):
            u=r.request.url;f=TH+'/'+u.split('three@0.160.0/')[-1].split('?')[0]
            if 'three@0.160.0' in u and os.path.exists(f):r.fulfill(path=f,content_type='text/javascript',headers={'access-control-allow-origin':'*'})
            elif u.startswith('file'):r.continue_()
            else:r.abort()
        pg.on('pageerror',lambda e:print('E',str(e)[:200]));pg.route('**/*',rt);pg.add_init_script('window.__AVSTILL=1');pg.goto('file://'+os.path.abspath(PG));pg.wait_for_function('window.__ready===1',timeout=180000);pg.evaluate(JS)
        AC=pg.evaluate('()=>window.__AV.L.map((q,i)=>[i,q[0],q[1].d||4,q[1].veh?1:0])');ONLY=os.environ.get('ACT');NT=int(os.environ.get('NT','6'));YA=json.loads(os.environ.get('YA','[[0.4,0.1],[-0.9,0.45],[1.9,0.2],[3.1,0.35]]'))
        if ONLY:AC=[a for a in AC if a[1] in ONLY.split(',')]
        for nm in sys.argv[3:] or SET:
            C=cover(pg.evaluate('d=>__DR(d)',SET[nm]));pg.evaluate('L=>__CV(L)',[base64.b64encode(c.astype('u1').tobytes()).decode() for c in C]);W=[]
            for i,a,d,vh in AC:
                for t in np.linspace(0,d,NT,endpoint=False)+.07:
                    for y,pt in YA:
                        n=pg.evaluate('a=>__GO(...a)',[i,float(t),y,pt])
                        if n:W.append((n,i,a,round(float(t),3),y,pt))
            W.sort(key=lambda w:-w[0]);json.dump(W,open(f'{OUT}/{nm}.json','w'),ensure_ascii=False);S={}
            for w in W:S[w[2]]=max(S.get(w[2],0),w[0])
            print(nm,'합',sum(w[0] for w in W),{k:v for k,v in list(S.items())[:14]},flush=True);I=[];seen={}
            for w in W:
                if seen.get(w[2],0)>=2 or len(I)>=12:continue
                seen[w[2]]=seen.get(w[2],0)+1;im=cv2.imdecode(np.frombuffer(base64.b64decode(pg.evaluate('a=>__GO(...a)',[*w[1:2],*w[3:],True]).split(',')[1]),np.uint8),1);I.append(im)
            if I:
                while len(I)%6:I.append(np.full_like(I[0],255))
                cv2.imwrite(f'{OUT}/{nm}.png',np.vstack([np.hstack(I[k:k+6]) for k in range(0,len(I),6)]))
        b.close()
