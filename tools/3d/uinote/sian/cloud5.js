/* 구름이 시안 5종 — 둥근 덩이를 부드럽게 이은 몸 + 종류별 부품 */
import * as THREE from 'three';
const V=(x,y,z)=>new THREE.Vector3(x,y,z),TAU=Math.PI*2,S=new THREE.SphereGeometry(1,32,24);
const M=(c,r=.6,x={})=>new THREE.MeshStandardMaterial({color:c,roughness:r,metalness:0,toneMapped:false,...x});
const smin=(a,b,k)=>{const h=Math.max(k-Math.abs(a-b),0)/k;return Math.min(a,b)-h*h*k*.25;};
const field=(LB,K,fy=-9,fk=.3)=>(x,y,z)=>{let d=9;for(const [a,b,c,r] of LB)d=smin(d,Math.hypot(x-a,y-b,z-c)-r,K);const f=fy-y,h=Math.max(fk-Math.abs(d-f),0)/fk;return Math.max(d,f)+h*h*fk*.25;};
const nrm=(sd,x,y,z,o)=>{const e=.004;return o.set(sd(x+e,y,z)-sd(x-e,y,z),sd(x,y+e,z)-sd(x,y-e,z),sd(x,y,z+e)-sd(x,y,z-e)).normalize();};
/* 몸: 가운데에서 바깥으로 쏘아 겉면을 뜬다. tint(x,y,z,ao)→색 */
const skin=(sd,o,tint)=>{const g=new THREE.SphereGeometry(1,150,100),P=g.attributes.position,N=g.attributes.normal,C=new Float32Array(P.count*3),n=V();
 for(let i=0;i<P.count;i++){const x=P.getX(i),y=P.getY(i),z=P.getZ(i);let t=1.9;for(let k=0;k<90;k++){const d=sd(o[0]+x*t,o[1]+y*t,o[2]+z*t);if(Math.abs(d)<.0006)break;t-=d*.7;}
  const X=o[0]+x*t,Y=o[1]+y*t,Z=o[2]+z*t;P.setXYZ(i,X,Y,Z);nrm(sd,X,Y,Z,n);N.setXYZ(i,n.x,n.y,n.z);let a=0;for(const s of [.07,.17,.34])a+=Math.max(0,s-sd(X+n.x*s,Y+n.y*s,Z+n.z*s))/s;a=Math.min(1,a*.55+Math.max(0,-n.y)*.4);const c=tint(X,Y,Z,a);C.set([c.r,c.g,c.b],i*3);}
 g.setAttribute('color',new THREE.BufferAttribute(C,3));return new THREE.Mesh(g,M('#fff',.92,{vertexColors:true}));};
const mix=(a,b)=>{const A=new THREE.Color(a),B=new THREE.Color(b),c=new THREE.Color();return t=>c.copy(A).lerp(B,Math.max(0,Math.min(1,t)));};
const zAt=(sd,x,y)=>{let z=1.6;for(let i=0;i<80;i++)z-=sd(x,y,z)*.75;return z;};
const mk=()=>{const W=new THREE.Group(),G=new THREE.Group();W.add(G);return {W,G,body:[],eyes:[],shut:[],tick:[]};};
const on=(sd,ob,x,y,up=0)=>{const z=zAt(sd,x,y),n=nrm(sd,x,y,z,V());ob.position.set(x+n.x*up,y+n.y*up,z+n.z*up);ob.quaternion.setFromUnitVectors(V(0,0,1),n);return ob;};
const DK=M('#3b312c',.25),WH=new THREE.MeshBasicMaterial({color:'#fff',toneMapped:false});
const tube=(L,r,m)=>{const q=new THREE.Group();q.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(L),30,r,10),m));for(const e of [L[0],L[L.length-1]]){const s=new THREE.Mesh(S,m);s.scale.setScalar(r);s.position.copy(e);q.add(s);}return q;};
const arc=(sd,x0,y0,w,h,r)=>{const L=[];for(let i=0;i<=14;i++){const u=i/7-1,x=x0+u*w,y=y0+h*(1-u*u);L.push(V(x,y,zAt(sd,x,y)+.006));}return tube(L,r,DK);};
/* 얼굴: ex·ey 눈 자리, ew·eh 크기, 볼, 입 */
const face=(o,sd,f)=>{const P=f.on||o.G;for(const s of [-1,1]){const e=new THREE.Group(),b=new THREE.Mesh(S,DK);b.scale.set(f.ew,f.eh,.036);e.add(b);const w=new THREE.Mesh(S,WH);w.scale.set(f.ew*.33,f.eh*.29,.012);w.position.set(-f.ew*.3,f.eh*.4,.032);e.add(w);if(f.two){const v=w.clone();v.scale.multiplyScalar(.55);v.position.set(f.ew*.32,-f.eh*.42,.031);e.add(v);}P.add(on(sd,e,s*f.ex,f.ey));o.eyes.push(e);
  const a=arc(sd,s*f.ex,f.ey,f.sw||.1,-(f.sw||.1)*.6,f.r||.024);P.add(a);o.shut.push(a);
  const k=new THREE.Mesh(S,M(f.ck||'#ff9f94',.9,{transparent:true,opacity:.85}));k.scale.set(f.cw||.11,(f.cw||.11)*.62,.012);P.add(on(sd,k,s*f.cx,f.cy,.001));}
 if(f.cat)for(const s of [-1,1])P.add(arc(sd,s*f.mw*.5,f.my,f.mw*.5,-f.mw*.38,f.mr||.02));else P.add(arc(sd,0,f.my,f.mw,-(f.mw*.7),f.mr||.024));};
const paint=(m,c)=>{m.userData.c0=m.color.clone();m.userData.sk=c;return m;};
const add=(o,m)=>{o.body.push(paint(m.material));o.G.add(m);return m;};
const ball=(o,P,c,x,y,z,a,b,d,r=.9)=>{const m=new THREE.Mesh(S,M(c,r));m.scale.set(a,b,d);m.position.set(x,y,z);P.add(m);o.body.push(paint(m.material,c==='#ffe9d2'||c==='#ffb9ae'));return m;};
const mk5={
 /* 1 찹쌀구름: 말랑한 한 덩이, 작은 눈이 멀찍이 */
 mochi(){const o=mk(),sd=field([[0,-.1,.08,.62],[-.56,-.2,.02,.46],[.58,-.22,.02,.44],[-.36,.24,-.04,.4],[.24,.34,-.04,.47]],.17,-.56,.34),t=mix('#fffdf8','#a5cbe6');add(o,skin(sd,[0,0,0],(x,y,z,a)=>t(a*1.1)));face(o,sd,{ex:.36,ey:-.06,ew:.07,eh:.08,cx:.56,cy:-.22,cw:.12,my:-.13,mw:.06,sw:.085});
  o.sq=.05;o.sun=[.72,.78];return o;},
 /* 2 솜사탕구름: 잔 솜이 다닥다닥, 분홍→하늘 */
 candy(){const o=mk(),L=[[0,-.04,.14,.62]];[[-.62,-.2,.1,.3],[.62,-.22,.08,.31],[-.66,.14,-.06,.3],[.68,.12,-.06,.28],[-.42,.44,.04,.32],[.42,.42,.02,.33],[0,.62,-.02,.36],[-.34,-.36,.26,.27],[.34,-.38,.26,.27],[0,-.36,.3,.3],[-.2,.42,.26,.24],[.2,.44,.24,.25],[-.3,.1,-.4,.42],[.3,.1,-.4,.42]].forEach(q=>L.push(q));
  const sd=field(L,.08,-.56,.26),t=mix('#ffb3d3','#a3d8fb'),q=new THREE.Color(),d=new THREE.Color('#8f9fdc');add(o,skin(sd,[0,0,.02],(x,y,z,a)=>{const f=Math.max(0,1-Math.hypot(x/.62,(y+.02)/.52))*(z>.4?1:0);q.copy(t(.5-y*.75+x*.12)).lerp(new THREE.Color('#fff'),.12+Math.min(.62,f*1.7));return q.lerp(d,a*.42);}));
  face(o,sd,{ex:.25,ey:.02,ew:.105,eh:.135,two:1,cx:.42,cy:-.17,cw:.1,ck:'#ff8fb0',my:-.12,mw:.07});o.sq=.02;o.sun=[.74,.8];return o;},
 /* 3 양구름: 몽글한 털 + 크림색 얼굴·귀·발 */
 lamb(){const o=mk(),L=[[0,.06,-.12,.62]];for(let i=0;i<34;i++){const y=1-2*(i+.5)/34,r=Math.sqrt(1-y*y),a=i*2.39996,x=Math.cos(a)*r,z=Math.sin(a)*r;if(z>.55&&y<.45)continue;L.push([x*.74,.06+y*.58,z*.52-.12,.26]);}
  const sd=field(L,.07,-.62,.2),t=mix('#ffffff','#93c2e4');add(o,skin(sd,[0,.04,-.1],(x,y,z,a)=>t(a*.95)));
  const FC=[0,-.12,.36],fs=(x,y,z)=>(Math.hypot((x-FC[0])/1.16,y-FC[1],(z-FC[2])/.8)-.42)*.8,cr='#ffe9d2';ball(o,o.G,cr,...FC,.42*1.16,.42,.42*.8,.85);
  for(const s of [-1,1]){const e=new THREE.Group(),b=ball(o,e,cr,s*.15,0,0,.2,.095,.07),i=ball(o,e,'#ffb9ae',s*.16,-.005,.045,.13,.05,.035);e.position.set(s*.44,.02,.42);e.rotation.z=-s*.42;o.G.add(e);o.tick.push(T=>{e.rotation.z=-s*(.42+Math.max(0,Math.sin(T*2))*.22);});ball(o,o.G,'#ffe9d2',s*.3,-.64,.16,.13,.12,.15,.85);}
  for(const [x,y,r] of [[-.17,.3,.17],[.04,.34,.2],[.23,.28,.15]])ball(o,o.G,'#ffffff',x,y,.5,r,r*.92,r*.8);
  face(o,fs,{ex:.2,ey:-.08,ew:.07,eh:.1,cx:.33,cy:-.24,cw:.085,my:-.21,mw:.09,cat:1,sw:.08,mr:.018});o.sq=.016;o.sun=[.76,.84];o.dy=.02;return o;},
 /* 4 꼬마구름: 구름 머리에 비옷·장화 — 섬을 걸어 다닐 수도 있는 몸 */
 kid(){const o=mk(),sd=field([[0,.2,.08,.56],[-.46,.1,0,.36],[.48,.12,0,.36],[-.27,.56,-.02,.38],[.24,.64,-.04,.4]],.13,-.26,.3),t=mix('#ffffff','#8cc2e5');add(o,skin(sd,[0,.2,0],(x,y,z,a)=>t(a)));
  const c=new THREE.Mesh(new THREE.LatheGeometry([[0,-.72],[.2,-.72],[.37,-.7],[.395,-.665],[.37,-.6],[.29,-.4],[.2,-.2],[0,-.18]].map(p=>new THREE.Vector2(...p)),48),M('#5fb0e0',.55));c.geometry.computeVertexNormals();c.material.side=THREE.DoubleSide;o.G.add(c);o.i0=o.G.children.indexOf(c);
  for(const y of [-.42,-.57]){const b=new THREE.Mesh(S,M('#fff3d6',.4));b.scale.set(.032,.032,.02);b.position.set(0,y,y<-.5?.355:.302);o.G.add(b);}
  for(const s of [-1,1]){const a=new THREE.Group(),m=new THREE.Mesh(new THREE.CapsuleGeometry(.085,.16,8,20),M('#5fb0e0',.55));m.position.y=-.12;a.add(m);ball(o,a,'#ffffff',0,-.26,0,.088,.085,.088);a.position.set(s*.24,-.32,.04);o.G.add(a);o.tick.push((T,wx)=>{a.rotation.z=s*(.75+Math.sin(T*2+s)*.12)+(s>0&&wx==='clear'?1.2+Math.sin(T*4)*.28:0);});
   const L=new THREE.Group(),bt=M('#ffc53d',.35),b1=new THREE.Mesh(new THREE.CylinderGeometry(.105,.115,.2,24),bt),b2=new THREE.Mesh(S,bt);b1.position.y=.06;b2.scale.set(.13,.085,.18);b2.position.set(0,-.05,.05);const rm=new THREE.Mesh(new THREE.TorusGeometry(.105,.022,10,28),M('#ffdf85',.4));rm.rotation.x=Math.PI/2;rm.position.y=.15;L.add(b1,b2,rm);L.position.set(s*.16,-.84,.03);o.G.add(L);}
  o.low=o.G.children.slice(o.i0);/* 시계에 얹을 땐 머리만 */
  face(o,sd,{ex:.2,ey:.15,ew:.08,eh:.11,cx:.36,cy:.0,cw:.09,my:.04,mw:.065,sw:.085,r:.021,mr:.02});o.sq=.014;o.sun=[.78,.86];o.crop=[.17,.0,.72];o.drop=.34;return o;},
 /* 5 꼬리구름: 전통 구름무늬의 소용돌이와 흘러가는 꼬리 */
 curl(){const o=mk(),sd=field([[0,-.02,.1,.6],[-.66,-.12,.04,.42],[.68,-.16,.02,.38],[.05,.4,.02,.5]],.13,-.54,.3),t=mix('#ffffff','#8cc4e8');add(o,skin(sd,[0,0,0],(x,y,z,a)=>t(a)));
  const sweep=(pts,rad,c0,c1)=>{/* 굵기가 변하는 관 */const cv=new THREE.CatmullRomCurve3(pts),n=90,m=22,P=[],C=[],I=[],q=mix(c0,c1),f=cv.computeFrenetFrames(n,false);for(let i=0;i<=n;i++){const u=i/n,p=cv.getPointAt(u),r=rad(u);for(let j=0;j<=m;j++){const a=j/m*TAU,d=V().addScaledVector(f.normals[i],Math.cos(a)).addScaledVector(f.binormals[i],Math.sin(a));P.push(p.x+d.x*r,p.y+d.y*r,p.z+d.z*r*.95);const k=q(u*.75+Math.max(0,-d.y)*.3);C.push(k.r,k.g,k.b);}}
   for(let i=0;i<n;i++)for(let j=0;j<m;j++){const a=i*(m+1)+j,b=a+m+1;I.push(a,b,a+1,b,b+1,a+1);}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('color',new THREE.Float32BufferAttribute(C,3));g.setIndex(I);g.computeVertexNormals();const e=new THREE.Mesh(g,M('#fff',.9,{vertexColors:true,side:THREE.DoubleSide}));add(o,e);
   for(const u of [0,1]){const s=new THREE.Mesh(S,M(u?c1:c0,.9));s.scale.setScalar(rad(u));s.position.copy(cv.getPointAt(u));add(o,s);if(u)s.material.color.copy(q(.8)),paint(s.material);}return e;};
  const LN=M('#6db4e2',.7),scroll=(cx,cy,R,a0,dir,turn,r)=>{/* 겉면을 따라 감기는 소용돌이 선 */const L=[];for(let i=0;i<=44;i++){const u=i/44,a=a0+dir*u*turn,q=R*(1-u*.88);const x=cx+Math.cos(a)*q,y=cy+Math.sin(a)*q;L.push(V(x,y,zAt(sd,x,y)+.008));}const g=new THREE.Group(),cv=new THREE.CatmullRomCurve3(L);g.add(new THREE.Mesh(new THREE.TubeGeometry(cv,120,r,10),LN));for(const e of [L[0],L[44]]){const b=new THREE.Mesh(S,LN);b.scale.setScalar(r);b.position.copy(e);g.add(b);}o.G.add(g);};paint(LN);o.body.push(LN);
  scroll(-.72,-.1,.27,Math.PI*1.45,-1,Math.PI*3.1,.032);scroll(.74,-.15,.235,-Math.PI*.45,1,Math.PI*3.1,.03);scroll(.05,.53,.27,Math.PI*1.2,-1,Math.PI*3.1,.032);
  sweep([V(.55,-.3,-.12),V(.9,-.42,-.1),V(1.1,-.36,-.06),V(1.26,-.2,0),V(1.34,.02,.02)],u=>.21*Math.pow(1-u,.65)+.03,'#ffffff','#7cc0ea');
  sweep([V(-.2,-.42,-.1),V(.2,-.62,-.05),V(.56,-.7,0),V(.88,-.66,.02),V(1.08,-.56,.02)],u=>.13*Math.pow(1-u,.6)+.025,'#ffffff','#7cc0ea');
  face(o,sd,{ex:.2,ey:-.03,ew:.08,eh:.108,cx:.34,cy:-.21,cw:.085,my:-.14,mw:.07,sw:.085,r:.021,mr:.021});o.sq=.018;o.sun=[-.62,.86];o.dx=-.14;return o;}};
/* 공통: 해·달·비·눈 */
const props=o=>{const [sx,sy]=o.sun,sun=new THREE.Group(),sm=M('#ffc13d',.55,{emissive:'#ff9d1a',emissiveIntensity:.28}),b=new THREE.Mesh(S,sm);b.scale.set(.33,.33,.28);sun.add(b);for(let i=0;i<9;i++){const a=i/9*TAU,q=new THREE.Mesh(new THREE.CapsuleGeometry(.047,.08,6,12),sm);q.position.set(Math.cos(a)*.49,Math.sin(a)*.49,0);q.rotation.z=a-Math.PI/2;sun.add(q);}sun.position.set(sx,sy,-.6);
 const sh=new THREE.Shape(),R=.38,A=Math.PI*1.72,B=Math.PI*.32;sh.absarc(0,0,R,B,A,false);sh.bezierCurveTo(-.1,-.19,-.1,.19,Math.cos(B)*R,Math.sin(B)*R);const e=new THREE.ExtrudeGeometry(sh,{depth:.06,bevelEnabled:true,bevelThickness:.07,bevelSize:.06,bevelSegments:8,curveSegments:40});e.center();const moon=new THREE.Mesh(e,M('#ffd978',.5,{emissive:'#e8a83a',emissiveIntensity:.25}));moon.position.set(sx*1.12,sy,-.45);
 const dg=new THREE.LatheGeometry([...Array(19)].map((_,i)=>{const a=i/18*Math.PI;return new THREE.Vector2(.092*Math.sin(a)*Math.pow(1-i/18*.9,.55),-.1*Math.cos(a)+(i>9?Math.pow((i-9)/9,2)*.06:0));}),24),dm=M('#58b4ea',.18,{emissive:'#2f8fd0',emissiveIntensity:.2}),fm=M('#8fd0f2',.6,{emissive:'#5fb4e4',emissiveIntensity:.25});
 const X=o.drop?[[-.74,.1],[-.52,.6],[.56,.3],[.78,.85]]:[[-.5,.1],[-.17,.6],[.2,.3],[.52,.85]],y0=o.drop?-.05:-.5;const dr=X.map(([x])=>{const m=new THREE.Mesh(dg,dm);m.position.set(x,0,.1);return m;}),fl=X.map(([x])=>{const q=new THREE.Group();for(let i=0;i<3;i++){const m=new THREE.Mesh(new THREE.CapsuleGeometry(.027,.15,4,8),fm);m.rotation.z=i*Math.PI/3;q.add(m);}q.position.set(x,0,.1);return q;});
 o.W.add(sun,moon,...dr,...fl);o.pr=(T,u,wx,nt)=>{sun.visible=!nt&&wx==='clear';sun.rotation.z=u*TAU/9;moon.visible=nt;moon.rotation.set(0,Math.sin(T)*.3,-.35);dr.forEach((m,i)=>{m.visible=wx==='rain';const f=(u*3+X[i][1])%1;m.position.y=y0-f*.52;m.scale.setScalar(Math.min(1,f*5,(1-f)*5)*1.1+.001);});fl.forEach((m,i)=>{m.visible=wx==='snow';const f=(u+X[i][1])%1;m.position.y=y0-f*.52;m.position.x=X[i][0]+Math.sin(T+i*2)*.05;m.rotation.z=T/6;m.scale.setScalar(Math.min(1,f*6,(1-f)*6)*1.15+.001);});};};
const sc=new THREE.Scene(),hl=new THREE.HemisphereLight('#ffffff','#a9d2ef',2.1),dl=new THREE.DirectionalLight('#fff3dd',1.55),bl=new THREE.DirectionalLight('#8cc8f5',.8);dl.position.set(-2.4,4,4);bl.position.set(3,-1,-2);sc.add(hl,dl,bl);
const cm=new THREE.PerspectiveCamera(20,1,.1,30),NT=new THREE.Color('#d2dcf4'),SN=new THREE.Color('#efe4ee'),RN=new THREE.Color('#c9d8e6');
export const KEYS=['mochi','candy','lamb','kid','curl'];
const O={};export const get=k=>{if(!O[k]){O[k]=mk5[k]();props(O[k]);}return O[k];};
/* u 0~1 한 바퀴, wx clear|rain|snow, nt 밤, ry 손으로 돌린 각, jp 0~1 튀기 */
export const draw=(rr,k,u,wx,nt,ry=0,jp=0)=>{const o=get(k),T=TAU*u,wet=wx!=='clear'&&!o.drop;hl.intensity=nt?1.75:2.1;for(const m of o.body)m.color.copy(m.userData.c0).multiply(nt?(m.userData.sk?SN:NT):wx==='rain'&&!m.userData.sk?RN:WH.color);
 let q=Math.sin(T*2)*o.sq,j=0;if(jp>0){j=Math.sin(Math.min(1,Math.max(0,(jp-.2)/.6))*Math.PI)*.22;q+=jp<.2?Math.sin(jp/.2*Math.PI)*.13:jp>.8?Math.sin((jp-.8)/.2*Math.PI)*.08:-.06*Math.sin((jp-.2)/.6*Math.PI);}
 o.G.scale.set(1+q,1-q,1+q);o.G.position.set(o.dx||0,(o.drop?.06:Math.sin(T)*.035)+(wet?.16:0)+j+(o.dy||0),0);o.G.rotation.set(Math.sin(T+1)*.03,Math.sin(T)*(nt?.1:.24)+ry,Math.sin(T)*.025);
 const bk=!nt&&Math.abs(u-.62)<.03;o.eyes.forEach(e=>e.visible=!nt&&!bk);o.shut.forEach(e=>e.visible=nt||bk);o.tick.forEach(f=>f(T,nt?'':wx));o.pr(T,u,wx,nt);
 cm.position.set(0,.5,7.7);cm.lookAt(.03,.1,0);sc.add(o.W);rr.render(sc,cm);sc.remove(o.W);return o;};
