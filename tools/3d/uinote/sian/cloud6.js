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
/* 기뻐하는 눈(누를 때) */
const joy=(o,sd,f)=>{o.joy=[-1,1].map(s=>{const a=arc(sd,s*f.ex,f.ey-.02,f.ew*1.05,f.ew*.8,f.r||.024);(f.on||o.G).add(a);return a;});face(o,sd,f);};
const CDL=new THREE.Color('#8f9fdc'),CW=new THREE.Color('#fff');
const cotton=(fx,fy,fz,cx=0,cy=0)=>{const t=mix('#ffb0d2','#9fd8fc'),q=new THREE.Color();return (x,y,z,a)=>{const f=fz===null?0:Math.max(0,1-Math.hypot((x-cx)/fx,(y-cy)/fy))*(z>fz?1:0);q.copy(t(.48-y*.8+x*.16)).lerp(CW,.14+Math.min(.42,f*1.1));return q.lerp(CDL,a*.36);};};
const white=(c='#8cc2e5')=>{const t=mix('#ffffff',c);return (x,y,z,a)=>t(a);};
const HEAD=[[0,-.12,.1,.6],[-.52,-.2,.02,.4],[.54,-.19,.02,.41],[-.3,.3,-.02,.42],[.26,.39,-.04,.45]];
/* 구름 머리(4번에서 몸을 뺀 것) */
const head=(o,tint)=>{const sd=field(HEAD,.13,-.56,.32);add(o,skin(sd,[0,0,0],tint));return sd;};
const HF={ex:.225,ey:-.1,ew:.092,eh:.125,cx:.4,cy:-.28,cw:.105,my:-.215,mw:.075,sw:.095,r:.023,mr:.023};
const EAR='#ffe9d2';
const ears=(o,x,y,z,k,c,ci,rz=.42)=>{for(const s of [-1,1]){const e=new THREE.Group();ball(o,e,c,s*.16,0,0,.22,.105,.08);ball(o,e,ci,s*.17,-.006,.05,.145,.057,.04);e.scale.setScalar(k);e.position.set(s*x,y,z);o.G.add(e);o.tick.push((T,w,jp)=>{e.rotation.z=-s*(rz+Math.max(0,Math.sin(T*2))*.2-(jp>0?Math.sin(jp*Math.PI)*.9:0));});}};
/* 양 */
const lambMk=(tint,hoof)=>{const o=mk(),L=[[0,.02,-.12,.62]],B=[[-.62,-.24,.02,.3],[.62,-.24,.02,.3],[-.7,.08,-.06,.31],[.7,.08,-.06,.31],[-.52,.4,-.02,.32],[.52,.4,-.02,.32],[-.2,.6,-.02,.32],[.2,.62,-.02,.33],[-.4,.12,.22,.28],[.4,.12,.22,.28],[-.34,-.42,.12,.26],[.34,-.42,.12,.26],[0,-.42,.1,.26],[-.35,.2,-.45,.4],[.35,.2,-.45,.4],[0,-.2,-.5,.42]];
 const sd=field(L.concat(B),.075,-.62,.22);add(o,skin(sd,[0,.0,-.1],tint));const FC=[0,-.12,.34],fs=(x,y,z)=>(Math.hypot((x-FC[0])/1.2,y-FC[1],(z-FC[2])/.82)-.45)*.82;ball(o,o.G,EAR,...FC,.54,.45,.369,.85);ears(o,.46,.04,.42,1.12,EAR,'#ffb9ae');for(const s of [-1,1])ball(o,o.G,hoof,s*.27,-.64,.2,.13,.1,.15,.8);return {o,sd,fs};};
const tuft=(o,c)=>{for(const [x,y,r] of [[-.19,.31,.17],[.03,.36,.21],[.24,.29,.155]])ball(o,o.G,c[0],x,y,.48,r,r*.92,r*.82);};
const LF={ex:.215,ey:-.09,ew:.085,eh:.12,cx:.36,cy:-.27,cw:.095,my:-.235,mw:.1,cat:1,sw:.09,r:.022,mr:.02};
const mk5={
 a2(){const o=mk();o.soft=1;const _=0,L=[[0,-.08,.12,.62]];[[-.56,-.26,.12,.3],[.56,-.26,.12,.31],[-.68,.06,-.02,.31],[.7,.05,-.02,.3],[-.45,.38,.02,.34],[.45,.37,0,.35],[0,.52,-.02,.38],[-.26,-.36,.3,.26],[.26,-.37,.3,.26],[0,-.36,.34,.26],[-.24,.36,.26,.25],[.22,.38,.24,.26],[-.3,.1,-.4,.42],[.3,.1,-.4,.42]].forEach(q=>L.push(q));const sd=field(L,.12,-.58,.28);add(o,skin(sd,[0,0,0],cotton(.62,.5,.36,0,-.06)));
  joy(o,sd,{ex:.25,ey:-.04,ew:.105,eh:.14,two:1,cx:.42,cy:-.23,cw:.1,ck:'#ff86ac',my:-.17,mw:.075,sw:.1});hats(o,sd,.06,.02,1.05);o.sq=.02;o.sun=[.74,.8];return o;},
 a3(){const {o,sd,fs}=lambMk(white('#93c6e8'),EAR);tuft(o,['#ffffff']);joy(o,fs,LF);hats(o,sd,.06,-.02,1.05);o.sq=.018;o.sun=[.78,.84];o.dy=.03;return o;},
 a4(){const o=mk(),sd=head(o,white());joy(o,sd,HF);hats(o,sd,.2,.0,1.0);o.sq=.024;o.sun=[-.66,.74];return o;},
 m23(){const {o,sd,fs}=lambMk(cotton(1,1,null),'#ffe9d2');o.soft=1;tuft(o,['#ffd6e8']);joy(o,fs,{...LF,two:1,ew:.092,eh:.13,ck:'#ff86ac'});hats(o,sd,.06,-.02,1.05);o.sq=.018;o.sun=[.78,.84];o.dy=.03;return o;},
 m34(){const o=mk(),sd=head(o,white());ears(o,.62,.12,.3,1.18,'#ffffff','#ffb9ae',.5);joy(o,sd,{...HF,cat:1,mw:.105,mr:.02});for(const [x,y,r] of [[-.13,.2,.115],[.03,.235,.14],[.18,.19,.105]]){const zz=zAt(sd,x,y);ball(o,o.G,'#ffffff',x,y,zz-.01,r,r*.92,r*.7);}hats(o,sd,.2,.0,1.0);o.sq=.024;o.sun=[-.66,.74];return o;},
 m24(){const o=mk();o.soft=1;const _=0,sd=head(o,cotton(.6,.44,.4,0,-.16));joy(o,sd,{...HF,two:1,ew:.1,eh:.137,ck:'#ff86ac'});hats(o,sd,.2,.0,1.0);o.sq=.024;o.sun=[-.66,.74];return o;}};
/* 공통: 해·달·비·눈 */
const props=o=>{const [sx,sy]=o.sun,sun=new THREE.Group(),sm=M('#ffc13d',.55,{emissive:'#ff9d1a',emissiveIntensity:.28}),b=new THREE.Mesh(S,sm);b.scale.set(.33,.33,.28);sun.add(b);for(let i=0;i<9;i++){const a=i/9*TAU,q=new THREE.Mesh(new THREE.CapsuleGeometry(.047,.08,6,12),sm);q.position.set(Math.cos(a)*.49,Math.sin(a)*.49,0);q.rotation.z=a-Math.PI/2;sun.add(q);}sun.position.set(sx,sy,-.6);
 const sh=new THREE.Shape(),R=.38,A=Math.PI*1.72,B=Math.PI*.32;sh.absarc(0,0,R,B,A,false);sh.bezierCurveTo(-.1,-.19,-.1,.19,Math.cos(B)*R,Math.sin(B)*R);const e=new THREE.ExtrudeGeometry(sh,{depth:.06,bevelEnabled:true,bevelThickness:.07,bevelSize:.06,bevelSegments:8,curveSegments:40});e.center();const moon=new THREE.Mesh(e,M('#ffd978',.5,{emissive:'#e8a83a',emissiveIntensity:.25}));moon.position.set(sx*1.12,sy,-.45);
 const dg=new THREE.LatheGeometry([...Array(19)].map((_,i)=>{const a=i/18*Math.PI;return new THREE.Vector2(.092*Math.sin(a)*Math.pow(1-i/18*.9,.55),-.1*Math.cos(a)+(i>9?Math.pow((i-9)/9,2)*.06:0));}),24),dm=M('#58b4ea',.18,{emissive:'#2f8fd0',emissiveIntensity:.2}),fm=M('#8fd0f2',.6,{emissive:'#5fb4e4',emissiveIntensity:.25});
 const X=o.drop?[[-.74,.1],[-.52,.6],[.56,.3],[.78,.85]]:[[-.5,.1],[-.17,.6],[.2,.3],[.52,.85]],y0=o.drop?-.05:-.5;const dr=X.map(([x])=>{const m=new THREE.Mesh(dg,dm);m.position.set(x,0,.1);return m;}),fl=X.map(([x])=>{const q=new THREE.Group();for(let i=0;i<3;i++){const m=new THREE.Mesh(new THREE.CapsuleGeometry(.027,.15,4,8),fm);m.rotation.z=i*Math.PI/3;q.add(m);}q.position.set(x,0,.1);return q;});
 o.W.add(sun,moon,...dr,...fl);o.pr=(T,u,wx,nt)=>{sun.visible=!nt&&wx==='clear';sun.rotation.z=u*TAU/9;moon.visible=nt;moon.rotation.set(0,Math.sin(T)*.3,-.35);dr.forEach((m,i)=>{m.visible=wx==='rain';const f=(u*3+X[i][1])%1;m.position.y=y0-f*.52;m.scale.setScalar(Math.min(1,f*5,(1-f)*5)*1.1+.001);});fl.forEach((m,i)=>{m.visible=wx==='snow';const f=(u+X[i][1])%1;m.position.y=y0-f*.52;m.position.x=X[i][0]+Math.sin(T+i*2)*.05;m.rotation.z=T/6;m.scale.setScalar(Math.min(1,f*6,(1-f)*6)*1.15+.001);});};};
const TC=new THREE.Color(),SF=new THREE.Color(1.03,1.0,1.04),sc=new THREE.Scene(),hl=new THREE.HemisphereLight('#ffffff','#a9d2ef',2.1),dl=new THREE.DirectionalLight('#fff3dd',1.55),bl=new THREE.DirectionalLight('#8cc8f5',.8);dl.position.set(-2.4,4,4);bl.position.set(3,-1,-2);sc.add(hl,dl,bl);
const cm=new THREE.PerspectiveCamera(20,1,.1,30),NT=new THREE.Color('#d2dcf4'),SN=new THREE.Color(1.1,1.02,1.12),RN=new THREE.Color('#d3dfeb');
export const KEYS=['a2','a3','a4','m23','m34','m24'];
const O={};export const get=k=>{if(!O[k]){O[k]=mk5[k]();O[k].crop=[.07,.075,.86];props(O[k]);}return O[k];};
/* u 0~1 한 바퀴, wx clear|rain|snow, nt 밤, ry 손으로 돌린 각, jp 0~1 튀기 */
export const draw=(rr,k,u,wx,nt,ry=0,jp=0)=>{const o=get(k),T=TAU*u,wet=wx!=='clear'&&!o.drop;hl.intensity=nt?1.75:2.1;for(const m of o.body){TC.copy(nt?(m.userData.sk?SN:NT):wx==='rain'&&!m.userData.sk?RN:WH.color);if(o.soft&&!m.userData.sk)TC.lerp(SF,.62);m.color.copy(m.userData.c0).multiply(TC);}
 let q=Math.sin(T*2)*o.sq,j=0;if(jp>0){j=Math.sin(Math.min(1,Math.max(0,(jp-.2)/.6))*Math.PI)*.22;q+=jp<.2?Math.sin(jp/.2*Math.PI)*.13:jp>.8?Math.sin((jp-.8)/.2*Math.PI)*.08:-.06*Math.sin((jp-.2)/.6*Math.PI);}
 o.G.scale.set(1+q,1-q,1+q);o.G.position.set(o.dx||0,(o.drop?.06:Math.sin(T)*.035)+(wet?.16:0)+j+(o.dy||0),0);o.G.rotation.set(Math.sin(T+1)*.03,Math.sin(T)*(nt?.1:.24)+ry,Math.sin(T)*.025);
 const jy=jp>0;const bk=!jy&&!nt&&Math.abs(u-.62)<.03;o.joy.forEach(e=>e.visible=jy);o.hat(nt?'nt':wx);o.eyes.forEach(e=>e.visible=!nt&&!bk&&!jy);o.shut.forEach(e=>e.visible=!jy&&(nt||bk));o.tick.forEach(f=>f(T,nt?'':wx,jp));o.pr(T,u,wx,nt);
 cm.position.set(0,.5,8.5);cm.lookAt(.02,.29,0);sc.add(o.W);rr.render(sc,cm);sc.remove(o.W);return o;};
