// 캐릭터 수정 에디터(cloth-editor/index.html) 안에서 돌려 게임용 주민 데이터를 뽑는다: python3 tools/3d/char/export.py
// 에디터 안에서 돌리는 내보내기: 본편 몸(쉬는 자세)·머리·옷 껍데기(조합별)를 게임용으로
window.__t=0;pose='서기';
const raf=()=>new Promise(r=>requestAnimationFrame(()=>r()));
const f=GM.f,nf=f.length/3;
const Q=(a,k)=>{const o=new Int16Array(a.length);for(let i=0;i<a.length;i++)o[i]=Math.max(-32767,Math.min(32767,Math.round(a[i]*k)));return o;},QN=a=>Int8Array.from(a,v=>Math.max(-127,Math.min(127,Math.round(v*127)))),QW=a=>Uint8Array.from(a,v=>Math.round(Math.max(0,Math.min(1,v))*255)),QU=(a,mx)=>Uint16Array.from(a,v=>Math.round(Math.max(0,Math.min(mx,v))/mx*65535)),BITS=a=>{const o=new Uint8Array(Math.ceil(a.length/8));for(let i=0;i<a.length;i++)if(a[i])o[i>>3]|=1<<(i&7);return o;};
const b64=a=>{const u=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s);};
const setO=(top,bot)=>{if(top==='없음')TOPB[0]='없음';else{const it=TOP_ITEMS.find(x=>x.k===top);TOPB[0]='반팔티';CUS.titem=it.k;Object.assign(CUS,{tsl:'반팔',tcol:'없음',tfront:'없음',tpock:'없음'},it.c);}
 if(bot==='없음')TOPB[1]='없음';else{TOPB[1]='반바지';botPick(BOT_ITEMS.find(x=>x.k===bot));}
 CUS.pat='줄무늬';CUS.art='없음';shoe='신발';fit=fitOf();palKey();ui();};
setO('없음','없음');for(let i=0;i<4;i++)await raf();
// 몸
const g=gM.geometry,P=g.attributes.position.array.slice(),N=g.attributes.normal.array.slice(),UV=g.uvProj;
const KM=new Map(),VP=[],VN=[],VJ=[],VW=[],FI=new Uint16Array(nf*3);for(let c=0;c<nf*3;c++){const k=[0,1,2].map(q=>P[c*3+q].toFixed(5)).join()+'|'+[0,1,2].map(q=>N[c*3+q].toFixed(3)).join();let id=KM.get(k);if(id===undefined){id=VP.length/3;KM.set(k,id);for(let q=0;q<3;q++){VP.push(P[c*3+q]);VN.push(N[c*3+q]);}const v=f[c];for(let q=0;q<4;q++){VJ.push(GM.j[v*4+q]);VW.push(GM.w[v*4+q]);}}FI[c]=id;}
const bones=GM.bones.map(b=>({n:b.n,p:b.p,o:pivOf(b)}));
const out={bones,body:{p:b64(Q(VP,16384)),n:b64(QN(VN)),j:b64(new Uint8Array(VJ)),w:b64(QW(VW)),i:b64(FI),nf},skinCol:'#'+new THREE.Color(SKIN).getHexString(),head:{hd:headG.matrix.elements.slice(),hy:headG.position.y},ARMA,ARMD,PLEN,outfits:{},meshes:{}};
const hashOf=a=>{let h=0;for(let i=0;i<a.length;i+=7)h=(h*31+Math.round(a[i]*1e4))|0;return a.length+':'+h;};
const TOPS=['없음',...TOP_ITEMS.map(x=>x.k)],BOTS=['없음',...BOT_ITEMS.map(x=>x.k)];
for(const t of TOPS)for(const b of BOTS){setO(t,b);for(let i=0;i<4;i++)await raf();const L=[];
 for(const m of SHELLS){const ge=m.geometry,A=ge.attributes,n=A.position.count;const pos=A.position.array.slice();const key=m.userData.name+'|'+hashOf(pos);
  if(!out.meshes[key]){const j=new Uint8Array(n*4),w=new Float32Array(n*4);const SK=m.userData.SK,B=m.userData.B;
   for(let i=0;i<n;i++){const acc=new Map();const add=(v,s)=>{for(let k=0;k<4;k++){const ww=GM.w[v*4+k]*s;if(ww>0)acc.set(GM.j[v*4+k],(acc.get(GM.j[v*4+k])||0)+ww);}};
    if(SK){for(let k=0;k<4;k++){if(SK.W[i*4+k]>0)acc.set(SK.J[i*4+k],SK.W[i*4+k]);}}
    else if(B&&B[i]){const[tt,b0,b1,b2]=B[i];if(tt<0)add(-1-tt,1);else{add(f[tt],b0);add(f[tt+1],b1);add(f[tt+2],b2);}}
    const top=[...acc].sort((u,v)=>v[1]-u[1]).slice(0,4),sm=top.reduce((s,q)=>s+q[1],0)||1;top.forEach(([jj,ww],k)=>{j[i*4+k]=jj;w[i*4+k]=ww/sm;});}
   const idx=ge.index?ge.index.array:null;const at={};if(A.rp)at.rp=b64(Q(A.rp.array,16384));if(A.armf)at.armf=b64(QW(A.armf.array));for(const k of['dnk','dcf'])if(A[k])at[k]=b64(QU(A[k].array,2));if(m.userData.K)at.k=b64(QW(m.userData.K));/* 셔츠 덧파츠 면 방향 음영 */
   out.meshes[key]={name:m.userData.name,n,p:b64(Q(pos,16384)),j:b64(j),w:b64(QW(w)),i:idx?b64(new Uint16Array(idx)):null,at,col:'#'+m.material.color.getHexString(),rough:m.material.roughness,vc:!!A.color,c:A.color?b64(new Float32Array(A.color.array)):null,U:m.userData.U?Object.fromEntries(Object.entries(m.userData.U).filter(([k,v])=>typeof v.value==='number').map(([k,v])=>[k,v.value])):null,uWT:m.userData.U?m.userData.U.uWT.value:null};}
  L.push(key);}
 out.outfits[t+'/'+b]={m:L,hide:HIDEF?b64(BITS(HIDEF)):null,fit};capSh();}
// 옷 셰이더 조각(patMat이 끼워 넣는 글)과 CC 원문
function capSh(){for(const kind of[0,1]){if(out['sh'+kind])continue;const m=SHELLS.find(x=>x.userData.U&&x.userData.U.uG.value.z===kind);if(!m)continue;const sh={uniforms:{},vertexShader:'@1#include <common>@2#include <begin_vertex>@3',fragmentShader:'@4#include <common>@5vec4 diffuseColor = vec4( diffuse, opacity );@6'};m.material.onBeforeCompile(sh);const cut=(s,a,b)=>s.slice(s.indexOf(a)+2,s.indexOf(b));out['sh'+kind]={vc:cut(sh.vertexShader,'@1','@2'),vb:cut(sh.vertexShader,'@2','@3'),fc:cut(sh.fragmentShader,'@4','@5'),fd:cut(sh.fragmentShader,'@5','@6')};}};/* 셰이더 조각은 처음 나온 옷에서 — 마지막 옷(셔츠는 무늬 없어 patMat 안 함)에서 찾으면 상의 셰이더가 빠져 민소매·무늬가 깨졌다(v278) */capSh();
out.cc=CC.toString();out.prints=PRINTS;out.printHide=PRINT_HIDE;out.artCv=artCv.toString();out.shade=shade.toString();out.fonts=FONTS;
out.ui={TOP_ITEMS,BOT_ITEMS,TOP_COLS,BOT_COLS,ED_COLS,ED_GRAY,PAST,ED_ICO,TOP_TH,BOT_TH,CUS0:JSON.parse(JSON.stringify(CZDEF))};
out.face={v:b64(Q(FACE.g.v,16384)),n:b64(QN(FACE.g.n)),uv:b64(QU(FACE.g.uv,1)),f:b64(new Uint16Array(FACE.g.f))};
return JSON.stringify(out);
