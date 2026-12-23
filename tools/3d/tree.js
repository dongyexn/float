/* 활엽수(2026-12-23, 시안 2·3번 + 같은 느낌의 키 큰 나무): 처지는 잎 송이 여러 개를 얹은 수관. 잎은 하나씩 세우지 않고
   '잎 묶음 판'(한 판에 잎 열 장)으로 송이를 기와처럼 덮는다. 음영은 잎이 아니라 수관 전체 법선·높이로 정해 멀리서 한 덩어리로 읽힌다(예전 시안 U가 난잡했던 까닭 = 잎마다 음영).
   umb 우산나무 · weep 늘어진 큰나무 · tall 키 큰 나무 · mini 가로수. 줄기는 block3d가 TK 값으로 세운다. */
window.__TREE3=THREE=>{
 const V=(x,y,z)=>new THREE.Vector3(x,y,z),CO=h=>new THREE.Color(h),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=(a,b,x)=>{const t=cl((x-a)/(b-a));return t*t*(3-2*t);},rng=s=>()=>(s=(s*16807)%2147483647)/2147483647;
 /* 무늬 한 장: 왼쪽 반 = 빈틈없는 잎 이불(속살·그림자용), 오른쪽 반 = 잎 묶음(바깥은 투명) */
 const leafTex=(()=>{const n=512,mk=()=>{const c=document.createElement('canvas');c.width=n*2;c.height=n;return c.getContext('2d',{willReadFrequently:true});},g=mk(),m=mk(),r=rng(91);g.fillStyle='#b4b8ac';g.fillRect(0,0,n*2,n);
  const path=(q,s)=>{q.beginPath();q.moveTo(0,-s*.5);q.bezierCurveTo(s*.50,-s*.42,s*.56,s*.10,s*.08,s*.50);q.quadraticCurveTo(0,s*.56,-s*.08,s*.50);q.bezierCurveTo(-s*.56,s*.10,-s*.50,-s*.42,0,-s*.5);};
  const leaf=(x,y,s,a,v,mask)=>{if(mask){m.save();m.translate(x,y);m.rotate(a);path(m,s);m.fillStyle='#fff';m.fill();m.restore();}g.save();g.translate(x,y);g.rotate(a);
   g.save();g.translate(0,s*.05);path(g,s*1.05);g.fillStyle='rgba(74,96,72,.34)';if(!mask)g.fill();g.restore();const q=g.createLinearGradient(0,-s*.5,0,s*.55);q.addColorStop(0,`rgb(${v-58},${v-50},${v-58})`);q.addColorStop(.5,`rgb(${v-8},${v-6},${v-10})`);q.addColorStop(1,`rgb(${v+18},${v+18},${v+8})`);path(g,s);g.fillStyle=q;g.fill();
   g.save();path(g,s);g.clip();g.fillStyle='rgba(60,84,60,.10)';g.fillRect(0,-s,s,s*2);g.restore();g.strokeStyle='rgba(255,255,236,.22)';g.lineWidth=s*.022;g.beginPath();g.moveTo(0,-s*.34);g.lineTo(0,s*.36);g.stroke();g.restore();};
  g.save();g.beginPath();g.rect(0,0,n,n);g.clip();for(let j=9;j>=-1;j--)for(let i=-1;i<8;i++){const x=(i+(j%2?.5:0)+.3+(r()-.5)*.3)*n/7,y=(j+.4)*n/8.4;leaf(x,y,n*.21,(r()-.5)*.7,196+r()*14|0,0);}g.restore();
  /* 묶음: 아래 잎부터 그리고 위 잎이 덮는다 */const L=[[.5,.80,0],[.31,.72,.30],[.69,.72,-.30],[.17,.56,.62],[.83,.56,-.62],[.42,.60,.10],[.60,.58,-.12],[.28,.40,.42],[.72,.40,-.42],[.50,.42,0],[.40,.24,.22],[.61,.24,-.22]];for(const [x,y,a] of L)leaf(n+x*n,y*n,n*.36*(.94+r()*.12),a+(r()-.5)*.12,208+r()*16|0,1);
  const A=g.getImageData(0,0,n*2,n).data,B=m.getImageData(0,0,n*2,n).data,D=new Uint8Array(n*n*8);for(let y=0;y<n;y++)for(let x=0;x<n*2;x++){const s=((n-1-y)*n*2+x)*4,d=(y*n*2+x)*4;D[d]=A[s];D[d+1]=A[s+1];D[d+2]=A[s+2];D[d+3]=x<n?255:B[s+3];}
  const t=new THREE.DataTexture(D,n*2,n,THREE.RGBAFormat);t.colorSpace=THREE.SRGBColorSpace;t.magFilter=THREE.LinearFilter;t.minFilter=THREE.LinearMipmapLinearFilter;t.generateMipmaps=true;t.anisotropy=4;t.needsUpdate=true;return t;})();
 class Bd{constructor(){this.p=[];this.n=[];this.c=[];this.u=[];}v(p,n,c,u,w){this.p.push(p.x,p.y,p.z);this.n.push(n.x,n.y,n.z);this.c.push(c.r,c.g,c.b);this.u.push(u,w);}geo(){/* 면이 바깥을 보게 뒤집기 */const {p,n,c,u}=this,sw=(A,k,i,j)=>{for(let q=0;q<k;q++){const t=A[i*k+q];A[i*k+q]=A[j*k+q];A[j*k+q]=t;}};for(let i=0;i<p.length/3;i+=3){const o=i*3,a=[p[o+3]-p[o],p[o+4]-p[o+1],p[o+5]-p[o+2]],b=[p[o+6]-p[o],p[o+7]-p[o+1],p[o+8]-p[o+2]],m=[n[o]+n[o+3]+n[o+6],n[o+1]+n[o+4]+n[o+7],n[o+2]+n[o+5]+n[o+8]];if((a[1]*b[2]-a[2]*b[1])*m[0]+(a[2]*b[0]-a[0]*b[2])*m[1]+(a[0]*b[1]-a[1]*b[0])*m[2]<0){sw(p,3,i+1,i+2);sw(n,3,i+1,i+2);sw(c,3,i+1,i+2);sw(u,2,i+1,i+2);}}const g=new THREE.BufferGeometry();for(const [k,a,s] of [['position',this.p,3],['normal',this.n,3],['uv',this.u,2],['color',this.c,3]])g.setAttribute(k,new THREE.Float32BufferAttribute(a,s));return g;}}
 const fib=(n,r)=>{const o=[];for(let i=0;i<n;i++){const y=1-2*(i+.5)/n,h=Math.sqrt(1-y*y),a=i*2.39996+(r()-.5)*.5;o.push(V(Math.cos(a)*h,y+(r()-.5)*.5/Math.sqrt(n),Math.sin(a)*h).normalize());}return o;};
 /* 송이 [x,y,z,가로 반지름,세로 반지름] */
 const SH={
  umb:{L:[[.02,.90,0,.36,.225],[.34,.72,.12,.205,.15],[-.34,.74,.14,.21,.155],[.05,.74,-.34,.21,.155],[-.06,.66,.35,.185,.135],[.29,.76,-.22,.17,.13]],cy:.78,top:1.12,bt:.55,pal:['#8ac43a','#56a035','#1f5f36']},
  weep:{L:[[0,.80,0,.38,.31],[.30,.55,.14,.23,.27],[-.29,.56,.17,.235,.27],[.04,.55,-.31,.24,.27],[-.02,.50,.34,.20,.24],[.28,.60,-.20,.20,.24],[-.27,.60,-.2,.2,.24]],cy:.62,top:1.11,bt:.30,pal:['#93c83c','#5fa638','#23663a']},
  tall:{L:[[.0,1.20,0,.215,.20],[.20,.99,.07,.175,.145],[-.19,.95,-.05,.18,.15],[.02,.94,-.20,.165,.14],[-.03,1.0,.15,.155,.135],[.23,.70,-.09,.17,.135],[-.17,.67,.18,.175,.14],[-.17,.71,-.19,.155,.125],[.12,.64,.21,.145,.115]],cy:.92,top:1.40,bt:.53,pal:['#8cc63b','#529e37','#1d5c37']},
  mini:{L:[[0,.60,0,.20,.17],[.13,.48,.05,.135,.12],[-.12,.49,.07,.135,.12],[.01,.48,-.13,.135,.12]],cy:.52,top:.77,bt:.36,pal:['#8ec63c','#56a035','#1f5f36'],lf:.8}};
 /* 줄기: 높이·밑 반지름·위 반지름·가지 끝 */
 const TK={umb:{h:.72,r0:.092,r1:.058,b:[[.30,.66,.11],[-.30,.68,.13],[.04,.68,-.30]]},weep:{h:.62,r0:.100,r1:.070,b:[]},tall:{h:1.02,r0:.082,r1:.044,b:[[.20,.66,-.08],[-.15,.62,.16],[-.15,.67,-.17],[.16,.92,.06]]}};
 const build=(S,seed,lo)=>{const B=new Bd(),r=rng(seed*131+7),P=S.pal.map(h=>CO(h).multiplyScalar(.92)),lf=S.lf||1,nrm=(p,nn)=>V(p.x*1.05,(p.y-S.cy)*1.25+.12,p.z*1.05).normalize().lerp(nn,.42).normalize(),
   col=(p,y,ry,k)=>{const v=cl((p.y-S.bt)/(S.top-S.bt)),c=P[2].clone().lerp(P[1],sm(0,.5,v)).lerp(P[0],sm(.4,1,v));return c.multiplyScalar((.62+.42*sm(-.8,.7,(p.y-y)/ry))*k*1.08);};
  S.L.forEach(([x,y,z,rx,ry],li)=>{const C=V(x,y,z),big=rx>.25,nv=lo?(big?6:4):(big?9:7),nu=lo?(big?10:7):(big?16:11),pt=(j,i)=>{const t=j/nv*Math.PI,a=(i%nu)/nu*6.28318,d=V(Math.sin(t)*Math.cos(a),Math.cos(t),Math.sin(t)*Math.sin(a)),k=lo?.99:.94,p=V(d.x*rx*k,d.y*ry*(d.y<0?.75:1)*k,d.z*rx*k).add(C);return [p,nrm(p,d),col(p,y,ry,lo?.93:.76),i/nu*.46+.02,.98-j/nv*.96];};
   const ins=(p,e0)=>S.L.some(([a,b,c,q,s],k)=>k!==li&&((p.x-a)/q)**2+((p.y-b)/s)**2+((p.z-c)/q)**2<e0);
   for(let j=0;j<nv;j++)for(let i=0;i<nu;i++){const q=[pt(j,i),pt(j,i+1),pt(j+1,i+1),pt(j+1,i)];if(q.every(e=>ins(e[0],.8)))continue;for(const T of j===0?[[0,2,3]]:j===nv-1?[[0,1,2]]:[[0,1,2],[0,2,3]])for(const k of T)B.v(...q[k]);}
   const n=Math.round((lo?230:560)*rx*rx/lf/lf*(big?1:1.15));for(const d of fib(n,r)){if(d.y<-.66)continue;const p=V(d.x*rx,d.y*ry*(d.y<0?.75:1),d.z*rx).add(C);if(ins(p,.86))continue;const nn=V(d.x/rx,d.y/ry,d.z/rx).normalize(),out=V(d.x,0,d.z);if(out.length()<.2)out.set(r()-.5,0,r()-.5);out.normalize();
    const dn=out.multiplyScalar(.55).add(V(0,-1,0));dn.addScaledVector(nn,-dn.dot(nn)).normalize().applyAxisAngle(nn,(r()-.5)*.8);const sd=V().crossVectors(nn,dn),L=(lo?.30:.235)*lf*(.88+r()*.3),W=L*.52,k=.94+r()*.13,at=(l,w,u)=>p.clone().addScaledVector(dn,l*L).addScaledVector(sd,w*W).addScaledVector(nn,u*L);
    const R=[[-.42,-.03,.98,.9],[.10,.10,.5,1],[.58,.13+r()*.09,.02,1.1]].map(([l,u,v,b])=>[-1,1].map(w=>{const q=at(l,w,u-.10*(l>0?1:.6));return [q,nrm(q,nn),col(q,y,ry,k*b),.75-w*.24,v];}));
    for(let j=0;j<2;j++)for(const [a,b] of [[0,0],[0,1],[1,1],[0,0],[1,1],[1,0]])B.v(...R[j+a][b]);}});
  return B.geo();};
 const make=(name,seed=1)=>{const S=SH[name],g=build(S,seed,0);g.userData.far=build(S,seed,1);
  /* 그림자 전용: 송이마다 거친 알 */const Q=[];for(const [x,y,z,rx,ry] of S.L){const e=new THREE.IcosahedronGeometry(1,1),p=e.attributes.position;for(let i=0;i<p.count;i++){const Y=p.getY(i);p.setXYZ(i,p.getX(i)*rx*1.02+x,Y*ry*(Y<0?.78:1)+y,p.getZ(i)*rx*1.02+z);}Q.push(p.array);}
  const f=new Float32Array(Q.reduce((a,b)=>a+b.length,0));let o=0;for(const a of Q){f.set(a,o);o+=a.length;}const s=new THREE.BufferGeometry();s.setAttribute('position',new THREE.BufferAttribute(f,3));s.setAttribute('uv',new THREE.BufferAttribute(new Float32Array(f.length/3*2).fill(.2),2));s.computeVertexNormals();g.userData.sh=s;return g;};
 return {leafTex,make,SH,TK,AT:.42};};
