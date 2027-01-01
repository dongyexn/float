/* 바닥마다 물건이 같은 깊이로 앉는지 재기(2027-01-01). 시험 서버에서 eval로 넣고 `await __lane()` → `__meas()`.
   바닥 여덟(풀·모래·보도·농로·흙길·밭·논·해변)에 소품·가로등·나무·2×2 집을 똑같이 놓고, 물건의 가장 낮은 점 - 그 칸 블록의 실제 윗면을 적는다. 줄마다 값이 모두 같아야 한다(풀밭 값 ±.02). */
window.__lane=async(mode)=>{const G=__dbg.GS(),N=G.N,E=G.K.EMPTY;ED.big.length=0;ED.fb.clear();
for(let z=0;z<N;z++)for(let x=0;x<N;x++){const i=z*N+x,b=x<10||z<10||x>=N-10||z>=N-10;if(b)continue;G.ocean[i]=0;G.LVL[i]=2;G.terr[i]=7;G.kind[i]=E;G.deco[i]=0;G.sl[i]=0;G.pv[i]=0;G.prop[i]=0;G.man[i]=0;G.lmkA[i]=-1;G.lvl[i]=2;G.rl&&(G.rl[i]=0);G.rail&&(G.rail[i]=0);}
G.stk&&G.stk.clear&&G.stk.clear();
const GR=window.__GR=[['grass',7,0],['sand',6,0],['walk',0,1],['nong',0,6],['dirt',0,10],['field',10,0],['paddy',12,0],['beach',13,0]];
const X0=12,Z0=12,W_=7;window.__ITEM=[];
GR.forEach(([n,t,p],g)=>{for(let z=Z0;z<Z0+20;z++)for(let x=X0+g*W_;x<X0+g*W_+W_-1;x++){const i=z*N+x;G.terr[i]=t;G.pv[i]=p;}
 const bx=X0+g*W_+1,P=(dx,dz,k,f)=>{const i=(Z0+dz)*N+bx+dx;f(i);__ITEM.push([n,k,bx+dx,Z0+dz,1,1]);};
 const pr=t=>(t&15)|((t>>4)<<7)|(1<<4);
 [[0,1,'bench',1],[2,1,'planter',2],[4,1,'bin',3],[0,3,'dog',4],[2,3,'rock',6],[4,3,'vending',7],[0,5,'swing',13],[2,5,'pavilion',16],[4,5,'parasol',12],[0,7,'busStop',31],[2,7,'floorLamp',43],[4,7,'bushC',51],[0,9,'gardenF',60],[2,9,'fence',21],[4,9,'camp',19]].forEach(([a,b,k,t])=>P(a,b,k,i=>G.prop[i]=pr(t)));
 P(0,11,'lamp',i=>G.deco[i]=200);P(2,11,'flower',i=>G.deco[i]=201);P(4,11,'tree',i=>{G.deco[i]=1;G.man[i]=2;});
 if(mode!==2){const a=(Z0+13)*N+bx;for(const j of [a,a+1,a+N,a+N+1])G.kind[j]=G.K.RES;ED.fb.set(a,['res',3,'z+',2]);__ITEM.push([n,'house',bx,Z0+13,2,2]);
 const q=(Z0+13)*N+bx+3;for(const j of [q,q+1,q+N,q+N+1])G.kind[j]=G.K.COM;ED.fb.set(q,['com',2,'z+',2]);__ITEM.push([n,'shop',bx+3,Z0+13,2,2]);}
});
const r=__dbg.rebuild();if(r&&r.then)await r;return N;};
window.__meas=()=>{const S=__dbg.R3()[0],sc=__dbg.W().sc,N=__dbg.GS().N,T={};const M4=new S.Matrix4(),v=new S.Vector3(),bb=new S.Box3();
 const TOP=new Map();for(const c of __CUBEC){const a=c.m.instanceMatrix.array,L=c.m.userData.tl||[];if(!c.hi.boundingBox)c.hi.computeBoundingBox();const tp=c.hi.boundingBox.max.y;L.forEach(([x,z,k],q)=>{if(k===0)TOP.set(z*N+x,a[q*16+13]+tp*a[q*16+5]);});}
 const R=__ITEM.map(e=>({e,lo:1e9,g:TOP.get(e[3]*N+e[2])}));const cub=new Set(__CUBEC.flatMap(c=>[c.m,c.lo,c.sh]).filter(Boolean));
 sc.updateMatrixWorld(true);sc.traverseVisible(o=>{if(!o.isMesh||cub.has(o)||!o.castShadow||o.isSkinnedMesh)return;const g=o.geometry,P=g.attributes.position;if(!P)return;const I=g.index,dr=g.drawRange,n=I?I.count:P.count,e=Math.min(n,dr.start+(dr.count===Infinity?n:dr.count));const run=(m)=>{if(!g.boundingBox)g.computeBoundingBox();bb.copy(g.boundingBox).applyMatrix4(m);for(const r of R){const [,,x,z,w,d]=r.e;if(bb.max.x<x||bb.min.x>x+w||bb.max.z<z||bb.min.z>z+d)continue;for(let i=dr.start;i<e;i++){v.fromBufferAttribute(P,I?I.getX(i):i).applyMatrix4(m);if(v.x>x&&v.x<x+w&&v.z>z&&v.z<z+d&&v.y<r.lo&&v.y>r.g-.5)r.lo=v.y;}}};
  if(o.isInstancedMesh){for(let i=0;i<o.count;i++){o.getMatrixAt(i,M4);if(!M4.elements[0]&&!M4.elements[2])continue;M4.premultiply(o.matrixWorld);run(M4);}}else run(o.matrixWorld);});
 const out={};for(const r of R){(out[r.e[1]]||(out[r.e[1]]={}))[r.e[0]]=r.lo>1e8?'x':+(r.lo-r.g).toFixed(3);}return Object.entries(out).map(([k,o])=>k.padEnd(10)+JSON.stringify(o)).join('\n');};1
