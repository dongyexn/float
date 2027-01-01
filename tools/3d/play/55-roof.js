/* 상점 옥상 조형물(시안, 2026-12-15): 간판 낱말로 고른 업종(병원 십자·정육 고기·꽃집 화분·카페 커피잔·마트 카트·영화관 팝콘)을 그 건물 옥상에 붙여 세운다.
   건물을 지을 때 간판마다 자리(window.__SGN, 세계 좌표·간판이 보는 쪽)를 적어 두고, 다 지은 뒤 건물마다 하나만 — 옥상의 평평한 곳(아래로 쏜 광선)을 찾아 간판 쪽(거리)을 보게 놓는다.
   업종마다 InstancedMesh 하나. 가까이 볼 때만(V.k≤40) */
const FLT={g:null,mat:null,matS:null,u:{value:0},geo:new Map()};
const fltPart=(g,col,x=0,y=0,z=0,rx=0,ry=0,rz=0)=>{g=g.index?g.toNonIndexed():g;g.rotateX(rx);g.rotateY(ry);g.rotateZ(rz);g.translate(x,y,z);const c=new THREE.Color(col),n=g.attributes.position.count,a=new Float32Array(n*3);for(let i=0;i<n;i++){a[i*3]=c.r;a[i*3+1]=c.g;a[i*3+2]=c.b;}g.setAttribute('color',new THREE.BufferAttribute(a,3));if(!g.attributes.uv)g.setAttribute('uv',new THREE.BufferAttribute(new Float32Array(n*2),2));return g;};
/* 2026-12-15 옥상 조형물 다시: 도형을 이어 붙이지 않고 한 덩어리로 빚는다 — 회전체(윤곽선 돌리기)·둥근 모서리 두께판(윤곽선 밀기)·굵기가 변하는 관, 꺾인 곳은 모서리 둥글리기, 무늬는 따로 붙이지 않고 면에 칠한다 */
const fltFil=(pts,rad,n=4,closed=false)=>{n=Math.max(1,Math.round(n*FLQ));const o=[],N=pts.length;for(let i=0;i<N;i++){const p=pts[i],r=p[2]===undefined?rad:p[2];if((!closed&&(i===0||i===N-1))||!r){o.push([p[0],p[1]]);continue;}const a=pts[(i-1+N)%N],b=pts[(i+1)%N],la=Math.hypot(a[0]-p[0],a[1]-p[1]),lb=Math.hypot(b[0]-p[0],b[1]-p[1]),rr=Math.min(r,la*.5,lb*.5);if(rr<1e-6){o.push([p[0],p[1]]);continue;}const A=[p[0]+(a[0]-p[0])/la*rr,p[1]+(a[1]-p[1])/la*rr],B=[p[0]+(b[0]-p[0])/lb*rr,p[1]+(b[1]-p[1])/lb*rr];for(let j=0;j<=n;j++){const t=j/n,u=1-t;o.push([u*u*A[0]+2*u*t*p[0]+t*t*B[0],u*u*A[1]+2*u*t*p[1]+t*t*B[1]]);}}return o;};
/* 면 색칠: 삼각형 무게중심(만든 자리 좌표)으로 색을 고른다 — 띠·무늬가 또렷하다 */
const fltPaint=(g,fn)=>{g=g.index?g.toNonIndexed():g;const p=g.attributes.position,n=p.count,a=new Float32Array(n*3),C=new Map();for(let i=0;i<n;i+=3){const x=(p.getX(i)+p.getX(i+1)+p.getX(i+2))/3,y=(p.getY(i)+p.getY(i+1)+p.getY(i+2))/3,z=(p.getZ(i)+p.getZ(i+1)+p.getZ(i+2))/3,s=fn(x,y,z);let c=C.get(s);if(!c)C.set(s,c=new THREE.Color(s));for(let j=0;j<3;j++){a[(i+j)*3]=c.r;a[(i+j)*3+1]=c.g;a[(i+j)*3+2]=c.b;}}g.setAttribute('color',new THREE.BufferAttribute(a,3));if(!g.attributes.uv)g.setAttribute('uv',new THREE.BufferAttribute(new Float32Array(n*2),2));return g;};
/* 면 색칠(부드럽게): 꼭짓점마다 색을 정해 사이를 섞는다 — 빵 칼집·튀김옷처럼 경계가 흐린 것 */
const fltPaintV=(g,fn)=>{const p=g.attributes.position,n=p.count,a=new Float32Array(n*3),c=new THREE.Color();for(let i=0;i<n;i++){c.set(fn(p.getX(i),p.getY(i),p.getZ(i)));a[i*3]=c.r;a[i*3+1]=c.g;a[i*3+2]=c.b;}g.setAttribute('color',new THREE.BufferAttribute(a,3));g=g.index?g.toNonIndexed():g;if(!g.attributes.uv)g.setAttribute('uv',new THREE.BufferAttribute(new Float32Array(g.attributes.position.count*2),2));return g;};
/* 민 판의 옆면이 각져 보이지 않게: 같은 자리 꼭짓점 법선을 평균(꺾인 각이 크면 그대로 둔다) */
const fltSmooth=(g,cr=.75)=>{g=g.index?g.toNonIndexed():g;const p=g.attributes.position,n=p.count,F=new Float32Array(n),N=new Float32Array(n*3),M=new Map(),a=new THREE.Vector3(),b=new THREE.Vector3(),c=new THREE.Vector3(),cc=Math.cos(cr);for(let i=0;i<n;i+=3){a.fromBufferAttribute(p,i);b.fromBufferAttribute(p,i+1);c.fromBufferAttribute(p,i+2);c.sub(b);b.sub(a);b.cross(c);const l=b.length();if(l>0)b.divideScalar(l);for(let j=0;j<3;j++){N[(i+j)*3]=b.x;N[(i+j)*3+1]=b.y;N[(i+j)*3+2]=b.z;const k=Math.round(p.getX(i+j)*2e4)+','+Math.round(p.getY(i+j)*2e4)+','+Math.round(p.getZ(i+j)*2e4);let L=M.get(k);if(!L)M.set(k,L=[]);L.push(i+j);}}const o=new Float32Array(n*3);for(const L of M.values())for(const i of L){let x=0,y=0,z=0;for(const j of L){const d=N[i*3]*N[j*3]+N[i*3+1]*N[j*3+1]+N[i*3+2]*N[j*3+2];if(d>=cc){x+=N[j*3];y+=N[j*3+1];z+=N[j*3+2];}}const l=Math.hypot(x,y,z)||1;o[i*3]=x/l;o[i*3+1]=y/l;o[i*3+2]=z/l;}g.setAttribute('normal',new THREE.BufferAttribute(o,3));return g;};
const fltXf=(g,x=0,y=0,z=0,rx=0,ry=0,rz=0)=>{g.rotateX(rx);g.rotateY(ry);g.rotateZ(rz);g.translate(x,y,z);return g;};
/* 표면 울퉁불퉁(위치로 정하는 값이라 이음매가 벌어지지 않는다) */
const fltNz=(x,y,z)=>Math.sin(x*61+y*17)*Math.sin(y*53-z*29)*.5+Math.sin(z*71+x*23+y*41)*.5;
const fltDsp=(g,fn)=>{const p=g.attributes.position;g.computeVertexNormals();const nm=g.attributes.normal;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),d=fn(x,y,z);if(d)p.setXYZ(i,x+nm.getX(i)*d,y+nm.getY(i)*d,z+nm.getZ(i)*d);}g.computeVertexNormals();return g;};
/* 옥상 조형물 면 수(2026-12-19 디테일 걷어내기 C): 조형물을 빚는 도형의 분할 수에 업종마다 정한 비율을 곱한다(1 = 예전). 옥상 위 지름 30~60cm라 가장 가까이 봐도 둘레 분할이 절반이면 충분.
   window.__FLQ0 = 시험용(모든 업종 같은 비율) */
const FLQK={grain:1,cup:1,bowl:1,bread:.75,burger:.75};let FLQ=1;/* 면에 무늬를 칠한 것(자루 줄무늬·커피잔·라면 그릇)은 그대로, 빵·버거는 3/4, 나머지 절반 */const FLQD=.5;
const flq=(n,m)=>Math.max(m,Math.round(n*FLQ));
const FQ3=(()=>{const T=THREE,O={...T};/* 모듈 객체는 고칠 수 없어 얕게 베낀다 */
 O.SphereGeometry=class extends T.SphereGeometry{constructor(r,a=32,b=16,...x){super(r,flq(a,6),flq(b,4),...x);}};
 O.CylinderGeometry=class extends T.CylinderGeometry{constructor(a,b,h,rs=32,hs=1,...x){super(a,b,h,flq(rs,6),Math.max(1,flq(hs,1)),...x);}};
 O.TorusGeometry=class extends T.TorusGeometry{constructor(r,t,rs=12,ts=48,...x){super(r,t,flq(rs,4),flq(ts,8),...x);}};
 O.LatheGeometry=class extends T.LatheGeometry{constructor(p,s=12,...x){super(p,flq(s,8),...x);}};
 O.CapsuleGeometry=class extends T.CapsuleGeometry{constructor(r,l,c=4,rs=8){super(r,l,flq(c,2),flq(rs,5));}};
 O.CircleGeometry=class extends T.CircleGeometry{constructor(r,s=32,...x){super(r,flq(s,8),...x);}};
 O.TubeGeometry=class extends T.TubeGeometry{constructor(p,ts=64,r=1,rs=8,c=false){super(p,flq(ts,4),r,flq(rs,5),c);}};
 O.ExtrudeGeometry=class extends T.ExtrudeGeometry{constructor(s,o={}){super(s,Object.assign({},o,{curveSegments:flq(o.curveSegments??12,3),bevelSegments:flq(o.bevelSegments??3,1)}));}};
 O.__T=T;return O;})();
const fltGeo=k=>{let G=FLT.geo.get(k);if(G)return G;FLQ=window.__FLQ0??FLQK[k]??FLQD;const IC=!!window.__FLTIC;/* 그림 간판용: 받침·기둥·곁들이를 빼고 업종을 나타내는 물건 하나만 */const THREE=FQ3;/* 이 안의 도형은 비율을 곱한 분할로 */const P=[],PI=Math.PI,V2=THREE.Vector2,V3=THREE.Vector3,
 RB=(w,h,d,r)=>new RoundedBoxGeometry(w,h,d,FLQ<.75?1:2,Math.min(r,w/2-1e-4,h/2-1e-4,d/2-1e-4)),SP=(r,a=14,b=10,...x)=>new THREE.SphereGeometry(r,a,b,...x),
 /* 회전체: [반지름,높이,(모서리)] 아래→위 */
 LA=(pts,seg=20,rad=.008,n=3)=>new THREE.LatheGeometry(fltFil(pts,rad,n).map(p=>new V2(Math.max(0,p[0]),p[1])),seg),
 /* 두께판: 윤곽선(xy)을 z로 민다, 가운데 정렬, 모서리 둥글게 */
 EX=(pts,depth,bev=.008,holes=null,cs=10)=>{const s=new THREE.Shape(pts.map(p=>new V2(p[0],p[1])));if(holes)for(const h of holes)s.holes.push(new THREE.Path(h.map(p=>new V2(p[0],p[1]))));const d=Math.max(1e-4,depth-2*bev),g=new THREE.ExtrudeGeometry(s,{depth:d,bevelEnabled:bev>0,bevelThickness:bev,bevelSize:bev*.85,bevelSegments:3,curveSegments:cs});g.translate(0,0,-d/2);return fltSmooth(g);},
 CI=(r,n=28,cx=0,cy=0,sy=1)=>(n=flq(n,8),Array.from({length:n},(_,i)=>[cx+Math.cos(i/n*PI*2)*r,cy+Math.sin(i/n*PI*2)*r*sy])),
 RR=(w,h,r)=>fltFil([[-w/2,-h/2],[w/2,-h/2],[w/2,h/2],[-w/2,h/2]],r,5,true),
 /* 관: 지나는 점들, 굵기 r0→r1(함수도 가능), 끝은 둥글게 막음 */
 TU=(pts,r0,r1=r0,seg=20,rs=8,cap=true)=>{seg=flq(seg,4);rs=flq(rs,5);/* 아래 굵기 바꾸기가 꼭짓점 순서(rs+1개씩)를 쓰므로 분할은 여기서 정하고 원래 관 도형으로 */const cv=new THREE.CatmullRomCurve3(pts.map(p=>new V3(...p))),R=Math.max(typeof r0==='function'?.01:r0,r1),g=new FQ3.__T.TubeGeometry(cv,seg,R,rs,false),p=g.attributes.position,c=new V3(),v=new V3(),rf=t=>typeof r0==='function'?r0(t):r0+(r1-r0)*t;for(let i=0;i<p.count;i++){const t=Math.floor(i/(rs+1))/seg;cv.getPointAt(t,c);v.fromBufferAttribute(p,i).sub(c).multiplyScalar(rf(t)/R).add(c);p.setXYZ(i,v.x,v.y,v.z);}g.computeVertexNormals();const L=[g];if(cap){for(const t of [0,1]){const r=rf(t);if(r>.0015){cv.getPointAt(t,c);L.push(SP(r,rs,8).translate(c.x,c.y,c.z));}}}return L;},
 pt=(g,c,...t)=>{if(Array.isArray(g)){for(const h of g)pt(h,c,...t);return;}P.push(typeof c==='function'?fltXf(c.v?fltPaintV(g,c):fltPaint(g,c),...t):fltPart(g,c,...t));},sm=f=>(f.v=1,f),
 /* 획: 두 점 사이 둥근 막대 윤곽선 */
 ST=(a,b,w)=>{const dx=b[0]-a[0],dy=b[1]-a[1],L=Math.hypot(dx,dy),c=Math.cos(Math.atan2(dy,dx)),s=Math.sin(Math.atan2(dy,dx));return RR(L+w,w,w*.45).map(([x,y])=>[(a[0]+b[0])/2+x*c-y*s,(a[1]+b[1])/2+x*s+y*c]);},
 /* 묶음: 만든 조각들을 한꺼번에 돌리고 옮긴다 */
 sub=(f,...t)=>{const s=P.length;f();for(let i=s;i<P.length;i++)fltXf(P[i],...t);},
 GR='#8d949c',GL='#b7bdc4',
 /* 받침: 둥근 모서리 낮은 판(옥상 y=0, 윗면 y=.04) */
 base=(w,d,c=GR)=>{if(IC)return;const g=EX(RR(w,d,Math.min(w,d)*.3),.04,.012);g.rotateX(-PI/2);pt(g,c,0,.02,0);},
 baseR=(r,c=GR,h=.04)=>IC||pt(LA([[0,0],[r,0],[r,h],[0,h]],36,.012),c),
 /* 기둥: 아래·위가 나팔처럼 벌어져 받침과 물체에 이어진다 */
 post=(x,z,y0,y1,c=GR,r=.011)=>IC||pt(LA([[0,y0],[r*2.8,y0],[r*1.15,y0+.03,.012],[r,y0+.045],[r,y1-.035],[r*1.15,y1-.02,.01],[r*2.4,y1],[0,y1]],14,.006),c,x,0,z);
 if(k==='cross'&&IC){/* 그림 간판(2026-12-19 시안 맞춤): 빨간 십자 하나(흰 테 없이, 두툼하고 둥근 모서리) */
  const cr=(a,L,r)=>fltFil([[-a,-L],[a,-L],[a,-a],[L,-a],[L,a],[a,a],[a,L],[-a,L],[-a,a],[-L,a],[-L,-a],[-a,-a]],r,4,true);pt(EX(cr(.075,.21,.035),.09,.03),'#ec4a3e',0,.22,0);}
 else if(k==='cross'){/* 병원: 둥근 모서리 흰 십자 안에 빨간 십자가 양면으로 살짝 솟음, 기둥 하나 */base(.28,.16);
  const cr=(a,L,r)=>fltFil([[-a,-L],[a,-L],[a,-a],[L,-a],[L,a],[a,a],[a,L],[-a,L],[-a,a],[-L,a],[-L,-a],[-a,-a]],r,4,true),y=.33;
  pt(EX(cr(.07,.2,.03),.06,.02),'#ffffff',0,y,0);pt(EX(cr(.043,.172,.018),.07,.006),'#e8473f',0,y,0);post(0,0,.04,y-.2,GR,.016);}
 else if(k==='tooth'){/* 치과: 통통한 어금니 하나(윤곽선 밀기·두꺼운 둥근 모서리), 뿌리가 민트 쿠션에 박힘 */baseR(.17,'#7fbfcc');IC||pt(LA([[0,.03],[.15,.03],[.13,.075],[0,.09]],36,.02),'#bfe8ef');
  const t=[[-.07,0],[-.1,.09],[-.118,.18],[-.112,.255],[-.085,.295],[-.04,.29],[0,.265],[.04,.29],[.085,.295],[.112,.255],[.118,.18],[.1,.09],[.07,0],[.045,.005],[.025,.06],[0,.075],[-.025,.06],[-.045,.005]];
  pt(EX(fltFil(t,.035,6,true),.15,.04,null,14),'#fbfdff',0,.07,0);}
 else if(k==='pill'){/* 약국: 한 덩어리 캡슐(가운데 이음 홈, 반은 빨강), 받침 기둥 둘이 감싸 받침 */base(.7,.3);const r=.12,L=.62,y=.31,cap=[];
  for(let i=0;i<=8;i++){const a=-PI/2+i/8*PI/2;cap.push([Math.cos(a)*r,-L/2+r+Math.sin(a)*r,0]);}cap.push([r,-.005,0],[r-.006,0,0],[r,.005,0]);for(let i=0;i<=8;i++){const a=i/8*PI/2;cap.push([Math.cos(a)*r,L/2-r+Math.sin(a)*r,0]);}
  pt(new THREE.LatheGeometry(cap.map(p=>new V2(Math.max(0,p[0]),p[1])),32),(x,yy)=>yy<0?'#e8473f':'#ffffff',0,y,0,0,0,PI/2);
  for(const x of [-.19,.19])post(x,0,.04,y-r*.93,GR,.02);}
 else if(k==='meat'&&IC){/* 그림 간판(2026-12-19 시안 맞춤): 티본 스테이크 — 둥근 살덩이 윗면(붉은 살·흰 마블링), 둘레 지방 테, 가운데 T자 뼈. 앞으로 기울임 */
  const ol=new THREE.SplineCurve([[-.2,-.04],[-.14,-.13],[.02,-.155],[.17,-.1],[.22,.02],[.17,.12],[.03,.15],[-.12,.13],[-.2,-.04]].map(p=>new V2(p[0],p[1]))).getPoints(40).slice(0,-1).map(p=>[p.x,p.y]),pip=(x,y,P)=>{let c=false;for(let i=0,j=P.length-1;i<P.length;j=i++){const a=P[i],b=P[j];if((a[1]>y)!==(b[1]>y)&&x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])c=!c;}return c;},inn=ol.map(p=>[p[0]*.84+.005,p[1]*.8]);
  sub(()=>{const s=EX(ol,.06,.014,null,12);s.rotateX(-PI/2);pt(s,'#f3e4cf');const f=EX(inn,.064,.01,null,12);f.rotateX(-PI/2);pt(f,(x,y,z)=>y>.03?'#9e231b':'#b23a2c',0,.003,0);/* 살(붉은 판)을 지방 테 판 위에 한 장 더 */
   for(const [a,b,w] of [[[.02,-.13],[.02,.06],.026],[[-.06,.075],[.1,.075],.03]]){const t=EX(ST(a,b,w),.064,.008);t.rotateX(-PI/2);pt(t,'#f5ecdc',0,.002,0);}},0,.15,0,.95,0,0);}/* 뼈: 세로 막대와 위쪽 가로 막대(T자) */
 else if(k==='meat'){/* 정육: 뼈와 살이 한 덩어리(회전체), 뼈 끝은 두 갈래 혹, 나무 기둥 둘이 뼈를 받침 */base(.6,.18,'#a07850');const y=.28;
  sub(()=>{pt(LA([[0,-.215],[.022,-.215],[.022,-.165],[.05,-.145,.02],[.11,-.115],[.138,-.06],[.145,0],[.138,.06],[.11,.115],[.05,.145,.02],[.022,.165],[.022,.215],[0,.215]],32,.015,5),(x,yy,z)=>Math.abs(yy)>.15?'#f6efe2':IC?'#c9553d':x>.075?'#cf6a4f':x>-.02?'#b84f3a':'#a5432f',0,0,0,0,0,0);
   for(const s of [-1,1])for(const t of [-1,1])pt(SP(.034,16,12),'#f6efe2',t*.026,s*.235,0);},0,y,0,0,0,PI/2);
  for(const s of [-1,1])post(s*.2,0,.04,y-.02,'#8a5a3a',.014);}
 else if(k==='chicken'&&IC){/* 그림 간판: 닭다리 — 매끈한 달걀꼴 살(부드러운 노릇한 색), 뼈와 끝 혹 둘, 45도로 */
  const LS=(pts,seg=64,n=48)=>new FQ3.__T.LatheGeometry(new THREE.SplineCurve(pts.map(p=>new V2(p[0],p[1]))).getPoints(n).map(p=>new V2(Math.max(0,p.x),p.y)),seg);
  sub(()=>{pt(LS([[0,0],[.075,.008],[.122,.05],[.135,.11],[.12,.17],[.085,.225],[.05,.262],[.032,.282],[0,.29]]),sm((x,y,z)=>{const c=new THREE.Color('#a8501c').lerp(new THREE.Color('#e48a3a'),Math.max(0,Math.min(1,.2+y/.24+x*1.2)));return '#'+c.getHexString();}));
   pt(new THREE.CylinderGeometry(.021,.021,.14,32),'#f6efe2',0,.34,0);for(const s of [-1,1])pt(SP(.03,32,24),'#f6efe2',s*.022,.415,0);},.1,.045,0,0,0,PI/4);}
 else if(k==='chicken'){/* 치킨(2026-12-16 3차): 통닭 대신 큰 닭다리 하나를 45도로 비스듬히 세움 — 둥근 살 쪽이 옥상에 닿고 뼈 끝(두 갈래 마디)이 위. 살은 노릇한 튀김 결(울퉁불퉁)·구운 얼룩, 살 끝은 뼈를 감싸며 오므라듦 */
  const rc=IC?sm((x,y,z)=>{const c=new THREE.Color('#b8642a').lerp(new THREE.Color('#eaa94e'),Math.max(0,Math.min(1,.25+y/.28)));return '#'+c.getHexString();}):sm((x,y,z)=>{const n=fltNz(x*3+.7,y*3,z*3)*.5+.5,sp=Math.max(0,fltNz(x*6,y*6+3,z*6)-.35)*.5,h=Math.min(1,y/.3);const c=new THREE.Color('#a4531c').lerp(new THREE.Color('#e8a64c'),Math.max(0,Math.min(1,.35+n*.5+h*.15-sp)));return '#'+c.getHexString();});
  sub(()=>{const g=LA([[0,0],[.055,.006],[.092,.03],[.114,.068],[.122,.112],[.116,.158],[.098,.2],[.072,.238],[.05,.266],[.036,.288],[.03,.3,0]],48,.012,8);if(!IC)fltDsp(g,(x,y,z)=>y<.29?.0015*fltNz(x*4,y*4,z*4):0);pt(g,rc);/* 그림 간판: 튀김 결 없이 매끈하게 */
   pt(LA([[0,.27],[.022,.27],[.02,.33],[.021,.39],[.026,.405],[0,.41]],20,.006,3),'#f3ead8');for(const s of [-1,1])pt(SP(.03,16,12).scale(1,.85,.9),'#f3ead8',s*.022,.415,0);},.13,.045,0,0,0,PI/4);}
else if(k==='burger'){/* 버거: 층마다 회전체(둥근 가장자리), 치즈는 모서리가 처지고 양상추는 물결 */baseR(.2,'#d6dbe0',.03);const b=.03;
  pt(LA([[0,b],[.15,b],[.158,b+.02],[.15,b+.045],[0,b+.045]],32,.012),'#e0a24f');
  {const g=LA([[0,b+.04],[.163,b+.04],[.168,b+.062],[.16,b+.085],[0,b+.085]],32,.012);fltDsp(g,(x,y,z)=>.004*fltNz(x*2,y*2,z*2));pt(g,'#6b3f26');}
  if(IC)pt(LA([[0,b+.086],[.172,b+.086],[.175,b+.092],[.17,b+.097],[0,b+.097]],48,.003),'#ffc83d');/* 그림 간판: 치즈는 패티 위 얇은 층(삐져나온 모서리 없이) */
  if(!IC){const g=new THREE.BoxGeometry(.27,.01,.27,14,1,14),p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i),d=Math.max(Math.abs(x),Math.abs(z));p.setY(i,p.getY(i)-Math.max(0,Math.hypot(x,z)-.14)*.9-Math.max(0,d-.12)*.15);}g.computeVertexNormals();pt(g,'#ffc83d',0,b+.09,0,0,PI/4,0);}
  {const g=new THREE.CylinderGeometry(.176,.17,.014,48,1),p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i),a=Math.atan2(z,x),r=Math.hypot(x,z);if(r>.1){const s=1+.06*Math.sin(a*9)*(r/.176);p.setXYZ(i,x*s,p.getY(i)+.008*Math.sin(a*9+1)*(r/.176),z*s);}}g.computeVertexNormals();pt(g,'#6cbf57',0,b+.1,0);}
  pt(LA([[0,b+.104],[.15,b+.104],[.152,b+.126],[0,b+.126]],32,.008),'#e0453c');
  const top=[[0,b+.124],[.158,b+.124],[.166,b+.145],[.15,b+.2],[.1,b+.245],[0,b+.262]];pt(LA(top,40,.02,5),(x,y)=>y>b+.2?'#eaa24a':'#e6a84f');
  for(let i=0;i<11;i++){const a=i*2.4,r=.02+.11*Math.sqrt((i+.5)/11),h=b+.124+.138*Math.sqrt(Math.max(0,1-(r/.165)**2));pt(SP(.01,8,6).scale(1.7,.55,1),'#fff6dd',Math.cos(a)*r,h,Math.sin(a)*r,0,-a,0);}
  if(!IC){pt(TU([[.02,b+.2,.01],[.022,b+.36,.012]],.004,.004,4,6),'#d9b48a');pt(EX(fltFil([[0,0],[.06,.008],[.06,.04],[0,.042]],.004,2,true),.004,0),'#e0453c',.024,b+.31,.012);}}
 else if(k==='icecream'){/* 아이스크림: 와플 무늬 콘(면에 칠함), 녹아 흘러내리는 두 덩이, 체리 — 콘 끝이 받침 컵에 꽂힘 */baseR(.13);post(0,0,.04,.1,GR,.02);
  IC||pt(LA([[0,.09],[.03,.09],[.055,.12],[.06,.14],[.04,.142],[0,.142]],28,.008),GL);
  pt(LA([[0,.1],[.012,.1],[.1,.36],[.112,.365],[.11,.385],[0,.385]],36,.006),(x,y,z)=>{if(y>.358)return '#e6b06a';const a=Math.atan2(x,z)*5/PI,u=a+y*24,v=a-y*24;return (u-Math.floor(u)<.16||v-Math.floor(v)<.16)?'#b9843f':'#dca562';});
  const sc=(y0,R,H,c,ph)=>{const g=LA([[0,y0],[R*.95,y0],[R*1.04,y0+.018],[R,y0+H*.35],[R*.82,y0+H*.72],[R*.45,y0+H*.95],[0,y0+H]],32,.015,4),p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),a=Math.atan2(z,x),w=Math.min(1,Math.max(0,(y0+.04-y)/.04));const dr=Math.pow(Math.max(0,Math.sin(a*5+ph)),6)*.05*w;p.setY(i,y-dr+.003*fltNz(x*3,y*3,z*3));}g.computeVertexNormals();pt(g,c);};
  sc(.375,.112,.14,'#f7a8c4',0);sc(.488,.094,.12,'#a6e3cc',1.7);
  for(let i=0;i<9;i++){const a=i*2.3,r=.03+.045*((i*.41)%1),h=.488+.12*Math.sqrt(Math.max(0,1-(r/.094)**2))-.002;pt(new THREE.CapsuleGeometry(.0045,.014,3,6),['#e0453c','#ffd54f','#3e7fd6','#ffffff'][i%4],Math.cos(a)*r,h,Math.sin(a)*r,PI/2,a,0);}
  pt(SP(.026,16,12),'#d8333a',0,.628,0);pt(TU([[0,.648,0],[.01,.67,0],[.028,.69,0]],.003,.0025,8,5),'#4f8f3f');}
 else if(k==='cup'){/* 카페: 받침접시·컵(띠)·라떼아트(하트를 커피면에 칠함), 손잡이는 컵 벽에서 나와 다시 들어감, 김 */
  pt(LA([[0,0],[.19,0],[.215,.018,.01],[.205,.026],[.13,.018],[0,.02]],32,.006),'#ffffff');
  const hp=(x,z)=>{const u=x/.06,v=(-z+.01)/.06;return (u*u+v*v-1)**3-u*u*v*v*v<0;};
  pt(LA([[0,.018],[.085,.018],[.095,.034],[.12,.17],[.14,.238],[.133,.244],[.118,.226],[.1,.225,0],[.08,.225,0],[.06,.225,0],[.04,.225,0],[.02,.225,0],[0,.225]],32,.008),(x,y,z)=>{const r=Math.hypot(x,z);if(y>.22&&r<.119)return IC?'#5a3520':hp(x,z)?'#f5ead8':'#9a6438';return !IC&&y>.085&&y<.165?'#3e7f6e':'#ffffff';});
  pt(TU([[.112,.195,0],[.17,.205,0],[.196,.155,0],[.17,.1,0],[.1,.085,0]],.016,.016,24,10,false),'#ffffff');
  IC||pt(TU([[0,.25,0],[.025,.3,0],[-.015,.35,0],[.015,.4,0]],.013,.004,24,8),'#eef3f7');}
 else if(k==='milk'){/* 우유: 집 모양 단면을 민 한 덩어리 우유팩(파란 띠·물방울은 칠함), 위 접합 날개 */base(.26,.26);const w=.17,h=.24,b=.04;
  pt(new THREE.BoxGeometry(w,h,w,16,32,16),(x,y,z)=>{const yy=y+h/2,fr=z>w/2-.001;if(yy<.06)return '#3e7fd6';if(yy<.068)return '#ffffff';if(fr){const dy=yy-.115;if(dy<.02&&Math.hypot(x,dy)<.026||dy>=.0&&dy<.05&&Math.abs(x)<.026*(1-dy/.05))return '#3e7fd6';if(yy>.19&&yy<.2&&Math.abs(x)<.055)return '#9fc3ee';}return '#ffffff';},0,b+h/2,0);
  pt(EX([[-w/2,0],[w/2,0],[0,.07]],w,0),'#ffffff',0,b+h,0);pt(new THREE.BoxGeometry(w+.003,.012,w+.003),'#3e7fd6',0,b+h-.006,0);
  pt(RB(.014,.04,w+.004,.006),'#f1f5f9',0,b+h+.08,0);}
 else if(k==='bread'&&IC){/* 그림 간판(2026-12-19 사용자 레퍼런스 2차): 식빵 한 덩이 — 단면(아래는 곧고 위는 버섯처럼 넓고 둥근 머리)을 길게 밀고, 머리 위를 홈 셋으로 눌러 둥근 마디 넷. 앞 단면은 연한 속살에 껍질 테두리 */
  const L=.36,pr=[[-.11,0],[.11,0],[.11,.185],[.138,.215,.03],[.132,.272,.05],[.075,.312,.045],[0,.318],[-.075,.312,.045],[-.132,.272,.05],[-.138,.215,.03],[-.11,.185]],pip=(x,y)=>{let c=false;for(let i=0,j=pr.length-1;i<pr.length;j=i++){const a=pr[i],b=pr[j];if((a[1]>y)!==(b[1]>y)&&x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])c=!c;}return c;};
  const sh=new THREE.Shape(fltFil(pr,.012,6,true).map(p=>new V2(p[0],p[1]))),gx=new FQ3.__T.ExtrudeGeometry(sh,{depth:L,steps:48,bevelEnabled:true,bevelThickness:.012,bevelSize:.01,bevelSegments:3,curveSegments:10});gx.translate(0,0,-L/2);
  {const p=gx.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i);if(y<.19)continue;let q=0;for(const zg of [-L/4,0,L/4])q+=Math.exp(-(((z-zg)/.017)**2));const w=Math.min(1,(y-.19)/.06);p.setY(i,y-(y-.19)*.3*q*w);p.setX(i,x*(1-.05*q*w));}}
  const gb=fltSmooth(gx,.9);sub(()=>{pt(gb,(x,y,z)=>y>.2&&z<L/2+.004?'#c9762f':'#dc8d3c');const cp=new THREE.ShapeGeometry(new THREE.Shape(fltFil(pr.map(p=>[p[0]*.86,(p[1]-.16)*.86+.16,p[2]]),.01,6,true).map(p=>new V2(p[0],p[1]))),12);pt(cp,'#f7e4b8',0,0,L/2+.0128);},0,0,0,0,-.75,0);/* 단면 속살은 앞에 한 장 덧대어(껍질 테두리가 고르게 남게) */}
 else if(k==='bread'){/* 빵집: 테두리 있는 나무 쟁반, 칼집 낸 둥근 빵·사선 칼집 바게트·마디진 크루아상 */
  if(!IC){const g=EX(RR(.46,.3,.05),.02,.006);g.rotateX(-PI/2);pt(g,'#b98a5a',0,.01,0);const r=EX(RR(.46,.3,.05),.035,.005,[RR(.42,.26,.035)]);r.rotateX(-PI/2);pt(r,'#9a6e42',0,.0175,0);}
  if(!IC){const g=LA([[0,.02],[.1,.02],[.118,.05],[.11,.1],[.065,.14],[0,.15]],48,.02,6);fltDsp(g,(x,y,z)=>{if(y<.08)return 0;let d=0;for(const c of [-.045,0,.045])d+=Math.exp(-(((x-c)/.009)**2));return -.012*d;});g.scale(1.2,1,1);pt(g,sm((x,y,z)=>{if(y>.085){for(const c of [-.054,0,.054])if(Math.abs(x-c)<.009)return '#f0d29a';return '#b9762f';}return '#c98a45';}),-.09,0,-.03);}
  {const g=LA([[0,-.19],[.02,-.18],[.038,-.14],[.042,-.1],[.042,-.05],[.042,0],[.042,.05],[.042,.1],[.038,.14],[.02,.18],[0,.19]],32,.02,6);g.rotateZ(PI/2);if(IC){g.scale(1.5,1.5,1.5);pt(g,sm((x,y,z)=>y>.02&&((x*7-z*5)%1+1)%1<.28?'#f3d9a3':'#d39a4f'),0,.1,0,-.35,0,.45);}else pt(g,sm((x,y,z)=>y>.02&&((x*7-z*5)%1+1)%1<.28?'#f3d9a3':'#d39a4f'),.08,.064,.05,0,.4,0);}/* 그림 간판: 큰 바게트 하나를 비스듬히 */
  if(!IC){const n=30,pts=[];for(let i=0;i<=8;i++){const a=PI*.15+i/8*PI*.7;pts.push([Math.cos(a)*.08,0,-Math.sin(a)*.065]);}const L=TU(pts,t=>.008+.036*Math.pow(Math.sin(PI*t),.7)*(1+.13*Math.cos(t*PI*10)),.03,n,10);L[0].scale(1,.85,1);pt(L,'#d08b3d',.14,.06,.0);}}
 else if(k==='grain'){/* 방앗간: 불룩한 쌀자루(입구 주름·묶은 끈·쌀이 보임, 상표는 칠함), 앞에 나무 되 */base(.38,.32,'#b98a5a');
  {const g=LA([[0,.04],[.1,.04],[.135,.08],[.141,.1],[.144,.115],[.145,.13],[.145,.145],[.144,.16],[.141,.175],[.138,.19],[.133,.205],[.13,.22],[.122,.235],[.085,.29],[.045,.318],[.046,.332],[.07,.36],[.088,.392],[.08,.398],[.06,.386],[.03,.38],[0,.379]],40,.006,2),p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),a=Math.atan2(z,x),w=y>.26&&y<.39?Math.sin((y-.26)/.13*PI):0,s=1+.09*Math.sin(a*9)*w;p.setXYZ(i,x*s,y,z*s*.86);}g.computeVertexNormals();
   pt(g,(x,y,z)=>{if(y>.37&&Math.hypot(x,z/.86)<.075)return '#fbf7ec';const a=Math.atan2(x,z);if(Math.abs(a)<.5&&y>.112&&y<.208)return y>.142&&y<.158?'#ffffff':'#3e7fd6';return '#eadcc0';},-.04,0,-.02);}
  pt(new THREE.TorusGeometry(.05,.011,8,24),'#8a5a3a',-.04,.322,-.02,PI/2);
  if(!IC){const r=EX(RR(.09,.09,.014),.055,.004,[RR(.072,.072,.008)]);r.rotateX(-PI/2);pt(r,'#a0703f',.12,.0675,.09);pt(RB(.09,.012,.09,.006),'#8a5a3a',.12,.046,.09);pt(LA([[0,.05],[.04,.05],[.03,.085],[0,.098]],20,.01),'#fbf7ec',.12,0,.09);}}
 else if(k==='pencil'){/* 학원·문구: 깎은 육각 연필 — 육각 몸통(면마다 명암), 깎은 나무 원뿔 끝에 뚜렷한 흑연심, 금속 띠(홈)·둥근 지우개 */base(.56,.16);const y=.2,r=.056,ri=r*.866;
  sub(()=>{pt(new THREE.CylinderGeometry(r,r,.4,6,1),(x,yy,z)=>Math.abs(yy)>.199?'#f2d3a0':(Math.floor((Math.atan2(x,z)+PI)/(PI/3))%2?'#ffc83d':'#f2b02a'));
   pt(LA([[ri,.199],[ri*.98,.205],[.03,.262],[.018,.296],[.0175,.3,0],[.006,.335],[0,.342]],28,.004,3),(x,yy)=>yy>.298?'#2f343b':'#f2d3a0');
   pt(LA([[0,-.3],[.035,-.298],[.05,-.285],[.053,-.262],[.059,-.258,0],[.059,-.248,0],[.055,-.244,0],[.059,-.24,0],[.059,-.222,0],[.055,-.218,0],[.059,-.214,0],[.059,-.198,0],[.05,-.196],[0,-.196]],28,.006,3),(x,yy)=>yy<-.26?'#f48fb1':'#c9cfd6');
  },0,y,0,0,0,-PI/2);for(const x of [-.17,.15])post(x,0,.04,y-ri,GR,.013);}
 else if(k==='tv'){/* TV: 나무 상자 TV, 다리 넷은 몸통 아래에서 비스듬히 뻗음, 볼록 화면·다이얼·안테나 */base(.38,.26);for(const x of [-.12,.12])for(const z of [-.07,.07])pt(TU([[x*.8,.1,z*.8],[x*1.05,.04,z*1.05]],.011,.008,4,8),'#6b4226');
  pt(RB(.34,.25,.22,.04),'#c98a45',0,.2,0);pt(RB(.26,.2,.02,.03),'#2b2f36',-.03,.2,.105);{const g=SP(.16,28,16,0,PI*2,0,PI/2);g.scale(.72,.1,.55);g.rotateX(PI/2);pt(g,'#7cc0e0',-.03,.2,.113);}
  pt(RB(.06,.18,.01,.004),'#a06a32',.13,.2,.108);for(const yy of [.255,.195])pt(LA([[0,0],[.019,0],[.019,.012],[.014,.02],[0,.02]],16,.004),'#2b2f36',.13,yy,.112,PI/2);for(let i=0;i<4;i++)pt(RB(.04,.004,.004,.001),'#2b2f36',.13,.13+i*.008,.114);
  pt(SP(.028,16,10,0,PI*2,0,PI/2),'#3a3f47',0,.324,0);for(const s of [-1,1])pt(TU([[s*.01,.335,0],[s*.09,.48,0]],.005,.003,6,6),'#9aa4ae'),pt(SP(.009,10,8),'#c9cfd6',s*.09,.48,0);}
 else if(k==='fist'){/* 태권도: 옷걸이에 건 도복(소매까지 한 덩어리로 민 윤곽선, 검은 V깃은 납작한 띠)과 허리를 감은 검은 띠·매듭·늘어진 끝(금줄) */base(.36,.2);post(0,-.06,.04,.42,GR,.01);
  if(!IC){pt(TU([[0,.42,-.06],[0,.45,-.03],[.022,.47,-.03],[.03,.445,-.03],[0,.42,-.03]],.006,.006,16,6,false),GR);pt(TU([[-.14,.385,-.01],[-.06,.41,-.01],[0,.425,-.01],[.06,.41,-.01],[.14,.385,-.01]],.008,.008,16,6),'#c9cfd6');pt(TU([[0,.425,-.01],[0,.425,-.06]],.008,.008,2,6,false),'#c9cfd6');}
  const sh=[[-.035,.405],[-.13,.385],[-.22,.25,.03],[-.19,.225],[-.12,.3],[-.115,.08,.02],[.115,.08,.02],[.12,.3],[.19,.225],[.22,.25,.03],[.13,.385],[.035,.405],[0,.36]];
  pt(EX(fltFil(sh,.025,4,true),.09,.028,null,10),'#f8f9fa',0,0,-.01);for(const s of [-1,1])pt(EX(ST([s*.046,.398],[s*.004,.25],.026),.012,.004),'#1f2329',0,0,.03+(s>0?.002:0));
  pt(RB(.3,.036,.15,.016),'#1f2329',0,.205,-.01);pt(RB(.05,.044,.03,.012),'#1f2329',0,.205,.068);for(const s of [-1,1]){const L=TU([[s*.008,.2,.072],[s*.025,.15,.078],[s*.04,.09,.08]],.013,.011,10,8);pt(L,(x,y)=>y<.115&&y>.1?'#e9b82e':'#1f2329');}}
 else if(k==='scissors'&&IC){/* 그림 간판(2026-12-19): 미용 가위 — 길고 가는 두 날이 나사에서 엇갈려 살짝 벌어지고(날 끝이 위), 아래로 짧은 목과 손가락 고리 둘(하나는 둥글고 하나는 길쭉, 새끼손가락 걸이) */
  const half=(s,oval)=>{/* 날: 안쪽 날은 곧고 바깥은 둥글게 가늘어짐 */pt(EX(fltFil([[0,-.006],[s*.026,0,.01],[s*.022,.12],[s*.012,.26],[s*.002,.33],[0,.33],[-s*.003,.2],[-s*.004,0]],.004,3,true),.01,.003),'#dfe4ea');
   pt(EX(fltFil([[-s*.008,.004],[s*.012,.004],[s*.02,-.07],[s*.034,-.11],[s*.006,-.11],[-s*.006,-.07]],.006,3,true),.012,.003),'#c9cfd6');
   const cx=s*.03,cy=oval?-.16:-.15,ry=oval?1.35:1;pt(EX(CI(.05,40,cx,cy,ry),.02,.008,[CI(.033,36,cx,cy,ry*1.05)]),'#e0453c');
   if(oval)pt(EX(ST([cx+s*.03,cy-.06],[cx+s*.075,cy-.105],.018),.016,.005),'#e0453c');/* 새끼손가락 걸이 */};
  for(const s of [1,-1])sub(()=>half(s,s<0),0,.2,s*.007,0,0,s*.16);
  pt(LA([[0,-.016],[.013,-.016],[.017,-.008],[.017,.008],[.013,.016],[0,.016]],24,.004).rotateX(PI/2),'#9aa4ae',0,.2,0);}
 else if(k==='scissors'){/* 미용실: 벌린 가위를 가로로 눕혀 세움(날 끝이 옆을 향함) — 날+몸통은 한 판, 손잡이 고리는 몸통을 감싼 빨간 고리, 가운데 나사, 기둥이 나사로 받침 */base(.46,.2);const yp=.24;
  sub(()=>{for(const s of [-1,1])sub(()=>{pt(EX(fltFil(IC?[[.004,.25,.003],[-.014,.02],[-.012,-.085],[.012,-.085],[.016,.02],[.016,.11]]:[[.004,.25,.003],[-.013,.02],[-.016,-.025],[.012,-.08],[.035,-.108],[.05,-.092],[.026,-.045],[.022,.01],[.016,.11]],.006,3,true),.012,.003),'#d8dde3');pt(EX(CI(.046,28,IC?0:.052,-.13,.86),.022,.008,[CI(.03,24,IC?0:.052,-.13,.8)]),'#e0453c');/* 그림 간판: 날·몸통·손잡이 고리가 한 줄로 */},0,0,s*.009,0,s<0?PI:0,s*.3);
   pt(LA([[0,-.024],[.014,-.024],[.019,-.014],[.019,.014],[.014,.024],[0,.024]],18,.004).rotateX(PI/2),'#9aa4ae');
  },0,yp,0,0,0,-PI/2);post(0,-.03,.04,yp-.002,GR,.012);IC||pt(TU([[0,yp,-.03],[0,yp,-.004]],.012,.012,2,8,false),GR);}
 else if(k==='pole'){/* 미용실 벽 장식(작게): 벽판·팔 둘, 위아래 크롬 머리(회전체) — 줄무늬 통은 poleS */const z0=-.05;pt(RB(.05,.2,.01,.004),'#c9cfd6',0,.1,z0);for(const y of [.035,.165])pt(TU([[0,y,z0],[0,y,-.004]],.006,.006,2,6,false),'#c9cfd6');
  pt(LA([[0,0],[.016,0],[.026,.012],[.028,.028],[0,.028]],20,.004),'#d8dde3');pt(LA([[0,.172],[.028,.172],[.027,.18],[.018,.198],[.006,.208],[0,.21]],20,.004),'#d8dde3');}
 else if(k==='poleS'){/* 줄무늬 통: 빨강·흰·파랑 나선(면마다 색) — 셰이더로 돈다 */const g=new THREE.CylinderGeometry(.022,.022,.144,32,18).toNonIndexed();g.translate(0,.1,0);P.push(fltPaint(g,(x,y,z)=>['#e0453c','#ffffff','#3e7fd6','#ffffff'][Math.floor(((((Math.atan2(z,x)/(PI*2)+.5)+y/.144*2)%1)+1)%1*4)]));}
 else if(k==='bowl'){/* 분식·식당: 굽 달린 라멘 그릇(테 무늬는 칠함), 물결치는 면, 반숙 달걀·차슈·나루토·휜 김·파, 테에 걸친 젓가락 */base(.4,.4,'#8a5a3a');const yr=.22;
  pt(LA([[0,.04],[.07,.04],[.08,.05],[.075,.065],[.12,.09],[.16,.15],[.175,yr],[.168,yr+.006],[.155,yr-.02],[.15,yr-.02,0],[.1,yr-.02,0],[.05,yr-.02,0],[0,yr-.02]],32,.008),(x,y,z)=>{if(y>yr-.025&&Math.hypot(x,z)<.156)return '#e9b45a';const a=Math.atan2(z,x)*6/PI;return y>.17&&y<.205&&Math.hypot(x,z)>.16&&((a%1)+1)%1<.5?'#ffffff':'#e0453c';});
  for(let i=0;i<5;i++){const pts=[];for(let j=0;j<=10;j++){const t=j/10;pts.push([-.13+t*.26,yr-.018+.004*Math.sin(t*PI*6+i),-.06+i*.025+.012*Math.sin(t*PI*4+i*1.3)]);}pt(TU(pts,.006,.006,16,5),'#f3d27a');}
  {const g=LA([[0,0],[.04,0],[.045,.012],[.036,.026],[0,.032]],20,.008);g.scale(1,1,1.3);pt(g,(x,y,z)=>y>.0&&Math.hypot(x,z/1.3)<.022&&y<.012?'#ffb02e':'#ffffff',.06,yr-.022,.05,0,.4,0);pt(new THREE.CircleGeometry(.021,16),'#ffb02e',.06,yr-.009,.05,-PI/2,.4,0);}
  pt(LA([[0,0],[.05,0],[.052,.008],[.05,.016],[0,.016]],24,.005),(x,y,z)=>{const r=Math.hypot(x,z);return y>.014&&r>.026&&r<.034?'#a8673e':'#d9a27a';},-.055,yr-.024,.06,.18);
  pt(LA([[0,0],[.03,0],[.032,.006],[.03,.012],[0,.012]],24,.004),(x,y,z)=>{const r=Math.hypot(x,z),a=Math.atan2(z,x);return y>.011&&(((r*90-a/PI*1.5)%1)+1)%1<.4&&r<.028?'#f48fb1':'#ffffff';},.075,yr-.02,-.055);
  {const g=new THREE.BoxGeometry(.075,IC?.062:.1,.004,4,8,1),p=g.attributes.position;/* 그림 간판: 김을 짧게 */for(let i=0;i<p.count;i++){const yy=p.getY(i);p.setZ(i,p.getZ(i)+.03*Math.pow(Math.max(0,-yy)/.05,2));}g.computeVertexNormals();pt(g,'#2f4a33',-.03,yr+.03,-.12,-.35);}
  for(let i=0;i<7;i++)pt(LA([[.004,0],[.01,0],[.01,.006],[.004,.006]],10,.001),'#6cbf57',-.09+(i%3)*.02,yr-.02,(i>>1)*.02-.035);
  for(const z of [-.015,.015])pt(TU([[-.24,yr+.012,z+.03],[.22,yr+.012,z+.02]],.0075,.004,4,8),'#b9843f');}
 else if(k==='lotus'){/* 요가·절: 물 담은 접시, 갈라진 연잎, 끝이 뾰족하고 오목한 꽃잎 세 겹, 노란 꽃술 */baseR(.19,'#8fb7a8');IC||pt(LA([[0,.04],[.17,.04],[.178,.075],[.17,.08],[.16,.068],[0,.068]],32,.008),(x,y,z)=>y>.066&&Math.hypot(x,z)<.162?'#7fc4ec':'#d6dde3');
  IC?pt(new THREE.CylinderGeometry(.14,.14,.008,32,1,false,PI/2+.3,PI*2-.6),'#4caf6a',0,.074,0):pt(new THREE.CylinderGeometry(.13,.13,.008,32,1,false,.3,PI*2-.6),'#4caf6a',.035,.074,.03);/* 그림 간판: 잎을 꽃 밑 가운데로, 갈라진 곳은 뒤로 */
  const pet=(len,wd)=>{const g=SP(.5,10,8);const p=g.attributes.position;for(let i=0;i<p.count;i++){let x=p.getX(i),y=p.getY(i)+.5,z=p.getZ(i);const t=y;x*=wd*(1-Math.pow(t,1.6)*.85)*2;z=z*wd*.5-(x*x)*2.2;p.setXYZ(i,x,t*len,z);}g.computeVertexNormals();return g;};
  for(const [n,r,tilt,len,wd,c,y,o] of [[10,.04,1.05,.1,.05,'#f7c2d6',.08,0],[8,.025,.65,.095,.045,'#f48fb1',.085,.3],[6,.012,.3,.085,.04,'#ec6fa1',.09,0]])for(let i=0;i<n;i++){const g=pet(len,wd);g.rotateX(tilt);g.translate(0,0,r);g.rotateY(i/n*PI*2+o);g.translate(0,y,0);pt(g,c);}
  pt(LA([[0,.09],[.03,.09],[.032,.115],[.026,.122],[0,.12]],20,.006),(x,y,z)=>y>.119?'#f5d76e':'#e8c34a');}
 else if(k==='ball8'){/* 당구: 고리 받침 위 8번 공(흰 원은 공 표면을 감싼 얇은 덮개), 옆 공 둘·굵기가 줄어드는 큐 */base(.4,.3,'#2f7a4a');if(!IC){pt(RB(.36,.006,.26,.003),'#3d9a5e',0,.043,0);pt(LA([[0,.04],[.07,.04],[.06,.07],[.045,.08],[0,.08]],24,.008),'#c9cfd6',-.04,0,0);}
  const r8=.14,d8=(x,y,z)=>{const L=Math.hypot(x,y,z);return [x/L,y/L,z/L];};sub(()=>{pt(SP(r8,48,36),'#1f2329');pt(SP(r8+.0015,48,12,0,PI*2,0,.5),'#ffffff',0,0,0,PI/2);for(const [y,r] of [[.022,.017],[-.017,.021]]){const g=new THREE.TorusGeometry(r,.0065,8,24);g.scale(1,1,.4);pt(g,'#1f2329',0,y,r8+.0005-Math.abs(y)*Math.abs(y)*3.5);}},-.04,.215,0,-.25,.3,0);
  if(!IC){for(const [x,z,c] of [[.12,.01,'#e0453c'],[.13,-.09,'#ffd54f']])pt(SP(.045,28,20),c,x,.091,z);pt(LA([[0,0],[.016,0],[.017,.008],[.0165,.02],[.016,.12],[.0158,.122],[.0158,.138],[.015,.14],[.012,.37],[.0085,.405],[.0082,.406],[.0082,.418],[.0078,.42],[.0075,.427],[0,.43]],20,.002,2),(x,y)=>y<.012?'#2b2f36':y<.12?(Math.floor(y*90)%2?'#1f2329':'#3a3f47'):y<.14?'#c9cfd6':y<.19?'#6b4226':y<.405?'#e8c896':y<.419?'#ffffff':'#3e7fd6',.2,.063,.11,0,-.2,PI/2);pt(RB(.032,.032,.032,.006),'#3e7fd6',-.15,.062,.1);pt(new THREE.CircleGeometry(.011,16),'#9fc3ee',-.15,.0785,.1,-PI/2);}}
 else if(k==='won'&&IC){/* 그림 간판: 돈주머니 — 매끈한 자루, 끈으로 묶은 목, 매끈하게 벌어진 주둥이, 앞면 ₩ */
  const LS=(pts,seg=64,n=48)=>new FQ3.__T.LatheGeometry(new THREE.SplineCurve(pts.map(p=>new V2(p[0],p[1]))).getPoints(n).map(p=>new V2(Math.max(0,p.x),p.y)),seg),bag=sm((x,y,z)=>{const c=new THREE.Color('#a8622a').lerp(new THREE.Color('#dc9c52'),Math.max(0,Math.min(1,y/.34)));return '#'+c.getHexString();});
  pt(LS([[0,0],[.12,.006],[.19,.05],[.212,.12],[.195,.195],[.14,.248],[.08,.278],[.058,.292],[0,.292]]),bag);pt(LS([[0,.29],[.055,.29],[.068,.315],[.1,.345],[.125,.37],[.118,.38],[.09,.37],[0,.362]]),bag);
  pt(new FQ3.__T.TorusGeometry(.063,.016,24,64),'#5a3018',0,.29,0,PI/2);
  for(const [a,b] of [[[-.062,.062],[-.034,-.06]],[[-.034,-.06],[0,.03]],[[0,.03],[.034,-.06]],[[.034,-.06],[.062,.062]]])pt(EX(ST(a,b,.019),.018,.004),'#f8d24a',0,.155,.218);for(const dy of [.0,-.03])pt(EX(RR(.17,.016,.007),.018,.003),'#f8d24a',0,.155+dy,.218);}/* ₩은 자루 가운데 높이로 */
 else if(k==='won'){/* 은행(2026-12-16): 돈주머니 — 통통한 갈색 자루(회전체), 굵은 끈으로 졸라맨 목 위로 주름진 천이 벌어지고 금화가 삐져나옴, 앞면에 금색 ₩, 끈 매듭 꼬리 둘 */
  {const g=LA([[0,0],[.1,.004],[.165,.03],[.2,.08],[.207,.13],[.192,.18],[.152,.225],[.1,.256],[.066,.275],[.058,.288],[.06,.3],[.085,.322],[.11,.346],[.116,.36],[.098,.372],[.05,.368],[0,.362]],40,.006,3),p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),a=Math.atan2(z,x);let s=1;if(y>.29)s+=.13*Math.sin(a*9)*Math.min(1,(y-.29)/.06);else if(y>.2&&!IC)s+=.035*Math.sin(a*7+1)*Math.min(1,(y-.2)/.06);p.setX(i,x*s);p.setZ(i,z*s);}g.computeVertexNormals();if(!IC)fltDsp(g,(x,y,z)=>.003*fltNz(x*2,y*2,z*2));
   pt(g,sm((x,y,z)=>{const n=IC?.5:fltNz(x*3,y*3,z*3)*.5+.5,c=new THREE.Color('#9a5a26').lerp(new THREE.Color('#d9984f'),Math.min(1,Math.max(0,y/.3))*.7+n*.3);return '#'+c.getHexString();}));}
  pt(new THREE.TorusGeometry(.063,.016,10,32),'#5a3018',0,.287,0,PI/2);pt(SP(.022,12,10),'#5a3018',0,.285,.07);/* 벌어진 주둥이로 삐져나온 금화 셋 */for(const [x,y,z,rx,rz] of [[-.035,.37,.0,.5,.3],[.03,.375,-.02,-.4,-.35],[.0,.385,.03,.9,.05]])pt(LA([[0,-.007],[.044,-.007],[.047,0],[.044,.007],[0,.007]],24,.003),'#f2c23a',x,y,z,rx,0,rz);
  for(const s of [-1,1])pt(TU([[s*.006,.282,.074],[s*.024,.25,.094],[s*.034,.212,.104]],.011,.009,12,8),'#5a3018');
  for(const [a,b] of [[[-.062,.062],[-.034,-.06]],[[-.034,-.06],[0,.03]],[[0,.03],[.034,-.06]],[[.034,-.06],[.062,.062]]])pt(EX(ST(a,b,.019),.018,.004),'#f2c23a',0,.13,.198);for(const dy of [.0,-.03])pt(EX(RR(.17,.016,.007),.018,.003),'#f2c23a',0,.13+dy,.198);}
 else if(k==='pc'&&IC){/* 그림 간판(2026-12-19 사용자 레퍼런스): 노트북 — 회색 본체(검은 키보드·터치패드), 뒤로 젖힌 화면(검은 유리·회색 테두리), 비스듬히 */
  sub(()=>{pt(RB(.42,.024,.28,.012),'#b9bec5',0,.012,0);for(let r=0;r<4;r++)for(let c=0;c<10;c++)pt(RB(.03,.006,.028,.004),'#2b2f36',-.162+c*.036,.026,-.11+r*.034);pt(RB(.13,.003,.07,.006),'#a6abb2',0,.025,.085);
   sub(()=>{pt(RB(.42,.28,.016,.012),'#b9bec5',0,.14,0);pt(RB(.39,.25,.004,.006),sm((x,y,z)=>new THREE.Color('#2f6fc4').lerp(new THREE.Color('#9bd6f7'),Math.max(0,Math.min(1,(y+.125)/.25*.8+x*.6))).getStyle()),0,.14,.009);},0,.012,-.14,-.22,0,0);},0,0,0,0,-.15,0);}
 else if(k==='sandwich'){/* 샌드위치(2026-12-19 그림 간판): 세모 샌드위치 — 식빵 두 장 사이 상추(물결)·토마토·치즈(삐져나옴)·햄, 자른 면이 앞을 봄 */
  const PS_=P.length,tri=(s)=>IC?[[-.15*s,-.03],[.15*s,-.03],[.15*s,.15*s],[.17*s,.17*s],[.15*s,.24*s],[0,.26*s],[-.15*s,.24*s],[-.17*s,.17*s],[-.15*s,.15*s]]:[[-.2*s,.0],[.2*s,.0],[0,.26*s]].map(p=>[p[0],p[1]]),lay=(y0,h,s,c,bev=.006,wave=0)=>{let pts=fltFil(tri(s),.03*s,5,true);if(wave){const o=[];for(let i=0;i<pts.length;i++){const a=pts[i],b=pts[(i+1)%pts.length];for(let t=0;t<4;t++){const x=a[0]+(b[0]-a[0])*t/4,z=a[1]+(b[1]-a[1])*t/4;o.push([x,z]);}}pts=o.map((p,i)=>[p[0]*(1+.04*Math.sin(i*1.7)),p[1]*(1+.04*Math.sin(i*1.7))]);}const g2=EX(pts,h,bev);g2.rotateX(-PI/2);pt(g2,c,0,y0+h/2,-.08);};
  lay(0,.04,1,'#e9c07a');lay(.04,.018,1.1,'#6cbf57',.004,1);lay(.058,.02,1.02,'#e0453c',.004);lay(.078,.012,1.08,'#ffd23d',.003);lay(.09,.02,1.03,'#f4a6a6',.004);lay(.11,.04,1,(x,y,z)=>y>.145?'#f6e7c4':'#e9c07a');P.forEach((q,i)=>{if(i>=PS_)fltXf(q,0,0,0,IC?.38:.55,0,0);});}/* 위에서 보이게 앞으로 눕힘 */
 else if(k==='toy'){/* 장난감(2026-12-19 그림 간판): 곰 인형 — 둥근 머리·귀·주둥이·몸통·팔다리, 목에 빨간 리본 */
  const br='#a96b3d',lt='#e8c49a';pt(SP(.15,32,24).scale(1,1.08,.9),br,0,.15,0);pt(SP(.12,32,24),br,0,.36,0);for(const s of [-1,1]){pt(SP(.045,20,16),br,s*.09,.46,0);pt(SP(.025,16,12).scale(1,1,.5),lt,s*.09,.46,.03);pt(SP(.05,20,16).scale(1,1.3,1),br,s*.14,.2,.03);pt(SP(.055,20,16).scale(1,1,1.2),br,s*.08,.04,.05);pt(SP(.033,16,12).scale(1,1,.4),lt,s*.08,.04,.11);pt(SP(.012,12,8),'#2b2f36',s*.045,.385,.105);}
  pt(SP(.055,24,16).scale(1.1,.8,.8),lt,0,.33,.09);pt(SP(.018,16,12).scale(1.3,1,1),'#3a2a20',0,.345,.135);pt(SP(.06,24,16).scale(1,1,.5),lt,0,.15,.1);
  for(const s of [-1,1])pt(new THREE.ConeGeometry(.035,.06,16),'#e0453c',s*.035,.25,.12,0,0,s*PI/2);pt(SP(.018,16,12),'#c8302a',0,.25,.125);}
 else if(k==='tee'){/* 옷가게(2026-12-19 그림 간판): 반팔 티셔츠 — 둥근 목둘레(흰 테두리), 가슴 줄무늬 */
  const t=[[-.05,.31],[-.2,.26,.02],[-.28,.16,.02],[-.21,.1,.02],[-.15,.15],[-.15,0,.02],[.15,0,.02],[.15,.15],[.21,.1,.02],[.28,.16,.02],[.2,.26,.02],[.05,.31],[.025,.285,.01],[0,.28],[-.025,.285,.01]];
  pt(EX(fltFil(t,.015,4,true),.05,.016,null,10),(x,y,z)=>y>.272&&Math.abs(x)<.07?'#ffffff':'#3e8fd6');}
 else if(k==='shoe'){/* 신발가게(2026-12-19 그림 간판): 운동화 옆모습(상표 없음) — 흰 밑창, 색 갑피(앞코·뒤꿈치 흰 덧댐), 위로 열린 발목 입구, 흰 끈 */
  sub(()=>{pt(EX(fltFil([[-.22,0],[.2,0],[.24,.025,.02],[.235,.05],[-.225,.05,.02]],.012,3,true),.14,.012),'#f6f6f4');
   const up=[[-.215,.045],[.22,.045],[.24,.08,.04],[.19,.125,.04],[.07,.16,.03],[-.01,.215,.02],[-.07,.2,.02],[-.14,.205,.02],[-.2,.225,.02],[-.235,.14,.03]];
   pt(EX(fltFil(up,.012,4,true),.13,.022,null,10),(x,y,z)=>x>.15&&y<.1?'#ffffff':x<-.175&&y<.17?'#ffffff':y<.075?'#c93a32':'#e0453c');
   for(const zz of [-.088,.088])pt(EX(ST([-.14,.075],[.06,.14],.032),.012,.004),'#ffffff',0,0,zz);/* 옆면 흰 띠(상표 모양 아님) */
   for(let i=0;i<4;i++){const x0=.09-i*.033,y0=.16+i*.014;pt(EX(ST([x0-.016,y0-.004],[x0+.016,y0+.014],.012),.12,.003),'#ffffff');}},0,0,0,0,-.08,0);}
 else if(k==='pizza'){/* 피자(2026-12-19 그림 간판): 끝이 아래로 향한 피자 조각 — 노란 치즈(흘러내림), 굵은 테두리 빵, 페퍼로니 */
  pt(EX(fltFil([[-.16,.3],[.16,.3],[0,-.02]],.02,4,true),.025,.006),'#ffd04a');pt(TU([[-.175,.31,0],[0,.33,0],[.175,.31,0]],.034,.034,16,10),'#d48a3a');
  for(const [x,y] of [[-.06,.22],[.06,.2],[0,.11]])pt(new THREE.CylinderGeometry(.033,.033,.01,24),'#d84436',x,y,.016,PI/2);pt(TU([[.08,.17,.014],[.085,.13,.016],[.08,.1,.016]],.012,.008,8,6),'#ffd04a');}
 else if(k==='donut'){/* 도넛(2026-12-19 그림 간판): 분홍 글레이즈(물결 가장자리)와 알록달록 스프링클 — 비스듬히 세움 */
  sub(()=>{pt(new THREE.TorusGeometry(.13,.065,24,48),'#d9a25a');const gl=new THREE.TorusGeometry(.13,.069,24,48),p=gl.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),a=Math.atan2(y,x),lim=.012+.012*Math.sin(a*9);if(z<lim)p.setZ(i,lim-.001);}gl.computeVertexNormals();pt(gl,'#f48fb1');
   for(let i=0;i<22;i++){const a=i*2.4,r=.1+((i*.37)%1)*.06;pt(new THREE.CapsuleGeometry(.006,.02,3,6),['#ffffff','#ffd54f','#4caf6a','#59b6ef','#e0453c'][i%5],Math.cos(a)*r,Math.sin(a)*r,.066,0,0,a*1.7);}},0,.2,0,-.5,0,0);}
 else if(k==='tools'){/* 철물점(2026-12-19 그림 간판): 엇갈린 렌치와 망치 — 렌치는 은색 고리 머리, 망치는 주황 자루·회색 머리 */
  sub(()=>{pt(EX(RR(.045,.34,.022),.03,.008),'#b9c0c8',0,0,0);for(const y of [.19,-.19])pt(EX(CI(.07,40,0,0),.03,.008,[CI(.034,6,0,0)]),'#b9c0c8',0,y,0);},0,.24,-.02,0,0,-.7);
  sub(()=>{pt(EX(RR(.05,.36,.025),.04,.012),'#e0622f',0,-.04,0);pt(RB(.2,.075,.07,.02),'#8d949c',0,.17,0);pt(RB(.05,.08,.072,.012),'#6b7178',.1,.17,0);},0,.22,.03,0,0,.7);}
 else if(k==='guitar'){/* 악기점(2026-12-19 그림 간판): 통기타 — 아래가 큰 두 원 몸통(앞판 밝게·옆판 짙게), 울림 구멍, 줄받침, 긴 목·머리, 줄 넷. 비스듬히 */
  const c0=[0,0,.13],c1=[0,.16,.1],cc=.07,ol=[];for(let i=0;i<64;i++){const a=i/64*PI*2,dx=Math.cos(a),dy=Math.sin(a);let best=0;for(const [cx,cy,r] of [c0,c1]){const ox=-cx,oy=cc-cy,bq=ox*dx+oy*dy,cq=ox*ox+oy*oy-r*r,d=bq*bq-cq;if(d>=0)best=Math.max(best,-bq+Math.sqrt(d));}ol.push([dx*best,cc+dy*best]);}
  sub(()=>{pt(EX(ol,.07,.018,null,12),(x,y,z)=>z>.03?'#dca15a':'#8a5a30');pt(new THREE.CircleGeometry(.042,40),'#3a2a20',0,.13,.045);pt(RB(.09,.022,.012,.006),'#4a3020',0,-.05,.042);
   pt(RB(.045,.34,.03,.012),'#6b4226',0,.38,.01);pt(RB(.065,.1,.03,.015),'#5a3520',0,.59,.005);for(let i=0;i<4;i++)pt(TU([[-.0135+i*.009,-.05,.05],[-.0135+i*.009,.54,.03]],.0018,.0018,2,4,false),'#e8e8e8');},0,0,0,0,0,-.55);}
 else if(k==='book'){/* 서점(2026-12-19 그림 간판): 펼친 책 — 파란 표지 위 두 쪽(가운데로 휘어 내려감), 쪽 가장자리 여러 색. 앞으로 기울임 */
  sub(()=>{pt(RB(.46,.02,.3,.008),'#3e7fd6',0,0,0);for(const s of [-1,1]){const g2=new THREE.BoxGeometry(.21,.04,.27,20,1,1),p=g2.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),u=(x*s+.105)/.21;if(p.getY(i)>0)p.setY(i,p.getY(i)+.035*Math.sin(PI*Math.pow(u,.6))-.01);}g2.computeVertexNormals();pt(g2,(x,y,z)=>y>.02?'#fbf3df':['#f48fb1','#ffd54f','#4caf6a','#59b6ef'][Math.abs(Math.floor(y*300))%4],s*.108,.03,0);}},0,.12,0,.75,0,0);}
 else if(k==='game'){/* 게임(2026-12-19 그림 간판): 게임 패드(상표 없음) — 흰 몸통·양쪽 손잡이, 왼쪽 십자 키, 오른쪽 색 단추 넷, 가운데 스틱 둘 */
  const ol=[[-.24,.08],[-.17,.13],[.17,.13],[.24,.08],[.27,-.05],[.22,-.16],[.15,-.15],[.09,-.07],[-.09,-.07],[-.15,-.15],[-.22,-.16],[-.27,-.05]];
  pt(EX(fltFil(ol,.05,6,true),.07,.03,null,12),'#e9ebef',0,.2,0);pt(RB(.09,.028,.012,.008),'#3a3f47',-.15,.23,.05);pt(RB(.028,.09,.012,.008),'#3a3f47',-.15,.23,.05);
  for(const [x,y,c] of [[.15,.27,'#4caf6a'],[.19,.23,'#e0453c'],[.11,.23,'#59b6ef'],[.15,.19,'#ffd54f']])pt(new THREE.CylinderGeometry(.019,.019,.016,24),c,x,y,.05,PI/2);for(const x of [-.06,.06])pt(new THREE.CylinderGeometry(.03,.034,.02,24),'#3a3f47',x,.16,.05,PI/2);}
 else if(k==='fruit'){/* 과일가게(2026-12-19 그림 간판): 빨간 사과 — 위가 오목한 둥근 몸통, 갈색 꼭지, 초록 잎 하나 */
  const LS=(pts,seg=64,n=48)=>new FQ3.__T.LatheGeometry(new THREE.SplineCurve(pts.map(p=>new V2(p[0],p[1]))).getPoints(n).map(p=>new V2(Math.max(0,p.x),p.y)),seg);
  pt(LS([[0,.02],[.07,0],[.13,.035],[.155,.11],[.148,.18],[.115,.235],[.065,.252],[.025,.235],[0,.222]]),sm((x,y,z)=>new THREE.Color('#b8201c').lerp(new THREE.Color('#f0453a'),Math.max(0,Math.min(1,y/.22*.7+z*1.5))).getStyle()));
  pt(TU([[0,.22,0],[.01,.27,0],[.022,.3,0]],.009,.007,8,6),'#6b4226');{const l=SP(.5,20,12);l.scale(.09,.012,.045);pt(l,'#4caf50',.06,.29,.0,0,-.3,.45);}}
 else if(k==='realty'){/* 부동산(2026-12-19 그림 간판): 작은 집 — 흰 벽, 빨간 박공지붕, 문·창, 굴뚝 */
  pt(RB(.3,.2,.2,.012),'#f6f3ee',0,.1,0);const rf=new THREE.Shape();rf.moveTo(-.19,0);rf.lineTo(.19,0);rf.lineTo(0,.16);rf.closePath();const r=fltSmooth(new THREE.ExtrudeGeometry(rf,{depth:.24,bevelEnabled:true,bevelThickness:.012,bevelSize:.012,bevelSegments:2}));r.translate(0,0,-.12);pt(r,'#e0533a',0,.2,0);
  pt(RB(.06,.1,.01,.008),'#8a5a3a',-.06,.05,.1);pt(RB(.07,.06,.01,.006),'#9cc6e8',.07,.11,.1);pt(RB(.04,.08,.04,.006),'#8a5a3a',.1,.33,-.03);}
 else if(k==='pc'){/* PC방(2026-12-16): 모니터만 — 얇은 테에 빛나는 화면, 휜 목과 받침 */
  pt(RB(.44,.27,.026,.012),'#1c1f25',0,.27,-.04);pt(RB(.41,.24,.004,.002),sm((x,y,z)=>{const c=new THREE.Color('#2f7fe0').lerp(new THREE.Color('#7fe0ff'),Math.min(1,Math.max(0,(y+.12)/.24)));return '#'+c.getHexString();}),0,.272,-.025);
  pt(TU([[0,.012,-.07],[0,.07,-.075],[0,.15,-.06]],.016,.013,10,8),'#2b2f36');pt(RB(.17,.014,.11,.006),'#2b2f36',0,.007,-.07);}
 else if(k==='piano'){/* 피아노 학원(2026-12-16): 그랜드피아노 — 꼬리가 휜 검은 몸통(둥근 모서리 판), 오른쪽을 받쳐 연 뚜껑과 받침대, 앞쪽 건반(흰·검은 건반), 다리 셋과 페달 */
  const shp=fltFil([[-.25,.3,.02],[.25,.3,.02],[.25,.12,.06],[.16,.0,.12],[.08,-.18,.1],[.0,-.29,.08],[-.12,-.31,.06],[-.25,-.3,.03]],.03,4,true),bk='#16181c',yb=.17,th=.09;
  pt(EX(shp,th,.012),bk,0,yb+th/2,0,PI/2);
  {const g=EX(shp,.012,.004);g.rotateX(PI/2);g.translate(.25,0,0);g.rotateZ(.5);g.translate(-.25,yb+th+.006,0);pt(g,bk);}
  pt(TU([[.16,yb+th,.04],[.2,yb+th+.2,.04]],.006,.006,4,6),'#c9a45a');
  for(const [x,z] of [[-.2,.24],[.2,.24],[-.12,-.22]])pt(LA([[0,0],[.022,0],[.018,.03],[.014,yb-.01],[.02,yb],[0,yb]],14,.004),bk,x,0,z);
  pt(RB(.48,.035,.09,.008),bk,0,yb+.005,.33);pt(RB(.44,.016,.06,.003),'#fbfaf5',0,yb+.03,.345);for(let k2=0;k2<14;k2++){if(k2%7===2||k2%7===6)continue;pt(RB(.012,.012,.035,.002),bk,-.2+(k2+1)*.0293,yb+.042,.335);}
  pt(RB(.48,.06,.012,.004),bk,0,yb+.06,.3);pt(RB(.06,.012,.04,.004),'#c9a45a',0,.03,.22);pt(TU([[0,.03,.22],[0,yb-.01,.22]],.006,.006,4,6),bk);}
 else if(k==='shirt'){/* 세탁: 둥근 드럼 세탁기 — 조작부·다이얼, 문은 둥근 고리+볼록 유리 안에 빨래, 옆 세제통(손잡이) */base(.38,.3);pt(RB(.26,.32,.24,.035),'#f4f6f8',-.03,.2,0);pt(RB(.25,.05,.012,.01),'#dfe6ec',-.03,.33,.118);pt(RB(.1,.026,.006,.004),'#2b2f36',-.08,.333,.124);pt(LA([[0,0],[.018,0],[.018,.01],[.012,.016],[0,.016]],16,.004),'#9aa4ae',.05,.333,.122,PI/2);
  pt(new THREE.TorusGeometry(.082,.016,12,36),'#c9cfd6',-.03,.18,.12);{const g=SP(.08,28,14,0,PI*2,0,PI/2);g.scale(1,.18,1);g.rotateX(PI/2);pt(g,(x,y,z)=>{if(Math.hypot(x+.03,y-.03)<.016)return '#eaf6fd';const n=fltNz(x*1.6+.2,y*1.6,0);return y<.01&&n>.15?'#e0453c':y<.0&&n<-.25?'#ffd54f':y<-.03?'#4caf6a':'#a8d8f0';},-.03,.18,.12);}
  if(!IC){pt(RB(.075,.12,.065,.016),'#3e7fd6',.15,.1,.06);pt(LA([[0,0],[.02,0],[.02,.02],[0,.022]],16,.004),'#ffffff',.15,.158,.06);pt(TU([[.125,.13,.06],[.125,.165,.06],[.145,.168,.06]],.006,.006,8,6,false),'#2f6fd0');}}
 else if(k==='phone'&&IC){/* 그림 간판: 아이폰 6s 느낌의 휴대폰(상표 없음) — 둥근 모서리 흰 앞판, 위 스피커 틈·카메라, 아래 둥근 홈 버튼, 화면엔 앱 */
  pt(RB(.2,.4,.02,.035),'#c9cdd2',0,.2,-.004);pt(RB(.192,.392,.012,.032),'#f6f6f4',0,.2,.004);
  pt(new THREE.PlaneGeometry(.17,.27,1,8),sm((x,y)=>new THREE.Color('#7fc0ef').lerp(new THREE.Color('#2f6fc4'),(y+.135)/.27).getStyle()),0,.21,.0105);for(let i=0;i<4;i++)for(let j=0;j<4;j++)pt(RB(.028,.028,.003,.007),['#ffd54f','#f48fb1','#4caf6a','#ffffff','#f39a2b','#b39ddb'][(i+j*4)%6],-.06+i*.04,.305-j*.046,.012);
  pt(RB(.164,.04,.003,.008),'#dfe9f3',0,.1,.0115);for(let i=0;i<4;i++)pt(RB(.028,.028,.003,.007),['#4caf6a','#59b6ef','#ffffff','#f39a2b'][i],-.06+i*.04,.1,.0125);/* 아래 줄(독) */pt(RB(.04,.007,.004,.0035),'#3a3f47',0,.374,.011);pt(new THREE.CircleGeometry(.0055,20),'#3a3f47',-.035,.374,.0112);
  pt(new THREE.CircleGeometry(.019,40),'#f6f6f4',0,.04,.0112);pt(new FQ3.__T.TorusGeometry(.019,.0025,8,40),'#b8bcc2',0,.04,.011);}/* 홈 버튼은 아래 테두리 가운데 */
 else if(k==='phone'){/* 휴대폰: 옆에서 본 단면을 민 거치대(한 판)에 기댄 스마트폰(카메라 섬·앱 아이콘·홈 바) */base(.28,.2);
  if(!IC){const g=EX(fltFil([[-.06,0],[.06,0],[.06,.012],[-.02,.02],[-.045,.11],[-.06,.11]],.008,3,true),.1,.006);g.rotateY(-PI/2);pt(g,'#3a3f47',0,.04,0);}
  sub(()=>{pt(RB(.17,.33,.022,.025),'#2b2f36');pt(new THREE.PlaneGeometry(.152,.3,30,60),(x,y)=>{if(Math.abs(y+.135)<.003&&Math.abs(x)<.025)return '#ffffff';if(y>.12)return '#59b6ef';for(let i=0;i<3;i++)for(let j=0;j<4;j++)if(Math.abs(x-(-.045+i*.045))<.015&&Math.abs(y-(.08-j*.05))<.015)return ['#ffd54f','#f48fb1','#4caf6a','#ffffff','#f39a2b'][(i+j*3)%5];return '#59b6ef';},0,0,.0115);pt(RB(.06,.06,.008,.015),'#3a3f47',-.04,.12,-.014);for(const [x,y] of [[-.052,.132],[-.028,.108]])pt(LA([[0,0],[.009,0],[.009,.004],[0,.005]],12,.002),'#1f2329',x,y,-.018,-PI/2);},0,.22,-.01,-.23,0,0);}
 else if(k==='heart'){/* 커뮤니티: 볼록한 하트(윤기 점)를 기둥이 아래 끝에서 받침, 받침 앞에 작은 하트 둘이 기대어 있음 */base(.34,.18);post(0,0,.04,.1,GR,.016);
  const h=new THREE.Shape();h.moveTo(0,-.15);h.bezierCurveTo(-.22,-.01,-.13,.16,0,.065);h.bezierCurveTo(.13,.16,.22,-.01,0,-.15);const g=fltSmooth(new THREE.ExtrudeGeometry(h,{depth:.04,bevelEnabled:true,bevelThickness:.035,bevelSize:.022,bevelSegments:6,curveSegments:28}).translate(0,0,-.02));
  pt(g,'#f06292',0,.25,0);if(!IC)for(const [x,s,ry] of [[.13,.32,-.3],[-.13,.27,.35]]){const g2=fltSmooth(new THREE.ExtrudeGeometry(h,{depth:.02,bevelEnabled:true,bevelThickness:.012,bevelSize:.01,bevelSegments:4,curveSegments:14}));g2.translate(0,.15,-.01);g2.scale(s,s,s);pt(g2,'#f8a5c2',x,.04,.05,-.15,ry,0);}}
 else if(k==='cart'){/* 마트: 위가 넓은 철망 바구니(이음점 둥근 용접), 손잡이가 뒤 기둥에서 이어지고 바퀴는 아래 틀에 */const B='#2f6fd0',bw=.36,bd=.22,by=.13,bh=.17,fl=.03;
  for(const x of [-.14,.14])for(const z of [-.085,.085]){pt(LA([[0,0],[.026,0],[.03,.012],[.026,.024],[0,.024]],18,.006),'#2b2f36',x,.03,z-.012,PI/2);pt(TU([[x,.06,z],[x,.044,z]],.008,.008,2,6,false),'#c9cfd6');}
  pt(RB(.34,.014,.2,.006),'#c9cfd6',0,.066,0);
  const cn=(sx,sz,t)=>[sx*(bw/2+fl*t),by+bh*t,sz*(bd/2+fl*t)],bar=(a,b,r=.006)=>pt(TU([a,b],r,r,2,6,false),B),J=p=>pt(SP(.009,8,6),B,...p);
  for(const t of [0,.33,.66,1]){const q=[cn(-1,-1,t),cn(1,-1,t),cn(1,1,t),cn(-1,1,t)];for(let i=0;i<4;i++)bar(q[i],q[(i+1)%4],t===1?.009:.006);}
  for(let i=0;i<=5;i++){const sx=-1+i*.4;bar([sx*bw/2,by,bd/2],[sx*(bw/2+fl),by+bh,bd/2+fl]);bar([sx*bw/2,by,-bd/2],[sx*(bw/2+fl),by+bh,-bd/2-fl]);}for(const sz of [-.5,0,.5])for(const sx of [-1,1])bar([sx*bw/2,by,sz*bd],[sx*(bw/2+fl),by+bh,sz*(bd+2*fl)]);
  for(let i=0;i<=4;i++)bar([-bw/2+i*bw/4,by,-bd/2],[-bw/2+i*bw/4,by,bd/2]);for(const sx of [-1,1])for(const sz of [-1,1])J(cn(sx,sz,1)),J(cn(sx,sz,0));
  for(const x of [-.13,.13])pt(TU([[x,.07,0],[x,by,0]],.009,.009,2,6,false),'#c9cfd6');
  for(const sz of [-1,1])pt(TU([cn(-1,sz,1),[-bw/2-fl-.05,by+bh+.05,sz*(bd/2-.01)],[-bw/2-fl-.08,by+bh+.1,sz*(bd/2-.01)]],.008,.008,10,6,false),'#c9cfd6');pt(TU([[-bw/2-fl-.08,by+bh+.1,-bd/2-.02],[-bw/2-fl-.08,by+bh+.1,bd/2+.02]],.017,.017,2,10),'#e0453c');
  pt(SP(.05,16,12),'#f39a2b',-.08,by+.06,.03);pt(SP(.045,16,12),'#e0453c',-.02,by+.05,-.04);pt(RB(.08,.12,.06,.012),'#4caf6a',.08,by+.07,0);{const g=SP(.05,16,10);g.scale(1.5,.7,.8);fltDsp(g,(x,y,z)=>.003*fltNz(x*4,y*4,z*4));pt(g,'#d9a25a',.02,by+.15,.02,0,.5,0);}}
 else if(k==='flower'){/* 꽃집: 테라코타 화분(말린 테·흙), 휘어 올라가는 줄기·잎(끝이 뾰족), 둥근 꽃잎 여섯·꽃술 */baseR(.17,'#a49a8f');
  IC||pt(LA([[0,.04],[.085,.04],[.12,.175],[.135,.18],[.135,.205],[.12,.208],[.11,.195],[0,.195]],36,.006),(x,y,z)=>y>.193&&Math.hypot(x,z)<.111?'#6b4a33':'#c96f4a');
  const lf=(len,wd)=>{const g=SP(.5,14,10),p=g.attributes.position;for(let i=0;i<p.count;i++){const t=p.getY(i)+.5,x=p.getX(i)*wd*2*Math.sin(PI*Math.pow(t,.8)),z=p.getZ(i)*wd*.35+x*x*3;p.setXYZ(i,x,t*len,z);}g.computeVertexNormals();return g;};
  if(!IC){pt(TU([[0,.19,0],[.01,.3,.01],[-.005,.39,0],[0,.43,0]],.011,.008,16,8),'#4f8f3f');for(const [s,y] of [[1,.26],[-1,.31]]){const g=lf(.13,.035);g.rotateZ(-s*1.05);pt(g,'#5aaa48',s*.005,y,.005);}}
  const y=.45,NP=IC?5:6;for(let i=0;i<NP;i++){const a=i/NP*PI*2+PI/2;pt(SP(IC?.07:.062,16,12).scale(1,1,.4),IC?'#f7a8c4':i%2?'#f48fb1':'#f7a8c4',Math.cos(a)*(IC?.08:.075),y+Math.sin(a)*(IC?.08:.075),0);}
  pt(SP(.045,16,12).scale(1,1,.6),'#ffd54f',0,y,.02);if(!IC)for(let i=0;i<6;i++){const a=i/6*PI*2;pt(SP(.006,6,4),'#c98a1f',Math.cos(a)*.022,y+Math.sin(a)*.022,.045);}
  }
 else return null;
 G=mergeGeometries(P);P.forEach(g=>g.dispose());G.scale(1.6,1.6,1.6);G.computeBoundingSphere();FLT.geo.set(k,G);return G;};
const fltMat=()=>FLT.mat||(FLT.mat=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.55,metalness:0}));
const fltMatS=()=>FLT.matS||(FLT.matS=(()=>{const m=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.35,metalness:0});m.onBeforeCompile=sh=>{sh.uniforms.uT=FLT.u;sh.vertexShader='uniform float uT;\n'+sh.vertexShader.replace('#include <beginnormal_vertex>','#include <beginnormal_vertex>\nmat2 fR=mat2(cos(uT*1.6),-sin(uT*1.6),sin(uT*1.6),cos(uT*1.6));objectNormal.xz=fR*objectNormal.xz;').replace('#include <begin_vertex>','#include <begin_vertex>\ntransformed.xz=fR*transformed.xz;');};m.customProgramCacheKey=()=>'fltPole';return m;})());/* 바버폴 줄무늬만 제자리에서 돈다 */
/* 내려 긋기 높이 찾기(2026-12-18): 메시들 가운데 점들(간판 자리) 둘레 칸에 걸친 삼각형만 칸별로 모아, 위에서 곧게 내린 선이 닿는 가장 높은 점을 준다 */
const fltBins=(meshes,pts,R_=6)=>{const BIN=new Map(),bkey=(cx,cz)=>cz*4096+cx,need=new Set();for(const e of pts){const cx=Math.floor(e.x),cz=Math.floor(e.z);for(let dz=-R_;dz<=R_;dz++)for(let dx=-R_;dx<=R_;dx++)need.add(bkey(cx+dx,cz+dz));}
 const bb=new THREE.Box3(),va=new THREE.Vector3(),vb=new THREE.Vector3(),vc=new THREE.Vector3();
 if(need.size)for(const o of meshes){const g=o.geometry;if(!g||!g.attributes.position)continue;if(!g.boundingBox)g.computeBoundingBox();bb.copy(g.boundingBox).applyMatrix4(o.matrixWorld);const x0=Math.floor(bb.min.x),x1=Math.floor(bb.max.x),z0=Math.floor(bb.min.z),z1=Math.floor(bb.max.z);let hit=false;if((x1-x0+1)*(z1-z0+1)<=need.size){for(let cz=z0;cz<=z1&&!hit;cz++)for(let cx=x0;cx<=x1;cx++)if(need.has(bkey(cx,cz))){hit=true;break;}}else for(const k of need){const cx=k%4096,cz=(k-cx)/4096;if(cx>=x0&&cx<=x1&&cz>=z0&&cz<=z1){hit=true;break;}}if(!hit)continue;
  const P=g.attributes.position,I=g.index,n=I?I.count:P.count,M=o.matrixWorld;for(let t=0;t<n;t+=3){const ia=I?I.getX(t):t,ib=I?I.getX(t+1):t+1,ic=I?I.getX(t+2):t+2;va.fromBufferAttribute(P,ia).applyMatrix4(M);vb.fromBufferAttribute(P,ib).applyMatrix4(M);vc.fromBufferAttribute(P,ic).applyMatrix4(M);
   const tx0=Math.floor(Math.min(va.x,vb.x,vc.x)),tx1=Math.floor(Math.max(va.x,vb.x,vc.x)),tz0=Math.floor(Math.min(va.z,vb.z,vc.z)),tz1=Math.floor(Math.max(va.z,vb.z,vc.z));if((tx1-tx0+1)*(tz1-tz0+1)>64)continue;
   for(let cz=tz0;cz<=tz1;cz++)for(let cx=tx0;cx<=tx1;cx++){const k=bkey(cx,cz);if(!need.has(k))continue;let L=BIN.get(k);if(!L)BIN.set(k,L=[]);L.push(va.x,va.y,va.z,vb.x,vb.y,vb.z,vc.x,vc.y,vc.z);}}}
 return (x,z)=>{const L=BIN.get(bkey(Math.floor(x),Math.floor(z)));if(!L)return -1e9;let best=-1e9;for(let i=0;i<L.length;i+=9){const ax=L[i],az=L[i+2],bx=L[i+3],bz=L[i+5],cx=L[i+6],cz=L[i+8];const d=(bz-cz)*(ax-cx)+(cx-bx)*(az-cz);if(Math.abs(d)<1e-12)continue;const w1=((bz-cz)*(x-cx)+(cx-bx)*(z-cz))/d,w2=((cz-az)*(x-cx)+(ax-cx)*(z-cz))/d,w3=1-w1-w2;if(w1<-1e-6||w2<-1e-6||w3<-1e-6)continue;const y=w1*L[i+1]+w2*L[i+4]+w3*L[i+7];if(y>best&&y<60)best=y;}return best;};};
/* 옥상 조형물 자리 고르기(지붕 높이 H(d,s): 간판에서 안쪽 d·옆 s) — 건물을 지을 때(일체형)와 예전 섬 전체 배치가 함께 쓴다 */
const fltRoof=(e,H,P_,ux,uz,FX)=>{let hR=-1e9;{/* 지붕 높이 = 간판 뒤 여러 점에서 가장 흔한 높이(실외기·물탱크 위가 아니라 옥상 바닥) */const cnt=new Map();for(let d=.4;d<1.45;d+=.1)for(const s of [-.3,0,.3]){const h=H(d,s);if(h<e.y-.05)continue;const q=Math.round(h*100);cnt.set(q,(cnt.get(q)||0)+1);}let bn=0;for(const [q,n] of cnt)if(n>bn||(n===bn&&q/100>hR)){bn=n;hR=q/100;}}if(hR<e.y-.05){FX.push([e.k,'h',+e.x.toFixed(1),+e.z.toFixed(1)]);return null;}const on=(d,s)=>Math.abs(H(d,s)-hR)<.015;
  let dF=-1;for(let d=0;d<1.6;d+=.03)if(on(d,0)){dF=d;break;}if(dF<0){FX.push([e.k,'f',+e.x.toFixed(1),+e.z.toFixed(1)]);return null;}const dm=dF+.3;let a=0,b=0;while(a>-3&&on(dm,a-.04))a-=.04;while(b<3&&on(dm,b+.04))b+=.04;const c0=(a+b)/2;
  /* 2026-12-16: 옥상 한가운데(앞뒤·좌우 가운데)에, 들어가는 만큼 크게(1.45배부터 줄여 가며) */let dB=dm;while(dB<5&&on(dB+.04,c0))dB+=.04;const dc=Math.max(dm,(dF+dB)/2);a=0;b=0;while(a>-3&&on(dc,c0+a-.04))a-=.04;while(b<3&&on(dc,c0+b+.04))b+=.04;const c=c0+(a+b)/2;
  let best=null;for(const sc of [1.45,1.3,1.15,1,.85].filter(v=>v<=(e.k==='piano'?.85:e.k==='chicken'?1:1.45)))/* 피아노는 작게(옥상을 다 덮지 않게) */for(const dd of [0,-.08,.08,-.16,.16,-.26,.26])for(const s of [0,-.1,.1,-.2,.2]){const d=dc+dd;if(best||d<dF+.05)continue;let ok=on(d,c+s);if(ok)for(const [p,q] of [[.28,0],[-.28,0],[0,.22],[0,-.22],[.24,.18],[-.24,.18],[.24,-.18],[-.24,-.18]])if(!on(d+q*sc,c+s+p*sc)){ok=false;break;}if(ok){const [x,z]=P_(d,c+s);best={x,y:hR,z,a:Math.atan2(ux,uz),s:sc};}}
  if(!best){/* 경사 지붕 등 평평한 곳이 없으면: 용마루(가장 높은 줄) 가운데에 얹는다 */let dR=-1,hM=-1e9;for(let d=0;d<2;d+=.04){const h=H(d,0);if(h>hM+.005){hM=h;dR=d;}}if(dR>=0&&hM>=e.y-.05){let a2=0,b2=0;while(a2>-3&&H(dR,a2-.05)>hM-.06)a2-=.05;while(b2<3&&H(dR,b2+.05)>hM-.06)b2+=.05;if(b2-a2>=.3){const [x,z]=P_(dR,(a2+b2)/2);best={x,y:hM-.008,z,a:Math.atan2(ux,uz)};}}}
  if(!best)FX.push([e.k,'p',+e.x.toFixed(1),+e.z.toFixed(1),+(b-a).toFixed(2)]);return best;};
/* 옥상 조형물 일체형(2026-12-18): 건물 조각을 지을 때 그 조각의 메시만으로 지붕을 찾아 조형물을 같은 조각에 넣는다 — 섬 전체를 뒤지지 않고, 건물을 다시 지으면 함께 따라간다.
   바버폴(미용실 옆면)은 이웃·소품을 봐야 해서 섬 전체 배치(mkFloats)에 남긴다 */
/* 그림 간판(스티커 그림 묶음)은 없앴다(2026-12-22 사용자: 미관을 해친다) — 가게는 건물 디자인과 건물에 붙은 간판으로 구분한다 */
const mkFloats=()=>{if(FLT.g){W.sc.remove(FLT.g);FLT.g.traverse(o=>{if(o.isInstancedMesh)o.dispose();});FLT.g=null;}
 const A=window.__SGN||[],rc=new THREE.Raycaster(),tg=[],dn=new THREE.Vector3(0,-1,0),o3=new THREE.Vector3(),put=new Map(),all=[],done=[];W.sc.traverse(o=>{if(o.isMesh&&!o.isInstancedMesh&&!o.isSkinnedMesh&&o.renderOrder!==10&&!(o.material&&o.material.transparent))tg.push(o);});
 const FX=window.__FLTX=[];let tgA=null,hAt0=null;const hAt=(x,z)=>(hAt0||(hAt0=fltBins(tg,A)))(x,z);
 /* 2026-12-16: 백화점·서점·PC방·미술관·영화관·안경점·피아노는 건물 모양으로 알 수 있어 조형물을 두지 않는다 — 모형도 폐기(fltGeo에 없으면 건너뜀). 은행은 돈주머니(won) */
 const SNK={pcS:'pc',pianoS:'piano'};/* 2026-12-16: PC방·피아노 학원은 간판 문구 대신 건물로 정한다(일반 상가의 'PC방' 간판엔 올리지 않는다) */
 for(const e0 of A){const sn=(/"sn":"(\w+)"/.exec(e0.b||'')||[])[1],e=SNK[sn]?Object.assign({},e0,{k:SNK[sn]}):e0;if(e.k==='won')continue;/* 은행 돈주머니 간판은 뺐다(2026-12-20 사용자) *//* 은행 본점엔 돈주머니를 올리지 않는다 */if(!fltGeo(e.k))continue;const L0=Math.hypot(e.nx,e.nz)||1,ux=e.nx/L0,uz=e.nz/L0,P_=(d,s)=>[e.x-ux*d-uz*s,e.z-uz*d+ux*s],H=(d,s)=>hAt(...P_(d,s));
  if(e.b?all.some(q=>q.b===e.b):all.some(q=>(q.x-e.x)**2+(q.z-e.z)**2<2.2))continue;/* 한 건물(간판 여러 장)엔 하나만 */
  /* 옥상 전면 중앙: 간판 뒤 지붕 높이 → 앞 가장자리(난간 안쪽) → 좌우 끝 → 가운데. 받침이 다 닿지 않으면 조금씩 안쪽으로 */
  let best=null;if(!e.fl&&window.__FLTFLAT!==0){all.push({x:e.x,z:e.z,b:e.b});}/* 옥상 조형물은 세우지 않는다(바버폴만) */else if(!e.fl){best=fltRoof(e,H,P_,ux,uz,FX);if(!best||done.some(q=>(q.x-best.x)**2+(q.z-best.z)**2<1))continue;all.push({x:e.x,z:e.z,b:e.b});done.push(best);let L=put.get(e.k);if(!L)put.set(e.k,L=[]);L.push(best);}else all.push({x:e.x,z:e.z,b:e.b});/* 건물 모델에 이미 붙은 옥상 조형물(e.fl)은 건너뛰고 바버폴만 */
  if(e.k==='scissors'){/* 미용실: 건물 옆면(앞 모서리 가까이)에 작은 바버폴 — 옆에 화분·나무·이웃 건물이 없는 쪽만(소품까지 맞혀 본다), 둘 다 막히면 달지 않는다 */const gh=H(-.5,0),HA=(d,s)=>{const [x,z]=P_(d,s);o3.set(x,60,z);rc.set(o3,dn);const h=rc.intersectObjects(tgA||(tgA=(()=>{const L=[];W.sc.traverse(o=>{if(o.isMesh&&!o.isSkinnedMesh&&o.renderOrder!==10&&!(o.material&&o.material.transparent))L.push(o);});return L;})()),false)[0];return h?h.point.y:-1e9;};for(const sg of [1,-1]){let s=0;while(s<2.5&&H(.12,sg*(s+.04))>gh+.3)s+=.04;if(s<.1||s>=2.5||H(.12,sg*(s-.04))<gh+.55)continue;const so=sg*(s+.04+.085);if(![.04,.12,.2].every(d=>HA(d,so)<gh+.05&&HA(d,so)>gh-.3))continue;const [x,z]=P_(.12,so),nx=-uz*sg,nz=ux*sg,pp={x,y:gh+.1,z,a:Math.atan2(nx,nz)};for(const kk of ['pole','poleS']){let L2=put.get(kk);if(!L2)put.set(kk,L2=[]);L2.push(pp);}break;}}}
 const g=FLT.g=new THREE.Group();g.userData.keep=1;const M4=new THREE.Matrix4(),q=new THREE.Quaternion(),Y=new THREE.Vector3(0,1,0),S1=new THREE.Vector3(1,1,1),pv=new THREE.Vector3();let n=0;
 for(const [k,L] of put){const geo=fltGeo(k);if(!geo)continue;const im=new THREE.InstancedMesh(geo,k==='poleS'?fltMatS():fltMat(),L.length);L.forEach((p,i)=>{q.setFromAxisAngle(Y,p.a);M4.compose(pv.set(p.x,p.y,p.z),q,S1.setScalar(p.s||1));im.setMatrixAt(i,M4);});im.castShadow=true;im.receiveShadow=true;im.computeBoundingSphere();g.add(im);n+=L.length;}
 g.visible=V.k<=40;W.sc.add(g);window.__FLTN=n;};
/* 성긴 모양: 꼭짓점을 칸(가장 긴 변의 1/n)으로 묶어 칸마다 처음 꼭짓점 하나로 모으고, 찌그러진 삼각형은 버린다. 꼭짓점 자료(뼈 가중치·uv·부위)는 원래 것을 같이 쓴다 */
const loGeo=(g,n)=>{if(g.userData.lo!==undefined)return g.userData.lo;let lo=null;try{const P=g.attributes.position,I=g.index;if(I&&P&&I.count>1500){if(!g.boundingBox)g.computeBoundingBox();const b=g.boundingBox,cell=Math.max(b.max.x-b.min.x,b.max.y-b.min.y,b.max.z-b.min.z)/n,M=new Map(),R=new Uint32Array(P.count);for(let i=0;i<P.count;i++){const k=(Math.round(P.getX(i)/cell)+512)*1048576+(Math.round(P.getY(i)/cell)+512)*1024+Math.round(P.getZ(i)/cell)+512;let r=M.get(k);if(r===undefined){r=i;M.set(k,r);}R[i]=r;}const A=I.array,o=[],F=g.userData.fl;let lf=0;/* fl: 모자를 쓰면 빼는 가닥이 시작하는 자리 */for(let t=0;t<A.length;t+=3){if(t===F)lf=o.length;const a=R[A[t]],c=R[A[t+1]],d=R[A[t+2]];if(a!==c&&c!==d&&a!==d)o.push(a,c,d);}lo=new THREE.BufferGeometry();for(const k in g.attributes)lo.setAttribute(k,g.attributes[k]);lo.setIndex(o);if(lf)lo.userData.fl=lf;lo.boundingBox=g.boundingBox;lo.boundingSphere=g.boundingSphere;}}catch(e){lo=null;}return g.userData.lo=lo;};
const loSw=(m,far,n)=>{const u=m.userData;if(!u.gHi||(m.geometry!==u.gHi&&m.geometry!==u.gLo)){u.gHi=m.geometry;u.gLo=null;}if(far&&!u.gLo)u.gLo=loGeo(u.gHi,n)||u.gHi;const t=far?u.gLo:u.gHi;if(m.geometry!==t)m.geometry=t;};
const lod=()=>{if(!W)return;const on=V.k<=40;if(FLT.g)FLT.g.visible=on;if(CSG)CSG.visible=on&&!CSV.off;const kB=typeof T3!=='undefined'&&T3.on?6:V.k;/* 원근 시점: 발밑까지 보이므로 블록은 가까이 볼 때 모양(둥근 모서리) — 위쪽 카메라 줌(22) 기준이면 각진 상자가 됐다 */for(const c of window.__CUBEC||[]){const f=kB>20&&c.far;c.m.geometry=f?c.far:kB>9?c.lo:c.hi;/* 블록 모양 3단계: 가까이 300 · 중간 108 · 멀리 20 삼각형 */if(c.s){c.m.castShadow=!!f&&!!window.__CSF0;c.s.visible=!f||!window.__CSF0;/* 2026-12-20: 멀리서도 걸러 둔 그림자 상자를 쓴다 *//* 멀리서는 블록 자체가 20개짜리라 그림자용 상자를 따로 그리지 않는다 */}}if(typeof PPL!=='undefined'&&PPL){for(const m of PPL.meshes)m.visible=on;if(on)pplPose();const hl=V.k>HLK&&!(typeof T3!=='undefined'&&T3.on);if(hl!==HLOD){HLOD=hl;for(const p of PPL.P){const h=p.b15&&p.b15.g.getObjectByName('head01');if(h&&h.userData.gl)h.geometry=hl?h.userData.gl:h.userData.gh;}}
 /* 멀리(줌 14 밖 — 주민 키 20픽셀 안팎)서는 신발·얼굴 판도 성긴 모양으로(2026-12-19): 신발 한 켤레 10,336 · 얼굴 판 8,256 삼각형을 주민마다 그대로 그리던 것. 꼭짓점은 그대로 두고 잇는 순서만 줄인다 */
 if(!window.__NOPLO)for(const p of PPL.P){const G=p.b15&&p.b15.g;if(!G)continue;for(const c of G.children)if(c.name==='chrShoe')loSw(c,(hl||p.b15.mf)&&!window.__PLOHI,22);const hb=G.userData.hd1||(G.userData.hd1=G.getObjectByName('head'));if(hb)for(const h of hb.children)if(h.name==='head01')for(const d of h.children)if(d.name==='face01')loSw(d,(hl||p.b15.mf)&&!window.__PLOHI,9);}}bldLod();if(window.__TLOD)window.__TLOD(kB<=14);/* 나무 줌 단계: 계절 바뀔 때만 불려 줌을 바꿔도 고운 나무가 그대로였던 것(2026-12-18) — 줌할 때마다 */if(typeof PETS!=='undefined'&&PETS)petPose();for(const m of W.DET)m.visible=on;if(fly){fly.A.visible=fly.B.visible=on&&motion&&!(SC.aut>.6);if(fly.DB)fly.DB.visible=fly.DW.visible=on&&motion&&SC.aut>.6;}if(drops)drops.e.visible=on&&motion;};
