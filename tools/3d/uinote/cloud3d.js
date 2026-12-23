/* 구름이 3D(2026-12-23 확정: 시안 4번 '꼬마구름', 몸 없이 구름만). 둥근 덩이를 부드럽게 이은 몸을 한 번 빚고,
   기본 동작과 표정 동작을 그림 묶음으로 구워 note.js가 돌린다. 굽고 나면 옮겨 그리기만 한다. 시안 전체는 uinote/sian/ */
window.__CLD=(THREE)=>{
const V=(x,y,z)=>new THREE.Vector3(x,y,z),TAU=Math.PI*2,S=new THREE.SphereGeometry(1,32,24);
const M=(c,r=.6,x={})=>new THREE.MeshStandardMaterial({color:c,roughness:r,metalness:0,toneMapped:false,...x});
const smin=(a,b,k)=>{const h=Math.max(k-Math.abs(a-b),0)/k;return Math.min(a,b)-h*h*k*.25;};
const field=(LB,K,fy=-9,fk=.3)=>(x,y,z)=>{let d=9;for(const [a,b,c,r] of LB)d=smin(d,Math.hypot(x-a,y-b,z-c)-r,K);const f=fy-y,h=Math.max(fk-Math.abs(d-f),0)/fk;return Math.max(d,f)+h*h*fk*.25;};
const nrm=(sd,x,y,z,o)=>{const e=.004;return o.set(sd(x+e,y,z)-sd(x-e,y,z),sd(x,y+e,z)-sd(x,y-e,z),sd(x,y,z+e)-sd(x,y,z-e)).normalize();};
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
const paint=(m,c)=>{m.userData.c0=m.color.clone();m.userData.sk=c;return m;};
const add=(o,m)=>{o.body.push(paint(m.material));o.G.add(m);return m;};
/* 굵기가 변하는 관 */
const sweep=(o,P0,pts,rad,m)=>{const cv=new THREE.CatmullRomCurve3(pts),n=60,k=26,P=[],I=[],f=cv.computeFrenetFrames(n,false);for(let i=0;i<=n;i++){const u=i/n,p=cv.getPointAt(u),r=rad(u);for(let j=0;j<=k;j++){const a=j/k*TAU,d=V().addScaledVector(f.normals[i],Math.cos(a)).addScaledVector(f.binormals[i],Math.sin(a));P.push(p.x+d.x*r,p.y+d.y*r,p.z+d.z*r);}}for(let i=0;i<n;i++)for(let j=0;j<k;j++){const a=i*(k+1)+j,b=a+k+1;I.push(a,a+1,b,b,a+1,b+1);}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setIndex(I);g.computeVertexNormals();m.side=THREE.DoubleSide;const e=new THREE.Mesh(g,m);P0.add(e);return e;};
const lathe=(L,m,rib)=>{const g=new THREE.LatheGeometry(new THREE.SplineCurve(L.map(p=>new THREE.Vector2(...p))).getPoints(48),96),P=g.attributes.position;if(rib)for(let i=0;i<P.count;i++){const x=P.getX(i),z=P.getZ(i),q=1+rib*Math.cos(Math.atan2(z,x)*22)*Math.min(1,Math.hypot(x,z)*5);P.setX(i,x*q);P.setZ(i,z*q);}g.computeVertexNormals();m.side=THREE.DoubleSide;return new THREE.Mesh(g,m);};
/* 날씨 모자: 비 = 노란 비모자, 눈 = 털모자, 밤 = 잠모자 */
const hats=(o,sd,x,z,k)=>{const T=new THREE.Group();{/* 머리 꼭대기의 기울기에 맞춰 앉히고, 모자 몸통이 살에 파묻히지 않을 때까지 올린다 */let y=1.6;for(let i=0;i<90;i++)y-=sd(x,y,z)*.7;const n=V(),q=V();for(let i=0;i<12;i++){const a=i/12*TAU,X=x+Math.cos(a)*.3*k,Z=z+Math.sin(a)*.3*k;let Y=1.6;for(let j=0;j<90;j++)Y-=Math.max(sd(X,Y,Z),-.2)*.7;n.add(nrm(sd,X,Y,Z,q));}n.normalize();n.z=Math.max(-.12,Math.min(.2,n.z*.6));n.normalize();T.quaternion.setFromUnitVectors(V(0,1,0),n);T.scale.setScalar(k);
  let up=-.45;const p=V();for(;up<.3;up+=.01){let ok=1;for(const [r,h] of [[.333,.045],[.33,.11],[.262,.25],[.13,.335]])for(let i=0;i<16&&ok;i++){const a=i/16*TAU;p.set(Math.cos(a)*r*k,h*k,Math.sin(a)*r*k).applyQuaternion(T.quaternion);if(sd(x+n.x*up+p.x,y+n.y*up+p.y,z+n.z*up+p.z)<.004)ok=0;}if(ok)break;}T.position.set(x+n.x*up,y+n.y*up,z+n.z*up);let ex=0;for(;ex<.13;ex+=.01){let ok=1;for(let i=0;i<24&&ok;i++){const a=i/24*TAU;p.set(Math.cos(a)*.5*k,-.05*k,Math.sin(a)*.5*k).applyQuaternion(T.quaternion);const e=up+ex;if(sd(x+n.x*e+p.x,y+n.y*e+p.y,z+n.z*e+p.z)<0)ok=0;}if(ok)break;}T.userData.ex=ex/k;}o.G.add(T);const H={};
 {const g=H.rain=new THREE.Group();g.position.y=T.userData.ex;const m=M('#ffc83a',.35);g.add(lathe([[.001,.36],[.13,.345],[.26,.26],[.325,.11],[.345,.02],[.43,-.035],[.52,-.095],[.525,-.115],[.43,-.08],[.33,-.1]],m));const b=lathe([[.347,.055],[.362,.04],[.364,.015],[.35,.0]],M('#ef9f1f',.5));g.add(b);}
 {const g=H.snow=new THREE.Group();g.add(lathe([[.001,.35],[.13,.335],[.26,.25],[.33,.1],[.345,-.02]],M('#ea6a57',.9),.018));g.add(lathe([[.335,.06],[.375,.05],[.39,-.01],[.375,-.075],[.33,-.085]],M('#fff3df',.95),.03));const w=M('#fff3df',.95);for(let i=0;i<16;i++){const y_=1-2*(i+.5)/16,r=Math.sqrt(1-y_*y_),a=i*2.4,b=new THREE.Mesh(S,w);b.scale.setScalar(.055);b.position.set(Math.cos(a)*r*.065,.4+y_*.065,Math.sin(a)*r*.065);g.add(b);}}
 {const g=H.nt=new THREE.Group();sweep(o,g,[V(0,-.06,0),V(0,.12,0),V(-.05,.3,.02),V(-.22,.44,.05),V(-.44,.38,.09),V(-.55,.18,.12)],u=>.345*Math.pow(1-u,.8)+.035,M('#6f8ee0',.85));g.add(lathe([[.33,.05],[.375,.04],[.39,-.015],[.375,-.075],[.33,-.085]],M('#fff3df',.95)));const p=new THREE.Mesh(S,M('#ffd45e',.6));p.scale.setScalar(.085);p.position.set(-.56,.12,.12);g.add(p);}
 for(const q in H)T.add(H[q]);o.hat=q=>{for(const h in H)H[h].visible=h===q;};};
const HEAD=[[0,-.12,.1,.6],[-.52,-.2,.02,.4],[.54,-.19,.02,.41],[-.3,.3,-.02,.42],[.26,.39,-.04,.45]];

const o=mk(),sd=field(HEAD,.13,-.56,.32),wt=mix('#ffffff','#8cc2e5');add(o,skin(sd,[0,0,0],(x,y,z,a)=>wt(a)));
/* 얼굴: 눈(뜬·감은·웃는) × 좌우, 입(미소·활짝·동그란) */
const F={ex:.225,ey:-.1,ew:.096,eh:.13},eye=[],shut=[],joy=[],put=(m,x,y,up)=>{o.G.add(on(sd,m,x,y,up));return m;};
for(const s of [-1,1]){const e=new THREE.Group(),n=new THREE.Group(),b=new THREE.Mesh(S,DK),w=new THREE.Mesh(S,WH);b.scale.set(F.ew,F.eh,.036);w.scale.set(F.ew*.33,F.eh*.29,.012);w.position.set(-F.ew*.3,F.eh*.4,.032);n.add(b,w);e.add(n);put(e,s*F.ex,F.ey,0);eye.push(n);
 const a=arc(sd,s*F.ex,F.ey,.1,-.06,.025),j=arc(sd,s*F.ex,F.ey-.035,.1,.085,.026);o.G.add(a,j);shut.push(a);joy.push(j);const k=new THREE.Mesh(S,M('#ff9f94',.9,{transparent:true,opacity:.85}));k.scale.set(.108,.067,.012);put(k,s*.4,-.28,.001);}
const smile=arc(sd,0,-.215,.078,-.055,.024);o.G.add(smile);
const IN=M('#6b2f35',.6),TG=M('#ff8f8f',.7),open=new THREE.Group(),oh=new THREE.Group();
{const q=new THREE.Shape();q.moveTo(-.1,.035);q.quadraticCurveTo(0,.012,.1,.035);q.bezierCurveTo(.105,-.075,.05,-.115,0,-.115);q.bezierCurveTo(-.05,-.115,-.105,-.075,-.1,.035);const e=new THREE.ExtrudeGeometry(q,{depth:.006,bevelEnabled:true,bevelThickness:.006,bevelSize:.012,bevelSegments:4,curveSegments:24}),t=new THREE.Mesh(S,TG);t.scale.set(.052,.034,.01);t.position.set(0,-.078,.014);open.add(new THREE.Mesh(e,IN),t);put(open,0,-.235,.012);}
{const b=new THREE.Mesh(S,IN),t=new THREE.Mesh(S,TG);b.scale.set(.062,.075,.018);t.scale.set(.036,.026,.01);t.position.set(0,-.036,.014);oh.add(b,t);put(oh,0,-.255,.002);}
/* 잠꼬대 방울 */const bub=new THREE.Group();{const b=new THREE.Mesh(S,M('#c9ecff',.1,{transparent:true,opacity:.62,depthWrite:false})),h=new THREE.Mesh(S,WH);b.scale.setScalar(.2);b.position.set(.13,-.1,.12);h.scale.set(.035,.05,.03);h.position.set(.06,-.01,.27);bub.add(b,h);put(bub,.07,-.2,.01);bub.quaternion.identity();}
hats(o,sd,.2,0,1);o.G.children[o.G.children.length-1].children[2].scale.setScalar(.88);/* 잠모자는 키가 커서 조금 작게 */o.sun=[-.64,.72];
const props=o=>{const [sx,sy]=o.sun,sun=new THREE.Group(),sm=M('#ffc13d',.55,{emissive:'#ff9d1a',emissiveIntensity:.28}),b=new THREE.Mesh(S,sm);b.scale.set(.33,.33,.28);sun.add(b);for(let i=0;i<9;i++){const a=i/9*TAU,q=new THREE.Mesh(new THREE.CapsuleGeometry(.047,.08,6,12),sm);q.position.set(Math.cos(a)*.49,Math.sin(a)*.49,0);q.rotation.z=a-Math.PI/2;sun.add(q);}sun.position.set(sx,sy,-.6);
 const sh=new THREE.Shape(),R=.38,A=Math.PI*1.72,B=Math.PI*.32;sh.absarc(0,0,R,B,A,false);sh.bezierCurveTo(-.1,-.19,-.1,.19,Math.cos(B)*R,Math.sin(B)*R);const e=new THREE.ExtrudeGeometry(sh,{depth:.06,bevelEnabled:true,bevelThickness:.07,bevelSize:.06,bevelSegments:8,curveSegments:40});e.center();const moon=new THREE.Mesh(e,M('#ffd978',.5,{emissive:'#e8a83a',emissiveIntensity:.25}));moon.position.set(sx*1.12,sy,-.45);
 const dg=new THREE.LatheGeometry([...Array(19)].map((_,i)=>{const a=i/18*Math.PI;return new THREE.Vector2(.092*Math.sin(a)*Math.pow(1-i/18*.9,.55),-.1*Math.cos(a)+(i>9?Math.pow((i-9)/9,2)*.06:0));}),24),dm=M('#58b4ea',.18,{emissive:'#2f8fd0',emissiveIntensity:.2}),fm=M('#8fd0f2',.6,{emissive:'#5fb4e4',emissiveIntensity:.25});
 const X=o.drop?[[-.74,.1],[-.52,.6],[.56,.3],[.78,.85]]:[[-.5,.1],[-.17,.6],[.2,.3],[.52,.85]],y0=o.drop?-.05:-.5;const dr=X.map(([x])=>{const m=new THREE.Mesh(dg,dm);m.position.set(x,0,.1);return m;}),fl=X.map(([x])=>{const q=new THREE.Group();for(let i=0;i<3;i++){const m=new THREE.Mesh(new THREE.CapsuleGeometry(.027,.15,4,8),fm);m.rotation.z=i*Math.PI/3;q.add(m);}q.position.set(x,0,.1);return q;});
 o.W.add(sun,moon,...dr,...fl);o.pr=(T,u,wx,nt)=>{sun.visible=!nt&&wx==='clear';sun.rotation.z=u*TAU/9;moon.visible=nt;moon.rotation.set(0,Math.sin(T)*.3,-.35);dr.forEach((m,i)=>{m.visible=wx==='rain';const f=(u*3+X[i][1])%1;m.position.y=y0-f*.52;m.scale.setScalar(Math.min(1,f*5,(1-f)*5)*1.1+.001);});fl.forEach((m,i)=>{m.visible=wx==='snow';const f=(u+X[i][1])%1;m.position.y=y0-f*.52;m.position.x=X[i][0]+Math.sin(T+i*2)*.05;m.rotation.z=T/6;m.scale.setScalar(Math.min(1,f*6,(1-f)*6)*1.15+.001);});};};
props(o);

const sc=new THREE.Scene(),hl=new THREE.HemisphereLight('#ffffff','#a9d2ef',2.1),dl=new THREE.DirectionalLight('#fff3dd',1.55),bl=new THREE.DirectionalLight('#8cc8f5',.8);dl.position.set(-2.4,4,4);bl.position.set(3,-1,-2);sc.add(hl,dl,bl,o.W);
const cm=new THREE.PerspectiveCamera(20,1,.1,30);cm.position.set(0,.45,6.95);cm.lookAt(0,.17,0);
const NT=new THREE.Color('#d2dcf4'),RN=new THREE.Color('#d3dfeb'),ez=(a,b,x)=>{x=Math.max(0,Math.min(1,(x-a)/(b-a)));return x*x*(3-2*x);},hump=(a,b,c,d,x)=>ez(a,b,x)*(1-ez(c,d,x));
/* 표정 동작: [장수, (v 0~1, q 자세)] — 처음과 끝은 기본 동작의 첫 장과 같아 끊기지 않는다 */
const CLIP={
 joy:[18,(v,q)=>{q.e=v>.06&&v<.9?'joy':0;q.m=v>.06&&v<.86?'open':0;const j=Math.max(0,Math.sin(ez(.18,.72,v)*Math.PI));q.y=j*.16;q.s=hump(0,.1,.12,.24,v)*.13-j*.07+hump(.68,.76,.78,.94,v)*.1;q.rz=Math.sin(v*TAU*1.5)*.09*(1-v);}],
 wink:[20,(v,q)=>{const h=hump(.05,.25,.7,.95,v);q.rz=-h*.14;q.ry=h*.16;if(v>.22&&v<.78)q.w=1;}],
 look:[44,(v,q)=>{const a=hump(.03,.16,.36,.5,v),b=hump(.5,.63,.84,.97,v);q.ry=-a*.33+b*.33;q.ex=(-a+b)*.022;q.rz=(a-b)*.05;q.b=v>.41&&v<.46||v>.9&&v<.94;}],
 yawn:[40,(v,q)=>{const h=hump(.08,.35,.62,.8,v);if(v>.12&&v<.92)q.e='shut';if(h>.12){q.m='oh';q.mo=.5+h*1.15;}q.s=-h*.075;q.rx=-h*.13;}],
 wow:[18,(v,q)=>{const h=hump(0,.14,.6,.95,v);q.ek=1+h*.24;if(v>.05&&v<.85){q.m='oh';q.mo=.85;}q.y=Math.sin(ez(0,.4,v)*Math.PI)*.1;q.s=-h*.04;}],
 shake:[24,(v,q)=>{const h=hump(.04,.16,.55,.95,v);q.ry=Math.sin(v*TAU*4)*.42*h;q.rz=Math.sin(v*TAU*4+.9)*.07*h;q.s=h*.03;if(v>.08&&v<.8)q.e='shut';}],
 brr:[48,(v,q)=>{const h=hump(.04,.14,.72,.92,v);q.x=Math.sin(v*TAU*17)*.022*h;q.s=h*.055;if(v>.08&&v<.84){q.e='shut';q.m='oh';q.mo=.5;}}],
 zzz:[64,(v,q)=>{q.bu=v<.66?ez(.04,.6,v)*(1+Math.sin(v*40)*.02):0;q.s=-Math.sin(ez(.04,.6,v)*Math.PI)*.03;if(v>=.66&&v<.86){q.e='open';q.ek=1+hump(.65,.69,.72,.84,v)*.18;q.m='oh';q.mo=.6;q.y=Math.sin(ez(.66,.76,v)*Math.PI)*.05;}}]};
const NF=48;
/* k = '밤 0·1'+날씨, c = 동작 이름('' 기본), i = 몇째 장 */
const draw=(rr,k,c,i)=>{const nt=k[0]==='1',wx=k.slice(1),C=CLIP[c],u=C?0:i/NF,T=TAU*u,q={e:0,m:0,x:0,y:0,s:0,rx:0,ry:0,rz:0,ex:0,ek:1,mo:1,bu:0};
 if(C)C[1](i/C[0],q);else{q.ry=Math.sin(T)*(nt?.08:.2);q.rz=Math.sin(T)*.025;q.s=Math.sin(T*2)*(nt?.03:.018);q.b=!nt&&(i===29||i===30||i===36);}
 hl.intensity=nt?1.75:2.1;for(const m of o.body)m.color.copy(m.userData.c0).multiply(nt?NT:wx==='rain'?RN:WH.color);
 const e=q.e||(nt||q.b?'shut':'open');for(const j of [0,1]){const z=q.w&&j?'joy':e;eye[j].visible=z==='open';eye[j].scale.setScalar(q.ek);eye[j].position.x=q.ex;shut[j].visible=z==='shut';joy[j].visible=z==='joy';}
 smile.visible=!q.m;open.visible=q.m==='open';oh.visible=q.m==='oh';oh.scale.setScalar(q.mo);bub.visible=q.bu>.05;bub.scale.setScalar(Math.max(.01,q.bu));
 o.hat(nt?'nt':wx);o.G.scale.set(1+q.s,1-q.s,1+q.s);o.G.position.set(q.x,q.y,0);o.G.rotation.set(q.rx,q.ry,q.rz);{/* 비·눈은 동작이 끝나는 장에서 처음 모습으로 돌아와야 끊기지 않는다 */const w=C?(wx==='rain'?i/C[0]*Math.max(1,Math.round(C[0]/16))/3:i/C[0]):u;o.pr(TAU*w,w,wx,nt);}rr.render(sc,cm);};
return {NF,len:c=>c?CLIP[c][0]:NF,draw};};
