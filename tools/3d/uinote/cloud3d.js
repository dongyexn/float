/* 구름이 3D: 둥근 덩이들을 부드럽게 이은 몸(거리장)을 한 번 빚고, 상태(맑음·비·눈 × 낮·밤)마다 짧은 동작을 그림 묶음으로 구워 돌린다.
   굽고 나면 화면에 옮겨 그리기만 하므로 게임 그리기에 부담이 없다. */
window.__CLD=(THREE)=>{
const LB=[[0,.03,.12,.66],[-.6,-.13,.02,.45],[.62,-.11,0,.46],[-.32,.44,-.04,.48],[.3,.55,-.06,.5],[0,-.2,-.02,.56]],K=.13;
const smin=(a,b,k)=>{const h=Math.max(k-Math.abs(a-b),0)/k;return Math.min(a,b)-h*h*k*.25;};
const sd=(x,y,z)=>{let d=9;for(const [a,b,c,r] of LB)d=smin(d,Math.hypot(x-a,y-b,(z-c)*1.08)-r,K);const f=-.52-y;/* 밑은 살짝 납작하게 */const h=Math.max(.3-Math.abs(d-f),0)/.3;return Math.max(d,f)+h*h*.3*.25;};
const nrm=(x,y,z,o)=>{const e=.004;return o.set(sd(x+e,y,z)-sd(x-e,y,z),sd(x,y+e,z)-sd(x,y-e,z),sd(x,y,z+e)-sd(x,y,z-e)).normalize();};
const hit=(dx,dy,dz)=>{/* 가운데에서 바깥으로 쏘아 겉면까지 */let t=1.7;for(let i=0;i<70;i++){const d=sd(dx*t,dy*t,dz*t);if(Math.abs(d)<.0004)break;t-=d*.75;}return t;};
const g=new THREE.IcosahedronGeometry(1,34),P=g.attributes.position,N=g.attributes.normal,C=new Float32Array(P.count*3),n=new THREE.Vector3(),c0=new THREE.Color('#ffffff'),c1=new THREE.Color('#86bfe4'),c=new THREE.Color();
for(let i=0;i<P.count;i++){const x=P.getX(i),y=P.getY(i),z=P.getZ(i),t=hit(x,y,z),X=x*t,Y=y*t,Z=z*t;P.setXYZ(i,X,Y,Z);nrm(X,Y,Z,n);N.setXYZ(i,n.x,n.y,n.z);
 let o=0;for(const s of [.08,.18,.34])o+=Math.max(0,s-sd(X+n.x*s,Y+n.y*s,Z+n.z*s))/s;o=Math.min(1,o*.55+Math.max(0,-n.y)*.42);c.copy(c0).lerp(c1,o);C[i*3]=c.r;C[i*3+1]=c.g;C[i*3+2]=c.b;}
g.setAttribute('color',new THREE.BufferAttribute(C,3));
const M=(col,r=.6,x={})=>new THREE.MeshStandardMaterial({color:col,roughness:r,metalness:0,toneMapped:false,...x});
const bm=M('#ffffff',.92,{vertexColors:true}),body=new THREE.Mesh(g,bm),G=new THREE.Group(),W=new THREE.Group();G.add(body);W.add(G);
const on=(ob,x,y,up=0)=>{/* 앞면 (x,y) 자리에 겉면을 따라 붙인다 */let z=1.3;for(let i=0;i<60;i++)z-=sd(x,y,z)*.8;nrm(x,y,z,n);ob.position.set(x+n.x*up,y+n.y*up,z+n.z*up);ob.quaternion.setFromUnitVectors(new THREE.Vector3(0,0,1),n);return ob;};
const S=new THREE.SphereGeometry(1,28,20),dk=M('#3b312c',.25),wh=new THREE.MeshBasicMaterial({color:'#fff',toneMapped:false}),pk=M('#ff9f94',.9,{transparent:true,opacity:.85});
const eyes=[],shut=[],EX=.27,EY=.05;
const arc=(x0,y0,w,h,r)=>{const L=[];for(let i=0;i<=14;i++){const u=i/14*2-1,x=x0+u*w,y=y0+h*(1-u*u);let z=1.3;for(let k=0;k<60;k++)z-=sd(x,y,z)*.8;L.push(new THREE.Vector3(x,y,z+.006));}const cv=new THREE.CatmullRomCurve3(L),q=new THREE.Group();q.add(new THREE.Mesh(new THREE.TubeGeometry(cv,28,r,10),dk));for(const e of [L[0],L[14]]){const s=new THREE.Mesh(S,dk);s.scale.setScalar(r);s.position.copy(e);q.add(s);}G.add(q);return q;};
for(const s of [-1,1]){const e=new THREE.Group(),b=new THREE.Mesh(S,dk);b.scale.set(.092,.128,.04);const w=new THREE.Mesh(S,wh);w.scale.set(.03,.036,.012);w.position.set(-.028,.05,.036);e.add(b,w);G.add(on(e,s*EX,EY,.0));eyes.push(e);
 const k=new THREE.Mesh(S,pk);k.scale.set(.11,.07,.012);G.add(on(k,s*.45,-.13,.001));}
for(const s of [-1,1])shut.push(arc(s*EX,EY,.1,-.06,.025));
arc(0,-.075,.085,-.06,.024);
/* 짧은 팔 */const arms=[-1,1].map(s=>{const p=new THREE.Group(),m=new THREE.Mesh(S,M('#f4faff',.92));m.scale.set(.18,.125,.125);m.position.set(s*.1,0,0);p.add(m);p.position.set(s*.82,-.2,.36);G.add(p);return p;});
/* 해 */const sun=new THREE.Group();{const sm=M('#ffc13d',.55,{emissive:'#ff9d1a',emissiveIntensity:.28});const b=new THREE.Mesh(S,sm);b.scale.set(.36,.36,.3);sun.add(b);for(let i=0;i<9;i++){const a=i/9*Math.PI*2,q=new THREE.Mesh(new THREE.CapsuleGeometry(.05,.09,6,12),sm);q.position.set(Math.cos(a)*.53,Math.sin(a)*.53,0);q.rotation.z=a-Math.PI/2;sun.add(q);}}sun.position.set(.78,.86,-.55);W.add(sun);
/* 달 */const moon=new THREE.Group();{const mm=M('#ffd978',.5,{emissive:'#e8a83a',emissiveIntensity:.25});const sh=new THREE.Shape(),R=.4;sh.absarc(0,0,R,Math.PI*.32,Math.PI*1.72,false);const a=new THREE.Vector2(Math.cos(Math.PI*1.72)*R,Math.sin(Math.PI*1.72)*R),b=new THREE.Vector2(Math.cos(Math.PI*.32)*R,Math.sin(Math.PI*.32)*R);sh.bezierCurveTo(-.1,-.2,-.1,.2,b.x,b.y);const e=new THREE.ExtrudeGeometry(sh,{depth:.06,bevelEnabled:true,bevelThickness:.07,bevelSize:.06,bevelSegments:8,curveSegments:40});e.center();moon.add(new THREE.Mesh(e,mm));}moon.rotation.z=-.35;moon.position.set(.92,.78,-.4);W.add(moon);
/* 빗방울·눈송이 */const dg=new THREE.LatheGeometry([...Array(19)].map((_,i)=>{const a=i/18*Math.PI,s=Math.sin(a);return new THREE.Vector2(.088*s*Math.pow(Math.sin(a/2+.0001)>0?1-i/18*.9:1,.55)*1.05,-.1*Math.cos(a)+(i>9?Math.pow((i-9)/9,2)*.06:0));}),24),dm=M('#58b4ea',.18,{emissive:'#2f8fd0',emissiveIntensity:.2}),sm=M('#8fd0f2',.6,{emissive:'#5fb4e4',emissiveIntensity:.25});
const DX=[[-.52,.1],[-.18,.6],[.2,.3],[.54,.85]],dr=DX.map(([x])=>{const m=new THREE.Mesh(dg,dm);m.position.x=x;W.add(m);return m;}),fl=DX.map(([x])=>{const q=new THREE.Group();for(let i=0;i<3;i++){const m=new THREE.Mesh(new THREE.CapsuleGeometry(.027,.15,4,8),sm);m.rotation.z=i*Math.PI/3;q.add(m);}q.position.x=x;W.add(q);return q;});
const sc=new THREE.Scene();sc.add(W);const hl=new THREE.HemisphereLight('#ffffff','#a9d2ef',2.1),dl=new THREE.DirectionalLight('#fff3dd',1.55),bl=new THREE.DirectionalLight('#8cc8f5',.8);dl.position.set(-2.4,4,4);bl.position.set(3,-1,-2);sc.add(hl,dl,bl);
const cm=new THREE.PerspectiveCamera(20,1,.1,30);cm.position.set(0,.5,7.5);cm.lookAt(.04,.12,0);
const NF=36,cache={};
const pose=(k,u)=>{const nt=k[0]==='1',wx=k.slice(1),T=Math.PI*2*u,wet=wx!=='clear';bm.color.set(nt?'#d6e0f6':wx==='rain'?'#c9d8e6':'#ffffff');for(const a of arms)a.children[0].material.color.set(nt?'#cfdaf2':wx==='rain'?'#c4d4e2':'#f4faff');
 hl.intensity=nt?1.75:2.1;const sq=Math.sin(T*2)*.018;G.scale.set(1+sq,1-sq,1+sq);G.position.y=Math.sin(T)*.035+(wet?.16:0);G.rotation.set(Math.sin(T+1)*.03,Math.sin(T)*(nt?.1:.24),Math.sin(T)*.025);
 const bk=!nt&&(Math.abs(u-.62)<.03);eyes.forEach(e=>e.visible=!nt&&!bk);shut.forEach(e=>e.visible=nt||bk);
 arms.forEach((a,i)=>{const s=i?1:-1;a.rotation.z=s*((nt?-.5:-.25)+Math.sin(T*2+i)*.16);});
 sun.visible=!nt&&wx==='clear';sun.rotation.z=u*Math.PI*2/9;moon.visible=nt;moon.rotation.y=Math.sin(T)*.3;
 dr.forEach((m,i)=>{m.visible=wx==='rain';const f=(u*3+DX[i][1])%1;m.position.y=-.42-f*.55;m.position.z=.1;m.scale.setScalar(Math.min(1,f*5,(1-f)*5)*1.1+.001);});
 fl.forEach((m,i)=>{m.visible=wx==='snow';const f=(u+DX[i][1])%1;m.position.y=-.42-f*.55;m.position.x=DX[i][0]+Math.sin(T+i*2)*.05;m.position.z=.1;m.rotation.z=T/6;m.scale.setScalar(Math.min(1,f*6,(1-f)*6)*1.15+.001);});};
return {NF,cache,draw(rr,k,i){pose(k,i/NF);rr.render(sc,cm);}};};
