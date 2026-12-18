/* ---- 주민 몸·옷: 캐릭터 수정 에디터(tools/3d/cloth-editor)와 같은 모델(char/pack.json, char/export.py로 뽑는다).
   몸 = 뼈대가 있는 한 덩어리(머리 포함), 옷 = 조합마다 미리 만든 껍데기(상의 4 × 하의 7). 옷 껍데기는 몸 면에 묶였던 자리의 뼈 가중치를 그대로 받아 같이 움직인다.
   살 입히기는 에디터처럼 이중 사원수(DQS): 크게 돌린 관절(어깨·허벅지)에서 살이 빠지지 않게 GPU에서 뼈 변환을 회전째로 섞는다.
   옷 무늬·소재는 에디터 셰이더 조각(pack sh0·sh1)과 색 규칙(CC)을 그대로 써서 에디터와 같게 그린다 ---- */
const CHR=(()=>{const el=document.getElementById('chr');if(!el)return null;const PK=JSON.parse(el.textContent);
 const u8=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)),U16=s=>new Uint16Array(u8(s).buffer);
 /* 팩은 줄여 담았다: 좌표 Int16(÷16384) · 법선 Int8(÷127) · 가중치 Uint8(÷255) · 거리 Uint16(×2/65535) · 덮인 면은 비트 */
 const P16=s=>Float32Array.from(new Int16Array(u8(s).buffer),v=>v/16384),N8=s=>Float32Array.from(new Int8Array(u8(s).buffer),v=>v/127),W8=s=>{const a=Float32Array.from(u8(s),v=>v/255);for(let i=0;i<a.length;i+=4){const t=a[i]+a[i+1]+a[i+2]+a[i+3]||1;for(let k=0;k<4;k++)a[i+k]/=t;}return a;},D16=(s,mx)=>Float32Array.from(U16(s),v=>v/65535*mx);
 /* DQS: 뼈 행렬(몸 좌표 안의 강체 변환) → 이중 사원수로 바꿔 가중합 → 정규화해서 점·법선을 돌린다 */
 const DQP=`
vec4 dqQ(mat4 m){float t=m[0][0]+m[1][1]+m[2][2];vec4 q;if(t>0.){float s=sqrt(t+1.)*2.;q=vec4((m[1][2]-m[2][1])/s,(m[2][0]-m[0][2])/s,(m[0][1]-m[1][0])/s,.25*s);}
 else if(m[0][0]>m[1][1]&&m[0][0]>m[2][2]){float s=sqrt(1.+m[0][0]-m[1][1]-m[2][2])*2.;q=vec4(.25*s,(m[1][0]+m[0][1])/s,(m[2][0]+m[0][2])/s,(m[1][2]-m[2][1])/s);}
 else if(m[1][1]>m[2][2]){float s=sqrt(1.+m[1][1]-m[0][0]-m[2][2])*2.;q=vec4((m[1][0]+m[0][1])/s,.25*s,(m[2][1]+m[1][2])/s,(m[2][0]-m[0][2])/s);}
 else{float s=sqrt(1.+m[2][2]-m[0][0]-m[1][1])*2.;q=vec4((m[2][0]+m[0][2])/s,(m[2][1]+m[1][2])/s,.25*s,(m[0][1]-m[1][0])/s);}return q;}
vec4 dqD(vec4 r,vec3 t){return vec4(.5*(t*r.w+cross(t,r.xyz)),-.5*dot(t,r.xyz));}
vec3 dqRot(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}
`;
 const DQB=`#include <skinbase_vertex>
#ifdef USE_SKINNING
 vec4 dqR,dqDu;vec3 dqTr;{mat4 m0=bindMatrixInverse*boneMatX*bindMatrix,m1=bindMatrixInverse*boneMatY*bindMatrix,m2=bindMatrixInverse*boneMatZ*bindMatrix,m3=bindMatrixInverse*boneMatW*bindMatrix;
 vec4 r0=dqQ(m0),r1=dqQ(m1),r2=dqQ(m2),r3=dqQ(m3);if(dot(r0,r1)<0.)r1=-r1;if(dot(r0,r2)<0.)r2=-r2;if(dot(r0,r3)<0.)r3=-r3;
 dqR=skinWeight.x*r0+skinWeight.y*r1+skinWeight.z*r2+skinWeight.w*r3;dqDu=skinWeight.x*dqD(r0,m0[3].xyz)+skinWeight.y*dqD(r1,m1[3].xyz)+skinWeight.z*dqD(r2,m2[3].xyz)+skinWeight.w*dqD(r3,m3[3].xyz);
 float l=length(dqR);dqR/=l;dqDu/=l;dqTr=2.*(dqR.w*dqDu.xyz-dqDu.w*dqR.xyz+cross(dqR.xyz,dqDu.xyz));}
#endif`;
 const RIM=(typeof window!=='undefined'&&(window.__RIM||(window.__RIM={uRim:{value:1}})))||{uRim:{value:1}};/* 은은한 테두리(2026-12-12): 몸 가장자리(시선과 거의 직각인 면)를 살짝 어둡게 — 배경에서 실루엣이 또렷해진다 */
const rimFx=sh=>{if(!/#include <opaque_fragment>/.test(sh.fragmentShader))return;Object.assign(sh.uniforms,RIM);sh.fragmentShader=sh.fragmentShader.replace('#include <common>','#include <common>\nuniform float uRim;').replace('#include <opaque_fragment>','#ifndef FLAT_SHADED\n{vec3 rv=isOrthographic?vec3(0.,0.,1.):normalize(vViewPosition);float rf=1.-abs(dot(normalize(vNormal),rv));outgoingLight*=1.-uRim*.42*smoothstep(.62,.97,rf);}\n#endif\n#include <opaque_fragment>');};
const dqs=sh=>{rimFx(sh);sh.vertexShader=sh.vertexShader.replace('#include <skinning_pars_vertex>','#include <skinning_pars_vertex>\n'+DQP).replace('#include <skinbase_vertex>',DQB)
  .replace('#include <skinnormal_vertex>','#ifdef USE_SKINNING\n objectNormal=dqRot(dqR,objectNormal);\n#ifdef USE_TANGENT\n objectTangent=dqRot(dqR,objectTangent);\n#endif\n#endif')
  .replace('#include <skinning_vertex>','#ifdef USE_SKINNING\n transformed=dqRot(dqR,transformed)+dqTr;\n#endif');};
 /* 뼈: 에디터 뼈(회전 없는 축점 o, 부모 p) 그대로. 이름은 게임 쪽(thighL 등) */
 const BN=PK.bones.map(b=>b.n.replace('.','')),IV=PK.bones.map(b=>new THREE.Matrix4().makeTranslation(-b.o[0],-b.o[1],-b.o[2]));
 const mkBones=()=>{const L=PK.bones.map((b,i)=>{const o=new THREE.Bone();o.name=BN[i];const pp=b.p>=0?PK.bones[b.p].o:[0,0,0];o.position.set(b.o[0]-pp[0],b.o[1]-pp[1],b.o[2]-pp[2]);return o;});PK.bones.forEach((b,i)=>{if(b.p>=0)L[b.p].add(L[i]);});return L;};
 /* 몸 */
 /* v322 정강이 앞면을 곧게 뒤로 당김(옆에서 본 다리 앞선이 일자) — 발은 그대로라 신발 윗면(발등)이 생긴다. 몸과 옷 껍데기에 같은 규칙 */
 const LZC=.093,LK=.6,LXC=.0945,LXH=.0775,LZB=.016,LZF=.14,legTrim=a=>{for(let i=0;i<a.length;i+=3){const y=a[i+1],x=Math.abs(a[i]),z=a[i+2];
  if(y<.092&&x<.2){/* v323 발: 발목 쪽 옆·뒤는 다리 굵기로 좁혀 양말이 다리에 붙고, 발등은 발목 앞(.14, .086)에서 앞코 위(.208, .05)까지 곧은 비탈 */
   const t=Math.min(1,Math.max(0,(y-.05)/.035)),u=t*t*(3-2*t),dx=x-LXC,ZC=(LZB+LZF)/2,dz=z-ZC;
   if(u>0){if(dz<0){/* 뒤쪽 절반: 다리 둘레(타원) 안으로 둥글게 — 네모로 자르면 뒤 모서리가 각짐 */const r=Math.hypot(dx/LXH,dz/((LZF-LZB)/2));if(r>1){const f=1+(1/r-1)*u;a[i]=Math.sign(a[i])*(LXC+dx*f);a[i+2]=ZC+dz*f;}}
    else if(Math.abs(dx)>LXH){a[i]=Math.sign(a[i])*(LXC+Math.sign(dx)*(LXH+(Math.abs(dx)-LXH)*(1-u)));}}
   if(z>LZF-.01&&y<.086){const yl=.08-(z-LZF)*(.028/.068);if(y>yl)a[i+1]=yl;}/* 다리 맨 아래 고리(.09)는 건드리지 않음 *//* 신발 비탈보다 6mm 아래(신발 메시 밑에 묻힘) */
   if(y>=.084&&a[i+2]>LZC)a[i+2]=LZC+(a[i+2]-LZC)*LK;/* 다리 맨 아래 고리도 정강이처럼 앞면을 당김 */
   continue;}
  if(y>.26||x>.2||z<=LZC)continue;const t=y<.17?1:Math.max(0,(.26-y)/.09),u=t*t*(3-2*t);a[i+2]=LZC+(z-LZC)*(1-(1-LK)*u);}return a;};
 const SHOE_HI=false;/* v332 하이탑 위로 오는 옷(긴바지 밑단): 발목 통(타원) 바깥으로 밀어 신발을 덮게 */
 const overShoe=a=>{if(!SHOE_HI)return a;for(let i=0;i<a.length;i+=3){const y=a[i+1];if(y>.19)continue;const sx=Math.sign(a[i])||1,dx=Math.abs(a[i])-.0945,dz=a[i+2]-.078,ra=.0815+.007,rz=dz>0?.066+.007+.012:.066+.007,r=Math.hypot(dx/ra,dz/rz),t=y<.165?1:(.19-y)/.025;if(r<1&&r>1e-6){const f=1+(1/r-1)*t;a[i]=sx*(.0945+dx*f);a[i+2]=.078+dz*f;}}return a;};
 const BD=PK.body,BI=U16(BD.i),bodyG=new THREE.BufferGeometry();bodyG.setAttribute('position',new THREE.BufferAttribute(legTrim(P16(BD.p)),3));bodyG.setAttribute('normal',new THREE.BufferAttribute(N8(BD.n),3));
 bodyG.setAttribute('skinIndex',new THREE.Uint16BufferAttribute(Uint16Array.from(u8(BD.j)),4));bodyG.setAttribute('skinWeight',new THREE.BufferAttribute(W8(BD.w),4));bodyG.setIndex(new THREE.BufferAttribute(BI,1));
 const BIX={};/* 조합마다: 옷에 덮인 몸 면을 뺀 색인 */const bodyIdx=key=>{if(BIX[key])return BIX[key];const sk=/\|s$/.test(key),k0=key.replace(/\|[so]$/,''),o=PK.outfits[k0],h=o&&o.hide?u8(o.hide):null;if(!h&&!sk)return BIX[key]=bodyG.index;const P=bodyG.attributes.position.array,low=v=>P[v*3+1]<.096,L=[];for(let t=0;t<BD.nf;t++){if(h&&(h[t>>3]>>(t&7)&1))continue;const a=BI[t*3],b=BI[t*3+1],c=BI[t*3+2];if(sk&&((low(a)&&low(b)&&low(c))||P[a*3+1]<.088||P[b*3+1]<.088||P[c*3+1]<.088))continue;/* 신발 입구 밑으로 내려가는 면(발목 앞 쐐기 포함) *//* 신발 메시 밑에 든 발 면 */L.push(a,b,c);}return BIX[key]=new THREE.BufferAttribute(new Uint16Array(L),1);};
 const BGC={},LGC={};/* v373 슬리퍼·샌들: 옷도 발과 같은 높이만큼 아래쪽을 올린다(긴바지 밑단이 올린 발목에 파고들지 않게) */const hemOut=(P,lift)=>{/* v375 맨발·열린 신발: 옷 점이 발 모양 함수 안쪽 6mm 이내면 — 앞(발등 위)은 밑단을 위로 들어 올리고, 옆·뒤는 수평으로 바깥으로. 같은 각도(·높이) 칸은 같은 양만큼 움직여 겉감·안감 순서를 지킨다(경사 방향으로 밀면 밑단 앞이 아래·앞으로 튀어나왔다) */bpl();if(!FOOTF)return;const F=(x,y,z)=>FOOTF.F(Math.abs(x)-FOOTF.FX,y-lift,z),m=.006,FX=.0945,AXZ=.085,NA=48,NY=40,DY=.004,D=new Float32Array(NA*NY),LA=new Float32Array(NA),BY=new Float32Array(NA).fill(9),ai=a=>((Math.round((a+Math.PI)/(2*Math.PI)*NA)%NA)+NA)%NA,bin=(a,y)=>Math.min(NY-1,Math.max(0,Math.floor(y/DY)))*NA+ai(a),V=[];
   for(let i=0;i<P.length;i+=3){const x=P[i],y=P[i+1],z=P[i+2];if(y-lift>.125)continue;const dx=Math.abs(x)-FX,dz=z-AXZ,a=Math.atan2(dx,dz),r=Math.hypot(dx,dz);V.push([i,a,r]);if(F(x,y,z)>=m)continue;
    if(Math.abs(a)<1.1){let lo=y,hi=y+.05;for(let it=0;it<24;it++){const md=(lo+hi)/2;F(x,md,z)<m?lo=md:hi=md;}const k=ai(a);LA[k]=Math.max(LA[k],Math.min(.04,hi-y));BY[k]=Math.min(BY[k],y);}
    else{const ux=dx/Math.max(r,1e-5),uz=dz/Math.max(r,1e-5),sx=Math.sign(x)||1;let lo=r,hi=r+.03;for(let it=0;it<24;it++){const md=(lo+hi)/2;F(sx*(FX+ux*md),y,AXZ+uz*md)<m?lo=md:hi=md;}const b=bin(a,y);D[b]=Math.max(D[b],hi-r);}}
   for(let it=0;it<2;it++){const E=D.slice();for(let iy=0;iy<NY;iy++)for(let ia=0;ia<NA;ia++){let mm=E[iy*NA+ia];for(const[u,v]of[[1,0],[-1,0],[0,1],[0,-1]]){const jy=iy+v;if(jy<0||jy>=NY)continue;mm=Math.max(mm,E[jy*NA+(ia+u+NA)%NA]*.6);}D[iy*NA+ia]=mm;}const L2=LA.slice(),B2=BY.slice();for(let k=0;k<NA;k++){LA[k]=Math.max(L2[k],(L2[(k+1)%NA]+L2[(k+NA-1)%NA])*.45);BY[k]=Math.min(B2[k],B2[(k+1)%NA],B2[(k+NA-1)%NA]);}}
   for(const[i,a,r]of V){const y=P[i+1],d=D[bin(a,y)],k=ai(a);if(d){const sx=Math.sign(P[i])||1,dx=Math.abs(P[i])-FX,dz=P[i+2]-AXZ,f=(r+d)/Math.max(r,1e-4);P[i]=sx*(FX+dx*f);P[i+2]=AXZ+dz*f;}if(LA[k]){const b0=BY[k]<9?BY[k]:y,w=Math.max(0,1-(y-b0)/.045);P[i+1]+=LA[k]*w;}}};
  const strapOut=(P,kind,N,closed)=>{/* v374 열린 신발 띠가 밑단 안에 들면, 발목 축에서 바깥으로 띠 겉면 + 3mm까지 민다 */const sg=shoeGeo(kind),SP=sg.attributes.position.array,PA=sg.attributes.part.array,AXZ=.085,FX=.0945,S=[];for(let i=0;i<PA.length;i++)if((closed?SP[i*3+1]>.05:PA[i]>1.5&&SP[i*3+1]>OPH+.004)&&SP[i*3]>0){const dx=SP[i*3]-FX,dz=SP[i*3+2]-AXZ;S.push([SP[i*3+1],Math.atan2(dx,dz),Math.hypot(dx,dz)]);}
   /* v374 옆·뒤: 같은 각도·높이 칸 점들(겉감·안감)을 같은 거리만큼 바깥으로(최대 1.2cm, 겹 순서 유지). 앞(발등 띠 위): 밑단을 띠 위로 들어 올린다(바깥으로 벌리면 걸을 때 펄럭임) */const NA=48,NY=40,DY=.004,D=new Float32Array(NA*NY),LA=new Float32Array(NA),BY=new Float32Array(NA).fill(9),ai=a=>((Math.round((a+Math.PI)/(2*Math.PI)*NA)%NA)+NA)%NA,bin=(a,y)=>Math.min(NY-1,Math.max(0,Math.floor(y/DY)))*NA+ai(a),V=[];
   for(let i=0;i<P.length;i+=3){const y=P[i+1];if(y>.16)continue;const dx=Math.abs(P[i])-FX,dz=P[i+2]-AXZ,a=Math.atan2(dx,dz),r=Math.hypot(dx,dz);V.push([i,a,r]);let rs=0,yt=0;for(const q of S){let da=Math.abs(q[1]-a);if(da>Math.PI)da=2*Math.PI-da;if(da>.14)continue;if(Math.abs(q[0]-y)<=.007)rs=Math.max(rs,q[2]);if(q[2]>r-.004&&Math.abs(a)<1)yt=Math.max(yt,q[0]);}
    if(Math.abs(a)<1){if(yt>0&&y<yt+.004){const k=ai(a);LA[k]=Math.max(LA[k],Math.min(closed?.05:.035,yt+.004-y));BY[k]=Math.min(BY[k],y);}}else{const need=rs+.004-r;if(rs>0&&need>0&&need<(closed?.02:.012)){const b=bin(a,y);D[b]=Math.max(D[b],need);}}}
   for(let it=0;it<2;it++){const E=D.slice();for(let iy=0;iy<NY;iy++)for(let ia=0;ia<NA;ia++){let m=E[iy*NA+ia];for(const[u,v]of[[1,0],[-1,0],[0,1],[0,-1]]){const jy=iy+v;if(jy<0||jy>=NY)continue;m=Math.max(m,E[jy*NA+(ia+u+NA)%NA]*.6);}D[iy*NA+ia]=m;}const L2=LA.slice();for(let k=0;k<NA;k++)LA[k]=Math.max(L2[k],(L2[(k+1)%NA]+L2[(k+NA-1)%NA])*.45);}
   for(const[i,a,r]of V){const y=P[i+1],d=D[bin(a,y)],k=ai(a);if(d){const sx=Math.sign(P[i])||1,dx=Math.abs(P[i])-FX,dz=P[i+2]-AXZ,f=(r+d)/Math.max(r,1e-4);P[i]=sx*(FX+dx*f);P[i+2]=AXZ+dz*f;}if(LA[k]){const b0=BY[k]<9?BY[k]:y,w=Math.max(0,1-(y-b0)/.045);P[i+1]+=LA[k]*w;}}};
  const meshGeoC=(k,kind)=>{/* v376 막힌 신발: 신발 입구 타원 밀어내기 대신 실제 신발 메시(입구·혀·끈)를 기준으로 — 앞은 밑단을 혀 위로 들고, 옆·뒤는 바깥으로 */const kk=k+'|c'+kind;if(LGC[kk])return LGC[kk];const g=meshGeo(k).clone(),P=g.attributes.position.array;strapOut(P,kind,g.attributes.normal&&g.attributes.normal.array,1);/* 입구 타원 밀어내기 뒤에 신발 메시로 한 번 더 */g.computeVertexNormals();return LGC[kk]=g;};
  const meshGeoO=(k,kind)=>{const kk=k+'|'+kind;if(LGC[kk])return LGC[kk];const g=meshGeo(k,1).clone(),P=g.attributes.position.array;for(let i=1;i<P.length;i+=3)P[i]+=LIFT(P[i]);hemOut(P,OPH);strapOut(P,kind,g.attributes.normal&&g.attributes.normal.array);g.computeVertexNormals();return LGC[kk]=g;};
  const meshGeoB=k=>{const kk=k+'|b';if(LGC[kk])return LGC[kk];const g=meshGeo(k,1).clone();hemOut(g.attributes.position.array,0);g.computeVertexNormals();return LGC[kk]=g;};const OPH=.022,/* v369 열린 신발 밑창 두껍게(발을 더 띄움) */LIFT=y=>OPH*(1-Math.min(1,Math.max(0,(y-.1)/.14))**2*(3-2*Math.min(1,Math.max(0,(y-.1)/.14))));/* v348 슬리퍼·샌들: 발바닥이 깔창(1.4cm) 위에 오도록 발·발목만 올린다(위로 갈수록 0) */let BPL=null,BNL=null,BSM=null,FOOTF=null,FV={};/* 발 모양 값(시안 비교용으로 바꿀 수 있다) */const FVd=()=>Object.assign({ax:.0755,z0:.018,z1:.226,YT:.071,Ef:3.3,Eb:2.5,Nt:4.5,Nb:3.2,SL:.35,HB:.2,TN:.12},FV)/* v366 시안 C(긴 발·앞 낮게) + 뒤꿈치 좁게 */;
if(typeof window!=='undefined')window.__footV=v=>{FV=v||{};BPL=BNL=BSM=FOOTF=null;for(const k in BGC)if(!/\|s$/.test(k))delete BGC[k];for(const k in LGC)delete LGC[k];delete SHOEG.sl;delete SHOEG.sd;};const bpl=()=>{if(BPL)return BPL;const P=bodyG.attributes.position.array,n=P.length/3;BPL=new Float32Array(P);
 /* v351 맨발이 드러나는 신발: 발(높이 10cm 아래)을 매끈하게 — 이웃 평균으로 8번 다듬기(발바닥 높이는 그대로, 발목으로 갈수록 약하게) */
 const I=bodyG.index.array,N=[...Array(n)].map(()=>new Set());for(let t=0;t<I.length;t+=3){const a=I[t],b=I[t+1],c=I[t+2];N[a].add(b).add(c);N[b].add(a).add(c);N[c].add(a).add(b);}
 const W=new Float32Array(n);for(let v=0;v<n;v++){const y=P[v*3+1];W[v]=y<.085?1:y<.105?1-(y-.085)/.02:0;}
 const SM=m=>{for(let it=0;it<m;it++){const Q=new Float32Array(BPL);for(let v=0;v<n;v++){if(!W[v]||!N[v].size)continue;let sx=0,sy=0,sz=0;for(const u of N[v]){sx+=Q[u*3];sy+=Q[u*3+1];sz+=Q[u*3+2];}const k=N[v].size,w=.5*W[v];BPL[v*3]=Q[v*3]+(sx/k-Q[v*3])*w;BPL[v*3+2]=Q[v*3+2]+(sz/k-Q[v*3+2])*w;if(P[v*3+1]>.006)BPL[v*3+1]=Q[v*3+1]+(sy/k-Q[v*3+1])*w;}}};SM(8);
 /* v352 발 모양 정리: 발 = 둥근 사각 덩어리(초이차곡면, 납작한 발바닥) + 발목 원기둥을 부드럽게 합친 모양. 발 안쪽 한 점에서 각 정점 방향으로 그 면까지 옮긴다 */
 {let y0=9;for(let v=0;v<n;v++)if(W[v])y0=Math.min(y0,BPL[v*3+1]);const FVv=FVd(),FX=.0945,YT=FVv.YT,yc=(y0+YT)/2,ay=(YT-y0)/2,ax=FVv.ax,z0=FVv.z0,z1=FVv.z1,/* v365 뒤꿈치 = 다리 뒷면 *//* v364 뒤꿈치 줄임 *//* v357 발 살짝 작게 */zc=(z0+z1)/2,az=(z1-z0)/2,LZ=.08,LX=.0755,LR=.063,K=.02,E=FVv.Eb,NN=FVv.Nb,
  fo=(x,y,z)=>{const e=z>zc?FVv.Ef:E;/* v364 발끝 모서리 더 둥글게 *//* v356 앞쪽은 폭을 끝까지 유지 */const axz=(z<zc?ax*(1-FVv.HB*((zc-z)/az)**2):ax)*(1-FVv.TN*Math.min(1,Math.max(0,(y-yc)/ay))),/* v367 발등은 발바닥보다 좁게 */h=Math.pow(Math.abs(x/axz),e)+Math.pow(Math.abs((z-zc)/az),e),n=y>yc?FVv.Nt:NN,ayz=y>yc?ay*(1-FVv.SL*Math.max(0,(z-zc)/az)):ay,q=Math.pow(Math.pow(h,n/e)+Math.pow(Math.abs((y-yc)/ayz),n),1/n);/* v363 발등 윗면을 평평하게(가운데만 볼록하지 않게) */return(q-1)*Math.min(ax,ay);},
  lg=(x,y,z)=>Math.max(Math.hypot(x/LX,(z-LZ)/LR)-1,0)*LR*(y>yc?1:1)+(y<yc?(yc-y):0),
  F=(x,y,z)=>{const a=fo(x,y,z),b=lg(x,y,z),h=Math.max(0,Math.min(1,.5+.5*(b-a)/K));return b*(1-h)+a*h-K*h*(1-h);},
  C=[0,yc,.095];FOOTF={F,FX};/* v359 실내화 갑피가 같은 발 모양을 쓴다 */
  for(let v=0;v<n;v++){if(!W[v])continue;const sg=Math.sign(BPL[v*3])||1,d=[Math.abs(BPL[v*3])-FX-C[0],BPL[v*3+1]-C[1],BPL[v*3+2]-C[2]],L=Math.hypot(...d);if(L<1e-5)continue;const u=d.map(c=>c/L);let lo=0,hi=.3;for(let it=0;it<40;it++){const m=(lo+hi)/2;F(C[0]+u[0]*m,C[1]+u[1]*m,C[2]+u[2]*m)<0?lo=m:hi=m;}
   let t=L+((lo+hi)/2-L)*W[v];{/* v374 발목 쪽(높이 6cm 위)은 원래 몸보다 바깥으로 나오지 않게 — 긴바지 밑단을 뚫지 않도록 */const yo=P[v*3+1],cl=Math.min(1,Math.max(0,(yo-.05)/.025));if(t>L)t=L+(t-L)*(1-cl);}BPL[v*3]=sg*(FX+C[0]+u[0]*t);BPL[v*3+1]=C[1]+u[1]*t;BPL[v*3+2]=C[2]+u[2]*t;}
  SM(2);}
 BSM=new Float32Array(BPL);for(let i=1;i<P.length;i+=3)BPL[i]+=LIFT(P[i]);
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(BPL,3));g.setIndex(bodyG.index);g.computeVertexNormals();const NN=g.attributes.normal.array,NO=bodyG.attributes.normal.array;BNL=new Float32Array(NO);for(let v=0;v<n;v++)if(W[v]>0)for(let q=0;q<3;q++)BNL[v*3+q]=NO[v*3+q]*(1-W[v])+NN[v*3+q]*W[v];return BPL;};
 const bodyGeo=key=>{if(BGC[key])return BGC[key];const g=new THREE.BufferGeometry();for(const k of['position','normal','skinIndex','skinWeight'])g.setAttribute(k,bodyG.attributes[k]);if(/\|o$/.test(key)){g.setAttribute('position',new THREE.BufferAttribute(bpl(),3));g.setAttribute('normal',new THREE.BufferAttribute(BNL,3));}if(!/\|[so]$/.test(key)){bpl();g.setAttribute('position',new THREE.BufferAttribute(BSM,3));g.setAttribute('normal',new THREE.BufferAttribute(BNL,3));}/* v351 맨발도 매끈한 발 */g.setIndex(bodyIdx(key));return BGC[key]=g;};
 /* v328 신발 메시: 몸 발에 칠하던 신발을 따로 만든 매끈한 사각형 메시로(발 면은 숨김). 한 발 = 둘레 NU × 길 NS 격자:
   바닥 테두리(캡슐) → 옆벽 수직 → 둥근 모서리 → (앞) 발목 앞~앞코 위 곧은 비탈 / (옆·뒤) 다리 둘레로 오므라듦 → 발목 입구 말림. 끈 2줄·끈구멍 4개는 같은 메시에 part 값으로 붙인다 */
const SHOEG={};/* 신발 종류: sn 스니커즈(v320~) · ss 운동화(v329, 슈퍼스타풍 쉘토 — 상표 요소 없음) */const shoeGeo=(kind='sn')=>{if(SHOEG[kind])return SHOEG[kind];if(kind==='sl'||kind==='sd')return SHOEG[kind]=openGeo(kind);const AF=kind==='ss'||kind==='ch'||kind==='db'||kind==='ox',CH=kind==='ch',OX=kind==='ox',DB=kind==='db'||OX,LG=DB;/* ox 옥스퍼드(v346): 더비와 같은 몸, 닫힌 끈 매기·캡토·광택 *//* db 더비 구두(v343): 로퍼와 같은 가죽 밑창·굽, 끈 3줄 일자 매기, 얇은 혀, 끈 날개(쿼터)가 앞판 위에 얹힘 *//* lf 로퍼(v341): 얇은 가죽 밑창+낮은 굽, 끈·혀 없음, 모카신 앞코 덮개·새들 띠 *//* ch 청키(v332): 크게 부푼 3단 아웃솔 */const BP=bodyG.attributes.position.array,SI=bodyG.attributes.skinIndex.array,SW=bodyG.attributes.skinWeight.array;
 const CX=.0945,CZ=.1115,A=.0875,B=.1115,NE=2.5,LXA=.0815,LZA=.066,ZC=.078,YT0=.089,YH=.158,ys=z=>.089-(z-.144)*(.022/.068),sp=(v,e)=>Math.sign(v)*Math.pow(Math.abs(v),e);
 const NU=CH?96:44,/* 청키: 곡선 둔덕을 매끈하게 */pos=[],part=[],idx=[];
 /* v334 양말 띠: 다리 실제 단면(높이별·각도별 최대 반지름)에 붙인다 */const NB=48,legR=(y0)=>{const R=new Float32Array(NB);for(let i=0;i<BP.length;i+=3){const x=BP[i]-CX,y=BP[i+1],z=BP[i+2]-ZC;if(BP[i]<.004||Math.abs(y-y0)>.005)continue;const r=Math.hypot(x,z),b=((Math.round(Math.atan2(x,z)/(Math.PI*2)*NB)%NB)+NB)%NB;if(r>R[b]&&r<.12)R[b]=r;}for(let k=0;k<3;k++)for(let b=0;b<NB;b++)if(!R[b])R[b]=Math.max(R[(b+1)%NB],R[(b+NB-1)%NB]);let S=R;for(let it=0;it<4;it++){const T=new Float32Array(NB);for(let b=0;b<NB;b++)T[b]=Math.max(S[b]*.9,(S[(b+NB-1)%NB]+2*S[b]+S[(b+1)%NB])/4);S=T;}return th=>{const f=((th/(Math.PI*2))*NB%NB+NB)%NB,b0=Math.floor(f),t=f-b0;return S[b0%NB]*(1-t)+S[(b0+1)%NB]*t;};},LR1=legR(.096),LR2=legR(.104);
 /* 청키 아웃솔(ch): 아래가 가장 넓게 퍼진 3단 — 바닥 회색 단(트레드) · 가운데 흰 단 · 위 크림 단, 단 사이 홈. 안쪽(두 발 사이)은 거의 퍼지지 않는다 */
 /* v334 청키 밑창: 워커처럼 네모 블록이 끊어지는 바닥 러그(검회색) + 하나로 된 두툼한 미드솔. 미드솔 옆에는 라이톤처럼 앞 아래에서 뒤꿈치 위로 휘어 오르는 곡선 둔덕이 조각돼 있다(칠 없이 모양만) */
 const NLUG=30,CHN=30,chSole=(th,cs)=>{const o=[];o.push([0,1.0],[.0045,1.03],[.0049,1.084],[.0086,1.084],[.0089,1.064]);/* v336 비브람식: 고무 밑창 위쪽(4~8.6mm)은 이어진 띠, 아래 4.5mm는 따로 붙인 러그 — 러그 사이 홈은 밑에서 안으로 파여 보인다 */
  const cn=Math.max(0,-cs),cp=Math.max(0,cs),c=.015+.017*Math.pow(cn,1.3),/* v337 앞쪽은 올리지 않고 중간 높이 유지 */N=CHN-o.length-3;for(let k=0;k<N;k++){const y=.0093+(.047-.0093)*k/(N-1),g=Math.exp(-(((y-c)/.0022)**2))+.8*Math.exp(-(((y-c-.0095)/.0018)**2));o.push([y,(k===0?1.088:1.09)-.024*g-.007*Math.max(0,(y-.041)/.006)**2]);}/* v335 미드솔 옆: 앞·뒤가 휘어 오르는 웃는 곡선으로 파인 홈 */
  o.push([.0505,1.062],[.0533,1.03],[.0545,1.0]);return o;},FIN=(sn,cs)=>{const sw=Math.min(1,Math.max(0,(Math.abs(sn)-.3)/.35)),u=(1-cs)/2*3.2+.15,fr=u-Math.floor(u),f=fr<.78?Math.pow(fr/.78,2.):1-(fr-.78)/.22;return .016*sw*f*(u>.4&&u<3.2?1:0);}/* v338 옆면 상어지느러미 물결: 앞에서 완만히 오르다 뒤로 뚝 떨어지는 지느러미 3개가 미드솔 윗선에서 갑피로 솟는다 */,CHR=cs=>.008*Math.pow(Math.max(0,-cs),2)-.013*Math.pow(Math.max(0,cs),2)/* v337 앞부분 미드솔 윗선을 내려 갑피를 더 드러냄 */+.0025*Math.sin(Math.acos(Math.max(-1,Math.min(1,cs)))*3)*(1-Math.abs(cs))/* 위 단 물결: 뒤꿈치·앞코 범퍼가 솟고 옆이 출렁 */;
 /* 구두 밑창(더비·옥스퍼드): 1.25cm 가죽 밑창, 뒤꿈치 쪽은 굽으로 1cm 더 높다 */const LFS=[[0,1.0],[.0015,1.022],[.004,1.032],[.0098,1.032],[.0114,1.02],[.0125,1.0]],LFH=cs=>.0105*Math.min(1,Math.max(0,(-cs-.45)/.35));
 const pathPts=th=>{const sn=Math.sin(th),cs=Math.cos(th),YT=DB?.0865+.0055*Math.pow(Math.max(0,-cs),1.5)+.003*Math.max(0,cs):CH?.091+.009*Math.pow(Math.max(0,-cs),1.4)+.001*Math.max(0,cs):AF?.0875+.006*Math.pow(Math.max(0,-cs),1.6)+.0015*Math.max(0,cs)/* ss: 뒤꿈치가 살짝 높은 입구 */:YT0,P0=[A*(1+.05*Math.max(0,cs))*(DB?1-.09*Math.max(0,cs)**3:1)*sp(sn,2/NE),CZ+(B+.01*Math.max(0,cs)**2+(DB?.016*Math.max(0,cs)**2:0))*sp(cs,2/NE)]/* v344 더비: 앞코를 1.6cm 길고 끝을 갸름하게 *//* v333 앞코 통을 넓고 길게 */,P2=[LXA*sn,ZC+(cs>0?LZA+.007:LZA)*cs]/* 앞쪽 입구는 다리 앞면(.144)보다 7mm 앞 */,w=Math.max(0,cs),h1=Math.min(YT,Math.max(CH?.08:DB?.05:.063,ys(P0[1])+(CH?.006:DB?-.004:0)))/* 더비 앞코는 낮고 납작하게 */,Y0=LG?.0125+LFH(cs):CH?.0545+CHR(cs):AF?.04:.038,hc=LG?.05*(1-w)+(Math.max(h1,DB?.05:.058)-.004)*w:CH?Math.max(.082+CHR(cs)*.6,.078*(1-w)+(Math.max(h1,.082)-.003)*w):AF?.066*(1-w)+(Math.max(h1,.076)-.004)*w:.048*(1-w)+(h1-.005)*w,rr=Math.min(.03+.006*w,hc-Y0-.004),L=[];/* ss: 컵솔 4cm, 그 위 갑피 *//* v334 밑창: 둥글게 부푼 고무(아래·위 모서리 둥글림), 갑피와는 부드러운 턱 */
  for(const[y,so]of(LG?LFS:CH?chSole(th,cs):AF?[[0,.994],[.003,1.016],[.008,1.026],[.03,1.03],[.035,1.026],[.0375,1.012],[.039,1.002],[.04,1.0]]:[[0,.99],[.004,1.018],[.011,1.03],[.02,1.03],[.026,1.022],[.0295,1.006],[.033,1.0],[.038,1.0]])){const fz=CH?1+(so-1)*(cs>0?1.15:1.5):so,fx=CH?(sn>0?so:1+(so-1)*.22):so,yy=LG?y*(1+LFH(cs)/.0125):CH&&y>.0093?y+CHR(cs)*(y-.0093)/.0452:y;L.push([P0[0]*fx,yy,CZ+(P0[1]-CZ)*fz]);}for(let k=1;k<=3;k++){const yy=Y0+(hc-rr-Y0)*k/3;L.push([P0[0],yy,P0[1]]);}
  const dx=P2[0]-P0[0],dz=P2[1]-P0[1],dl=Math.hypot(dx,dz,YT-hc)||1,te=Math.min(.45,rr/dl),E=[P0[0]+dx*te,hc+(YT-hc)*te,P0[1]+dz*te];
  for(let k=1;k<=6;k++){const t=k/6,a=[P0[0],hc-rr,P0[1]],c=[P0[0],hc,P0[1]];L.push([0,1,2].map(q=>(1-t)*(1-t)*a[q]+2*(1-t)*t*c[q]+t*t*E[q]));}
  for(let k=1;k<=5;k++){const t=k/5;L.push([E[0]+(P2[0]-E[0])*t,E[1]+(YT-E[1])*t,E[2]+(P2[1]-E[2])*t]);}
  const nx=sn,nz=cs,yt=YT+(CH?.008:AF?.0065:.004);/* ch: 두툼한 패딩 입구 *//* 로우탑(v333): 발목 입구 말림 */
  L.push([P2[0]+nx*(CH?.0045:AF?.003:.0015),yt-(CH?.003:AF?.002:0),P2[1]+nz*(AF?.003:.0015)]);L.push([P2[0]-nx*.003,yt+.0005,P2[1]-nz*.003]);
  /* 양말(v334): 입구 안쪽에서 다리 둘레(+2mm)를 따라 1cm 올라가는 고른 띠, 위 끝은 안으로 접혀 내려감 */const g=.0032,Qa=(R,y,d)=>{const r=R(th)+g-d;return[r*sn,y,ZC+r*cs];};L.sk=L.length;const s2=Math.max(.1,yt+.0012),sh2=yt>.097?.0012:.0035;L.push(Qa(LR1,yt+.001,0));L.push(Qa(LR2,s2,0));L.push(Qa(LR2,s2+sh2,.0012));L.push(Qa(LR2,s2,.0028));/* ss 뒤꿈치처럼 입구가 높은 곳은 양말이 입구 바로 밑에 숨는다 */L.push(Qa(LR1,YT-.03,.004));{const q=Qa(LR1,YT-.03,.004);for(const f of[.5,0])L.push([q[0]*f,YT-.03,ZC+(q[2]-ZC)*f]);}/* 깔창 */
  return L;};
 const R0=[];for(let i=0;i<NU;i++)R0.push(pathPts(i/NU*Math.PI*2));const NS=R0[0].length;
 const mk=(sx)=>{const b=pos.length/3;
  for(let i=0;i<NU;i++)for(let k=0;k<NS;k++){const q=R0[i][k];pos.push(sx*(CX+q[0]),q[1],q[2]);part.push(AF&&k>=R0[0].sk?.2:CH&&k<CHN?.05:LG&&k<LFS.length?.05:LG&&k>=R0[0].sk-2?.12:0);}/* ss: 양말 part .2 */
  for(let i=0;i<NU;i++){const i2=(i+1)%NU;for(let k=0;k+1<NS;k++){const a=b+i*NS+k,c=b+i2*NS+k;if(sx<0)idx.push(a,a+1,c+1,a,c+1,c);else idx.push(a,c+1,a+1,a,c,c+1);}}
  /* 밑바닥: 바닥 테두리를 가운데로 오므린 고리 3개(마지막은 한 점) */
  let prev=[];for(let i=0;i<NU;i++)prev.push(b+i*NS);for(const f of[.66,.33,0]){const cur=[];for(let i=0;i<NU;i++){const q=R0[i][0];pos.push(sx*(CX+q[0]*f),0,CZ+(q[2]-CZ)*f);part.push(0);cur.push(pos.length/3-1);}
   for(let i=0;i<NU;i++){const i2=(i+1)%NU,a=prev[i],c=prev[i2],d=cur[i2],e=cur[i];if(sx<0)idx.push(a,c,d,a,d,e);else idx.push(a,d,c,a,e,d);}prev=cur;}};
 mk(1);mk(-1);const nShoe=pos.length/3,nIdx0=idx.length;
 /* 덧댄 조각(ss, part 4: 쉘토·새들 띠·힐 탭): 갑피(밑창 윗단~입구 바깥)를 바깥으로 1.3mm 띄운 한 겹 — 조각 밖은 칠에서 버려 실제 턱이 생긴다 */
 if(AF){const nv=pos.length/3,VN=new Float32Array(nv*3);for(let k=0;k<nIdx0;k+=3){const a=idx[k],b=idx[k+1],c=idx[k+2],u=[0,1,2].map(q=>pos[b*3+q]-pos[a*3+q]),w=[0,1,2].map(q=>pos[c*3+q]-pos[a*3+q]),n=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]];for(const v of[a,b,c])for(let q=0;q<3;q++)VN[v*3+q]+=n[q];}
  const K0=(LG?LFS.length:CH?CHN:8)-1,K1=K0+3+6+5;/* 밑창 윗단(7)부터 경사 끝(입구)까지 */const BL=NU*NS+3*NU;
  for(const[sx,b0]of[[1,0],[-1,BL]]){const ob=pos.length/3;for(let i=0;i<NU;i++)for(let k=K0;k<=K1;k++){const v=b0+i*NS+k;let n=[VN[v*3],VN[v*3+1],VN[v*3+2]];const l=Math.hypot(...n)||1;n=n.map(x=>x/l);const c=[pos[v*3]-sx*CX,pos[v*3+1]-.03,pos[v*3+2]-ZC];if(n[0]*c[0]+n[1]*c[1]+n[2]*c[2]<0)n=n.map(x=>-x);const o=.0022;pos.push(pos[v*3]+n[0]*o,pos[v*3+1]+n[1]*o,pos[v*3+2]+n[2]*o);part.push(4);}
   const KR=K1-K0+1;for(let i=0;i<NU;i++){const i2=(i+1)%NU;for(let k=0;k+1<KR;k++){const a=ob+i*KR+k,c=ob+i2*KR+k;if(sx<0)idx.push(a,a+1,c+1,a,c+1,c);else idx.push(a,c+1,a+1,a,c,c+1);}}}}
 const orient=(i0)=>{/* 볼록한 조각(끈·끈구멍): 조각 가운데에서 바깥을 보게 감기 방향을 맞춘다 */const vs=new Set(idx.slice(i0));let m=[0,0,0];for(const v of vs)for(let q=0;q<3;q++)m[q]+=pos[v*3+q]/vs.size;for(let k=i0;k<idx.length;k+=3){const a=idx[k]*3,b=idx[k+1]*3,c=idx[k+2]*3,u=[pos[b]-pos[a],pos[b+1]-pos[a+1],pos[b+2]-pos[a+2]],w=[pos[c]-pos[a],pos[c+1]-pos[a+1],pos[c+2]-pos[a+2]],n=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]],o=[(pos[a]+pos[b]+pos[c])/3-m[0],(pos[a+1]+pos[b+1]+pos[c+1])/3-m[1],(pos[a+2]+pos[b+2]+pos[c+2])/3-m[2]];if(n[0]*o[0]+n[1]*o[1]+n[2]*o[2]<0){const t=idx[k+1];idx[k+1]=idx[k+2];idx[k+2]=t;}}};
 /* 겉면 높이 재기(끈·끈구멍 얹기): 위에서 아래로 광선 */
 const T=idx.slice(),hAt=(x,z)=>{let best=-1;for(let k=0;k<T.length;k+=3){const a=T[k]*3,b=T[k+1]*3,c=T[k+2]*3,x1=pos[a],z1=pos[a+2],x2=pos[b],z2=pos[b+2],x3=pos[c],z3=pos[c+2],d=(z2-z3)*(x1-x3)+(x3-x2)*(z1-z3);if(Math.abs(d)<1e-12)continue;const l1=((z2-z3)*(x-x3)+(x3-x2)*(z-z3))/d,l2=((z3-z1)*(x-x3)+(x1-x3)*(z-z3))/d,l3=1-l1-l2;if(l1<-1e-4||l2<-1e-4||l3<-1e-4)continue;const y=l1*pos[a+1]+l2*pos[b+1]+l3*pos[c+1];if(y>best)best=y;}return best;};
 const nAt=(x,z)=>{const e=.002,hx=(hAt(x+e,z)-hAt(x-e,z))/(2*e),hz=(hAt(x,z+e)-hAt(x,z-e))/(2*e),l=Math.hypot(hx,1,hz);return [-hx/l,1/l,-hz/l];};
 /* 끈(v333): 도톰한 면 끈(둥근 단면, 꼬임 음영)이 끈구멍 3줄 사이를 지그재그(X)로 엇갈리고 맨 앞은 가로 한 줄. 위로 지나는 끈은 가운데에서 살짝 들림. 발등 겉면은 위→아래 광선 */
 const ray=(o,d)=>{let best=1e9,bn=null;for(let k=0;k<T.length;k+=3){const a=T[k]*3,b=T[k+1]*3,c=T[k+2]*3,e1=[pos[b]-pos[a],pos[b+1]-pos[a+1],pos[b+2]-pos[a+2]],e2=[pos[c]-pos[a],pos[c+1]-pos[a+1],pos[c+2]-pos[a+2]],p=[d[1]*e2[2]-d[2]*e2[1],d[2]*e2[0]-d[0]*e2[2],d[0]*e2[1]-d[1]*e2[0]],det=e1[0]*p[0]+e1[1]*p[1]+e1[2]*p[2];if(Math.abs(det)<1e-12)continue;const iv=1/det,tv=[o[0]-pos[a],o[1]-pos[a+1],o[2]-pos[a+2]],u=(tv[0]*p[0]+tv[1]*p[1]+tv[2]*p[2])*iv;if(u<0||u>1)continue;const q=[tv[1]*e1[2]-tv[2]*e1[1],tv[2]*e1[0]-tv[0]*e1[2],tv[0]*e1[1]-tv[1]*e1[0]],v=(d[0]*q[0]+d[1]*q[1]+d[2]*q[2])*iv;if(v<0||u+v>1)continue;const t=(e2[0]*q[0]+e2[1]*q[1]+e2[2]*q[2])*iv;if(t>0&&t<best){best=t;let n=[e1[1]*e2[2]-e1[2]*e2[1],e1[2]*e2[0]-e1[0]*e2[2],e1[0]*e2[1]-e1[1]*e2[0]];const l=Math.hypot(...n);n=n.map(x=>x/l);if(n[0]*d[0]+n[1]*d[1]+n[2]*d[2]>0)n=n.map(x=>-x);bn=n;}}return bn?{p:[o[0]+d[0]*best,o[1]+d[1]*best,o[2]+d[2]*best],n:bn}:null;};
 const LR=DB?.0013:AF?.0037:.0031,LT=DB?.0013:AF?.0011:.0031/* ss: 납작한 면 끈 */,LNS=10,LSEG=14,EXX=OX?.0145:DB?.022:AF?.027:.031,ROWS=DB?[.186,.174,.162]:AF?[.19,.175,.16]/* 끈은 어느 신발이든 3줄(2026-12-14 사용자 결정, 비율) */:[.19,.175,.16],srf=(x,z)=>ray([x,.3,z],[0,-1,0]);
 const tube=(sx,a,b,over)=>{/* a·b = [가로(발 가운데 기준), z]. 양 끝은 구멍 속으로 */const base=pos.length/3,len=Math.hypot(b[0]-a[0],b[1]-a[1]);
  for(let i=0;i<=LSEG;i++){const t=i/LSEG,xo=a[0]+(b[0]-a[0])*t,z=a[1]+(b[1]-a[1])*t,x=sx*(CX+xo),H=srf(x,z),n=H.n,e=Math.max(0,1-Math.min(t,1-t)/.12),lift=(DB?.0034:AF?.0045:LR*.75)+(over?.0022:0)*Math.sin(Math.PI*t)-e*e*.006,
    dir=[sx*(b[0]-a[0]),0,b[1]-a[1]];let d0=n[1]*dir[2]-n[2]*dir[1],d1=n[2]*dir[0]-n[0]*dir[2],d2=n[0]*dir[1]-n[1]*dir[0];const dl=Math.hypot(d0,d1,d2)||1;d0/=dl;d1/=dl;d2/=dl;/* 단면 가로 = 겉면 법선 × 진행 방향 */
    const c=[H.p[0]+n[0]*lift,H.p[1]+n[1]*lift,H.p[2]+n[2]*lift];
   for(let j=0;j<LNS;j++){const g=j/LNS*Math.PI*2,ca=Math.cos(g),sa=Math.sin(g);pos.push(c[0]+d0*ca*LR+n[0]*sa*LT,c[1]+d1*ca*LR+n[1]*sa*LT,c[2]+d2*ca*LR+n[2]*sa*LT);part.push(1+.45*(.5+.5*Math.sin(g*2+t*len/.0045*Math.PI*2))*(1-e*.5));}}/* part 1~1.45: 꼬임 무늬 */
  const i0=idx.length;for(let i=0;i<LSEG;i++)for(let j=0;j<LNS;j++){const p0=base+i*LNS+j,p1=base+i*LNS+(j+1)%LNS,p2=p0+LNS,p3=p1+LNS;idx.push(p0,p2,p3,p0,p3,p1);}
  /* 감기 방향: 첫 고리 가운데에서 바깥을 보게 */const m=[0,0,0];for(let j=0;j<LNS;j++)for(let q=0;q<3;q++)m[q]+=pos[(base+j)*3+q]/LNS;const A_=idx[i0]*3,B_=idx[i0+1]*3,C_=idx[i0+2]*3,u=[pos[B_]-pos[A_],pos[B_+1]-pos[A_+1],pos[B_+2]-pos[A_+2]],w=[pos[C_]-pos[A_],pos[C_+1]-pos[A_+1],pos[C_+2]-pos[A_+2]],nn=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]],o=[pos[A_]-m[0],pos[A_+1]-m[1],pos[A_+2]-m[2]];if(nn[0]*o[0]+nn[1]*o[1]+nn[2]*o[2]<0)for(let k=i0;k<idx.length;k+=3){const tt=idx[k+1];idx[k+1]=idx[k+2];idx[k+2]=tt;}};
 if(DB)for(const sx of[1,-1])for(const zr of ROWS)tube(sx,[-EXX,zr],[EXX,zr],false);/* 더비: 일자 매기 */
 else for(const sx of[1,-1]){tube(sx,[-EXX,ROWS[0]],[EXX,ROWS[0]],false);for(let r=0;r+1<ROWS.length;r++){tube(sx,[-EXX,ROWS[r]],[EXX,ROWS[r+1]],true);tube(sx,[EXX,ROWS[r]],[-EXX,ROWS[r+1]],false);}}
 /* 끈구멍: 3줄 × 양쪽, 납작한 고리(토러스) */
 for(const sx of[1,-1])for(const zr of ROWS)for(const sd of[-1,1]){const x=sx*(CX+sd*EXX),H=srf(x,zr),n=H.n,t1=[1,0,0],t2=[n[1]*t1[2]-n[2]*t1[1],n[2]*t1[0]-n[0]*t1[2],n[0]*t1[1]-n[1]*t1[0]],b=pos.length/3,RA=DB?.0019:AF?.0026:.0046,RB=DB?.0006:AF?.0008:.0013,NA=12,NB=6;
  for(let i=0;i<NA;i++){const a=i/NA*Math.PI*2,ca=Math.cos(a),sa=Math.sin(a);for(let j=0;j<NB;j++){const bb=j/NB*Math.PI*2,rr=RA+RB*Math.cos(bb),hh=RB*Math.sin(bb)+RB*.4;pos.push(H.p[0]+(t1[0]*ca+t2[0]*sa)*rr+n[0]*hh,H.p[1]+(t1[1]*ca+t2[1]*sa)*rr+n[1]*hh,H.p[2]+(t1[2]*ca+t2[2]*sa)*rr+n[2]*hh);part.push(2);}}
  for(let i=0;i<NA;i++)for(let j=0;j<NB;j++){const a=b+i*NB+j,c=b+((i+1)%NA)*NB+j,d=b+i*NB+(j+1)%NB,e=b+((i+1)%NA)*NB+(j+1)%NB;idx.push(a,c,e,a,e,d);}}
 /* 혀(ss, v330): 넓고(3.3cm) 도톰한 베개 단면 — 가운데 9.5mm, 가장자리로 갈수록 얇게 둥글고, 위 끝도 둥글게 말림. 끈 밑은 얇게. part 3 */
 if(AF)for(const sx of[1,-1]){const NSg=14,NUg=10,C=[],Nn=[];const pts=[];for(let i=0;i<=NSg;i++){const s=i/NSg;let z,y;if(s<.55){z=.178-(.178-.152)*(s/.55);const H=srf(sx*CX,z);y=H.p[1]+.0012;}else{const t=(s-.55)/.45;z=.152-.006*t+.004*t*t;const H0=srf(sx*CX,.152);y=H0.p[1]+.0012+((DB?.098:CH?.113:.109)-H0.p[1])*(1-(1-t)*(1-t));}pts.push([z,y]);}
  for(let i=0;i<=NSg;i++){const a=pts[Math.max(0,i-1)],b=pts[Math.min(NSg,i+1)],tz=b[0]-a[0],ty=b[1]-a[1],l=Math.hypot(tz,ty)||1;let nz=ty/l,ny=-tz/l;if(ny<0){nz=-nz;ny=-ny;}C.push(pts[i]);Nn.push([nz,ny]);}
  const Wd=s=>{if(DB)return .017-.002*s*s;const t=Math.min(1,Math.max(0,(s-.45)/.25)),e=t*t*(3-2*t);return .021+.012*e-.004*s*s;}/* 끈 밑은 끈구멍 안쪽(2.1cm)으로 좁게, 입구 위에서 넓게 */,TH=s=>DB?.0016+.0012*s:.0022+.0073*Math.min(1,Math.max(0,(s-.5)/.25))/* 끈 밑(s<.5)은 2.2mm로 얇게 — 끈과 간섭 없게 */,pf=u=>.22+.78*Math.sqrt(Math.max(0,1-u*u)),tip=s=>s>.8?Math.sqrt(Math.max(.02,1-((s-.8)/.2)**2*.97)):1,b=pos.length/3;
  for(const side of[1,-1])for(let i=0;i<=NSg;i++){const s=i/NSg,c=C[i],n=Nn[i],tk=tip(s);for(let j=0;j<=NUg;j++){const u=-1+2*j/NUg,ww=Wd(s)*(s>.8?.55+.45*tk:1)*(1-(s>.8?.0:0)),off=(side>0?.62:-.38)*TH(s)*pf(u)*tk;pos.push(sx*(CX+u*ww),c[1]+n[1]*off-(s>.8?(1-tk)*.004:0),c[0]+n[0]*off);part.push(3);}}
  const R=NUg+1,G=(NSg+1)*R,q=(a,c,d,e)=>idx.push(a,c,d,a,d,e);
  for(let i=0;i<NSg;i++)for(let j=0;j<NUg;j++){const a=b+i*R+j;if(sx>0){q(a,a+1,a+R+1,a+R);q(G+a,G+a+R,G+a+R+1,G+a+1);}else{q(a,a+R,a+R+1,a+1);q(G+a,G+a+1,G+a+R+1,G+a+R);}}
  /* 옆면·윗면: 면 방향을 혀 가운데 줄에서 바깥으로 맞춘다(v331, 옆에서 뚫려 보이던 것) */
  const P=k=>[pos[k*3],pos[k*3+1],pos[k*3+2]],q2=(a,c,d,e,i)=>{const A=P(a),Cc=P(c),D=P(d),u=[Cc[0]-A[0],Cc[1]-A[1],Cc[2]-A[2]],w=[D[0]-A[0],D[1]-A[1],D[2]-A[2]],n=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]],E=P(e),m=[(A[0]+Cc[0]+D[0]+E[0])/4,(A[1]+Cc[1]+D[1]+E[1])/4,(A[2]+Cc[2]+D[2]+E[2])/4],r=[sx*CX,C[i][1],C[i][0]];if(n[0]*(m[0]-r[0])+n[1]*(m[1]-r[1])+n[2]*(m[2]-r[2])<0)q(a,e,d,c);else q(a,c,d,e);};
  for(let i=0;i<NSg;i++)for(const j of[0,NUg]){const a=b+i*R+j;q2(a,a+R,G+a+R,G+a,i);}
  {const i=NSg;for(let j=0;j<NUg;j++){const a=b+i*R+j;q2(a,a+1,G+a+1,G+a,i-1);}}}
 /* 청키 상어지느러미(v340): 갑피 모양은 그대로, 미드솔 위쪽(높이 3.4cm~윗단) 단면을 지느러미 높이만큼 늘려 올린 판을 따로 덧댄다 — 두께·불룩함은 미드솔 그대로(v338과 같은 모양), 윗단 안쪽 끝은 갑피 겉면에 닿는다. 지느러미 없는 곳엔 만들지 않는다. part .05 */
 if(CH){const at=(L,y)=>{for(let k=CHN-1;k<L.length-1;k++){const a=L[k],b=L[k+1];if((a[1]-y)*(b[1]-y)<=0&&a[1]!==b[1]){const t=(y-a[1])/(b[1]-a[1]);return[a[0]+(b[0]-a[0])*t,y,a[2]+(b[2]-a[2])*t];}}return L[CHN-1];};
  const L0=pathPts(Math.PI/2);let kA=0;while(kA<CHN-1&&L0[kA][1]<.034)kA++;const KR=CHN-kA;
  for(const sx of[1,-1]){const ob=pos.length/3,F=[];
   for(let i=0;i<NU;i++){const th=i/NU*Math.PI*2,sn=Math.sin(th),cs=Math.cos(th),L=pathPts(th),f=FIN(sn,cs),yT=L[CHN-1][1];F.push(f);
    for(let k=kA;k<CHN;k++){const q=L[k],y=q[1]+f*Math.max(0,q[1]-.034)/Math.max(1e-4,yT-.034);let P=k===CHN-1?at(L,y):[q[0],y,q[2]];const nx=P[0],nz=P[2]-ZC,nl=Math.hypot(nx,nz)||1,o=.0006;pos.push(sx*(CX+P[0]+nx/nl*o),y,P[2]+nz/nl*o);part.push(.05);}}
   for(let i=0;i<NU;i++){const i2=(i+1)%NU;if(F[i]<=0&&F[i2]<=0)continue;for(let k=0;k+1<KR;k++){const a=ob+i*KR+k,c=ob+i2*KR+k;if(sx<0)idx.push(a,a+1,c+1,a,c+1,c);else idx.push(a,c+1,a+1,a,c,c+1);}}}}
 /* 청키 러그(v336, 비브람식): 밑창 아래 4.5mm에 네모 러그를 둘레로 돌려 붙이고, 러그 사이(폭 35%%)는 비워 밑에서 파인 홈이 되게 */
 if(CH){const OL=(th,so)=>{const sn=Math.sin(th),cs=Math.cos(th),x=A*(1+.05*Math.max(0,cs))*sp(sn,2/NE),z=CZ+(B+.01*Math.max(0,cs)**2)*sp(cs,2/NE),fz=1+(so-1)*(cs>0?1.15:1.5),fx=sn>0?so:1+(so-1)*.22;return[x*fx,CZ+(z-CZ)*fz];};
  for(const sx of[1,-1])for(let j=0;j<NLUG;j++){const t0=(j+.175)/NLUG*Math.PI*2,t1=(j+.825)/NLUG*Math.PI*2,H=.0049,b=pos.length/3,K=3;
   for(let k=0;k<=K;k++){const t=t0+(t1-t0)*k/K,O=OL(t,1.084),I=OL(t,.97);for(const[q,y]of[[O,0],[O,H],[I,H],[I,0]])pos.push(sx*(CX+q[0]),y,q[1]),part.push(0);}
   const V=(k,c)=>b+k*4+c,qq=(a,c,d,e,out)=>{const P=m=>[pos[m*3],pos[m*3+1],pos[m*3+2]],A_=P(a),C_=P(c),D_=P(d),u=[0,1,2].map(r=>C_[r]-A_[r]),w=[0,1,2].map(r=>D_[r]-A_[r]),n=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]];if(n[0]*out[0]+n[1]*out[1]+n[2]*out[2]<0)idx.push(a,e,d,a,d,c);else idx.push(a,c,d,a,d,e);};
   for(let k=0;k<K;k++){const tm=t0+(t1-t0)*(k+.5)/K,O=OL(tm,1),ox=sx*O[0],oz=O[1]-CZ;qq(V(k,0),V(k+1,0),V(k+1,1),V(k,1),[ox,0,oz]);qq(V(k,3),V(k+1,3),V(k+1,0),V(k,0),[0,-1,0]);}
   for(const[k,sg]of[[0,-1],[K,1]]){const t=k?t1:t0,O=OL(t,1),dx=-Math.cos(t)*1,dz=Math.sin(t)*1;const tg=[sx*(OL(t+.01,1)[0]-OL(t-.01,1)[0]),OL(t+.01,1)[1]-OL(t-.01,1)[1]];qq(V(k,0),V(k,1),V(k,2),V(k,3),[tg[0]*sg,0,tg[1]*sg]);}}}
 /* 뼈 가중치: 가장 가까운 몸 꼭짓점(발·다리) */
 const si=[],sw=[];for(let v=0;v<pos.length/3;v++){const x=pos[v*3],y=pos[v*3+1],z=pos[v*3+2];let bi=0,bd=1e9;for(let i=0;i<BP.length;i+=3){if(BP[i+1]>.2||(y>.092&&BP[i+1]<.096))continue;/* v334 입구·양말은 다리 꼭짓점만(발목 관절에서 띠가 꺾이지 않게) */const d=(BP[i]-x)**2+(BP[i+1]-y)**2+(BP[i+2]-z)**2;if(d<bd){bd=d;bi=i/3;}}for(let q=0;q<4;q++){si.push(SI[bi*4+q]);sw.push(SW[bi*4+q]);}}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('part',new THREE.Float32BufferAttribute(part,1));g.setAttribute('skinIndex',new THREE.Uint16BufferAttribute(si,4));g.setAttribute('skinWeight',new THREE.Float32BufferAttribute(sw,4));g.setIndex(idx);g.computeVertexNormals();g.userData.nShoe=nShoe;return SHOEG[kind]=g;};
/* 슬리퍼(sl)·샌들(sd) v348: 발을 드러내는 신발 — 발 모양 깔창(발보다 3~5% 크게) + 발등을 감싸는 띠. 발은 깔창 높이만큼 올린 몸(bodyGeo '|o')을 쓰고, 띠는 올린 발의 실제 단면을 따라간다.
   sl: 한 덩어리 EVA 깔창(위 잔골) + 넓은 띠 하나(발등). sd: 코르크 깔창+짙은 고무 바닥, 가죽 띠 둘(앞발·발등)과 바깥쪽 버클. part 0 깔창(높이로 층), 4 띠, 2 버클 */
const openGeo=kind=>{const BP=bodyG.attributes.position.array,SI=bodyG.attributes.skinIndex.array,SW=bodyG.attributes.skinWeight.array,SD=kind==='sd',FVo=FVd(),CX=.0945,CZ=(FVo.z0-.004+FVo.z1+.012)/2,A=FVo.ax+.003,B=CZ-(FVo.z0-.004),NE=2.5,NU=48,H=OPH,sp=(v,e)=>Math.sign(v)*Math.pow(Math.abs(v),e),pos=[],part=[],idx=[],LP=bpl();
 const OL=(th,so)=>{const sn=Math.sin(th),cs=Math.cos(th),ne=cs>0?FVo.Ef:NE;/* v364 발끝과 같게 · v356 깔창도 앞쪽 폭 유지 */return[A*(cs<0?1-FVo.HB*cs*cs:1)*sp(sn,2/ne)*so,CZ+(B+.01*Math.max(0,cs)**2)*sp(cs,2/ne)*so];};
 const P=k=>[pos[k*3],pos[k*3+1],pos[k*3+2]],quad=(a,b,c,d,out)=>{const A_=P(a),B_=P(b),D_=P(d),u=[0,1,2].map(r=>B_[r]-A_[r]),w=[0,1,2].map(r=>D_[r]-A_[r]),n=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]];if(n[0]*out[0]+n[1]*out[1]+n[2]*out[2]<0)idx.push(a,d,c,a,c,b);else idx.push(a,b,c,a,c,d);};
 /* 깔창: 바닥 가운데 → 바닥 둘레 → 옆벽(바닥 층 / 깔창 층) → 윗테 → 윗면 가운데 */
 const RW=SD?[[0,0],[.5,0],[.85,0],[.98,0],[1.02,.0015],[1.035,.004],[1.03,.0055],[1.028,.0065],[1.03,H-.003],[1.015,H],[.97,H+.0016],[.9,H+.0012],[.75,H],[.45,H],[0,H]]
            :[[0,0],[.5,0],[.85,0],[.98,0],[1.03,.0015],[1.045,.0045],[1.045,H-.003],[1.035,H-.0004],[1.0,H+.0012],[.94,H+.0008],[.75,H],[.45,H],[0,H]];/* v354 삼선 슬리퍼: 반듯한 옆벽, 살짝 올라온 윗테 */
 for(const sx of[1,-1]){const b=pos.length/3,R=RW.length;for(let i=0;i<NU;i++){const th=i/NU*Math.PI*2;for(const[so,y]of RW){const q=OL(th,so);pos.push(sx*(CX+q[0]),y,q[1]);part.push(0);}}
  for(let i=0;i<NU;i++){const i2=(i+1)%NU;for(let k=0;k+1<R;k++){const a=b+i*R+k,c=b+i2*R+k,y0=RW[k][1],y1=RW[k+1][1],so0=RW[k][0],so1=RW[k+1][0];const q=OL((i+.5)/NU*Math.PI*2,1),rad=[sx*q[0],0,q[1]-CZ];const out=(y0===0&&y1===0)?[0,-1,0]:(so1<so0&&y0>.003)?[0,1,0]:rad;/* 안으로 들어가는 윗면은 위로 */quad(a,c,c+1,a+1,out);}}}
 /* 띠: z 구간마다 올린 발 단면(위쪽 윤곽)을 재서 3.5mm 위로 감싼다. 양 끝은 깔창 윗면 속으로 내려간다 */
 const BIx=bodyG.index.array,TR=[];for(let t=0;t<BIx.length;t+=3){const a=BIx[t]*3,b=BIx[t+1]*3,c=BIx[t+2]*3;if(BP[a]<.01||LP[a+1]>.106||LP[b+1]>.106||LP[c+1]>.106)continue;/* 발만(다리 앞면을 타고 오르지 않게) */TR.push(a,b,c);}
 const top=(x,z)=>{let best=-1;for(let k=0;k<TR.length;k+=3){const a=TR[k],b=TR[k+1],c=TR[k+2],ax=LP[a],az=LP[a+2],bx=LP[b],bz=LP[b+2],cx=LP[c],cz=LP[c+2],d=(bz-cz)*(ax-cx)+(cx-bx)*(az-cz);if(Math.abs(d)<1e-12)continue;const l1=((bz-cz)*(x-cx)+(cx-bx)*(z-cz))/d,l2=((cz-az)*(x-cx)+(ax-cx)*(z-cz))/d,l3=1-l1-l2;if(l1<0||l2<0||l3<0)continue;const y=l1*LP[a+1]+l2*LP[b+1]+l3*LP[c+1];if(y>best)best=y;}return best;};/* 올린 발 겉면 높이(몸 삼각형에 위에서 쏜 선) */
 /* 단면: z0 평면과 몸 삼각형이 만나는 점들 → 깔창 윗면 위 발 가운데를 중심으로 각도별 최대 반지름(위·옆 다 따라감), 부드럽게 */
 const prof=z0=>{const pts=[];for(let k=0;k<TR.length;k+=3){const V=[TR[k],TR[k+1],TR[k+2]];for(let e=0;e<3;e++){const a=V[e],b=V[(e+1)%3],za=LP[a+2],zb=LP[b+2];if((za-z0)*(zb-z0)>0||za===zb)continue;const t=(z0-za)/(zb-za);pts.push([LP[a]+(LP[b]-LP[a])*t-CX,LP[a+1]+(LP[b+1]-LP[a+1])*t]);}}
  if(pts.length<6)return null;let xc=0;for(const q of pts)xc+=q[0]/pts.length;const NA=44,R=new Float32Array(NA);for(const q of pts){const dx=q[0]-xc,dy=q[1]-H;if(dy<-.002)continue;const f=Math.atan2(Math.max(dy,0),dx)/Math.PI;const b=Math.min(NA-1,Math.max(0,Math.round(f*(NA-1))));const r=Math.hypot(dx,dy);if(r>R[b])R[b]=r;}
  for(let it=0;it<4;it++)for(let b=0;b<NA;b++)if(!R[b])R[b]=Math.max(R[Math.max(0,b-1)],R[Math.min(NA-1,b+1)]);let S=R;for(let it=0;it<2;it++){/* v364 2번만: 많이 다듬으면 평평한 발등 위 띠가 둥글게 솟는다 */const T=new Float32Array(NA);for(let b=0;b<NA;b++)T[b]=Math.max(S[b]*.995,(S[Math.max(0,b-1)]+2*S[b]+S[Math.min(NA-1,b+1)])/4);S=T;}return{xc,S,NA};};
 const STR=SD?[[.206,.016],[.167,.015]]/* v373 발목 앞에서 떨어지게 앞으로 */:[[.172,.025]];/* v368 샌들: 넓은 앞 띠 + 발등 띠(버클) *//* v366 긴 발에 맞춰 앞으로 *//* v360 슬라이드: 넓은 띠 하나(뒤는 다리와 닿지 않는 데까지) *//* v349 뒤 띠를 앞으로(발목·다리와 간섭 없게) */
 const OW=(z,so=1)=>{let mx=-1,mn=1;for(let k=0;k<720;k++){const q=OL(k/720*Math.PI*2,so);if(Math.abs(q[1]-z)<.0025){mx=Math.max(mx,q[0]);mn=Math.min(mn,q[0]);}}return[mn,mx];};/* 깔창 테 폭 *//* [가운데 z, 반폭] */
 /* v368 띠(슬리퍼·샌들 공통): 바깥면 = 발보다 살짝 넓은 매끈한 아치(높이는 앞뒤 한 직선), 안쪽면 = 발 위 2.4mm로 발을 따라간다(그 사이가 띠 두께로 채워짐). 양 끝은 깔창 윗면에 묻히고 바깥면 아랫단은 깔창 외곽선에 맞춘다 */
 const BKL=[];for(let si=0;si<STR.length;si++){const[zc,hw]=STR[si],NZ=SD?8:10,NXs=20,C=NXs+3,T=SD?.0045:.0075,WSo=SD?1.03:1.045,IN=[],OU=[];let ok=true;
  const PRs=[];for(let r=0;r<=NZ;r++){const q=prof(zc-hw+2*hw*r/NZ);if(!q){ok=false;break;}PRs.push(q);}if(!ok)continue;
  const xc0=PRs.reduce((m,q)=>m+q.xc,0)/PRs.length,pts=q=>{const o=[];for(let b=0;b<q.NA;b++){const a=b/(q.NA-1)*Math.PI;o.push([q.xc+Math.cos(a)*q.S[b]-xc0,Math.sin(a)*q.S[b]]);}return o;};
  let aw0=0;for(const q of PRs)for(const[x,y]of pts(q))aw0=Math.max(aw0,Math.abs(x));
  /* v369 발에 가장 붙는 아치를 고른다(폭 여유·지수 후보 중 발과의 틈 넓이가 가장 작은 것) — 띠는 이 아치 위에 두께 일정 */
  const fit=(aw,PP)=>{const bm=PRs.map(q=>{let m=.005;for(const[x,y]of pts(q)){const u=Math.abs(x)/aw;if(u<.985)m=Math.max(m,y/Math.pow(1-Math.pow(u,PP),1/PP));}return m;});let gap=0;for(let r=0;r<PRs.length;r++){const P_=pts(PRs[r]);for(let b=4;b<P_.length-4;b++){const a=b/(P_.length-1)*Math.PI,ra=Math.pow(Math.pow(Math.abs(Math.cos(a))/aw,PP)+Math.pow(Math.abs(Math.sin(a))/bm[r],PP),-1/PP);gap+=Math.max(0,ra-Math.hypot(P_[b][0],P_[b][1]));}}return{bm,gap};};
  let best=null,aw=0,PP=2.3;for(const f of[1.01,1.03,1.05,1.07])for(const e of[2,2.3,2.7,3.2,4]){const R_=fit(aw0*f,e);if(!best||R_.gap<best.gap){best=R_;aw=aw0*f;PP=e;}}const bmin=best.bm;
  const Lb=k=>bmin[0]+(bmin[NZ]-bmin[0])*k/NZ;let up=0;for(let k=0;k<=NZ;k++)up=Math.max(up,bmin[k]-Lb(k));
  for(let r=0;r<=NZ;r++){const z=zc-hw+2*hw*r/NZ,bh=Lb(r)+up,q=PRs[r],[ww,wW]=OW(z,WSo),tz=Math.sqrt(Math.max(0,1-(2*r/NZ-1)**2)),bev=SD?.8+.2*Math.pow(tz,.5):.7+.3*Math.pow(tz,.5);
   const inn=[],out=[];for(let j=0;j<=NXs;j++){const f=.02+.96*j/NXs,a=f*Math.PI,c=Math.cos(a),sn=Math.sin(a),ra=Math.pow(Math.pow(Math.abs(c)/aw,PP)+Math.pow(Math.abs(sn)/bh,PP),-1/PP),b=f*(q.NA-1),b0=Math.floor(b),t=b-b0,rq0=q.S[b0]*(1-t)+q.S[Math.min(q.NA-1,b0+1)]*t,rq=ra,/* v369 두께 일정 */ri=rq+.0024,ro=ri+(ra+.0024+T-ri)*bev;inn.push([xc0+c*ri,H+sn*ri,c,sn]);out.push([xc0+c*ro,H+sn*ro]);}
   const dR=wW-out[0][0],dL=ww-out[NXs][0];for(let j=0;j<=NXs;j++){const w=(1-inn[j][3])**2,d=(inn[j][2]>0?dR:dL)*w;inn[j][0]+=d;out[j][0]+=d;}
   if(r===(NZ>>1))BKL[si]={inn,out};
   IN.push([[inn[0][0],H-.0015],...inn.map(q=>[q[0],q[1]]),[inn[NXs][0],H-.0015]].map(q=>[q[0],q[1],z]));
   OU.push([[out[0][0],H-.0015],...out,[out[NXs][0],H-.0015]].map(q=>[q[0],q[1],z]));}
  for(const sx of[1,-1]){const b=pos.length/3,G=(NZ+1)*C;for(const L of[OU,IN])for(let r=0;r<=NZ;r++)for(let j=0;j<C;j++){const p=L[r][j];pos.push(sx*(CX+p[0]),p[1],p[2]);part.push(4);}
   for(let r=0;r<NZ;r++){const L=OU[r],mx=(L[0][0]+L[C-1][0])/2;for(let j=0;j<C-1;j++){const a=b+r*C+j,p=L[j],ou=[sx*(p[0]-mx),p[1]-H,0];quad(a,a+1,a+C+1,a+C,ou);quad(G+a,G+a+1,G+a+C+1,G+a+C,[-ou[0],-ou[1],0]);}}
   for(let j=0;j<C-1;j++){const a=b+j,a2=b+NZ*C+j;quad(a,a+1,G+a+1,G+a,[0,0,-1]);quad(a2,a2+1,G+a2+1,G+a2,[0,0,1]);}
   for(let r=0;r<NZ;r++)for(const j of[0,C-1]){const a=b+r*C+j;quad(a,a+C,G+a+C,G+a,[0,-1,0]);}
   if(SD&&si===1){/* v368 버클: 발등 띠 바깥쪽 옆면에 띠면을 따라 붙은 사각 금속 틀(막대 4개) */const K=BKL[si],jb=5,o=K.out[jb],n=[K.inn[jb][2],K.inn[jb][3],0],U=[-n[1],n[0],0],V=[0,0,1],cen=[o[0]+n[0]*.0074,o[1]+n[1]*.0074,zc]/* 뒤꿈치 띠 끝 위에 */,hu=.0095+.0024,hv=.0055,bw=.0016,bt=.0012;/* v371 버클: 뒤꿈치 띠 너비를 가로지르는 틀(띠 방향으로는 얇게) */
    const box=(c0,su,sv)=>{const i0=idx.length,bb=pos.length/3;for(const d of[-1,1])for(const[u,v]of[[-1,-1],[1,-1],[1,1],[-1,1]]){const P_=[0,1,2].map(k=>c0[k]+U[k]*u*su+V[k]*v*sv+n[k]*d*bt);pos.push(sx*(CX+P_[0]),P_[1],P_[2]);part.push(2);}const F=[[0,1,2,3],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]];for(const f of F)idx.push(bb+f[0],bb+f[1],bb+f[2],bb+f[0],bb+f[2],bb+f[3]);orient(i0);};
    const at=(u,v)=>[0,1,2].map(k=>cen[k]+U[k]*u+V[k]*v);box(at(0,hv),hu,bw);box(at(0,-hv),hu,bw);box(at(hu,0),bw,hv+bw);box(at(-hu,0),bw,hv+bw);box(at(0,0),hu*.98,bw*.55);/* 가운데 핀(띠를 가로질러) */}}}
 if(SD){/* v368 뒤꿈치 띠: 발등 띠 옆 아래에서 출발해 발 둘레를 따라 뒤로 올라가며 발목 뒤를 감싼다(리본, 너비 1.3cm·두께 4.5mm) */const T=.0045,hw=.0095,NP=30,ps=.9,AX=[CX,0,.085],Fq=(x,y,z)=>FOOTF.F(x-FOOTF.FX,y-H,z),GRd=pp=>{const e=.0005,n=[Fq(pp[0]+e,pp[1],pp[2])-Fq(pp[0]-e,pp[1],pp[2]),Fq(pp[0],pp[1]+e,pp[2])-Fq(pp[0],pp[1]-e,pp[2]),Fq(pp[0],pp[1],pp[2]+e)-Fq(pp[0],pp[1],pp[2]-e)],l=Math.hypot(...n)||1;return n.map(x=>x/l);};
  const K=BKL[1];let ps2=ps,yE=H+.014,bump=0;if(K){const o=K.out[5];ps2=Math.atan2(o[0],.167-AX[2])-.12;/* 끝이 버클을 지나 앞으로 조금 더 */yE=o[1];bump=Math.max(0,Fq(CX+o[0],o[1],.167)-.0024);}/* v370 양 끝은 발등 띠 겉면 위로 올라타 버클 밑으로 들어간다 *//* v369 뒤꿈치 띠 양 끝 = 발등 띠 옆 버클 높이 */
  const PT=[];for(let k=0;k<=NP;k++){const ph=ps2+(2*Math.PI-2*ps2)*k/NP,s2=Math.sin(Math.PI*k/NP)**2,y=yE+(Math.max(yE+.008,.082)-yE)*s2,/* 긴바지 밑단 아래에 들도록 낮게 */d=[Math.sin(ph),0,Math.cos(ph)],ke=Math.min(1,k/5),we=1-ke*ke*(3-2*ke),lv=.0024+(bump+.0006)*we-(k>NP-5?.0006*(k-NP+5)/5:0);/* v372 버클 쪽(k=0)만 발등 띠 위로 올라타고, 반대쪽 끝은 발등 띠 밑으로 그대로 들어간다 */let lo=0,hi=.2;for(let it=0;it<36;it++){const m=(lo+hi)/2;Fq(AX[0]+d[0]*m,y,AX[2]+d[2]*m)<lv?lo=m:hi=m;}PT.push([AX[0]+d[0]*lo,y,AX[2]+d[2]*lo]);}
  const RI=[],RO=[];for(let k=0;k<=NP;k++){const p=PT[k],n=GRd(p),a=PT[Math.max(0,k-1)],c=PT[Math.min(NP,k+1)],tg=[c[0]-a[0],c[1]-a[1],c[2]-a[2]];let w=[n[1]*tg[2]-n[2]*tg[1],n[2]*tg[0]-n[0]*tg[2],n[0]*tg[1]-n[1]*tg[0]];const l=Math.hypot(...w)||1;w=w.map(x=>x/l);if(w[1]<0)w=w.map(x=>-x);for(const sg of[-1,1]){RI.push([0,1,2].map(r=>p[r]+w[r]*hw*sg));RO.push([0,1,2].map(r=>p[r]+w[r]*hw*sg+n[r]*T));}}
  for(const sx of[1,-1]){const b=pos.length/3,G=RI.length;for(const L of[RO,RI])for(const p of L){pos.push(sx*p[0],p[1],p[2]);part.push(4);}
   for(let k=0;k<NP;k++){const a=b+2*k,pm=PT[k],ou=[sx*(pm[0]-CX),0,pm[2]-AX[2]];quad(a,a+1,a+3,a+2,ou);quad(G+a,G+a+1,G+a+3,G+a+2,ou.map(x=>-x));quad(a,a+2,G+a+2,G+a,[0,-1,0]);quad(a+1,a+3,G+a+3,G+a+1,[0,1,0]);}
   for(const k of[0,NP]){const a=b+2*k,t0=k?[0,0,-1]:[0,0,1];quad(a,a+1,G+a+1,G+a,[sx*(k?1:1)*.0,0,k?-1:1].map((v,r)=>r===0?sx*(PT[k][0]-CX):v));}}}
 function orient(i0){const vs=new Set(idx.slice(i0));let m=[0,0,0];for(const v of vs)for(let q=0;q<3;q++)m[q]+=pos[v*3+q]/vs.size;for(let k=i0;k<idx.length;k+=3){const a=idx[k],b=idx[k+1],c=idx[k+2],A_=P(a),B_=P(b),C_=P(c),u=[0,1,2].map(r=>B_[r]-A_[r]),w=[0,1,2].map(r=>C_[r]-A_[r]),n=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]],o=[0,1,2].map(r=>(A_[r]+B_[r]+C_[r])/3-m[r]);if(n[0]*o[0]+n[1]*o[1]+n[2]*o[2]<0){idx[k+1]=c;idx[k+2]=b;}}}
 const si=[],sw=[];for(let v=0;v<pos.length/3;v++){const x=pos[v*3],y=pos[v*3+1],z=pos[v*3+2];let bi=0,bd=1e9;for(let i=0;i<LP.length;i+=3){if(BP[i+1]>.2)continue;const d=(LP[i]-x)**2+(LP[i+1]-y)**2+(LP[i+2]-z)**2;if(d<bd){bd=d;bi=i/3;}}for(let q=0;q<4;q++){si.push(SI[bi*4+q]);sw.push(SW[bi*4+q]);}}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('part',new THREE.Float32BufferAttribute(part,1));g.setAttribute('skinIndex',new THREE.Uint16BufferAttribute(si,4));g.setAttribute('skinWeight',new THREE.Float32BufferAttribute(sw,4));g.setIndex(idx);g.computeVertexNormals();g.userData.nShoe=pos.length/3;return g;};
/* 신발 재질: 쉬는 자세 위치로 칠한다(밑창 옆벽·가는 줄·회색 테, 앞코 고무 U, 발목 패딩, 뒤꿈치 라벨). part 1 = 끈(흰), 2 = 끈구멍(회색) */
const SHOE_FS="vec2 fl=vec2(abs(vRp.x)-.0945,vRp.z-.1115);vec3 W=vec3(.96,.95,.93),sh=uSh,dk=mix(sh,vec3(.06),.55),G=vec3(.74,.73,.71);float ax=abs(fl.x),y=vRp.y;vec3 bc=sh;"
 +"if(vPart>1.75)bc=G;else if(vPart>.5){float tw=(vPart-1.)/.45;bc=W*(.84+.16*tw);}else{"
 +"if(y<.028){bc=W;if(y<.0045)bc=G;if(y>.0185&&y<.0215)bc=dk;}"
 +"else{float cap=fl.y-(.087-ax*ax*2.2);if(cap>0.&&y<.07){bc=W;if(cap<.003)bc=mix(W,G,.8);}"
 +"if(y>.083)bc=mix(sh,vec3(1.),.16);if(y>.0938)bc=vec3(.9,.9,.89);/* 양말 */"
 +"if(fl.y<-.09&&ax<.013&&y<.05)bc=W;"
 +"}}";
/* 운동화(ss) 칠: 흰 가죽 갑피 + 흰 고무 쉘토(조개처럼 퍼지는 골, 실제로 2mm 올라온 조각) + 색 새들 띠·힐 탭(고른 색, 박음질) + 흰 컵솔. 상표 요소 없음 */
const SHOE_FS_SS="vec2 fl=vec2(abs(vRp.x)-.0945,vRp.z-.1115);vec3 W=vec3(.96,.95,.93),up=uSh,LW=vec3(.95,.945,.93);float ax=abs(fl.x),y=vRp.y,th=atan(fl.x,fl.y),Lm=dot(up,vec3(.3,.59,.11));vec3 ink=Lm>.55?up*.62:mix(up,vec3(1.),.35),hl=up*(Lm>.55?.9:1.2),wi=mix(LW,up,.5);vec3 bc=up;/* v342: 갑피 전체가 고른 색, 새들 띠·힐 탭은 흰색 */"
 +"float tp=fl.y-(.084-ax*ax*2.6),sc=.018+(y-.04)*.25,sd=abs(fl.y-sc)-.017;bool sad=y>.038&&fl.y<.06;"
 +"vec2 tq=abs(vec2(ax,y-.0755))-vec2(.0095,.019);float tab=max(length(max(tq,0.))+min(max(tq.x,tq.y),0.)-.0035,fl.y+.05);/* 힐 탭: 모서리 둥근 판 */"
 +"float hz=-.034-(y-.04)*.75,dC=max(fl.y-hz,y-.083);/* 뒤꿈치 카운터 */"
 +"float dS=-tp,dD=sad?max(max(sd,-(fl.y+.02)),y>.07?.03-ax:-1.):1.,dB=y>.05?tab:1.,dO=min(min(dS,dC),min(dD,dB));"
 +"if(vPart>3.5){if(dO>0.)discard;if(dS<0.){bc=W;float rb=fract(th*26.);if(tp>.004&&rb<.16)bc=W*.8;if(dS>-.0012)bc=W*1.02;}"
 +"else if(dB<0.||dD<0.){float dd=dB<0.?dB:dD;bc=LW;if(dd>-.0008)bc=LW*1.02;if(abs(dd+.0024)<.0005&&fract(th*46.+y*120.)<.55)bc=wi;if(dB<0.&&dB<-.0045&&abs(dB+.0052)<.0004)bc=LW*.84;/* 탭 안쪽 눌린 테 */}"
 +"else{bc=up;if(dC>-.0008)bc=up*(Lm>.55?.95:1.15);if(abs(dC+.0024)<.0005&&fract(th*46.+y*120.)<.55)bc=ink;}}"
 +"else if(vPart>2.5){bc=up*.97;vec2 lq=abs(vec2(ax,y-.1015))-vec2(.0105,.0055);float ld=length(max(lq,0.))+min(max(lq.x,lq.y),0.)-.0015;if(ld<0.)bc=LW;if(ld<-.0012&&ld>-.0019)bc=wi;/* 혀 꼬리표: 둥근 사각 + 박음질 테(무지) */}"
 +"else if(vPart>1.75)bc=LW*.55;else if(vPart>.5){float tw=(vPart-1.)/.45;bc=W*(.82+.18*tw);}else{"
 +"if(y<.04){bc=W;if(y<.004)bc=W*.84;if(y>.0285&&y<.0298)bc=W*.8;}"
 +"else{if(dO>0.&&dO<.0018)bc=up*.72;/* 조각 밑 그늘 */"
 +"if(vPart>.1){float rib=.5+.5*cos(th*88.);bc=mix(vec3(.84,.84,.83),vec3(.93,.93,.92),rib);if(y>.1018)bc=vec3(.95,.95,.94);/* 양말: 세로 골 + 접힌 시보리 */}"
 +"else if(y>.087){bc=up*.9;if(fl.y<-.05&&ax<.0125){bc=LW*.94;if(abs(ax-.0095)<.0005&&fract(y*150.)<.55)bc=wi;}/* 패딩 입구 · 탭이 입구를 넘어감 */}}}";
/* 청키(ch) 칠: 3단 아웃솔(바닥 회색 트레드 · 흰 단 · 크림 단, 홈), 갑피는 회색 메시 바탕에 흰 가죽 앞코·뒤꿈치 조각, 옆 색 조각, 끈 띠. 상표 요소 없음 */
const SHOE_FS_CH="vec2 fl=vec2(abs(vRp.x)-.0945,vRp.z-.1115);vec3 W=vec3(.96,.95,.93),up=uSh,LW=vec3(.95,.945,.93),MG=vec3(.76,.76,.75);float ax=abs(fl.x),y=vRp.y,th=atan(fl.x,fl.y),Lm=dot(up,vec3(.3,.59,.11));vec3 ink=Lm>.55?up*.62:mix(up,vec3(1.),.35),hl=up*(Lm>.55?.9:1.2),wi=mix(LW,up,.5);vec3 bc=up*.9;/* v342: 갑피(메시·조각)는 고른 색, 사선 띠·힐 탭은 흰색 */"
 +"float yu=y-.054,dT=(.079-.62*ax)-fl.y,dQ=max(fl.y-(.034-yu*1.15),y-.088),dA=max(abs(fl.y-(.004-yu*1.5))-.0125,max(y-.084,.058-y)),dC=max(fl.y-(-.038-yu*.45),y-.091),es=max(.019-ax,ax-.04),dE=(fl.y>.02&&y>.07)?max(es,fl.y-(.09-max(0.,ax-.019)*.8)):1.;"
 +"vec2 tq=abs(vec2(ax,y-.08))-vec2(.011,.013);float dB=y>.06?max(length(max(tq,0.))+min(max(tq.x,tq.y),0.)-.004,fl.y+.05):1.,dO=min(min(min(dT,dQ),min(dA,dC)),min(dE,dB));"
 +"if(vPart>3.5){if(dO>0.)discard;float dd;int pn;if(dB<0.){dd=dB;pn=5;}else if(dA<0.&&dQ<0.){dd=dA;pn=4;}else if(dC<0.){dd=dC;pn=3;}else if(dQ<0.){dd=dQ;pn=2;}else if(dT<0.){dd=dT;pn=1;}else{dd=dE;pn=0;}"
 +"if(pn>=4)bc=LW;else if(pn==3)bc=up*.95;else if(pn==2)bc=up;else bc=up*(Lm>.55?1.02:1.1);if(dd>-.0009)bc*=pn>=4?1.02:(Lm>.55?.95:1.15);"
 +"if(abs(dd+.0025)<.0005&&fract(th*46.+y*120.)<.55)bc=pn>=4?wi:ink;"
 +"if((pn<4&&dA>0.&&dA<.0016&&dQ<0.)||(pn<3&&dC>0.&&dC<.0016)||(pn<5&&dB>0.&&dB<.0016))bc*=.8;/* 위 조각이 아래 조각에 지는 그늘 */"
 +"if(pn==1&&dT<-.004&&y>.068){vec2 q=vec2(fl.x,fl.y)/.005;q.x+=.5*mod(floor(q.y),2.);if(length(fract(q)-.5)<.18)bc*=.82;}/* 앞코 숨구멍 */}"
 +"else if(vPart>2.5){bc=up*.95;vec2 lq=abs(vec2(ax,y-.104))-vec2(.0105,.0055);float ld=length(max(lq,0.))+min(max(lq.x,lq.y),0.)-.0015;if(ld<0.)bc=LW;if(ld<-.0012&&ld>-.0019)bc=wi;}"
 +"else if(vPart>1.75)bc=MG*.6;else if(vPart>.5){float tw=(vPart-1.)/.45;bc=LW*(.82+.18*tw);}else{"
 +"float cz=fl.y/max(length(fl),1e-4),cp=max(0.,cz),cn=max(0.,-cz),rs=.008*cn*cn-.013*cp*cp+.0025*sin(acos(clamp(cz,-1.,1.))*3.)*(1.-abs(cz));"
 +"if((vPart>.02&&vPart<.1)||y<.0089){if(y<.0089){bc=vec3(.2,.205,.21);if(y<.0006){vec2 g=fract(vRp.xz/.011);if(g.x<.25||g.y<.25)bc*=.5;}/* 고무 밑창: 검회색, 밑면 네모 러그 격자 */}"
 +"else{bc=vec3(.95,.935,.9);float gc=.015+.017*pow(cn,1.3);float g1=gc+rs*(gc-.0093)/.0452,g2=gc+.0095+rs*(gc+.0095-.0093)/.0452;bc*=1.-.24*exp(-pow((y-g1)/.0017,2.))-.2*exp(-pow((y-g2)/.0015,2.));"
 +"if(cn>.62&&y>g1+.0022&&y<.045+rs*.8){bc=mix(vec3(.8,.86,.9),up,.35);if(fract(th*40.)<.3)bc*=.88;/* 뒤꿈치 투명 창: 두 홈 사이 */}}}"
 +"else{vec2 m=fract(vec2(th*80.,y*300.));if(m.x<.25||m.y<.25)bc*=.93;/* 메시 결 */if(dO>0.&&dO<.002)bc*=.7;/* 조각 밑 그늘 */"
 +"if(vPart>.1){float rib=.5+.5*cos(th*88.);bc=mix(vec3(.84,.84,.83),vec3(.93,.93,.92),rib);if(y>.1018)bc=vec3(.95,.95,.94);}else if(y>.09)bc=up*.92;/* 양말 · 두툼한 패딩 입구 */}}";
/* 옥스퍼드(ox) 칠: 거울처럼 광나는 가죽 한 색, 캡토(가로 이음+박음질+잔 구멍 줄), 앞판이 끈 날개를 덮는 이음, 닫힌 끈 매기, 짙은 가죽 밑창·굽 */
const SHOE_FS_OX="vec2 fl=vec2(abs(vRp.x)-.0945,vRp.z-.1115);vec3 up=uSh;float ax=abs(fl.x),y=vRp.y,th=atan(fl.x,fl.y),Lm=dot(up,vec3(.3,.59,.11));vec3 dk=up*.5,ink=Lm>.45?up*.62:mix(up,vec3(1.),.28),bc=up;"
 +"float dC=(.093+ax*ax*1.2)-fl.y;/* 캡토: 앞코를 가로지르는 이음(살짝 휨) */float vf=.034+.05*smoothstep(.058,.084,y)*(1.-smoothstep(.03,.06,ax));float dV=max(vf-fl.y,-dC-.0001);/* 앞판(끈 날개를 덮음) */if(y>.07&&fl.y>.02&&fl.y<.09&&ax<.03)dV=max(dV,-1.);float dO=min(dC,dV);"
 +"if(vPart>3.5){if(dO>0.)discard;bc=up;float dd=dC<0.?dC:dV;if(dd>-.0008)bc=up*(Lm>.45?1.05:1.25);if(abs(dd+.0021)<.0004&&fract(th*60.+y*160.)<.55)bc=ink;if(dC<0.&&abs(dC+.0042)<.0007){float q=fract(fl.x*700.);if(q<.35)bc=dk;}/* 캡토 잔 구멍 줄 */}"
 +"else if(vPart>2.5){bc=up*.85;}"
 +"else if(vPart>1.75)bc=dk;else if(vPart>.5){float tw=(vPart-1.)/.45;bc=up*.55*(.8+.2*tw);}"
 +"else if(vPart>.15){float rib=.5+.5*cos(th*88.);bc=mix(vec3(.16,.17,.2),vec3(.24,.25,.28),rib);if(y>.1018)bc=vec3(.28,.29,.32);}"
 +"else if(vPart>.09){bc=dk;}"
 +"else if(vPart>.02){bc=mix(up,vec3(.08,.06,.05),.75);float cz=fl.y/max(length(fl),1e-4);float yt=.0125+.0105*clamp((-cz-.45)/.35,0.,1.);if(y>yt-.0028&&y<yt-.0018&&fract(th*60.)<.5)bc*=1.7;if(y<.002)bc*=.7;if(cz<-.45&&y<yt-.004&&fract(y*500.)<.15)bc*=.8;}"
 +"else{if(dO>0.&&dO<.0016)bc=up*.68;}";
/* 더비(db) 칠: 반들한 가죽 한 색, 끈 날개(쿼터)가 앞판 위에 얹힌 이음(솟은 조각+박음질), 뒤꿈치 세로 덧댐, 입구 테두리, 짙은 가죽 밑창·굽. 끈·혀는 같은 색 계열 */
const SHOE_FS_DB="vec2 fl=vec2(abs(vRp.x)-.0945,vRp.z-.1115);vec3 up=uSh;float ax=abs(fl.x),y=vRp.y,th=atan(fl.x,fl.y),Lm=dot(up,vec3(.3,.59,.11));vec3 dk=up*.55,ink=Lm>.45?up*.6:mix(up,vec3(1.),.3),bc=up;"
 +"float qf=.026+.056*smoothstep(.058,.084,y)*(1.-smoothstep(.036,.066,ax));float dQ=fl.y-qf;if(y>.068&&fl.y>.012)dQ=max(dQ,.013-ax);float dBk=max(ax-.007,fl.y+.075);float dO=min(dQ,dBk);/* 끈 날개·쿼터 · 뒤꿈치 세로 덧댐 */"
 +"if(vPart>3.5){if(dO>0.)discard;bc=up*.985;if(dO>-.0009)bc=up*(Lm>.45?1.06:1.18);if(abs(dO+.0023)<.00045&&fract(th*52.+y*150.)<.55)bc=ink;}"
 +"else if(vPart>2.5){bc=up*.9;}"
 +"else if(vPart>1.75)bc=up*.45;else if(vPart>.5){float tw=(vPart-1.)/.45;bc=up*.6*(.8+.2*tw);}"
 +"else if(vPart>.15){float rib=.5+.5*cos(th*88.);bc=mix(vec3(.2,.21,.24),vec3(.28,.29,.32),rib);if(y>.1018)bc=vec3(.32,.33,.36);/* 정장 양말: 짙은 색 */}"
 +"else if(vPart>.09){bc=dk;}"
 +"else if(vPart>.02){bc=mix(up,vec3(.12,.09,.07),.7);float cz=fl.y/max(length(fl),1e-4);float yt=.0125+.0105*clamp((-cz-.45)/.35,0.,1.);if(y>yt-.0028&&y<yt-.0018&&fract(th*60.)<.5)bc*=1.6;if(y<.002)bc*=.7;if(cz<-.45&&y<yt-.004&&fract(y*500.)<.15)bc*=.8;}"
 +"else{if(dO>0.&&dO<.0016)bc=up*.7;if(fl.y>.06&&y>.06){float sh=max(0.,1.-length(vec2(ax/.03,(fl.y-.095)/.03)));bc*=1.+.12*sh;}/* 조각 밑 그늘 · 앞코 광 */}";
/* 슬리퍼·샌들 칠 */
const SHOE_FS_SL="vec3 up=uSh;float y=vRp.y,Lm=dot(up,vec3(.3,.59,.11));vec3 bc=up;if(vPart>3.5){bc=up;float z=vRp.z,w=fwidth(z)*.8,st=0.;for(int i=-1;i<=1;i++){float d=abs(z-.172-float(i)*.0145)-.0043;st=max(st,1.-smoothstep(-w,w,d));}bc=mix(bc,vec3(.95,.95,.93),st);/* v360 삼선: 띠를 가로질러(안쪽→바깥쪽) 달리는 흰 줄 3개 */}else{bc=up;if(y<.006)bc=up*.82;/* v349 깔창·띠 한 덩어리 색 */if(y>.0215){vec2 g=fract(vRp.xz*vec2(180.,40.));if(g.y<.25)bc*=.93;/* 깔창 윗면 잔골 */}}";
const SHOE_FS_SD="vec3 up=uSh;float y=vRp.y,ax=abs(abs(vRp.x)-.0945);vec3 bc=up;if(vPart>3.5){bc=up;}else if(vPart>1.75){bc=vec3(.78,.77,.75);}else{if(y<.0095){bc=up*.32+vec3(.03);if(ax>.05&&fract(vRp.z*230.)<.45)bc*=.7;/* 톱니 겉창 */}else{bc=up*.86;if(y>.0196&&y<.021&&ax>.05)bc=up*.55;/* 윗테 박음질 선 */}}";
const SHK=z=>z.shoe==='ss'||z.shoe==='ch'||z.shoe==='db'||z.shoe==='ox'||z.shoe==='sl'||z.shoe==='sd'?z.shoe:z.shoe==='lf'?'ox':'sn';/* 예전 로퍼 저장은 옥스퍼드로 */
const shoeMat=c=>{const AF=c.kind==='ss',CH=c.kind==='ch',OX=c.kind==='ox'||c.kind==='lf',DB=c.kind==='db'||OX,SL=c.kind==='sl',SD=c.kind==='sd';const U={uSh:{value:col(c.shoe||'#2f3640')}},m=new THREE.MeshStandardMaterial({color:0xffffff,roughness:OX?.26:DB?.36:SD?.6:SL?.55:.75,metalness:OX?.04:0});/* v347 옥스퍼드는 은은한 광, 더비 반들 — 양말·끈·밑창은 아래에서 무광 */
 m.onBeforeCompile=sh=>{Object.assign(sh.uniforms,U);dqs(sh);sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\nattribute float part;varying float vPart;varying vec3 vRp;').replace('#include <begin_vertex>','#include <begin_vertex>\nvRp=position;vPart=part;');
  sh.fragmentShader=sh.fragmentShader.replace('#include <common>','#include <common>\nvarying float vPart;varying vec3 vRp;uniform vec3 uSh;').replace('vec4 diffuseColor = vec4( diffuse, opacity );',(SL?SHOE_FS_SL:SD?SHOE_FS_SD:OX?SHOE_FS_OX:DB?SHOE_FS_DB:CH?SHOE_FS_CH:AF?SHOE_FS_SS:SHOE_FS)+'vec4 diffuseColor=vec4(bc,opacity);').replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nif(vPart>.15&&vPart<1.75)roughnessFactor=.9;else if(vPart>.02&&vPart<.15)roughnessFactor=max(roughnessFactor,.6);/* 양말·끈은 무광, 밑창은 반무광 */').replace('#include <metalnessmap_fragment>','#include <metalnessmap_fragment>\nif(vPart>.02&&vPart<1.75)metalnessFactor=0.;'+(SD?'if(vPart>1.75&&vPart<2.5){metalnessFactor=.7;roughnessFactor=.35;}':'')+'');};
 m.customProgramCacheKey=()=>'chrS'+(c.kind||'sn');m.userData.U=U;return m;};
/* 옷 껍데기 모양(조합끼리 같은 모양은 한 벌) */
 const MG={};const meshGeo=(k,ns)=>{const mk=ns?k+'|n':k;if(MG[mk])return MG[mk];const M=PK.meshes[k],g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(ns?legTrim(P16(M.p)):overShoe(legTrim(P16(M.p))),3));/* v375 ns: 신발 입구 밀어내기(overShoe) 없이 — 맨발·슬리퍼·샌들용(밑단 앞이 튀어나오던 원인) */g.setAttribute('skinIndex',new THREE.Uint16BufferAttribute(Uint16Array.from(u8(M.j)),4));g.setAttribute('skinWeight',new THREE.BufferAttribute(W8(M.w),4));
  {/* v375 정강이 아래(높이 24cm 미만) 옷 점은 가장 가까운 몸 점의 뼈 가중치를 그대로 쓴다 — 밑단 일부가 엉덩이·반대 다리 뼈에 묶여 걸을 때 쐐기처럼 남던 것 */const CP=g.attributes.position.array,CI=g.attributes.skinIndex.array,CW=g.attributes.skinWeight.array,BPb=bodyG.attributes.position.array,BI=bodyG.attributes.skinIndex.array,BW=bodyG.attributes.skinWeight.array,L=[];for(let v=0;v<BPb.length/3;v++)if(BPb[v*3+1]<.3)L.push(v);
   for(let v=0;v<CP.length/3;v++){const y=CP[v*3+1];if(y>=.24)continue;const x=CP[v*3],z=CP[v*3+2];let bd=1e9,bv=-1;for(const u of L){if(BPb[u*3]*x<0)continue;const d=(BPb[u*3]-x)**2+(BPb[u*3+1]-y)**2+(BPb[u*3+2]-z)**2;if(d<bd){bd=d;bv=u;}}if(bv<0)continue;const w=y<.2?1:(.24-y)/.04;if(w>=1){for(let q=0;q<4;q++){CI[v*4+q]=BI[bv*4+q];CW[v*4+q]=BW[bv*4+q];}}}}
  const at=M.at||{};if(at.rp)g.setAttribute('rp',new THREE.BufferAttribute(P16(at.rp),3));if(at.armf)g.setAttribute('armf',new THREE.BufferAttribute(Float32Array.from(u8(at.armf),v=>v/255),1));for(const a of['dnk','dcf'])if(at[a])g.setAttribute(a,new THREE.BufferAttribute(D16(at[a],2),1));if(at.k)g.setAttribute('kk',new THREE.BufferAttribute(Float32Array.from(u8(at.k),v=>v/255),1));if(M.i)g.setIndex(new THREE.BufferAttribute(U16(M.i),1));g.computeVertexNormals();return MG[mk]=g;};
 /* 색 규칙(CC)·프린트 그림은 에디터 원문 그대로 */
 const ccOf=fit=>new Function('fit','PRINTS','return ('+PK.cc+')')(fit,PK.prints);
 const shade=new Function('THREE','return ('+PK.shade+')')(THREE),ART_CV={},ART_TX={};
 const artCv=(()=>{try{return new Function('THREE','ART_CV','shade','FONTS','fontReady','PRINTS','return ('+PK.artCv+')')(THREE,ART_CV,shade,PK.fonts,()=>true,PK.prints);}catch(e){console.warn('artCv',e);return null;}})();
 const artTex=(t,c,txt='')=>{const k=t+c+txt;if(ART_TX[k])return ART_TX[k];if(!artCv)return null;try{const tx=new THREE.CanvasTexture(artCv(t,c,txt));tx.anisotropy=4;return ART_TX[k]=tx;}catch(e){console.warn('art',e);return null;}};
 const col=h=>new THREE.Color(h||'#000');
 const uniOf=(kind,C,c,uWT)=>({uT:{value:col(kind?C.s:C.t)},uT2:{value:col((kind?C.s2:C.t2)||(kind?C.s:C.t))},uH:{value:new THREE.Vector4(kind?C.sM:C.tM,kind?.27:.53,kind?(PK.PLEN[c.plen]??.162)+.003:.256,C.roll?1:0)},uFl:{value:(kind?C.sF:C.tF)?1:0},uTm:{value:0},uSc:{value:col(c.stc||'#b39a74')},uFr:{value:C.front?1:0},
  uSl:{value:col(C.sl||C.t)},uTr:{value:col(C.trim)},uSt:{value:col(C.st)},uLn:{value:col(C.sline)},uA:{value:new THREE.Vector2(PK.ARMA[0],PK.ARMA[1])},uD:{value:new THREE.Vector2(PK.ARMD[0],PK.ARMD[1])},uF:{value:new THREE.Vector4(C.sl?1:0,C.yoke?1:0,C.trim?1:0,C.st?1:0)},
  uG:{value:new THREE.Vector4(kind?(C.sline?1:0):0,!kind&&C.art?1:0,kind,C.denim?1:0)},uP:{value:new THREE.Vector4(...(C.pp||[0,0,.1,0]))},uArt:{value:!kind&&C.art?artTex(C.art,C.pcol,C.ptxt||''):null},uK:{value:new THREE.Vector4(kind?0:C.tfr||0,kind?0:C.tpk||0,kind?0:C.ncut||0,kind?0:C.vneck||0)},uKc:{value:col(C.tbtn)},
  uQ:{value:kind?(C.ptx||0):0},uWB:{value:kind?(C.wb||0):0},uCB:{value:kind?(C.cuffb||0):0},uTR:{value:kind?(C.tri||0):0},uWT:{value:uWT}});
 const clothMat=(kind,M,C,c)=>{const U=uniOf(kind,C,c,M.uWT||0),S=PK['sh'+kind],m=new THREE.MeshStandardMaterial({color:col(kind?C.s:C.t),roughness:kind&&C.ptx===6?.6:kind&&C.ptx===7?.38:.85,metalness:0,side:THREE.DoubleSide});
  m.onBeforeCompile=sh=>{Object.assign(sh.uniforms,U);dqs(sh);if(!S)return;sh.vertexShader=sh.vertexShader.replace('#include <common>',S.vc).replace('#include <begin_vertex>',S.vb);sh.fragmentShader=sh.fragmentShader.replace('#include <common>',S.fc).replace('vec4 diffuseColor = vec4( diffuse, opacity );',S.fd);};
  m.customProgramCacheKey=()=>'chr'+kind;m.userData.U=U;return m;};
 /* 셔츠 덧파츠(깃·받침·덧단·롤업)·단추: 단색 + 면 방향 음영(kk, 에디터에서 구운 값) */
 const partMat=(h,kk,rough)=>{const m=new THREE.MeshStandardMaterial({color:col(h),roughness:rough||.85,metalness:0,side:THREE.DoubleSide});m.onBeforeCompile=sh=>{dqs(sh);if(!kk)return;sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\nattribute float kk;varying float vK;').replace('#include <begin_vertex>','#include <begin_vertex>\nvK=kk;');sh.fragmentShader=sh.fragmentShader.replace('#include <common>','#include <common>\nvarying float vK;').replace('vec4 diffuseColor = vec4( diffuse, opacity );','vec4 diffuseColor = vec4( diffuse*vK, opacity );');};m.customProgramCacheKey=()=>'chrP'+(kk?1:0);return m;};
 /* 몸 재질: 살색 + 신발(쉬는 자세 높이로 칠함: 밑창·신발·양말 띠, 에디터 gShoe와 같은 높이) */
 const SKIN=col(PK.skinCol);
 /* v335: 옛 슬립온(몸에 칠한 신발) 삭제 — 신발은 스니커즈 메시(shoeGeo)만 */const bodyMat=c=>{const m=new THREE.MeshStandardMaterial({color:SKIN,roughness:.8,metalness:0});m.onBeforeCompile=sh=>dqs(sh);
  m.customProgramCacheKey=()=>'chrB';m.userData.U={};return m;};
 /* 얼굴 판(새 머리에 맞춘 에디터 얼굴 격자) */
 const FG=new THREE.BufferGeometry();FG.setAttribute('position',new THREE.BufferAttribute(P16(PK.face.v),3));FG.setAttribute('normal',new THREE.BufferAttribute(N8(PK.face.n),3));FG.setAttribute('uv',new THREE.BufferAttribute(D16(PK.face.uv,1),2));FG.setIndex(new THREE.BufferAttribute(U16(PK.face.f),1));
 const HO=PK.bones.find(b=>b.n==='head').o,HM=new THREE.Matrix4().makeTranslation(-HO[0],-HO[1],-HO[2]);/* 머리뼈 밑에 붙일 것(헤어·얼굴)은 몸 좌표에서 머리 축점만큼 옮겨 붙인다 */
 /* 틀: 뼈 + 몸(뼈대 메시). SkeletonUtils.clone으로 주민마다 복제한다 */
 const tpl=()=>{const root=new THREE.Group(),L=mkBones(),sk=new THREE.Skeleton(L,IV.map(m=>m.clone())),body=new THREE.SkinnedMesh(bodyG,bodyMat({}));body.name='chrBody';root.add(L[0]);root.add(body);body.bind(sk,new THREE.Matrix4());body.frustumCulled=false;body.receiveShadow=true;body.userData.keep=1;return root;};
 const UI=PK.ui,TOPS=['없음',...UI.TOP_ITEMS.map(x=>x.k)],BOTS=['없음',...UI.BOT_ITEMS.map(x=>x.k)];
 /* 하의 색 원(색 표기 #hex|d 데님·|c 카모·|m 흑백 카모 → 소재·무늬까지 정해진다): 에디터 botCol과 같다 */
 const botCol=(c,t)=>{const it=UI.BOT_ITEMS.find(x=>x.k===c.bitem)||UI.BOT_ITEMS[2],[h,k]=String(t).split('|');c.pcur=t;c.pant=h;c.pantM='단색';if(k==='d'){c.pmat='데님';c.ptex='없음';}else if(k==='c'||k==='m'){c.pmat='면';c.ptex=k==='m'?'흑백':'카모';}else{c.pmat='면';c.ptex=it.c.ptex==='없음'?'면':it.c.ptex;}};
 const botCols=c=>UI.BOT_COLS[c.bitem]||UI.BOT_COLS['반바지'];
 const setTop=(z,k)=>{z.top=k;if(k==='없음')return;const it=UI.TOP_ITEMS.find(x=>x.k===k);z.c.titem=k;Object.assign(z.c,{tsl:'반팔',tcol:'없음',tfront:'없음',tpock:'없음'},it.c);if(k==='셔츠'){z.c.pat='무지';z.c.art='없음';}};
 const setBot=(z,k)=>{z.bot=k;if(k==='없음')return;const it=UI.BOT_ITEMS.find(x=>x.k===k);z.c.bitem=k;Object.assign(z.c,it.c);botCol(z.c,botCols(z.c)[0]);};
 /* 무작위 코디: 아이템·정해진 컬러웨이 안에서 */
 const rand=(R=Math.random)=>{const pk=a=>a[Math.floor(R()*a.length)],z={c:JSON.parse(JSON.stringify(UI.CUS0)),top:'반팔티',bot:'반바지',shoe:true};const cs=UI.PAST.map(x=>x[1]);
  setTop(z,pk(['반팔티','반팔티','반팔티','긴팔티','민소매',...(UI.TOP_ITEMS.some(x=>x.k==='셔츠')?['셔츠']:[])]));z.c.body=pk(UI.TOP_COLS);z.c.bodyM='단색';do{z.c.acc=pk(UI.TOP_COLS);}while(z.c.acc===z.c.body);z.c.pat=z.top==='셔츠'?'무지':pk(['무지','무지','무지','투톤','줄무늬','래글런']);
  z.c.art=z.top==='셔츠'?'없음':pk(['없음','없음','없음',...UI.TOP_ITEMS.length?PK.prints.filter(n=>n!=='문자'&&!(PK.printHide||[]).includes(n)):[]]);z.c.ppos=pk(['앞 가운데','앞 가운데','오른쪽 가슴']);z.c.psz=pk([.7,1,1.2]);do{z.c.pcol=pk(cs);}while(z.c.pcol===z.c.body);
  setBot(z,pk(UI.BOT_ITEMS).k);botCol(z.c,pk(botCols(z.c)));z.c.shoe=pk(['#2f3640','#2f3640','#f2f0ea','#d9534f','#6b7078','#a3785a','#3d5a8a']);return z;};
 const monk=()=>{const z={c:JSON.parse(JSON.stringify(UI.CUS0)),top:'긴팔티',bot:'슬랙스',shoe:true};setTop(z,'긴팔티');z.c.body='#9a9ea6';z.c.bodyM='단색';z.c.pat='무지';z.c.art='없음';setBot(z,'슬랙스');botCol(z.c,'#7d7f84');z.c.shoe='#2b2d33';return z;};
 const keyOf=z=>(z.top||'없음')+'/'+(z.bot||'없음');
 /* 옷 입히기: 틀을 복제한 주민(root)에 조합 껍데기를 붙이고 몸 색인·재질을 바꾼다. 다시 부르면 옷을 갈아입는다 */
 const dress=(root,z)=>{const key=keyOf(z),O=PK.outfits[key];let body=null;root.traverse(m=>{if(m.name==='chrBody')body=m;});if(!body||!O)return;
  for(const m of root.userData.chrO||[]){m.removeFromParent();m.material.dispose();}if(body.material.userData.own)body.material.dispose();
  const zc=z.top==='셔츠'?Object.assign({},z.c,{pat:'무지',art:'없음'}):(PK.printHide||[]).includes(z.c.art)?Object.assign({},z.c,{art:'없음'}):z.c;/* 목록에서 뺀 프린트는 그리지 않음 *//* 셔츠는 무늬·프린트 없음 */const C=ccOf(O.fit)(zc),L=[];body.geometry=bodyGeo(key+(z.shoe===false?'':(z.shoe==='sl'||z.shoe==='sd')?'|o':'|s'));body.material=bodyMat({shoe:z.c.shoe,on:z.shoe!==false});body.material.userData.own=1;
  const OPN=z.shoe==='sl'||z.shoe==='sd';for(const k of O.m){const M=PK.meshes[k],kind=M.name==='티'?0:1,g=OPN?meshGeoO(k,z.shoe):z.shoe===false?meshGeoB(k):meshGeoC(k,SHK(z)),pj=/^파자마_/.test(M.name),bt=M.name==='단추',m=new THREE.SkinnedMesh(g,pj?partMat(C.t,!!g.attributes.kk):bt?partMat(z.c.tbtn||'#e9e4d8',!!g.attributes.kk,.55):clothMat(kind,M,C,zc));m.name='chrCloth';m.frustumCulled=false;m.receiveShadow=true;m.userData.keep=1;root.add(m);m.bind(body.skeleton,new THREE.Matrix4());L.push(m);}
  if(z.shoe!==false){const m=new THREE.SkinnedMesh(shoeGeo(SHK(z)),shoeMat({shoe:z.c.shoe,kind:SHK(z)}));m.name='chrShoe';m.receiveShadow=true;m.frustumCulled=false;m.userData.keep=1;root.add(m);m.bind(body.skeleton,new THREE.Matrix4());L.push(m);}
  root.userData.chrO=L;root.userData.chrZ=z;};
 return {PK,UI,TOPS,BOTS,tpl,dress,rand,monk,artCv,FG,HM,setTop,setBot,botCol,botCols,keyOf,SKIN};})();
