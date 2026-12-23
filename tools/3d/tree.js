/* 나무(2026-12-23 밤, 쁘띠 플래닛 나무 도감을 보고 처음부터 다시): 원리
   ① 수관 = 잎을 기와처럼 3~5줄 두른 '모자'를 여러 개 겹친 것(큰 모자 하나 + 곁 모자 넷·다섯). 모자 끝은 살짝 벌어지고 밑은 비어 어둡다
   ② 종이 달라도 몸은 같은 방식 — 잎 모양(둥근 잎·부채 잎·바늘 치마)·모자 배치·색·꽃만 바꾼다
   ③ 줄기 = 병 모양: 밑이 세 갈래로 불룩, 허리가 잘록, 위에서 벌어져 모자 밑으로 들어간다
   ④ 잎은 투명 그림판이 아니라 작은 메시, 무늬 없이 꼭짓점 색(윗줄에 가린 밑동은 짙게, 꼭대기는 밝게) */
window.__TREE3=THREE=>{
 const V=(x,y,z)=>new THREE.Vector3(x,y,z),CO=h=>new THREE.Color(h),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=(a,b,x)=>{const t=cl((x-a)/(b-a));return t*t*(3-2*t);},rng=s=>()=>(s=(s*16807)%2147483647)/2147483647,mix=(a,b,t)=>a.clone().lerp(b,t);
 const leafTex=(()=>{const t=new THREE.DataTexture(new Uint8Array([255,255,255,255]),1,1,THREE.RGBAFormat);t.needsUpdate=true;return t;})();
 class Bd{constructor(){this.p=[];this.n=[];this.c=[];}v(p,n,c){this.p.push(p.x,p.y,p.z);this.n.push(n.x,n.y,n.z);this.c.push(c.r,c.g,c.b);}
  tri(a,b,c){/* [점,법선,색] ×3 — 법선 쪽을 보게 감는다 */const u=b[0].clone().sub(a[0]).cross(c[0].clone().sub(a[0])),d=u.dot(a[1])+u.dot(b[1])+u.dot(c[1]);for(const q of d>=0?[a,b,c]:[a,c,b])this.v(...q);}
  geo(){const g=new THREE.BufferGeometry(),n=this.p.length/3;g.setAttribute('position',new THREE.Float32BufferAttribute(this.p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(this.n,3));g.setAttribute('uv',new THREE.BufferAttribute(new Float32Array(n*2),2));g.setAttribute('color',new THREE.Float32BufferAttribute(this.c,3));return g;}}
 /* 잎 모양 [길이 t, 폭 비] */
 const LF={round:[[0,.62],[.50,1],[.80,.82],[.95,.44]],fan:[[0,.20],[.50,.78],[.80,.98],[.97,.58]],petal:[[0,.45],[.50,1],[.80,.84],[.97,.44]],low:[[0,.75],[.55,1],[.90,.58]]};
 const leaf=(B,P,Q,N0,W,c,pf,o={})=>{const {bow=.08,puff=.30,tip=1}=o,D=Q.clone().sub(P),L=D.length();D.normalize();const R=V().crossVectors(D,N0).normalize(),N=V().crossVectors(R,D).normalize();if(N.dot(N0)<0)N.negate();const nn=N.clone().lerp(N0,.55).normalize();
  const S=pf.map(([t,w])=>{const p=P.clone().addScaledVector(D,L*t).addScaledVector(N,L*bow*Math.sin(t*3.1)),q=t<.5?mix(c[0],c[1],t/.5):mix(c[1],c[2],(t-.5)/.5);return [-1,1].map(s=>[p.clone().addScaledVector(R,s*W*w).addScaledVector(N,-W*.16*w),nn.clone().addScaledVector(R,s*puff).normalize(),s<0?q.clone().multiplyScalar(.93):q]);}),T=[P.clone().addScaledVector(D,L*tip),nn.clone().addScaledVector(D,.12).normalize(),c[2]];
  for(let i=0;i<S.length-1;i++){B.tri(S[i][0],S[i][1],S[i+1][1]);B.tri(S[i][0],S[i+1][1],S[i+1][0]);}const E=S[S.length-1];B.tri(E[0],E[1],T);};
 /* 모자 하나: C 꼭지점, R 반지름, H 높이 */
 const cap=(B,C,R,H,o)=>{const {rows=4,r,lo,tilt=0,az=0,pal=PA,v=1,lw=.057,kind='round',flare=.10,pw=1.55,len=.62}=o,A=V(Math.sin(tilt)*Math.cos(az),Math.cos(tilt),Math.sin(tilt)*Math.sin(az)),X=V(0,0,1).cross(A).normalize(),Z=V().crossVectors(X,A);
  const pr=s=>[R*(Math.pow(Math.sin(Math.min(1,s)*1.40),.92)+flare*Math.pow(s,5)),-H*Math.pow(s,pw)],at=(s,a,q)=>{const [x,y]=pr(s);return V().addScaledVector(X,x*q*Math.cos(a)).addScaledVector(Z,x*q*Math.sin(a)).addScaledVector(A,y+(q-1)*R*(1-s)).add(C);},nm=(s,a)=>{const [x0,y0]=pr(Math.max(0,s-.04)),[x1,y1]=pr(s+.04),d=Math.hypot(x1-x0,y1-y0),nx=(y0-y1)/d,ny=(x1-x0)/d;return V().addScaledVector(X,nx*Math.cos(a)).addScaledVector(Z,nx*Math.sin(a)).addScaledVector(A,ny).normalize();};
  const K=lo?Math.max(2,Math.round(rows*.62)):rows,W=lw*(lo?1.45:1),pf=lo?LF.low:LF[kind],st=1/K;
  for(let k=0;k<K;k++){const s1=(k+1)*st+(k?0:.03),s0=Math.max(0,s1-st*(1+len)),rm=pr(s0+(s1-s0)*.6)[0],n=k?Math.max(6,Math.round(Math.PI*rm/W)):(lo?5:7),w=Math.PI*rm/n*(kind==='fan'?1.16:kind==='petal'?1.06:1.12),a0=(k%2)*Math.PI/n+r()*.3,u=(k+.5)/K;
   const mid=mix(mix(pal[1],pal[2],sm(0,1,u)),pal[0],.55*Math.pow(1-u,2)*v).lerp(pal[3],(1-v)*.45+.18*sm(.6,1,u));
   for(let i=0;i<n;i++){const a=a0+i/n*6.28318+(r()-.5)*.12,e=s1+(r()-.5)*st*.30,j=lo?1:.95+r()*.10,c1=mid.clone().multiplyScalar(j),c0=c1.clone().lerp(pal[4],k?(lo?.30:.62):.0)/* 멀리서는 잎 줄 명암을 약하게 — 숲이 자글거리지 않게 */,c2=mix(c1,pal[0],.20*v+.06);leaf(B,at(s0,a,k?.95:1),at(e,a+(r()-.5)*.13*(k?1:2),1.04+r()*.045),nm((s0+e)/2,a),w,[c0,c1,c2],pf,{puff:kind==='fan'?.18:.30,tip:kind==='fan'||kind==='petal'?.93:1.0});}}
  /* 속 껍질(그늘) */const m=lo?6:10,dk=kind==='fan'?mix(pal[3],pal[2],.45):pal[4],Rg=[.02,.5,.93].map(s=>[...Array(m)].map((_,i)=>[at(s,i/m*6.28318,lo?.80:.88),nm(s,i/m*6.28318),dk])),d=A.clone().negate(),bt=[C.clone().addScaledVector(A,-H*.55),d,dk];for(let i=0;i<m;i++){const j=(i+1)%m;B.tri(Rg[0][i],Rg[1][i],Rg[1][j]);B.tri(Rg[1][i],Rg[2][i],Rg[2][j]);B.tri(Rg[1][i],Rg[2][j],Rg[1][j]);B.tri([Rg[2][i][0],d,dk],[Rg[2][j][0],d,dk],bt);}
  return {at,nm,sh:[C.x-A.x*H*.55,C.y-A.y*H*.55,C.z-A.z*H*.55,R*1.0,H*.52]};};
 const P5=L=>L.map(CO);
 /* 잎 색(2026-12-23): 내 집 큰 화분 잎(#7ccb78 → #3f9a50)과 같은 맑은 초록 한 가족, 어두운 쪽도 탁하지 않게 */const PA=P5(['#79bf52','#4a9a40','#328044','#28703f','#1c5232']),PB=P5(['#80c458','#529f45','#398748','#2d7441','#205835']),PG=P5(['#a3cf5c','#72b04c','#4f9845','#3a8243','#275f36']),PW=P5(['#6fb850','#419240','#2d7a44','#22683e','#194e31']),PF=P5(['#549f68','#338055','#256b4b','#1d5b42','#154636']);
 /* 병 모양 줄기: h 높이, r 허리 반지름, k 밑 불룩, up 위 벌어짐 */
 const trunk=(tk,lo)=>{const {h,r,k=1.55,up=1.25,ph=.4}=tk,n=lo?7:14,Y=lo?[0,.22,.6,1]:[0,.05,.14,.26,.42,.62,.82,1],rad=t=>{const b=Math.exp(-Math.pow((t-.10)/.24,2))*(k-1),u=Math.pow(cl((t-.55)/.45),1.8)*(up-1);return r*(1+b+u)*(t<.05?.80+.20*t/.05:1);};
  const p=[],uv=[],I=[];Y.forEach((t,j)=>{for(let i=0;i<=n;i++){const a=i/n*6.28318,lb=1+.19*Math.cos(3*a+ph)*Math.pow(1-t,2.2),x=rad(t)*lb;p.push(Math.cos(a)*x,h*t-(t?0:.03),Math.sin(a)*x);uv.push(i/n*2,.03+t*.94);}if(j)for(let i=0;i<n;i++){const b=(j-1)*(n+1)+i,c=j*(n+1)+i;I.push(b,c,b+1,c,c+1,b+1);}});
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setIndex(I);g.computeVertexNormals();{const N=g.attributes.normal;for(let j=0;j<Y.length;j++){const a=j*(n+1),b=a+n,q=V(N.getX(a)+N.getX(b),N.getY(a)+N.getY(b),N.getZ(a)+N.getZ(b)).normalize();N.setXYZ(a,q.x,q.y,q.z);N.setXYZ(b,q.x,q.y,q.z);}}return g.toNonIndexed();};
 /* 모자 배치: top=[높이,R,H,줄], ring=[수, 거리, 높이, 들쭉날쭉, R, H, 줄, 기울기] */
 const crown=(B,r,lo,o)=>{const a0=r()*6.28,sh=[],b=[],CP=[];const add=(C,R,H,q)=>{const c=cap(B,C,R,H,{r,lo,...o.cap,...q});sh.push(c.sh);CP.push(c);};for(const [n,d,y,dy,R,H,rows,tl,v=.6] of o.ring)for(let i=0;i<n;i++){const a=a0+(n>3?0:.6)+i/n*6.28318+(r()-.5)*.25,q=.94+r()*.12,h=y+(i%2?dy:-dy)+(r()-.5)*.02,x=Math.cos(a)*d,z=Math.sin(a)*d;add(V(x,h,z),R*q,H*q,{rows,tilt:tl,az:a,v});b.push([x*.85,h-H*.40,z*.85]);}
  const [y,R,H,rows]=o.top,ox=(o.off||0)*Math.cos(a0+1),oz=(o.off||0)*Math.sin(a0+1);add(V(ox,y,oz),R,H,{rows,v:1});{/* 큰 모자 밑·모자 사이 골은 어둡게 */const y0=y-H*.70;for(let i=0;i<B.p.length;i+=3){const d=Math.hypot(B.p[i]-ox,B.p[i+2]-oz)/R,q=1-(lo?.24:.36)*sm(1.12,.55,d)*sm(y0+.04,y0-.10,B.p[i+1]);if(q<.999){B.c[i]*=q;B.c[i+1]*=q;B.c[i+2]*=q;}}}
  return {sh,CP,tk:{...o.tk,b:o.br?b:[]}};};
 const T={
  /* 1 기본 활엽수: 큰 모자 + 곁 모자 다섯 */base:(B,r,lo)=>crown(B,r,lo,{top:[1.40,.325,.40,4],off:.05,br:1,ring:[[5,.38,1.00,.075,.295,.35,4,.22,.6]],cap:{pal:PA,flare:.12},tk:{h:.80,r:.092,k:1.80,up:1.55,br:1.6}}),
  /* 2 넓은 우산나무 */wide:(B,r,lo)=>crown(B,r,lo,{top:[1.27,.40,.27,4],off:.05,br:1,ring:[[4,.39,1.05,.05,.30,.23,3,.22]],cap:{pal:PW,flare:.13},tk:{h:.86,r:.088,k:1.75,up:1.6,br:1.7}}),
  /* 3 은행나무: 부채 잎, 고깔 꼴 */ginkgo:(B,r,lo)=>crown(B,r,lo,{top:[1.36,.30,.27,3],ring:[[5,.36,1.08,.05,.255,.22,3,.30,.75]],br:1,cap:{pal:PG,kind:'fan',lw:.067,flare:.14},tk:{h:.84,r:.086,k:1.75,up:1.5,br:1.5}}),
  /* 4 벚나무: 기본 몸, 결이 넓은 꽃잎(색은 게임이 봄에만 분홍으로) */bloom:(B,r,lo)=>crown(B,r,lo,{top:[1.34,.33,.38,4],off:.04,br:1,ring:[[4,.35,.98,.07,.29,.33,3,.22,.6]],cap:{pal:PB,lw:.067,kind:'petal'},tk:{h:.78,r:.090,k:1.75,up:1.5,br:1.6}}),
  /* 5 전나무: 치마 세 겹 */fir:(B,r,lo)=>{const sh=[];for(const [y,R,H,rows,v] of [[.84,.40,.33,3,.45],[1.13,.315,.33,3,.65],[1.40,.225,.31,3,.85],[1.62,.135,.29,2,1]])sh.push(cap(B,V(0,y,0),R,H,{r,lo,rows,v,pal:PF,lw:.068,flare:.30,pw:1.15,tilt:0}).sh);return {sh,tk:{h:.66,r:.085,k:1.6,up:1.1,b:[]}};},
  /* 가로수: 모자 두 겹 */street:(B,r,lo)=>{const sh=[];for(const [y,R,H,rows,v] of [[1.02,.40,.44,4,.6],[1.30,.31,.40,4,1]])sh.push(cap(B,V(0,y,0),R,H,{r,lo,rows,v,lw:.067}).sh);return {sh,tk:{h:.62,r:.09,b:[]}};}};
 const KIND={umb:'base',weep:'ginkgo',mid:'wide',sak:'bloom',mini:'street',big:'wide',fir:'fir'},TK={};let force=null;
 const build=(k,seed,lo)=>{const B=new Bd(),o=T[k](B,rng(seed*7919+13),lo);return [B.geo(),o];};
 const make=(name,seed=1,st)=>{const k=name==='mini'||name==='fir'?KIND[name]:force||KIND[name]||name,[g,o]=build(k,seed,0),s0=name==='mini'?.62:1;g.userData.far=build(k,seed,1)[0];TK[name]=o.tk;
  const Q=[];for(const [x,y,z,rx,ry] of o.sh){const e=new THREE.IcosahedronGeometry(1,1),p=e.attributes.position;for(let i=0;i<p.count;i++)p.setXYZ(i,p.getX(i)*rx+x,p.getY(i)*ry+y,p.getZ(i)*rx+z);Q.push(p.array);}const f=new Float32Array(Q.reduce((a,b)=>a+b.length,0));let w=0;for(const a of Q){f.set(a,w);w+=a.length;}const s=new THREE.BufferGeometry();s.setAttribute('position',new THREE.BufferAttribute(f,3));s.setAttribute('uv',new THREE.BufferAttribute(new Float32Array(f.length/3*2),2));s.computeVertexNormals();g.userData.sh=s;
  if(s0!==1)for(const q of [g,g.userData.far,s])q.scale(s0,s0,s0);return g;};
 return {leafTex,make,TK,AT:0,hook:m=>m,T,trunk,set force(v){force=v;},get force(){return force;}};};
