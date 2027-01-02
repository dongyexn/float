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
/* 모자: 비 = 노란 비모자, 눈 = 털모자, 밤 = 잠모자, 여름 맑은 낮 = 밀짚모자 */
const hats=(o,sd,x,z,k)=>{const T=new THREE.Group();{/* 머리 꼭대기의 기울기에 맞춰 앉히고, 모자 몸통이 살에 파묻히지 않을 때까지 올린다 */let y=1.6;for(let i=0;i<90;i++)y-=sd(x,y,z)*.7;const n=V(),q=V();for(let i=0;i<12;i++){const a=i/12*TAU,X=x+Math.cos(a)*.3*k,Z=z+Math.sin(a)*.3*k;let Y=1.6;for(let j=0;j<90;j++)Y-=Math.max(sd(X,Y,Z),-.2)*.7;n.add(nrm(sd,X,Y,Z,q));}n.normalize();n.z=Math.max(-.12,Math.min(.2,n.z*.6));n.normalize();T.quaternion.setFromUnitVectors(V(0,1,0),n);T.scale.setScalar(k);
  let up=-.45;const p=V();for(;up<.3;up+=.01){let ok=1;for(const [r,h] of [[.333,.045],[.33,.11],[.262,.25],[.13,.335]])for(let i=0;i<16&&ok;i++){const a=i/16*TAU;p.set(Math.cos(a)*r*k,h*k,Math.sin(a)*r*k).applyQuaternion(T.quaternion);if(sd(x+n.x*up+p.x,y+n.y*up+p.y,z+n.z*up+p.z)<.004)ok=0;}if(ok)break;}T.position.set(x+n.x*up,y+n.y*up,z+n.z*up);let ex=0;for(;ex<.13;ex+=.01){let ok=1;for(let i=0;i<24&&ok;i++){const a=i/24*TAU;p.set(Math.cos(a)*.5*k,-.05*k,Math.sin(a)*.5*k).applyQuaternion(T.quaternion);const e=up+ex;if(sd(x+n.x*e+p.x,y+n.y*e+p.y,z+n.z*e+p.z)<0)ok=0;}if(ok)break;}T.userData.ex=ex/k;}o.G.add(T);o.hatT=T;const H={};
 {const g=H.rain=new THREE.Group();g.position.y=T.userData.ex;const m=M('#ffc83a',.35);g.add(lathe([[.001,.36],[.13,.345],[.26,.26],[.325,.11],[.345,.02],[.43,-.035],[.52,-.095],[.525,-.115],[.43,-.08],[.33,-.1]],m));const b=lathe([[.347,.055],[.362,.04],[.364,.015],[.35,.0]],M('#ef9f1f',.5));g.add(b);}
 {const g=H.snow=new THREE.Group();g.add(lathe([[.001,.35],[.13,.335],[.26,.25],[.33,.1],[.345,-.02]],M('#ea6a57',.9),.018));g.add(lathe([[.335,.06],[.375,.05],[.39,-.01],[.375,-.075],[.33,-.085]],M('#fff3df',.95),.03));const w=M('#fff3df',.95);for(let i=0;i<16;i++){const y_=1-2*(i+.5)/16,r=Math.sqrt(1-y_*y_),a=i*2.4,b=new THREE.Mesh(S,w);b.scale.setScalar(.055);b.position.set(Math.cos(a)*r*.065,.4+y_*.065,Math.sin(a)*r*.065);g.add(b);}}
 {const g=H.nt=new THREE.Group();sweep(o,g,[V(0,-.06,0),V(0,.12,0),V(-.05,.3,.02),V(-.22,.44,.05),V(-.44,.38,.09),V(-.55,.18,.12)],u=>.345*Math.pow(1-u,.8)+.035,M('#6f8ee0',.85));g.add(lathe([[.33,.05],[.375,.04],[.39,-.015],[.375,-.075],[.33,-.085]],M('#fff3df',.95)));const p=new THREE.Mesh(S,M('#ffd45e',.6));p.scale.setScalar(.085);p.position.set(-.56,.12,.12);g.add(p);}
 /* 밀짚모자: 오른쪽 볼록한 머리(가운데 .26 .39, 반지름 .45)에 폭 눌러쓰고 오른쪽으로 기울인다. 챙은 구름에 닿는 곳에서 살을 따라 들린다 */
 const SW=new THREE.Group();{const ax=V(.27,1,.1).normalize();SW.quaternion.setFromUnitVectors(V(0,1,0),ax);SW.position.set(.26,.39,-.04).addScaledVector(ax,.225);o.G.add(SW);const g=H.straw=new THREE.Group();const cv=document.createElement('canvas');cv.width=cv.height=64;const c=cv.getContext('2d');c.fillStyle='#f1cf83';c.fillRect(0,0,64,64);for(let y=0;y<4;y++)for(let x=0;x<4;x++){const e=(x+y)%2;c.fillStyle=e?'#f9e0a2':'#e2b661';c.beginPath();c.ellipse(x*16+8,y*16+8,e?8.500:6,e?5:7.500,0,0,7);c.fill();c.fillStyle='rgba(150,100,35,.28)';c.fillRect(x*16,y*16+14.500,16,1.500);}const tx=new THREE.CanvasTexture(cv);tx.wrapS=tx.wrapT=THREE.RepeatWrapping;tx.repeat.set(24,9);tx.colorSpace=THREE.SRGBColorSpace;tx.anisotropy=4;
  const hm=lathe([[.001,.4],[.17,.392],[.31,.33],[.375,.19],[.41,.04],[.47,-.005],[.6,-.04],[.74,-.06],[.755,-.078],[.62,-.07],[.45,-.04]],new THREE.MeshStandardMaterial({map:tx,bumpMap:tx,bumpScale:1.2,roughness:.9,toneMapped:false})),P=hm.geometry.attributes.position,p=V();for(let i=0;i<P.count;i++){const x=P.getX(i),z=P.getZ(i),r=Math.hypot(x,z);if(r<.43)continue;let y=P.getY(i)+Math.sin(Math.atan2(z,x)*2+.6)*.018*(r-.43)*3;for(let k=0;k<40;k++){p.set(x,y,z).applyQuaternion(SW.quaternion).add(SW.position);if(sd(p.x,p.y,p.z)>.02)break;y+=.01;}P.setY(i,y);}hm.geometry.computeVertexNormals();g.add(hm);
  g.add(lathe([[.372,.205],[.392,.19],[.424,.06],[.424,.035],[.4,.03]],M('#e4573f',.7)));}
 for(const q in H)(q==='straw'?SW:T).add(H[q]);for(const h in H){H[h].userData={y:H[h].position.y,k:H[h].scale.x};}/* v 0 = 머리 위로 벗겨짐, 1 = 씀. up = 어디까지 떠 있나 */o.hat=(h,l,up,rz)=>{const g=H[h],d=g.userData;g.visible=l>.02;g.position.y=d.y+up;g.scale.setScalar(d.k*l);g.rotation.z=rz;};o.hatK=Object.keys(H);};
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
hats(o,sd,.2,0,1);o.hatT.children[2].scale.setScalar(.88);/* 잠모자는 키가 커서 조금 작게 */o.sun=[-.64,.72];
const props=o=>{const [sx,sy]=o.sun,K=window.__SKO(THREE),sun=new THREE.Group(),sr=K.rays(),moon=new THREE.Group(),mf=K.full(.45),mc=K.cres(.6);/* 하늘과 같은 모델(skyobj.js) */
 for(const m of [K.body(),sr]){m.scale.setScalar(.55);sun.add(m);}sun.position.set(sx,sy,-.6);mf.scale.setScalar(.47);mc.scale.setScalar(.52);moon.add(mf,mc);moon.position.set(sx*1.12,sy,-.45);o.moonF=f=>{mf.visible=f;mc.visible=!f;};o.moonF(false);
 const dg=new THREE.LatheGeometry([...Array(19)].map((_,i)=>{const a=i/18*Math.PI;return new THREE.Vector2(.092*Math.sin(a)*Math.pow(1-i/18*.9,.55),-.1*Math.cos(a)+(i>9?Math.pow((i-9)/9,2)*.06:0));}),24),dm=M('#58b4ea',.18,{emissive:'#2f8fd0',emissiveIntensity:.2}),fm=M('#8fd0f2',.6,{emissive:'#5fb4e4',emissiveIntensity:.25});
 const X=o.drop?[[-.74,.1],[-.52,.6],[.56,.3],[.78,.85]]:[[-.5,.1],[-.17,.6],[.2,.3],[.52,.85]],y0=o.drop?-.05:-.5;const dr=X.map(([x])=>{const m=new THREE.Mesh(dg,dm);m.position.set(x,0,.1);return m;}),fl=X.map(([x])=>{const q=new THREE.Group();for(let i=0;i<3;i++){const m=new THREE.Mesh(new THREE.CapsuleGeometry(.027,.15,4,8),fm);m.rotation.z=i*Math.PI/3;q.add(m);}q.position.set(x,0,.1);return q;});
 o.W.add(sun,moon,...dr,...fl);/* L = 각각 얼마나 나와 있나(0~1): 해·달은 구름 뒤로 가라앉았다 떠오르고, 비·눈은 잦아들었다 내린다 */
 o.pr=(T,u,L)=>{const up=(m,l,x0)=>{m.visible=l>.02;const k=1-l;m.position.set(x0+k*.52,sy-k*1.0,-.6);return .62+.38*l;};sun.scale.setScalar(up(sun,L.sun,sx));sr.rotation.z=u*TAU/5-(1-L.sun)*1.4;moon.scale.setScalar(up(moon,L.moon,sx*1.05));moon.rotation.set(0,0,Math.sin(T)*.05+(1-L.moon)*1.1);
  dr.forEach((m,i)=>{m.visible=L.rain>.02;const f=(u*3+X[i][1])%1;m.position.y=y0-f*.52;m.scale.setScalar(Math.min(1,f*5,(1-f)*5)*1.1*L.rain+.001);});fl.forEach((m,i)=>{m.visible=L.snow>.02;const f=(u+X[i][1])%1;m.position.y=y0-f*.52;m.position.x=X[i][0]+Math.sin(T+i*2)*.05;m.rotation.z=T/6;m.scale.setScalar(Math.min(1,f*6,(1-f)*6)*1.15*L.snow+.001);});};};
props(o);

const sc=new THREE.Scene(),hl=new THREE.HemisphereLight('#ffffff','#a9d2ef',2.1),dl=new THREE.DirectionalLight('#fff3dd',1.55),bl=new THREE.DirectionalLight('#8cc8f5',.8);dl.position.set(-2.4,4,4);bl.position.set(3,-1,-2);sc.add(hl,dl,bl,o.W);
const cm=new THREE.PerspectiveCamera(20,1,.1,30);cm.position.set(0,.45,6.95);cm.lookAt(0,.17,0);
const NT=new THREE.Color('#d2dcf4'),RN=new THREE.Color('#d3dfeb'),ez=(a,b,x)=>{x=Math.max(0,Math.min(1,(x-a)/(b-a)));return x*x*(3-2*x);},hump=(a,b,c,d,x)=>ez(a,b,x)*(1-ez(c,d,x));
/* 표정 동작: [장수, (v 0~1, q 자세)] — 처음과 끝은 기본 동작의 첫 장과 같아 끊기지 않는다 */
const CLIP={
 joy:[18,(v,q)=>{q.e=v>.06&&v<.9?'joy':0;q.m=v>.06&&v<.86?'open':0;const j=Math.max(0,Math.sin(ez(.18,.72,v)*Math.PI));q.y=j*.16;q.s=hump(0,.1,.12,.24,v)*.13-j*.07+hump(.68,.76,.78,.94,v)*.1;q.rz=Math.sin(v*TAU*1.5)*.09*(1-v);}],
 wink:[20,(v,q)=>{const h=hump(.05,.25,.7,.95,v);q.rz=-h*.14;q.ry=h*.16;q.gu=h;if(v>.22&&v<.78)q.w=1;}],
 look:[44,(v,q)=>{const a=hump(.03,.16,.36,.5,v),b=hump(.5,.63,.84,.97,v);q.ry=-a*.33+b*.33;q.ex=(-a+b)*.022;q.rz=(a-b)*.05;q.b=v>.41&&v<.46||v>.9&&v<.94;}],
 yawn:[40,(v,q)=>{const h=hump(.08,.35,.62,.8,v);if(v>.12&&v<.92)q.e='shut';if(h>.12){q.m='oh';q.mo=.5+h*1.15;}q.s=-h*.075;q.rx=-h*.13;}],
 wow:[18,(v,q)=>{const h=hump(0,.14,.6,.95,v);q.ek=1+h*.24;q.gu=h;if(v>.05&&v<.85){q.m='oh';q.mo=.85;}q.y=Math.sin(ez(0,.4,v)*Math.PI)*.1;q.s=-h*.04;}],
 shake:[24,(v,q)=>{const h=hump(.04,.16,.55,.95,v);q.ry=Math.sin(v*TAU*4)*.42*h;q.rz=Math.sin(v*TAU*4+.9)*.07*h;q.s=h*.03;if(v>.08&&v<.8)q.e='shut';}],
 brr:[48,(v,q)=>{const h=hump(.04,.14,.72,.92,v);q.x=Math.sin(v*TAU*17)*.022*h;q.s=h*.055;if(v>.08&&v<.84){q.e='shut';q.m='oh';q.mo=.5;}}],
 /* 봄: 꽃이 한 바퀴 돌며 꽃잎이 흩날린다 · 여름: 선글라스를 올려 윙크하고 모자를 들썩인다 */
 bloom:[40,(v,q)=>{q.sp=ez(.08,.62,v);q.fl=Math.max(0,Math.min(1,(v-.14)/.8));if(v>.12&&v<.84){q.e='joy';if(v<.7)q.m='open';}q.rz=Math.sin(v*TAU)*.08*(1-v);q.y=Math.sin(ez(.08,.42,v)*Math.PI)*.09;q.s=hump(0,.05,.07,.14,v)*.08;}],
 cool:[46,(v,q)=>{q.gu=ez(.06,.2,v)*(1-ez(.68,.8,v));if(v>.32&&v<.6)q.w=1;const h=hump(.28,.4,.52,.64,v);q.hu=h*.11;q.hr=-h*.2;q.rz=-h*.09;q.ry=h*.12;q.s=hump(.78,.82,.84,.94,v)*.08;if(v>.62&&v<.92)q.m='open';}],
 zzz:[64,(v,q)=>{q.bu=v<.66?ez(.04,.6,v)*(1+Math.sin(v*40)*.02):0;q.s=-Math.sin(ez(.04,.6,v)*Math.PI)*.03;if(v>=.66&&v<.86){q.e='open';q.ek=1+hump(.65,.69,.72,.84,v)*.18;q.m='oh';q.mo=.6;q.y=Math.sin(ez(.66,.76,v)*Math.PI)*.05;}}]};
/* 계절 멋(2026-12-24): 봄 = 머리핀 자리에 벚꽃 · 여름 맑은 낮 = 두상에 맞춰 눌러쓴 밀짚모자(hats)와 까만 선글라스 · 가을·겨울은 맨얼굴 */
const PT=(()=>{const q=new THREE.Shape();q.moveTo(0,0);q.bezierCurveTo(-.05,.02,-.075,.08,-.05,.125);q.quadraticCurveTo(-.036,.146,-.017,.142);q.lineTo(0,.12);q.lineTo(.017,.142);q.quadraticCurveTo(.036,.146,.05,.125);q.bezierCurveTo(.075,.08,.05,.02,0,0);const g=new THREE.ExtrudeGeometry(q,{depth:.006,bevelEnabled:true,bevelThickness:.008,bevelSize:.007,bevelSegments:4,curveSegments:16}),P=g.attributes.position,C=new Float32Array(P.count*3),a=new THREE.Color('#ff7fab'),b=new THREE.Color('#ffd3e2'),c=new THREE.Color();for(let i=0;i<P.count;i++){const x=P.getX(i),y=P.getY(i);P.setZ(i,P.getZ(i)+y*y*2.2+x*x*4);c.copy(a).lerp(b,Math.min(1,Math.max(0,(y-.015)/.085)));C.set([c.r,c.g,c.b],i*3);}g.setAttribute('color',new THREE.BufferAttribute(C,3));g.computeVertexNormals();return g;})(),PM=M('#fff',.7,{vertexColors:true,side:THREE.DoubleSide});
const saku=k=>{const g=new THREE.Group(),y=M('#ffd257',.5),t=M('#ff9dbb',.6);for(let i=0;i<5;i++){const h=new THREE.Group(),m=new THREE.Mesh(PT,PM);m.position.y=.012;m.rotation.y=.12;h.add(m);h.rotation.z=i/5*TAU;g.add(h);const a=(i+.5)/5*TAU,l=new THREE.Mesh(new THREE.CapsuleGeometry(.0045,.035,3,6),t),b=new THREE.Mesh(S,y);l.position.set(Math.cos(a)*.026,Math.sin(a)*.026,.03);l.rotation.z=a-Math.PI/2;b.scale.setScalar(.0115);b.position.set(Math.cos(a)*.05,Math.sin(a)*.05,.036);g.add(l,b);}const c=new THREE.Mesh(S,y);c.scale.set(.022,.022,.018);c.position.z=.026;g.add(c);g.scale.setScalar(k);return g;};
/* 큰 꽃 하나, 옆에 작은 꽃 하나 */const FL=[[-.36,.31,1.3,.25],[-.545,.14,.8,-.3]].map(([x,y,k,r])=>{const h=new THREE.Group(),g=saku(1);h.add(g);put(h,x,y,.012);h.userData={k,r,g,p:h.position.clone()};return h;});
const PF=[0,1,2,3].map(()=>{const h=new THREE.Group(),m=new THREE.Mesh(PT,PM);m.position.y=-.07;h.add(m);o.G.add(h);return h;});
const GL=new THREE.Group();{/* 선글라스: 까만 한 덩어리, 반짝임 하나 */const bk=M('#27252d',.22),gw=new THREE.MeshBasicMaterial({color:'#fff',toneMapped:false,transparent:true,opacity:.85}),zc=zAt(sd,F.ex,F.ey)+.05,w=.15,h=.108,q=new THREE.Shape();
 q.moveTo(-w+.05,h);q.lineTo(w-.05,h);q.quadraticCurveTo(w,h,w,h-.05);q.bezierCurveTo(w,-h*.7,w*.62,-h,0,-h);q.bezierCurveTo(-w*.62,-h,-w,-h*.7,-w,h-.05);q.quadraticCurveTo(-w,h,-w+.05,h);const ge=new THREE.ExtrudeGeometry(q,{depth:.02,bevelEnabled:true,bevelThickness:.016,bevelSize:.014,bevelSegments:5,curveSegments:24});
 for(const s of [-1,1]){const g=new THREE.Group(),d=new THREE.Mesh(S,gw);g.add(new THREE.Mesh(ge,bk));d.scale.set(.026,.02,.006);d.rotation.z=.5;d.position.set(-.075,.055,.038);g.add(d);g.position.set(s*.2,F.ey+.025,zc);g.rotation.y=s*.2;GL.add(g);GL.add(tube([V(s*.34,F.ey+.095,zc-.03),V(s*.44,F.ey+.1,zc-.13),V(s*.54,F.ey+.1,zc-.34)],.015,bk));}
 GL.add(tube([V(-.075,F.ey+.09,zc+.035),V(0,F.ey+.1,zc+.045),V(.075,F.ey+.09,zc+.035)],.018,bk));o.G.add(GL);}
const GZ=zAt(sd,F.ex,.2)-zAt(sd,F.ex,F.ey),accOf=a=>({pe:+(a.sea===0),gl:+(a.sea===1&&!a.nt&&a.wx==='clear')});
/* pe 벚꽃(0 = 봉오리, 돌면서 핀다) · gl 선글라스(0 = 위에서 내려오는 중) · q.gu 이마로 올림 · q.sp 꽃이 도는 만큼 · q.fl 꽃잎 날림(0~1) */
const acc=(T,A,q)=>{FL.forEach((h,i)=>{const d=h.userData,l=ez(i*.25,.75+i*.25,A.pe),pop=1+.3*Math.sin(l*Math.PI)*(l<1?1:0);h.visible=l>.02;h.scale.setScalar(d.k*Math.max(.01,l)*pop*(1+.16*Math.sin(Math.PI*Math.min(1,q.sp))));d.g.rotation.z=d.r+Math.sin(T+i*1.3)*.09-Math.sin(i*1.3)*.09-(1-l)*2.6+ez(0,1,q.sp)*TAU*(i?-1:1);});
 PF.forEach((h,i)=>{const f=Math.max(0,Math.min(1,q.fl*1.25-i*.08)),a=[2.7,1.9,.75,3.6][i],r=ez(0,.7,f)*1.05,l=f>0&&f<1?Math.min(1,f*7,(1-f)*4):0;h.visible=l>.02;h.position.set(-.38+Math.cos(a)*r*.75,.32+Math.sin(a)*r*.75-f*f*.75,.5+Math.sin(f*8+i)*.06);h.rotation.set(f*5+i,f*3,a+f*4);h.scale.setScalar(1.15*Math.max(.01,l));});
 GL.visible=A.gl>.02;const t=1-A.gl;GL.position.set(0,q.gu*.3+t*.55,Math.max(0,q.gu)*GZ+t*.12);GL.rotation.x=-q.gu*.22-t*.5;GL.scale.setScalar(.6+.4*Math.min(1,A.gl*1.6));};
const NF=48;
/* k = 낮 0·밤 1(초승달)·보름밤 2 + 날씨 + 계절(예: '0clear1') */
const parse=k=>({nt:k[0]!=='0',full:k[0]==='2',wx:k.slice(1,-1),sea:+k.slice(-1)}),lev=a=>({sun:+(!a.nt&&a.wx==='clear'),moon:+a.nt,rain:+(a.wx==='rain'),snow:+(a.wx==='snow')}),hatOf=a=>a.nt?'nt':a.wx!=='clear'?a.wx:a.sea===1?'straw':'';
const C1=new THREE.Color(),C2=new THREE.Color(),tone=(c,a)=>c.copy(a.nt?NT:a.wx==='rain'?RN:WH.color);
const paintAll=(rr,q,T,u,L,A,B,m)=>{hl.intensity=(A.nt?1.75:2.1)*(1-m)+(B.nt?1.75:2.1)*m;tone(C1,A).lerp(tone(C2,B),m);for(const x of o.body)x.color.copy(x.userData.c0).multiply(C1);
 for(const j of [0,1]){const z=q.w&&j?'joy':q.e;eye[j].visible=z==='open';eye[j].scale.setScalar(q.ek);eye[j].position.x=q.ex;eye[j].position.y=q.ey;shut[j].visible=z==='shut';joy[j].visible=z==='joy';}
 if(GL.visible&&GL.position.y<.045)for(const L of [eye,shut,joy])for(const e of L)e.visible=false;/* 선글라스 뒤의 눈은 그리지 않는다(밑으로 삐져나온다) */
 smile.visible=!q.m;open.visible=q.m==='open';oh.visible=q.m==='oh';oh.scale.setScalar(q.mo);bub.visible=q.bu>.05;bub.scale.setScalar(Math.max(.01,q.bu));
 o.G.scale.set(1+q.s,1-q.s,1+q.s);o.G.position.set(q.x,q.y,0);o.G.rotation.set(q.rx,q.ry,q.rz);o.moonF((B.nt?B:A).full);o.pr(T,u,L);rr.render(sc,cm);};
const Q0=()=>({e:0,m:0,x:0,y:0,s:0,rx:0,ry:0,rz:0,ex:0,ey:0,ek:1,mo:1,bu:0,gu:0,hu:0,hr:0,sp:0,fl:0});
/* c = 동작 이름('' 기본), i = 몇째 장 */
const draw=(rr,k,c,i)=>{const a=parse(k),nt=a.nt,C=CLIP[c],u=C?0:i/NF,T=TAU*u,q=Q0();
 if(C)C[1](i/C[0],q);else{q.ry=Math.sin(T)*(nt?.08:.2);q.rz=Math.sin(T)*.025;q.s=Math.sin(T*2)*(nt?.03:.018);q.b=!nt&&(i===29||i===30||i===36);}
 q.e=q.e||(nt||q.b?'shut':'open');const h=hatOf(a);for(const x of o.hatK)o.hat(x,+(x===h),q.hu+Math.max(0,q.y)*.4,q.hr+(x==='straw'?Math.sin(T)*.02:0));acc(T,accOf(a),q);
 /* 비·눈은 동작이 끝나는 장에서 처음 모습으로 돌아와야 끊기지 않는다 */const w=C?(a.wx==='rain'?i/C[0]*Math.max(1,Math.round(C[0]/16))/3:i/C[0]):u;const L=lev(a);if(o.dry)L.rain=L.snow=0;paintAll(rr,q,TAU*w,w,L,a,a,0);};
/* 이음 동작: A에서 B로. 앞의 것이 가라앉고 벗겨진 뒤 새것이 떠오르고, 새 모자는 위에서 떨어져 폭 눌러써진다 */
const NT_=52,trans=(rr,ka,kb,i)=>{const A=parse(ka),B=parse(kb),v=i/NT_,q=Q0(),la=lev(A),lb=lev(B),L={},out=ez(.02,.42,v),inn=ez(.42,.86,v);for(const x in la)L[x]=la[x]&&lb[x]?1:la[x]?1-out:lb[x]?inn:0;
 const ha=hatOf(A),hb=hatOf(B),sw=ha!==hb,land=.7;let put_=0;
 if(sw){/* 벗기: 살짝 눌렀다 튕겨 오르며 작아진다 */if(ha){const t=ez(.06,.34,v);q.s+=hump(.0,.06,.07,.16,v)*.07;}if(hb)put_=hump(land-.01,land+.03,land+.05,land+.2,v);}
 for(const x of o.hatK){if(x===ha&&!sw)o.hat(x,1,0,0);else if(x===ha){const t=ez(.07,.36,v);o.hat(x,1-ez(.2,.36,v),t*.75,-t*.9);}else if(x===hb&&sw){const f=Math.max(0,Math.min(1,(v-.46)/(land-.46)));o.hat(x,v<.46?0:1,(1-f*f)*1.15,Math.sin((1-f)*5)*.35*(1-f));}else o.hat(x,0,0,0);}
 q.s+=put_*.13-hump(land+.12,land+.17,land+.18,land+.28,v)*.04;if(sw&&hb)q.y-=put_*.03;
 /* 표정 */const look=sw&&hb?hump(.4,.5,.66,.72,v):0,blink=put_>.35;q.e='open';
 if(!A.nt&&B.nt){const y=hump(.06,.2,.34,.46,v);if(v>.08)q.e='shut';if(y>.1){q.m='oh';q.mo=.5+y;q.rx=-y*.12;q.s-=y*.06;}}
 else if(A.nt&&!B.nt){const y=hump(.36,.5,.64,.76,v);q.e=v>.8?'open':'shut';if(y>.1){q.m='oh';q.mo=.5+y*1.1;q.rx=-y*.13;q.s-=y*.07;}}
 else if(A.nt)q.e='shut';
 else{q.ey=look*.022;q.ek=1+look*.1;q.rx=-look*.1;if(look>.3){q.m='oh';q.mo=.7;}if(blink)q.e='shut';if(A.wx!==B.wx&&B.wx==='clear'){if(v>.5&&v<.92){q.e='joy';q.m='open';}q.y+=Math.sin(ez(.5,.8,v)*Math.PI)*.08;}
  if(A.wx===B.wx&&A.sea!==B.sea){q.ry=-hump(.15,.35,.7,.95,v)*.18;if(v>.55&&v<.88)q.e='joy';}}
 {const x=accOf(A),y=accOf(B),z={};for(const k in x)z[k]=x[k]&&y[k]?1:x[k]?1-ez(.04,.32,v):y[k]?ez(k==='gl'?.6:.4,k==='gl'?.86:.8,v):0;acc(0,z,q);}
 const per=B.wx==='rain'||A.wx==='rain'?3:1,w=v*per/3+(per===1?v*2/3:0);paintAll(rr,q,TAU*w,w%1,L,A,B,ez(.25,.7,v));};
return {/* 낮·밤·날씨의 모든 부품을 몇 개씩 한 번 그려 둔다(2027-01-02): 셰이더는 맡겨 두어도 처음 쓰는 장에서 멎는다 — 아침이 되는 순간 .18초 */prime:async(rr,y)=>{const L=[],V=[];sc.traverse(o=>{if(o===sc||o.isLight)return;V.push([o,o.visible,o.frustumCulled]);if(o.isMesh||o.isPoints||o.isLine||o.isSprite)L.push(o);});const A=rr.autoClear;
 for(let i=0;i<L.length;i+=6){for(const q of V){q[0].visible=!L.includes(q[0]);q[0].frustumCulled=false;}for(const o of L.slice(i,i+6)){o.visible=true;}rr.render(sc,cm);for(const q of V){q[0].visible=q[1];q[0].frustumCulled=q[2];}await y();}rr.autoClear=A;},warm:rr=>rr.compileAsync(sc,cm)/* 셰이더를 먼저 맡긴다 — 첫 장을 그리며 그 자리에서 만들면 켠 직후 게임이 멎는다 */,dry:v=>{o.dry=v;}/* 물방울 없이 굽기(불러오기 그림용) */,NF,NT:NT_,len:c=>c?CLIP[c][0]:NF,draw,trans};};
