/* 활엽수 수관(2026-12-23): 쁘띠 플래닛·포코피아처럼 봉긋한 송이를 이은 '한 덩어리'. 예전 시안 U(잎을 하나하나 세운 나무)가 멀리서 난잡해 보인 까닭은 잎마다 음영이 따로 졌기 때문 —
   여기서는 음영은 수관 전체 기준으로 매끈하게, 잎 결은 무늬(멀어지면 밉맵으로 저절로 사라짐)로, 튀어나온 잎은 가까운 모양에만 넣는다. */
window.__TREE3=THREE=>{
 const V3=THREE.Vector3,rng=s=>()=>(s=(s*16807)%2147483647)/2147483647,cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
 /* 잎 무늬: 비늘처럼 겹친 둥근 잎(아래로 처짐), 회색조 — 평균 밝기는 옛 무늬(#d6)와 같게 */
 const leafTex=(()=>{const n=512,c=document.createElement('canvas');c.width=c.height=n;const g=c.getContext('2d'),r=rng(41);g.fillStyle='#c4c4c4';g.fillRect(0,0,n,n);
  const leaf=(x,y,s,a,v)=>{g.save();g.translate(x,y);g.rotate(a);const p=k=>{g.beginPath();g.moveTo(0,-s*.62*k);g.bezierCurveTo(s*.62*k,-s*.5*k,s*.58*k,s*.35*k,0,s*.72*k);g.bezierCurveTo(-s*.58*k,s*.35*k,-s*.62*k,-s*.5*k,0,-s*.62*k);};
   g.fillStyle='rgba(96,108,100,.30)';g.save();g.translate(0,s*.10);p(1.05);g.fill();g.restore();
   const q=g.createLinearGradient(0,-s*.6,0,s*.7);q.addColorStop(0,`rgb(${v-26},${v-24},${v-26})`);q.addColorStop(.55,`rgb(${v},${v},${v-2})`);q.addColorStop(1,`rgb(${v+17},${v+17},${v+9})`);g.fillStyle=q;p(1);g.fill();
   g.strokeStyle='rgba(255,255,240,.20)';g.lineWidth=s*.05;g.beginPath();g.moveTo(0,-s*.4);g.lineTo(0,s*.5);g.stroke();g.restore();};
  const NY=9,NX=8,sx=n/NX,sy=n/NY;for(let j=NY+1;j>=-2;j--)for(let i=-1;i<=NX;i++){const J=((j%NY)+NY)%NY,I=((i%NX)+NX)%NX,h=k=>{const v=Math.sin(I*127.1+J*311.7+k*74.7)*43758.5;return v-Math.floor(v);};leaf((i+(J%2?.5:0)+.25+(h(1)-.5)*.34)*sx,(j+.5+(h(2)-.5)*.3)*sy,sx*(.78+h(4)*.2),(h(3)-.5)*.9,212+(h(5)*22|0));}
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=4;return t;})();
 /* 송이 배치: [x,y,z,r] (가운데 C 기준) */
 const SH={round:{C:[0,.56,0],bot:-.215,L:[[0,.02,0,.265],[0,.13,0,.205],...ring(6,.165,-.075,.175,.2),...ring(5,.15,.075,.15,.75)]},
  wide:{C:[0,.60,0],bot:-.165,L:[[0,0,0,.235],[.03,.115,-.02,.18],...ring(5,.225,-.055,.165,.5),...ring(4,.14,.06,.155,1.2)]},
  puff:{C:[0,.565,0],bot:-.2,L:[[0,.01,0,.25],[-.02,.15,.02,.18],...ring(5,.185,-.05,.185,0),...ring(4,.14,.085,.155,.8)]}};
 function ring(n,d,y,r,a0){const o=[];for(let k=0;k<n;k++){const a=a0+k/n*6.2832,w=Math.sin(k*2.7+n);o.push([Math.cos(a)*d*(1+w*.07),y+Math.sin(k*4.1+n)*.022,Math.sin(a)*d*(1+w*.07),r*(1+Math.cos(k*3.3+n)*.09)]);}return o;}
 const K=.016,surf=(S,d)=>{let m=-1,s=0,w1=0,w2=0;const T=[];for(const [x,y,z,r] of S.L){const b=d.x*x+d.y*y+d.z*z,q=r*r-(x*x+y*y+z*z)+b*b,t=q>0?b+Math.sqrt(q):0;T.push(t);if(t>m)m=t;}for(const t of T){const w=Math.exp((t-m)/K);s+=w;if(w>w1){w2=w1;w1=w;}else if(w>w2)w2=w;}return {r:m+K*Math.log(s)*.8,cr:w2/w1};};
 const pt=(S,d,o)=>{const q=surf(S,d);o.copy(d).multiplyScalar(q.r);const b=S.bot;if(o.y<b+.05){const u=b+.05-o.y;o.y=b+.05-.05*(1-Math.exp(-u/.05))+Math.max(0,.10-Math.hypot(o.x,o.z))*.25;}q.p=o;return q;};
 const UVK=1.75,mesh=(S,n,c0,c1)=>{const g0=new THREE.IcosahedronGeometry(1,n),P=g0.attributes.position,N=P.count,pos=new Float32Array(N*3),nor=new Float32Array(N*3),col=new Float32Array(N*3),uv=new Float32Array(N*2),A=new THREE.Color(c0),B=new THREE.Color(c1),t=new THREE.Color(),d=new V3(),p=new V3(),a=new V3(),b=new V3(),e1=new V3(),e2=new V3(),nn=new V3(),D=[],Cn=S.C,cache=new Map();
  let y0=1e9,y1=-1e9;for(let i=0;i<N;i++){d.fromBufferAttribute(P,i).normalize();pt(S,d,p);y0=Math.min(y0,p.y);y1=Math.max(y1,p.y);}
  for(let i=0;i<N;i++){d.fromBufferAttribute(P,i).normalize();const key=(d.x*2e3|0)+','+(d.y*2e3|0)+','+(d.z*2e3|0);let c=cache.get(key);if(!c){const q=pt(S,d,p),r=q.cr;e1.set(d.y,d.z,d.x).cross(d).normalize();e2.crossVectors(d,e1);const h=n>5?.035:.09;pt(S,a.copy(d).addScaledVector(e1,h).normalize(),a);const ax=a.clone().sub(p);pt(S,b.copy(d).addScaledVector(e2,h).normalize(),b);const bx=b.clone().sub(p);nn.crossVectors(ax,bx).normalize();if(nn.dot(d)<0)nn.negate();
    /* 음영은 수관 전체의 둥근 법선 쪽으로 당긴다: 송이 굴곡은 남기되 얼룩지지 않게 */const fl=nn.clone();nn.multiplyScalar(.62).addScaledVector(a.set(p.x*1.1,p.y*1.25+.03,p.z*1.1).normalize(),.38).normalize();
    const v=cl((p.y-y0)/(y1-y0)),k=cl(.06+.62*v+.34*Math.max(0,nn.y));t.copy(A).lerp(B,k);t.multiplyScalar((1-.26*r*r*(1-.45*v))*(.72+.28*cl(v*3.2)));c=[p.x+Cn[0],p.y+Cn[1],p.z+Cn[2],nn.x,nn.y,nn.z,t.r,t.g,t.b,fl.x,fl.y,fl.z];cache.set(key,c);}
   pos.set(c.slice(0,3),i*3);nor.set(c.slice(3,6),i*3);col.set(c.slice(6,9),i*3);D.push(c);}
  /* 무늬 자리: 면마다 가장 마주 보는 축으로 비춘다(옆면은 잎 끝이 아래로) */for(let i=0;i<N;i+=3){let x=0,y=0,z=0;for(let k=0;k<3;k++){x+=D[i+k][9];y+=D[i+k][10];z+=D[i+k][11];}const X=Math.abs(x),Y=Math.abs(y)*.82,Z=Math.abs(z);for(let k=0;k<3;k++){const q=D[i+k];uv.set(Y>X&&Y>Z?[q[0]*UVK+.3,q[2]*UVK]:X>Z?[q[2]*UVK*Math.sign(x)+.1,q[1]*UVK]:[q[0]*UVK*Math.sign(z)+.6,q[1]*UVK],(i+k)*2);}}
  const g=new THREE.BufferGeometry();for(const [k,v,s] of [['position',pos,3],['normal',nor,3],['uv',uv,2],['color',col,3]])g.setAttribute(k,new THREE.BufferAttribute(v,s));return g;};
 /* 튀어나온 잎(가까이만): 송이 겉에서 살짝 들린 통통한 잎. 색·법선은 그 자리 수관 것을 그대로 써서 얼룩지지 않는다 */
 const leaves=(S,cnt,seed,c0,c1)=>{const r=rng(seed),pos=[],nor=[],col=[],uv=[],A=new THREE.Color(c0),B=new THREE.Color(c1),t=new THREE.Color(),d=new V3(),p=new V3(),n=new V3(),dn=new V3(),sd=new V3(),y0=S.bot,y1=.3,OL=[[-.1,.0],[.12,.36],[.42,.46],[.74,.30],[1,0],[.74,-.30],[.42,-.46],[.12,-.36]];
  for(let k=0;k<cnt;k++){/* 아래 가장자리 한 바퀴 반 + 어깨 몇 장 */const low=k<cnt*.72,a=k*2.39996+r()*.3,y=low?-.28-r()*.30:.05+r()*.35,h=Math.sqrt(1-y*y);d.set(Math.cos(a)*h,y,Math.sin(a)*h);const q=pt(S,d,p);if(q.cr>.6)continue;n.set(p.x*1.1,p.y*1.1+.05,p.z*1.1).normalize();const ox=Math.cos(a),oz=Math.sin(a);dn.set(ox*.45,-1,oz*.45).addScaledVector(n,-(ox*.45*n.x-n.y+oz*.45*n.z)*.75).normalize();dn.applyAxisAngle(n,(r()-.5)*.6);sd.crossVectors(n,dn).normalize();
   const L=.088*(.85+r()*.3),W=L*.62,O=(l,w,up)=>[p.x+S.C[0]+dn.x*l+sd.x*w+n.x*up,p.y+S.C[1]+dn.y*l+sd.y*w+n.y*up,p.z+S.C[2]+dn.z*l+sd.z*w+n.z*up],P=OL.map(([l,w])=>O((l-.35)*L,w*W,.006+.010*Math.sin(Math.PI*Math.min(1,Math.max(0,l)))-.012*l*l)),m=O(.1*L,0,.026),v=cl((p.y-y0)/(y1-y0)),kk=cl(.08+.62*v+.34*Math.max(0,n.y));t.copy(A).lerp(B,kk).multiplyScalar(.80+.24*cl(v*3.2));
   const put=(q2,s)=>{pos.push(...q2);nor.push(n.x,n.y,n.z);col.push(t.r*s,t.g*s,t.b*s);uv.push(.02,.02);},sh=e=>.9+.16*Math.max(0,OL[e][0]);
   for(let e=0;e<8;e++){const f=(e+1)%8;put(m,1);put(P[e],sh(e));put(P[f],sh(f));}for(let e=1;e<7;e++){put(P[0],.72);put(P[e+1],.72);put(P[e],.72);}}
  const g=new THREE.BufferGeometry();for(const [k,v,s] of [['position',pos,3],['normal',nor,3],['uv',uv,2],['color',col,3]])g.setAttribute(k,new THREE.Float32BufferAttribute(v,s));return g;};
 const join=(a,b)=>{const g=new THREE.BufferGeometry();for(const k of ['position','normal','uv','color']){const x=a.attributes[k].array,y=b.attributes[k].array,f=new Float32Array(x.length+y.length);f.set(x);f.set(y,x.length);g.setAttribute(k,new THREE.BufferAttribute(f,a.attributes[k].itemSize));}return g;};
 const make=(name,c0,c1,seed)=>{const S=SH[name],g=join(mesh(S,8,c0,c1),leaves(S,40,seed,c0,c1));g.userData.far=mesh(S,5,c0,c1);const s=new THREE.IcosahedronGeometry(1,1),P=s.attributes.position,d=new V3(),p=new V3();for(let i=0;i<P.count;i++){pt(S,d.fromBufferAttribute(P,i).normalize(),p);P.setXYZ(i,p.x*.93+S.C[0],p.y*.93+S.C[1],p.z*.93+S.C[2]);}g.userData.sh=s;return g;};
 return {leafTex,make,SH};};
