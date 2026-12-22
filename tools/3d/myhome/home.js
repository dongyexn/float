/* 내 집(2026-12-22, float-home/HOME-KIT.md) — 필지는 큰 건물 목록(ED.big)의 '내 집'(3×3칸, 일곱째 값 = 집 번호 'H…'), 집 모양 자료는 MHS에 따로 둔다.
   화면은 묶음 건물(OBC)과 별개로 필지마다 한 묶음을 직접 단다: 자료가 바뀐 집만 다시 짓고 섬은 건드리지 않는다.
   꾸미기(편집)는 쿼터뷰에서만. 필지 안 좌표는 1/4칸(0~12), 자료·놓기 규칙은 kit.js */
const MHS=new Map(),gSnap=()=>snap(),gFree=()=>tool==='move';
const MH=(()=>{
const {U,O,KW,HMAX,WALLS,PARTS,DIRS,HOUSES,fresh,build,buildPart,surfY,mats,setKit,padAt,partAt,coverOf}=HKIT;
const key=(x,y,z)=>x+','+y+','+z,GY=.134/* 잔디 윗면 */,AN={'z+':0,'x+':Math.PI/2,'z-':Math.PI,'x-':-Math.PI/2},LOK=15/* 이보다 멀면(화면 세로 칸 수) 간추린 모양 */;
const EN=new Map();/* 집 번호 → {g:필지 묶음, m:집 메시, H, lo, k:자리 열쇠, st:주민이 피하는 칸} */
const NGC=new THREE.Color('#5c5648');let kitOK=false,idx=-2,seq=0,autoOpen=false,night=-1;
const MHB=()=>{if(idx<0)idx=(window.__SNF||[]).indexOf('myHome');return idx;};
const kitReady=()=>{if(kitOK)return true;const T=window.__TREEG,C=window.__TREEC,P=window.__PROPGM;if(!T||!C||!P)return false;const pg=window.__PALMGEO(),pm=window.__PALMM(),un=L=>L.map(e=>[e[0],Array.isArray(e[1])?e[1][0]:e[1]]);setKit({tree:un(T),conifer:un(C),palm:pg.map((g,i)=>[g,pm[i]]),planter:un(P('planter'))});mats();return kitOK=true;};
const keepG=g=>{g.traverse(o=>{o.userData.keep=1;});return g;},drop=g=>{if(!g)return;if(g.parent)g.parent.remove(g);g.traverse(m=>m.geometry&&!m.userData.own&&m.geometry.dispose());};
/* 되돌리기·저장에 싣는 값: 지금 놓여 있는 집만 */
const ids=()=>(ED.big||[]).filter(b=>b[0]===MHB()&&b[6]).map(b=>b[6]);
const save_=()=>ids().filter(i=>MHS.has(i)).map(i=>[i,JSON.stringify(MHS.get(i))]);
const put_=L=>{const m=new Map(L||[]);for(const k of [...MHS.keys()])if(!m.has(k))MHS.delete(k);for(const [k,j] of m){if(MHS.has(k)&&JSON.stringify(MHS.get(k))===j)continue;try{MHS.set(k,JSON.parse(j));}catch(e){}}};
const tag=bi=>{if(bi!==MHB())return [];autoOpen=true;return [newId()];};
const newId=()=>{let k;do{k='H'+Date.now().toString(36)+(seq++);}while(MHS.has(k));return k;};
/* 주민이 피하는 자리(1/8칸)와 딛는 높이: 벽·건축·소품은 막고, 기단·계단은 높이를 적는다. 턱이 .13 넘게 지는 가장자리는 막아 계단으로만 오르내린다 */
const stamp=E=>{const BG=window.__BLDG,PL=window.__PLAT;unstamp(E);if(!BG||!PL)return;const H=E.H,yb=H.base*.125,h0=E.g.position.y,S=new Uint8Array(576),Y=new Float32Array(576);
 const box=(x0,z0,x1,z1)=>{for(let j=Math.max(0,Math.floor(z0*2+.01));j<Math.min(24,z1*2-.01);j++)for(let i=Math.max(0,Math.floor(x0*2+.01));i<Math.min(24,x1*2-.01);i++)S[j*24+i]=1;};
 for(let j=0;j<24;j++)for(let i=0;i<24;i++){const x=(i+.5)/2,z=(j+.5)/2;Y[j*24+i]=surfY(H,x,z);if(H.V[key(x|0,0,z|0)]||H.V[key(x|0,1,z|0)])S[j*24+i]=1;}
 for(const P of H.P){const d=PARTS[P.k];if(d.wall||d.roof||d.floor||d.hide||P.on||P.k==='pad'||P.k==='steps'||P.k==='grass')continue;if(d.lite){const q=(d.rad||.1)*(P.sz||1)*.8/U;box(P.x-q,P.z-q,P.x+q,P.z+q);}else{const f=foot(P);if(P.k==='louver'){const v=(P.r||0)%2;box(f[0]+(v?.25:0),f[1]+(v?0:.25),f[0]+f[2]-(v?.25:0),f[1]+f[3]-(v?0:.25));}else box(f[0],f[1],f[0]+f[2],f[1]+f[3]);}}
 const L=[],a=E.g.rotation.y,c=Math.cos(a),s=Math.sin(a);for(let j=0;j<24;j++)for(let i=0;i<24;i++){const n=j*24+i;let b=S[n];if(!b&&Y[n]>.13)for(const [dx,dz] of [[1,0],[-1,0],[0,1],[0,-1]]){const x=i+dx,z=j+dz,y=x<0||z<0||x>23||z>23?0:Y[z*24+x];if(Y[n]-y>.13)b=1;}
  const lx=(i+.5)/8-1.5,lz=(j+.5)/8-1.5,X=E.g.position.x+lx*c+lz*s,Z=E.g.position.z-lx*s+lz*c,q=Math.floor(Z*8)*BG.w+Math.floor(X*8);if(b){BG.a[q]=1;L.push(q);}PL.a[q]=Y[n]>0?h0+Y[n]+.003:0;}
 E.st=L;E.bg=BG;if(typeof CSQ!=='undefined'){const [,x,z]=E.b;CSQ.push([Math.max(0,x-1),Math.max(0,z-1),Math.min(N,x+4),Math.min(N,z+4)]);}need=true;};
const unstamp=E=>{if(E.st&&E.bg===window.__BLDG)for(const q of E.st)E.bg.a[q]=0;E.st=null;};
const mesh=(E,lo,skip=-1)=>{drop(E.m);E.m=keepG(build(E.H,skip,lo));E.lo=lo;E.g.add(E.m);if(r)r.shadowMap.needsUpdate=true;need=true;};
/* 자리·자료가 달라진 집만 고친다(그릴 때마다 부르지만 바뀐 게 없으면 비교뿐) */
const sync=()=>{const bi=MHB();if(!W||!ED.big||bi<0)return;let any=false;const seen=new Set();for(const b of ED.big){if(b[0]!==bi)continue;if(!kitReady())return;any=true;if(!b[6]||seen.has(b[6])){/* 복사해 붙인 집은 자료도 따로 */const o=b[6]&&MHS.get(b[6]),k=newId();if(o)MHS.set(k,JSON.parse(JSON.stringify(o)));b[6]=k;}const id=b[6];seen.add(id);let isNew=false;if(!MHS.has(id)){MHS.set(id,fresh(0));isNew=true;}
  let E=EN.get(id);const H=MHS.get(id),y=W.hT(b[1],b[2]),k=[b[1],b[2],b[5],y].join();if(!E){E={g:new THREE.Group(),m:null,H:null,id};E.g.userData.keep=1;EN.set(id,E);}E.b=b;let ch=false;
  if(E.k!==k){E.k=k;E.g.position.set(b[1]+1.5,y+GY,b[2]+1.5);E.g.rotation.y=AN[b[5]||'z+']||0;E.g.updateMatrixWorld(true);ch=true;if(r)r.shadowMap.needsUpdate=true;}
  if(E.g.parent!==W.sc)W.sc.add(E.g);
  const on=ON&&ON.id===id,lo=!on&&V.k>LOK&&!T3.on;if(E.H!==H||E.lo!==lo){const c2=E.H!==H;E.H=H;if(!on)mesh(E,lo);ch=ch||c2;}
  if(ch||E.bg!==window.__BLDG)stamp(E);
  if(isNew&&autoOpen){autoOpen=false;E.pop=performance.now();setTimeout(()=>{if(EN.get(id)===E&&!ON&&!CZ&&!T3.on)open(id);},720);}
  if(E.pop){const t=(performance.now()-E.pop)/POPMS;if(t>=1){E.pop=0;E.g.scale.setScalar(1);E.g.position.y=y+GY;if(r)r.shadowMap.needsUpdate=true;}else{const q=popK(Math.max(0,t));E.g.scale.set(q[0],q[1],q[0]);E.g.position.y=y+GY+q[2];}need=true;}}
 for(const [id,E] of EN)if(!seen.has(id)){if(ON&&ON.id===id)close(true);unstamp(E);drop(E.m);if(E.g.parent)E.g.parent.remove(E.g);EN.delete(id);if(r)r.shadowMap.needsUpdate=true;need=true;}
 if(any){const h=ENV.t,n=h>=18&&h<20?(h-18)/2:h>=20||h<5?1:h<6.5?1-(h-5)/1.5:0;if(Math.abs(n-night)>.02){night=n;const M=mats();M.glass.emissive.set('#ffb45e');M.glass.emissiveIntensity=n*.62;M.glass.color.set('#ffffff').lerp(NGC,n);M.lamp.emissiveIntensity=.35+n*.9;M.lampW.emissive.set('#ffe9c0');M.lampW.emissiveIntensity=.25+n*.75;need=true;}}
 goChip();if(ON)tick();};
/* 화면 광선이 집에 먼저 닿으면 그 필지 칸(벽을 눌러도 뒤쪽 땅이 잡히지 않게) */
const boxT=(E,o,d)=>{const yh=Math.max(1,E.top||(E.top=1.4));let a=0,b=1e9;for(const [p,q,m,M] of [[o.x,d.x,E.b[1]+.1,E.b[1]+2.9],[o.y,d.y,E.g.position.y,E.g.position.y+yh],[o.z,d.z,E.b[2]+.1,E.b[2]+2.9]]){if(Math.abs(q)<1e-9){if(p<m||p>M)return null;continue;}const u=(m-p)/q,v=(M-p)/q;a=Math.max(a,Math.min(u,v));b=Math.min(b,Math.max(u,v));}return a<=b?a:null;};
const pickT=(o,d,t0)=>{let best=null,bt=t0?(t0[0]+.5-o.x)*d.x+(W.hT(t0[0],t0[1])-o.y)*d.y+(t0[1]+.5-o.z)*d.z-.6:1e9;for(const E of EN.values()){if(!E.m||!E.H||E.g.parent!==W.sc)continue;const t=boxT(E,o,d);if(t===null||t>bt)continue;HRC.set(o,d);HRC.far=1e4;const h=HRC.intersectObject(E.m,true)[0];if(h&&h.distance<bt){bt=h.distance;best=E;}}return best?[best.b[1]+1,best.b[2]+1]:t0;};
const entAt=i=>{const b=ED.big?bigAt(i):-1;return b>=0&&ED.big[b][0]===MHB()?EN.get(ED.big[b][6]):null;};
const outl=(R,add)=>{for(const E of EN.values())if(E.m&&E.b[1]===R[0]&&E.b[2]===R[1]&&R[2]===3){E.g.updateMatrixWorld(true);for(const m of E.m.children)if(m.userData.k!=='pebble')add(m.geometry,m.matrixWorld);}};
const proto_=()=>{if(!kitReady())return new THREE.Group();const g=new THREE.Group(),m=build(fresh(0),-1,true);m.position.y=GY;g.add(m);return keepG(g);};
/* 집을 고르면 뜨는 단추 */
let chip=null,chipE=null;const goChip=()=>{const E=!ON&&gFree()&&!CZ&&!T3.on&&SEL.length?entAt(SEL[0][1]*N+SEL[0][0]):null;if(E===chipE)return;chipE=E;if(!chip){if(!E)return;css();chip=document.createElement('button');chip.id='mhgo';chip.type='button';chip.className='glass';chip.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true">'+IC.home+'</svg>집 꾸미기';chip.onclick=()=>{const e=chipE;if(e)open(e.id);};document.body.appendChild(chip);}chip.hidden=!E;};

/* ================= 꾸미기 ================= */
const HRC=new THREE.Raycaster(),LR=new THREE.Ray(),wo=new THREE.Vector3(),wd=new THREE.Vector3(),mi=new THREE.Matrix4(),UP=new THREE.Vector3(0,1,0),PLN=new THREE.Plane();
let ON=null,H=null,root=null,G=null,undo=[],redo=[],tab='home',grid=null,base=null,ui0=null,before=null,vk0=null,dirty=false;
let hand=null;            /* 들고 있는 부품 {P,src,ok,why,g,dx,dz,y} — src −1이면 새것 */
let blk=null,bm='add',bn=1;/* 들고 있는 벽 블록, 쌓기·바꾸기·빼기, 1·2·3칸 붓(0 = 이어진 벽 전부) */
let sel=-1,wsel=null,foot0=null,pop=null,drag=null,cardDrag=false,fine=matchMedia('(hover:hover)').matches;const mouse={get fine(){return fine;}};
const isDr=k=>k==='door'||k==='doorW'||!!PARTS[k].dr;/* 바닥에 붙는 문 */
const $h=i=>document.getElementById(i);
const aim=(x,y)=>{const b=cv.getBoundingClientRect();camRay((x-b.left)/b.width*2-1,-((y-b.top)/b.height*2-1),wo,wd);HRC.set(wo,wd);HRC.far=1e4;root.updateMatrixWorld();mi.copy(root.matrixWorld).invert();LR.set(wo,wd).applyMatrix4(mi);};
const onPlane=(n,c)=>{PLN.set(n,-c);return LR.intersectPlane(PLN,new THREE.Vector3());};
const hitAt=(x,y)=>{aim(x,y);const h=HRC.intersectObjects([...G.children,base])[0];if(!h)return null;const n=h.face.normal,p=h.point.clone().applyMatrix4(mi),yb=H.base*.125,id=h.object===base?-2:partAt(h.object,h.faceIndex);if(id===-1){const w=wallAt(x,y);if(w)return w;}const a=[Math.abs(n.x),Math.abs(n.y),Math.abs(n.z)],m=a.indexOf(Math.max(...a)),ax=[0,0,0];ax[m]=Math.sign([n.x,n.y,n.z][m]);
 const cell=s=>[Math.floor((p.x+ax[0]*s-O)/U),Math.floor((p.y+ax[1]*s-yb)/U),Math.floor((p.z+ax[2]*s-O)/U)];return {p,id,ax,yb,hit:cell(-.045),out:cell(.06)};};
/* 창·루버를 뚫고 벽 블록만 찾는다. 광선이 먼 데서 오므로 필지 상자 앞에서 시작한다 */
const wallAt=(x,y)=>{aim(x,y);const yb=H.base*.125,c0=new THREE.Vector3(0,.8,0),s=Math.max(0,c0.sub(LR.origin).dot(LR.direction)-5),oo=LR.origin.clone().addScaledVector(LR.direction,s),o=[(oo.x-O)/U,(oo.y-yb)/U,(oo.z-O)/U],d=[LR.direction.x/U,LR.direction.y/U,LR.direction.z/U],c=o.map(Math.floor),st=d.map(Math.sign),dt=d.map(v=>v?Math.abs(1/v):Infinity),nx=o.map((v,i)=>d[i]?(st[i]>0?c[i]+1-v:v-c[i])*dt[i]:Infinity);let ax=null,t=0;
 for(let k=0;k<400&&t<14;k++){if(H.V[key(...c)]){if(!ax)return null;return {hit:c.slice(),ax,out:c.map((v,i)=>v+ax[i]),id:-1,yb,p:new THREE.Vector3(O+(o[0]+d[0]*t)*U,yb+(o[1]+d[1]*t)*U,O+(o[2]+d[2]*t)*U)};}const m=nx[0]<nx[1]?(nx[0]<nx[2]?0:2):(nx[1]<nx[2]?1:2);t=nx[m];nx[m]+=dt[m];c[m]+=st[m];ax=[0,0,0];ax[m]=-st[m]||0;}return null;};
const inside=c=>c[0]>=0&&c[0]<KW&&c[2]>=0&&c[2]<KW&&c[1]>=0&&c[1]<HMAX;
const isFloor=P=>P&&(P.k==='pad'||P.k==='steps'||PARTS[P.k].floor);

/* ---------- 놓을 수 있는가 ---------- */
const foot=P=>{const d=PARTS[P.k],w=P.w||d.w,l=P.d||d.d;return (P.r||0)%2?[P.x,P.z,l,w]:[P.x,P.z,w,l];};
const hits=(a,b)=>a[0]<b[0]+b[2]&&b[0]<a[0]+a[2]&&a[1]<b[1]+b[3]&&b[1]<a[1]+a[3];
const wallOK=(P,me)=>{const d=PARTS[P.k],n=DIRS[P.d].n,cs=coverOf(P),free=a=>H.V[key(...a)]&&!H.V[key(a[0]+n[0],a[1],a[2]+n[2])];if(P.k==='canopy'?!cs.some(free):!cs.every(free))return '벽 '+(P.w||d.w)+'×'+(P.h||d.h)+'칸이 필요해요';if(!d.over){const u=new Set(cs.map(c=>key(...c)));if(H.P.some((p,i)=>i!==me&&PARTS[p.k].wall&&!PARTS[p.k].over&&p.d===P.d&&coverOf(p).some(c=>u.has(key(...c)))))return '다른 창·문과 겹쳐요';}return '';};
const floorOK=(P,me)=>{const f=foot(P),d=PARTS[P.k];if(f[0]<0||f[1]<0||f[0]+f[2]>KW||f[1]+f[3]>KW)return '필지 밖이에요';if(d.roof)return '';if(P.k!=='pad')for(let i=0;i<f[2];i++)for(let j=0;j<f[3];j++)if(H.V[key(f[0]+i,0,f[1]+j)])return '집과 겹쳐요';
 const solid=k=>!PARTS[k].roof&&!PARTS[k].wall&&!PARTS[k].lite&&!PARTS[k].hide&&!PARTS[k].floor,same=k=>d.floor?!!PARTS[k].floor:P.k==='pad'?k==='pad'||k==='steps':P.k==='steps'?solid(k):solid(k)&&k!=='pad';
 return H.P.some((p,i)=>i!==me&&same(p.k)&&hits(f,foot(p)))?'다른 건축과 겹쳐요':'';};
const propOK=P=>{const r=PARTS[P.k].rad*(P.sz||1)/U;if(P.x<.2||P.z<.2||P.x>KW-.2||P.z>KW-.2)return '필지 밖이에요';const y=P.on?+P.on.split(',')[1]+1:0;for(let i=Math.floor(P.x-r);i<=Math.floor(P.x+r);i++)for(let j=Math.floor(P.z-r);j<=Math.floor(P.z+r);j++){if(!H.V[key(i,y,j)])continue;const dx=P.x-Math.max(i,Math.min(P.x,i+1)),dz=P.z-Math.max(j,Math.min(P.z,j+1));if(dx*dx+dz*dz<r*r*.98)return '벽에 닿아요';}return '';};
const why=(P,me)=>PARTS[P.k].wall?wallOK(P,me):PARTS[P.k].lite?propOK(P):floorOK(P,me);
const prune=()=>{H.P=H.P.filter(P=>{const d=PARTS[P.k];if(P.on){const [x,y,z]=P.on.split(',').map(Number);return H.V[P.on]&&!H.V[key(x,y+1,z)];}if(d.lite)return !propOK(P);if(!d.wall)return true;return !wallOK(P,H.P.indexOf(P));});};
const wallTo=(P,q)=>{const D=DIRS.findIndex(o=>o.n[0]===q.ax[0]&&o.n[2]===q.ax[2]);if(D<0||q.ax[1])return null;const d=PARTS[P.k],w=P.w||d.w,h=P.h||d.h,t=DIRS[D].t,o=Math.floor((w-1)/2),c=q.hit,dr=isDr(P.k),N={...P,d:D,x:c[0]-t[0]*o,z:c[2]-t[2]*o,y:dr?0:Math.max(0,c[1]-(P.k==='vine'?h-1:Math.floor((h-1)/2)))};if(dr)N.m=H.V[key(...c)]||P.m;return N;};


/* ---------- 고름 표시: 노란 막 + 게임 테두리 통로(rend의 OLRT)에 색만 바꿔 싣는다 ---------- */
let ol=null;/* {g,c,w} */
const maskOf=g=>{const L=[];g.traverse(m=>{if(m.isMesh&&!m.userData.mk)L.push(m);});for(const m of L){const e=new THREE.Mesh(m.geometry,OLMASK);e.userData.mk=1;e.userData.own=1;e.userData.keep=1;e.layers.set(1);e.frustumCulled=false;m.add(e);}return g;};
const setOL=(g,c,w,f)=>{if(ol&&ol.g)drop(ol.g);ol=null;need=true;if(!g)return;maskOf(g);const fm=f?new THREE.MeshBasicMaterial({color:c,transparent:true,opacity:f,depthWrite:false,toneMapped:false,side:THREE.DoubleSide,polygonOffset:true,polygonOffsetFactor:-3,polygonOffsetUnits:-3}):null;g.traverse(m=>{if(!m.isMesh||m.userData.mk)return;if(fm)m.material=fm;else m.visible=false;m.castShadow=m.receiveShadow=false;m.renderOrder=4;});keepG(g);root.add(g);ol={g,c,w,f,fm,t:performance.now()};};
/* rend가 묻는다: 지금 두를 테두리 색·굵기 */
const outline=()=>{if(!ON)return null;if(hand&&hand.g)return {c:hand.ok?'#8df04f':'#ff5a48',w:2.6};if(!ol)return null;const e=Math.max(0,1-(performance.now()-ol.t)/240)**2;if(ol.fm)ol.fm.opacity=ol.f+e*.45;if(e>0)need=true;return {c:ol.c,w:ol.w*(1+e*1.6)};};
let hov=-1;const hover=i=>{if(i===hov)return;hov=i;if(sel>=0||wsel||hand||blk)return;const P=H.P[i];setOL(P&&!PARTS[P.k].hide?buildPart(H,P):null,'#ffffff',1.6,.07);};

/* ---------- 상태 ---------- */
const rebuild=(skip=-1)=>{mesh(ON,false,skip);G=ON.m;ON.dirtyS=true;};
const snap=()=>{undo.push(JSON.stringify(H));redo=[];if(undo.length>80)undo.shift();};
const setH=j=>{H=j;MHS.set(ON.id,H);ON.H=H;};
const keep=()=>{dirty=true;stamp(ON);clearTimeout(keep.t);keep.t=setTimeout(()=>save(),500);};
const time=(a,b,s)=>{if(!a.length)return;popEnd();letGo();b.push(JSON.stringify(H));setH(JSON.parse(a.pop()));rebuild();keep();snd(s);ui();};
const place=()=>{};
const snd=n=>{try{if(n==='item')SND.ui('item');else fxNote(n);}catch(e){}};
const toW=v=>root.localToWorld(v.clone());
const boxOf=g=>{const b=new THREE.Box3();g.traverse(m=>{if(!m.isMesh||m.userData.mk)return;if(!m.geometry.boundingBox)m.geometry.computeBoundingBox();b.union(m.geometry.boundingBox);});return b;};
const puff=b=>{const c=b.getCenter(new THREE.Vector3());c.y=b.min.y+.05;const w=toW(c);burst(w.x,w.y,w.z,'bld',7);};
const viewD=v=>{cam.getWorldDirection(v);const a=root.rotation.y,c=Math.cos(-a),s=Math.sin(-a),x=v.x*c+v.z*s,z=-v.x*s+v.z*c;v.x=x;v.z=z;return v;};
const popIn=(i,cells)=>{popEnd();if(cells){rebuild();puff(cellBox(cells));return;}rebuild(i);const g=keepG(buildPart(H,H.P[i])),b=boxOf(g),c=b.getCenter(new THREE.Vector3());root.add(g);if(!PARTS[H.P[i].k].wall)c.y=b.min.y;pop={g,c,t:performance.now()};puff(b);};
const popEnd=()=>{if(!pop)return;drop(pop.g);pop=null;rebuild();};
const cellBox=L=>{const b=new THREE.Box3(),yb=H.base*.125;for(const c of L){b.expandByPoint(new THREE.Vector3(O+c[0]*U,yb+c[1]*U,O+c[2]*U));b.expandByPoint(new THREE.Vector3(O+(c[0]+1)*U,yb+(c[1]+1)*U,O+(c[2]+1)*U));}return b;};
/* 필지를 화면 가운데로(아래 카드 줄만큼 위로): 직교 카메라는 높이 0인 바닥을 보므로 필지 높이만큼 되짚는다 */
const center=()=>{const q=1.3576,y=root.position.y+.35-V.k*(isPh()?.1:.07),c=root.position;V.tx=c.x-Math.cos(V.a)*y*q;V.tz=c.z-Math.sin(V.a)*y*q;setCam();};
const keysDn={};let lastT=0,turnT=0,seenW=null;
const tick=()=>{const now=performance.now(),dt=Math.min(.05,(now-lastT)/1000);lastT=now;
 if(turnT){center();if(now>turnT)turnT=0;need=true;}
 if(pop){const t=(now-pop.t)/360;if(t>=1)popEnd();else{const s=1-.34*Math.exp(-7*t)*Math.cos(14*t),w=1+(1-s)*.55;pop.g.scale.set(w,s,w);pop.g.position.set(pop.c.x*(1-w),pop.c.y*(1-s),pop.c.z*(1-w));}need=true;}
 if(hand&&hand.g){hand.g.position.copy(hand.g.userData.p0);hand.g.position.y+=Math.sin(now/260)*.008;need=true;}
 const mx=(keysDn.d?1:0)-(keysDn.a?1:0),mz=(keysDn.w?1:0)-(keysDn.s?1:0);if(mx||mz){panPx(-mx*dt*520,mz*dt*520);need=true;}};
/* ---------- 격자 맞춤 / 자유 ---------- */
let freeOn=false,shift=false,lastPt=null;const free=()=>freeOn!==shift;
/* 폭이 홀수 칸이면 칸 가운데, 짝수 칸이면 칸 경계에 맞춘다 */
const snapXZ=(k,x,z)=>{const d=PARTS[k],g=(v,w)=>w%2?Math.floor(v)+.5:Math.round(v);return [g(x,d.w),g(z,d.d)];};
const reFree=()=>{if(hand&&PARTS[hand.P.k].lite){if(lastPt&&!hand.wait)carry(...lastPt);else if(!free()){const q=snapXZ(hand.P.k,hand.P.x,hand.P.z);hand.P.x=q[0];hand.P.z=q[1];}show();ui();}};

/* ---------- 들기 · 옮기기 · 놓기 ---------- */
const GM={};const ghostMat=(m,bad)=>{const k=m.uuid+bad;if(GM[k])return GM[k];const c=GM[k]=m.clone();c.transparent=true;c.opacity=bad?.62:.84;c.depthWrite=true;if(bad){c.depthTest=false;c.color=c.color.clone().lerp(new THREE.Color('#ff5a48'),.65);if(c.emissive)c.emissive=new THREE.Color('#7a1c12');}return c;};
/* 발밑 칸: 놓을 수 있으면 초록, 막히면 붉은 빗금 */
const cellTex=bad=>{const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d');g.fillStyle=bad?'#ff6a55b0':'#8fe05ab0';g.beginPath();g.roundRect(3,3,58,58,9);g.fill();if(bad){g.save();g.clip();g.strokeStyle='#fff9';g.lineWidth=7;for(let i=-64;i<64;i+=20){g.beginPath();g.moveTo(i,64);g.lineTo(i+64,0);g.stroke();}g.restore();}g.strokeStyle='#fffd';g.lineWidth=3;g.beginPath();g.roundRect(3,3,58,58,9);g.stroke();const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t;};
const CM=[0,1].map(b=>new THREE.MeshBasicMaterial({map:cellTex(b),transparent:true,depthWrite:false,toneMapped:false,side:THREE.DoubleSide,depthTest:!b,polygonOffset:true,polygonOffsetFactor:-4,polygonOffsetUnits:-4})),RM=[0,1].map(b=>new THREE.MeshBasicMaterial({color:b?'#ff6a55':'#9be85f',transparent:true,opacity:.75,depthWrite:false,toneMapped:false}));
const Q0=new THREE.PlaneGeometry(U*.98,U*.98).rotateX(-Math.PI/2),RG=new THREE.RingGeometry(.86,1,40).rotateX(-Math.PI/2),DG=new THREE.CircleGeometry(.86,40).rotateX(-Math.PI/2),DM=[0,1].map(b=>new THREE.MeshBasicMaterial({color:b?'#ff6a55':'#9be85f',transparent:true,opacity:.28,depthWrite:false,toneMapped:false}));
const marks=()=>{if(foot0){root.remove(foot0);foot0=null;}setOL(null);hov=-1;need=true;const P=hand?hand.P:H.P[sel],yb=H.base*.125;
 if(wsel){const [x,y,z]=wsel.split(',').map(Number);const m=new THREE.Mesh(new THREE.BoxGeometry(U,U,U)),g=new THREE.Group();m.position.set(O+(x+.5)*U,yb+(y+.5)*U,O+(z+.5)*U);g.add(m);setOL(g,'#ffdf2e',3.4,.3);return;}
 if(!P)return;const d=PARTS[P.k];
 if(hand){const b=hand.ok?0:1;foot0=new THREE.Group();
  if(d.wall);
  else if(d.lite&&free()){const r=Math.max(.1,d.rad*(P.sz||1)*1.25),y=(P.y??surfY(H,P.x,P.z))+.014;for(const [g,m] of [[RG,RM],[DG,DM]]){const e=new THREE.Mesh(g,m[b]);e.position.set(O+P.x*U,y,O+P.z*U);e.scale.setScalar(r);foot0.add(e);}}
  else{const f=d.lite?[P.x-d.w/2,P.z-d.d/2,d.w,d.d]:foot(P);for(let i=0;i<f[2];i++)for(let j=0;j<f[3];j++){const m=new THREE.Mesh(Q0,CM[b]);m.position.set(O+(f[0]+i+.5)*U,(d.lite?P.y??surfY(H,f[0]+i+.5,f[1]+j+.5):P.k!=='pad'&&padAt(H,f[0]+i,f[1]+j)?yb:0)+.022,O+(f[1]+j+.5)*U);foot0.add(m);}}
  foot0.traverse(m=>{m.renderOrder=5;});root.add(foot0);return;}
 setOL(buildPart(H,P),'#ffdf2e',3.6,.3);};
const show=()=>{drop(hand.g);const no=why(hand.P,hand.src);hand.why=no;hand.ok=!no;const g=hand.g=buildPart(H,hand.P),P=hand.P;g.traverse(m=>{if(m.isMesh){m.material=ghostMat(m.material,no?1:0);m.castShadow=!no;if(no)m.renderOrder=7;}});if(PARTS[P.k].wall)g.position.set(...DIRS[P.d].n).multiplyScalar(.075);else g.position.y=.05;maskOf(g);keepG(g);g.userData.y0=g.position.y;g.userData.p0=g.position.clone();root.add(g);marks();clearTimeout(sayT);const t=$h('mhsay'),go=document.querySelector('#mhhand .go');t.className='glass'+(no?' bad':'');t.textContent=no||hint();if(go)go.style.opacity=no?.45:1;};
const topOf=P=>P.y??(PARTS[P.k].lite?surfY(H,P.x,P.z):padAt(H,P.x,P.z)?H.base*.125:0);
const lift=(i,x,y)=>{popEnd();const P=H.P[i];hand={P:{...P},src:i,y:topOf(P),dx:0,dz:0};if(x!==undefined&&!PARTS[P.k].wall){aim(x,y);const p=onPlane(UP,hand.y);if(p){hand.dx=P.x-(p.x-O)/U;hand.dz=P.z-(p.z-O)/U;}}sel=-1;wsel=null;blk=null;rebuild(i);show();snd('pick');navigator.vibrate&&navigator.vibrate(12);};
const carry=(x,y)=>{lastPt=[x,y];const P=hand.P,d=PARTS[P.k];let N=null;
 if(d.wall){const q=wallAt(x,y);if(q)N=wallTo(P,q);}
 else{let p=null,q=null;if(d.lite){q=hitAt(x,y);if(q&&q.ax[1]>0&&(q.id<0||isFloor(H.P[q.id])))p=q.p;else if(q&&(q.id===-1||q.id>=0&&PARTS[H.P[q.id].k].wall?(q=wallAt(x,y)):q.id>=0&&H.P[q.id].k==='pad')&&!q.ax[1]){/* 벽(창 포함)을 겨누면 벽 앞에 선다 */const r=d.rad*(P.sz||1)+.03,X=(q.p.x+q.ax[0]*r-O)/U,Z=(q.p.z+q.ax[2]*r-O)/U,N0={...P,x:X,z:Z};if(!free()){[N0.x,N0.z]=snapXZ(P.k,X,Z);}delete N0.on;delete N0.y;if(!free()&&propOK(N0)==='벽에 닿아요'){N0.x+=q.ax[0];N0.z+=q.ax[2];}if(N0.x===P.x&&N0.z===P.z)return;hand.P=N0;show();return;}else q=null;}if(!p){aim(x,y);p=onPlane(UP,hand.y);}if(!p)return;const X=(p.x-O)/U+hand.dx,Z=(p.z-O)/U+hand.dz;
  if(d.lite){const [SX,SZ]=free()?[X,Z]:snapXZ(P.k,X,Z);N={...P,x:Math.max(-.6,Math.min(KW+.6,SX)),z:Math.max(-.6,Math.min(KW+.6,SZ))};delete N.on;delete N.y;const fx=Math.floor(N.x),fz=Math.floor(N.z),k=q&&q.id===-1?key(fx,q.hit[1],fz):null;if(k&&H.V[k]&&!H.V[key(fx,q.hit[1]+1,fz)]){N.on=k;N.y=q.yb+(q.hit[1]+1)*U;}}
  else{const f=foot(P),c=hand.src<0||hand.mid?[f[2]/2,f[3]/2]:[0,0];N={...P,x:Math.max(0,Math.min(KW-f[2],Math.round(X-c[0]))),z:Math.max(0,Math.min(KW-f[3],Math.round(Z-c[1])))};}}
 if(!N||['x','y','z','d','on'].every(k=>N[k]===P[k]))return;const st=!d.lite||!free();hand.P=N;show();if(st)snd('item');};
/* 새 부품은 화면 앞쪽의 빈자리를 찾아 띄운다 */
const spot=P=>{const d=PARTS[P.k],L=[];if(d.roof)return P;if(d.wall){const D0=[...DIRS.keys()].sort((a,b)=>{const v=new THREE.Vector3();viewD(v);const f=i=>v.x*DIRS[i].n[0]+v.z*DIRS[i].n[2];return f(a)-f(b);});for(const D of D0.slice(0,2))for(const y of [1,0,2,3,4])for(let i=0;i<KW;i++)for(let j=0;j<KW;j++)L.push({...P,d:D,x:i,z:j,y:isDr(P.k)?0:y});}
 else if(d.lite)for(let r=0;r<9;r+=.8)for(let a=0;a<6.28;a+=.7){const [x,z]=snapXZ(P.k,6+Math.cos(a)*r,10+Math.sin(a)*r);L.push({...P,x,z});}else for(let z=KW;z>=0;z--)for(const x of [4,5,3,6,2,7,1,8,0,9,10,11])L.push({...P,x,z});
 for(const N of L)if(!why(N,-1)){if(isDr(P.k))N.m=H.V[key(N.x,0,N.z)];return N;}return {...P,x:4,z:8,y:d.wall?1:undefined,d:d.wall?0:P.d};};
const newP=k=>{const d=PARTS[k],P={k,x:0,z:0},like=q=>(H.P.find(p=>p.k===q)||{m:'stone'}).m;if(d.lite)Object.assign(P,{f:1,rot:['mail','seat'].includes(k)?0:Math.random()*6.28,sz:1,q:1+((Math.random()*900)|0)});if(k==='pad')Object.assign(P,{w:4,d:3,m:like('pad')});if(k==='steps')P.m=like('steps');if(k==='louver')P.h=.75;if(d.roof){/* 지붕은 지금 벽을 덮는 크기로 */let a=99,b=-1,c=99,e=-1;for(const q in H.V){const [x,,z]=q.split(',').map(Number);a=Math.min(a,x);b=Math.max(b,x);c=Math.min(c,z);e=Math.max(e,z);}if(b>=0&&/^roof[TK]$/.test(k))Object.assign(P,{x:a,z:c,w:b-a+1,d:e-c+1});else if(b>=0)Object.assign(P,{x:Math.round((a+b+1-d.w)/2),z:Math.round((c+e+1-d.d)/2)});}return P;};
const takeNew=(k,at)=>{popEnd();blk=null;sel=-1;wsel=null;hand={P:spot(newP(k)),src:-1,y:0,dx:0,dz:0};if(PARTS[k].wall&&hand.P.y===undefined)hand.P.y=0;show();if(at)carry(...at);snd('pick');ui();say(hint());};
const letGo=()=>{if(hand){drop(hand.g);const s=hand.src;hand=null;if(s>=0)rebuild();}else if(blk)blk=null;sel=-1;wsel=null;if(bg)bg.visible=false;marks();say('');ui();};
const put=again=>{if(!hand)return;if(!hand.ok){say(hand.why,1);return false;}snap();const P=hand.P,s=hand.src;drop(hand.g);hand=null;if(s>=0)H.P[s]=P;else H.P.push(P);const i=s>=0?s:H.P.length-1;snd(PARTS[P.k].lite?'build':'land');popIn(i);place();keep();
 if(again&&s<0){const N=newP(P.k);hand={P:{...P,rot:N.rot,q:N.q},src:-1,y:0,dx:0,dz:0};}else sel=s>=0||!mouse.fine?i:-1;if(hand){hand.wait=true;hand.ok=false;}marks();if(foot0){root.remove(foot0);foot0=null;}ui();say(hand?hint():'');return true;};
const turn=s=>{const go=N=>{const d=PARTS[N.k];if(d.wall)return;if(d.lite)N.rot=(N.rot||0)-s*(free()?Math.PI/12:Math.PI/2);else if(N.k==='pad'||d.floor){const a=N.w||d.w;N.w=N.d||d.d;N.d=a;}else N.r=((N.r||0)+(s>0?3:1))%4;};if(hand){go(hand.P);if(!PARTS[hand.P.k].lite){const f=foot(hand.P);hand.P.x=Math.max(0,Math.min(KW-f[2],hand.P.x));hand.P.z=Math.max(0,Math.min(KW-f[3],hand.P.z));}show();snd('rotate');}else if(sel>=0)edit(go,'rotate');};
const edit=(f,s)=>{const N={...H.P[sel]};f(N);const no=why(N,sel);if(no)return say(no,1);popEnd();snap();H.P[sel]=N;prune();rebuild();marks();place();keep();snd(s||'item');ui();};
/* 기단을 늘이고 줄이면 그 끝에 붙은 계단·루버·화단이 따라 움직인다 */
const padSize=(ax,v)=>{const P=H.P[sel],o=JSON.stringify(H.P),K=ax?['z','d']:['x','w'],e=P[K[0]]+P[K[1]],dv=v-P[K[1]],f0=foot(P);const near=H.P.map((p,i)=>{const q=PARTS[p.k];if(i===sel||q.wall||q.lite||q.hide||q.floor||p.k==='pad')return false;const f=foot(p);return f[ax]===e&&hits(ax?[f0[0],0,f0[2],1]:[0,f0[1],1,f0[3]],ax?[f[0],0,f[2],1]:[0,f[1],1,f[3]]);});H.P=H.P.map((p,i)=>i===sel?{...p,[K[1]]:v}:near[i]?{...p,[K[0]]:p[K[0]]+dv}:p);let no='';H.P.forEach((p,i)=>{if(!no&&(i===sel||near[i]))no=floorOK(p,i);});const now=H.P;H.P=JSON.parse(o);if(no)return say(no,1);popEnd();snap();H.P=now;rebuild();marks();place();keep();snd('item');ui();};
const resize=(l,f,v)=>H.P[sel].k==='pad'?padSize(l==='깊이'?1:0,v):edit(N=>f(N,v));
const stash=()=>{popEnd();if(wsel){snap();delete H.V[wsel];wsel=null;}else if(sel>=0){snap();puff(boxOf(tmpBox(H.P[sel])));H.P.splice(sel,1);sel=-1;}else return;prune();rebuild();marks();place();keep();snd('erase');ui();};
const tmpBox=P=>{const g=buildPart(H,P);g.traverse(m=>m.geometry&&m.geometry.computeBoundingBox());return g;};
const copy=()=>{const s=H.P[sel];hand={P:{...s},src:-1,y:topOf(s),dx:0,dz:0};if(PARTS[s.k].lite)hand.P.q=(s.q||1)+77;const f=PARTS[s.k].wall||PARTS[s.k].lite?null:foot(s),t=PARTS[s.k].wall?DIRS[s.d].t:null,w=s.w||PARTS[s.k].w;for(const [a,b] of [[1,0],[-1,0],[0,1],[0,-1]]){const N={...hand.P};if(t){if(b)N.y+=b*(s.h||PARTS[s.k].h);else{N.x+=t[0]*a*w;N.z+=t[2]*a*w;}}else if(f){N.x+=a*f[2];N.z+=b*f[3];}else{N.x+=a*PARTS[s.k].w;N.z+=b*PARTS[s.k].d;if(N.on){const y=+N.on.split(',')[1];N.on=key(Math.floor(N.x),y,Math.floor(N.z));if(!H.V[N.on])continue;}}if(!why(N,-1)){hand.P=N;break;}}sel=-1;show();snd('pick');ui();say(hint());};

/* ---------- 벽 블록 붓 ---------- */
const bg=new THREE.Mesh(new RoundedBoxGeometry(1,1,1,2,.04),new THREE.MeshStandardMaterial({transparent:true,opacity:.74,depthWrite:false,roughness:.8}));bg.visible=false;bg.renderOrder=6;
/* 겨눈 면에 붙은 n×n칸 */
const brush=(c,ax)=>{const L=[],n=bn||1,o=n===3?-1:0,m=ax[0]?0:ax[1]?1:2,[u,v]=[[2,1],[0,2],[0,1]][m];for(let i=0;i<n;i++)for(let j=0;j<n;j++){const q=c.slice();q[u]+=i+o;q[v]+=j+o;L.push(q);}return L;};
const blockHit=(x,y)=>{const q=hitAt(x,y);if(!q)return null;const P=q.id>=0?H.P[q.id]:null;if(q.id===-2||isFloor(P))return bm==='add'?{c:[q.out[0],0,q.out[2]],ax:[0,1,0],p:q.p}:null;const w=P?wallAt(x,y):q;if(!w)return null;return {c:bm==='add'?w.out:w.hit,ax:w.ax,p:w.p};};
const can=c=>{if(!inside(c))return false;const f=H.V[key(...c)];if(bm!=='add')return f!==undefined&&(bm==='del'||f!==blk);if(f!==undefined)return false;return !(c[1]===0&&H.P.some(p=>{const d=PARTS[p.k];return !d.wall&&!d.roof&&!d.lite&&!d.hide&&!d.floor&&p.k!=='pad'&&hits([c[0],c[2],1,1],foot(p));}));};
const aimBlock=(x,y)=>{const h=blk?blockHit(x,y):null;bg.visible=false;need=true;if(!h)return;const L=brush(h.c,h.ax),ok=L.filter(can),b=cellBox(L.filter(inside).length?L.filter(inside):[h.c]);b.getCenter(bg.position);b.getSize(bg.scale).addScalar(bm==='add'?-.004:.02);const bad=!ok.length;if(bad&&bm!=='add')return;bg.material.color.set(bad||bm==='del'?'#ff6a55':({stone:'#dcb27c',brick:'#c4694c'})[blk]||WALLS[blk].c);bg.visible=true;};
const stroke=(L)=>{let ok=L.filter(can);if(!ok.length)return false;if(!drag.snapped){snap();drag.snapped=true;}
 if(bm==='swap'&&!bn){const m0=H.V[key(...ok[0])],st=[ok[0]];while(st.length){const c=st.pop(),j=key(...c);if(H.V[j]!==m0)continue;H.V[j]=blk;for(const d of [[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]])st.push(c.map((v,i)=>v+d[i]));}}
 else for(const c of ok){if(bm==='del')delete H.V[key(...c)];else H.V[key(...c)]=blk;}
 if(bm==='swap')for(const p of H.P)if(p.k==='door'||p.k==='doorW')p.m=H.V[key(...coverOf(p)[0])]||p.m;else;else prune();rebuild();if(bm!=='swap')puff(cellBox(ok));snd(bm==='del'?'erase':'block');keep();return true;};
/* 끌면 처음 누른 면을 따라 이어서 놓는다 */
const strokeTo=(x,y)=>{const s=drag.st;aim(x,y);const n=new THREE.Vector3(...s.ax).normalize(),p=onPlane(n,n.dot(s.p));if(!p)return;const yb=H.base*.125,m=s.ax[0]?0:s.ax[1]?1:2,c=[Math.floor((p.x-O)/U),Math.floor((p.y-yb)/U),Math.floor((p.z-O)/U)];c[m]=s.c[m];const k=key(...c);if(k===drag.last)return;drag.last=k;stroke(brush(c,s.ax));};

/* ---------- 화면 글·단추 ---------- */
const IC={home:'<path d="M4 11 12 4.500 20 11"/><path d="M6 9.500V19.500h12V9.500"/><path d="M10 19.500v-5h4v5"/>',l:'<path d="M4 5v5h5"/><path d="M4.600 10A8 8 0 1 1 5 15.500"/>',r:'<path d="M20 5v5h-5"/><path d="M19.400 10A8 8 0 1 0 19 15.500"/>',un:'<path d="M9 5 4 10l5 5"/><path d="M4 10h10a5.500 5.500 0 0 1 0 8h-2"/>',re:'<path d="m15 5 5 5-5 5"/><path d="M20 10H10a5.500 5.500 0 0 0 0 8h2"/>',ok:'<path d="m5 13 4.500 4.500L19 7"/>',x:'<path d="M6 6l12 12M18 6 6 18"/>',bag:'<path d="M5 9h14l-1 11H6z"/><path d="M9 9V7a3 3 0 0 1 6 0v2"/>',cp:'<rect x="8" y="8" width="12" height="12" rx="3"/><path d="M16 5.500A2.500 2.500 0 0 0 13.500 4H7a3 3 0 0 0-3 3v6.500A2.500 2.500 0 0 0 5.500 16"/>',mi:'<path d="M6 12h12"/>',pl:'<path d="M6 12h12M12 6v12"/>',mv:'<path d="M12 3v18M3 12h18M12 3 9.500 5.500M12 3l2.500 2.500M12 21l-2.500-2.500M12 21l2.500-2.500M3 12l2.500-2.500M3 12l2.500 2.500M21 12l-2.500-2.500M21 12l-2.500 2.500"/>',cam:'<path d="M12 4.500 18.500 8v7L12 18.500 5.500 15V8z"/><path d="M5.500 8 12 11.500 18.500 8M12 11.500v7"/><path d="M3 18.500c2 2 4 2.800 6 3M21 18.500c-2 2-4 2.800-6 3"/>'};
let cssOn=false;const css=()=>{if(cssOn)return;cssOn=true;const s=document.createElement('style');s.textContent=`
body.mh #top,body.mh #bar,body.mh #pick,body.mh #hamb,body.mh #msg,body.mh #ctx,body.mh #ptip,body.mh #ghi,body.mh .fc-chip{display:none!important}
#mhgo{position:fixed;z-index:21;left:50%;transform:translateX(-50%);bottom:calc(108px + env(safe-area-inset-bottom,0px));height:46px;padding:0 20px 0 15px;border-radius:23px;color:#fff;font-size:15px;display:flex;align-items:center;gap:8px}
#mhui{position:fixed;inset:0;z-index:22;pointer-events:none;-webkit-touch-callout:none}#mhui[hidden]{display:none}#mhui>*{pointer-events:auto}
#mhui svg,#mhgo svg{width:20px;height:20px;flex:none;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
#mhui button{color:var(--fg)}#mhui button:active{transform:scale(.95)}
#mhui kbd{font:600 11px/1 var(--font);background:rgba(255,255,255,.16);border-radius:5px;padding:3px 5px;color:var(--fg2)}@media(hover:none){#mhui kbd{display:none}}
#mhside{position:absolute;right:max(16px,env(safe-area-inset-right,0px));top:calc(12px + env(safe-area-inset-top,0px));display:flex;gap:2px;padding:3px;--r:16px}#mhside button{width:40px;height:40px;padding:0;display:grid;place-items:center;border-radius:13px}#mhside .done{width:auto;padding:0 16px;background:var(--b600);margin-left:3px}
#mhsay{position:absolute;left:50%;top:calc(66px + env(safe-area-inset-top,0px));transform:translateX(-50%);--r:20px;padding:9px 16px;font:600 14px/1.3 var(--font);white-space:nowrap;max-width:calc(100vw - 24px);pointer-events:none}#mhsay:empty{display:none}#mhsay.bad{background:rgba(200,62,48,.9)}#mhsay.no{background:rgba(200,62,48,.9);animation:mhs .3s}@keyframes mhs{25%{margin-left:-7px}75%{margin-left:7px}}
#mhbar{position:absolute;left:50%;transform:translateX(-50%);bottom:calc(12px + env(safe-area-inset-bottom,0px));width:min(760px,calc(100% - 24px));padding:6px;--r:22px;transition:translate .24s cubic-bezier(.32,.72,0,1),opacity .2s}#mhbar.off{translate:0 40%;opacity:0;pointer-events:none}
#mhtabs,#mhcards{display:flex;gap:4px;overflow-x:auto;scrollbar-width:none}#mhtabs::-webkit-scrollbar,#mhcards::-webkit-scrollbar{display:none}#mhtabs button{padding:9px 12px;flex:none}#mhcards{padding-top:4px;touch-action:pan-x}
#mhcards button{flex:none;width:76px;padding:4px 2px 7px;border-radius:14px;font-size:12px;display:grid;justify-items:center;touch-action:pan-x}#mhcards img{width:58px;height:58px;pointer-events:none}#mhcards.home button{width:104px}#mhcards.home img{width:84px;height:66px;object-fit:contain}
#mhhand{position:absolute;right:max(16px,env(safe-area-inset-right,0px));bottom:calc(16px + env(safe-area-inset-bottom,0px));width:248px;padding:8px;display:flex;flex-direction:column;gap:6px;--r:22px}#mhhand:empty{display:none}#mhhand.up{bottom:calc(168px + env(safe-area-inset-bottom,0px))}
#mhhand .nm{text-align:center;font:700 15px var(--font);color:#ffe155;padding:3px 0 1px}#mhhand .rt{display:flex;align-items:center;justify-content:space-between;font:600 13px var(--font);color:var(--fg2)}#mhhand .rt button{height:44px;min-width:52px;padding:0 10px;display:flex;align-items:center;justify-content:center;gap:6px;background:var(--sub)}
#mhhand .pl,#mhhand .sg{display:flex;gap:4px}#mhhand .pl button,#mhhand .sg button{flex:1 1 0;height:44px;padding:0 6px;display:flex;align-items:center;justify-content:center;gap:7px;background:var(--sub)}#mhhand .sg button[aria-pressed=true],#mhhand .pl .go{background:var(--b600)}
@media(max-width:600px){#mhhand{left:12px;right:12px;width:auto}#mhhand.up{bottom:calc(162px + env(safe-area-inset-bottom,0px))}#mhhand .two{display:flex;gap:12px}#mhhand .two>*{flex:1 1 0}#mhbar{width:calc(100% - 24px)}#mhgo{bottom:calc(80px + env(safe-area-inset-bottom,0px))}}
@media(min-width:601px){#mhhand .two{display:flex;flex-direction:column;gap:6px}}`;document.head.appendChild(s);};
const el=(t,c,p)=>{const e=document.createElement(t);if(c)e.className=c;if(p)p.append(e);return e;};
const B=(p,o)=>{const b=el('button',o.c,p);b.type='button';if(o.i)b.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true">'+IC[o.i]+'</svg>';if(o.t)b.append(o.t);if(o.a){b.setAttribute('aria-label',o.a);b.title=o.a;}if(o.k)el('kbd','',b).textContent=o.k;if(o.on!==undefined)b.setAttribute('aria-pressed',String(o.on));b.disabled=!!o.dis;b.onclick=o.f;return b;};
let sayT=0;const hint=()=>{if(hand)return fine?(PARTS[hand.P.k].lite?(free()?'자유 배치 중':'Shift를 누르고 있으면 자유 배치'):'누르면 놓여요'):'끌어서 자리를 잡고 결정을 누르세요';if(blk)return {add:'벽이나 바닥을 누르거나 끌어서 쌓기',swap:'바꿀 벽을 누르거나 끌기',del:'뺄 블록을 누르거나 끌기'}[bm];return '';};
const say=(t,bad)=>{const s=$h('mhsay');if(!s)return;clearTimeout(sayT);s.className='glass';if(bad){void s.offsetWidth;s.className='glass no';snd('no');}s.textContent=t;if(t)sayT=setTimeout(()=>{s.className='glass';s.textContent=hint();},bad?1500:2400);};
const TABS=(()=>{const T={home:['견본 집'],block:['벽 블록',Object.keys(WALLS)],open:['문·창',['door','doorW','win','winT','winL','winG']],wall:['벽 장식',['canopy','wlamp','vine']],base:['바깥 건축',['pad','steps','louver','fbox','tile','peb']],prop:['소품',['pot','mail','bush','grass','seat','palm','fir']]};
 /* 건축 부품 묶음 2(kit2.js — 시설과 같은 자재): 부품이 적어 둔 갈래(tab)로 붙인다. 지붕은 새 갈래 */const X={home:T.home,block:T.block,open:T.open,wall:T.wall,roof:['지붕',[]],base:T.base,prop:T.prop};for(const k in PARTS){const d=PARTS[k];if(d.ext&&d.tab&&!d.hide&&X[d.tab]&&k!=='sgnW')X[d.tab][1].push(k);}return X;})();
const THUMB={};/* 카드 그림: 실제 부품을 게임 썸네일 그리개로 한 번만 찍는다 */
const shotG=(k,g,f=1)=>{const {rr,sc,cm,c}=thumbR();sc.add(g);const b=new THREE.Box3().setFromObject(g),m=b.getCenter(new THREE.Vector3()),v=new THREE.Vector3(.75,.62,1.2).normalize();cm.position.copy(m).addScaledVector(v,20);cm.lookAt(m);cm.updateMatrixWorld();let q=0;const p=new THREE.Vector3();for(let i=0;i<8;i++){p.set(i&1?b.max.x:b.min.x,i&2?b.max.y:b.min.y,i&4?b.max.z:b.min.z).applyMatrix4(cm.matrixWorldInverse);q=Math.max(q,Math.abs(p.x),Math.abs(p.y));}q*=1.06/f;cm.left=-q;cm.right=q;cm.top=q;cm.bottom=-q;cm.updateProjectionMatrix();rr.setClearColor(0,0);rr.clear();rr.render(sc,cm);THUMB[k]=c.toDataURL('image/png');sc.remove(g);g.traverse(e=>e.geometry&&e.geometry.dispose());};
const thumbOf=k=>{if(THUMB[k])return THUMB[k];if(WALLS[k])shotG(k,build({base:0,cop:'#fff',V:Object.fromEntries([0,1].flatMap(x=>[0,1].flatMap(y=>[0,1].map(z=>[key(x,y,z),k])))),P:[]}));else if(k[0]==='h'&&/^h\d$/.test(k))shotG(k,build(fresh(+k[1]),-1,true),1.12);else{const E={base:2,V:{},P:[]},P={k,x:4,z:4,y:PARTS[k].wall?1:undefined,d:PARTS[k].wall?0:undefined};if(PARTS[k].lite)Object.assign(P,{f:1,rot:k==='mail'||k==='seat'?.2:.5,q:7});if(k==='pad')Object.assign(P,{w:4,d:3,m:'stone'});if(k==='steps')P.m='stone';if(k==='louver')P.h=.75;shotG(k,buildPart(E,P));}return THUMB[k];};
const same=i=>JSON.stringify(fresh(i))===JSON.stringify(H);
const bar=()=>{const t=$h('mhtabs'),c=$h('mhcards'),sl=c.dataset.t===tab?c.scrollLeft:0;t.replaceChildren();c.replaceChildren();c.dataset.t=tab;c.className=tab==='home'?'home':'';
 for(const k in TABS)B(t,{t:TABS[k][0],on:k===tab,f:()=>{tab=k;if(k!=='block')blk=null;snd('item');ui();}});
 const card=(k,n,on,f)=>{const b=el('button','',c);b.type='button';b.setAttribute('aria-pressed',String(on));const m=el('img','',b);m.alt='';m.src=thumbOf(k);b.append(n);b.onclick=f;b.dataset.k=k;return b;};
 if(tab==='home')HOUSES.forEach((q,i)=>card('h'+i,q.n,same(i),()=>{if(same(i))return;snap();popEnd();sel=-1;wsel=null;setH(fresh(i));rebuild();marks();keep();snd('land');puff(boxOf(G));ui();}));
 else for(const k of TABS[tab][1])card(k,(WALLS[k]||PARTS[k]).n,k===blk,()=>{if(cardDrag)return;snd('pick');if(WALLS[k]){blk=blk===k&&bm==='add'?null:k;if(bm==='del')bm='add';sel=-1;wsel=null;marks();ui();say(hint());}else takeNew(k,null);});
 c.scrollLeft=sl;};
const ui=()=>{if(!ON)return;const s=$h('mhside'),h=$h('mhhand');s.replaceChildren();h.replaceChildren();
 B(s,{i:'un',a:'되돌리기',dis:!undo.length,f:()=>time(undo,redo,'undo')});B(s,{i:'re',a:'다시하기',dis:!redo.length,f:()=>time(redo,undo,'redo')});B(s,{i:'cam',a:'화면 돌리기 (R)',f:turnView});B(s,{t:'완료',c:'done',f:()=>close()});
 const P=hand?hand.P:H&&H.P[sel],d=P&&PARTS[P.k],busy=!!(hand||P||wsel);$h('mhbar').className='glass'+(busy?' off':'');if(!drag||!drag.card)bar();h.className=(P||wsel||blk?'glass':'')+(blk&&!busy?' up':'');
 if(grid)grid.visible=!!blk||!!(d&&(hand||sel>=0)&&!(d.lite&&free()));
 const two=()=>el('div','two',h);
 if(P){el('div','nm',h).textContent=d.n;
  if(!d.wall&&!d.hide){const q=el('div','rt',h);B(q,{i:'l',a:'왼쪽으로 돌리기',k:'Q',f:()=>turn(-1)});q.append(d.lite&&free()?'15° 회전':'90° 회전');B(q,{i:'r',a:'오른쪽으로 돌리기',k:'E',f:()=>turn(1)});}
  if(!hand&&!d.hide){const w=two(),num=(l,f,g,a,z,st=1)=>{const q=el('div','rt s',w);B(q,{i:'mi',a:l+' 줄이기',dis:g(P)-st<a-1e-6,f:()=>resize(l,f,g(P)-st)});q.append(l);B(q,{i:'pl',a:l+' 늘리기',dis:g(P)+st>z+1e-6,f:()=>resize(l,f,g(P)+st)});};
   if(d.lite)num('크기',(Q,v)=>{Q.sz=v;},p=>p.sz||1,.6,1.6,.1);
   else{if(!['door','doorW','win','winT','winG','wlamp','vine'].includes(P.k))num('폭',(Q,v)=>{Q.w=v;},p=>p.w||d.w,1,KW);if(['pad','peb','tile','steps'].includes(P.k)||d.ext&&!d.wall&&!d.lite)num('깊이',(Q,v)=>{Q.d=v;},p=>p.d||d.d,1,KW);if(P.k==='canopy')num('깊이',(Q,v)=>{Q.d2=v/2;},p=>(p.d2||2)*2,2,8);if(P.k==='vine')num('길이',(Q,v)=>{Q.y+=(Q.h||d.h)-v;Q.h=v;},p=>p.h||d.h,1,6);if(P.k==='louver')num('높이',(Q,v)=>{Q.h=v*.125;},p=>Math.round((p.h||.75)*8),1,12);}if(!w.children.length)w.remove();}
  if(d.lite){const g=el('div','sg',h);B(g,{t:'격자 맞춤',on:!free(),f:()=>{freeOn=shift;reFree();ui();}});B(g,{t:'자유 배치',k:'Shift',on:free(),f:()=>{freeOn=!shift;reFree();ui();}});}
  if(hand){const q=el('div','pl',h);B(q,{t:'취소',i:'x',k:'Esc',f:letGo});B(q,{t:'결정',i:'ok',k:'F',c:'go',f:()=>put()});}
  else{let q=el('div','pl',h);if(!d.hide){B(q,{t:'옮기기',i:'mv',f:()=>{lift(sel);ui();say(hint());}});B(q,{t:'복사',i:'cp',f:copy});}q=el('div','pl',h);B(q,{t:'넣기',i:'bag',k:'Del',f:stash});B(q,{t:'닫기',i:'x',k:'Esc',f:letGo});}}
 else if(wsel){const w=H.V[wsel];el('div','nm',h).textContent=WALLS[w].n+' 블록';const q=el('div','pl',h);B(q,{t:'들기',i:'mv',f:()=>{blk=w;bm='add';tab='block';wsel=null;marks();ui();say(hint());}});B(q,{t:'빼기',i:'bag',k:'Del',f:stash});B(el('div','pl',h),{t:'닫기',i:'x',k:'Esc',f:letGo});}
 else if(blk){const a=el('div','sg',h);[['add','쌓기'],['swap','바꾸기'],['del','빼기']].forEach(([k,l])=>B(a,{t:l,on:k===bm,f:()=>{bm=k;if(k!=='swap'&&!bn)bn=1;snd('item');ui();say(hint());}}));
  const w=two(),b=el('div','sg',w);[[1,'1칸'],[2,'4칸'],[3,'9칸'],...(bm==='swap'?[[0,'전부']]:[])].forEach(([k,l])=>B(b,{t:l,on:k===bn,f:()=>{bn=k;snd('item');ui();}}));B(el('div','pl',h),{t:'그만 쌓기',i:'x',k:'Esc',f:letGo});}
 need=true;};
const turnView=()=>{rotView(1);turnT=performance.now()+420;};

/* ---------- 들어가기 · 나오기 ---------- */
const open=id=>{const E=EN.get(id);if(ON||!E||!E.H||CZ)return;if(T3.on)t3Mode(0);if(CTL)ctlEnd(true);for(const [p] of PANELS)panelClose(p,true);if(typeof lazyFlush==='function'&&PEND.size)lazyFlush();setTool('move');setSel([]);selObj(null);ctxClose();camStop();css();
 before=gSnap();dirty=false;ON=E;H=E.H;root=E.g;E.pop=0;root.scale.setScalar(1);root.position.y=W.hT(E.b[1],E.b[2])+GY;undo=[];redo=[];hand=null;blk=null;sel=-1;wsel=null;hov=-1;tab='home';drag=null;PT.clear();
 if(!base){base=new THREE.Mesh(new THREE.PlaneGeometry(3,3).rotateX(-Math.PI/2),new THREE.MeshBasicMaterial({visible:false}));base.position.y=.004;const p=[];for(let i=0;i<=12;i++){const a=O+i*U;p.push(a,.008,O,a,.008,-O,O,.008,a,-O,.008,a);}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));grid=new THREE.LineSegments(g,new THREE.LineBasicMaterial({color:'#fff',transparent:true,opacity:.6}));grid.visible=false;for(const e of [base,grid,bg])e.userData.keep=1;}
 root.add(base,grid,bg);
 ui0=$h('mhui');if(!ui0){ui0=el('div','',document.body);ui0.id='mhui';for(const [i,c] of [['mhside','glass'],['mhsay','glass'],['mhhand',''],['mhbar','glass']]){const e=el('div',c,ui0);e.id=i;}$h('mhside').setAttribute('role','toolbar');$h('mhsay').setAttribute('role','status');const b=$h('mhbar');el('div','',b).id='mhtabs';el('div','',b).id='mhcards';}
 ui0.hidden=false;document.body.classList.add('mh');listen(true);vk0=[V.k,V.tx,V.tz];const k1=isPh()?5.2*Math.max(1,cv.clientHeight/cv.clientWidth*.86):5.4;rebuild();ui();goChip();say('누르면 고르고, 끌면 옮겨져요');SND.ui('open');
 const k0=V.k,x0=V.tx,z0=V.tz;tween(420,t=>{if(!ON)return;const e=easeOut(t);V.k=k1;center();const x1=V.tx,z1=V.tz;V.k=k0+(k1-k0)*e;V.tx=x0+(x1-x0)*e;V.tz=z0+(z1-z0)*e;setCam();},()=>{},'mhcam');};
const close=gone=>{if(!ON)return;if(!gone){popEnd();letGo();}const E=ON;setOL(null);if(foot0){root.remove(foot0);foot0=null;}drop(hand&&hand.g);hand=null;blk=null;listen(false);for(const e of [base,grid,bg])if(e.parent)e.parent.remove(e);document.body.classList.remove('mh');ui0.hidden=true;ON=null;E.lo=null;clearTimeout(keep.t);
 if(dirty&&!gone){before.lb='집 꾸미기';UN.push(before);if(UN.length>20)UN.shift();RE.length=0;syncTop();save();}before=null;SND.ui('close');if(vk0){V.k=Math.max(12,Math.min(vk0[0],24));setCam();vk0=null;}need=true;};
/* ---------- 누르기 · 끌기: 집·부품을 다루는 손짓만 가로채고 나머지(화면 밀기·확대)는 게임이 받는다 ---------- */
const PT=new Map(),tgt=e=>e.target===cv,eat=e=>{e.stopImmediatePropagation();if(e.cancelable)e.preventDefault();};
/* 손가락에 가리지 않게 조금 위를 겨눈다 */const fy=e=>e.clientY-(e.pointerType==='mouse'?0:46);
const down=e=>{PT.set(e.pointerId,1);const card=e.target.closest&&e.target.closest('#mhcards button[data-k]');
 if(PT.size>1){if(drag&&!drag.on){clearTimeout(drag.h);drag=null;}return;}
 if(card&&tab!=='home'&&PARTS[card.dataset.k]){drag={card:card.dataset.k,x:e.clientX,y:e.clientY,id:e.pointerId};cardDrag=false;return;}
 if(!tgt(e))return;popEnd();const mo=e.pointerType==='mouse';fine=mo;drag={x:e.clientX,y:e.clientY,id:e.pointerId,btn:e.button,mo};if(e.button)return;
 if(blk){const s=blockHit(e.clientX,e.clientY);if(s){drag.st=s;eat(e);}return;}
 if(hand){if(mo){eat(e);return;}/* 들고 있는 것을 눌러 끌면 옮겨지고, 다른 곳을 끌면 화면이 움직인다 */aim(e.clientX,e.clientY);if(LR.intersectsBox(boxOf(hand.g).expandByScalar(.1))){drag.move=true;eat(e);const p=onPlane(UP,topOf(hand.P));if(p&&!PARTS[hand.P.k].wall&&!(hand.src<0)){hand.dx=hand.P.x-(p.x-O)/U;hand.dz=hand.P.z-(p.z-O)/U;}}return;}
 const q=hitAt(e.clientX,e.clientY);drag.q=q;const i=q&&q.id>=0?q.id:-1;if(i<0||PARTS[H.P[i].k].hide)return;drag.i=i;if(sel===i||mo&&!isFloor(H.P[i])){drag.lift=true;eat(e);}else drag.h=setTimeout(()=>{if(!drag)return;drag.on=true;pan=null;camStop();lift(i,e.clientX,e.clientY);ui();},300);};
const move=e=>{if(!drag||e.pointerId!==drag.id){if(!drag&&tgt(e)&&e.pointerType==='mouse'&&!e.buttons){e.stopImmediatePropagation();fine=true;if(blk)aimBlock(e.clientX,e.clientY);else if(hand){hand.wait=false;shift=e.shiftKey;carry(e.clientX,e.clientY);if(!hand.g)show();}hover(hand||blk?-9:(hitAt(e.clientX,e.clientY)||{id:-9}).id);}return;}
 const dx=e.clientX-drag.x,dy=e.clientY-drag.y,far=Math.hypot(dx,dy)>(drag.mo?4:9);
 if(drag.card){if(!drag.on){if(!(dy<-12&&-dy>Math.abs(dx)*.8))return;drag.on=true;cardDrag=true;takeNew(drag.card,null);}carry(e.clientX,fy(e));return;}
 if(drag.st){eat(e);if(far||drag.on){if(!drag.on){drag.on=true;stroke(brush(drag.st.c,drag.st.ax));drag.last=key(...drag.st.c);}strokeTo(e.clientX,e.clientY);}return;}
 if(drag.move){eat(e);if(far||drag.on){drag.on=true;carry(e.clientX,e.clientY);}return;}
 if(drag.lift){eat(e);if(far||drag.on){if(!drag.on){drag.on=true;lift(drag.i,drag.x,drag.y);ui();}carry(e.clientX,e.clientY);}return;}
 if(hand&&drag.on){eat(e);carry(e.clientX,e.clientY);return;}
 if(far){clearTimeout(drag.h);drag.far=true;}};
const up=e=>{PT.delete(e.pointerId);if(!drag||e.pointerId!==drag.id)return;const d=drag;clearTimeout(d.h);const tap=e.type==='pointerup'&&!d.far&&!d.on&&Math.hypot(e.clientX-d.x,e.clientY-d.y)<10;
 if(d.card){drag=null;if(d.on){setTimeout(()=>{cardDrag=false;},0);if(e.type!=='pointerup'||e.clientY>innerHeight-60)letGo();else if(hand&&hand.ok)put();else{ui();if(hand)say(hand.why,1);}}return;}
 if(d.st){if(tap){const L=brush(d.st.c,d.st.ax);if(!stroke(L)&&bm==='add')say('여기엔 쌓을 수 없어요',1);}drag=null;bg.visible=false;ui();return;}
 drag=null;
 if(d.on&&(d.lift||d.h)&&hand){if(!hand.ok&&d.mo){const w=hand.why;letGo();say(w,1);}else if(hand.ok)put();else{ui();say(hand.why,1);}return;}
 if(!tap||!tgt(e))return;if(d.btn===2){if(hand||blk||sel>=0||wsel)letGo();return;}if(d.btn)return;
 if(hand){if(d.move)return;if(d.mo){if(!hand.wait)put(true);}else{hand.dx=hand.dz=0;hand.mid=true;carry(e.clientX,e.clientY);hand.mid=false;ui();}return;}
 const q=d.q;if(!q||q.id===-2){if(sel>=0||wsel)letGo();return;}if(q.id>=0){sel=q.id;wsel=null;}else{wsel=H.V[key(...q.hit)]?key(...q.hit):null;sel=-1;}snd('item');marks();ui();};
let fT=0;const kd=e=>{if(e.target.tagName==='INPUT')return;const c0=e.code||'',c=c0.startsWith('Key')?c0.slice(3).toLowerCase():({ArrowUp:'w',ArrowDown:'s',ArrowLeft:'a',ArrowRight:'d'})[e.key]||e.key.toLowerCase();if(c==='tab'||c==='enter'||c===' '||/^f\d+$/.test(c))return;e.stopImmediatePropagation();
 if(c==='shift'){if(!e.repeat){shift=true;reFree();ui();}return;}
 if(e.ctrlKey||e.metaKey){if(c==='z'){e.preventDefault();e.shiftKey?time(redo,undo,'redo'):time(undo,redo,'undo');}else if(c==='y'){e.preventDefault();time(redo,undo,'redo');}return;}
 if('wasd'.includes(c)){keysDn[c]=1;e.preventDefault();return;}if(e.repeat&&c!=='q'&&c!=='e')return;
 if(c==='q')turn(-1);else if(c==='e')turn(1);else if(c==='r')turnView();else if(c==='escape'){if(hand||blk||sel>=0||wsel)letGo();else close();}else if(c==='delete'||c==='backspace'){e.preventDefault();stash();}else if(c==='f'){if(hand)put(true);else fT=setTimeout(stash,450);}},
 ku=e=>{if(e.key==='Shift'){shift=false;reFree();ui();}for(const k in keysDn)delete keysDn[k];clearTimeout(fT);},bl=()=>{for(const k in keysDn)delete keysDn[k];if(shift){shift=false;reFree();ui();}};
const listen=on=>{const f=on?addEventListener:removeEventListener;f('pointerdown',down,true);f('pointermove',move,true);f('pointerup',up,true);f('pointercancel',up,true);f('keydown',kd,true);f('keyup',ku,true);f('blur',bl);};
return {get on(){return !!ON;},idx:MHB,snap:save_,put:put_,tag,sync,pickT,entAt,outl,proto:proto_,outline,open,close,_:{EN,get H(){return H;},get hand(){return hand;},get sel(){return sel;},get blk(){return blk;},get G(){return G;},toS:v=>{const p=root.localToWorld(new THREE.Vector3(...v)).project(cam),b=cv.getBoundingClientRect();return [(p.x+1)/2*b.width+b.left,(1-p.y)/2*b.height+b.top];}}};
})();
