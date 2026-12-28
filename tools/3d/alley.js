/* 골목 블록(2026-12-27, ALLEY.md): 계단·난간·불빛·생활 소품·꽃덤불.
   소품(GS.prop)으로 저장하고, 이웃에 따라 달라지는 모양은 번호 하나(v)로 넘겨 받는다 — 번호가 바뀐 칸만 다시 그린다.
   재질은 꼭짓점 색 하나(aM) + 등불 하나(lM). 새 그림(텍스처)은 없다. 좌표: 칸 가운데가 원점, y=0이 땅 윗면, 앞 = +z */
window.__ALLEY=(THREE,RBG,merge)=>{
const PI=Math.PI,LH=.6,V3=(x,y,z)=>new THREE.Vector3(x,y,z),hs=n=>{const s=Math.sin(n*127.1+3.7)*43758.5453;return s-Math.floor(s);};
const aM=()=>window.__ALYM||(window.__ALYM=(()=>{const m=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.84,envMapIntensity:.2}),S=window.__SEA||(window.__SEA={gt:{value:new THREE.Color(1,1,1)},snow:{value:0},aut:{value:0},blos:{value:1}});
 m.onBeforeCompile=sh=>{sh.uniforms.uSnow=S.snow;sh.fragmentShader='uniform float uSnow;\n'+sh.fragmentShader.replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\n diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.93,.96,1.),uSnow*smoothstep(.55,.85,inverseTransformDirection(normal,viewMatrix).y));');};m.customProgramCacheKey=()=>'aly';return m;})());
const lM=()=>window.__ALYL||(window.__ALYL=(()=>{const m=new THREE.MeshStandardMaterial({color:'#ffe6b8',emissive:'#e58a30',emissiveIntensity:.6,roughness:.4});(window.__FLM=window.__FLM||[]).push(m);return m;})());
/* 색: 이웃한 재질과 어울리게 채도를 낮춘다 */
const C={st:'#c9bda8',stD:'#b3a792',stL:'#d8ccb7',wd:'#b98b5e',wdD:'#94694a',wdL:'#d0a678',ir:'#4b5a58',cr:'#f1e7d2',tr:'#c9775a',soil:'#6d4f3a'};
class Bd{constructor(){this.a=[];this.l=[];this.x=[]/* 제 재질을 쓰는 부품 */;this.k=0;}
 p(g,c,M,o={}){g=g.index?g.toNonIndexed():g.clone();if(M)g.applyMatrix4(M);const n=g.attributes.position.count,a=new Float32Array(n*3),q=new THREE.Color(c),t=o.t===undefined?.07:o.t,f=1+(hs(++this.k)-.5)*t*2,P=g.attributes.position,old=o.keep&&g.attributes.color;
  let y0=1e9,y1=-1e9;for(let i=0;i<n;i++){const y=P.getY(i);if(y<y0)y0=y;if(y>y1)y1=y;}
  for(let i=0;i<n;i++){if(old){a[i*3]=old.getX(i);a[i*3+1]=old.getY(i);a[i*3+2]=old.getZ(i);continue;}const h=(P.getY(i)-y0)/Math.max(.001,y1-y0),s=f*(.88+.14*h);/* 밑동은 살짝 어둡게 */a[i*3]=q.r*s;a[i*3+1]=q.g*s;a[i*3+2]=q.b*s;}
  g.setAttribute('color',new THREE.BufferAttribute(a,3));for(const k of Object.keys(g.attributes))if(k!=='position'&&k!=='normal'&&k!=='color')g.deleteAttribute(k);this.a.push(g);return this;}
 box(x0,x1,y0,y1,z0,z1,c,r=.02,o={}){const w=x1-x0,h=y1-y0,d=z1-z0,g=new RBG(w,h,d,r<.012?1:2,Math.min(r,w/2-.001,h/2-.001,d/2-.001));const m=new THREE.Matrix4();if(o.rx||o.ry||o.rz)m.makeRotationFromEuler(new THREE.Euler(o.rx||0,o.ry||0,o.rz||0));m.setPosition((x0+x1)/2,(y0+y1)/2,(z0+z1)/2);return this.p(g,c,m,o);}
 cyl(r0,r1,y0,y1,x,z,c,n=12,o={}){const g=new THREE.CylinderGeometry(r1,r0,y1-y0,n);return this.p(g,c,new THREE.Matrix4().makeTranslation(x,(y0+y1)/2,z),o);}
 ball(r,x,y,z,c,sx=1,sy=1,sz=1,o={}){return this.p(new THREE.SphereGeometry(r,14,10),c,new THREE.Matrix4().makeScale(sx,sy,sz).setPosition(x,y,z),o);}
 rod(a,b,r,c,n=8,o={}){const A=V3(...a),B=V3(...b),d=B.clone().sub(A),L=d.length(),g=new THREE.CylinderGeometry(r,r,L,n),m=new THREE.Matrix4().compose(A.add(B).multiplyScalar(.5),new THREE.Quaternion().setFromUnitVectors(V3(0,1,0),d.normalize()),V3(1,1,1));return this.p(g,c,m,o);}
 tube(P,r,c,n=7,s=16,o={}){return this.p(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P.map(q=>V3(...q))),s,r,n,false),c,null,o);}
 lamp(g,x,y,z){g=g.index?g.toNonIndexed():g;for(const k of Object.keys(g.attributes))if(k!=='position'&&k!=='normal')g.deleteAttribute(k);g.translate(x,y,z);this.l.push(g);return this;}
 put(G0){const G=new THREE.Group();if(this.drop)G.position.y=this.drop;G0.add(G);const mk=(L,m,s)=>{if(!L.length)return;const e=new THREE.Mesh(merge(L),m);e.castShadow=s;e.receiveShadow=true;e.userData.nb=1;/* 바닥판을 달지 않는다 */G.add(e);};mk(this.a,aM(),true);mk(this.l,lM(),false);for(const [g,m] of this.x){const e=new THREE.Mesh(g,m);e.castShadow=!m.transparent;e.receiveShadow=true;e.userData.nb=1;if(m.transparent)e.renderOrder=2;G.add(e);}if(this.glow&&window.__NPL){const [x,y,z,w,h]=this.glow,g=new THREE.PlaneGeometry(w,h),e=new THREE.Mesh(g,window.__NPL());g.translate(x,y,z);e.userData.nb=1;e.renderOrder=3;G.add(e);}}
}
/* ---------- 초록: 나무와 같은 잎 송이 ---------- */
const K3=()=>window.__TREE3K||(window.__TREE3K=window.__TREE3(THREE));
const five=(()=>{let g;return ()=>{if(g)return g;/* 도톰한 다섯 꽃잎 */const L=[];for(let k=0;k<5;k++){const q=new THREE.SphereGeometry(1,8,6);q.scale(.52,.24,.44);q.translate(.55,.05,0);q.rotateY(k*PI*.4);L.push(q.toNonIndexed());}g=merge(L);return g;};})();
const FLW={coral:['#e8806c','#f2a08c'],cream:['#fbf1da','#f3d782'],violet:['#a98bd0','#c6aee2'],sky:['#f3f5fc','#b9d2f3'],pink:['#ef9db4','#f7c3cf']};
const bushAt=(b,key,L,o,fl,n,sy=1.05,seed=1)=>{b.p(K3().bush('AL'+key,L,Object.assign({seed:5,N:6,sy},o)),'#fff',null,{keep:1});if(!fl)return;const Cs=FLW[fl];let k=0,t=0;while(k<n&&t<n*6){t++;const l=L[Math.floor(hs(seed*31+t)*L.length)],th=.16+hs(seed*17+t*3)*1.02,a=hs(seed*7+t*5)*2*PI,dx=Math.sin(th)*Math.cos(a),dy=Math.cos(th),dz=Math.sin(th)*Math.sin(a),x=l[0]+dx*l[3]*1.0,y=(l[1]+dy*l[3]*1.0)*sy,z=l[2]+dz*l[3]*1.0;
  if(L.some(q=>q!==l&&Math.hypot(x-q[0],y/sy-q[1],z-q[2])<q[3]*.98))continue;const s=.052+hs(seed+t*9)*.016,m=new THREE.Matrix4().compose(V3(x,y,z),new THREE.Quaternion().setFromUnitVectors(V3(0,1,0),V3(dx,dy,dz).normalize()),V3(s,s,s));b.p(o&&o.five?o.five():five(),Cs[k%3?0:1],m,{t:.04});b.ball(s*.26,x+dx*s*.24,y+dy*s*.24,z+dz*s*.24,fl==='cream'?'#e3a94a':'#f7dd8e',1,1,1);k++;}};
/* ---------- 계단: 뒤(+z)가 높다. 디딤판 다섯, 한 단(.6)을 한 칸에. v: 1 왼쪽(-x) 옆벽, 2 오른쪽(+x) 옆벽, 4 아래에 계단이 더 있음, 8 위에 계단이 더 있음 ---------- */
const NS=5;
const stair=(b,v,wood)=>{const R=LH/NS,D=1/NS;for(let k=0;k<NS;k++){const y=-LH+(k+1)*R,z=-.5+k*D,x0=-.5+(v&1?.05:0),x1=.5-(v&2?.05:0);
   if(wood){b.box(x0,x1,y-.052,y,z-.022,z+D+.012,k%2?C.wd:C.wdL,.018);b.box(x0+.015,x1-.015,-LH-.03,y-.04,z+.012,z+D,C.wdD,.01);}
   else{/* 화강석: 통돌 둘로 나뉜 디딤판, 이음매는 단마다 엇갈린다 */const s=x0+(x1-x0)*(k%2?.38:.63);b.box(x0,s-.004,-LH-.03,y,z-.014,z+D+.01,C.st,.024);b.box(s+.004,x1,-LH-.03,y,z-.014,z+D+.01,C.stL,.024);}}
  for(const sd of [-1,1]){if(!(v&(sd<0?1:2)))continue;const x=sd*.445,w=.055;
   if(wood){for(const [z,on] of [[-.45,!(v&4)],[0,true],[.45,!(v&8)]]){if(!on)continue;const y=-LH+(z+.5)*LH+.03;b.cyl(.032,.028,y-.12,y+.30,x,z,C.wd,10);b.ball(.036,x,y+.31,z,C.wdL,1,.8,1);}b.rod([x,-LH+.03+.235,-.5],[x,.03+.235,.5],.021,C.wdL,9);b.rod([x,-LH+.03+.12,-.5],[x,.03+.12,.5],.015,C.wd,8);}
   else{for(let k=0;k<3;k++){const z0=-.5+k/3,y=-LH+(k+1)/3*LH+.075;b.box(x-w-(sd<0?.014:0),x+w+(sd>0?.014:0),-LH-.03,y,z0+.003,z0+1/3-.003,[C.stD,C.st,C.stD][k],.03);}
    for(const [z,y0,y,on] of [[-.44,-LH-.03,-LH+.33,!(v&4)],[.44,-.2,.27,!(v&8)]]){if(!on)continue;b.box(x-.07,x+.07,y0,y,z-.07,z+.07,C.st,.03);b.box(x-.086,x+.086,y-.012,y+.036,z-.086,z+.086,C.stL,.022);}}}};
/* ---------- 난간: v = 떨어지는 쪽 비트(1 +x, 2 +z, 4 -x, 8 -z). 0이면 앞(+z) 한 줄 ---------- */
const DR=[[1,0],[0,1],[-1,0],[0,-1]];
const sides=(v,f)=>{const m=v||2;for(let q=0;q<4;q++)if(m&(1<<q)){const M=new THREE.Matrix4().makeRotationY(PI/2-q*PI/2);/* 로컬 +z를 그 변으로 */f(M,!!(m&(1<<((q+3)&3))),!!(m&(1<<((q+1)&3))),q);}};
const sub=(b,M,f)=>{const n=new Bd();n.k=b.k;f(n);b.k=n.k;for(const g of n.a){g.applyMatrix4(M);b.a.push(g);}for(const g of n.l){g.applyMatrix4(M);b.l.push(g);}};
const E=.415;
const rail=(b,v,t)=>sides(v,(M,c0,c1)=>sub(b,M,n=>{/* c0: 로컬 +x 끝에서 꺾임, c1: -x 끝에서 꺾임 */const x1=c0?E:.5,x0=c1?-E:-.5;
  if(t==='iron'){for(const x of [-.25,.25]){n.cyl(.017,.015,0,.27,x,E,C.ir,8);n.ball(.023,x,.285,E,C.ir);}if(c0){n.cyl(.02,.018,0,.29,E,E,C.ir,8);n.ball(.028,E,.305,E,C.ir);}n.rod([x0,.235,E],[x1,.235,E],.013,C.ir,8);n.rod([x0,.05,E],[x1,.05,E],.010,C.ir,7);/* 물결 살: 반원을 이어 단순하게 */for(let k=0;k<4;k++){const c=-.375+k*.25;if(c-.1<x0||c+.1>x1)continue;n.tube([[c-.095,.05,E],[c-.085,.15,E],[c,.205,E],[c+.085,.15,E],[c+.095,.05,E]],.0085,C.ir,6,10);}}
  else if(t==='wood'){for(const x of [-.25,.25])n.cyl(.031,.027,-.02,.27,x,E,C.wd,10);if(c0)n.cyl(.033,.029,-.02,.29,E,E,C.wd,10);n.rod([x0,.215,E],[x1,.215,E],.022,C.wdL,9);n.rod([x0,.105,E],[x1,.105,E],.018,C.wd,9);}
  else if(t==='stone'){/* 낮은 담: 둥근 돌 두 줄 + 넓적한 갓돌 */let k=0;for(const [y0,y1,c] of [[-.02,.10,[-.5,-.17,.13,.5]],[.095,.20,[-.5,-.31,.02,.32,.5]]])for(let i=0;i+1<c.length;i++){const a=Math.max(x0,c[i]),e=Math.min(x1+(c0?.06:0),c[i+1]);if(e-a<.05)continue;n.box(a+.003,e-.003,y0,y1,E-.062,E+.062,[C.st,C.stD,C.stL][(k++)%3],.034);}n.box(x0,x1+(c0?.075:0),.195,.245,E-.078,E+.078,C.stL,.022);}
  else{/* 생울타리: 낮은 화단 턱 위 덤불이 벽 바깥으로 흘러내린다 */const L=[],w=x1-x0;for(let k=0;k<4;k++){const x=x0+w*(k+.5)/4;L.push([x,.10+(k%2)*.02,E-.03,.158,0]);}for(let k=0;k<4;k++){const x=x0+w*(k+.5)/4+(k%2?.02:-.02),d=[.10,.24,.05,.18][k];L.push([x,-.03,E+.115,.115,0]);if(v&&d>.08)L.push([x+.01,-.05-d,E+.115,.088,0]);if(v&&d>.2)L.push([x,-.17-d,E+.11,.062,0]);}bushAt(n,'hd'+(v?1:0)+(c0?1:0)+(c1?1:0),L,{seed:9,N:5,sy:1},null,0,1);}
 }));
/* ---------- 불빛 ---------- */
const lantern=(b,x,y,z,s=1)=>{/* 둥근 갓을 쓴 호롱 */b.cyl(.052*s,.052*s,y-.012*s,y+.004*s,x,z,C.ir,12);b.lamp(new THREE.CylinderGeometry(.040*s,.036*s,.085*s,12),x,y+.046*s,z);for(let k=0;k<4;k++){const a=k*PI/2+PI/4;b.cyl(.006*s,.006*s,y,y+.092*s,x+Math.cos(a)*.044*s,z+Math.sin(a)*.044*s,C.ir,5);}b.cyl(.066*s,.022*s,y+.088*s,y+.128*s,x,z,C.ir,12);b.ball(.013*s,x,y+.135*s,z,C.ir);};
/* 벽등: v=1이면 뒤(-z)가 벽이라 벽에 붙고, 0이면 낮은 기둥 등 */
const wlamp=(b,v)=>{if(v){const z=-.5+.05;b.box(-.045,.045,.36,.50,z-.02,z+.018,C.ir,.012);b.tube([[0,.45,z],[0,.50,z+.05],[0,.495,z+.12],[0,.46,z+.135]],.0105,C.ir,7,12);lantern(b,0,.325,z+.135,1.05);b.glow=[0,.33,z+.022,1.15,.80];/* 벽에 번지는 빛 */}else{b.cyl(.045,.036,-.01,.035,0,0,C.ir,12);b.cyl(.019,.016,0,.40,0,0,C.ir,9);lantern(b,0,.40,0,1.1);}};
const flamp=b=>{/* 바닥등: 돌 받침 위 납작한 등 */b.box(-.075,.075,-.02,.055,-.075,.075,C.st,.028);b.lamp(new THREE.CylinderGeometry(.043,.049,.06,12),0,.083,0);b.cyl(.066,.05,.11,.138,0,0,C.stD,12);b.ball(.05,0,.137,0,C.stD,1,.36,1);};
/* 줄전구·깃발 줄: v = dx+dz*8 — +x·+z 쪽 다음 기둥까지 칸 수(0이면 없음) */
const SPH=.86,line=(b,v,flag)=>{b.cyl(.036,.03,-.02,SPH+.03,0,0,C.wd,10);b.ball(.04,0,SPH+.045,0,C.wdL,1,.8,1);b.box(-.055,.055,-.02,.05,-.055,.055,C.stD,.025);
  for(const [n,ax] of [[v&7,0],[v>>3,1]]){if(!n)continue;const at=(t,dy=0)=>{const s=(.10+.035*n)*4*t*(1-t),q=t*n;return ax?[0,SPH-s+dy,q]:[q,SPH-s+dy,0];},P=[];for(let k=0;k<=8;k++)P.push(at(k/8));b.tube(P,.0075,flag?C.cr:C.ir,5,8*n+4);
   const m=flag?n*5:n*4;for(let k=0;k<m;k++){const t=(k+.5)/m;if(!flag){const [x,y,z]=at(t);b.cyl(.012,.012,y-.03,y,x,z,C.ir,6);b.lamp(new THREE.SphereGeometry(.026,10,8),x,y-.052,z);}
    else{/* 도톰한 세모 천 */const s=new THREE.Shape();s.moveTo(-.075,0);s.quadraticCurveTo(0,-.012,.075,0);s.quadraticCurveTo(.045,-.085,0,-.15);s.quadraticCurveTo(-.045,-.085,-.075,0);const g=new THREE.ExtrudeGeometry(s,{depth:.008,bevelEnabled:true,bevelThickness:.004,bevelSize:.004,bevelSegments:1,curveSegments:5}),M=new THREE.Matrix4().makeRotationY(ax?PI/2:0);M.setPosition(...at(t,.002));b.p(g,['#e9c46f','#f4ead6','#8fae8b','#e4a08a'][k%4],M,{t:.02});}}}};
/* ---------- 생활 소품 ---------- */
const barrelG=(b,x,y,z,s=1,lie=0)=>{const n=new Bd();n.k=b.k;const pts=[[0,0],[.085,0],[.098,.03],[.115,.12],[.115,.16],[.098,.25],[.085,.28],[.074,.28],[.074,.262],[0,.262]].map(([r,h])=>new THREE.Vector2(r*s,h*s));n.p(new THREE.LatheGeometry(pts,16),C.wd,null,{t:.02});for(const h of [.052,.218])n.p(new THREE.TorusGeometry(.1065*s,.0085*s,6,18).rotateX(PI/2),C.ir,new THREE.Matrix4().makeTranslation(0,h*s,0));for(let k=0;k<8;k++){const a=k*PI/4;n.rod([Math.cos(a)*.113*s,.06*s,Math.sin(a)*.113*s],[Math.cos(a)*.113*s,.21*s,Math.sin(a)*.113*s],.0042*s,C.wdD,4);}
  const M=new THREE.Matrix4();if(lie)M.makeRotationZ(PI/2);M.setPosition(x,y,z);for(const g of n.a){g.applyMatrix4(M);b.a.push(g);}b.k=n.k;};
const barrels=b=>{barrelG(b,-.13,-.01,-.08,1.12);barrelG(b,.15,-.01,-.02,.98);/* 뒤집은 상자 위 귤 바구니 */b.box(-.12,.10,-.01,.12,.13,.31,C.wdL,.016);basket(b,-.01,.12,.22,.8);};
const basket=(b,x,y,z,s=1,cs=['#e9954a','#efa85c'])=>{const pts=[[0,0],[.075,0],[.10,.075],[.108,.08],[.108,.092],[.092,.092],[.088,.07],[0,.07]].map(([r,h])=>new THREE.Vector2(r*s,h*s));b.p(new THREE.LatheGeometry(pts,14),'#c9a46c',new THREE.Matrix4().makeTranslation(x,y,z));for(const h of [.022,.05])b.p(new THREE.TorusGeometry((.081+h*.32)*s,.006*s,5,16).rotateX(PI/2),'#a8834f',new THREE.Matrix4().makeTranslation(x,y+h*s,z));
  for(const [a,r,h] of [[0,.05,.092],[1.26,.052,.09],[2.5,.05,.094],[3.77,.052,.09],[5.0,.05,.092],[.6,0,.128]])b.ball(.036*s,x+Math.cos(a)*r*s,y+h*s,z+Math.sin(a)*r*s,cs[(a*10|0)%2],1,.92,1);};
const cart=b=>{/* 짐수레: 두 바퀴, 손잡이는 앞으로 */b.box(-.17,.17,.15,.18,-.27,.20,C.wd,.012);for(const s of [-1,1]){b.box(s*.17-.014,s*.17+.014,.17,.27,-.28,.21,C.wdL,.012);b.rod([s*.14,.165,.18],[s*.13,.215,.47],.014,C.wdD,8);}for(const z of [-.27,.20])b.box(-.17,.17,.17,.25,z-.013,z+.013,C.wdL,.012);b.rod([-.13,.215,.46],[.13,.215,.46],.013,C.wdD,8);
  for(const s of [-1,1]){const M=new THREE.Matrix4().makeRotationY(PI/2).setPosition(s*.215,.13,-.05);b.p(new THREE.TorusGeometry(.115,.018,8,22),C.wdD,M);for(let k=0;k<4;k++){const a=k*PI/4;b.rod([s*.215,.13+Math.sin(a)*.112,-.05+Math.cos(a)*.112],[s*.215,.13-Math.sin(a)*.112,-.05-Math.cos(a)*.112],.0085,C.wd,6);}b.p(new THREE.SphereGeometry(.026,10,8),C.ir,new THREE.Matrix4().makeTranslation(s*.222,.13,-.05));}
  b.rod([-.22,.13,-.05],[.22,.13,-.05],.013,C.ir,8);b.box(-.02,.02,0,.16,.15,.18,C.wdD,.01);/* 자루 둘과 화분 */b.ball(.085,-.07,.235,-.14,'#d9c5a0',1,.86,.95);b.ball(.02,-.07,.315,-.14,'#c2a878',1,1.1,1);b.ball(.075,.08,.228,-.10,'#cfb78f',1,.85,1);b.ball(.018,.08,.297,-.10,'#b59a6b',1,1.1,1);basket(b,0,.18,.09,.8,['#d9695a','#e48a6a']);};
const trellis=(b)=>{/* 격자 울타리 + 덩굴 */const z=.40;for(const x of [-.47,.47])b.box(x-.028,x+.028,-.02,.60,z-.028,z+.028,C.wd,.014);b.box(-.5,.5,.55,.60,z-.032,z+.032,C.wdL,.014);b.box(-.47,.47,.05,.09,z-.02,z+.02,C.wd,.01);
  const Y0=.09,Y1=.55,H=Y1-Y0,cut=(x0,s)=>{/* 기울기 s인 살을 틀 안에서 자른다 */let a=[x0,Y0],e=[x0+s*H,Y1];const cl=(p,q,X)=>[X,p[1]+(q[1]-p[1])*(X-p[0])/(q[0]-p[0])];for(const X of [-.45,.45]){const o=p=>X<0?p[0]<X:p[0]>X;if(o(a)&&o(e))return null;if(o(a))a=cl(a,e,X);else if(o(e))e=cl(a,e,X);}return [a,e];};
  for(let k=-4;k<=6;k++)for(const s of [1,-1]){const q=cut(-.45+k*.15+(s<0?H:0),s);if(q)b.rod([q[0][0],q[0][1],z+s*.006],[q[1][0],q[1][1],z+s*.006],.0095,s>0?C.wdL:C.wd,5);}
  const L=[[-.33,.06,z-.02,.13,0],[-.38,.24,z,.095,0],[-.30,.38,z,.105,0],[-.36,.52,z,.09,0],[-.12,.57,z,.085,0],[.04,.56,z+.01,.06,0]];bushAt(b,'tr',L,{seed:4,N:5,sy:1},'pink',7,1,12);};
const sign=b=>{/* 매다는 나무 간판: 기둥·굽은 쇠팔, 구름 모양을 새겼다(글자 없음) */b.box(-.31,-.20,-.02,.05,-.055,.055,C.stD,.025);b.cyl(.03,.026,0,.80,-.255,0,C.wd,10);b.ball(.034,-.255,.815,0,C.wdL,1,.8,1);b.rod([-.255,.72,0],[.20,.72,0],.0125,C.ir,8);b.ball(.02,.205,.72,0,C.ir);b.tube([[-.24,.58,0],[-.17,.60,0],[-.10,.655,0],[-.08,.715,0]],.0095,C.ir,6,12);for(const x of [-.10,.13])b.rod([x,.715,0],[x,.66,0],.006,C.ir,5);
  b.box(-.165,.195,.44,.665,-.02,.02,C.wdL,.018);b.box(-.142,.172,.463,.642,-.0235,.0235,C.cr,.012,{t:0});for(const s of [-1,1])for(const [x,y,r] of [[-.035,.545,.036],[.015,.562,.048],[.068,.545,.034]])b.p(new THREE.CylinderGeometry(r,r,.006,16).rotateX(PI/2),'#8fb7c9',new THREE.Matrix4().makeTranslation(x,y,s*.0245),{t:0});for(const s of [-1,1])b.box(-.06,.095,.515,.545,s*.0245-.003,s*.0245+.003,'#8fb7c9',.002,{t:0});};
/* ---------- 꽃덤불 ---------- */
const fbush=(b,c)=>bushAt(b,'fb',[[0,.15,0,.25,0],[.20,.09,.09,.175,.2],[-.19,.08,-.06,.165,.2]],{N:7},c,22,1.02,{coral:3,cream:8,violet:15}[c]);
/* ---------- 놀이터·자판기 (2026-12-28): 주민 치수(키 .40·머리 폭 .25·앉은 엉덩이 높이 .125)에서 거꾸로 정한 크기 ---------- */
const CSM=(k,w,h,f)=>{const W=window.__ALCV||(window.__ALCV={});if(W[k])return W[k];const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;return W[k]=t;};
/* 낡은 페인트(절차적): 위는 볕에 바래고, 물때가 세로로 흐르고, 밑동은 흙먼지·긁힘, 모서리는 칠이 벗겨져 밝다. 무늬는 옅게 */
const wearT=(k,base)=>CSM('wear'+k,256,512,(g,w,h)=>{let n=k.length*91;const r=()=>hs(++n);g.fillStyle=base;g.fillRect(0,0,w,h);let q=g.createLinearGradient(0,0,0,h);q.addColorStop(0,'rgba(255,238,220,.20)');q.addColorStop(.35,'rgba(255,238,220,0)');q.addColorStop(.78,'rgba(96,66,48,0)');q.addColorStop(1,'rgba(96,66,48,.42)');g.fillStyle=q;g.fillRect(0,0,w,h);
 for(let i=0;i<26;i++){const x=r()*w,y=r()*h*.5,l=60+r()*230,b=3+r()*10,s=g.createLinearGradient(0,y,0,y+l),a=.05+r()*.07,c=r()<.5?'255,240,226':'70,40,34';s.addColorStop(0,`rgba(${c},0)`);s.addColorStop(.2,`rgba(${c},${a})`);s.addColorStop(1,`rgba(${c},0)`);g.fillStyle=s;g.fillRect(x,y,b,l);}
 for(let i=0;i<34;i++){const y=h*(.80+r()*.18),x=r()*w,l=8+r()*34;g.strokeStyle=`rgba(255,226,210,${.12+r()*.2})`;g.lineWidth=1+r()*1.6;g.beginPath();g.moveTo(x,y);g.lineTo(x+l,y+(r()-.5)*9);g.stroke();}
 for(let i=0;i<16;i++){const e=r()<.5?r()*7:w-r()*7,q_=r(),y=h*(1-q_*q_*.75),s=1.4+r()*3.2;g.fillStyle=r()<.75?'rgba(236,206,192,.42)':'rgba(126,74,50,.38)';g.beginPath();g.ellipse(e,y,s*.6,s*(1+r()*1.6),0,0,7);g.fill();}});
const stdM=(k,o)=>{const W=window.__ALMT||(window.__ALMT={});if(W[k])return W[k];const m=W[k]=new THREE.MeshStandardMaterial(o);if(o.emissive){/* 낮엔 거의 끄고 밤에 켠다 */m.userData.base=.05;m.userData.ng=.6;(window.__XORN=window.__XORN||[]).push(m);}return m;};
const vending=b=>{const cr='#f1e9db',dk='#3a4048',mt='#aab2b8',wear=stdM('vb',{map:wearT('red','#d84848'),roughness:.55}),lit=stdM('vl',{color:'#f7fbff',emissive:'#dff0ff',emissiveIntensity:.05,roughness:.5}),
  hd=(()=>{const t=CSM('vhead2',512,128,(g,w,h)=>{g.fillStyle='#f1eadb';g.fillRect(0,0,w,h);g.fillStyle='#d84848';g.fillRect(0,h-14,w,14);g.fillStyle='#4f9fd0';for(const [x,y,r] of [[46,66,24],[76,54,32],[108,66,24]]){g.beginPath();g.arc(x,y,r,0,7);g.fill();}g.fillRect(46,66,62,24);g.fillStyle='#2b3540';g.strokeStyle='#2b3540';g.lineWidth=3.5;g.lineJoin='round';g.font='900 80px "Noto Sans KR","Apple SD Gothic Neo",sans-serif';g.textBaseline='middle';g.textAlign='center';g.strokeText('구름음료',326,58);g.fillText('구름음료',326,58);});return stdM('vh',{map:t,emissive:'#ffffff',emissiveMap:t,emissiveIntensity:.05,roughness:.5});})(),
  gls=stdM('vg',{color:'#e8f6ff',transparent:true,opacity:.17,roughness:.08,depthWrite:false});
 const ex=(x0,x1,y0,y1,z0,z1,r,m)=>{const g=new RBG(x1-x0,y1-y0,z1-z0,2,r);g.translate((x0+x1)/2,(y0+y1)/2,(z0+z1)/2);b.x.push([g,m]);};
 for(const x of [-.105,.105])for(const z of [-.07,.055])b.cyl(.016,.014,-.01,.045,x,z,dk,10);
 ex(-.14,.14,.022,.475,-.10,.068,.016,wear);b.box(-.132,.132,.47,.482,-.09,.06,'#b83b3d',.005);/* 몸통·윗판 */
 /* 문짝: 창을 뺀 테두리 네 쪽 */b.box(-.134,.134,.405,.468,.066,.094,cr,.010);b.box(-.134,-.116,.165,.41,.066,.094,cr,.007);b.box(.056,.134,.165,.41,.066,.094,cr,.007);b.box(-.134,.134,.03,.172,.066,.094,cr,.010);
 {const g=new THREE.PlaneGeometry(.236,.052);g.translate(0,.436,.0948);b.x.push([g,hd]);}
 {const g=new THREE.BoxGeometry(.172,.24,.004);g.translate(-.03,.287,.069);b.x.push([g,lit]);}
 const CO=['#e2574c','#4f8fd0','#efb53c','#4fa877','#ee94ae','#8a76c8','#f1ede2','#e98645'];
 for(let r=0;r<3;r++){const y=.181+r*.077;b.box(-.115,.055,y-.008,y+.001,.068,.0915,'#d9dee0',.002);/* 값표 띠 */b.box(-.115,.055,y-.0095,y+.0055,.0905,.0945,'#fbfaf4',.0015,{t:0});
  for(let k=0;k<5;k++){const x=-.0975+k*.0338,c=CO[(r*3+k*2+(k>2?1:0))%8],z=.0805;
   if(r===2){/* 페트병 */b.cyl(.0112,.0112,y,y+.036,x,z,c,12,{t:.03});b.cyl(.0114,.0114,y+.010,y+.024,x,z,'#fbf8ee',12,{t:0});b.cyl(.0112,.0050,y+.036,y+.047,x,z,c,12);b.cyl(.0056,.0056,y+.047,y+.054,x,z,'#fbf8ee',8);}
   else{/* 캔 */b.cyl(.0128,.0128,y+.003,y+.044,x,z,c,14,{t:.03});b.cyl(.0110,.0128,y,y+.003,x,z,mt,14);b.cyl(.0128,.0106,y+.044,y+.049,x,z,mt,14);if(k%2)b.cyl(.0130,.0130,y+.014,y+.030,x,z,'#fbf8ee',14,{t:0});else b.ball(.0075,x,y+.024,z+.0098,'#fbf8ee',1,1,.5,{t:0});}
   b.box(x-.0085,x+.0085,y-.0060,y+.0020,.094,.0975,r===0?'#e2574c':'#4f8fd0',.002,{t:0});/* 단추: 파랑 차가움, 빨강 따뜻함 */}}
 {const g=new THREE.PlaneGeometry(.172,.236);g.translate(-.03,.289,.0935);b.x.push([g,gls]);}
 /* 오른쪽 계산대: 화면·지폐·동전·반환 */b.box(.066,.124,.352,.392,.092,.0965,dk,.004);b.box(.071,.119,.358,.386,.096,.0975,'#7fd0bb',.001,{t:0});
 b.box(.068,.122,.288,.336,.092,.099,mt,.004);b.box(.075,.115,.309,.315,.0985,.1002,'#23272c',.0008,{t:0});b.box(.077,.113,.296,.301,.0985,.1002,'#7fd0bb',.0008,{t:0});
 b.box(.068,.092,.232,.274,.092,.098,mt,.004);b.box(.0785,.0815,.243,.264,.0975,.0992,'#23272c',.0006,{t:0});b.p(new THREE.CylinderGeometry(.0105,.0105,.012,14).rotateX(PI/2),'#e2574c',new THREE.Matrix4().makeTranslation(.108,.252,.098));
 b.box(.070,.122,.176,.212,.092,.0975,mt,.005);b.box(.077,.115,.181,.206,.097,.0985,'#23272c',.0008,{t:0});
 /* 꺼내는 곳: 어두운 속 + 살짝 들린 뚜껑 */b.box(-.112,.052,.056,.142,.090,.0975,mt,.007);b.box(-.102,.042,.064,.134,.0965,.0985,'#23272c',.001,{t:0});b.box(-.100,.040,.084,.132,.098,.103,'#5b656e',.003,{rx:-.10});b.box(-.055,-.005,.088,.094,.103,.107,mt,.002);
 b.box(-.126,.126,.022,.046,.088,.0965,dk,.004);
 /* 옆 통풍구·뒤 전선함 */for(const s of [-1,1])for(let k=0;k<5;k++)b.box(s*.1405-.0025,s*.1405+.0025,.075+k*.017,.082+k*.017,-.065,.025,'#a93639',.0012,{t:0});b.box(-.07,.07,.06,.17,-.106,-.098,dk,.004);
 b.drop=-.014;};
/* 타는 것의 규격(동작을 넣을 때 그대로 쓴다). 좌표: 칸 가운데·땅 0. piv 도는 축, max 최대 기울기, seat [축에서 거리, 앉는 면 높이(축 기준)],
   grip 앉은 자리에서 본 손잡이 [바깥, 위, 앞], ground 발 딛는 높이. arm·seatG는 움직이는 부분만 그린다(축이 원점, 기울지 않은 모양) */
const RIDE={seesaw:{piv:[0,.152,0],max:.21,rest:-.21,seat:[.355,.022],grip:[.043,.047,.062],ground:.046},swing:{piv:[0,.655,0],max:.5,seats:[-.21,.21],seat:[0,-.516],grip:[.106,.046,.004],ground:.046},slide:{path:[[-.10,.269],[-.055,.255],[.10,.165],[.27,.092],[.37,.074],[.455,.072]],top:.265,ground:.046}};
/* 그네 좌석 하나(축이 원점, 아래로 매달림): 가운데가 처진 고무 좌판. 줄은 좌판에서 좁게 나와 손 높이를 지나 머리·모자 챙 밖(.16)으로 벌어진다 */
const swingSeat=(b,c)=>{const mt='#9aa5ad',Y0=RIDE.swing.piv[1],N=8,w=.088,sag=u=>.125+.016*u*u-Y0;for(let k=0;k<N;k++){const u0=-1+k*2/N,u1=u0+2/N,ya=sag(u0),yb=sag(u1),x0=u0*w,x1=u1*w,L=Math.hypot(x1-x0,yb-ya)+.006;b.box((x0+x1)/2-L/2,(x0+x1)/2+L/2,(ya+yb)/2,(ya+yb)/2+.016,-.048,.048,c,.007,{rz:Math.atan2(yb-ya,x1-x0),t:0});}
 for(const s of [-1,1]){const X=s*.160,Y=.275-Y0;b.box(s*.090-.007,s*.090+.007,.139-Y0,.153-Y0,-.030,.030,mt,.004,{t:0});b.rod([s*.090,.150-Y0,0],[X,Y,0],.0062,mt,8);{const a=[s*.0965,.163-Y0,0],e=[s*.128,.220-Y0,0];b.rod(a,e,.0105,c,10,{t:0});}/* 손잡이 싸개 = 손 닿는 자리 */b.ball(.0095,X,Y,0,mt);b.rod([X,Y,0],[X,0,0],.0055,mt,6);b.cyl(.013,.013,-.017,.005,X,0,mt,8);}};
const swingBase=b=>{const fr='#4a86d0',mt='#9aa5ad';/* 머리(.25)가 줄에 걸리지 않게 두 자리 사이 .42 */
 b.box(-.47,.47,-.03,.046,-.25,.25,'#dcc096',.018,{t:.02});/* 잔디 굴곡(±.03)에 묻히지 않는 두께 */b.box(-.40,.40,.040,.049,-.13,.13,'#cfae7f',.006,{t:0});
 for(const s of [-1,1]){for(const z of [-1,1]){b.rod([s*.445,-.01,z*.185],[s*.425,.665,0],.0165,fr,10);b.cyl(.026,.022,.04,.066,s*.442,z*.172,'#f2ede0',10);}b.rod([s*.4385,.21,-.128],[s*.4385,.21,.128],.011,fr,8);b.ball(.026,s*.43,.67,0,'#f0b93e');}
 b.rod([-.43,.67,0],[.43,.67,0],.0185,fr,12);
};
const swing=b=>{swingBase(b);const R_=RIDE.swing;R_.seats.forEach((x,k)=>sub(b,new THREE.Matrix4().makeTranslation(x,R_.piv[1],0),n=>swingSeat(n,['#f0b93e','#e2574c'][k])));};
/* U자 미끄럼판: 단면을 곡선 따라 밀어 만든다 */
const chute=(P,w,h,th)=>{const cv=new THREE.CatmullRomCurve3(P.map(q=>V3(...q))),S=[],n=8;const arc=(R,y0)=>{const L=[];for(let k=0;k<=n;k++){const a=PI*k/n,c=Math.cos(a),s=Math.sin(a),e=.42;L.push([-Math.sign(c)*Math.pow(Math.abs(c),e)*(w/2+R),h-Math.pow(s,e)*(h+R)+y0]);}return L;};const I=arc(0,0),O=arc(th,0).reverse();S.push(...I,...O);const M=S.length,N=22,pos=[],ix=[];
 for(let i=0;i<=N;i++){const p=cv.getPoint(i/N),t=cv.getTangent(i/N),nx=-t.y,ny=t.x;for(const [a,y] of S)pos.push(p.x+nx*y,p.y+ny*y,p.z+a);}
 for(let i=0;i<N;i++)for(let k=0;k<M;k++){const a=i*M+k,c=i*M+(k+1)%M,d=a+M,e=c+M;ix.push(a,c,d,c,e,d);}for(const i of [0,N])for(let k=0;k<n;k++){const a=i*M+k,c=a+1,d=i*M+M-1-k,e=d-1;i?ix.push(a,c,d,c,e,d):ix.push(a,d,c,c,d,e);}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setIndex(ix);g.computeVertexNormals();return g;};
const slide=b=>{const bl='#4a86d0',ye='#f0b93e',rd='#e2574c',cr='#f2ede0',D=.265;/* 서는 판 .29×.30, 지붕 밑 높이 .46(모자 쓴 주민), 미끄럼판 안쪽 폭 .20 */
 b.box(-.49,.49,-.03,.046,-.22,.22,'#dcc096',.018,{t:.02});
 for(const x of [-.365,-.105])for(const z of [-.145,.145]){b.cyl(.0165,.0165,-.01,D+.475,x,z,bl,10);b.cyl(.026,.022,.04,.066,x,z,cr,10);}
 b.box(-.385,-.085,D-.026,D,-.165,.165,ye,.010);
 for(const s of [-1,1]){b.box(-.352,-.118,D+.022,D+.135,s*.145-.008,s*.145+.008,cr,.007);b.rod([-.365,D+.158,s*.145],[-.105,D+.158,s*.145],.011,rd,8);/* 난간판의 구름 */for(const [x,y,r] of [[-.265,.068,.019],[-.236,.080,.026],[-.205,.068,.019]])b.p(new THREE.CylinderGeometry(r,r,.005,16).rotateX(PI/2),'#8fc2de',new THREE.Matrix4().makeTranslation(x,D+y,s*.1535),{t:0});b.box(-.265,-.205,D+.049,D+.066,s*.1535-.0025,s*.1535+.0025,'#8fc2de',.001,{t:0});}
 /* 지붕: 네모 모임지붕, 처마 둥글게 */{const g=new THREE.CylinderGeometry(.022,.262,.135,4,1).rotateY(PI/4);b.p(g,rd,new THREE.Matrix4().makeTranslation(-.235,D+.545,0));b.box(-.42,-.05,D+.462,D+.484,-.185,.185,'#c94940',.010);b.ball(.024,-.235,D+.622,0,ye);}
 /* 사다리: 폭 .19, 네 단 */for(const s of [-1,1]){b.tube([[-.468,-.005,s*.098],[-.420,D*.62,s*.098],[-.395,D+.03,s*.098],[-.385,D+.13,s*.112],[-.367,D+.158,s*.142]],.0115,bl,8,18);}for(let k=0;k<4;k++){const t=(k+.75)/4.4;b.box(-.468+t*.078-.022,-.468+t*.078+.022,t*D-.006,t*D+.008,-.098,.098,ye,.006);}
 b.p(chute([[-.10,D+.004,0],[-.055,D-.010,0],[.10,.165,0],[.27,.092,0],[.37,.074,0],[.455,.072,0]],.20,.050,.012),rd,null,{t:0});
 for(const s of [-1,1])b.rod([.20,-.01,s*.07],[.20,.10,s*.07],.0125,bl,8);for(const s of [-1,1])b.cyl(.0125,.0125,-.01,.066,.40,s*.07,bl,8);};
/* 시소: 주민은 다리(.09)·팔(.08)이 짧다 → 다리 사이는 폭 .034의 가는 들보, 엉덩이 밑만 넓은 안장, 손잡이는 앉은 자리 바로 앞 .06 */
const sawBase=b=>{const bl='#4a86d0',cr='#f2ede0',dk='#5f6a74',Y=RIDE.seesaw.piv[1];
 b.box(-.485,.485,-.03,.046,-.185,.185,'#dcc096',.018,{t:.02});for(const s of [-1,1]){b.cyl(.078,.074,.03,.051,s*.375,0,dk,22,{t:0});b.cyl(.050,.050,.05,.0525,s*.375,0,'#74808a',20,{t:0});}/* 엉덩방아 고무판 */
 b.box(-.105,.105,.03,.060,-.082,.082,cr,.010);
 /* 옆판: 위가 둥근 사다리꼴 두 장, 겉에 구름 */const S=new THREE.Shape();S.moveTo(-.078,.055);S.lineTo(.078,.055);S.lineTo(.036,Y+.006);S.absarc(0,Y,.036,.16,PI-.16,false);S.lineTo(-.078,.055);
 for(const s of [-1,1]){const g=new THREE.ExtrudeGeometry(S,{depth:.012,bevelEnabled:true,bevelThickness:.004,bevelSize:.004,bevelSegments:2,curveSegments:14});b.p(g,bl,new THREE.Matrix4().makeTranslation(0,0,s*.046-.006),{t:0});
  b.p(new THREE.CylinderGeometry(.018,.018,.010,18).rotateX(PI/2),'#f0b93e',new THREE.Matrix4().makeTranslation(0,Y,s*.059),{t:0});b.p(new THREE.CylinderGeometry(.007,.007,.008,6).rotateX(PI/2),dk,new THREE.Matrix4().makeTranslation(0,Y,s*.066),{t:0});
  for(const [x,y,r] of [[-.022,.086,.012],[0,.093,.017],[.023,.086,.012]])b.p(new THREE.CylinderGeometry(r,r,.004,14).rotateX(PI/2),cr,new THREE.Matrix4().makeTranslation(x,y,s*.0575),{t:0});b.box(-.022,.023,.074,.085,s*.0575-.002,s*.0575+.002,cr,.001,{t:0});}
 b.rod([0,Y,-.05],[0,Y,.05],.011,dk,10);};
const sawArm=b=>{const ye='#f0b93e',cr='#f2ede0';b.box(-.335,.335,-.016,.008,-.017,.017,ye,.008,{t:0});b.box(-.075,.075,-.021,.013,-.024,.024,'#dfa52c',.008,{t:0});
 for(const [s,c,cd] of [[-1,'#e2574c','#c4453c'],[1,'#4fa877','#3f8f63']]){const X=s*RIDE.seesaw.seat[0];
  /* 안장: 엉덩이 밑은 넓고 앞은 다리 사이로 좁아진다, 뒤엔 낮은 등받이 */const S=new THREE.Shape();S.moveTo(.052,.013);S.quadraticCurveTo(.020,.020,.004,.040);S.quadraticCurveTo(-.012,.056,-.040,.056);S.quadraticCurveTo(-.066,.056,-.066,.030);S.lineTo(-.066,-.030);S.quadraticCurveTo(-.066,-.056,-.040,-.056);S.quadraticCurveTo(-.012,-.056,.004,-.040);S.quadraticCurveTo(.020,-.020,.052,-.013);S.quadraticCurveTo(.060,0,.052,.013);
  const g=new THREE.ExtrudeGeometry(S,{depth:.010,bevelEnabled:true,bevelThickness:.005,bevelSize:.005,bevelSegments:3,curveSegments:8});g.rotateX(-PI/2);g.translate(0,.007,0);if(s>0)g.rotateY(PI);b.p(g,c,new THREE.Matrix4().makeTranslation(X,0,0),{t:0});
  b.box(X-s*.030-.030,X-s*.030+.030,-.014,.008,-.024,.024,cd,.006,{t:0});
  b.p(new RBG(.014,.046,.104,3,.007),c,new THREE.Matrix4().makeRotationZ(s*-.22).setPosition(X+s*.068,.036,0),{t:0});
  /* 손잡이: 들보에서 솟은 기둥 + 양쪽으로 벌어진 고리 손잡이 */const G=RIDE.seesaw.grip,hx=X-s*G[2],hy=RIDE.seesaw.seat[1]+G[1];b.cyl(.0135,.0115,.004,.020,hx,0,cd,12,{t:0});b.cyl(.0085,.0080,.012,hy-.004,hx,0,cr,10,{t:0});b.rod([hx,hy,-.030],[hx,hy,.030],.0085,cr,10,{t:0});for(const z of [-1,1]){b.rod([hx,hy,z*.024],[hx,hy,z*.056],.0105,c,12,{t:0});b.ball(.0125,hx,hy,z*.057,cd,1,1,1,{t:0});}}};
const seesaw=b=>{sawBase(b);const R_=RIDE.seesaw;sub(b,new THREE.Matrix4().makeRotationZ(-R_.rest).setPosition(...R_.piv),sawArm);};
/* 파라솔 자리(2026-12-29): 앉은 주민의 모자(.50)보다 처마(.555)가 높고, 두 의자는 머리 폭보다 멀리(±.295), 탁자는 무릎 앞 */
const parasol=b=>{const gr='#3f9c86',wh='#f6f1e4',wd=C.wdL,H=.555,RR=.43;b.cyl(.075,.068,-.02,.035,0,0,C.stD,18);b.cyl(.0135,.0125,.02,H+.17,0,0,wh,10,{t:0});
 for(let k=0;k<8;k++){const c=k%2?wh:gr,g=new THREE.SphereGeometry(RR,5,6,k*PI/4,PI/4,0,PI/2);g.scale(1,.40,1);b.p(g,c,new THREE.Matrix4().makeTranslation(0,H,0),{t:0});
  const q=g.clone(),ix=q.index.array;for(let i=0;i<ix.length;i+=3){const t=ix[i];ix[i]=ix[i+2];ix[i+2]=t;}const nn=q.attributes.normal;for(let i=0;i<nn.count;i++)nn.setXYZ(i,-nn.getX(i),-nn.getY(i),-nn.getZ(i));q.scale(.975,.95,.975);b.p(q,k%2?'#e6dfcd':'#358673',new THREE.Matrix4().makeTranslation(0,H,0),{t:0});
  /* 물결 처마 */const a=(k+.5)*PI/4,R1=RR*.965;b.p(new THREE.SphereGeometry(1,10,6,0,PI*2,PI/2,PI/2),c,new THREE.Matrix4().makeRotationY(a-PI/2).multiply(new THREE.Matrix4().makeScale(RR*.375,.042,.012)).setPosition(-Math.cos(a)*R1*.965,H+.004,Math.sin(a)*R1*.965),{t:0});}
 b.ball(.021,0,H+.183,0,'#f0b93e');for(let k=0;k<4;k++){const a=k*PI/2+PI/8;b.rod([0,H+.03,0],[Math.cos(a)*RR*.6,H+.125,Math.sin(a)*RR*.6],.0045,wh,5,{t:0});}
 b.cyl(.118,.122,.158,.176,0,0,wd,24);b.cyl(.028,.020,.035,.160,0,0,C.wd,10);/* 유리잔 둘과 접시 */b.cyl(.013,.016,.176,.206,-.055,.035,'#f2b45a',10,{t:0});b.cyl(.013,.016,.176,.206,.055,-.035,'#e98a7a',10,{t:0});b.cyl(.026,.030,.176,.181,.02,.055,wh,14,{t:0});
 for(const s of [-1,1]){const X=s*.295;b.box(X-.070,X+.070,.108,.126,-.075,.075,wd,.008);for(const z of [-.058,.058]){b.rod([X-s*.052,.112,z],[X-s*.060,-.01,z],.0095,C.wd,7);b.rod([X+s*.055,-.01,z],[X+s*.082,.262,z],.0095,C.wd,7);}for(const y of [.178,.212,.246])b.box(X+s*(.055+(y-.01)*.099)-.007,X+s*(.055+(y-.01)*.099)+.007,y-.012,y+.012,-.066,.066,wd,.005);b.box(X-.060,X+.056,.124,.140,-.064,.064,s<0?gr:wh,.008,{t:0});}};
const F={vending,swing,slide,seesaw,parasol,stairS:(b,v)=>stair(b,v,0),stairW:(b,v)=>stair(b,v,1),railI:(b,v)=>rail(b,v,'iron'),railW:(b,v)=>rail(b,v,'wood'),railS:(b,v)=>rail(b,v,'stone'),railH:(b,v)=>rail(b,v,'hedge'),wallLamp:wlamp,floorLamp:flamp,bulbs:(b,v)=>line(b,v,0),flags:(b,v)=>line(b,v,1),barrels,cart,fruit:b=>{b.box(-.20,.03,-.01,.13,-.12,.10,C.wdL,.016);b.box(-.03,.21,-.01,.10,.02,.24,C.wd,.016);basket(b,-.085,.125,-.01,.95);basket(b,.09,.095,.13,.95,['#d9695a','#e27d62']);basket(b,.13,-.01,-.14,.9,['#e8c95e','#f0d878']);},trellis,sign,bushC:b=>fbush(b,'coral'),bushY:b=>fbush(b,'cream'),bushV:b=>fbush(b,'violet')};
/* 이름 = 메뉴 순서. au: 'e' 떨어지는 변, 's' 계단, 'w' 벽, 'l' 줄. lt: 땅에 번지는 빛의 크기(가로등=1) */
const N=[['돌계단','stairS'],['나무계단','stairW'],['쇠난간','railI'],['나무난간','railW'],['낮은 돌담','railS'],['생울타리','railH'],['벽등','wallLamp'],['바닥등','floorLamp'],['줄전구','bulbs'],['깃발 줄','flags'],['나무통','barrels'],['짐수레','cart'],['과일 바구니','fruit'],['격자 울타리','trellis'],['나무 간판','sign'],['꽃덤불 산호','bushC'],['꽃덤불 크림','bushY'],['꽃덤불 보라','bushV']];
const AU={stairS:'s',stairW:'s',railI:'e',railW:'e',railS:'e',railH:'e',wallLamp:'w',bulbs:'l',flags:'l'},LT={wallLamp:.62,floorLamp:.42,bulbs:.8},LC={wallLamp:[.85,.62,.38],floorLamp:[.85,.62,.40],bulbs:[.34,.23,.12]}/* 빛 색(호박빛) */,R={vending:.2,swing:.45,slide:.45,seesaw:.45,parasol:.42,stairS:.001,stairW:.001,railI:.001,railW:.001,railS:.001,railH:.001,wallLamp:.06,floorLamp:.1,bulbs:.07,flags:.07,barrels:.28,cart:.3,fruit:.24,trellis:.001,sign:.12,bushC:.3,bushY:.3,bushV:.3};
for(const X of [window.__SKYB,window.__PIER]){const SK=X?X(THREE,{Bd,C,V3,hs,PI,LH,NS,sides,sub,E,bushAt,five,K3}):null;if(SK){Object.assign(F,SK.F);N.push(...SK.N);Object.assign(AU,SK.AU);Object.assign(LT,SK.LT);Object.assign(LC,SK.LC);Object.assign(R,SK.R);}}
return {N,AU,LT,LC,R,RIDE,/* 움직이는 부분만·고정된 부분만 따로 그리기 */part:(f,G,...q)=>{const b=new Bd();({sawBase,sawArm,swingBase,swingSeat})[f](b,...q);b.put(G);},has:f=>!!F[f],NS,draw:(f,G,v)=>{const b=new Bd();F[f](b,v===undefined?(AU[f]==='s'?3:AU[f]==='l'?1:AU[f]==='c'?5:0):v);b.put(G);}};};
