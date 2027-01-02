/* ---- 수녀 베일(2027-01-02): 얼굴 둘레의 흰 두건은 해녀 고무 모자와 같은 모양(RHOODN)이고, 그 위에 덮는 천 한 장을 여기서 짓는다.
   천은 머리 위에 얹혀 가장 넓은 자리부터 아래로 늘어진다: 높이마다 머리 겉면의 반지름을 재고, 위에서 아래로 내려오며 천천히만 좁아지게 한다.
   머리에 붙어 함께 돈다. 밑단은 어깨 밑. 자리는 머리 메시(head01) 좌표 ---- */
const VEIL={g:null,geo(){if(this.g)return this.g;const C=RHOODN.C,rad=(x,y,z)=>RHOODN.rad(x,y,z)+.0150/* 두건 위로 띄우는 높이 */,cl=(v,a,b)=>v<a?a:v>b?b:v,sm=(a,b,x)=>{const t=cl((x-a)/(b-a),0,1);return t*t*(3-2*t);};
 const NB=97,NR=62,Y1=.500,ZC=C[2]-.02,Y0=(()=>{let y=C[1]+.2;while(y<2&&rad(0,y-C[1],ZC-C[2])>Math.hypot(y-C[1],ZC-C[2]))y+=.002;return y-.0015;})();
 /* 앞 가장자리: 이마 위 가운데(YF)에서 갈라져 관자놀이를 지나 뺨 뒤로 내려간다 */const YF=1.262,edge=y=>y>=YF?0:1.62*Math.sqrt(cl((YF-y)/(YF-.86),0,1))+.10*sm(.86,.55,y);
 const surf=(a,y)=>{/* 축에서 a 쪽으로 쏜 두건 겉면 */let lo=0,hi=.8;const s=Math.sin(a),c=Math.cos(a),f=r=>{const X=s*r-C[0],Y=y-C[1],Z=ZC+c*r-C[2];return Math.hypot(X,Y,Z)-rad(X,Y,Z);};if(f(0)>0)return 0;for(let i=0;i<24;i++){const m=(lo+hi)/2;f(m)>0?hi=m:lo=m;}return lo;};
 const ys=[],N0=18,N1=26;for(let j=0;j<NR;j++){if(j<=N0)ys.push(Y0-(Y0-YF)*Math.pow(j/N0,1.8));else if(j<=N0+N1)ys.push(YF-(YF-.86)*Math.pow((j-N0)/N1,2));else ys.push(.86-(.86-Y1)*(j-N0-N1)/(NR-1-N0-N1));}/* 앞이 갈라지는 높이부터는 가장자리 각이 고르게 벌어지도록 줄을 둔다 */
 /* 반지름 표: 방향 72칸 */const NA=96,R=[];for(let j=0;j<NR;j++){const q=[];for(let i=0;i<NA;i++){const a=i/NA*Math.PI*2,bk=sm(.2,-.9,Math.cos(a)),r=surf(a,ys[j]),p=j?R[j-1][i]-(ys[j-1]-ys[j])*(.10+.20*bk+.10*sm(.9,.55,ys[j])):0;q.push(Math.max(r,j?p:0,j?0:.0));}R.push(q);}
 for(let n=0;n<6;n++)for(let j=1;j<NR;j++){const o=R[j].slice();for(let i=0;i<NA;i++)R[j][i]=(o[(i+NA-1)%NA]+2*o[i]+o[(i+1)%NA])/4;}
 for(let n=0;n<3;n++)for(let j=2;j+1<NR;j++)if(ys[j]<1.0)for(let i=0;i<NA;i++)R[j][i]=Math.max(R[j][i],(R[j-1][i]+2*R[j][i]+R[j+1][i])/4);
 const at=(j,a)=>{const t=((a/(Math.PI*2))%1+1)%1*NA,i=Math.floor(t)%NA,u=t-Math.floor(t);return R[j][i]*(1-u)+R[j][(i+1)%NA]*u;};
 const pos=[],col=[],idx=[],W=NB,pt=(j,i,o)=>{const y=ys[j],e=edge(y),u=i/(W-1)*2-1,a=Math.PI+u*(Math.PI-e),d=sm(.98,.52,y)/* 아래로 갈수록 주름 */,w=Math.cos(a*9)*.0095*d*sm(0,.12,1-Math.abs(u)),r=Math.max(.0005,at(j,a)+w+o);/* 앞 가장자리는 살짝 들려 두께가 보인다 */const f=sm(.93,1,Math.abs(u))*(y<YF?1:0);return[Math.sin(a)*(r+.004*f),y+(j===NR-1?0:0)-(j>NR-3?.004*Math.cos(a*9)*d:0),ZC+Math.cos(a)*(r+.004*f)];};
 const sh=(o,c)=>{const b=pos.length/3;for(let j=0;j<NR;j++)for(let i=0;i<W;i++){const p=pt(j,i,o);pos.push(...p);const u=Math.abs(i/(W-1)*2-1),k=c*(1-.10*sm(.98,.52,ys[j])*(.5-.5*Math.cos((Math.PI+(i/(W-1)*2-1)*(Math.PI-edge(ys[j])))*9)));col.push(k,k,k);}return b;};
 const A=sh(0,1),B=sh(-.0085,.72),F=(b,r)=>{for(let j=0;j+1<NR;j++)for(let i=0;i+1<W;i++){const a=b+j*W+i,q=[a,a+1,a+W+1,a+W];r?idx.push(q[0],q[2],q[1],q[0],q[3],q[2]):idx.push(q[0],q[1],q[2],q[0],q[2],q[3]);}};F(A,0);F(B,1);
 /* 가장자리 두께: 앞 두 줄과 밑단 */const st=(a,b,c,d)=>idx.push(a,b,c,a,c,d);for(let i=0;i+1<W;i++){const j=(NR-1)*W;st(A+j+i,A+j+i+1,B+j+i+1,B+j+i);}for(let j=0;j+1<NR;j++){if(edge(ys[j+1])<=0)continue;st(A+j*W,A+(j+1)*W,B+(j+1)*W,B+j*W);const e=W-1;st(A+j*W+e,B+j*W+e,B+(j+1)*W+e,A+(j+1)*W+e);}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('color',new THREE.Float32BufferAttribute(col,3));g.setIndex(idx);g.computeVertexNormals();
 /* 이마 위 가운데의 맞닿은 줄은 법선을 고르게 */{const n=g.attributes.normal.array;let s=0;for(let k=Math.floor(W/2)+W*20,i=0;i<1;i++)s=(pos[k*3]-0)*n[k*3]+(pos[k*3+2]-ZC)*n[k*3+2];if(s<0){for(let t=0;t<idx.length;t+=3){const q=idx[t+1];idx[t+1]=idx[t+2];idx[t+2]=q;}g.setIndex(idx);g.computeVertexNormals();}
  const m=g.attributes.normal.array;for(const b of[A,B])for(let j=0;j<NR;j++)if(edge(ys[j])<=0){const p=(b+j*W)*3,q=(b+j*W+W-1)*3,v=[0,1,2].map(k=>m[p+k]+m[q+k]),l=Math.hypot(...v)||1;for(let k=0;k<3;k++)m[p+k]=m[q+k]=v[k]/l;}}
 return this.g=g;},
 /* 두건이 머리카락을 모두 감싼다 */HN:new WeakMap(),hair(g){if(!g)return g;let r=this.HN.get(g);if(!r){r=new THREE.BufferGeometry();for(const k in g.attributes)r.setAttribute(k,g.attributes[k]);r.setIndex([]);r.userData={nw:g.userData.nw,hat:1};this.HN.set(g,r);}return r;}};
