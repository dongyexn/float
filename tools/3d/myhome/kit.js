/* 내 집 전용 블록 세트(2026-12-22, float-home/HOME-KIT.md) — 1/4칸(U) 격자. mkplay.py가 play_game.js 앞에 붙인다.
   집 자료 H = {base:기단 높이(1/8칸), cop:갓돌 색, V:{'x,y,z':벽재}, P:[부품…]} → build()가 재질별로 합친 메시 묶음을 돌려준다. */
const HKIT=(()=>{
const U=.25,KW=12,HMAX=8,O=-1.5;let OX=O,OZ=O;/* 필지 왼쪽·뒤쪽 모서리. 시설(fac.js)은 H.gw·gd(1/4칸 수)로 크기가 다르다 */const fit=H=>{OX=-(H.gw||KW)*U/2;OZ=-(H.gd||KW)*U/2;};
const key=(x,y,z)=>x+','+y+','+z;
const rng=s=>()=>{s=(s*16807)%2147483647;return s/2147483647;};

/* ---------- 재질 ---------- */
const cv=(n,f)=>{const c=document.createElement('canvas');c.width=c.height=n;f(c.getContext('2d'),n,rng(7));return c;};
const T=(c,srgb=true)=>{const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=8;if(srgb)t.colorSpace=THREE.SRGBColorSpace;return t;};
const wrapE=(g,n,x,y,rx,ry,a)=>{for(const dx of [-n,0,n])for(const dy of [-n,0,n]){g.beginPath();g.ellipse(x+dx,y+dy,rx,ry,a,0,7);g.fill();}};
const speck=(g,n,R,k,cs,r0,r1)=>{for(let i=0;i<k;i++){g.fillStyle=cs[(R()*cs.length)|0];const r=r0+R()*(r1-r0);wrapE(g,n,R()*n,R()*n,r,r*(.5+R()*.5),R()*3);}};
const grain=cv(256,(g,n,R)=>{g.fillStyle='#f4f4f4';g.fillRect(0,0,n,n);speck(g,n,R,170,['rgba(255,255,255,.3)','rgba(120,125,140,.03)'],8,26);for(let i=0;i<150;i++){g.fillStyle=R()<.5?'rgba(255,255,255,.35)':'rgba(90,95,110,.10)';g.fillRect(R()*n,R()*n,14+R()*50,1);}});
const stucco=cv(256,(g,n,R)=>{g.fillStyle='#f3f3f3';g.fillRect(0,0,n,n);speck(g,n,R,420,['rgba(255,255,255,.5)','rgba(110,100,80,.10)'],3,9);});
const stuccoB=cv(256,(g,n,R)=>{g.fillStyle='#777';g.fillRect(0,0,n,n);speck(g,n,R,520,['#8d8d8d','#666','#9a9a9a','#5c5c5c'],3,8);});
const trowel=cv(256,(g,n,R)=>{g.fillStyle='#f6f6f6';g.fillRect(0,0,n,n);g.lineCap='round';for(let i=0;i<46;i++){g.strokeStyle=R()<.6?'rgba(255,255,255,.8)':'rgba(120,125,110,.13)';g.lineWidth=1+R()*2.5;const x=R()*n,y=R()*n,r=20+R()*40,a=R()*6;for(const dx of [-n,0,n])for(const dy of [-n,0,n]){g.beginPath();g.arc(x+dx,y+dy,r,a,a+.9+R()*.1);g.stroke();}}});
const conc=cv(256,(g,n,R)=>{g.fillStyle='#ededed';g.fillRect(0,0,n,n);speck(g,n,R,90,['rgba(255,255,255,.22)','rgba(90,100,115,.035)'],16,44);speck(g,n,R,34,['rgba(60,68,80,.4)','rgba(70,78,90,.3)'],1,2.6);});
const stoneC=(cs,gap,rows,B)=>cv(512,(g,n,R)=>{g.fillStyle=B?'#333':gap;g.fillRect(0,0,n,n);const h=n/rows;for(let r=0;r<rows;r++){let x=-R()*40;const x0=x;while(x<n+x0){let w=46+R()*74;if(n+x0-x-w<46)w=n+x0-x;const c=cs[(R()*cs.length)|0],sp=R()*4;for(const dx of [0,n]){g.fillStyle=B?'#aaa':c;g.beginPath();g.roundRect(x+dx+3,r*h+2+sp*.4,w-6,h-5-sp*.4,9);g.fill();if(!B){g.fillStyle='rgba(255,255,255,.22)';g.beginPath();g.roundRect(x+dx+7,r*h+5,w-16,h*.22,5);g.fill();g.fillStyle='rgba(80,50,20,.10)';g.beginPath();g.roundRect(x+dx+6,r*h+h*.7,w-12,h*.2,5);g.fill();}}x+=w;}}});
const pebble=B=>cv(512,(g,n)=>{const R=rng(31);g.fillStyle=B?'#333':'#a9a294';g.fillRect(0,0,n,n);const P=[];for(let k=0;k<5000&&P.length<150;k++){const x=R()*n,y=R()*n,r=13+R()*17;if(P.every(q=>{let dx=Math.abs(q[0]-x),dy=Math.abs(q[1]-y);dx=Math.min(dx,n-dx);dy=Math.min(dy,n-dy);return Math.hypot(dx,dy)>(q[2]+r)*.93;}))P.push([x,y,r,R()*3,(R()*5)|0,.72+R()*.25]);}
 for(const [x,y,r,a,c,e] of P){g.fillStyle=B?'#888':['#d8d2c4','#c5c3bd','#cfc6b2','#b9bcc0','#e2ddd0'][c];wrapE(g,n,x,y,r,r*e,a);g.fillStyle=B?'#ccc':'rgba(255,255,255,.35)';wrapE(g,n,x-r*.15,y-r*.2,r*.62,r*e*.5,a);}});
const wood=cv(256,(g,n,R)=>{g.fillStyle='#f0e6d8';g.fillRect(0,0,n,n);for(let i=0;i<70;i++){g.fillStyle=R()<.5?'rgba(120,70,30,.13)':'rgba(255,240,215,.35)';g.fillRect(R()*n,0,1+R()*3,n);}});
const glassC=cv(256,(g,n)=>{const q=g.createLinearGradient(0,0,0,n);q.addColorStop(0,'#c9e8fb');q.addColorStop(.55,'#8fc3ee');q.addColorStop(1,'#5f97d6');g.fillStyle=q;g.fillRect(0,0,n,n);g.fillStyle='rgba(255,255,255,.42)';g.beginPath();g.moveTo(40,n);g.lineTo(150,0);g.lineTo(205,0);g.lineTo(95,n);g.fill();g.fillStyle='rgba(255,255,255,.22)';g.beginPath();g.moveTo(118,n);g.lineTo(228,0);g.lineTo(244,0);g.lineTo(134,n);g.fill();});
const tx={};const tex=(n,c,s=true)=>tx[n]||(tx[n]=T(c,s));
const S=(o)=>new THREE.MeshStandardMaterial(Object.assign({roughness:.75,envMapIntensity:.15},o));
/* 벽재 — pf: 단면(블록 한 단 안의 [높이, 튀어나온 정도]) */
const ribs=(k,d)=>{const L=[];for(let i=0;i<k;i++){const a=U*i/k,b=U*(i+1)/k,h=b-a;L.push([[a,0],[a+h*.1,d*.7],[a+h*.3,d],[a+h*.72,d],[a+h*.9,d*.7],[b,0]]);}return L;};
const flat=[[[0,0],[U,0]]];
const WALLS={
 sideG:{n:'밝은 사이딩',c:'#cfccca',pf:ribs(4,.010),t:['grain',grain]},
 sideD:{n:'짙은 사이딩',c:'#6d727b',pf:ribs(4,.010),t:['grain',grain]},
 sideW:{n:'흰 사이딩',c:'#f1f0ee',pf:ribs(4,.010),t:['grain',grain]},
 plast:{n:'노란 회벽',c:'#f2df8f',pf:flat,t:['stucco',stucco],b:['stuccoB',stuccoB,1.6]},
 cream:{n:'크림 미장',c:'#f6f0e1',pf:flat,t:['trowel',trowel]},
 conc:{n:'노출 콘크리트',c:'#bcc5ca',pf:flat,t:['conc',conc]},
 stone:{n:'자연석',c:'#ffffff',pf:flat,t:['stoneW',null],b:['stoneWB',null,2.2],s:1},
 brick:{n:'벽돌',c:'#ffffff',pf:flat,t:['brickW',null],b:['brickWB',null,1.6],s:1},
 wood:{n:'나무 루버',c:'#c58b52',pf:ribs(5,.009),t:['wood',wood]}};
let SW,SB,BW,BB,MATS=null;const mkBW=()=>BW||(BW=cv(512,(g,n,R)=>{g.fillStyle='#e2d3c2';g.fillRect(0,0,n,n);for(let r=0;r<16;r++)for(let k=-1;k<9;k++){g.fillStyle=['#c0694c','#b75f45','#c97757','#ad5840'][(R()*4)|0];const x=k*64+(r%2)*32;g.beginPath();g.roundRect(x+2,r*32+2,60,28,4);g.fill();}}));
const mats=()=>{if(MATS)return MATS;const m={};
 SW=stoneC(['#e3bd84','#d6a96c','#ecca96','#cf9f63','#e0b57a'],'#f3e3c4',9);SB=stoneC(['#aaa'],'',9,1);BW=mkBW();BB=cv(512,(g,n)=>{g.fillStyle='#444';g.fillRect(0,0,n,n);g.fillStyle='#aaa';for(let r=0;r<16;r++)for(let k=-1;k<9;k++){g.beginPath();g.roundRect(k*64+(r%2)*32+3,r*32+3,58,26,5);g.fill();}});
 WALLS.stone.t[1]=SW;WALLS.stone.b[1]=SB;WALLS.brick.t[1]=BW;WALLS.brick.b[1]=BB;
 for(const [k,w] of Object.entries(WALLS)){if(w.lazy)w.t[1]=w.lazy();m['w:'+k]=S({color:w.c,map:tex(w.t[0],w.t[1]),roughness:.85});if(w.b){m['w:'+k].bumpMap=tex(w.b[0],w.b[1],false);m['w:'+k].bumpScale=w.b[2];}}
 const C=(k,c,o)=>m[k]=S(Object.assign({color:c},o));
 C('roof','#d3d1cb',{map:tex('conc',conc),roughness:.9});C('soffit','#f0ebe2');
 C('white','#f6f5f1',{roughness:.5});C('dark','#343a44',{roughness:.5});C('navy','#26364d',{roughness:.45});C('gray','#7b7f86');C('slat','#5a5452',{map:tex('grain',grain)});C('woodL','#d79a55',{map:tex('wood',wood),roughness:.65});C('woodD','#7a4a30',{map:tex('wood',wood),roughness:.65});C('woodP','#e8bd78',{map:tex('wood',wood),roughness:.6});
 C('metal','#cfd5db',{metalness:.5,roughness:.35,envMapIntensity:.6});C('yellow','#f0cf4e',{roughness:.5});C('soil','#7b553c',{roughness:1});
 C('stoneA','#b9bcc3',{map:tex('conc',conc),roughness:.9});C('stoneB','#a3a8b1',{map:tex('conc',conc),roughness:.9});C('stoneC','#c8cace',{map:tex('conc',conc),roughness:.9});C('slab','#ebe6da',{map:tex('conc',conc),roughness:.9});C('slabS','#d7d5d2',{map:tex('conc',conc),roughness:.9});
 C('rockA','#7f8b9f',{map:tex('grain',grain)});C('rockB','#8e9aae',{map:tex('grain',grain)});C('rockC','#6f7b90',{map:tex('grain',grain)});
 C('pebble','#ffffff',{map:tex('pebble',pebble(0)),bumpMap:tex('pebbleB',pebble(1),false),bumpScale:2,roughness:.85});
 m.glass=S({color:'#ffffff',map:tex('glass',glassC),roughness:.12,envMapIntensity:.7});
 m.lamp=S({color:'#fff3cf',emissive:'#ffd98a',emissiveIntensity:1.1});m.lampW=S({color:'#ffffff',emissive:'#fff6dd',emissiveIntensity:.9});
 m.vc=S({vertexColors:true,roughness:.8});m.leaf=S({vertexColors:true,roughness:.7,side:THREE.DoubleSide});
 return MATS=m;};

/* ---------- 모으개: 재질별 삼각형 + 부품 번호 ---------- */
class Acc{constructor(){this.m={};this.id=-1;}
 g(k){const a=this.m[k]||(this.m[k]={p:[],n:[],u:[],c:[],ids:[]});const L=a.ids,q=a.p.length/9;if(!L.length||L[L.length-1][1]!==this.id)L.push([q,this.id]);return a;}
 quad(k,P,Nn,Uv){const a=this.g(k);for(const i of [0,1,2,0,2,3]){a.p.push(...P[i]);a.n.push(...Nn[i]);a.u.push(...Uv[i]);}}
 geo(k,g,M,col,uvS){const a=this.g(k);g=g.index?g.toNonIndexed():g;const p=g.attributes.position,n=g.attributes.normal,uv=g.attributes.uv,c=g.attributes.color,v=new THREE.Vector3(),q=new THREE.Vector3(),NM=new THREE.Matrix3().getNormalMatrix(M);
  for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i).applyMatrix4(M);q.fromBufferAttribute(n,i).applyMatrix3(NM).normalize();a.p.push(v.x,v.y,v.z);a.n.push(q.x,q.y,q.z);
   if(uvS){const ax=Math.abs(q.x),ay=Math.abs(q.y),az=Math.abs(q.z);if(ay>=ax&&ay>=az)a.u.push(v.x*uvS,v.z*uvS);else if(ax>az)a.u.push(v.z*uvS,v.y*uvS);else a.u.push(v.x*uvS,v.y*uvS);}else uv?a.u.push(uv.getX(i),uv.getY(i)):a.u.push(0,0);
   if(c)a.c.push(c.getX(i),c.getY(i),c.getZ(i));else if(col)a.c.push(col.r,col.g,col.b);else a.c.push(1,1,1);}}
}
let LO=false;/* 멀리서 쓰는 간추린 모양을 짓는 중 */const RB={};const rbox=(w,h,d,r)=>{if(LO)r=0;const k=[w,h,d,r].map(v=>v.toFixed(4)).join();return RB[k]||(RB[k]=r>.0005?new RoundedBoxGeometry(w,h,d,1,Math.min(r,w*.49,h*.49,d*.49)):new THREE.BoxGeometry(w,h,d));};

/* ---------- 벽: 드러난 면을 줄로 이어 단면을 훑는다(모서리는 둥글게 맞물림) ---------- */
const DIRS=[{n:[0,0,1],t:[1,0,0]},{n:[1,0,0],t:[0,0,-1]},{n:[0,0,-1],t:[-1,0,0]},{n:[-1,0,0],t:[0,0,1]}];
const CR=.02;
const sweep=(A,mk,D,org,L,y0,e0,e1,prof,uvS,cr=CR)=>{/* org: 줄 시작 모서리 바닥(세계), L: 길이, e: 끝 모양 v볼록·c오목·f평평 */
 const n=D.n,t=D.t,uo=org[0]*t[0]+org[2]*t[2],cols=[];
 if(LO){prof=prof.length>2&&prof[0].length>2?flat:prof;cr=0;}const pt=(al,o,y)=>[org[0]+t[0]*al+n[0]*o,y0+y,org[2]+t[2]*al+n[2]*o];
 const ends=(o,e,s)=>{/* s=0 시작, 1 끝 → [[along,off,혼합]] 안쪽에서 바깥 순 */const c=o>-.02?cr:0,E=s?L:0,g=s?1:-1;if(e==='v')return [[E+g*(o-c),o,0],[E+g*(o-c*.293),o-c*.293,c?g:0]];if(e==='c')return [[E-g*o,o,0]];return [[E,o,0]];};
 for(const seg of prof){for(let i=0;i+1<seg.length;i++){const [ya,oa]=seg[i],[yb,ob]=seg[i+1];
  const nr=(j)=>{let ny=0,no=0;for(const q of [j-1,j]){if(q<0||q+1>=seg.length)continue;const dy=seg[q+1][0]-seg[q][0],dd=seg[q+1][1]-seg[q][1],l=Math.hypot(dy,dd)||1;no+=dy/l;ny+=-dd/l;}const l=Math.hypot(no,ny)||1;return [no/l,ny/l];};
  const A0=ends(oa,e0,0).reverse().concat(ends(oa,e1,1)),B0=ends(ob,e0,0).reverse().concat(ends(ob,e1,1));const m=Math.min(A0.length,B0.length);
  const na=nr(i),nb=nr(i+1),N3=(q,b)=>{const h=q[0],s=b*.7071,k=b?.7071:1;return [(n[0]*k+t[0]*s)*h,q[1],(n[2]*k+t[2]*s)*h];};
  for(let c=0;c+1<m;c++){const a=A0[c],b=A0[c+1],d=B0[c+1],e=B0[c];A.quad(mk,[pt(a[0],a[1],ya),pt(b[0],b[1],ya),pt(d[0],d[1],yb),pt(e[0],e[1],yb)],[N3(na,a[2]),N3(na,b[2]),N3(nb,d[2]),N3(nb,e[2])],[a,b,d,e].map((q,z)=>[(uo+q[0])*uvS,(y0+(z<2?ya:yb))*uvS]));}
 }}};

/* ---------- 부품 ---------- */
const PARTS={/* w,h: 벽면 칸(벽 부품) / w,d: 바닥 칸(마당 부품) */
 door:{n:'현관문',wall:1,w:2,h:2},doorW:{n:'나무 양문',wall:1,w:3,h:2},
 win:{n:'네모 창',wall:1,w:2,h:2},winT:{n:'긴 창',wall:1,w:1,h:3},winL:{n:'가로 창',wall:1,w:3,h:1},winG:{n:'격자 창',wall:1,w:2,h:2},
 vine:{n:'덩굴',wall:1,w:1,h:3,over:1},wlamp:{n:'벽등',wall:1,w:1,h:1,over:1},
 canopy:{n:'캐노피',wall:1,w:4,h:1,over:1},
 louver:{n:'세로 루버',w:2,d:1},mail:{n:'우체통',w:1,d:1,lite:1,rad:.075},fbox:{n:'화단',w:3,d:1},bush:{n:'꽃관목',w:2,d:2,lite:1,rad:.17},grass:{n:'잎풀',w:1,d:1,lite:1,rad:.07},palm:{n:'야자수',w:2,d:2,lite:1,rad:.12},fir:{n:'삼나무',w:2,d:2,lite:1,rad:.2},pot:{n:'화분',w:1,d:1,lite:1,rad:.12},seat:{n:'나무 걸상',w:1,d:1,lite:1,rad:.12},peb:{n:'자갈길',w:2,d:2,floor:1},tile:{n:'판석길',w:2,d:2,floor:1},pad:{n:'기단',w:4,d:3},steps:{n:'계단',w:3,d:2}};
let KIT=null;const setKit=k=>{KIT=k;};
const leafG=(()=>{let g;return ()=>{if(g)return g;/* 끝이 뾰족하고 가운데가 접힌 통통한 잎: 길이 1(+y로 자라 +z로 휨) */const R=7,p=[],ix=[];for(let i=0;i<=R;i++){const u=i/R,w=.17*Math.sin(Math.PI*Math.min(1,.16+u*.84))*(1-u*.12)+.001,y=u*.94,z=u*u*.34;p.push(-w,y,z+w*.55,0,y,z-.02,w,y,z+w*.55);}for(let i=0;i<R;i++){const a=i*3;for(const c of [0,1])ix.push(a+c,a+c+1,a+c+4,a+c,a+c+4,a+c+3);}g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setIndex(ix);g.computeVertexNormals();return g;};})();
const ivyG=(()=>{let g;return ()=>{if(g)return g;const s=new THREE.Shape();s.moveTo(0,-.62);s.bezierCurveTo(.3,-.3,.62,-.1,.5,.22);s.bezierCurveTo(.42,.46,.14,.46,0,.26);s.bezierCurveTo(-.14,.46,-.42,.46,-.5,.22);s.bezierCurveTo(-.62,-.1,-.3,-.3,0,-.62);g=new THREE.ExtrudeGeometry(s,{depth:.1,bevelEnabled:true,bevelThickness:.05,bevelSize:.05,bevelSegments:1,curveSegments:4});g.deleteAttribute('uv');g.computeVertexNormals();return g;};})();
const sph=(r,a=10,b=7)=>LO?RB['l'+r]||(RB['l'+r]=new THREE.SphereGeometry(r,5,3)):RB['s'+r+a]||(RB['s'+r+a]=new THREE.SphereGeometry(r,a,b));
const cyl=(a,b,h,s=10)=>RB['c'+[a,b,h,s]]||(RB['c'+[a,b,h,s]]=new THREE.CylinderGeometry(a,b,h,s));
const M4=(x,y,z,ry=0,sx=1,sy=sx,sz=sx,rx=0,rz=0)=>new THREE.Matrix4().compose(new THREE.Vector3(x,y,z),new THREE.Quaternion().setFromEuler(new THREE.Euler(rx,ry,rz,'YXZ')),new THREE.Vector3(sx,sy,sz));
const X=(a,b)=>new THREE.Matrix4().multiplyMatrices(a,b);
/* 꽃송이: 납작한 꽃잎 6 + 꽃술 */
const bloom=(A,M,c,s)=>{if(LO){A.geo('vc',sph(.03,5,3),X(M,M4(0,0,0,0,s,s*.4,s)),new THREE.Color(c));return;}const C=new THREE.Color(c),D=C.clone().multiplyScalar(.86);for(let k=0;k<6;k++)A.geo('vc',sph(.03,7,5),X(M,X(M4(0,0,0,k*1.047,s),M4(.031,.004,0,0,1,.34,.62,0,.28))),k%2?C:D);A.geo('vc',sph(.017,7,5),X(M,M4(0,.012*s,0,0,s,s*.7,s)),new THREE.Color(c==='#ffd23d'?'#f08a1e':'#ffce3a'));};
const clump=(A,G,x,y,z,s,seed=1,cs=['#5cb84f','#7fd062','#a8e07c'])=>{const R=rng(seed*977+13);[[9,.78,.95],[8,.46,1.02],[5,.18,.98]].forEach(([n,tl,l],r)=>{if(LO)n=[4,3,2][r];for(let k=0;k<n;k++){const a=k/n*6.283+r*.4+R()*.25;A.geo('leaf',leafG(),X(G,X(M4(x,y,z,a,s*l),M4(0,0,.06,0,1.35,1,1,tl+R()*.12))),new THREE.Color(cs[r]).multiplyScalar(.92+R()*.14));}});};
const kitPut=(A,name,M,only)=>{KIT[name].forEach(([g],i)=>{if(only&&!only.includes(i))return;A.geo('kit:'+name+':'+i,g,M);});};
const inst=(A,P,H,Y)=>{const B=(m,x0,x1,y0,y1,z0,z1,r=.008,uvS=2)=>A.geo(m,rbox(x1-x0,y1-y0,z1-z0,r),M4((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),null,uvS);
 const yb=H.base*.125,def=PARTS[P.k];
 if(def.wall){/* 벽 부품: 벽면 좌표계(a: 가로, b: 위, c: 바깥) */
  const D=DIRS[P.d],w=(P.w||def.w)*U,h=(P.h||def.h)*U,o=faceOrg(P.x,P.y,P.z,D,yb),M=new THREE.Matrix4().makeBasis(new THREE.Vector3(...D.t),new THREE.Vector3(0,1,0),new THREE.Vector3(...D.n)).setPosition(...o);
  const b=(m,a0,a1,b0,b1,c0,c1,r=.005,uv=2)=>A.geo(m,rbox(a1-a0,b1-b0,c1-c0,r),X(M,M4((a0+a1)/2,(b0+b1)/2,(c0+c1)/2)),null,uv);
  if(def.draw){def.draw(A,M,P,H,w,h,0,yb);return;}
  const pane=(a0,a1,b0,b1,c)=>A.geo('glass',RB.pl||(RB.pl=new THREE.PlaneGeometry(1,1)),X(M,M4((a0+a1)/2,(b0+b1)/2,c,0,a1-a0,b1-b0,1)));
  const frame=(m,a0,a1,b0,b1,t,c0,c1)=>{b(m,a0,a0+t,b0,b1,c0,c1);b(m,a1-t,a1,b0,b1,c0,c1);b(m,a0+t*.5,a1-t*.5,b0,b0+t,c0,c1);b(m,a0+t*.5,a1-t*.5,b1-t,b1,c0,c1);};
  if(P.k==='door'){const wm='w:'+(P.m||'sideG'),fx=.05,cl=P.c||'navy';
   b(wm,0,fx,0,h,-.02,.006,.003);b(wm,w-fx,w,0,h,-.02,.006,.003);b(wm,fx,w-fx,h-.02,h,-.02,.006,.003);frame('dark',fx-.004,w-fx+.004,0,h-.014,.018,-.05,.018);
   const a0=fx+.016,a1=w-fx-.016,md=a0+(a1-a0)*.5;b(cl,a0,a1,0,h-.034,-.036,-.018,.004);b(cl,a0+.012,md-.006,.016,h-.05,-.02,-.010,.006);
   for(let k=0;k<4;k++){const y=.04+k*.101,s=.074,x0=md+.034;pane(x0,x0+s,y,y+s,-.013);frame('dark',x0-.007,x0+s+.007,y-.007,y+s+.007,.009,-.02,-.006);}
   b('metal',a0+.05,a0+.064,.16,.26,-.006,.012,.006);b('metal',a0+.05,a0+.064,.165,.177,-.018,.0,.002);b('metal',a0+.05,a0+.064,.243,.255,-.018,.0,.002);A.geo('metal',cyl(.009,.009,.008,12),X(M,M4(a0+.057,.295,-.006,0,1,1,1,Math.PI/2)));b('dark',fx,w-fx,-.001,.012,-.02,.03,.003);}
  else if(P.k==='doorW'){const t=.02;frame('woodD',.02,w-.02,0,h-.006,t,-.05,.016);b('w:'+(P.m||'cream'),0,.022,0,h,-.03,.004,.002);b('w:'+(P.m||'cream'),w-.022,w,0,h,-.03,.004,.002);const m=w/2;for(const q of [0,1]){const a0=q?m+.003:.04,a1=q?w-.04:m-.003,c=(a0+a1)/2;b('woodP',a0,a1,.004,h-.028,-.04,-.014,.006);b('woodL',a0+.026,a1-.026,.03,h-.055,-.02,-.009,.006);const s=q?-.035:.035;pane(c+s-.026,c+s+.026,.08,h-.1,-.0045);frame('woodD',c+s-.034,c+s+.034,.072,h-.092,.009,-.012,.0);b('metal',q?a0+.012:a1-.024,q?a0+.024:a1-.012,.18,.225,-.012,.004,.004);b('metal',q?a0+.012:a1-.07,q?a0+.07:a1-.012,.198,.21,-.002,.012,.005);}}
  else if(P.k==='vine'){const R=rng(P.x*31+P.z*7+P.y*3+5),L=h+.02;for(const q of [.09,.15]){const pts=[];for(let i=0;i<=8;i++)pts.push(new THREE.Vector3(q+Math.sin(i*1.1+q*40)*.014,h-L*i/8*(q<.1?1:.82),.012));A.geo('vc',new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),14,.0055,5),M,new THREE.Color('#5f8f3c'));}
   const n=Math.round(L/.047);for(let i=0;i<n;i+=LO?2:1){const s=i%2?1:-1,y=h-i*.047-.015;A.geo('vc',ivyG(),X(M,M4(.12+s*(.034+R()*.03),y,.02+R()*.012,s*.35,.068+R()*.028,undefined,undefined,-.35-R()*.3,s*(.5+R()*.5))),new THREE.Color(['#3fae45','#5cc457','#7bd663'][(R()*3)|0]));}}
  else if(P.k==='wlamp'){b('metal',.05,.2,.06,.21,0,.014,.004);b('lampW',.058,.192,.068,.202,.01,.032,.01);}
  else if(P.k==='canopy'){const d=(P.d2||2)*U-.03,m=P.m||'dark',n=Math.max(1,Math.round((P.w||4)/2)),ov=P.ov??.04;for(let k=0;k<n;k++){const s=(w+ov*2)/n;b(m,-ov+k*s+.0025,-ov+(k+1)*s-.0025,.05,.105,-.0,d,.007);}b('soffit',-ov+.012,w+ov-.012,.036,.054,0,d-.014,.004);
   A.geo('metal',cyl(.042,.042,.006,18),X(M,M4(w/2,.035,d*.5)));A.geo('lampW',cyl(.032,.032,.008,18),X(M,M4(w/2,.034,d*.5)));if(P.lan){lantern(A,X(M,M4(P.lan*U,.04,d*.55)));}}
  else{/* 창 */const fc=P.c||(P.k==='winG'?'white':'dark'),t=.024;frame(fc,0,w,0,h,t,-.06,.014);pane(t,w-t,t,h-t,-.036);const nx=P.k==='win'?2:P.k==='winG'?3:P.k==='winL'?1:1,ny=P.k==='winT'?3:P.k==='win'?2:P.k==='winG'?4:1,q=P.k==='winG'?.011:.014;for(let k=1;k<nx;k++){const a=t+(w-2*t)*k/nx;b(fc,a-q/2,a+q/2,t,h-t,-.045,-.022,.003);}for(let k=1;k<ny;k++){const y=t+(h-2*t)*k/ny;b(fc,t,w-t,y-q/2,y+q/2,-.044,-.024,.003);}if(P.k==='winG')b(fc,w/2-.012,w/2+.012,t,h-t,-.045,-.012,.004);b(P.k==='winG'?'white':'gray',-.012,w+.012,-.016,.006,-.02,.034,.005);}
  return;}
 /* 마당 부품: 회전 r(0~3)은 칸 묶음 가운데 기준 */
 const r=P.r||0,w=(P.w||def.w||1),d=(P.d||def.d||1),cx=OX+(P.f?P.x:P.x+(r%2?d:w)/2)*U,cz=OZ+(P.f?P.z:P.z+(r%2?w:d)/2)*U,y=P.y??Y(P.x,P.z),G=P.f?M4(cx,y,cz,P.rot||0,P.sz||1):M4(cx,y,cz,r*Math.PI/2),hw=w*U/2,hd=d*U/2;
 if(def.draw){def.draw(A,G,P,H,w*U,(P.h||def.h||0)*U,d*U,yb);return;}
 const g=(m,x0,x1,y0,y1,z0,z1,rr=.006,uv=2)=>A.geo(m,rbox(x1-x0,y1-y0,z1-z0,rr),X(G,M4((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)),null,uv);
 if(P.k==='louver'){const h=P.h||.75,m=P.c||'slat';for(let k=0;k<w*2;k++){const x=-hw+.0625+k*.125;g(m,x-.027,x+.027,0,h,-.027,.027,.009);}}
 else if(P.k==='mail'){const c=P.c||'dark';g(c==='dark'?'dark':'white',-.055,.055,0,.014,-.05,.05,.005);A.geo(c==='dark'?'dark':'white',cyl(.013,.013,.16,8),X(G,M4(0,.085,0)));g(c,-.062,.062,.16,.27,-.085,.075,.012);A.geo(c,RB.hc||(RB.hc=new THREE.CylinderGeometry(.062,.062,.16,18,1,false,0,Math.PI)),X(G,new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(Math.PI/2,0,Math.PI/2,'YZX')).setPosition(0,.262,-.005)));g('white',-.04,.04,.225,.236,.072,.079,.002);A.geo('metal',cyl(.007,.007,.008,8),X(G,M4(-.036,.196,.077,0,1,1,1,Math.PI/2)));}
 else if(P.k==='fbox'){const h=P.h||.125,m=P.m||'stoneC';g(m,-hw+.008,hw-.008,0,h,-hd+.008,hd-.008,.014);g(m,-hw,hw,h-.028,h+.004,-hd,hd,.01);g('soil',-hw+.024,hw-.024,h,h+.01,-hd+.024,hd-.024,.003);for(let k=0;k<w*2;k++)g('white',-hw+k*.125+.028,-hw+k*.125+.097,.03,.075,hd-.012,hd-.002,.004);
   const R=rng(P.x*13+P.z*5+3),cs=P.c||['#ff9f3a','#fffaf0'];for(let k=0;k<w*2;k++)for(const q of (d>1?[-.17,-.05,.07,.17]:[-.052,.052])){const x=-hw+.0625+k*.125+(R()-.5)*.03;A.geo('vc',sph(.05,8,6),X(G,M4(x,h+.03,q,R()*3,1,.62,1)),new THREE.Color(R()<.5?'#4fae4c':'#62bd55'));bloom(A,X(G,M4(x+(R()-.5)*.02,h+.066+R()*.014,q+.008,R()*3,1,1,1,.3)),cs[(k+(q>0?1:0))%cs.length],1.12);}}
 else if(P.k==='bush'){const c=P.c||'#ffd23d',s=.54;const cg=KIT.tree[2][0];cg.computeBoundingBox();const bb=cg.boundingBox;kitPut(A,'tree',X(G,M4(0,-bb.min.y*s*.82,0,.4,s,s*.82,s)),[2]);const H0=(bb.max.y-bb.min.y)*s*.82;const m=new THREE.Mesh(cg,new THREE.MeshBasicMaterial({side:THREE.DoubleSide}));m.applyMatrix4(M4(0,-bb.min.y*s*.82,0,.4,s,s*.82,s));m.updateMatrixWorld();const rc=new THREE.Raycaster();for(let k=0;k<13;k++){const el=.02+Math.pow(k/12,1.35)*1.3,a=k*2.4,dir=new THREE.Vector3(Math.cos(el)*Math.cos(a),Math.sin(el),Math.cos(el)*Math.sin(a)),ce=new THREE.Vector3(0,H0*.36,0);rc.set(ce.clone().addScaledVector(dir,1),dir.clone().negate());const h=rc.intersectObject(m)[0];if(!h)continue;const q=new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0,1,0),dir);bloom(A,X(G,new THREE.Matrix4().compose(h.point.addScaledVector(dir,.002),q,new THREE.Vector3(1,1,1))),c,1.05);}}
 else if(P.k==='grass')clump(A,G,0,0,0,.17,P.q||1);
 else if(P.k==='palm')kitPut(A,'palm',X(G,M4(-.09,0,0,.6,.5)));
 else if(P.k==='fir')kitPut(A,'conifer',X(G,M4(0,0,0,0,1.15)));
 else if(P.k==='pot')kitPut(A,'planter',X(G,M4(0,0,0,0,.8)));
 else if(P.k==='seat'){g('woodL',-.115,.115,.085,.105,-.07,.07,.008);for(const a of [-1,1])for(const b of [-1,1])g('woodD',a*.09-.011,a*.09+.011,0,.09,b*.05-.011,b*.05+.011,.004);A.geo('white',cyl(.032,.024,.05,14),X(G,M4(.02,.13,0)));clump(A,G,.02,.15,0,.075,4);}
 else if(P.k==='lamp')lantern(A,M4(cx,yb+3*U,cz));
 else if(P.k==='peb')A.geo('pebble',rbox(w*U,.024,d*U,.008),X(G,M4(0,.004,0)),null,1.35);
 else if(P.k==='tile')for(let i=0;i<w;i+=2)for(let j=0;j<d;j+=2)g('slab',-hw+i*U+.005,-hw+(i+2)*U-.005,-.01,.02,-hd+j*U+.005,-hd+(j+2)*U-.005,.01);
 else if(P.k==='steps'){const n=P.n||H.base*2,m=P.m||'stone',ri=yb/n,ru=d*U/n;for(let k=0;k<n;k++){const y1=yb-ri*(k+1)+(k===n-1?0:0),z0=-hd+k*ru,seg=m==='slab'?2:1,R=rng(k*17+P.x+3);if(yb-ri*k-ri<=.001)break;let x=-hw;while(x<hw-.001){let s=Math.min(U*seg*(m==='stone'?(.7+R()*.6):1),hw-x);if(hw-x-s<U*.4)s=hw-x;g(m==='slab'?'slabS':['stoneA','stoneB','stoneC'][(R()*3)|0],x+.002,x+s-.002,0,y1,z0-.02,z0+ru,.012);x+=s;}}}
 else if(P.k==='pad'){const m=P.m||'stone',n=P.h||H.base,R=rng(P.x*3+P.z+11),x0=OX+P.x*U,z0=OZ+P.z*U;
  const bx=(mm,a,b,y0,y1,c,e,rr)=>B(mm,a,b,y0,y1,c,e,rr);
  if(m==='rough'){bx('rockC',x0+.02,x0+w*U-.02,0,yb-.01,z0+.02,z0+d*U-.02,.005);for(let k=0;k<n*2;k++){const y0=k*.0625,y1=y0+.0625;for(const [ax,ln,sd] of [[0,w,1],[0,w,-1],[1,d,1],[1,d,-1]]){let a=0;while(a<ln*U-.001){let s=.2+R()*.3;if(ln*U-a-s<.16)s=ln*U-a;const o=R()*.014,mm=['rockA','rockB','rockC'][(R()*3)|0];if(ax===0){const zz=sd>0?z0+d*U:z0;bx(mm,x0+a+.001,x0+a+s-.001,y0+.001,y1-.001,sd>0?zz-.05:zz-o,sd>0?zz+o:zz+.05,.009);}else{const xx=sd>0?x0+w*U:x0;bx(mm,sd>0?xx-.05:xx-o,sd>0?xx+o:xx+.05,y0+.001,y1-.001,z0+a+.001,z0+a+s-.001,.009);}a+=s;}}}bx('rockB',x0-.004,x0+w*U+.004,yb-.022,yb,z0-.004,z0+d*U+.004,.008);}
  else{const st=m==='slab'?2:1;for(let k=0;k<n;k++)for(let i=0;i<w;i+=st)for(let j=0;j<d;j+=st){const top=k===n-1,ed=i===0||j===0||i+st>=w||j+st>=d;if(!top&&!ed)continue;const a1=Math.min(w,i+st),b1=Math.min(d,j+st);bx(m==='slab'?'slab':['stoneA','stoneB','stoneC'][(R()*3)|0],x0+i*U+.003,x0+a1*U-.003,k*.125+(k?.001:-.02),(k+1)*.125,z0+j*U+.003,z0+b1*U-.003,.013);}bx(m==='slab'?'slabS':'stoneB',x0+.02,x0+w*U-.02,0,yb-.006,z0+.02,z0+d*U-.02,.004);}}
};
const lantern=(A,M)=>{A.geo('dark',cyl(.004,.004,.05,6),X(M,M4(0,-.025,0)));A.geo('dark',cyl(.016,.05,.03,16),X(M,M4(0,-.06,0)));A.geo('lamp',sph(.042,16,12),X(M,M4(0,-.095,0)));};
const faceOrg=(x,y,z,D,yb)=>{/* 칸 (x,y,z)의 D쪽 면, 줄 시작 쪽 아래 모서리 */const n=D.n,t=D.t;return [OX+(x+.5+n[0]*.5-t[0]*.5)*U,yb+y*U,OZ+(z+.5+n[2]*.5-t[2]*.5)*U];};
const coverOf=P=>{const d=PARTS[P.k];if(!d||!d.wall)return [];const D=DIRS[P.d],L=[];for(let i=0;i<(P.w||d.w);i++)for(let j=0;j<(P.h||d.h);j++)L.push([P.x+D.t[0]*i,P.y+j,P.z+D.t[2]*i]);return L;};

/* ---------- 집 짓기 ---------- */
const padAt=(H,x,z)=>H.P.find(p=>p.k==='pad'&&x>=p.x&&x<p.x+p.w&&z>=p.z&&z<p.z+p.d);
const build=(H,skip=-1,lo=false)=>{LO=lo;try{return build_(H,skip);}finally{LO=false;}};
const build_=(H,skip)=>toGroup(acc_(H,skip));
const accOf=H=>{fit(H);LO=false;return acc_(H,-1);};/* 재질별 삼각형 묶음만(시설: vil.js 재질 하나로 묶는다) */
const acc_=(H,skip)=>{fit(H);const A=new Acc(),V=H.V,has=(x,y,z)=>V[key(x,y,z)]!==undefined,yb=H.base*.125,cov=new Set();
 H.P.forEach((P,i)=>{if(i!==skip&&PARTS[P.k].wall&&!PARTS[P.k].over&&!PARTS[P.k].ext)for(const c of coverOf(P))cov.add(key(...c)+','+P.d);});
 A.id=-1;const done=new Set();
 for(const k in V){const [x,y,z]=k.split(',').map(Number);
  DIRS.forEach((D,di)=>{const [nx,,nz]=D.n,[tx,,tz]=D.t;
   const ok=(a,b,c,m)=>V[key(a,b,c)]===m&&!has(a+nx,b,c+nz)&&!cov.has(key(a,b,c)+','+di),endT=(a,c,s,yy)=>{const a2=a+tx*s,c2=c+tz*s;if(has(a2+nx,yy,c2+nz))return 'c';if(!has(a2,yy,c2))return 'v';return 'f';};
   const fk=k+','+di;if(!done.has(fk)&&ok(x,y,z,V[k])){let a=x,c=z;while(ok(a-tx,y,c-tz,V[k])&&endT(a,c,-1,y)==='f'){a-=tx;c-=tz;}let n=1,a1=a,c1=c;done.add(key(a,y,c)+','+di);while(ok(a1+tx,y,c1+tz,V[k])&&endT(a1,c1,1,y)==='f'){a1+=tx;c1+=tz;n++;done.add(key(a1,y,c1)+','+di);}
    const wl=WALLS[V[k]];sweep(A,'w:'+V[k],D,faceOrg(a,0,c,D,yb),n*U,yb+y*U,endT(a,c,-1,y),endT(a1,c1,1,y),wl.pf,wl.s||2);}
   /* 갓돌: 위가 비고 옆도 빈 모서리 */const top=(a,c)=>has(a,y,c)&&!has(a,y+1,c)&&!has(a+nx,y,c+nz)&&!has(a+nx,y+1,c+nz),ck=k+',T'+di;
   if(!done.has(ck)&&top(x,z)){const e=(a,c,s)=>{const a2=a+tx*s,c2=c+tz*s;if(has(a2,y+1,c2)||has(a2+nx,y+1,c2+nz))return 'f';if(has(a2+nx,y,c2+nz))return 'c';if(!has(a2,y,c2))return 'v';return 'f';},nxt=(a,c,s)=>e(a,c,s)==='f'&&top(a+tx*s,c+tz*s);let a=x,c=z;while(nxt(a,c,-1)){a-=tx;c-=tz;}let n=1,a1=a,c1=c;done.add(key(a,y,c)+',T'+di);while(nxt(a1,c1,1)){a1+=tx;c1+=tz;n++;done.add(key(a1,y,c1)+',T'+di);}
    sweep(A,'cop:'+(H.cop||'#f3f0e8'),D,faceOrg(a,0,c,D,yb),n*U,yb+(y+1)*U,e(a,c,-1),e(a1,c1,1),[[[-.016,0],[-.014,.018]],[[-.014,.018],[.03,.018],[.038,.010]],[[.038,.010],[.038,-.042]],[[.038,-.042],[.03,-.05],[0,-.05]]],2,.016);}
  });
  const x0=OX+x*U,z0=OZ+z*U,y1=yb+(y+1)*U+.001,q=(yy,s)=>{const P=s>0?[[x0,yy,z0+U],[x0+U,yy,z0+U],[x0+U,yy,z0],[x0,yy,z0]]:[[x0,yy,z0],[x0+U,yy,z0],[x0+U,yy,z0+U],[x0,yy,z0+U]];A.quad(s>0?'roof':'soffit',P,P.map(()=>[0,s,0]),P.map(p=>[p[0]*2,p[2]*2]));};
  if(!has(x,y+1,z))q(y1,1);if(y>0&&!has(x,y-1,z))q(yb+y*U+.001,-1);
  if(y===0&&!padAt(H,x,z)&&yb>0)A.geo('stoneB',rbox(U-.002,yb+.02,U-.002,.004),M4(x0+U/2,yb/2-.01,z0+U/2),null,2);}
 H.P.forEach((P,i)=>{if(i===skip)return;A.id=i;inst(A,P,H,(x,z)=>P.f?surfY(H,x,z):groundY(H,x,z));});return A;};
const buildPart=(H,P)=>{fit(H);const A=new Acc();inst(A,P,H,(x,z)=>P.f?surfY(H,x,z):groundY(H,x,z));return toGroup(A);};
const groundY=(H,x,z)=>padAt(H,Math.floor(x),Math.floor(z))?H.base*.125:0;
/* 소품이 서는 높이: 기단 · 계단 디딤판 · 길 · 땅 */
const surfY=(H,x,z)=>{if(padAt(H,Math.floor(x),Math.floor(z)))return H.base*.125;let y=0;for(const P of H.P){if(P.k!=='steps'&&P.k!=='peb'&&P.k!=='tile')continue;const r=P.r||0,w=P.w||PARTS[P.k].w,d=P.d||PARTS[P.k].d,W2=r%2?d:w,D2=r%2?w:d;if(x<P.x||z<P.z||x>=P.x+W2||z>=P.z+D2)continue;if(P.k!=='steps'){y=Math.max(y,.016);continue;}const t=[(z-P.z)/D2,(x-P.x)/W2,1-(z-P.z)/D2,1-(x-P.x)/W2][r],n=P.n||H.base*2;y=Math.max(y,H.base*.125/n*(n-Math.min(n-1,Math.floor(t*n))-1));}return y;};
const toGroup=A=>{
 /* 메시 */const G=new THREE.Group(),MT=mats();let tris=0;if(EXT){const e=EXT(A);if(e){tris+=e.userData.tris;G.add(e);}}/* 확장 부품(kit2.js)은 섬마을 건물 재질 하나로 */
 if(LO){/* 멀리서: 색만 남겨 한 메시로 묶는다(그리기 20여 번 → 몇 번) */const F={'w:stone':'#d9b07a','w:brick':'#bd6a4f',pebble:'#c8c2b4'},nb=()=>({p:[],n:[],u:[],c:[],ids:[]}),V1=nb(),V2=nb()/* 양면(잎) */,c=new THREE.Color();for(const [k,a] of Object.entries(A.m)){if(k==='glass'||k==='lamp'||k==='lampW')continue;const m=MT[k]||(k.startsWith('kit:')?KIT[k.split(':')[1]][+k.split(':')[2]][1]:null);if(k.startsWith('kit:')&&(!m||m.map))continue;c.set(F[k]||(m?m.color:k.startsWith('cop:')?k.slice(4):'#ffffff'));const v=m&&m.side===THREE.DoubleSide?V2:V1,vc=!m||m.vertexColors||k==='vc'||k==='leaf',q=F[k]||vc?1:.93;for(let i=0;i<a.p.length;i++){v.p.push(a.p[i]);v.n.push(a.n[i]);v.c.push(c.toArray()[i%3]*q*(vc&&!k.startsWith('cop:')?a.c[i]:1));}for(let i=0;i<a.p.length/3;i++)v.u.push(0,0);delete A.m[k];}if(V1.p.length)A.m.vc=V1;if(V2.p.length)A.m.leaf=V2;}
 for(const [k,a] of Object.entries(A.m)){const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(a.p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(a.n,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(a.u,2));if(a.c.length)g.setAttribute('color',new THREE.Float32BufferAttribute(a.c,3));
  let m=MT[k];if(!m&&k.startsWith('cop:'))m=MT[k]=S({color:k.slice(4),map:tx.grain,roughness:.7});if(!m&&k.startsWith('kit:')){const [,n,i]=k.split(':');m=KIT[n][+i][1];}
  const e=new THREE.Mesh(g,m);e.castShadow=k!=='pebble';e.receiveShadow=true;e.userData={ids:a.ids,k};tris+=a.p.length/9;G.add(e);}
 G.userData={tris,calls:G.children.length};return G;};
let EXT=null;const setExt=f=>{EXT=f;};
const partAt=(mesh,face)=>{const L=mesh.userData.ids;let r=-1;for(const [s,id] of L){if(s>face)break;r=id;}return r;};

/* ---------- 견본 집 네 채(같은 블록으로) ---------- */
const fill=(V,x0,x1,y0,y1,z0,z1,m)=>{for(let x=x0;x<=x1;x++)for(let y=y0;y<=y1;y++)for(let z=z0;z<=z1;z++)V[key(x,y,z)]=m;};
const cut=(V,x0,x1,y0,y1,z0,z1)=>{for(let x=x0;x<=x1;x++)for(let y=y0;y<=y1;y++)for(let z=z0;z<=z1;z++)delete V[key(x,y,z)];};
const HOUSES=[
 {n:'사이딩',make(){const V={};fill(V,2,5,0,3,2,6,'sideG');fill(V,6,9,0,3,2,6,'sideD');fill(V,6,9,3,4,2,7,'sideG');
  return {base:2,cop:'#e9e4dd',V,P:[{k:'pad',x:1,z:1,w:9,d:8,m:'stone'},{k:'steps',x:1,z:9,w:5,d:2,m:'stone',n:4},{k:'door',x:3,y:0,z:6,d:0,m:'sideG'},{k:'canopy',x:2,y:2,z:6,d:0,w:4,d2:1.5},{k:'win',x:7,y:1,z:6,d:0},{k:'win',x:9,y:1,z:5,d:1},{k:'winL',x:9,y:1,z:3,d:1,w:1,h:2},{k:'winL',x:2,y:2,z:3,d:3},{k:'louver',x:6,z:9,w:3,h:.7},{k:'peb',x:1,z:11,w:10,d:1},{k:'peb',x:6,z:9,w:5,d:2},{k:'mail',x:0,z:10},{k:'palm',x:10,z:8,a:-.5},{k:'bush',x:9,z:10},{k:'grass',x:11,z:10,s:1.25},{k:'grass',x:11,z:11},{k:'grass',x:10,z:6,s:1.1}]};}},
 {n:'노란 회벽',make(){const V={};fill(V,1,10,0,3,2,6,'plast');
  return {base:2,cop:'#f3ebc4',V,P:[{k:'pad',x:1,z:2,w:10,d:5,m:'rough'},{k:'pad',x:1,z:7,w:5,d:2,m:'rough'},{k:'steps',x:6,z:7,w:2,d:2,m:'stone',n:4,r:1},{k:'doorW',x:3,y:0,z:6,d:0,m:'plast',w:3},{k:'canopy',x:1,y:3,z:6,d:0,w:6,d2:3,m:'woodD',lan:1},{k:'louver',x:1,z:8,w:2,h:.8,c:'woodL'},{k:'louver',x:4,z:8,w:2,h:.36,c:'woodL'},{k:'winL',x:7,y:0,z:6,d:0,c:'woodD'},{k:'win',x:10,y:1,z:5,d:1,c:'woodD'},{k:'vine',x:9,y:1,z:6,d:0,h:3},{k:'vine',x:7,y:2,z:6,d:0,h:2},{k:'vine',x:10,y:2,z:2,d:1,h:2},{k:'peb',x:6,z:9,w:4,d:3},{k:'peb',x:8,z:7,w:2,d:2},{k:'fir',x:-.2,z:9.6,s:1.05},{k:'fir',x:10.1,z:7.6,s:1.05},{k:'grass',x:2,z:10,s:1.3},{k:'grass',x:5,z:10,s:1.3},{k:'grass',x:10,z:10,s:1.2},{k:'fbox',x:3,z:9,w:2,c:['#ffffff','#fff0a8']},{k:'grass',x:11,z:11}]};}},
 {n:'콘크리트',make(){const V={};fill(V,2,5,0,4,2,6,'conc');fill(V,6,9,0,3,2,6,'sideW');
  return {base:2,cop:'#eef0ef',V,P:[{k:'pad',x:1,z:2,w:9,d:5,m:'slab'},{k:'pad',x:1,z:7,w:5,d:3,m:'slab'},{k:'steps',x:6,z:7,w:3,d:2,m:'slab',n:4,r:1},{k:'door',x:3,y:0,z:6,d:0,m:'conc'},{k:'wlamp',x:5,y:1,z:6,d:0},{k:'canopy',x:1,y:3,z:6,d:0,w:5,d2:4},{k:'louver',x:1,z:9,w:3,h:.81,c:'dark'},{k:'winT',x:7,y:0,z:6,d:0},{k:'winT',x:9,y:0,z:5,d:1},{k:'winT',x:9,y:0,z:3,d:1},{k:'winL',x:2,y:2,z:3,d:3},{k:'fbox',x:8,z:7,w:3,d:1,h:.2,c:['#4f8df0','#9fd0ff']},{k:'tile',x:8,z:8,w:2,d:4},{k:'grass',x:10,z:9,s:1.2},{k:'mail',x:10,z:11},{k:'pot',x:4,z:7,y:.25}]};}},
 {n:'크림 미장',make(){const V={};fill(V,1,10,0,3,2,6,'cream');cut(V,5,9,0,2,5,6);for(let x=5;x<=9;x++)for(let y=0;y<=2;y++)V[key(x,y,4)]='stone';
  return {base:2,cop:'#f7f8ee',V,P:[{k:'pad',x:1,z:2,w:10,d:6,m:'slab'},{k:'steps',x:5,z:8,w:4,d:2,m:'slab',n:4},{k:'doorW',x:7,y:0,z:4,d:0,m:'stone'},{k:'lamp',x:6,z:5},{k:'seat',x:5,z:5,y:.25},{k:'winG',x:2,y:1,z:6,d:0},{k:'winG',x:10,y:1,z:5,d:1},{k:'vine',x:10,y:1,z:6,d:0,h:3},{k:'vine',x:1,y:2,z:6,d:0,h:2},{k:'fbox',x:1,z:8,w:4,d:1,h:.15},{k:'grass',x:4,z:7,y:.25,s:1.1},{k:'grass',x:0,z:9,s:1.4},{k:'grass',x:1,z:10,s:1.2},{k:'grass',x:9,z:8,s:1.2},{k:'mail',x:10,z:9,c:'yellow'},{k:'peb',x:5,z:10,w:4,d:2}]};}},
];
PARTS.lamp={n:'현관 등',w:1,d:1,hide:1};

/* 견본의 소품을 자유 배치 값으로 바꾼다: x·z = 가운데(1/4칸 단위 소수), rot = 라디안, sz = 크기 */
const fresh=i=>{const H=HOUSES[i].make();H.P.forEach((P,n)=>{const d=PARTS[P.k];if(!d.lite)return;P.x+=d.w/2;P.z+=d.d/2;P.f=1;P.rot=P.k==='palm'?(P.a||0)-.6:(P.r||0)*Math.PI/2;P.sz=P.k==='fir'?(P.s||1.15)/1.15:P.s||1;P.q=n*31+7;delete P.y;delete P.s;delete P.a;delete P.r;});return H;};
return {setExt,accOf,Acc,X,M4,rbox,cyl,sph,cv,rng,ribs,flat,stoneC,key,fill,cut,TC:{grain,stucco,trowel,conc,wood,pebble:()=>pebble(0),brick:mkBW},U,O,KW,HMAX,WALLS,PARTS,DIRS,HOUSES,fresh,build,buildPart,surfY,mats,setKit,padAt,partAt,coverOf};})();
