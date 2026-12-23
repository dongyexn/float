/* 활엽수(2026-12-23, 시안 2·3번 + 같은 느낌의 보통 나무): 처지는 잎 송이 여러 개를 얹은 수관. 잎은 하나씩 세우지 않고
   '잎 묶음 판'(한 판에 둥근 잎 다발 하나)으로 송이를 기와처럼 덮는다. 음영은 잎이 아니라 수관 전체 법선·높이로 정해 멀리서 한 덩어리로 읽힌다(예전 시안 U가 난잡했던 까닭 = 잎마다 음영).
   umb 우산나무 · weep 늘어진 큰나무 · mid 보통 나무 · mini 가로수. 줄기는 block3d가 TK 값으로 세운다. */
window.__TREE3=THREE=>{
 const V=(x,y,z)=>new THREE.Vector3(x,y,z),CO=h=>new THREE.Color(h),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=(a,b,x)=>{const t=cl((x-a)/(b-a));return t*t*(3-2*t);},rng=s=>()=>(s=(s*16807)%2147483647)/2147483647;
 /* 무늬 한 장: 왼쪽 반 = 빈틈없는 잎 이불(속살·그림자용), 오른쪽 반 = 잎 묶음(바깥은 투명) */
 const leafTex=(()=>{const n=512,mk=()=>{const c=document.createElement('canvas');c.width=n*2;c.height=n;return c.getContext('2d',{willReadFrequently:true});},g=mk(),m=mk(),r=rng(91);g.fillStyle='#d2d5cc';g.fillRect(0,0,n*2,n);
  /* 잎: 끝이 뭉툭한 둥근 잎. 밑에서 끝으로 아주 옅게만 밝아진다 — 잎맥·짙은 밑동 없음(비늘·줄무늬로 보이던 것, 2026-12-23) */
  const path=(q,s)=>{q.beginPath();q.moveTo(0,-s*.5);q.bezierCurveTo(s*.30,-s*.42,s*.46,-s*.06,s*.36,s*.24);q.bezierCurveTo(s*.28,s*.54,-s*.28,s*.54,-s*.36,s*.24);q.bezierCurveTo(-s*.46,-s*.06,-s*.30,-s*.42,0,-s*.5);};
  const leaf=(x,y,s,a,v,mask)=>{if(mask){m.save();m.translate(x,y);m.rotate(a);path(m,s);m.fillStyle='#fff';m.fill();m.restore();}g.save();g.translate(x,y);g.rotate(a);
   g.save();g.shadowColor='rgba(80,108,78,.55)';g.shadowBlur=s*.10;g.shadowOffsetY=s*.02;path(g,s);const q=g.createLinearGradient(0,-s*.5,0,s*.5);q.addColorStop(0,`rgb(${v-32},${v-26},${v-32})`);q.addColorStop(1,`rgb(${v+10},${v+10},${v+3})`);g.fillStyle=q;g.fill();g.restore();g.restore();};
  /* 속살: 둥근 잎이 제각각 방향으로 */g.save();g.beginPath();g.rect(0,0,n,n);g.clip();for(let k=0;k<230;k++){const x=r()*n,y=r()*n,a=r()*6.28,v=212+r()*8|0;for(const ox of [-n,0,n])leaf(x+ox,y,n*.17,a,v,0);}g.restore();
  /* 잎 다발: 가운데서 사방으로 뻗은 둥근 잎 세 겹(바깥 겹부터) */{const Q=[];for(let k=0;k<24;k++)Q.push([Math.sqrt((k+.4)/24)*.305*(.86+r()*.22),k*2.39996+(r()-.5)*.7]);Q.sort((a,b)=>b[0]-a[0]);for(const [R,a] of Q)leaf(n*1.5+Math.cos(a)*R*n,n*.5+Math.sin(a)*R*n,n*(.215+r()*.055),a-Math.PI/2+(r()-.5)*1.3,(221-R*12+r()*8-4)|0,1);}
  const A=g.getImageData(0,0,n*2,n).data,B=m.getImageData(0,0,n*2,n).data,D=new Uint8Array(n*n*8);for(let y=0;y<n;y++)for(let x=0;x<n*2;x++){const s=((n-1-y)*n*2+x)*4,d=(y*n*2+x)*4;D[d]=A[s];D[d+1]=A[s+1];D[d+2]=A[s+2];D[d+3]=x<n?255:B[s+3];}
  const t=new THREE.DataTexture(D,n*2,n,THREE.RGBAFormat);t.colorSpace=THREE.SRGBColorSpace;t.magFilter=THREE.LinearFilter;t.minFilter=THREE.LinearMipmapLinearFilter;t.generateMipmaps=true;t.anisotropy=4;t.needsUpdate=true;return t;})();
 class Bd{constructor(){this.p=[];this.n=[];this.c=[];this.u=[];this.q=[];this.e=[];}v(p,n,c,u,w,m,o){this.q.push(m?m.x:0,m?m.y:0,m?m.z:0);this.e.push(o?o[0]:0,o?o[1]:0,o?1:0);this.p.push(p.x,p.y,p.z);this.n.push(n.x,n.y,n.z);this.c.push(c.r,c.g,c.b);this.u.push(u,w);}geo(){/* 면이 바깥을 보게 뒤집기 */const {p,n,c,u}=this,sw=(A,k,i,j)=>{for(let q=0;q<k;q++){const t=A[i*k+q];A[i*k+q]=A[j*k+q];A[j*k+q]=t;}};for(let i=0;i<p.length/3;i+=3){const o=i*3,a=[p[o+3]-p[o],p[o+4]-p[o+1],p[o+5]-p[o+2]],b=[p[o+6]-p[o],p[o+7]-p[o+1],p[o+8]-p[o+2]],m=[n[o]+n[o+3]+n[o+6],n[o+1]+n[o+4]+n[o+7],n[o+2]+n[o+5]+n[o+8]];if((a[1]*b[2]-a[2]*b[1])*m[0]+(a[2]*b[0]-a[0]*b[2])*m[1]+(a[0]*b[1]-a[1]*b[0])*m[2]<0){sw(p,3,i+1,i+2);sw(n,3,i+1,i+2);sw(c,3,i+1,i+2);sw(u,2,i+1,i+2);sw(this.q,3,i+1,i+2);sw(this.e,3,i+1,i+2);}}const g=new THREE.BufferGeometry();for(const [k,a,s] of [['position',this.p,3],['normal',this.n,3],['uv',this.u,2],['color',this.c,3],['aCc',this.q,3],['aCo',this.e,3]])g.setAttribute(k,new THREE.Float32BufferAttribute(a,s));return g;}}
 const fib=(n,r)=>{const o=[];for(let i=0;i<n;i++){const y=1-2*(i+.5)/n,h=Math.sqrt(1-y*y),a=i*2.39996+(r()-.5)*.5;o.push(V(Math.cos(a)*h,y+(r()-.5)*.5/Math.sqrt(n),Math.sin(a)*h).normalize());}return o;};
 /* 송이 [x,y,z,가로 반지름,세로 반지름] */
 const SH={
  umb:{L:[[.02,.90,0,.36,.225],[.34,.72,.12,.205,.15],[-.34,.74,.14,.21,.155],[.05,.74,-.34,.21,.155],[-.06,.66,.35,.185,.135],[.29,.76,-.22,.17,.13]],cy:.78,top:1.12,bt:.55,pal:['#8ac43a','#56a035','#1f5f36']},
  weep:{L:[[0,.80,0,.38,.31],[.30,.55,.14,.23,.27],[-.29,.56,.17,.235,.27],[.04,.55,-.31,.24,.27],[-.02,.50,.34,.20,.24],[.28,.60,-.20,.20,.24],[-.27,.60,-.2,.2,.24]],cy:.62,top:1.11,bt:.30,pal:['#93c83c','#5fa638','#23663a']},
  mid:{L:[[0,.82,0,.30,.25],[.20,.67,.10,.19,.16],[-.19,.68,.11,.19,.16],[.03,.67,-.22,.185,.16],[-.02,.62,.23,.165,.14]],cy:.72,top:1.07,bt:.48,pal:['#8cc63b','#549f38','#1f5f37']},
  mini:{L:[[0,.60,0,.20,.17],[.13,.48,.05,.135,.12],[-.12,.49,.07,.135,.12],[.01,.48,-.13,.135,.12]],cy:.52,top:.77,bt:.36,pal:['#8ec63c','#56a035','#1f5f36'],lf:.8}};
 /* 줄기: 높이·밑 반지름·위 반지름·가지 끝 */
 const TK={umb:{h:.72,r0:.092,r1:.058,b:[[.30,.66,.11],[-.30,.68,.13],[.04,.68,-.30]]},weep:{h:.62,r0:.100,r1:.070,b:[]},mid:{h:.62,r0:.080,r1:.052,b:[[.17,.60,.08],[-.17,.60,.09]]}};
 const build=(S,seed,lo,st)=>{const B=new Bd(),r=rng(seed*131+7),P=S.pal.map((h,i)=>CO(h).multiplyScalar(i===2?.80:.92)),lf=S.lf||1,nrm=(p,nn)=>V(p.x*1.05,(p.y-S.cy)*1.25+.12,p.z*1.05).normalize().lerp(nn,.32).normalize(),
   col=(p,y,ry,k)=>{const v=cl((p.y-S.bt)/(S.top-S.bt)),c=P[2].clone().lerp(P[1],sm(0,.5,v)).lerp(P[0],sm(.4,1,v));return c.multiplyScalar((.72+.32*sm(-.8,.7,(p.y-y)/ry))*k*1.08);};
  S.L.forEach(([x,y,z,rx,ry],li)=>{const C=V(x,y,z),big=rx>.25,nv=lo?(big?7:5):(big?12:8),nu=lo?(big?11:8):(big?20:13);
   /* 송이마다 작은 뭉치 몇 개: 뭉치 가운데는 부풀고 밝게, 사이 골은 들어가고 짙게 — 명암은 이 크기에서만 난다 */
   const W=fib(big?15:7,r),wr=big?.62:.92,bump=d=>{let a=9;for(const q of W)a=Math.min(a,2-2*q.dot(d));return sm(0,1,1-Math.sqrt(a)/wr);},sf=(d,k)=>{const h=bump(d);return [V(d.x*rx,d.y*ry*(d.y<0?.75:1),d.z*rx).multiplyScalar(k*(.93+.12*h)).add(C),h];},tn=(p,h,k)=>col(p,y,ry,k*(.80+.27*h));
   const pt=(j,i)=>{const t=j/nv*Math.PI,a=(i%nu)/nu*6.28318,d=V(Math.sin(t)*Math.cos(a),Math.cos(t),Math.sin(t)*Math.sin(a)),[p,h]=sf(d,lo?.93:.86);return [p,nrm(p,d),tn(p,h,.95),i/nu*.46+.02,.98-j/nv*.96];};
   const ins=(p,e0)=>S.L.some(([a,b,c,q,s],k)=>k!==li&&((p.x-a)/q)**2+((p.y-b)/s)**2+((p.z-c)/q)**2<e0);
   for(let j=0;j<nv;j++)for(let i=0;i<nu;i++){const q=[pt(j,i),pt(j,i+1),pt(j+1,i+1),pt(j+1,i)];if(q.every(e=>ins(e[0],.74)))continue;for(const T of j===0?[[0,2,3]]:j===nv-1?[[0,1,2]]:[[0,1,2],[0,2,3]])for(const k of T)B.v(...q[k]);}
   const n=Math.round((lo?300:1050)*rx*rx/lf/lf*(big?1:1.15));for(const d of fib(n,r)){if(d.y<-.7)continue;const [p,h]=sf(d,1);if(ins(p,.84))continue;const nn=V(d.x/rx,d.y/ry,d.z/rx).normalize();
    /* 다발 판: 셰이더(hook)가 화면을 보게 돌린다 → 윤곽이 둥근 잎 물결. 훅이 없는 재질에선 면에 누운 판 그대로 */
    /* st: 건물로 합쳐지는 나무(정자목)는 훅을 못 쓴다 — 쿼터뷰 네 방향 중 가까운 둘을 바라보는 판 두 장으로 대신 */
    const L=(lo?.126:.087)*lf*(.84+r()*.34),k=.986+r()*.028,pc=p.clone().addScaledVector(nn,L*.04),ro=(r()*4|0),N0=nrm(p,nn),UV=[[-1,-1],[1,-1],[1,1],[-1,1]],F=st?nn.y>.5?[V(0,1,0)]:[[1,1],[1,-1],[-1,1],[-1,-1]].map(([a,b])=>V(a*.58,.57,b*.58)).sort((a,b)=>b.dot(nn)-a.dot(nn)).slice(0,2):[nn];
    for(const f of F){const e1=V(0,1,0).cross(f);if(e1.lengthSq()<1e-3)e1.set(1,0,0);e1.normalize();const e2=V().crossVectors(f,e1),Q=UV.map(([a,b],i)=>{const [ua,ub]=UV[(i+ro)%4];return [pc.clone().addScaledVector(e1,a*L).addScaledVector(e2,b*L),N0,tn(p,h,k*(b>0?1.03:.93)),.75+ua*.222,.5+ub*.444,st?null:pc,st?null:[a*L,b*L]];});for(const q of [0,1,2,0,2,3])B.v(...Q[q]);}}});
  return B.geo();};
 const make=(name,seed=1,st)=>{const S=SH[name],g=build(S,seed,0,st);if(st)return g;g.userData.far=build(S,seed,1);
  /* 그림자 전용: 송이마다 거친 알 */const Q=[];for(const [x,y,z,rx,ry] of S.L){const e=new THREE.IcosahedronGeometry(1,1),p=e.attributes.position;for(let i=0;i<p.count;i++){const Y=p.getY(i);p.setXYZ(i,p.getX(i)*rx*1.02+x,Y*ry*(Y<0?.78:1)+y,p.getZ(i)*rx*1.02+z);}Q.push(p.array);}
  const f=new Float32Array(Q.reduce((a,b)=>a+b.length,0));let o=0;for(const a of Q){f.set(a,o);o+=a.length;}const s=new THREE.BufferGeometry();s.setAttribute('position',new THREE.BufferAttribute(f,3));s.setAttribute('uv',new THREE.BufferAttribute(new Float32Array(f.length/3*2).fill(.2),2));s.computeVertexNormals();g.userData.sh=s;return g;};
 /* 잎 다발을 화면 쪽으로 돌리는 셰이더 조각. 다른 훅(바람·계절) 뒤에 부르면 그보다 먼저 계산된다 */
 const hook=m=>{const pv=m.onBeforeCompile,k0=m.customProgramCacheKey();m.onBeforeCompile=(sh,r)=>{pv.call(m,sh,r);sh.vertexShader='attribute vec3 aCc;attribute vec3 aCo;\n'+sh.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
 if(aCo.z>.5){mat3 Mb=mat3(modelViewMatrix);
 #ifdef USE_INSTANCING
 Mb=Mb*mat3(instanceMatrix);
 #endif
 float s2=dot(Mb[0],Mb[0]);transformed=aCc+(vec3(aCo.xy,0.)*Mb)/sqrt(s2);}`);};m.customProgramCacheKey=()=>k0+'_bb';return m;};
 return {leafTex,make,SH,TK,AT:.42,hook};};
