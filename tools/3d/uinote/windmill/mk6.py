# 편집기 4판: 지형도 고친다. 앞 판 html(wmed/index.html)을 바꿔 쓴다
import re,json
s=open('/home/claude/wmed/index.html').read();g=open('/home/claude/dongyexn/float/tools/3d/gen.js').read()
HP=json.loads(re.search(r'const HANDP=(\[.*?\])',g).group(1));i=g.index('HANDL=')+6;L=json.JSONDecoder().raw_decode(g[i:])[0]
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
dj=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'))
OX,OY,LW,LH=3,3,26,24
def at(x,y):
    c=HP[y][x] if 0<=y<len(HP) and 0<=x<len(HP[y]) else '.';return {'p':'1','f':'1','B':'w'}.get(c,c)
land=[''.join(at(x-OX,y-OY) for x in range(LW)) for y in range(LH)]
St=dict(items=[{'k':q[0].replace('myHome','myhome'),'x':q[1],'y':q[2],'r':q[3],'f':0} for q in L['items']],path=L['path'],field=L['terr']['10'],bridge=L['bridge'],flower=L['flower'],stone=L['deco']['203'],land=land,stair=[q[:3] for q in L['stair']])
a=s.index('const AT=');b=s.index(';\n',a);T=json.loads(s[a+9:b]);T['s'].update(json.load(open('/tmp/w/ed6/S2.json')));T.pop('base')
for o in St['items']:assert o['k']+'_0' in T['s'],o
s=s[:a]+'const AT='+dj(T)+s[b:]
a=s.index('const START=');b=s.index('let S=START()');s=s[:a]+'const START=()=>JSON.parse('+json.dumps(dj(St),ensure_ascii=False)+');\n'+s[b:]
a=s.index('/* 섬 바닥:');b=s.index('const lev=');s=s[:a]+f'''/* 섬 바닥 S.land: 숫자 = 층, w·W = 물(1·2층), s = 모래, . = 섬 밖. 첫 글자가 칸 (-{OX},-{OY}) */
const OX={OX},OY={OY},LW={LW},LH={LH},inB=(x,y)=>x>=-OX&&y>=-OY&&x<LW-OX&&y<LH-OY,ch=(x,y)=>inB(x,y)?S.land[y+OY][x+OX]:'.',setC=(x,y,c)=>{{const r=S.land[y+OY];S.land[y+OY]=r.slice(0,x+OX)+c+r.slice(x+OX+1);}};
const SLD=[null,[0,1],[1,0],[0,-1],[-1,0]];
'''+s[b:]
R('const P=[["집"','const P=[["지형",[["#up","높이기"],["#down","낮추기"],["#water","물"],["#sand","모래"],["#grass","풀밭"],["#stair","돌계단"],["#cut","땅 없애기"]]],["집"')
R('["땅",[["#path"','["길·다리",[["#path"');R('"땅 지우개"','"길 지우개"');R('["p6","바위",1,1]','["p6","바위",1,1],["p93","발바닥 돌",1,1]');R('["소품",[','["소품",[["p94","돛단배",1,1],')
a=s.index('const STAIR=');b=s.index('const START=');s=s[:a]+"INF.stair={n:'돌계단',w:1,d:1};\n"+s[b:]
# 계단 방향: 물 아닌 한 층 높은 이웃 쪽
R("const why=(o,skip)=>","const stDirs=(x,y)=>{if(!lev(x,y)||water(x,y))return [];return [3,4,1,2].filter(r=>{const [a,b]=SLD[r];return lev(x+a,y+b)===lev(x,y)+1&&!water(x+a,y+b);});};\nconst why=(o,skip)=>")
R("STAIR.some(q=>q[0]===x&&q[1]===y)","S.stair.some(q=>q[0]===x&&q[1]===y)")
R("if(C.some(([x,y])=>water(x,y)))return","if(o.k==='p94')return !water(o.x,o.y)?'돛단배는 물 위에 놓아요':S.bridge.concat(S.stone).includes(o.x+','+o.y)?'다리나 징검돌 자리예요':S.items.some((q,i)=>i!==skip&&q.k==='p94'&&q.x===o.x&&q.y===o.y)?'배가 이미 있어요':'';\nif(C.some(([x,y])=>water(x,y)))return")
R("for(let y=0;y<GH-2;y++)for(let x=0;x<GW-2;x++)","for(let y=-OY;y<LH-OY-2;y++)for(let x=-OX;x<LW-OX-2;x++)")
R("const [bx,by,bw,bh]=AT.base;if(img.land3)c.drawImage(img.land3,bx,by,bw,bh);","landTo(c);if(arm&&arm[0]==='#')marks(c);")
R("const L=S.items.map((o,i)=>i===ghost?drag.o:o);","const L=S.items.map((o,i)=>i===ghost?drag.o:o);")
R("L.push(...FIX);","for(const [x,y,r] of S.stair)L.push({k:'stair',x,y,r,f:0});")
R("const i of order(L)){const o=L[i],s=spr(o)","const i of order(L)){const o=L[i];if(o.k==='stair'){stairTo(c,o.x,o.y,o.r);continue;}const s=spr(o)")
R("if(!lev(o.x,o.y))continue;const [w,d]","if(!lev(o.x,o.y)||o.k==='p94'||o.k==='p93')continue;const [w,d]")
R("const paint=(c,ghost)=>",'''/* 땅을 칸마다 그린다: 윗면 + 앞을 보는 두 옆면. 바뀔 때만 다시 그려 둔다 */
const WB=[-330,-160,3130,1950],LC=document.createElement('canvas');let LK='';
const TOP={1:'#9ad251',2:'#8bc948',3:'#7bbd41',s:'#f0deb4',w:'#55c2ea',W:'#62cbef'},hT=(x,y)=>hOf(x,y)-(water(x,y)?.1:0);
const face=(c,a,b,z0,z1,col)=>{c.beginPath();c.moveTo(...pt(a[0],a[1],z0));c.lineTo(...pt(b[0],b[1],z0));c.lineTo(...pt(b[0],b[1],z1));c.lineTo(...pt(a[0],a[1],z1));c.closePath();c.fillStyle=col;c.fill();};
const STR=['#dfbd8c','#c99d6d','#e9d2a6','#b98a5c'];
const landTo=c=>{const k=S.land.join();if(k!==LK){LK=k;LC.width=WB[2];LC.height=WB[3];const l=LC.getContext('2d');l.translate(-WB[0],-WB[1]);l.lineJoin='round';
for(let n=0;n<LW+LH;n++)for(let j=0;j<LH;j++){const i=n-j;if(i<0||i>=LW)continue;const x=i-OX,y=j-OY,q=ch(x,y);if(q==='.')continue;const z=hT(x,y),wt=water(x,y);
for(const [dx,dy] of [[1,0],[0,1]]){const out=ch(x+dx,y+dy)==='.',b=out?-1.9:hT(x+dx,y+dy);if(b>z-.001)continue;const A=dx?[x+1,y]:[x,y+1],B=[x+1,y+1];
if(wt){const t=pt(...A,z)[1],G=l.createLinearGradient(0,t,0,t+(z-b)*H+30);G.addColorStop(0,'#7fd6f3');G.addColorStop(.35,'#4fa9dd');G.addColorStop(1,out?'#4a93cf00':'#4a9fd4');face(l,A,B,z,b,G);l.strokeStyle='#ffffff66';l.lineWidth=3;for(const f of [.2,.5,.78]){const p=pt(A[0]+(B[0]-A[0])*f,A[1]+(B[1]-A[1])*f,z);l.beginPath();l.moveTo(p[0],p[1]+6);l.lineTo(p[0],p[1]+Math.min((z-b)*H*.6,60));l.stroke();}}
else{for(let h=Math.ceil(z/.19)*.19,m;h>b;h-=.19){m=((Math.round(h/.19)%4)+4)%4;face(l,A,B,Math.min(z,h),Math.max(b,h-.19)-.004,STR[m]);}face(l,A,B,z,Math.max(b,z-.17),q==='s'?'#e3cb98':'#72ae3a');if(dx)face(l,A,B,z,b,'#5a341c1c');}}
quad(l,x,y,1,1,z);l.fillStyle=l.strokeStyle=TOP[q];l.lineWidth=1.2;l.fill();l.stroke();
if(wt){l.strokeStyle='#e2f8ff';l.lineWidth=5;l.lineCap='round';for(const [dx,dy,a,b] of [[1,0,[1,0],[1,1]],[-1,0,[0,0],[0,1]],[0,1,[0,1],[1,1]],[0,-1,[0,0],[1,0]]])if(lev(x+dx,y+dy)&&!water(x+dx,y+dy)){l.beginPath();l.moveTo(...pt(x+a[0]-dx*.05,y+a[1]-dy*.05,z));l.lineTo(...pt(x+b[0]-dx*.05,y+b[1]-dy*.05,z));l.stroke();}}
else if((x*7+y*5)%3===0){l.fillStyle=q==='s'?'#e2cb9a':'#ffffff30';const p=pt(x+.5,y+.55,z);l.beginPath();l.ellipse(p[0],p[1],16,6,0,0,7);l.fill();}}}
c.drawImage(LC,WB[0],WB[1]);};
/* 지형 도구를 들면 칸 금과 가리킨 칸 */let hov=null;
const marks=c=>{c.lineWidth=2;c.lineJoin='round';const T='up down water sand grass stair cut'.split(' ').includes(arm.slice(1));if(!T)return;for(let y=-OY;y<LH-OY;y++)for(let x=-OX;x<LW-OX;x++){const q=ch(x,y);if(q==='.'){if(arm!=='#grass'&&arm!=='#up')continue;if(!SLD.slice(1).some(([a,b])=>lev(x+a,y+b)))continue;quad(c,x+.06,y+.06,.88,.88,0);c.setLineDash([9,8]);c.strokeStyle='#ffffffb0';c.stroke();c.setLineDash([]);continue;}quad(c,x,y,1,1,hT(x,y));c.strokeStyle='#ffffff5c';c.stroke();if(arm==='#stair'&&stDirs(x,y).length&&!S.items.some(o=>cells(o).some(z=>z[0]===x&&z[1]===y))){c.fillStyle='#f08a3299';c.fill();}}
if(hov&&inB(...hov)){quad(c,hov[0],hov[1],1,1,ch(...hov)==='.'?0:hT(...hov));c.fillStyle='#ffffff66';c.fill();c.strokeStyle='#fff';c.lineWidth=5;c.stroke();}};
const box=(c,x0,y0,x1,y1,z0,z1)=>{face(c,[x0,y1],[x1,y1],z1,z0,'#cdbd9b');face(c,[x1,y0],[x1,y1],z1,z0,'#b5a482');quad(c,x0,y0,x1-x0,y1-y0,z1);c.fillStyle='#e6dabd';c.fill();};
const stairTo=(c,x,y,r)=>{const [dx,dy]=SLD[r],z=hOf(x,y),n=4,B=[];for(let i=0;i<n;i++){const a=i/n,b=(i+1)/n,h=z+.6*(i+1)/n;if(dy<0)B.push([x+.04,y+1-b,x+.96,y+1-a,h]);if(dy>0)B.push([x+.04,y+a,x+.96,y+b,h]);if(dx<0)B.push([x+1-b,y+.04,x+1-a,y+.96,h]);if(dx>0)B.push([x+a,y+.04,x+b,y+.96,h]);}B.sort((p,q)=>p[0]+p[1]-q[0]-q[1]);for(const b of B)box(c,b[0],b[1],b[2],b[3],z,b[4]);};
const paint=(c,ghost)=>''')
R("b=[270,-150,1755,1400]","b=(()=>{let a=1e9,b=1e9,c=-1e9,d=-1e9;for(let y=-OY;y<LH-OY;y++)for(let x=-OX;x<LW-OX;x++)if(lev(x,y)){const p=pt(x+.5,y+.5,0);a=Math.min(a,p[0]);c=Math.max(c,p[0]);b=Math.min(b,p[1]);d=Math.max(d,p[1]);}return a>c?[300,-100,1800,1400]:[a-110,b-420,c-a+220,d-b+650];})()")
# 붓
R("const brush=(bx,by)=>{const [x,y]=cellAt(bx,by),k=x+','+y,t=arm.slice(1);if(!lev(x,y))return;",'''/* 지형이 바뀐 뒤 맞지 않게 된 길·다리·계단을 걷는다 */
const tidy=()=>{const ok=(k,w)=>{const [x,y]=k.split(',').map(Number);return lev(x,y)&&water(x,y)===w;};for(const n of ['path','field','flower'])S[n]=S[n].filter(k=>ok(k,false));for(const n of ['bridge','stone'])S[n]=S[n].filter(k=>ok(k,true));S.stair=S.stair.filter(([x,y,r])=>stDirs(x,y).includes(r));};
const tell=t=>{if(!drag.said){drag.said=1;say(t);}};
const NEXT={up:{'.':'1','1':'2','2':'3',s:'2',w:'W'},down:{'3':'2','2':'1',W:'w'},water:{'1':'w',s:'w','2':'W'},sand:{'1':'s',w:'s','.':'s'},grass:{s:'1',w:'1',W:'2','.':'1'},cut:{'1':'.','2':'.','3':'.',s:'.',w:'.',W:'.'}},NO={up:'여기가 가장 높은 땅이에요',down:'더 낮출 수 없어요',water:'3층에는 물을 놓을 수 없어요',sand:'모래는 가장 낮은 땅에만 깔아요'};
const terra=(x,y,t)=>{const k=x+','+y;if(!inB(x,y)||drag.seen.has(k))return;
if(t==='stair'){drag.seen.add(k);const i=S.stair.findIndex(q=>q[0]===x&&q[1]===y),D=stDirs(x,y);if(i>=0){if(drag.n)return;drag.n=1;const j=D.indexOf(S.stair[i][2])+1;if(j<D.length)S.stair[i]=[x,y,D[j]];else S.stair.splice(i,1);draw();return;}if(!D.length)return tell('한 층 높은 땅 바로 아래 칸에 놓아요');if(S.items.some(o=>cells(o).some(c=>c.join()===k)))return tell('물건이 놓인 자리예요');drag.n=1;for(const n of ['path','field','flower'])S[n]=S[n].filter(c=>c!==k);S.stair.push([x,y,D[0]]);draw();return;}
/* 큰 건물은 자리 전체가 같이 오르내린다 */let C=[[x,y]];if(t==='up'||t==='down')for(const o of S.items)if(cells(o).some(c=>c.join()===k))C=cells(o);
for(const c of C)drag.seen.add(c.join());const n=NEXT[t][ch(x,y)];if(!n){if(NO[t]&&!(t==='water'&&water(x,y))&&!(t==='sand'&&ch(x,y)==='s')&&ch(x,y)!=='.')tell(NO[t]);return;}
const L0=S.land.slice(),st=S.stair;for(const c of C)setC(c[0],c[1],n);S.stair=S.stair.filter(([a,b,r])=>stDirs(a,b).includes(r));const w=S.items.findIndex((o,i)=>cells(o).some(c=>C.some(z=>z[0]===c[0]&&z[1]===c[1]))&&why(o,i));if(w>=0){S.land=L0;S.stair=st;tell(INF[S.items[w].k].n+'부터 옮겨 주세요');return;}tidy();draw();};
const brush=(bx,by)=>{const [x,y]=cellAt(bx,by),k=x+','+y,t=arm.slice(1);hov=[x,y];if(NEXT[t]||t==='stair')return terra(x,y,t);if(!lev(x,y))return;''')
R("drag={paint:1,b:snap(),l:p};","drag={paint:1,b:snap(),l:p,seen:new Set()};")
R("cv.addEventListener('pointermove',e=>{if(!pts.has(e.pointerId))return;","cv.addEventListener('pointerleave',()=>{if(hov){hov=null;draw();}});\ncv.addEventListener('pointermove',e=>{if(!pts.has(e.pointerId)){if(arm&&arm[0]==='#'&&e.pointerType==='mouse'){const c=cellAt(...toB(...loc(e)));if(!hov||hov[0]!==c[0]||hov[1]!==c[1]){hov=[c[0],c[1]];draw();}}return;}")
# 물건이 놓인 길 위 계단: 길 칠할 때 계단 칸은 비킨다
R("if(water(x,y)||occ){","if(S.stair.some(q=>q[0]===x&&q[1]===y))return;if(water(x,y)||occ){")
R("if(C.some(([x,y])=>!lev(x,y)))return '섬 밖이에요';","if(C.some(([x,y])=>!lev(x,y)))return '섬 밖이에요';")
R("if(o.k==='palm'&&C.some(([x,y])=>!sand(x,y)))return '야자나무는 모래에만 심어요';\n",'')
# 저장
R("'float-mini-island-v3'","'float-mini-island-v4'");R("layouts/v3","layouts/v4",2);R("set({v:3,","set({v:4,ox:OX,oy:OY,");R("JSON.stringify({v:3,layout:S})","JSON.stringify({v:4,ox:OX,oy:OY,layout:S})")
R("'flower','stone'].every(k=>Array.isArray(q[k]))","'flower','stone','stair','land'].every(k=>Array.isArray(q[k]))&&q.land.length===LH&&q.land.every(r=>typeof r==='string'&&r.length===LW&&/^[.123wWs]+$/.test(r))")
R("S={items:[],path:[],field:[],bridge:[],flower:[],stone:[]};","S={items:[],path:[],field:[],bridge:[],flower:[],stone:[],stair:S.stair,land:S.land};");R("say('섬을 비웠어요')","say('땅만 남기고 비웠어요')");R(">모두 비우기<",">물건 모두 비우기<")
R("['s1','land3'].map(load)","['s1','s2'].map(load)");R("!img.s1||!img.land3","!img.s1||!img.s2")
a=s.index("['la_day','goorm'");b=s.index('\n',a);s=s[:a]+s[b+1:]
R('<button class="m" id="see">미리보기</button>','<button class="m" id="see" hidden>미리보기</button>')
R("'섬 위를 문질러 칠하세요'","({'#up':'누르거나 문지르면 한 층씩 높아져요','#down':'누르거나 문지르면 한 층씩 낮아져요','#stair':'주황 칸을 누르면 계단을 놓아요. 다시 누르면 방향이 바뀌고, 다 돌면 없어져요','#grass':'물과 모래를 풀밭으로 바꿔요. 점선 칸을 칠하면 섬이 넓어져요','#cut':'칠한 칸을 섬에서 떼어 내요'})[k]||'섬 위를 문질러 칠하세요'")
# 목록 그림
R("x.lineJoin='round';x.lineWidth=10;x.fillStyle=x.strokeStyle={","if(NEXT[k.slice(1)]||k==='#stair'){const bl=(h,t,a,b2)=>{const Y=-h;x.fillStyle=a;x.beginPath();x.moveTo(-50,Y);x.lineTo(0,Y+25);x.lineTo(0,34);x.lineTo(-50,9);x.fill();x.fillStyle=b2;x.beginPath();x.moveTo(50,Y);x.lineTo(0,Y+25);x.lineTo(0,34);x.lineTo(50,9);x.fill();x.fillStyle=t;x.beginPath();x.moveTo(0,Y-25);x.lineTo(50,Y);x.lineTo(0,Y+25);x.lineTo(-50,Y);x.fill();},ar=d=>{x.strokeStyle='#fff';x.lineWidth=8;x.lineCap=x.lineJoin='round';x.beginPath();x.moveTo(0,d*13-10+(d<0?8:0));x.lineTo(0,-d*13-10+(d<0?8:0));x.moveTo(-11,-d*2-10+(d<0?8:0));x.lineTo(0,-d*13-10+(d<0?8:0));x.lineTo(11,-d*2-10+(d<0?8:0));x.stroke();},G='#8bc948',A='#dfbd8c',B='#c99d6d';if(k==='#up'){bl(14,G,A,B);ar(1);}else if(k==='#down'){bl(-2,G,A,B);ar(-1);}else if(k==='#water')bl(4,TOP.w,'#4fa9dd','#3f97cf');else if(k==='#sand')bl(4,TOP.s,A,B);else if(k==='#grass')bl(4,TOP[1],A,B);else if(k==='#cut'){x.setLineDash([8,7]);x.strokeStyle='#8fa3b3';x.lineWidth=4;x.beginPath();x.moveTo(0,-25);x.lineTo(50,0);x.lineTo(0,25);x.lineTo(-50,0);x.closePath();x.stroke();x.setLineDash([]);}else{x.save();x.scale(.8,.8);x.translate(-pt(0,0,0)[0],-pt(.5,.5,.1)[1]);stairTo(x,0,0,3);x.restore();}return;}x.lineJoin='round';x.lineWidth=10;x.fillStyle=x.strokeStyle={")
R('섬. 물건을 고르면','섬. 아래에서 지형 도구나 물건을 고릅니다. 물건을 고르면')
R('content="FLOAT 첫 섬(풍차섬)에 내 집, 건물, 나무, 정원, 소품을 직접 놓고 저장하는 배치 도구"','content="FLOAT 첫 섬(풍차섬)의 땅 모양을 고치고 내 집, 건물, 나무, 정원, 소품을 놓아 저장하는 배치 도구"')
open('/tmp/w/ed6/index.html','w').write(s);print(len(s))
