import re,sys,os
D=os.path.dirname(os.path.abspath(__file__));s=open(D+'/block3d.html').read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:70]);s=s.replace(a,b)
i=s.index('<script type="module">');j=s.index('</script></body></html>');js=s[i+len('<script type="module">'):j];s=js
R("window.render=async(seed,VW,VH,view)=>{\nconst D=await (await fetch('http://l/map_'+seed+'.json')).json();const u8=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));","window.__TEX=[];const TX=(...a)=>{const t=new THREE.CanvasTexture(...a);if(!window.__KEEPTX)window.__TEX.push(t);return t;};window.OBC={stage:new THREE.Group(),recs:[],map:new Map(),chunks:new Map()};\nwindow.__BCG=function*(D,r){const u8=a=>a;window.STAT={};")
# 조금씩 짓기(2026-12-30): 섬 짓기는 이제 생성기. 처음 불러올 때(buildCityA)는 10ms마다 화면에 차례를 넘기고, 편집(buildCity)은 예전처럼 한 번에 돈다. block3d.html의 /*Y*/ = 쉬어도 되는 자리(화살표 함수 안에는 둘 수 없다)
# 새 섬의 첫 짓기는 건물 자리만 알면 된다(98-islands boot): 물·나무·모양은 만들지 않고 돌아간다. 적어 둔 건물 주문은 비운다
R('/*PLAN 자리만 정할 때는 여기까지(mkplay.py) */','if(window.__PLAN){window.OBC.recs.length=0;return{PLACED:window.PLACED,BIGP};}')
R('const live=/*FLUSH*/O.flush(),','const live=yield*O.flushG(),')
R('const waterRun=/*GEN*/()=>{','const waterRun=()=>{const g=waterRunG();while(!g.next().done);},waterRunG=function*(){')
R('let WOBJ=/*TRK*/trk(waterRun);','const WB0=new Set(sc.children);if(!window.__PLAN)yield*waterRunG();let WOBJ=sc.children.filter(o=>!WB0.has(o));')
assert s.count('/*Y*/')>12;s=s.replace('/*Y*/','if(window.__YB&&performance.now()>window.__YB)yield;')
R("const lmkA=new Int32Array(u8(D.lmkA).buffer),","const lmkA=D.lmkA,")
a=s.index("const r=new THREE.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});");b=s.index("\n",a);s=s[:a]+s[b+1:]
R("sc.environment=new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(),.04).texture;","sc.environment=window.__ENV||(window.__ENV=new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(),.04).texture);")
a=s.index("const asp=VW/VH,k=view.k;");b=s.index("window.ready=1;");s=s[:a]+"return {sc,hT,LH,land,riv,BIGP,PLACED:window.PLACED,bounds:[bx0,bx1,bz0,bz1],water,fw:window.__FW,FL:window.__FL||[],FNT:window.__FNT||[],DET:window.__DET||[],RD:window.__RD,DYN:window.OBC.dyn||[],FLIP,RT,doorOf:window.__DOOR};};\nwindow.buildCity=(D,r)=>{window.__YB=0;const g=window.__BCG(D,r);let q;while(!(q=g.next()).done);return q.value;};window.__RUNG=async g=>{for(;;){window.__YB=performance.now()+10;let q;try{q=g.next();}finally{window.__YB=0;}if(q.done)return q.value;await window.__YLD();}};{/* 차례 넘기기: setTimeout은 겹치면 4ms씩 쉬어서 메시지로 */const c=new MessageChannel(),Q=[];c.port1.onmessage=()=>Q.shift()();window.__YLD=()=>new Promise(z=>{Q.push(z);c.port2.postMessage(0);});}\n"+s[b+len("window.ready=1;"):]
s=s.replace("new THREE.CanvasTexture(...a)","new __CT(...a)").replace("new THREE.CanvasTexture(","TX(").replace("new __CT(...a)","new THREE.CanvasTexture(...a)")
s=s.replace("L.shadow.mapSize.set(4096,4096)","L.shadow.mapSize.set(SHM,SHM)")
s="const SHM=(navigator.maxTouchPoints>1&&Math.min(screen.width,screen.height)<900)?2048:4096;window.MS2=1;window.NOCURB=1;\n"+s
cdn='https://cdn.jsdelivr.net/npm/three@0.160.0/'
import zlib,base64,json as _j
_a=s.index("import {RoundedBoxGeometry}");_a=s.index('\n',_a)+1;s=s[:_a]+''.join(open(D+'/'+_f).read()+'\n' for _f in ('vil.js','signfont.js','front.js','adfig.js','cnfig.js','myhome/furn2.js','myhome/furn3.js','myhome/toys.js','myhome/trace.js','myhome/rack.js','myhome/rooms.js','myhome/apt.js','myhome/lobby.js','myhome/kit.js','myhome/kit2.js','myhome/hanok.js','myhome/choga.js','myhome/goorm.js','myhome/sky.js','myhome/cott.js','myhome/flora.js','myhome/glas.js','myhome/shore.js','myhome/dogtree.js','myhome/petshop.js','myhome/pethouse.js','fac.js','kmod.js','prop2.js','tree.js','nat.js','skyb.js','pier.js','plaza.js','alley.js'))+s[_a:]  # 섬마을 건물(vil.js) + 건축 세트(kit·kit2) + 시설(fac.js)
KEEP=['N','HN','K','TWA','H','terr','kind','lvl','deco','ocean','LVL','lmkA']
def _pack(sd):
    d=_j.load(open(D+'/map_%s.json'%sd));d={k:d[k] for k in KEEP};c=zlib.compressobj(9,zlib.DEFLATED,-15);return base64.b64encode(c.compress(_j.dumps(d,separators=(',',':')).encode())+c.flush()).decode()
MAPS={'11':None,'22':_pack(22),'33':_pack(33),'7':_pack(7)}
import glob as _g
sys.path.insert(0,D);from mstat import st as _st;import parts as _pt  # play/*.js를 이어 붙인다
def _packp(path):
    d=_j.load(open(path));d={k:d[k] for k in KEEP};c=zlib.compressobj(9,zlib.DEFLATED,-15);return base64.b64encode(c.compress(_j.dumps(d,separators=(',',':')).encode())+c.flush()).decode()
POOL={}
if not _g.glob(D+'/maps/map_*.json') and os.path.exists(D+'/pool.json'):POOL=_j.load(open(D+'/pool.json'))
for _p in sorted(_g.glob(D+'/maps/map_*.json')):
    _l,_b,_r,_w,_h=_st(_p)
    if _l>=1800 and _b>=150:POOL['r'+_p.split('_')[-1][:-5]]=_packp(_p)
if _g.glob(D+'/maps/map_*.json'):_j.dump(POOL,open(D+'/pool.json','w'))
import hashlib as _hl
BV=_hl.md5(open(D+'/block3d.html','rb').read()+b''.join(open(D+'/'+_f,'rb').read() for _f in ('vil.js','signfont.js','front.js','adfig.js','cnfig.js','myhome/furn2.js','myhome/furn3.js','myhome/toys.js','myhome/trace.js','myhome/rack.js','myhome/rooms.js','myhome/apt.js','myhome/lobby.js','myhome/kit.js','myhome/kit2.js','myhome/hanok.js','myhome/choga.js','myhome/goorm.js','myhome/sky.js','myhome/cott.js','myhome/flora.js','myhome/glas.js','myhome/shore.js','myhome/dogtree.js','myhome/petshop.js','myhome/pethouse.js','fac.js','kmod.js','prop2.js','tree.js','nat.js','skyb.js','pier.js','plaza.js','alley.js'))).hexdigest()[:10]
SFX={os.path.basename(_f)[:-4]:base64.b64encode(open(_f,'rb').read()).decode() for _f in sorted(_g.glob(D+'/sfx/*.wav'))}  # 효과음(tools/3d/sfx/mksfx.py)
if 'bark' not in SFX:# 강아지 소리는 파일 재배포 금지라 저장소에 두지 않는다(2026-12-25) — 이미 만들어진 index.html에 실린 것을 이어 쓴다: 곁에 있으면 그것, 없으면 깃 기록(v559 커밋)에서
    import re as _re,subprocess as _sp
    def _old():
        p=D+'/../../index.html'
        if os.path.exists(p):
            t=open(p,encoding='utf-8').read()
            if '"bark"' in t:return t  # 2026-12-28부터 소리는 pk/에 따로 나가 새 index.html에는 없다
        g=lambda *a:_sp.run(['git','-C',D,*a],capture_output=True)
        r=g('show',BARK+':index.html')
        if r.returncode:g('fetch','-q','--depth=1','origin',BARK);r=g('show',BARK+':index.html')
        assert r.returncode==0,'강아지 소리를 꺼낼 옛 index.html을 못 찾음: '+r.stderr.decode()[:200]
        return r.stdout.decode()
    BARK='6f749f7d780729ec6d72adbd46f4f74504876c3b';SFX['bark']=_j.loads(_re.search(r'id="sfx">(.*?)</script>',_old(),_re.S)[1])['bark']
def _chr():# 주민 팩 + 새 몸 N1(char/n1game.json) + 새 얼굴(char/nface)
    a=open(D+'/char/pack.json',encoding='utf-8').read().rstrip();n=D+'/char/n1game.json'
    return a[:-1]+',"n1":'+open(n,encoding='utf-8').read()+',"nf":'+open(D+'/char/nface/nface.json').read()+'}' if os.path.exists(n) else a
sys.path.insert(0,D+'/uinote');import auto as _au  # 하늘 수첩 UI(uinote/): 글꼴 + 종이 색 덮어쓰기 + 단추 그림
_ui=open(D+'/play_ui.html').read();_u=lambda f:open(D+'/uinote/'+f).read();_b=lambda f:base64.b64encode(open(D+'/uinote/'+f,'rb').read()).decode()
_ui+='<style id="uinote">'+''.join('@font-face{font-family:MISO;font-weight:%s;size-adjust:%s%%;ascent-override:%s%%;descent-override:%s%%;line-gap-override:0%%;src:url(data:font/woff2;base64,%s) format("woff2")}'%(_w,_z,_a,_d,_b(_f)) for _w,_z,_a,_d,_f in (('100 650',102,89.1,24.5,'MisoM.woff2'),('651 900',96,92.7,28,'MisoB.woff2')))+''+_au.make(_ui[:_ui.index('</style>')].split('<style>',1)[1])+(_u('note.css')+_u('mob.css')).replace('@PAPER@','data:image/webp;base64,'+_b('paper.webp')).replace('@WOOD@','data:image/webp;base64,'+_b('wood.webp')).replace('@CORK@','data:image/webp;base64,'+_b('cork.webp'))+'</style><script>window.__NIC='+_u('icons.json')+'</script><script>if(!window.__OUT){'+_u('isomap.js')+_u('skyobj.js')+_u('cloud3d.js')+_u('note.js')+'}</script>\n'
for _f in _g.glob(D+'/uinote/album/*.webp'):_ui=_ui.replace('@A_'+os.path.basename(_f)[:-5]+'@','data:image/webp;base64,'+base64.b64encode(open(_f,'rb').read()).decode())  # 사진첩(mkbook.py)
# 옷 입히기(dress)가 바로 부르는 '모양 만드는 함수'를 감싼다 — 워커가 대신 만든 모양을 그 자리에 끼우려고(play/36-chrwork.js). 여기 없는 함수는 본편에서 계산한다
CHRG='aloV longP hemOf n1Body legSh bodyGeoQ jgG meshGeoK meshGeoC n2Top n1W topFx tuckIn vCut onePart shParts knG bootLeg outGeo lgG nkG ankG btG tukS tukP undO insO armCut tieG fwG wngG leiG knPart hdNk vestGeo shoeGeo bfFoot stFoot sockG sockRing skirtN openN sneakN tgG inG crG ovCh ftG ovG hemG n2Pants insG skGeo skOff skQ vsUn vsCut gwIn jkNk rgB clIn pkIn ptCut apCut apSk topCut cropG pantIn flareG noLeg outHide'.split()
def _chrs():
    s=open(D+'/char/char.js',encoding='utf-8').read();i=s.index('const dress=(root,z,bt)=>{');j=s.index(' const retune=',i);d=s[i:j]
    for n in CHRG:d,k=re.subn(r'(?<![\.\w$])'+n+r'\(',lambda m:'$g("%s",%s)('%(n,n),d);assert k,n
    return s[:i]+d+s[j:]
out=_ui+'<script type="application/json" id="sfx">'+_j.dumps(SFX)+'</script>\n'+'<script type="application/json" id="map">'+open(D+'/map_%s.json'%(sys.argv[1] if len(sys.argv)>1 else '11')).read()+'</script>\n<script type="application/json" id="maps">'+_j.dumps(MAPS)+'</script>\n<script type="application/json" id="pool">'+_j.dumps(POOL)+'</script>\n<script type="application/json" id="pets">'+open(D+'/pets/n2/pets2.pk.json').read().rstrip()[:-1]+',"wearth":"'+_b('../pets/n2/wearthumbs.webp')+'"}'+'</script>\n'+('<script type="application/json" id="chr">'+_chr()+'</script>\n' if os.path.exists(D+'/char/pack.json') else '')+('<script type="application/json" id="b15">'+_j.dumps({'b':base64.b64encode(open(D+'/base15/base15.glb','rb').read()).decode(),'h':_j.load(open(D+'/base15/scalp.json',encoding='utf-8')),'fx':(lambda L:{'g':{k:v for k,v in _j.load(open(D+'/base15/facepng/geo.json',encoding='utf-8')).items() if k in 'v n uv f'.split()},'img':{os.path.basename(f)[:-5]:base64.b64encode(open(f,'rb').read()).decode() for f in sorted(_g.glob(D+'/face/cut/w/*.webp'))},'old':{**{f['old']:f['id'] for f in L if f['old'] and not f['old'].startswith('G')},**_j.load(open(D+'/face/cut/old.json'))}})(_j.load(open(D+'/base15/facepng/faces.json',encoding='utf-8')))},separators=(',',':'))+'</script>\n')+'<script type="application/json" id="fp-parts">'+open(D+'/face/cut/parts.json',encoding='utf-8').read()+'</script>\n<script>if(!window.__OUT)window.FPCAP=[60,8];</script>\n<script id="fp-code">if(typeof window==="undefined"||!window.__OUT){'+open(D+'/face/cut/parts.js',encoding='utf-8').read()+'}</script>\n'+('<script>if(!window.__OUT){'+open(D+'/float-cursor.js',encoding='utf-8').read()+'}</script>\n' if os.path.exists(D+'/float-cursor.js') and not os.environ.get('NOCUR') else '')+'<script type="importmap">{"imports":{"three":"'+cdn+'build/three.module.js","three/addons/":"'+cdn+'examples/jsm/"}}</script>\n<script type="module">if(window.__OUT)await new Promise(()=>{});window.__BV="'+BV+'";'+s+open(D+'/gen.js').read()+(_chrs() if os.path.exists(D+'/char/pack.json') else 'const CHR=null;\n')+'const {PETKIT,PETC2,PETN2,PETV2,PETUNZ}=(()=>{'+open(D+'/pets/n2/petkit.js',encoding='utf-8').read().replace('export ','')+'return {PETKIT,PETC2,PETN2,PETV2,PETUNZ};})();\n'+'const {WEAR,PETWEAR}=(()=>{'+open(D+'/pets/n2/wear.js',encoding='utf-8').read().replace('export ','')+'return {WEAR,PETWEAR};})();\n'+open(D+'/myhome/toyplay.js',encoding='utf-8').read().replace('@TUNES@',open(D+'/myhome/tunes.json',encoding='utf-8').read())+open(D+'/myhome/home.js',encoding='utf-8').read()+_pt.text()+open(D+'/hpose.js',encoding='utf-8').read()+'</script>\n'
# 불러오기 화면(uinote/load/): 맨 앞 스타일 바로 뒤에 넣어 받는 동안부터 보이고, 자료 덩이마다 받은 만큼 막대를 민다
_ld=_u('load/load.html')+_u('title/title.html')  # 타이틀(uinote/title/): 불러오기 화면 바로 위에
for _k,_f in (('C0','c0'),('C1','c1'),('C2','c2'),('N0','n0'),('N1','n1'),('N2','n2'),('GDB','gdb'),('GNB','gnb'),('GDO','gdo'),('GDS','gds'),('GDJ','gdj'),('POT','pot'),('BLOCKF','blockf'),('BLOCK','block'),('STEM','stem'),('LEAF','leaf'),('BUD','bud'),('FLOWER','flower')):_ld=_ld.replace('@'+_k+'@','data:image/webp;base64,'+_b('load/'+_f+'.webp'))
# 폰 가로 고정(uinote/load/rot.html): 불러오기 화면보다 먼저. 노치 여백은 바깥 틀이 넘겨준 값이 있으면 그것을 쓴다
_i=_ld.index('\n')+1;_ld=_u('load/rot.html')+_ld[:_i]+"<script>if(window.__OUT){window.__L0=document.getElementById('ld').outerHTML;window.__ROTFIT();}</script>\n"+_ld[_i:]
for _k in ('left','right','top','bottom'):out=out.replace('env(safe-area-inset-%s,0px)'%_k,'var(--sa%s,env(safe-area-inset-%s,0px))'%(_k[0],_k))
# 좁은 화면 규칙은 세로로 긴 창에만(폰은 언제나 가로 — 가로 폰은 넓은 화면 규칙 + note.css의 html.mob)
out=out.replace('(max-height:500px) and (min-width:601px)','(max-height:500px) and (orientation:landscape)').replace('@media (min-width:601px){','@media (min-width:601px),(orientation:landscape){')
for _k in ('600','700'):out=re.sub(r'\(max-width:%spx\)(?! and \(orientation)'%_k,'(max-width:%spx) and (orientation:portrait)'%_k,out)
_n=len(out);out=re.sub(r'<script type="application/json" id="\w+">[^<]*(?:<(?!/script>)[^<]*)*</script>\n',lambda m:m.group(0)+'<script>__LD.dl(%.2f)</script>\n'%(m.end()/_n),out)
_t=out.index('</style>')+8;out=out[:_t]+'\n'+_ld+out[_t:]
out=out.replace('@PETTHUMB@','data:image/webp;base64,'+base64.b64encode(open(D+'/pets/n2/thumbs.webp','rb').read()).decode())
open(D+'/play.html','w').write(out);print(len(out))
