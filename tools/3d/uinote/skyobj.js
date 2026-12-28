/* 해·달 모양 한 벌(2026-12-29 사용자 확정: 해 = 빛살, 달 = 자국 있는 보름달과 통통한 초승달).
   하늘(98-islands __SKYI)·구름이 뒤(cloud3d.js)·타이틀이 같은 모델을 쓴다. 앞(+z)을 보고 서며 해 몸 반지름 .60, 달 .74.
   음영은 게임 구름처럼 빛 받는 정도로 세 색을 잇는다(조명·톤 매핑과 무관) */
window.__SKO=THREE=>{
const C=c=>({value:new THREE.Color(c)}),SUN=['#ff9f3a','#ffc848','#ffe88c'],MOON=['#aeb4e4','#ece6d6','#fffbea'];
const mat=(c,z=.64)=>new THREE.ShaderMaterial({toneMapped:false,fog:false,uniforms:{a0:C(c[0]),a1:C(c[1]),a2:C(c[2]),L:{value:new THREE.Vector3(-.45,.62,z).normalize()}},
 vertexShader:'attribute float ao;varying float q;varying vec3 n;void main(){q=ao;n=normalMatrix*normal;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:'uniform vec3 a0,a1,a2,L;varying float q;varying vec3 n;void main(){vec3 N=normalize(n);float l=.5+.5*dot(N,L);l=l*.92+.10*N.z-.42*(1.-q);vec3 o=mix(a0,a1,smoothstep(.10,.58,l));gl_FragColor=vec4(mix(o,a2,smoothstep(.55,.98,l)),1.);\n#include <colorspace_fragment>\n}'});
const ss=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x);};
/* 자국: [x, y, z, 반지름] 둘레의 꼭짓점을 안으로 누르고 테를 살짝 올린다 */
const dent=(g,D)=>{const P=g.attributes.position,N=g.attributes.normal,A=new Float32Array(P.count).fill(1);for(let i=0;i<P.count;i++){const x=P.getX(i),y=P.getY(i),z=P.getZ(i);let d=0;for(const [a,b,c,r] of D){const t=Math.hypot(x-a,y-b,z-c)/r;if(t<1.5){d-=r*.34*(1-ss(t/1.02));d+=r*.05*Math.exp(-(((t-1.12)/.2)**2));A[i]=Math.min(A[i],.80+.20*ss(t/1.05));}}if(d)P.setXYZ(i,x+N.getX(i)*d,y+N.getY(i)*d,z+N.getZ(i)*d);}g.setAttribute('ao',new THREE.BufferAttribute(A,1));if(D.length)g.computeVertexNormals();return g;};
const mesh=(g,m)=>{if(!g.attributes.ao)dent(g,[]);return new THREE.Mesh(g,m);};
/* q = 고운 정도(하늘 그림 1, 구름이 뒤 .5) */
const body=()=>mesh(new THREE.SphereGeometry(.60,64,48),mat(SUN));
const rays=()=>{const G=new THREE.Group(),m=mat(SUN,1.6);for(let i=0;i<10;i++){const a=Math.PI/2+i/10*Math.PI*2,L=i%2?.14:.21,p=[];for(let k=0;k<=8;k++){const t=-Math.PI/2+k/8*Math.PI/2;p.push(new THREE.Vector2(Math.max(1e-4,.085*Math.cos(t)),.085*Math.sin(t)));}for(let k=0;k<=8;k++){const t=k/8*Math.PI/2;p.push(new THREE.Vector2(Math.max(1e-4,.05*Math.cos(t)),L+.05*Math.sin(t)));}
 const e=mesh(new THREE.LatheGeometry(p,20),m);e.position.set(Math.cos(a)*.76,Math.sin(a)*.76,0);e.rotation.z=a-Math.PI/2;G.add(e);}return G;};
const full=(q=1)=>{const R=.74,D=[[-.24,.24,.20],[.24,.06,.13],[-.04,-.30,.16],[.34,.40,.085],[-.46,-.12,.09],[.36,-.28,.08]].map(([x,y,r])=>[x,y,Math.sqrt(R*R-x*x-y*y),r]);return mesh(dent(new THREE.SphereGeometry(R,240*q|0,180*q|0),D),mat(MOON));};
/* 초승달(2026-12-29 사용자 고름): 끝이 뾰족한 달 = 둥근 덩이에서 둥근 덩이를 부드럽게 파낸 것. cl이면 아래에 작은 구름이 걸린다(구름이 뒤에서는 뺀다) */
const mn=(d,e,k)=>{const h=Math.max(0,Math.min(1,.5+.5*(d-e)/k));return d+(e-d)*h-k*h*(1-h);},CX=.34,CY=.20,CR=.60;
const fM=(x,y,z)=>-mn(-(Math.hypot(x,y,z*1.25)-.74),Math.hypot(x-CX,y-CY,z*.72)-CR,.09);
const PF=[[-.62,.16,.23,0],[-.26,.34,.33,0],[.18,.27,.29,.02],[.55,.13,.21,0],[-.42,.12,.2,.14],[0,.14,.24,.18],[.36,.10,.19,.14]],PS=.8,PX=.06,PY=-.80,PZ=.42;
const fC=(x,y,z)=>{x=(x-PX)/PS;y=(y-PY)/PS;z=(z-PZ)/PS;let d=9;for(const [a,b,r,c] of PF)d=mn(d,Math.hypot(x-a,y-b,z-c)-r,.07);const e=.02-y,h=Math.max(0,Math.min(1,.5+.5*(e-d)/.14));return (d+(e-d)*h+.14*h*(1-h))*PS;};
const geo=(P,I,f,all)=>{const g=new THREE.BufferGeometry(),n=P.length/3,N=new Float32Array(n*3),A=new Float32Array(n),e=.006;for(let i=0;i<n;i++){const x=P[i*3],y=P[i*3+1],z=P[i*3+2];let a=f(x+e,y,z)-f(x-e,y,z),b=f(x,y+e,z)-f(x,y-e,z),c=f(x,y,z+e)-f(x,y,z-e);const l=Math.hypot(a,b,c)||1;a/=l;b/=l;c/=l;N.set([a,b,c],i*3);let o=0;for(const q of [.06,.16,.30])o+=Math.max(0,Math.min(1,all(x+a*q,y+b*q,z+c*q)/q));A[i]=ss((o/3-.25)/.70);}
 g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('normal',new THREE.BufferAttribute(N,3));g.setAttribute('ao',new THREE.BufferAttribute(A,1));g.setIndex(I);return g;};
/* 격자에서 겉면을 뽑고(구름 puffGeo와 같은 방식) 꼭짓점을 겉면에 붙인다 */
const net=(f,B,S)=>{const n=[0,1,2].map(k=>Math.ceil((B[k+3]-B[k])/S)+1),[X,Y,Z]=n,ix=(x,y,z)=>(z*Y+y)*X+x,F=new Float32Array(X*Y*Z),V=new Int32Array(X*Y*Z).fill(-1),P=[],I=[];for(let z=0;z<Z;z++)for(let y=0;y<Y;y++)for(let x=0;x<X;x++)F[ix(x,y,z)]=f(B[0]+x*S,B[1]+y*S,B[2]+z*S);
 for(let z=0;z<Z-1;z++)for(let y=0;y<Y-1;y++)for(let x=0;x<X-1;x++){let c=0,p=0,q=0,w=0;const E=(a,b,d,e,g,h)=>{const u=F[ix(x+a,y+b,z+d)],v=F[ix(x+e,y+g,z+h)];if(u<0!==v<0){const t=u/(u-v);p+=a+(e-a)*t;q+=b+(g-b)*t;w+=d+(h-d)*t;c++;}};for(const i of [0,1])for(const j of [0,1]){E(0,i,j,1,i,j);E(i,0,j,i,1,j);E(i,j,0,i,j,1);}if(!c)continue;
  let a=B[0]+(x+p/c)*S,b=B[1]+(y+q/c)*S,d=B[2]+(z+w/c)*S;for(let k=0;k<4;k++){const e=.004,v=f(a,b,d),gx=(f(a+e,b,d)-f(a-e,b,d))/(2*e),gy=(f(a,b+e,d)-f(a,b-e,d))/(2*e),gz=(f(a,b,d+e)-f(a,b,d-e))/(2*e),l=Math.max(.2,gx*gx+gy*gy+gz*gz),m=Math.max(-S*.5,Math.min(S*.5,v/l))*.8;a-=gx*m;b-=gy*m;d-=gz*m;}V[ix(x,y,z)]=P.length/3;P.push(a,b,d);}
 for(let z=1;z<Z-1;z++)for(let y=1;y<Y-1;y++)for(let x=1;x<X-1;x++){const a=F[ix(x,y,z)]<0,Q=(p,q,r,s,o)=>o?I.push(p,q,r,p,r,s):I.push(p,r,q,p,s,r);if(a!==F[ix(x+1,y,z)]<0)Q(V[ix(x,y-1,z-1)],V[ix(x,y,z-1)],V[ix(x,y,z)],V[ix(x,y-1,z)],a);if(a!==F[ix(x,y+1,z)]<0)Q(V[ix(x-1,y,z-1)],V[ix(x-1,y,z)],V[ix(x,y,z)],V[ix(x,y,z-1)],a);if(a!==F[ix(x,y,z+1)]<0)Q(V[ix(x-1,y-1,z)],V[ix(x,y-1,z)],V[ix(x,y,z)],V[ix(x-1,y,z)],a);}return [P,I];};
const cres=(q=1,cl=true)=>{const G=new THREE.Group(),all=cl?(x,y,z)=>Math.min(fM(x,y,z),fC(x,y,z)):fM,S=.024/q,add=(f,B,c)=>{const [P,I]=net(f,B,S);G.add(new THREE.Mesh(geo(P,I,f,all),mat(c)));};add(fM,[-.82,-.82,-.68,.82,.82,.68],MOON);if(cl)add(fC,[-.72,-.92,.04,.80,-.22,.92],['#5e72b8','#8d9ccf','#b9c3ea']);return G;};
/* 그림으로 굽기: 한 변 S 픽셀에 ±1.1칸 */
const bake=(r,o)=>{const s=new THREE.Scene(),c=new THREE.OrthographicCamera(-1.1,1.1,1.1,-1.1,.1,20);c.position.z=8;s.add(o);r.setClearColor(0,0);r.render(s,c);return r.domElement.toDataURL();};
return {body,rays,full,cres,bake};};
