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
 const BIX={};/* 조합마다: 옷에 덮인 몸 면을 뺀 색인 */const bodyIdx=key=>{if(BIX[key])return BIX[key];const sk=/\|s$/.test(key),k0=key.replace(/\|s$/,''),o=PK.outfits[k0],h=o&&o.hide?u8(o.hide):null;if(!h&&!sk)return BIX[key]=bodyG.index;const P=bodyG.attributes.position.array,low=v=>P[v*3+1]<.096,L=[];for(let t=0;t<BD.nf;t++){if(h&&(h[t>>3]>>(t&7)&1))continue;const a=BI[t*3],b=BI[t*3+1],c=BI[t*3+2];if(sk&&((low(a)&&low(b)&&low(c))||P[a*3+1]<.088||P[b*3+1]<.088||P[c*3+1]<.088))continue;/* 신발 입구 밑으로 내려가는 면(발목 앞 쐐기 포함) *//* 신발 메시 밑에 든 발 면 */L.push(a,b,c);}return BIX[key]=new THREE.BufferAttribute(new Uint16Array(L),1);};
 const BGC={};const bodyGeo=key=>{if(BGC[key])return BGC[key];const g=new THREE.BufferGeometry();for(const k of['position','normal','skinIndex','skinWeight'])g.setAttribute(k,bodyG.attributes[k]);g.setIndex(bodyIdx(key));return BGC[key]=g;};
 /* v328 신발 메시: 몸 발에 칠하던 신발을 따로 만든 매끈한 사각형 메시로(발 면은 숨김). 한 발 = 둘레 NU × 길 NS 격자:
   바닥 테두리(캡슐) → 옆벽 수직 → 둥근 모서리 → (앞) 발목 앞~앞코 위 곧은 비탈 / (옆·뒤) 다리 둘레로 오므라듦 → 발목 입구 말림. 끈 2줄·끈구멍 4개는 같은 메시에 part 값으로 붙인다 */
let SHOEG=null;const shoeGeo=()=>{if(SHOEG)return SHOEG;const BP=bodyG.attributes.position.array,SI=bodyG.attributes.skinIndex.array,SW=bodyG.attributes.skinWeight.array;
 const CX=.0945,CZ=.1115,A=.0875,B=.1115,NE=2.5,LXA=.0815,LZA=.066,ZC=.078,YT=.089,YH=.158,ys=z=>.089-(z-.144)*(.022/.068),sp=(v,e)=>Math.sign(v)*Math.pow(Math.abs(v),e);
 const NU=44,pos=[],part=[],idx=[];
 /* v334 양말 띠: 다리 실제 단면(높이별·각도별 최대 반지름)에 붙인다 */const NB=48,legR=(y0)=>{const R=new Float32Array(NB);for(let i=0;i<BP.length;i+=3){const x=BP[i]-CX,y=BP[i+1],z=BP[i+2]-ZC;if(BP[i]<.004||Math.abs(y-y0)>.005)continue;const r=Math.hypot(x,z),b=((Math.round(Math.atan2(x,z)/(Math.PI*2)*NB)%NB)+NB)%NB;if(r>R[b]&&r<.12)R[b]=r;}for(let k=0;k<3;k++)for(let b=0;b<NB;b++)if(!R[b])R[b]=Math.max(R[(b+1)%NB],R[(b+NB-1)%NB]);let S=R;for(let it=0;it<4;it++){const T=new Float32Array(NB);for(let b=0;b<NB;b++)T[b]=Math.max(S[b]*.9,(S[(b+NB-1)%NB]+2*S[b]+S[(b+1)%NB])/4);S=T;}return th=>{const f=((th/(Math.PI*2))*NB%NB+NB)%NB,b0=Math.floor(f),t=f-b0;return S[b0%NB]*(1-t)+S[(b0+1)%NB]*t;};},LR1=legR(.096),LR2=legR(.104);
 const pathPts=th=>{const sn=Math.sin(th),cs=Math.cos(th),P0=[A*(1+.05*Math.max(0,cs))*sp(sn,2/NE),CZ+(B+.01*Math.max(0,cs)**2)*sp(cs,2/NE)]/* v333 앞코 통을 넓고 길게 */,P2=[LXA*sn,ZC+(cs>0?LZA+.007:LZA)*cs]/* 앞쪽 입구는 다리 앞면(.144)보다 7mm 앞 */,w=Math.max(0,cs),h1=Math.min(YT,Math.max(.063,ys(P0[1]))),hc=.048*(1-w)+(h1-.005)*w,rr=Math.min(.03+.006*w,hc-.042),L=[];/* v334 밑창: 둥글게 부푼 고무(아래·위 모서리 둥글림), 갑피와는 부드러운 턱 */
  for(const[y,so]of[[0,.99],[.004,1.018],[.011,1.03],[.02,1.03],[.026,1.022],[.0295,1.006],[.033,1.0],[.038,1.0]])L.push([P0[0]*so,y,CZ+(P0[1]-CZ)*so]);for(let k=1;k<=3;k++){const yy=.038+(hc-rr-.038)*k/3;L.push([P0[0],yy,P0[1]]);}
  const dx=P2[0]-P0[0],dz=P2[1]-P0[1],dl=Math.hypot(dx,dz,YT-hc)||1,te=Math.min(.45,rr/dl),E=[P0[0]+dx*te,hc+(YT-hc)*te,P0[1]+dz*te];
  for(let k=1;k<=6;k++){const t=k/6,a=[P0[0],hc-rr,P0[1]],c=[P0[0],hc,P0[1]];L.push([0,1,2].map(q=>(1-t)*(1-t)*a[q]+2*(1-t)*t*c[q]+t*t*E[q]));}
  for(let k=1;k<=5;k++){const t=k/5;L.push([E[0]+(P2[0]-E[0])*t,E[1]+(YT-E[1])*t,E[2]+(P2[1]-E[2])*t]);}
  const nx=sn,nz=cs,yt=YT+.004;/* 로우탑(v333): 발목 입구 말림 */
  L.push([P2[0]+nx*.0015,yt,P2[1]+nz*.0015]);L.push([P2[0]-nx*.003,yt+.0005,P2[1]-nz*.003]);
  /* 양말(v334): 입구 안쪽에서 다리 둘레(+2mm)를 따라 1cm 올라가는 고른 띠, 위 끝은 안으로 접혀 내려감 */const g=.0032,Qa=(R,y,d)=>{const r=R(th)+g-d;return[r*sn,y,ZC+r*cs];};L.push(Qa(LR1,yt+.001,0));L.push(Qa(LR2,.1,0));L.push(Qa(LR2,.1035,.0012));L.push(Qa(LR2,.1,.0028));L.push(Qa(LR1,YT-.03,.004));{const q=Qa(LR1,YT-.03,.004);for(const f of[.5,0])L.push([q[0]*f,YT-.03,ZC+(q[2]-ZC)*f]);}/* 깔창 */
  return L;};
 const R0=[];for(let i=0;i<NU;i++)R0.push(pathPts(i/NU*Math.PI*2));const NS=R0[0].length;
 const mk=(sx)=>{const b=pos.length/3;
  for(let i=0;i<NU;i++)for(let k=0;k<NS;k++){const q=R0[i][k];pos.push(sx*(CX+q[0]),q[1],q[2]);part.push(0);}
  for(let i=0;i<NU;i++){const i2=(i+1)%NU;for(let k=0;k+1<NS;k++){const a=b+i*NS+k,c=b+i2*NS+k;if(sx<0)idx.push(a,a+1,c+1,a,c+1,c);else idx.push(a,c+1,a+1,a,c,c+1);}}
  /* 밑바닥: 바닥 테두리를 가운데로 오므린 고리 3개(마지막은 한 점) */
  let prev=[];for(let i=0;i<NU;i++)prev.push(b+i*NS);for(const f of[.66,.33,0]){const cur=[];for(let i=0;i<NU;i++){const q=R0[i][0];pos.push(sx*(CX+q[0]*f),0,CZ+(q[2]-CZ)*f);part.push(0);cur.push(pos.length/3-1);}
   for(let i=0;i<NU;i++){const i2=(i+1)%NU,a=prev[i],c=prev[i2],d=cur[i2],e=cur[i];if(sx<0)idx.push(a,c,d,a,d,e);else idx.push(a,d,c,a,e,d);}prev=cur;}};
 mk(1);mk(-1);const nShoe=pos.length/3,nIdx0=idx.length;
 const orient=(i0)=>{/* 볼록한 조각(끈·끈구멍): 조각 가운데에서 바깥을 보게 감기 방향을 맞춘다 */const vs=new Set(idx.slice(i0));let m=[0,0,0];for(const v of vs)for(let q=0;q<3;q++)m[q]+=pos[v*3+q]/vs.size;for(let k=i0;k<idx.length;k+=3){const a=idx[k]*3,b=idx[k+1]*3,c=idx[k+2]*3,u=[pos[b]-pos[a],pos[b+1]-pos[a+1],pos[b+2]-pos[a+2]],w=[pos[c]-pos[a],pos[c+1]-pos[a+1],pos[c+2]-pos[a+2]],n=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]],o=[(pos[a]+pos[b]+pos[c])/3-m[0],(pos[a+1]+pos[b+1]+pos[c+1])/3-m[1],(pos[a+2]+pos[b+2]+pos[c+2])/3-m[2]];if(n[0]*o[0]+n[1]*o[1]+n[2]*o[2]<0){const t=idx[k+1];idx[k+1]=idx[k+2];idx[k+2]=t;}}};
 /* 겉면 높이 재기(끈·끈구멍 얹기): 위에서 아래로 광선 */
 const T=idx.slice(),hAt=(x,z)=>{let best=-1;for(let k=0;k<T.length;k+=3){const a=T[k]*3,b=T[k+1]*3,c=T[k+2]*3,x1=pos[a],z1=pos[a+2],x2=pos[b],z2=pos[b+2],x3=pos[c],z3=pos[c+2],d=(z2-z3)*(x1-x3)+(x3-x2)*(z1-z3);if(Math.abs(d)<1e-12)continue;const l1=((z2-z3)*(x-x3)+(x3-x2)*(z-z3))/d,l2=((z3-z1)*(x-x3)+(x1-x3)*(z-z3))/d,l3=1-l1-l2;if(l1<-1e-4||l2<-1e-4||l3<-1e-4)continue;const y=l1*pos[a+1]+l2*pos[b+1]+l3*pos[c+1];if(y>best)best=y;}return best;};
 const nAt=(x,z)=>{const e=.002,hx=(hAt(x+e,z)-hAt(x-e,z))/(2*e),hz=(hAt(x,z+e)-hAt(x,z-e))/(2*e),l=Math.hypot(hx,1,hz);return [-hx/l,1/l,-hz/l];};
 /* 끈(v333): 도톰한 면 끈(둥근 단면, 꼬임 음영)이 끈구멍 3줄 사이를 지그재그(X)로 엇갈리고 맨 앞은 가로 한 줄. 위로 지나는 끈은 가운데에서 살짝 들림. 발등 겉면은 위→아래 광선 */
 const ray=(o,d)=>{let best=1e9,bn=null;for(let k=0;k<T.length;k+=3){const a=T[k]*3,b=T[k+1]*3,c=T[k+2]*3,e1=[pos[b]-pos[a],pos[b+1]-pos[a+1],pos[b+2]-pos[a+2]],e2=[pos[c]-pos[a],pos[c+1]-pos[a+1],pos[c+2]-pos[a+2]],p=[d[1]*e2[2]-d[2]*e2[1],d[2]*e2[0]-d[0]*e2[2],d[0]*e2[1]-d[1]*e2[0]],det=e1[0]*p[0]+e1[1]*p[1]+e1[2]*p[2];if(Math.abs(det)<1e-12)continue;const iv=1/det,tv=[o[0]-pos[a],o[1]-pos[a+1],o[2]-pos[a+2]],u=(tv[0]*p[0]+tv[1]*p[1]+tv[2]*p[2])*iv;if(u<0||u>1)continue;const q=[tv[1]*e1[2]-tv[2]*e1[1],tv[2]*e1[0]-tv[0]*e1[2],tv[0]*e1[1]-tv[1]*e1[0]],v=(d[0]*q[0]+d[1]*q[1]+d[2]*q[2])*iv;if(v<0||u+v>1)continue;const t=(e2[0]*q[0]+e2[1]*q[1]+e2[2]*q[2])*iv;if(t>0&&t<best){best=t;let n=[e1[1]*e2[2]-e1[2]*e2[1],e1[2]*e2[0]-e1[0]*e2[2],e1[0]*e2[1]-e1[1]*e2[0]];const l=Math.hypot(...n);n=n.map(x=>x/l);if(n[0]*d[0]+n[1]*d[1]+n[2]*d[2]>0)n=n.map(x=>-x);bn=n;}}return bn?{p:[o[0]+d[0]*best,o[1]+d[1]*best,o[2]+d[2]*best],n:bn}:null;};
 const LR=.0031,LNS=10,LSEG=14,EXX=.031,ROWS=[.19,.175,.16],srf=(x,z)=>ray([x,.3,z],[0,-1,0]);
 const tube=(sx,a,b,over)=>{/* a·b = [가로(발 가운데 기준), z]. 양 끝은 구멍 속으로 */const base=pos.length/3,len=Math.hypot(b[0]-a[0],b[1]-a[1]);
  for(let i=0;i<=LSEG;i++){const t=i/LSEG,xo=a[0]+(b[0]-a[0])*t,z=a[1]+(b[1]-a[1])*t,x=sx*(CX+xo),H=srf(x,z),n=H.n,e=Math.max(0,1-Math.min(t,1-t)/.12),lift=LR*.75+(over?.0022:0)*Math.sin(Math.PI*t)-e*e*.006,
    dir=[sx*(b[0]-a[0]),0,b[1]-a[1]];let d0=n[1]*dir[2]-n[2]*dir[1],d1=n[2]*dir[0]-n[0]*dir[2],d2=n[0]*dir[1]-n[1]*dir[0];const dl=Math.hypot(d0,d1,d2)||1;d0/=dl;d1/=dl;d2/=dl;/* 단면 가로 = 겉면 법선 × 진행 방향 */
    const c=[H.p[0]+n[0]*lift,H.p[1]+n[1]*lift,H.p[2]+n[2]*lift];
   for(let j=0;j<LNS;j++){const g=j/LNS*Math.PI*2,ca=Math.cos(g),sa=Math.sin(g);pos.push(c[0]+(d0*ca+n[0]*sa)*LR,c[1]+(d1*ca+n[1]*sa)*LR,c[2]+(d2*ca+n[2]*sa)*LR);part.push(1+.45*(.5+.5*Math.sin(g*2+t*len/.0045*Math.PI*2))*(1-e*.5));}}/* part 1~1.45: 꼬임 무늬 */
  const i0=idx.length;for(let i=0;i<LSEG;i++)for(let j=0;j<LNS;j++){const p0=base+i*LNS+j,p1=base+i*LNS+(j+1)%LNS,p2=p0+LNS,p3=p1+LNS;idx.push(p0,p2,p3,p0,p3,p1);}
  /* 감기 방향: 첫 고리 가운데에서 바깥을 보게 */const m=[0,0,0];for(let j=0;j<LNS;j++)for(let q=0;q<3;q++)m[q]+=pos[(base+j)*3+q]/LNS;const A_=idx[i0]*3,B_=idx[i0+1]*3,C_=idx[i0+2]*3,u=[pos[B_]-pos[A_],pos[B_+1]-pos[A_+1],pos[B_+2]-pos[A_+2]],w=[pos[C_]-pos[A_],pos[C_+1]-pos[A_+1],pos[C_+2]-pos[A_+2]],nn=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]],o=[pos[A_]-m[0],pos[A_+1]-m[1],pos[A_+2]-m[2]];if(nn[0]*o[0]+nn[1]*o[1]+nn[2]*o[2]<0)for(let k=i0;k<idx.length;k+=3){const tt=idx[k+1];idx[k+1]=idx[k+2];idx[k+2]=tt;}};
 for(const sx of[1,-1]){tube(sx,[-EXX,ROWS[0]],[EXX,ROWS[0]],false);for(let r=0;r+1<ROWS.length;r++){tube(sx,[-EXX,ROWS[r]],[EXX,ROWS[r+1]],true);tube(sx,[EXX,ROWS[r]],[-EXX,ROWS[r+1]],false);}}
 /* 끈구멍: 3줄 × 양쪽, 납작한 고리(토러스) */
 for(const sx of[1,-1])for(const zr of ROWS)for(const sd of[-1,1]){const x=sx*(CX+sd*EXX),H=srf(x,zr),n=H.n,t1=[1,0,0],t2=[n[1]*t1[2]-n[2]*t1[1],n[2]*t1[0]-n[0]*t1[2],n[0]*t1[1]-n[1]*t1[0]],b=pos.length/3,RA=.0046,RB=.0013,NA=12,NB=6;
  for(let i=0;i<NA;i++){const a=i/NA*Math.PI*2,ca=Math.cos(a),sa=Math.sin(a);for(let j=0;j<NB;j++){const bb=j/NB*Math.PI*2,rr=RA+RB*Math.cos(bb),hh=RB*Math.sin(bb)+RB*.4;pos.push(H.p[0]+(t1[0]*ca+t2[0]*sa)*rr+n[0]*hh,H.p[1]+(t1[1]*ca+t2[1]*sa)*rr+n[1]*hh,H.p[2]+(t1[2]*ca+t2[2]*sa)*rr+n[2]*hh);part.push(2);}}
  for(let i=0;i<NA;i++)for(let j=0;j<NB;j++){const a=b+i*NB+j,c=b+((i+1)%NA)*NB+j,d=b+i*NB+(j+1)%NB,e=b+((i+1)%NA)*NB+(j+1)%NB;idx.push(a,c,e,a,e,d);}}
 /* 뼈 가중치: 가장 가까운 몸 꼭짓점(발·다리) */
 const si=[],sw=[];for(let v=0;v<pos.length/3;v++){const x=pos[v*3],y=pos[v*3+1],z=pos[v*3+2];let bi=0,bd=1e9;for(let i=0;i<BP.length;i+=3){if(BP[i+1]>.2||(y>.092&&BP[i+1]<.096))continue;/* v334 입구·양말은 다리 꼭짓점만(발목 관절에서 띠가 꺾이지 않게) */const d=(BP[i]-x)**2+(BP[i+1]-y)**2+(BP[i+2]-z)**2;if(d<bd){bd=d;bi=i/3;}}for(let q=0;q<4;q++){si.push(SI[bi*4+q]);sw.push(SW[bi*4+q]);}}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('part',new THREE.Float32BufferAttribute(part,1));g.setAttribute('skinIndex',new THREE.Uint16BufferAttribute(si,4));g.setAttribute('skinWeight',new THREE.Float32BufferAttribute(sw,4));g.setIndex(idx);g.computeVertexNormals();g.userData.nShoe=nShoe;return SHOEG=g;};
/* 신발 재질: 쉬는 자세 위치로 칠한다(밑창 옆벽·가는 줄·회색 테, 앞코 고무 U, 발목 패딩, 뒤꿈치 라벨). part 1 = 끈(흰), 2 = 끈구멍(회색) */
const SHOE_FS="vec2 fl=vec2(abs(vRp.x)-.0945,vRp.z-.1115);vec3 W=vec3(.96,.95,.93),sh=uSh,dk=mix(sh,vec3(.06),.55),G=vec3(.74,.73,.71);float ax=abs(fl.x),y=vRp.y;vec3 bc=sh;"
 +"if(vPart>1.75)bc=G;else if(vPart>.5){float tw=(vPart-1.)/.45;bc=W*(.84+.16*tw);}else{"
 +"if(y<.028){bc=W;if(y<.0045)bc=G;if(y>.0185&&y<.0215)bc=dk;}"
 +"else{float cap=fl.y-(.087-ax*ax*2.2);if(cap>0.&&y<.07){bc=W;if(cap<.003)bc=mix(W,G,.8);}"
 +"if(y>.083)bc=mix(sh,vec3(1.),.16);if(y>.0938)bc=vec3(.9,.9,.89);/* 양말 */"
 +"if(fl.y<-.09&&ax<.013&&y<.05)bc=W;"
 +"}}";
const shoeMat=c=>{const U={uSh:{value:col(c.shoe||'#2f3640')}},m=new THREE.MeshStandardMaterial({color:0xffffff,roughness:.75,metalness:0});
 m.onBeforeCompile=sh=>{Object.assign(sh.uniforms,U);dqs(sh);sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\nattribute float part;varying float vPart;varying vec3 vRp;').replace('#include <begin_vertex>','#include <begin_vertex>\nvRp=position;vPart=part;');
  sh.fragmentShader=sh.fragmentShader.replace('#include <common>','#include <common>\nvarying float vPart;varying vec3 vRp;uniform vec3 uSh;').replace('vec4 diffuseColor = vec4( diffuse, opacity );',SHOE_FS+'vec4 diffuseColor=vec4(bc,opacity);');};
 m.customProgramCacheKey=()=>'chrS';m.userData.U=U;return m;};
/* 옷 껍데기 모양(조합끼리 같은 모양은 한 벌) */
 const MG={};const meshGeo=k=>{if(MG[k])return MG[k];const M=PK.meshes[k],g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(overShoe(legTrim(P16(M.p))),3));g.setAttribute('skinIndex',new THREE.Uint16BufferAttribute(Uint16Array.from(u8(M.j)),4));g.setAttribute('skinWeight',new THREE.BufferAttribute(W8(M.w),4));
  const at=M.at||{};if(at.rp)g.setAttribute('rp',new THREE.BufferAttribute(P16(at.rp),3));if(at.armf)g.setAttribute('armf',new THREE.BufferAttribute(Float32Array.from(u8(at.armf),v=>v/255),1));for(const a of['dnk','dcf'])if(at[a])g.setAttribute(a,new THREE.BufferAttribute(D16(at[a],2),1));if(at.k)g.setAttribute('kk',new THREE.BufferAttribute(Float32Array.from(u8(at.k),v=>v/255),1));if(M.i)g.setIndex(new THREE.BufferAttribute(U16(M.i),1));g.computeVertexNormals();return MG[k]=g;};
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
/* 조끼(2026-12-19, 따로 모델링): 옷 위에 덧입는 안전조끼. 몸통 단면(높이·방향별 반지름, 팔·머리 제외)을 재서 그 바깥에 격자로 짠다 — 바깥 겹과 안 겹(두께 12mm) + 밑단·목·진동 둘레의 마감 면.
   앞은 브이넥, 옆은 팔이 나오는 타원 진동(그 위로 어깨끈). 열마다 줄 높이를 진동·목선 곡선에 맞춰 끝선이 계단 없이 매끈하다. 상의는 몸보다 12mm까지 크므로 안 겹을 14mm 띄운다. 뼈 가중치는 가장 가까운 몸통 점에서 */
 let TSEC=null;const torsoSec=()=>{if(TSEC)return TSEC;const A=bodyG.attributes,P=A.position.array,SI=A.skinIndex.array,SW=A.skinWeight.array,nv=P.length/3,ZC=.095,NB=32,Y0=.24,DY=.02,NR=15,S=[],TV=[];for(let j=0;j<NR;j++)S.push(new Float32Array(NB));
  for(let v=0;v<nv;v++){const y=P[v*3+1];if(y<.22||y>.54)continue;let out=0;for(let k=0;k<4;k++)if(/arm|hand|head/.test(BN[SI[v*4+k]]||''))out+=SW[v*4+k];if(out>.5)continue;TV.push(v);const x=P[v*3],z=P[v*3+2]-ZC,r=Math.hypot(x,z),b=((Math.round(Math.atan2(x,z)/(Math.PI*2)*NB)%NB)+NB)%NB;for(let j=0;j<NR;j++)if(Math.abs(y-(Y0+j*DY))<.016&&r>S[j][b]&&r<.2)S[j][b]=r;}
  for(let j=0;j<NR;j++)for(let b=1;b<NB/2;b++){const m=Math.max(S[j][b],S[j][NB-b]);S[j][b]=S[j][NB-b]=m;}/* 좌우 대칭 */
  for(let b=0;b<NB;b++)for(let j=0;j<NR;j++){if(S[j][b])continue;let lo=-1,hi=-1;for(let k=j-1;k>=0;k--)if(S[k][b]){lo=k;break;}for(let k=j+1;k<NR;k++)if(S[k][b]){hi=k;break;}S[j][b]=lo>=0&&hi>=0?S[lo][b]+(S[hi][b]-S[lo][b])*(j-lo)/(hi-lo):lo>=0?S[lo][b]:hi>=0?S[hi][b]:.13;}/* 팔이 붙는 자리(빈 칸)는 위아래 줄로 메운다 */
  for(let it=0;it<2;it++)for(let j=0;j<NR;j++){const T=new Float32Array(NB);for(let b=0;b<NB;b++)T[b]=Math.max(S[j][b]*.97,(S[j][(b+NB-1)%NB]+2*S[j][b]+S[j][(b+1)%NB])/4);S[j]=T;}
  const Rf=(y,th)=>{const fj=Math.min(NR-1.001,Math.max(0,(y-Y0)/DY)),j=Math.floor(fj),tj=fj-j,fb=((th/(Math.PI*2))*NB%NB+NB)%NB,b=Math.floor(fb),tb=fb-b,q=(jj,bb)=>S[jj][bb%NB];return (q(j,b)*(1-tb)+q(j,b+1)*tb)*(1-tj)+(q(j+1,b)*(1-tb)+q(j+1,b+1)*tb)*tj;};
  return TSEC={Rf,TV,ZC};};
 let VESTP=null;const vestGeoP=()=>{if(VESTP)return VESTP;const {Rf,TV,ZC}=torsoSec(),A=bodyG.attributes,P=A.position.array,SI=A.skinIndex.array,SW=A.skinWeight.array;
  const NU=72,N1=9,N2=5,YH=.262,YT=.497,YC=.428,AW=.5,AH=.05,VN=.78,VY=.445,D=.014,TH=.012,NVR=N1+N2,pos=[],idx=[];
  const cut=th=>{const t=((th%(Math.PI*2))+Math.PI*2)%(Math.PI*2),da=Math.min(Math.abs(t-Math.PI/2),Math.abs(t-Math.PI*1.5)),h=da<AW?AH*Math.sqrt(1-(da/AW)**2):0,fr=Math.min(t,Math.PI*2-t),top=fr<VN?VY+(YT-VY)*Math.pow(fr/VN,1.25):YT;return [YC-h,YC+h,top,h>0];};
  const put=(th,y,d)=>{const r=Rf(y,th),g=(Rf(y+.006,th)-Rf(y-.006,th))/.012,L=Math.hypot(1,g),rr=r+d/L,yy=y-d*g/L*.6;pos.push(rr*Math.sin(th),yy,ZC+rr*Math.cos(th));};/* 면에 수직으로 띄운다(어깨처럼 누운 면에서도 두께 유지) */
  for(let l=0;l<2;l++)for(let u=0;u<NU;u++){const th=u/NU*Math.PI*2,[a0,a1,top]=cut(th),d=l?D:D+TH;for(let v=0;v<N1;v++)put(th,YH+(a0-YH)*v/(N1-1),d+(v===0&&!l?.003:0));for(let v=0;v<N2;v++)put(th,a1+(top-a1)*v/(N2-1),d);}
  const id=(l,u,v)=>(l*NU+((u%NU)+NU)%NU)*NVR+v,quad=(a,b,c,d)=>idx.push(a,b,c,a,c,d);
  for(let u=0;u<NU;u++){const hole=cut(u/NU*Math.PI*2)[3]||cut((u+1)/NU*Math.PI*2)[3];for(let v=0;v+1<NVR;v++){if(v===N1-1)continue;quad(id(0,u,v),id(0,u+1,v),id(0,u+1,v+1),id(0,u,v+1));quad(id(1,u,v),id(1,u,v+1),id(1,u+1,v+1),id(1,u+1,v));}
   quad(id(0,u,0),id(1,u,0),id(1,u+1,0),id(0,u+1,0));/* 밑단 */quad(id(0,u,NVR-1),id(0,u+1,NVR-1),id(1,u+1,NVR-1),id(1,u,NVR-1));/* 목·어깨 끝 */
   if(hole){quad(id(0,u,N1-1),id(0,u+1,N1-1),id(1,u+1,N1-1),id(1,u,N1-1));quad(id(0,u,N1),id(1,u,N1),id(1,u+1,N1),id(0,u+1,N1));}/* 진동 둘레 */
   else{quad(id(0,u,N1-1),id(0,u+1,N1-1),id(0,u+1,N1),id(0,u,N1));quad(id(1,u,N1-1),id(1,u,N1),id(1,u+1,N1),id(1,u+1,N1-1));}}
  const n=pos.length/3,si=new Uint16Array(n*4),sw=new Float32Array(n*4);for(let i=0;i<n;i++){let bv=TV[0],bd=1e9;for(const v of TV){const dx=P[v*3]-pos[i*3],dy=P[v*3+1]-pos[i*3+1],dz=P[v*3+2]-pos[i*3+2],d2=dx*dx+dy*dy*2+dz*dz;if(d2<bd){bd=d2;bv=v;}}for(let k=0;k<4;k++){si[i*4+k]=SI[bv*4+k];sw[i*4+k]=SW[bv*4+k];}}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('skinIndex',new THREE.BufferAttribute(si,4));g.setAttribute('skinWeight',new THREE.BufferAttribute(sw,4));g.setIndex(idx);g.computeVertexNormals();return VESTP=g;};
 /* 조끼 모양(2026-12-19 고침): 민소매 상의의 판(어깨·진동·목선이 이미 옷으로 다듬어진 모양)을 바깥으로 띄워 두 겹(두께 11mm)으로 만들고 열린 끝(목·진동·밑단)을 마감 면으로 잇는다. 민소매 판이 없으면 위의 단면 격자 조끼 */
 let VESTG=null;const vestGeo=()=>{if(VESTG)return VESTG;const ok=Object.keys(PK.outfits).find(k=>/^민소매\//.test(k)),mk=ok&&PK.outfits[ok].m.find(k=>PK.meshes[k].name==='티');if(!mk||!meshGeo(mk).index)return VESTG=vestGeoP();
  const g0=meshGeo(mk),P=g0.attributes.position.array,SI=g0.attributes.skinIndex.array,SW=g0.attributes.skinWeight.array,I0=g0.index.array,n=P.length/3,D=.012,TH=.011,ZC=.095;
  const wid=new Int32Array(n),wm=new Map();let nw=0;for(let v=0;v<n;v++){const k=Math.round(P[v*3]*4000)+','+Math.round(P[v*3+1]*4000)+','+Math.round(P[v*3+2]*4000);let w=wm.get(k);if(w===undefined){w=nw++;wm.set(k,w);}wid[v]=w;}
  /* 밑단 안쪽 접힘(아래를 보는 면)은 뺀다 — 띄우면 뒤집힌다 */const I=[],fn=(a,b,c)=>{const ux=P[b*3]-P[a*3],uy=P[b*3+1]-P[a*3+1],uz=P[b*3+2]-P[a*3+2],vx=P[c*3]-P[a*3],vy=P[c*3+1]-P[a*3+1],vz=P[c*3+2]-P[a*3+2],x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx,l=Math.hypot(x,y,z)||1;return [x/l,y/l,z/l];};
  for(let t=0;t<I0.length;t+=3){const a=I0[t],b=I0[t+1],c=I0[t+2],N_=fn(a,b,c),cx=(P[a*3]+P[b*3]+P[c*3])/3,cz=(P[a*3+2]+P[b*3+2]+P[c*3+2])/3-ZC,rl=Math.hypot(cx,cz)||1;if(N_[1]<-.75||(N_[0]*cx+N_[2]*cz)/rl<-.3)continue;I.push(a,b,c);}
  const WN=new Float32Array(nw*3);for(let t=0;t<I.length;t+=3){const N_=fn(I[t],I[t+1],I[t+2]);for(let k=0;k<3;k++){const w=wid[I[t+k]];WN[w*3]+=N_[0];WN[w*3+1]+=N_[1];WN[w*3+2]+=N_[2];}}
  const pos=new Float32Array(n*6),si=new Uint16Array(n*8),sw=new Float32Array(n*8);for(let v=0;v<n;v++){const w=wid[v],l=Math.hypot(WN[w*3],WN[w*3+1],WN[w*3+2])||1;for(let L=0;L<2;L++){const d=L?D:D+TH,o=(L*n+v)*3;for(let k=0;k<3;k++)pos[o+k]=P[v*3+k]+WN[w*3+k]/l*d;for(let k=0;k<4;k++){si[(L*n+v)*4+k]=SI[v*4+k];sw[(L*n+v)*4+k]=SW[v*4+k];}}}
  const idx=[],ec=new Map(),ek=(a,b)=>{const x=wid[a],y=wid[b];return x<y?x+'|'+y:y+'|'+x;};for(let t=0;t<I.length;t+=3)for(let k=0;k<3;k++){const e=ek(I[t+k],I[t+(k+1)%3]);ec.set(e,(ec.get(e)||0)+1);}
  for(let t=0;t<I.length;t+=3){const a=I[t],b=I[t+1],c=I[t+2];idx.push(a,b,c,n+a,n+c,n+b);for(let k=0;k<3;k++){const p=I[t+k],q=I[t+(k+1)%3];if(ec.get(ek(p,q))===1)idx.push(q,p,n+p,q,n+p,n+q);}}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.setAttribute('skinIndex',new THREE.BufferAttribute(si,4));g.setAttribute('skinWeight',new THREE.BufferAttribute(sw,4));g.setIndex(idx);g.computeVertexNormals();return VESTG=g;};

 const vestMat=h=>{const m=new THREE.MeshStandardMaterial({color:col(h),roughness:.7,metalness:0,side:THREE.DoubleSide});m.onBeforeCompile=sh=>{dqs(sh);sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vVR;').replace('#include <begin_vertex>','#include <begin_vertex>\nvVR=position;');
   sh.fragmentShader=sh.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vVR;').replace('vec4 diffuseColor = vec4( diffuse, opacity );','vec4 diffuseColor = vec4( diffuse, opacity );{float ax=abs(vVR.x),bd=step(.298,vVR.y)*step(vVR.y,.33),st=step(.33,vVR.y)*step(.066,ax)*step(ax,.098);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.9,.92,.94),max(bd,st));if(ax<.0035&&vVR.z>.1)diffuseColor.rgb*=.62;}');};m.customProgramCacheKey=()=>'chrV';return m;};
 const dress=(root,z)=>{const key=keyOf(z),O=PK.outfits[key];let body=null;root.traverse(m=>{if(m.name==='chrBody')body=m;});if(!body||!O)return;
  for(const m of root.userData.chrO||[]){m.removeFromParent();m.material.dispose();}if(body.material.userData.own)body.material.dispose();
  const zc=z.top==='셔츠'?Object.assign({},z.c,{pat:'무지',art:'없음'}):(PK.printHide||[]).includes(z.c.art)?Object.assign({},z.c,{art:'없음'}):z.c;/* 목록에서 뺀 프린트는 그리지 않음 *//* 셔츠는 무늬·프린트 없음 */const C=ccOf(O.fit)(zc),L=[];body.geometry=bodyGeo(key+(z.shoe!==false?'|s':''));body.material=bodyMat({shoe:z.c.shoe,on:z.shoe!==false});body.material.userData.own=1;
  for(const k of O.m){const M=PK.meshes[k],kind=M.name==='티'?0:1,g=meshGeo(k),pj=/^파자마_/.test(M.name),bt=M.name==='단추',m=new THREE.SkinnedMesh(g,pj?partMat(C.t,!!g.attributes.kk):bt?partMat(z.c.tbtn||'#e9e4d8',!!g.attributes.kk,.55):clothMat(kind,M,C,zc));m.name='chrCloth';m.frustumCulled=false;m.receiveShadow=true;m.userData.keep=1;root.add(m);m.bind(body.skeleton,new THREE.Matrix4());L.push(m);}
  if(z.vest&&z.vest!=='없음'){const m=new THREE.SkinnedMesh(vestGeo(),vestMat((z.c&&z.c.vest)||'#c9dc4a'));m.name='chrCloth';m.frustumCulled=false;m.receiveShadow=true;m.userData.keep=1;m.userData.vest=1;root.add(m);m.bind(body.skeleton,new THREE.Matrix4());L.push(m);}
  if(z.shoe!==false){const m=new THREE.SkinnedMesh(shoeGeo(),shoeMat({shoe:z.c.shoe}));m.name='chrShoe';m.receiveShadow=true;m.frustumCulled=false;m.userData.keep=1;root.add(m);m.bind(body.skeleton,new THREE.Matrix4());L.push(m);}
  root.userData.chrO=L;root.userData.chrZ=z;};
 return {PK,UI,TOPS,BOTS,torso:(y,th)=>torsoSec().Rf(y,th),tpl,dress,rand,monk,artCv,FG,HM,setTop,setBot,botCol,botCols,keyOf,SKIN};})();
