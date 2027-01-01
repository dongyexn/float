import re,json
s=open('/tmp/w/ed/old.html').read();S=json.load(open('/tmp/w/ed/S.json'))
g=open('/home/claude/dongyexn/float/tools/3d/gen.js').read()
P=json.loads(re.search(r'const HANDP=(\[.*?\])',g).group(1));i=g.index('HANDL=')+6;L=json.JSONDecoder().raw_decode(g[i:])[0]
nm=json.load(open('/tmp/w/nm.json'));PN={f'p{i+7}':n for i,n in enumerate(nm['PN'])};PN.update(p1='벤치',p2='화분',p3='쓰레기통',p6='바위')
BG={e[5]:e for e in nm['BIG']}
DM={}
for q in re.findall(r'B=(\{.*?\})',open('/tmp/w/sp2.py').read()):DM.update(eval(q))
def one(o):
    def f(k):
        if k in PN:return [k,PN[k],1,1]
        b=k.replace('myhome','myHome');w,d=DM[b];assert (w,d)==(BG[b][2],BG[b][3]),(k,w,d,BG[b][2:4]);return [k,BG[b][0],w,d]
    r=[f(k) if isinstance(k,str) else k for k in o]
    for e in r:assert e[0]+'_0' in S,e
    return r
c=lambda t:t.split()
T=[['집',one(c('myhome hanok cabin farmhouse slateHouse yangok yangokBlue cityHome country'))],
['가게·시설',one(c('petHouse terraceBakery pierCafe bgCafe villageMart market bgShop postOffice policeBox villageHall community health library cinema aquarium hotel motel brewery sawmill chapel church'))],
['볼거리',one(c('bgMill lighthouse observatory rCarousel villageTree bgTulip bgHerb bgClock bgPav bellPavilion stonePagoda waterTower silo barn cowshed greenhouseFarm cpGlamp cpFire cpPlay playground pavRest gardenPondL plazaF bgFount templeR gateP'))],
['꽃·정원',one(c('p60 p61 p62 p51 p52 p53 p78 p79 p87 p86 p72 p80 p81 p2 p41 p49 p25 p54 p76 p77 p75 p74 p55 p6'))],
['나무',[['t1','둥근나무',1,1],['t2','넓은나무',1,1],['t5','낮은나무',1,1],['t4','벚나무',1,1],['t3','전나무',1,1],['t7','작은 전나무',1,1],['t9','단풍나무',1,1],['t10','은행나무',1,1],['palm','야자나무',1,1]]],
['소품',one(c('p1 p85 p12 p16 p30 p73 p65 p24 p44 p45 p50 p69 p8 p7 p10 p11 p3 p46 p47 p48 p66 p67 p68 p70 p71 p19 p13 p14 p15 p17 p18 p22 p29 p26 p88 p89 p90 p91 p92 p20 p40 p21 p84 p9'))],
['땅',[['#path','흙길'],['#flower','들꽃'],['#field','밭'],['#bridge','다리'],['#stone','징검돌'],['#erase','땅 지우개']]]]
for e in T[4][1]:assert e[0]+'_0' in S,e
it=[{'k':q[0].replace('myHome','myhome'),'x':q[1],'y':q[2],'r':q[3],'f':0} for q in L['items']]
for o in it:assert f"{o['k']}_{o['r']}" in S or o['k'][0]=='t' or o['k']=='palm',o
St={'items':it,'path':L['path'],'field':L['terr']['10'],'bridge':L['bridge'],'flower':L['flower'],'stone':L['deco']['203']}
dj=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'))
a=s.index('const AT=');b=s.index('const $=id');s=s[:a]+'const AT='+dj({'q':.72,'base':[281.11,12.94,1800,1500],'s':S})+';\n'+s[b:]
a=s.index('const RAW=');b=s.index('const GW=');s=s[:a]+'const RAW='+dj(P)+';\n'+s[b:]
a=s.index('const P=[');b=s.index('const INF=');s=s[:a]+'const P='+dj(T)+';\n'+s[b:]
a=s.index('const START=');b=s.index('let S=START()');s=s[:a]+'const START=()=>JSON.parse('+json.dumps(dj(St),ensure_ascii=False)+');\n'+s[b:]
def R(x,y,n=1):
    global s
    assert s.count(x)>=1,x
    s=s.replace(x,y)
R('const STAIR=[[3,7],[10,4]]','const STAIR='+dj([q[:2] for q in L['stair']]))
R("?[INF[o.k].d,INF[o.k].w]:","%2?[INF[o.k].d,INF[o.k].w]:") 
R("const r=turns(o.k)?o.r:0;","const r=turns(o.k)?o.r||0:0;")
R("o.r?0:1};for","((o.r||0)+1)%(AT.s[o.k+'_2']?4:2)};for")
R("s[7]||'atlas'","s[7]");R("['atlas','atlas2','base'].map(load)","['s1','land3'].map(load)");R("!img.atlas||!img.base","!img.s1||!img.land3")
R("if(img.base)c.drawImage(img.base,","if(img.land3)c.drawImage(img.land3,")
R("float-mini-island-v2","float-mini-island-v3");R("layouts/v2","layouts/v3");R("set({v:2,","set({v:3,")
R("JSON.stringify({v:1,layout:S})","JSON.stringify({v:3,layout:S})")
R("bridge:[],flower:[]}","bridge:[],flower:[],stone:[]}");R("'bridge','flower'].every","'bridge','flower','stone'].every");R("['path','field','bridge','flower'])S[n]","['path','field','bridge','flower','stone'])S[n]")
R("else if(t==='bridge'){if(!water(x,y)){if(!drag.said){drag.said=1;say('다리는 물 위에 놓아요');}return;}if(!S.bridge.includes(k))S.bridge.push(k);}","else if(t==='bridge'||t==='stone'){if(!water(x,y)){if(!drag.said){drag.said=1;say(t==='stone'?'징검돌은 물 위에 놓아요':'다리는 물 위에 놓아요');}return;}const z=t==='stone'?'bridge':'stone';S[z]=S[z].filter(c=>c!==k);if(!S[t].includes(k))S[t].push(k);}")
# 징검돌 그림
R("for(const k of S.bridge){","for(const k of S.stone){const [x,y]=k.split(',').map(Number),h=hOf(x,y)-.06;for(const [a,b,r] of [[.25,.45,15],[.55,.3,12],[.75,.62,15],[.42,.78,11]]){const q=pt(x+a,y+b,h);c.fillStyle='#2f86a866';c.beginPath();c.ellipse(q[0],q[1]+3,r*1.2,r*.62,0,0,7);c.fill();c.fillStyle='#b9ae98';c.beginPath();c.ellipse(q[0],q[1],r,r*.52,0,0,7);c.fill();c.fillStyle='#e6dcc6';c.beginPath();c.ellipse(q[0],q[1]-4,r,r*.5,0,0,7);c.fill();}}\nfor(const k of S.bridge){")
# 줄
R("let raf=0;const draw=","""/* 줄전구·깃발: 같은 줄이나 칸에서 7칸 안의 다음 기둥과 잇는다 */
const wire=(c,L,o)=>{for(const [dx,dy] of [[-1,0],[0,-1]])for(let n=1;n<8;n++){const q=L.find(e=>e.k===o.k&&e.x===o.x+dx*n&&e.y===o.y+dy*n);if(!q)continue;const A=pt(o.x+.5,o.y+.5,hOf(o.x,o.y)+.95),B=pt(q.x+.5,q.y+.5,hOf(q.x,q.y)+.95),sag=10+n*5,at=t=>[A[0]+(B[0]-A[0])*t,A[1]+(B[1]-A[1])*t+sag*4*t*(1-t)],f=o.k==='p45';c.strokeStyle=f?'#d8c9ac':'#3d5a4c';c.lineWidth=2.5;c.beginPath();for(let i=0;i<=20;i++){const p=at(i/20);i?c.lineTo(...p):c.moveTo(...p);}c.stroke();const m=n*(f?4:3);for(let i=1;i<m;i++){const p=at(i/m);if(f){const e=at(Math.min(1,i/m+.5/m));c.fillStyle=['#f2a58c','#f4d36b','#f7f1e2','#a9cfae'][i%4];c.beginPath();c.moveTo(...p);c.lineTo(...e);c.lineTo((p[0]+e[0])/2,(p[1]+e[1])/2+15);c.fill();}else{c.fillStyle='#fff6cf';c.beginPath();c.arc(p[0],p[1]+5,4.5,0,7);c.fill();}}break;}};
let raf=0;const draw=""")
R("c.globalAlpha=1;}\nfor(const [x,y,h] of spots())","c.globalAlpha=1;if(o.k==='p44'||o.k==='p45')wire(c,L,o);}\nfor(const [x,y,h] of spots())")
# 목록 그림
R("'#bridge':'#dcaa6b','#erase':'#8cc04a'","'#bridge':'#dcaa6b','#stone':'#45b3d8','#erase':'#8cc04a'");R("'#bridge':'#a8763f','#erase':'#ffffff'","'#bridge':'#a8763f','#stone':'#e6dcc6','#erase':'#ffffff'")
R("else if(k==='#flower'){for","else if(k==='#stone'){x.fillStyle='#e6dcc6';for(const [a,b] of [[-32,4],[-6,-8],[14,10],[36,-2]]){x.beginPath();x.ellipse(a,b,12,7,0,0,7);x.fill();}}else if(k==='#flower'){for")
R("'bgTulip','gardenPondL','playground','pavRest'","'bgTulip','bgHerb','gardenPondL','playground','pavRest','cpFire','cpPlay','bgClock'")
open('/tmp/w/ed/index.html','w').write(s);print(len(s))
