/* ---- island generator ----
   seed string 'g:<type>:<shape>:<n>'. type: city 도시 · metro 대도시(목록에서 뺌) · ind 공업 · farm 농촌 · forest 숲속마을. shape: round long twin crescent archi.
   Builds the same fields the saved maps carry (kind, terr, LVL, ocean, deco, lmkA, lvl …) plus pv/sl/prop, so the renderer needs nothing new.
   Layout rules: blocks between roads keep a walkway every few frontage tiles and a paved path through the middle, terraces never step more
   than one level where people walk, and every terrace edge inside a town gets a slope or stairs now and then. */
/* 대도시(metro)·공업(ind)·숲속마을(forest)은 목록에서 뺐다(2026-12-09) — 그 유형으로 만든 저장 섬이 그대로 다시 만들어지도록 생성 규칙은 남겨 둔다. 18판부터 공업의 성격(공장 지대·공업 시설)은 항구도시가, 숲속마을의 성격(짙은 숲·숲속 집·산사)은 휴양섬이 이어받는다 */const GTYPES=[['city','도시'],['port','항구도시'],['resort','휴양섬'],['farm','농촌']],GSHAPES=[['round','둥근'],['oval','타원'],['long','길쭉한'],['peninsula','반도'],['bay','만'],['twin','쌍둥이'],['crescent','초승달'],['triple','세 섬'],['chain','열도'],['archi','군도'],['sea','바다섬']]/* 환초는 목록에서 뺐다(2026-12-14: 가운데가 비어 건물 비율이 다른 모양의 2/3) — 예전 섬은 그대로 열린다 */;
/* 예전 모양(하트·별·글자 등)은 목록에서 뺐지만, 그 모양으로 만든 저장 섬이 그대로 다시 만들어지도록 모양 사전에는 남겨 둔다 */
const MULTI=new Set(['archi','triple','chain','butterfly','sea']);
/* ---- 도로망 규칙(2026-12-09 결정): ① 모든 길은 한 덩어리로 이어진다(어디서든 어디로든 갈 수 있다) ② 막다른 길이 없다.
   길 끝은 다른 길까지 이어 고리(순환)를 만들고, 이을 만한 자리가 없으면 갈림길까지 걷어 낸다. 새 길은 비용 최소 경로이고, 기존 길 옆에 닿으면 바로 합류한다(두 줄 길·2×2 덩어리 금지).
   생성기(5b)와 저장된 섬(게임 쪽 roadFix)이 같이 쓴다. 난수는 쓰지 않는다.
   E: N, isR(i), put(i), del(i), cost(i,j,d,dr,iR,nearPen,sea) → 칸 i에서 j로 가는 값(못 가면 -1), sea(바다 건너기 허용), bridged(P)·afterSea()(대교를 놓은 뒤), canTrim(cells)(걷어도 되는가 — 없으면 언제나), canDrop(덩어리)(못 이은 덩어리를 걷어도 되는가)
   P: gd(끝에서 길 따라 이 칸 수 안쪽의 길은 목표가 아니다 = 고리의 최소 크기), cap(이을 때 값 상한), long(이 칸 수 넘는 가지는 긴 가지), capLong·back(긴 가지가 제 가지로 되돌아오는 고리: 값 상한·되돌아올 자리의 최소 거리), clr(제 가지와 띄울 칸 수) */
const roadNet=(E,P)=>{const N=E.N,NN=N*N,isR=E.isR,D4=[[1,0],[-1,0],[0,1],[0,-1]],In=(x,y)=>x>=0&&y>=0&&x<N&&y<N,id=(x,y)=>y*N+x,CL=P.clr,st={link:0,sea:0,drop:0,loop:0,ring:0,trim:0,kept:0};
 const deg=i=>{const x=i%N,y=(i/N)|0;let n=0;for(const [dx,dy] of D4)if(In(x+dx,y+dy)&&isR(id(x+dx,y+dy)))n++;return n;};
 const near=new Uint8Array(NN),mkNear=()=>{near.fill(0);for(let i=0;i<NN;i++)if(isR(i)){const x=i%N,y=(i/N)|0;for(let b=-CL;b<=CL;b++)for(let a=-CL;a<=CL;a++)if(In(x+a,y+b))near[id(x+a,y+b)]=1;}};
 const blob=j=>{const x=j%N,y=(j/N)|0;for(const [a,b] of [[-1,-1],[0,-1],[-1,0],[0,0]]){let n=0;for(const [c,d] of [[0,0],[1,0],[0,1],[1,1]]){const xx=x+a+c,yy=y+b+d;if(In(xx,yy)&&(id(xx,yy)===j||isR(id(xx,yy))))n++;}if(n===4)return true;}return false;};
 /* srcs(길 칸들)에서 isGoal인 길 칸 옆까지: 새로 깔 칸 목록(없으면 null). tip(막다른 끝에서 고리 만들기): 목표가 아닌 길(제 가지)에서 clr칸 안쪽으로는 지나지 않는다 — 제 길과 바짝 붙어 나란히 달려 속이 좁은 고리가 되지 않게. 끝 칸 둘레만 예외 */
 const link=(srcs,isGoal,maxC,sea,tip)=>{const S=NN*4,dist=new Float64Array(S).fill(1e9),from=new Int32Array(S).fill(-1),H=[];const push=(d,s)=>{H.push([d,s]);let k=H.length-1;while(k){const p=(k-1)>>1;if(H[p][0]<=H[k][0])break;[H[p],H[k]]=[H[k],H[p]];k=p;}};
  const pop=()=>{const t=H[0],l=H.pop();if(H.length){H[0]=l;let k=0;for(;;){const a=2*k+1,b=a+1;let m=k;if(a<H.length&&H[a][0]<H[m][0])m=a;if(b<H.length&&H[b][0]<H[m][0])m=b;if(m===k)break;[H[m],H[k]]=[H[k],H[m]];k=m;}}return t;};
  for(const s0 of srcs)for(let d=0;d<4;d++){dist[s0*4+d]=0;push(0,s0*4+d);}
  while(H.length){const [dd,st0]=pop();if(dd>dist[st0])continue;if(dd>maxC)break;const i=st0>>2,dr=st0&3,x=i%N,y=(i/N)|0,iR=isR(i);
   if(!iR){/* 새 칸 옆에 (떠나온 칸 말고) 길이 있으면 — 들어올 때 전부 목표임을 확인했다 — 합류하고 끝 */const pv=from[st0]>>2;let g=0;for(const [dx,dy] of D4){if(!In(x+dx,y+dy))continue;const k=id(x+dx,y+dy);if(isR(k)&&k!==pv)g++;}if(g){const Pth=[];let c=st0;while(c>=0&&!isR(c>>2)){Pth.push(c>>2);c=from[c];}return Pth;}}
   for(let d=0;d<4;d++){const [dx,dy]=D4[d],xx=x+dx,yy=y+dy;if(!In(xx,yy))continue;const j=id(xx,yy);if(isR(j))continue;
    let bad=false,g=0;for(const [ex,ey] of D4){const ax=xx+ex,ay=yy+ey;if(!In(ax,ay))continue;const k=id(ax,ay);if(!isR(k)||k===i)continue;if(isGoal(k))g++;else{bad=true;break;}}if(bad||blob(j))continue;
    if(tip>=0&&near[j]&&Math.max(Math.abs(xx-tip%N),Math.abs(yy-((tip/N)|0)))>CL){for(let b=-CL;b<=CL&&!bad;b++)for(let a=-CL;a<=CL;a++){const ax=xx+a,ay=yy+b;if(!In(ax,ay))continue;const k=id(ax,ay);if(isR(k)&&!isGoal(k)){bad=true;break;}}if(bad)continue;}
    const c=E.cost(i,j,d,dr,iR,near[j]&&!g?3:0,sea);if(c<0)continue;const nd=dd+c,ns=j*4+d;if(nd<dist[ns]){dist[ns]=nd;from[ns]=st0;push(nd,ns);}}}return null;};
 /* ① 덩어리 잇기: 가장 큰 덩어리에 나머지를 큰 것부터 잇는다 — 땅으로, 안 되면 바다를 건너는 대교로. 그래도 못 이은 덩어리는 길을 걷는다(이어지지 않는 길은 두지 않는다) */
 {const lab=new Int32Array(NN).fill(-1),cs=[];for(let i=0;i<NN;i++){if(!isR(i)||lab[i]>=0)continue;const q=[i];lab[i]=cs.length;for(let h=0;h<q.length;h++){const j=q[h],x=j%N,y=(j/N)|0;for(const [dx,dy] of D4){const k=id(x+dx,y+dy);if(In(x+dx,y+dy)&&isR(k)&&lab[k]<0){lab[k]=cs.length;q.push(k);}}}cs.push(q);}
  if(cs.length>1){const ord=cs.map((_,k)=>k).sort((a,b)=>cs[b].length-cs[a].length),inM=new Uint8Array(cs.length);inM[ord[0]]=1;let left=ord.slice(1),prog=true;
   while(left.length&&prog){prog=false;const nx=[];for(const c of left){mkNear();const Pth=link(cs[c],k=>lab[k]>=0&&inM[lab[k]]===1,P.capComp||260);if(Pth){for(const j of Pth){E.put(j);lab[j]=c;}inM[c]=1;prog=true;st.link++;}else nx.push(c);}left=nx;}
   if(E.sea){prog=true;while(left.length&&prog){prog=false;const nx=[];for(const c of left){mkNear();const Pth=link(cs[c],k=>lab[k]>=0&&inM[lab[k]]===1,700,true);if(Pth){for(const j of Pth){E.put(j);lab[j]=c;}E.bridged(Pth);inM[c]=1;prog=true;st.sea++;}else nx.push(c);}left=nx;}E.afterSea();}
   for(const c of left){if(E.canDrop&&!E.canDrop(cs[c])){st.kept++;continue;}for(const j of cs[c])E.del(j);st.drop++;}}}
 /* ② 막다른 길: 끝에서 길을 따라 gd칸 넘게 떨어진 다른 길까지 이어 고리를 만든다. 긴 가지(갈림길까지 long칸 넘는 길 — 농촌 마을 안길, 외곽으로 뻗은 간선)는 걷어 내면 그 끝의 동네가 길을 잃으므로 제 가지로 되돌아오는 고리(마을 순환길)를 만든다. 못 이으면 갈림길까지 걷는다 */
 {const skip=new Uint8Array(NN);for(let guard=0;guard<6000;guard++){let tip=-1;for(let i=0;i<NN;i++)if(isR(i)&&!skip[i]&&deg(i)<=1){tip=i;break;}if(tip<0)break;if(deg(tip)===0){if(E.canTrim&&!E.canTrim([tip])){skip[tip]=1;st.kept++;continue;}E.del(tip);continue;}
   const gd=new Map([[tip,0]]),q=[tip];for(let h=0;h<q.length;h++){const j=q[h],g0=gd.get(j);if(g0>=P.gd)continue;const x=j%N,y=(j/N)|0;for(const [dx,dy] of D4){const k=id(x+dx,y+dy);if(In(x+dx,y+dy)&&isR(k)&&!gd.has(k)){gd.set(k,g0+1);q.push(k);}}}
   mkNear();let Pth=link([tip],k=>!gd.has(k),P.cap,false,tip);if(Pth)st.loop++;
   if(!Pth){let L=0,i=tip,pv=-1;while(L<40){const x=i%N,y=(i/N)|0;let nx=-1,n=0;for(const [dx,dy] of D4){const k=id(x+dx,y+dy);if(In(x+dx,y+dy)&&isR(k)){n++;if(k!==pv)nx=k;}}if(n>2||nx<0)break;L++;pv=i;i=nx;}if(L>=P.long&&P.capLong>0){Pth=link([tip],k=>!gd.has(k)||gd.get(k)>=P.back,P.capLong,false,tip);if(Pth)st.ring++;}}
   if(Pth)for(const j of Pth)E.put(j);
   else{const T=[];let i=tip,pv=-1;for(;;){const x=i%N,y=(i/N)|0;let nx=-1,n=0;for(const [dx,dy] of D4){const k=id(x+dx,y+dy);if(In(x+dx,y+dy)&&isR(k)){n++;if(k!==pv)nx=k;}}if(n>2)break;/* 갈림길은 남긴다 */T.push(i);if(nx<0)break;pv=i;i=nx;}
    if(E.canTrim&&!E.canTrim(T)){/* 걷으면 길을 잃는 건물이 있는 토막: 조금 멀어도(capKeep) 이어 보고, 안 되면 그대로 둔다 */const P2=P.capKeep>0?link([tip],k=>!gd.has(k),P.capKeep,false,tip):null;if(P2){for(const k of P2)E.put(k);st.loop++;}else{skip[tip]=1;st.kept++;}}else{for(const k of T)E.del(k);st.trim++;}}}}
 return st;};
/* 시설 안의 진짜 물 칸(2026-12-18): 시설 틀 좌표 [열(왼→오른), 줄(뒤→앞)] — 새 섬(29판~)은 생성 때, 편집으로 놓을 땐 놓는 순간 그 칸을 물 블록으로 만든다. block3d의 FCG(잔디·물 칸 그림)와 같은 자리여야 한다 */
const FWC={};/* 지금은 없음 — 식물원은 템플릿(틀 글자 ~)이 지을 때 물 칸을 만든다 */
const fwCells=(f,x0,y0,w,d,dir,N)=>{const T=FWC[f];if(!T)return [];const sw=dir==='x+'||dir==='x-';if((sw?d:w)!==T.W||(sw?w:d)!==T.D)return [];const sa={'z+':0,'x+':Math.PI/2,'z-':Math.PI,'x-':-Math.PI/2}[dir||'z+'],cs=Math.round(Math.cos(sa)),sn=Math.round(Math.sin(sa)),ox=x0+w/2,oz=y0+d/2;return T.c.map(([c,r])=>{const lx=c+.5-T.W/2,lz=r+.5-T.D/2;return Math.floor(oz-lx*sn+lz*cs)*N+Math.floor(ox+lx*cs+lz*sn);});};
if(typeof window!=='undefined'){window.__FWC=FWC;window.__fwCells=fwCells;}
const genIsland=(type,shape,num,NS=128,ver=1)=>{
 /* ver 2: 실제 섬처럼 해안선을 비틀고(도메인 워프 + 잔 굴곡), 큰 시설 자리를 길 격자보다 먼저 잡는다.
    ver 3(새로 만드는 섬): 섬을 화면 끝까지 키우고, 도시는 다핵·비정형(동네마다 다른 블록, 꺾이고 끊기는 골목, 땅을 따라 굽는 간선), 바닷가는 덜 빽빽하게, 떨어진 섬은 대교로 잇는다. 항구도시·휴양섬은 도시 규칙 + 바닷가 시설.
    ver 1·2는 예전 저장 섬을 똑같이 다시 만들기 위해 그대로 둔다 */const V2=ver>=2,V3=ver>=3,V9=ver>=9/* ver 9: 아파트 단지 자리 */,V8=ver>=8/* ver 8: 공공건물 전용 모델 — 1칸 공공 자리를 없애고 큰 자리를 따로 잡는다 */,V7=ver>=7/* ver 7: 유치원 5×4(놀이터 포함, 따로 잡은 자리)·파출소 3×2 */,V6=ver>=6/* ver 6: 2차 확대(타워·데이터센터·컨벤션·야적장·경기장) */,V5=ver>=5/* ver 5(2026-12-08): 크기 재조정 — 커진 건물의 칸 수, 5칸 넘는 것은 블록 앞줄 대신 따로 잡은 자리에 */,V4=ver>=4/* ver 4: 놀이공원은 도시가 아니라 휴양섬에(26칸 큰 틀), 휴양섬은 한적하게 땅을 넓게 */,T0=type;if(V3&&(type==='port'||type==='resort'))type='city';
 const N=NS,HN=NS+1,Sc=NS/128,K={EMPTY:0,ROAD:1,RES:2,COM:3,IND:4,POWER:5,WATER:6,POLICE:7,FIRE:8,PARK:9,LMK:10},TWA=1,NN=N*N;
 let sd=((num*2654435761)^0x9e3779b9)>>>0||7;const R=()=>{sd^=sd<<13;sd>>>=0;sd^=sd>>>17;sd^=sd<<5;sd>>>=0;return sd/4294967296;};
 const PT=new Float32Array(65536);for(let i=0;i<65536;i++)PT[i]=R();
 const vn=(x,y)=>{const X=Math.floor(x),Y=Math.floor(y),fx=x-X,fy=y-Y,ux=fx*fx*(3-2*fx),uy=fy*fy*(3-2*fy),g=(a,b)=>PT[((b&255)<<8)|(a&255)];return (g(X,Y)*(1-ux)+g(X+1,Y)*ux)*(1-uy)+(g(X,Y+1)*(1-ux)+g(X+1,Y+1)*ux)*uy;};
 const fbm=(x,y,o=4)=>{let s=0,a=.5,f=1,t=0;for(let k=0;k<o;k++){s+=a*vn(x*f+k*31.7,y*f+k*17.3);t+=a;a*=.5;f*=2;}return s/t;};
 const id=(x,y)=>y*N+x,In=(x,y)=>x>=0&&y>=0&&x<N&&y<N,D4=[[1,0],[-1,0],[0,1],[0,-1]];
 /* 1. shape */
 const cx=N/2,cy=N/2,an=R()*Math.PI,ca=Math.cos(an),sa=Math.sin(an),blobs=[];
 if(shape==='twin'){const o=(20+R()*6)*Sc;blobs.push([cx-ca*o,cy-sa*o,(26+R()*5)*Sc],[cx+ca*o,cy+sa*o,(24+R()*6)*Sc]);}
 else if(shape==='archi'){const n=4+((R()*3)|0);for(let k=0;k<n;k++){const a=k/n*6.283+R()*.6,r=k===0?0:(22+R()*16)*Sc;blobs.push([cx+Math.cos(a)*r,cy+Math.sin(a)*r,(k===0?20+R()*4:10+R()*7)*Sc]);}}
 else if(shape==='sea'){/* 바다섬: 섬 윗면 대부분이 바다, 그 안에 작은 섬 몇 개 */const n=3+((R()*3)|0);for(let k=0;k<n;k++){const a=k/n*6.283+R()*.7,r=k===0?R()*8:(20+R()*10)*Sc;blobs.push([cx+Math.cos(a)*r,cy+Math.sin(a)*r,(k===0?15+R()*4:8+R()*5)*Sc]);}}
 else blobs.push([cx,cy,46*Sc]);
 /* 모양 사전: 반지름 ~46칸 기준 좌표(U,V)에서 1보다 작으면 땅. 원·다각형·꽃잎·막대를 합(min)·차(max)로 엮는다 */
 const ci=(U,V,x,y,r)=>Math.hypot(U-x,V-y)/r,poly=(U,V,n,r,ph=0)=>{const a=Math.atan2(V,U)+ph,s=Math.PI/n,k=((a%(2*s))+2*s)%(2*s)-s;return Math.hypot(U,V)*Math.cos(k)/(r*Math.cos(s));},
  lobe=(U,V,n,r,a,p=1)=>{const t=Math.atan2(V,U);return Math.hypot(U,V)/(r*(1+a*(Math.pow(Math.abs(Math.cos(t*n/2)),p)*2-1)));},
  box=(U,V,x,y,w,h,p=5)=>Math.pow(Math.pow(Math.abs(U-x)/w,p)+Math.pow(Math.abs(V-y)/h,p),1/p),
  seg=(U,V,ax,ay,bx,by,r0,r1=r0)=>{const dx=bx-ax,dy=by-ay,t=Math.max(0,Math.min(1,((U-ax)*dx+(V-ay)*dy)/(dx*dx+dy*dy))),r=r0+(r1-r0)*t;return Math.hypot(U-ax-dx*t,V-ay-dy*t)/r;},
  arc=(U,V,R0,w,a0,a1)=>{let t=Math.atan2(V,U);const m=(a0+a1)/2,h=(a1-a0)/2;let d=t-m;d=Math.atan2(Math.sin(d),Math.cos(d));const tc=m+Math.max(-h,Math.min(h,d));return Math.hypot(U-R0*Math.cos(tc),V-R0*Math.sin(tc))/w;},
  mn=(...a)=>Math.min(...a),cut=(a,b)=>Math.max(a,2-b);
 const SH={round:(U,V)=>Math.hypot(U,V)/46,oval:(U,V)=>Math.hypot(U/54,V/36),
  heart:(U,V)=>mn(ci(U,V,-19,-14,25),ci(U,V,19,-14,25),seg(U,V,0,-6,0,44,34,3)),
  star:(U,V)=>lobe(U,V,5,40,.26,2.5),tri:(U,V)=>poly(U,V,3,54,Math.PI/6),square:(U,V)=>box(U,V,0,0,40,40,6),penta:(U,V)=>poly(U,V,5,48),hexa:(U,V)=>poly(U,V,6,47),
  rhombus:(U,V)=>Math.abs(U)/60+Math.abs(V)/36,clover:(U,V)=>mn(ci(U,V,0,-26,23),ci(U,V,-23,14,23),ci(U,V,23,14,23),ci(U,V,0,0,18)),quatre:(U,V)=>mn(ci(U,V,0,-26,21),ci(U,V,0,26,21),ci(U,V,-26,0,21),ci(U,V,26,0,21),ci(U,V,0,0,18)),flower:(U,V)=>lobe(U,V,6,40,.24,1.6),
  atoll:(U,V)=>Math.abs(Math.hypot(U,V)-36)/13,peanut:(U,V)=>mn(ci(U,V,-22,0,28),ci(U,V,22,0,28),seg(U,V,-22,0,22,0,20)),
  bean:(U,V)=>cut(Math.hypot(U/54,V/38),ci(U,V,0,38,22)),drop:(U,V)=>mn(ci(U,V,14,0,34),seg(U,V,14,0,-52,0,30,4)),egg:(U,V)=>Math.hypot(U/(U>0?50:38),V/40),
  lshape:(U,V)=>mn(box(U,V,-14,0,18,46),box(U,V,10,26,40,18)),tshape:(U,V)=>mn(box(U,V,0,-26,50,17),box(U,V,0,8,17,44)),cross:(U,V)=>mn(box(U,V,0,0,52,17),box(U,V,0,0,17,52)),
  horseshoe:(U,V)=>arc(U,V,32,15,-Math.PI*.15,Math.PI*1.15),bay:(U,V)=>cut(Math.hypot(U,V)/46,box(U,V,0,32,13,26)),
  scurve:(U,V)=>mn(arc(U+18,V,24,13,-Math.PI*.1,Math.PI*1.1),arc(U-18,V,24,13,Math.PI*.9,Math.PI*2.1)),
  boot:(U,V)=>mn(box(U,V,-8,-14,17,38),box(U,V,12,26,30,13)),fish:(U,V)=>mn(Math.hypot((U-10)/40,V/27),seg(U,V,-30,0,-52,-20,10),seg(U,V,-30,0,-52,20,10)),
  tadpole:(U,V)=>mn(ci(U,V,18,0,30),seg(U,V,10,0,-30,14,22,6),seg(U,V,-30,14,-50,4,6,3)),
  triple:(U,V)=>mn(ci(U,V,0,-28,22),ci(U,V,-26,18,20),ci(U,V,26,18,21)),chain:(U,V)=>mn(ci(U,V,-40,0,18),ci(U,V,0,0,21),ci(U,V,40,0,18)),
  banana:(U,V)=>arc(U,V+30,52,15,Math.PI*.2,Math.PI*.8),butterfly:(U,V)=>mn(ci(U,V,-22,-16,22),ci(U,V,22,-16,22),ci(U,V,-18,22,16),ci(U,V,18,22,16)),
  lemon:(U,V)=>Math.max(ci(U,V,0,-32,58),ci(U,V,0,32,58)),gourd:(U,V)=>mn(ci(U,V,-16,0,32),ci(U,V,28,0,20)),
  peninsula:(U,V)=>mn(Math.hypot((U-12)/40,V/34),seg(U,V,-14,4,-58,-16,17,5)),
  mitten:(U,V)=>mn(box(U,V,0,6,28,34,3),seg(U,V,-24,-6,-40,-30,11)),comet:(U,V)=>mn(ci(U,V,24,0,26),seg(U,V,24,0,-56,10,24,5))};
 const sh=(x,y)=>{const u=(x-cx)*ca+(y-cy)*sa,v=-(x-cx)*sa+(y-cy)*ca;
  if(shape==='long')return Math.hypot(u/56/Sc,v/27/Sc);
  if(shape==='crescent'){const d=Math.hypot(x-cx,y-cy)/48/Sc,d2=Math.hypot(x-(cx+ca*26*Sc),y-(cy+sa*26*Sc))/30/Sc;return Math.max(d,2-d2);}
  if(shape==='twin'){let m=9;for(const [bx,by,br] of blobs)m=Math.min(m,Math.hypot(x-bx,y-by)/br);const [a,b]=blobs,t=Math.max(0,Math.min(1,((x-a[0])*(b[0]-a[0])+(y-a[1])*(b[1]-a[1]))/((b[0]-a[0])**2+(b[1]-a[1])**2))),px=a[0]+(b[0]-a[0])*t,py=a[1]+(b[1]-a[1])*t;return Math.min(m,Math.hypot(x-px,y-py)/9/Sc);}
  if(SH[shape]){const U=u/Sc,V=v/Sc;return SH[shape](U,V);}
  let m=9;for(const [bx,by,br] of blobs)m=Math.min(m,Math.hypot(x-bx,y-by)/br);return m;};
 const ocean=new Uint8Array(NN).fill(1);

 if(V3){/* v3: 모양을 1.2배로 키워 화면(섬 판) 끝 가까이까지 — 판 가장자리 10칸 안에서는 부드럽게 바다로 */const SC3=1.2;for(let y=4;y<N-4;y++)for(let x=4;x<N-4;x++){const wx=(fbm(x/26/Sc+51,y/26/Sc+13,4)-.5)*24*Sc,wy=(fbm(x/26/Sc+7,y/26/Sc+77,4)-.5)*24*Sc,ex=Math.min(x,y,N-1-x,N-1-y)-4,d=sh(cx+(x+wx-cx)/SC3,cy+(y+wy-cy)/SC3)+(fbm(x/16/Sc,y/16/Sc,4)-.5)*.42+(fbm(x/6/Sc+3,y/6/Sc+9,3)-.5)*.2+Math.max(0,(10-ex)/10)*.9;if(d<1)ocean[id(x,y)]=0;}}
 else if(V2){/* 실제 해안선: 좌표를 저주파 잡음으로 비틀어(곶·만) 모양을 무너뜨리고, 고주파 잡음으로 잔 굴곡 */for(let y=4;y<N-4;y++)for(let x=4;x<N-4;x++){const wx=(fbm(x/26/Sc+51,y/26/Sc+13,4)-.5)*22*Sc,wy=(fbm(x/26/Sc+7,y/26/Sc+77,4)-.5)*22*Sc,d=sh(x+wx,y+wy)+(fbm(x/16/Sc,y/16/Sc,4)-.5)*.42+(fbm(x/6/Sc+3,y/6/Sc+9,3)-.5)*.2;if(d<1)ocean[id(x,y)]=0;}}
 else for(let y=4;y<N-4;y++)for(let x=4;x<N-4;x++){const d=sh(x,y)+(fbm(x/18/Sc,y/18/Sc)-.5)*(SH[shape]&&shape!=='round'&&shape!=='oval'?.3:.55);if(d<1)ocean[id(x,y)]=0;}
 /* keep the big pieces only */
 {const lab=new Int32Array(NN).fill(-1),sz=[];for(let i=0;i<NN;i++){if(ocean[i]||lab[i]>=0)continue;const q=[i];lab[i]=sz.length;let n=0;while(q.length){const j=q.pop();n++;const x=j%N,y=(j/N)|0;for(const [dx,dy] of D4){const xx=x+dx,yy=y+dy;if(!In(xx,yy))continue;const k=id(xx,yy);if(!ocean[k]&&lab[k]<0){lab[k]=sz.length;q.push(k);}}}sz.push(n);}
  const mx=Math.max(...sz);for(let i=0;i<NN;i++)if(!ocean[i]&&sz[lab[i]]<(MULTI.has(shape)?40*Sc*Sc:mx*.25))ocean[i]=1;}
 /* distance to the coast */
 const cd=new Int16Array(NN).fill(999);{const q=[];for(let i=0;i<NN;i++)if(ocean[i]){cd[i]=0;q.push(i);}for(let h=0;h<q.length;h++){const i=q[h],x=i%N,y=(i/N)|0;for(const [dx,dy] of D4){const xx=x+dx,yy=y+dy;if(!In(xx,yy))continue;const k=id(xx,yy);if(cd[k]>cd[i]+1){cd[k]=cd[i]+1;q.push(k);}}}}
 /* 2. terraces */
 const maxL={metro:3,city:4,ind:3,farm:5,forest:9}[type]||4,/* 산이 있는 섬(숲·농촌 산줄기)만 높게: 숲 9단 */LVL=new Uint8Array(NN);
 for(let i=0;i<NN;i++){if(ocean[i])continue;const x=i%N,y=(i/N)|0,h=fbm(x/26+3,y/26+7)*1.25+Math.min(1,cd[i]/12)*.55-.55;LVL[i]=Math.max(1,Math.min(maxL,1+Math.floor(h*maxL*1.15)));}
 for(let p=0;p<2;p++){const L2=LVL.slice();for(let y=1;y<N-1;y++)for(let x=1;x<N-1;x++){const i=id(x,y);if(ocean[i])continue;const c={};for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){const k=id(x+dx,y+dy);if(!ocean[k])c[LVL[k]]=(c[LVL[k]]||0)+1;}let b=LVL[i],bn=0;for(const l in c)if(c[l]>bn){bn=c[l];b=+l;}L2[i]=b;}LVL.set(L2);}
 const relax=()=>{let ch=true,g=0;while(ch&&g++<40){ch=false;for(let y=0;y<N;y++)for(let x=0;x<N;x++){const i=id(x,y);if(ocean[i])continue;for(const [dx,dy] of D4){const xx=x+dx,yy=y+dy;if(!In(xx,yy))continue;const k=id(xx,yy);if(!ocean[k]&&LVL[i]>LVL[k]+1){LVL[i]=LVL[k]+1;ch=true;}}}}};relax();
 /* 농촌: 말굽 모양 산줄기가 들을 감싸고, 한쪽(물 나가는 쪽)만 열린다. 들은 평평, 산자락은 완만 */
 const FV=type==='farm'&&!MULTI.has(shape),MT=new Float32Array(NN);let FTH=R()*Math.PI*2,FMC=1;
 if(FV){for(let i=0;i<NN;i++)if(!ocean[i]&&cd[i]<999&&cd[i]>FMC)FMC=cd[i];const ox=Math.cos(FTH),oy=Math.sin(FTH);
  for(let i=0;i<NN;i++){if(ocean[i])continue;const x=i%N,y=(i/N)|0,rr=1-cd[i]/FMC,an=Math.atan2(y-cy,x-cx),op=Math.max(0,Math.cos(an-FTH));
   const m=Math.max(0,Math.min(1,(rr+(fbm(x/10/Sc+5,y/10/Sc)-.5)*.55-.47)/.4))*(1-.95*Math.pow(op,1.2));MT[i]=m;
   LVL[i]=m>.12?Math.max(1,Math.min(8,1+Math.round(m*7.2+(fbm(x/4/Sc,y/4/Sc+9)-.5)*1.6))):(fbm(x/16/Sc+2,y/16/Sc)>.66?2:1);}
  relax();}
 for(let i=0;i<NN;i++)if(!ocean[i]&&cd[i]<=1)LVL[i]=Math.min(LVL[i],2);relax();
 /* 3. town centres: one per blob for twin/archi, otherwise the land centroid */
 const land=i=>!ocean[i];const centres=[];{for(const [bx,by] of blobs){let best=-1,bd=1e9;for(let i=0;i<NN;i++){if(!land(i)||cd[i]<5)continue;const d=Math.hypot(i%N-bx,((i/N)|0)-by);if(d<bd){bd=d;best=i;}}if(best>=0)centres.push([best%N,(best/N)|0]);}}
 if(!centres.length)centres.push([cx,cy]);
 /* v3 다핵: 한 덩어리 섬의 도시는 도심 하나 + 부도심 한두 곳(작은 원) */const CW=centres.map(()=>1);
 if(V3&&(type==='city'||type==='metro'||type==='ind')&&!MULTI.has(shape)){const ns=type==='metro'?2:type==='city'?(R()<.6?2:1):1;for(let k=0;k<ns;k++){let best=-1,bs=-1e9;for(let t=0;t<700;t++){const i=(R()*NN)|0;if(!land(i)||cd[i]<9*Sc)continue;const x=i%N,y=(i/N)|0;let dm=1e9;for(const [a,b] of centres)dm=Math.min(dm,Math.hypot(a-x,b-y));if(dm<20*Sc||dm>42*Sc)continue;const sc=cd[i]*.5+R()*4-Math.abs(dm-28*Sc)*.3;if(sc>bs){bs=sc;best=i;}}if(best>=0){centres.push([best%N,(best/N)|0]);CW.push(.6);}}}
 const cdist=(x,y)=>{let m=1e9;for(let k=0;k<centres.length;k++)m=Math.min(m,Math.hypot(x-centres[k][0],y-centres[k][1])/CW[k]);return m;};
 const RAD={metro:60,city:34,ind:38,farm:44,forest:24}[type]*(shape==='archi'||shape==='sea'?.55:shape==='twin'?.8:1)*Sc*(V3&&type!=='farm'&&type!=='forest'?(T0==='resort'?(V4?1.45:1.05):1.3):1);/* v3: 섬이 1.2배라 시가지도 넓게 */
 const D33=ver>=33&&T0==='city';const RAD33=D33?RAD*1.3:RAD;/* 33판(2026-12-20) 도시 섬: 시가지를 섬 끝까지 넓혀 바깥 숲·풀밭 띠를 줄인다 */
 let CAMPH=null;/* 31판: 캠핑장 둘레 숲 — 이 칸들은 시가지로 치지 않는다(집·상가가 들어서지 않고 끝에 나무를 심는다) */const dev=(x,y)=>{const i=id(x,y);if(CAMPH&&CAMPH[i])return false;if(!land(i)||cd[i]<(D33?3:V3?4:2))return false;return cdist(x,y)/RAD33+(fbm(x/14+40,y/14)-.5)*.6+(V3?Math.max(0,(10*Sc-cd[i])/(10*Sc))*(D33?.2:.5):0)<1;};/* v3: 바닷가로 갈수록 시가지가 성글어진다 */
 /* 4. river (not on the small archipelago pieces) */
 const terr=new Uint8Array(NN),kind=new Uint8Array(NN),lvl=new Uint8Array(NN),deco=new Uint8Array(NN),pv=new Uint8Array(NN),sl=new Uint8Array(NN),prop=new Uint8Array(NN),lmkA=new Int32Array(NN).fill(-1);
 /* 물: 호수(산속 분지) → 그 출구에서 시작해 바다로 굽이쳐 흐르는 강(하류로 갈수록 넓어짐) + 강으로 합류하는 실개천 + 작은 연못 */
 const carve=(i,L)=>{if(ocean[i])return;terr[i]=TWA;LVL[i]=Math.min(LVL[i],L);};
 const blob=(x0,y0,r,amp=.35,seed=0)=>{const T=[];let L=9;for(let y=Math.floor(y0-r-2);y<=y0+r+2;y++)for(let x=Math.floor(x0-r-2);x<=x0+r+2;x++){if(!In(x,y))continue;const i=id(x,y);if(ocean[i]||cd[i]<3)continue;const a=Math.atan2(y-y0,x-x0),rr=r*(1+amp*(fbm(Math.cos(a)*1.3+seed,Math.sin(a)*1.3+seed*.7,3)-.5)*2);if(Math.hypot(x-x0,y-y0)<rr){T.push(i);L=Math.min(L,LVL[i]);}}for(const i of T)carve(i,L);return T;};
 const downA=(x,y)=>{let best=0,bv=1e9;for(let k=0;k<16;k++){const a=k/16*Math.PI*2,xx=Math.round(x+Math.cos(a)*4),yy=Math.round(y+Math.sin(a)*4);if(!In(xx,yy))continue;const i=id(xx,yy),v=ocean[i]?-99:cd[i]+LVL[i]*2.5;if(v<bv){bv=v;best=a;}}return best;};
 /* 강: 목표 지점(반대편 바다)을 향하되 굽이치며 흐른다. 하류로 갈수록 넓어지고, 폭은 원형 단면으로 깎는다 */
 const flow=(sx,sy,tx,ty,w0,w1,join,steps=900)=>{let x=sx,y=sy,a=Math.atan2(ty-y,tx-x),L=LVL[id(Math.round(sx),Math.round(sy))]||1,n=0;const seed=R()*50,L0=L,c0=Math.max(1,cd[id(Math.round(sx),Math.round(sy))]||1);/* 본류는 바다까지 단을 나눠 내려간다(단마다 폭포) */
  for(let st=0;st<steps;st++){const at=Math.atan2(ty-y,tx-x);let d=at-a;d=Math.atan2(Math.sin(d),Math.cos(d));a+=d*.06+(fbm(st*.022+seed,seed,2)-.5)*.34;x+=Math.cos(a)*.5;y+=Math.sin(a)*.5;const cxr=Math.round(x),cyr=Math.round(y);if(!In(cxr,cyr))break;const ci=id(cxr,cyr);if(ocean[ci])break;
   if(join&&st>8&&terr[ci]===TWA)break;L=Math.min(L,LVL[ci]);if(!join&&L0>1)L=Math.min(L,Math.max(1,1+Math.floor((L0-1)*Math.min(1,(cd[ci]||0)/c0)+.35)));const w=(w0+(w1-w0)*Math.min(1,st/160))*(1+.22*(fbm(st*.04,seed+9,2)-.5))*Sc,r=w/2;
   for(let yy=Math.floor(y-r-1);yy<=y+r+1;yy++)for(let xx=Math.floor(x-r-1);xx<=x+r+1;xx++){if(!In(xx,yy))continue;if(Math.hypot(xx+.5-x,yy+.5-y)<=Math.max(.6,r))carve(id(xx,yy),L);}n++;}return [n,x,y];};
 const pickIn=(minCd,tries=500)=>{let s=-1,bs=-1;for(let k=0;k<tries;k++){const i=(R()*NN)|0;if(land(i)&&cd[i]>minCd&&LVL[i]>=bs){bs=LVL[i];s=i;}}return s;};
 if(!MULTI.has(shape)){
  let mcd=0;for(let i=0;i<NN;i++)if(cd[i]<999&&cd[i]>mcd)mcd=cd[i];
  /* 수원: 섬 안쪽(바다에서 먼 곳)의 한쪽, 하구: 그 반대편 바다 */
  const th=FV?FTH+Math.PI+(R()-.5)*.5:R()*Math.PI*2,ux=Math.cos(th),uy=Math.sin(th);let s0=-1;for(let f=.55;f>=0&&s0<0;f-=.1){const px=Math.round(cx+ux*mcd*f),py=Math.round(cy+uy*mcd*f);if(In(px,py)&&land(id(px,py))&&cd[id(px,py)]>4*Sc)s0=id(px,py);}
  const rv={forest:.85,farm:.95,city:.85,ind:.6,metro:.9}[type]||.8;
  if(s0>=0&&R()<rv){let sx=s0%N,sy=(s0/N)|0;const lk=FV?1:{forest:.9,farm:.8,city:.7,ind:.45,metro:.55}[type]||.6;/* 수원 호수를 더 자주 */
   if(R()<lk){const r=(5+R()*5)*Sc;blob(sx,sy,r,.38,R()*30);sx-=ux*r*.7;sy-=uy*r*.7;}
   const tx=cx-ux*N,ty=cy-uy*N,[n,ex,ey]=flow(sx,sy,tx,ty,2.2,type==="metro"?5.5:4.6,false);
   /* 지류: 옆 고지대에서 본류로 */const nt=type==='forest'||type==='farm'?2:R()<.6?1:0;
   for(let k=0;k<nt;k++){const t=.3+R()*.4,mx=sx+(ex-sx)*t,my=sy+(ey-sy)*t,sd=(k%2?1:-1),px=Math.round(mx-uy*sd*mcd*.6),py=Math.round(my+ux*sd*mcd*.6);if(In(px,py)&&land(id(px,py))&&terr[id(px,py)]!==TWA)flow(px,py,mx,my,1.3,1.8,true,400);}}
  /* 바닷가 개울: 바다에서 조금 들어간 높은 땅의 샘에서 가까운 바닷가로 — 단마다 작은 폭포, 끝은 섬 밖으로 떨어지는 폭포 */{const ns={forest:2,farm:FV?1:2,city:2,ind:1,metro:1}[type]||1;for(let k=0;k<ns;k++){let s=-1,bs=-1;for(let t=0;t<400;t++){const i=(R()*NN)|0;if(!land(i)||terr[i]===TWA||cd[i]<5*Sc||cd[i]>11*Sc)continue;if(LVL[i]>bs){bs=LVL[i];s=i;}}if(s<0||bs<2)continue;const px=s%N,py=(s/N)|0,dx=px-cx,dy=py-cy,dl=Math.hypot(dx,dy)||1;blob(px,py,(1.6+R()*1.2)*Sc,.4,R()*30);flow(px,py,px+dx/dl*N,py+dy/dl*N,1.4,2.2,false,500);}}
  /* 작은 연못·둠벙 */const np={forest:4,farm:FV?1:4,city:2,ind:1,metro:1}[type]||1;for(let k=0;k<np;k++){const s=pickIn(6*Sc,200);if(s>=0)blob(s%N,(s/N)|0,(2.6+R()*2.2)*Sc,.5,R()*30);}}
 /* river banks keep within one level of the water so they read as banks, not canyons */
 for(let i=0;i<NN;i++)if(terr[i]===TWA){const x=i%N,y=(i/N)|0;for(const [dx,dy] of D4){const k=id(x+dx,y+dy);if(land(k)&&terr[k]!==TWA&&LVL[k]>LVL[i]+1)LVL[k]=LVL[i]+1;}}relax();
 /* 5. roads */
 let RAIL=null,RNX=null;/* 24판 지상 철도 */const RSV=new Uint8Array(NN),RSL=[],ART=[],ABUF=new Uint8Array(NN);/* v2 큰 시설 자리(1 = 시설, 2 = 둘레 차도) */
 const isR=i=>kind[i]===K.ROAD,water=i=>terr[i]===TWA;
 /* 17판: 간선은 폭 전체가 같은 높이(한 줄씩 따로 오르내리지 않게) — 가장 낮은 줄에 맞추고, 길끼리 한 단 넘게 차이 나지 않게 다시 고른다 */const artLvl=()=>{for(let p=0;p<12;p++){let ch=0;for(const [ax,a,b,c0,w] of ART)for(let t=a;t<=b;t++){let m=99;for(let q=0;q<w;q++)m=Math.min(m,LVL[ax===1?id(t,c0+q):id(c0+q,t)]);for(let q=0;q<w;q++){const j=ax===1?id(t,c0+q):id(c0+q,t);if(!ocean[j]&&LVL[j]!==m){LVL[j]=m;ch++;}}}for(let i=0;i<NN;i++)if(isR(i)&&!ocean[i]){const x=i%N,y=(i/N)|0;for(const [dx,dy] of D4){const k=id(x+dx,y+dy);if(In(x+dx,y+dy)&&isR(k)&&!ocean[k]&&LVL[k]>LVL[i]+1){LVL[k]=LVL[i]+1;ch++;}}}if(!ch)break;}};
 /* 17판: 간선 양 끝은 마지막으로 다른 길과 만나는 곳까지만(넓은 막다른 길을 남기지 않는다) */const artTrim=()=>{for(const A of ART){const [ax,a,b,c0,w]=A,cross=t=>{for(const q of [-1,w]){const x=ax===1?t:c0+q,y=ax===1?c0+q:t;if(In(x,y)&&isR(id(x,y)))return true;}return false;},inl=t=>{for(let q=0;q<w;q++){const x=ax===1?t:c0+q,y=ax===1?c0+q:t;if(In(x,y)&&isR(id(x,y)))return true;}return false;};let na=a,nb=b;while(na<nb&&!cross(na)&&!(ver<18?inl(na-1):na===a&&inl(a-1)))na++;while(nb>na&&!cross(nb)&&!(ver<18?inl(nb+1):nb===b&&inl(b+1)))nb--;/* 18판: 제 칸을 '이어지는 길'로 잘못 세어 끝이 허공에 남던 것 */if(ver>=18&&na===nb&&!cross(na)&&!inl(a-1)&&!inl(b+1))na=b+1;/* 어디와도 만나지 않는 간선은 통째로 걷는다 */for(let t=a;t<=b;t++)if(t<na||t>nb)for(let q=0;q<w;q++){const j=ax===1?id(t,c0+q):id(c0+q,t);if(RSV[j]===3){/* 다른 간선과 겹치는 칸은 둔다 */let keep=false;for(const B of ART)if(B!==A&&B[0]!==ax){const u=ax===1?t:c0+q,v=ax===1?c0+q:t,along=B[0]===1?u:v,cr=B[0]===1?v:u;if(along>=B[1]&&along<=B[2]&&cr>=B[3]&&cr<B[3]+B[4])keep=true;}if(!keep){kind[j]=0;RSV[j]=0;}}}A[1]=na;A[2]=nb;}};
 /* 농촌 길: 비용 최소 경로(산·물·급경사는 비싸고, 꺾을 때마다 벌점) → 곧게 뻗다 가끔 굽는 지방도 */
 const VIL=[];
 const route=(src,isGoal,maxC=1e9)=>{const S=NN*4,dist=new Float64Array(S).fill(1e9),from=new Int32Array(S).fill(-1),H=[];const push=(d,s)=>{H.push([d,s]);let k=H.length-1;while(k){const p=(k-1)>>1;if(H[p][0]<=H[k][0])break;[H[p],H[k]]=[H[k],H[p]];k=p;}};
   const pop=()=>{const t=H[0],l=H.pop();if(H.length){H[0]=l;let k=0;for(;;){const a=2*k+1,b=a+1;let m=k;if(a<H.length&&H[a][0]<H[m][0])m=a;if(b<H.length&&H[b][0]<H[m][0])m=b;if(m===k)break;[H[m],H[k]]=[H[k],H[m]];k=m;}}return t;};
   for(let d=0;d<4;d++){dist[src*4+d]=0;push(0,src*4+d);}
   while(H.length){const [dd,st]=pop();if(dd>dist[st])continue;const i=st>>2,dr=st&3;if(dd>maxC)break;if(i!==src&&isGoal(i)){const P=[];let c=st;while(c>=0){P.push(c>>2);c=from[c];}return P;}
    const x=i%N,y=(i/N)|0;for(let d=0;d<4;d++){const [dx,dy]=D4[d],xx=x+dx,yy=y+dy;if(!In(xx,yy))continue;const j=id(xx,yy);if(ocean[j]||cd[j]<2||Math.abs(LVL[j]-LVL[i])>1)continue;
     const c=1+MT[j]*26+(terr[j]===TWA?(terr[i]===TWA?3:9):0)+(LVL[j]!==LVL[i]?2:0)+fbm(xx/6,yy/6+3,2)*1.2+(d!==dr&&i!==src?6:0)+(kind[j]===K.ROAD?-.6:0),nd=dd+c,ns=j*4+d;if(nd<dist[ns]){dist[ns]=nd;from[ns]=st;push(nd,ns);}}}return null;};
 const FROADS=()=>{const ox=Math.cos(FTH),oy=Math.sin(FTH);
  /* 마을 자리: 산자락(산 기운 .08~.32), 들보다 한두 단 높지 않은 곳, 서로 멀리 */
  const nv=Sc>1.2?4:3;for(let k=0;k<nv;k++){let best=-1,bs=-1e9;for(let t=0;t<900;t++){const i=(R()*NN)|0;if(ocean[i]||terr[i]===TWA||cd[i]<5||MT[i]<.06||MT[i]>.3||LVL[i]>3)continue;const x=i%N,y=(i/N)|0;let dm=99;for(const [a,b] of VIL)dm=Math.min(dm,Math.hypot(a-x,b-y));if(VIL.length&&dm<24*Sc)continue;const mN=MT[id(x,Math.max(0,y-6))]||0,mS=MT[id(x,Math.min(N-1,y+6))]||0,sc=dm+R()*6+(mN-mS)*40;/* 배산임수: 뒤(북)는 산, 앞(남)은 들 */if(sc>bs){bs=sc;best=i;}}if(best>=0)VIL.push([best%N,(best/N)|0]);}
  /* 지방도: 열린 쪽 바닷가에서 가장 안쪽 마을까지 */
  let m0=-1,md=1e9;for(let i=0;i<NN;i++){if(ocean[i]||cd[i]!==2||terr[i]===TWA)continue;const x=i%N,y=(i/N)|0,d=Math.hypot(x-(cx+ox*FMC*1.6),y-(cy+oy*FMC*1.6));if(d<md){md=d;m0=i;}}
  if(m0>=0&&VIL.length){VIL.sort((a,b)=>Math.hypot(b[0]-m0%N,b[1]-((m0/N)|0))-Math.hypot(a[0]-m0%N,a[1]-((m0/N)|0)));const far=VIL[0],g=id(far[0],far[1]),P=route(m0,i=>i===g);if(P)for(const j of P)kind[j]=K.ROAD;}
  /* 나머지 마을 → 가까운 길로 이어 붙인다 */
  for(const [vx,vy] of VIL.slice(1)){const P=route(id(vx,vy),i=>kind[i]===K.ROAD);if(P)for(const j of P)kind[j]=K.ROAD;}
  /* 마을 안길: 중심에서 두세 갈래, 짧게 */
  for(const [vx,vy] of VIL){const nl=2+((R()*2)|0);for(let k=0;k<nl;k++){let x=vx,y=vy,d=(R()*4)|0;const L=5+((R()*5)|0);for(let st=0;st<L;st++){if(st===((L/2)|0)&&R()<.6)d=(d+(R()<.5?1:3))%4;const xx=x+D4[d][0],yy=y+D4[d][1];if(!In(xx,yy))break;const j=id(xx,yy);if(ocean[j]||cd[j]<2||terr[j]===TWA||MT[j]>.42||Math.abs(LVL[j]-LVL[id(x,y)])>1)break;kind[j]=K.ROAD;x=xx;y=yy;}}}};
 if(type==='forest'){/* winding lanes between the villages, plus a loop near each */
  const lane=(a,b)=>{let x=a[0],y=a[1],g=0;while((x!==b[0]||y!==b[1])&&g++<400){const i=id(x,y);if(land(i))kind[i]=K.ROAD;const dx=Math.sign(b[0]-x),dy=Math.sign(b[1]-y);if(dx&&(!dy||R()<.5))x+=dx;else y+=dy;}};
  const vils=[...centres];for(let k=0;k<3;k++){for(let t=0;t<200;t++){const i=(R()*NN)|0;if(land(i)&&cd[i]>6&&!water(i)){vils.push([i%N,(i/N)|0]);break;}}}
  for(let k=1;k<vils.length;k++)lane(vils[k-1],vils[k]);for(const [a,b] of vils){lane([a-4,b-3],[a+4,b-3]);lane([a+4,b-3],[a+4,b+3]);lane([a+4,b+3],[a-4,b+3]);lane([a-4,b+3],[a-4,b-3]);}
 }else if(FV){FROADS();}else{const S={metro:7,city:8,ind:9,farm:11}[type]+(V4&&T0==='resort'?3:0)/* v4 휴양섬: 블록이 커서 길이 드물다 */,ox=(R()*S)|0,oy=(R()*S)|0;
  /* v2: 큰 시설 자리를 길 격자보다 먼저 잡는다 — 실제 크기 비율로 커진 시설(경기장 19×17, 놀이공원 16×16, 대학 8×8 …)이 8칸 블록에 갇히지 않게.
     [시설(번호=복합 시설, 이름=신규 건물), 가로, 세로, 중심에서 거리 하한·상한(시가지 반지름 비)] — 역은 도심, 경기장·놀이공원·극장은 변두리 */
  /* 17판 도로 위계 — 간선을 먼저 곧게 잡는다: 차로 하나가 반 칸이라 1칸 = 왕복 2차로(이면도로), 2칸 = 왕복 4차로(보조간선), 3칸 = 왕복 6차로(간선, 편도 3차로).
     중심을 지나는 가로·세로 두 줄(시가지가 더 길게 뻗은 쪽이 간선 — 128칸 이상 도시·공업 섬은 3칸, 그 밖은 2칸 · 다른 쪽은 2칸), 다른 중심들도 2칸 두 줄. 시가지(dev) 끝까지만 뻗고, 물·바다는 건너지 않는다.
     ART: [축(1 가로·2 세로), 시작, 끝, 폭 첫 줄, 폭] · RSV 3 = 간선 칸(큰 시설이 피한다) · ABUF = 간선 옆 두 줄(1 가로 간선 옆·2 세로 간선 옆: 나란한 이면도로·큰 시설을 두지 않는다) */
  /* 24판(2026-12-15) 지상 철도: 간선보다 먼저 선로 한 줄을 곧게 잡는다 — 첫 중심 근처를 지나는 가로(또는 세로) 줄 가운데, 같은 단 땅이 가장 길게 이어지는 줄(더 낮은 땅·강은 다리로 건너고, 더 높은 땅·바다에서 멈춘다).
     간선이 지나는 중심 줄과는 4칸 넘게 떨어뜨려 길과 나란히 겹치지 않게. RSV 6 = 선로 칸(큰 시설이 피하고, 길은 직각으로만 건넌다) */
  if(ver>=24&&(T0==='city'||T0==='port')&&centres.length&&(ver<34||N>=128)/* 34판(2026-12-21): 철도는 보통(128칸) 이상 넓은 섬에만 */){const [cx0,cy0]=centres[0];let best=null;
   for(const ax of [1,2])for(let off=-14;off<=14;off++){const r=(ax===1?cy0:cx0)+off;if(r<6||r>N-7)continue;if(centres.some(([px,py])=>Math.abs((ax===1?py:px)-r)<4||Math.abs((ax===1?py:px)+1-r)<4))continue;
    const at=t=>ax===1?id(t,r):id(r,t),inb=t=>t>3&&t<N-4,p0=ax===1?cx0:cy0;if(!land(at(p0))||water(at(p0)))continue;const Lr=LVL[at(p0)],ok=t=>{if(!inb(t))return 0;const j=at(t);if(ocean[j]||!land(j))return 0;if(water(j)||LVL[j]<Lr)return 2;return LVL[j]===Lr?1:0;};
    let a=p0,b=p0;for(const sg of [1,-1]){let t=p0;while(ok(t+sg))t+=sg;if(sg>0)b=t;else a=t;}while(b>p0&&ok(b)!==1)b--;while(a<p0&&ok(a)!==1)a++;let g=0,br=0;for(let t=a;t<=b;t++){if(ok(t)===1)g++;else br++;}
    const sc=g-br*1.5-Math.abs(off)*.6;if(b-a>=(ver>=34?34:22)&&(!best||sc>best.sc))best={ax,r,a,b,Lr,sc};/* 34판: 양 끝 역 둘(8칸씩) + 사이 16칸 이상 */}
   if(best){const {ax,r,a,b,Lr}=best,at=t=>ax===1?id(t,r):id(r,t);for(let t=a;t<=b;t++)RSV[at(t)]=6;RAIL=[ax,r,a,b,Lr];if(ver>=25){/* 25판(2026-12-16): 철교(물·낮은 땅을 건너는 칸)와 그 앞뒤 3칸에선 길이 선로를 건너지 않는다 — 다리 위 건널목이 없어지고 강 철교를 물 위로 올릴 비탈 자리가 남는다 */RNX=new Uint8Array(NN);for(let t=a;t<=b;t++){const j=at(t);if(water(j)||LVL[j]<Lr)for(let k=t-3;k<=t+3;k++)if(k>=a&&k<=b)RNX[at(k)]=1;}}}}
  if(ver>=17){const line=(px,py,ax,w)=>{const c0=(ax===1?py:px)-(w>=3?1:0),okT=t=>{for(let q=0;q<w;q++){const x=ax===1?t:c0+q,y=ax===1?c0+q:t;if(!In(x,y)||x<3||y<3||x>N-4||y>N-4)return false;const j=id(x,y);if(!land(j)||cd[j]<3||RSV[j]===1||RSV[j]===2)return false;}return true;},dry=t=>{for(let q=0;q<w;q++)if(water(ax===1?id(t,c0+q):id(c0+q,t)))return false;return true;},dv=t=>dry(t)&&(dev(ax===1?t:c0,ax===1?c0:t)||dev(ax===1?t:c0+w-1,ax===1?c0+w-1:t)),p0=ax===1?px:py;
     if(!okT(p0)||!dry(p0)||ART.some(B=>B[0]===ax&&Math.abs(B[3]-c0)<12&&p0>=B[1]-6&&p0<=B[2]+6))return;/* 나란한 간선이 가까이 있으면 내지 않는다 */let a=p0,b=p0;for(const sg of [1,-1]){let t=p0,last=p0,gap=0,wet=0;for(;;){t+=sg;if(!okT(t))break;if(dv(t)){last=t;gap=0;wet=0;}else if(!dry(t)){if(++wet>14)break;/* 강은 다리로 건넌다 */}else if(++gap>3)break;}if(sg>0)b=last;else a=last;}for(const B of ART)if(B[0]===ax&&Math.abs(B[3]-c0)<12){if(p0<B[1])b=Math.min(b,B[1]-5);else if(p0>B[2])a=Math.max(a,B[2]+5);}if(b-a<12)return;ART.push([ax,a,b,c0,w]);
     for(let t=a;t<=b;t++){for(let q=0;q<w;q++)RSV[ax===1?id(t,c0+q):id(c0+q,t)]=3;for(const q of [-2,-1,w,w+1]){const x=ax===1?t:c0+q,y=ax===1?c0+q:t;if(In(x,y))ABUF[id(x,y)]|=ax;}}};
    const ext=(px,py,ax)=>{let n=0;for(const sg of [1,-1])for(let t=1;t<90;t++){const x=ax===1?px+sg*t:px,y=ax===1?py:py+sg*t;if(!In(x,y)||!dev(x,y))break;n++;}return n;};
    centres.forEach(([px,py],k)=>{const ex=ext(px,py,1),ey=ext(px,py,2),big=k===0&&N>=128&&(type==='city'||type==='metro'||type==='ind'),m=ex>=ey?1:2;if(k>0&&N<128)return;line(px,py,m,k===0?(big&&ver<22?3:2):2)/* 22판(2026-12-14): 자연 생성은 왕복 4차로(2칸)까지 — 6차로는 편집으로만 */;if(N>=112||k===0)line(px,py,3-m,2);});}
  if(V2){const WANT=V3&&T0==='port'?[[2,8,5,.05,.5],[3,8,8,.3,.9],['hypermarket',7,5,.35,1],['containerYard',2,2,0,9,1],['containerYard',2,2,0,9,1],['oilTanks',2,2,0,9,1],['coldStore',2,1,0,9,1],['truckDepot',2,1,0,9,1],['lighthouse',1,1,0,9,1]]
   :V3&&T0==='resort'?[...(V4?[[4,26,26,.1,1.6]]:[]),['hotel',4,2,0,9,1],['hotel',4,2,0,9,1],['hotel',4,2,0,9,1],['aquarium',3,3,0,9,1],['waterpark',3,3,.2,1.2],['lighthouse',1,1,0,9,1],[2,8,5,.05,.6]]
   :{metro:[[0,19,17,.5,1.1],[3,8,8,.3,.9],[2,8,5,.05,.5],['arena',10,10,.35,1],['hypermarket',7,5,.35,1]],city:[...(V4?[]:[[4,16,16,.5,1.15]]),[3,8,8,.3,.9],[2,8,5,.05,.5],['hypermarket',7,5,.35,1],['driveIn',6,6,.6,1.2]],ind:[[5,5,4,.15,.9],['carPlant',6,4,.15,1],['fab',5,4,.15,1],['hypermarket',7,5,.3,1]]}[type]||[];
   if(V5){/* 커진 건물: 칸 수 고치고, 5칸 넘는 건물은 여기서 자리를 따로 잡는다 */const SZ5={hotel:[6,3],lighthouse:[2,2],containerYard:[6,6],truckDepot:[5,3]};for(const w of WANT)if(SZ5[w[0]]){w[1]=SZ5[w[0]][0];w[2]=SZ5[w[0]][1];}
    const ADD=T0==='port'?[['ferry',6,5,0,9,1]]:T0==='resort'?[['ferry',6,5,0,9,1],['tennis',6,3,.2,1.4],['miniGolf',4,4,.2,1.4]]
     :{metro:[['dept',6,6,.05,.5],['hotel',6,3,.05,.6],['hotel',6,3,.1,.7],['convention',7,4,.2,.7],['mixedTower',5,5,.1,.6],['mixedTower',5,5,.2,.8],['terraceApt',5,5,.4,1],['ballpark',12,12,.6,1.2],['basketball',6,3,.3,1],['tennis',6,3,.3,1],['iceRink',5,5,.3,.9]],
       city:[['dept',6,6,.05,.6],['hotel',6,3,.05,.7],['convention',7,4,.2,.8],['mixedTower',5,5,.1,.7],['terraceApt',5,5,.3,1],['basketball',6,3,.3,1],['tennis',6,3,.4,1.1],['natatorium',5,2,.3,1],['iceRink',5,5,.3,1],['golfRange',7,5,.6,1.2]],
       ind:[['containerYard',6,6,.2,1],['cementPlant',5,5,.2,1],['chemTanks',5,5,.3,1],['paperMill',5,5,.2,1],['dairy',5,3,.2,1],['bakery',5,3,.2,1],['truckDepot',5,3,.2,1],['foundry',5,2,.2,1]]}[type]||[];WANT.push(...ADD);
    if(V6){const SZ6={arena:[16,16],containerYard:[14,14],ballpark:[17,17],convention:[9,6]};for(const w of WANT)if(SZ6[w[0]]){w[1]=SZ6[w[0]][0];w[2]=SZ6[w[0]][1];}WANT.push(...({metro:[['twinTower',6,6,0,.5],['roundTower',5,5,.05,.6],['bankHQ',5,3,.05,.6],['datacenter',6,4,.4,1]],city:[['bankHQ',5,3,.05,.6],['roundTower',5,5,.05,.6],['datacenter',6,4,.4,1.1]]}[type]||[]));}
    if(V7&&T0!=='port'&&T0!=='resort')WANT.push(...({metro:[['kinder',5,4,.25,.8],['kinder',5,4,.5,1]],city:[['kinder',5,4,.2,.8],['kinder',5,4,.5,1.1]],ind:[['kinder',5,4,.3,1]]}[type]||[]),...({metro:[['schoolH',12,10,.45,1.1],['schoolM',11,9,.35,1],['schoolE',11,9,.25,.9],['library',5,4,.1,.6]],city:[['schoolH',12,10,.5,1.15],['schoolM',11,9,.4,1.05],['schoolE',11,9,.25,.9],['library',5,4,.1,.6]],ind:[['schoolE',11,9,.3,1.1]]}[type]||[]));
    if(V8&&T0!=='port'&&T0!=='resort')WANT.push(...({metro:[['cityHall',10,8,.05,.55],['hospital',10,8,.3,.95],['court',8,6,.15,.7],['policeHQ',6,5,.15,.8],['fireHQ',6,4,.25,.9],['museum',8,5,.3,1],['artMuseum',6,5,.2,.9],['gymnasium',6,5,.4,1.1],['terminal',8,5,.3,1],['cinema',5,4,.1,.7],['substation',5,4,.7,1.3],['postOffice',3,2,.1,.8],['community',3,3,.2,.8],['community',3,3,.5,1.1],['health',4,3,.2,.9]],city:[['district',8,6,.05,.55],['hospital',10,8,.35,1],['policeHQ',6,5,.15,.8],['fireHQ',6,4,.25,.9],['artMuseum',6,5,.25,.9],['gymnasium',6,5,.4,1.1],['terminal',8,5,.3,1],['cinema',5,4,.1,.7],['substation',5,4,.7,1.3],['waterPlant',7,5,.8,1.4],['postOffice',3,2,.1,.8],['community',3,3,.2,.8],['community',3,3,.5,1.1],['health',4,3,.2,.9]],ind:[['powerPlant',10,7,.4,1.3],['substation',5,4,.3,1.2],['waterPlant',7,5,.6,1.4],['fireHQ',6,4,.2,.9],['postOffice',3,2,.1,.8],['community',3,3,.2,.9]]}[type]||[]));
    if(V9&&T0!=='port'&&T0!=='resort')WANT.push(...({metro:[['aptD',12,10,.3,.9],['aptH',12,10,.45,1.1],['aptH',12,10,.6,1.2]],city:[['aptH',12,10,.4,1.05],['aptD',12,10,.5,1.15],['aptH',12,10,.6,1.25]],ind:[['aptH',12,10,.5,1.2]]}[type]||[]));
    if(ver>=11&&T0!=='port'&&T0!=='resort')WANT.push(...({metro:[['kic',8,6,.3,.9]],city:[['kic',8,6,.4,1]],ind:[['kic',8,6,.2,.9]]}[type]||[]));
    if(ver>=18&&T0==='port')WANT.push([5,5,4,.15,.9],['carPlant',6,4,.15,1],['fab',5,4,.15,1],['cementPlant',5,5,.2,1],['chemTanks',5,5,.3,1],['powerPlant',10,7,.4,1.3],['paperMill',5,5,.2,1],['dairy',5,3,.2,1],['bakery',5,3,.2,1],['foundry',5,2,.2,1],['substation',5,4,.3,1.2]);/* 18판: 항구도시가 공업 시설을 품는다 */
    if(ver>=28){for(let k=WANT.length-1;k>=0;k--)if(['miniGolf','natatorium'].includes(WANT[k][0]))WANT.splice(k,1);if(type==='city'||type==='metro'){WANT.unshift(['nightMarketCx',11,7,.15,.9]);WANT.push(['viewTower',4,4,.5,1.3],['festival',6,5,.2,1]);}}/* 28판(2026-12-18): 미니골프·실내수영장 삭제, 야시장 템플릿(9×6)·전망타워(4×4) */if(ver>=29){/* 29판(2026-12-18): 여객선 터미널 12×6 — 긴 변 하나가 바다를 보는 자리에만(가로·세로 두 방향으로 찾는다), 뒤(물 쪽)에 잔교·여객선 */const A=WANT.find(w=>w[0]==='ferry');if(A){A[1]=12;A[2]=6;WANT.splice(WANT.indexOf(A),1);WANT.unshift(A,['ferry',6,12,0,9,1,A]);/* 물가 자리를 먼저 고르게 맨 앞으로. 물가 자리가 없는 섬엔 놓지 않는다 */}}if(ver>=29&&(type==='city'||type==='metro')){let k=0;while(WANT[k]&&WANT[k][0]==='ferry')k++;WANT.splice(k,0,['botanicCx',30,24,.3,1.6]);}/* 29판: 식물원은 템플릿 30×24(대온실·주제 정원·호수) — 큰 자리가 필요해 앞쪽에서 잡는다 */if(ver>=31&&(T0==='resort'||type==='farm')&&R()<.8)WANT.push(['campCx',22,15,.7,2.6]);/* 31판: 오토캠핑장 템플릿 22×15(둘레 숲 띠 포함) — 휴양섬·농촌의 시가지 밖 숲속에 절반쯤 */if(ver>=28)for(const w of WANT){if(w[0]==='iceRink'){w[1]=12;w[2]=8;}else if(w[0]==='golfRange'){w[1]=12;w[2]=7;}}/* 28판(2026-12-17, main의 26·27판과 겹쳐 28로): 스케이트장 12×8(링크 9×5칸·매표대여동·카페·정빙기 차고·관람석)·골프연습장 12×7(긴 마당·높은 그물) — 실제의 60~70% */
    if(ver>=12)for(const w of WANT)if(w[0]==='aptH'||w[0]==='aptD'){/* 아파트 단지는 템플릿(16×12): 동·문주·지하주차장 입구·놀이터 등을 따로 놓는다 */w[0]=w[0]==='aptH'?'aptCx':'aptCxD';w[1]=ver>=13?18:16;w[2]=ver>=13?14:12;/* ver 13: 18×14로 넓혀 단지 조경(연못 정원·산책로·화단) */}}
   /* 바닷가 시설(6번째 값 1: 항구·호텔·등대)은 도심에서 가장 가까운 바닷가(HP) 둘레에 모은다 */let HP=null;{let bd=1e9;for(let i=0;i<NN;i++){if(cd[i]!==3||water(i))continue;const dd=Math.hypot(i%N-centres[0][0],((i/N)|0)-centres[0][1]);if(dd<bd){bd=dd;HP=[i%N,(i/N)|0];}}}
   /* 16판: 아파트 단지를 앞쪽에서 잡고(맨 끝이라 다른 시설이 땅을 다 차지한 뒤여서 거의 못 들어가던 것), 18×14 자리가 없으면 16×12 틀로 한 번 더 찾는다 */if(ver>=16){let A=WANT.filter(w=>/^aptCx/.test(String(w[0])));for(const w of A)WANT.splice(WANT.indexOf(w),1);A=A.slice(0,N<128?1:N<144?2:3);/* 작은 섬은 단지 수를 줄인다(128칸 미만 1곳, 144칸 미만 2곳) *//* 순서: 역·청사 → 단지 한 곳 → 그 밖의 꼭 있어야 하는 공공시설(병원·경찰·소방·터미널·발전·정수·변전) → 학교 → 나머지 단지 → 나머지 */const TOP=new Set([2,'cityHall','district']),ESS=new Set(['hospital','policeHQ','fireHQ','terminal','powerPlant','waterPlant','substation']),fb=w=>[w,[w[0],16,12,w[3],w[4],undefined,w]],E0=WANT.filter(w=>TOP.has(w[0])),E1=WANT.filter(w=>ESS.has(w[0])),SCH=new Set(['schoolE','schoolM','schoolH']),ES=WANT.filter(w=>SCH.has(w[0])),E2=WANT.filter(w=>!TOP.has(w[0])&&!ESS.has(w[0])&&!SCH.has(w[0]));WANT.length=0;WANT.push(...E0,...A.slice(0,1).flatMap(fb),...E1,...ES,...A.slice(1).flatMap(fb),...E2);}
   /* 29판(2026-12-19): 휴양섬은 식물원을 맨 먼저 잡는다 — 30×24 자리는 다른 시설이 들어선 뒤엔 거의 남지 않는다 */if(ver>=29&&T0==='resort'){const b=WANT.find(w=>w[0]==='botanicCx');if(b){WANT.splice(WANT.indexOf(b),1);WANT.unshift(b);}}
   /* 30판(2026-12-19): 휴양섬의 큰 볼거리는 섬마다 무작위 — 놀이공원 먼저(50%)·식물원 먼저(30%)·둘 다(20%). '먼저'인 쪽 자리가 없을 때만 다른 쪽을 놓는다(둘 다 없는 섬을 줄인다) */if(ver>=30&&T0==='resort'){const r=R(),a=WANT.find(w=>w[0]===4),b=WANT.find(w=>w[0]==='botanicCx');if(a&&b){WANT.splice(WANT.indexOf(a),1);WANT.splice(WANT.indexOf(b),1);if(r<.5){b[6]=a;WANT.unshift(a,b);}else if(r<.8){a[6]=b;WANT.unshift(b,a);}else WANT.unshift(b,a);}}
   /* 24판: 역은 선로 위에(선로 = 역 뒤쪽 둘째 줄) — 가로 선로면 8×5 앞쪽 +z, 세로 선로면 5×8 앞쪽 +x. 첫 중심에 가까운 자리 */
   if(ver>=34&&RAIL){/* 34판(2026-12-21): 철도 양 끝에 역을 하나씩(종착역) — 선로는 첫 역 머리부터 끝 역 끝까지. 두 역 자리가 안 나오면 철도도 역도 없다 */const [ax,r,a,b,Lr]=RAIL,w=ax===1?8:5,d=ax===1?5:8;
    const fit=t=>{const x0=ax===1?t:r-1,y0=ax===1?r-1:t;let mn=99,mx=0;for(let yy=y0-1;yy<=y0+d;yy++)for(let xx=x0-1;xx<=x0+w;xx++){if(!In(xx,yy))return null;const j=id(xx,yy),inn=xx>=x0&&xx<x0+w&&yy>=y0&&yy<y0+d,onr=ax===1?yy===r:xx===r;if(!land(j)||water(j)||RSV[j]===1||RSV[j]===2||(inn&&RSV[j]===3))return null;if(onr&&inn&&LVL[j]!==Lr)return null;const L=LVL[j];if(L<mn)mn=L;if(L>mx)mx=L;}return mx-mn>1?null:[x0,y0];};
    let tA=-1,tB=-1;{const F=[];for(let t=a;t+8<=b;t++)if(fit(t))F.push(t);if(F.length&&F[F.length-1]-F[0]>=24){tA=F[0];tB=F[F.length-1];}}/* 들어갈 수 있는 자리 중 가장 먼 둘 — 두 역 사이 16칸 이상 */
    const at=t=>ax===1?id(t,r):id(r,t);
    if(tA>=0&&tB>=0){for(const t of [tA,tB]){const [x0,y0]=fit(t);for(let yy=y0-1;yy<=y0+d;yy++)for(let xx=x0-1;xx<=x0+w;xx++){const j=id(xx,yy),inn=xx>=x0&&xx<x0+w&&yy>=y0&&yy<y0+d;if(inn)RSV[j]=1;else if(RSV[j]!==3)RSV[j]=2;LVL[j]=Lr;}RSL.push([2,x0,y0,w,d,ax===1?'z+':'x+']);}
     for(let t=a;t<=b;t++)if((t<tA||t>tB+7)&&RSV[at(t)]===6){RSV[at(t)]=0;if(RNX)RNX[at(t)]=0;}RAIL=[ax,r,tA,tB+7,Lr,tA,tA+7,tB,tB+7];}
    else{for(let t=a;t<=b;t++)if(RSV[at(t)]===6)RSV[at(t)]=0;if(RNX)RNX.fill(0);RAIL=null;}}
  else   if(RAIL&&WANT.some(w=>w[0]===2)){const [ax,r,a,b,Lr]=RAIL,w=ax===1?8:5,d=ax===1?5:8;let bs=-1e9,bp=null;for(let t=a+1;t+8<=b;t++){const x0=ax===1?t:r-1,y0=ax===1?r-1:t;let ok=true,mn=99,mx=0;
     for(let yy=y0-1;yy<=y0+d&&ok;yy++)for(let xx=x0-1;xx<=x0+w;xx++){if(!In(xx,yy)){ok=false;break;}const j=id(xx,yy),inn=xx>=x0&&xx<x0+w&&yy>=y0&&yy<y0+d,onr=ax===1?yy===r:xx===r;if(!land(j)||water(j)||RSV[j]===1||RSV[j]===2||(inn&&RSV[j]===3)){ok=false;break;}if(onr&&inn&&LVL[j]!==Lr){ok=false;break;}const L=LVL[j];if(L<mn)mn=L;if(L>mx)mx=L;}
     if(!ok||mx-mn>1)continue;const sc=-Math.hypot(x0+w/2-centres[0][0],y0+d/2-centres[0][1]);if(sc>bs){bs=sc;bp=[x0,y0];}}
    if(bp){const [x0,y0]=bp;for(let yy=y0-1;yy<=y0+d;yy++)for(let xx=x0-1;xx<=x0+w;xx++){const j=id(xx,yy),inn=xx>=x0&&xx<x0+w&&yy>=y0&&yy<y0+d;if(inn)RSV[j]=1;else if(RSV[j]!==3)RSV[j]=2;LVL[j]=Lr;}RSL.push([2,x0,y0,w,d,ax===1?'z+':'x+']);RAIL.push(ax===1?x0:y0,(ax===1?x0:y0)+7);}
    else{for(let t=a;t<=b;t++){const j=ax===1?id(t,r):id(r,t);if(RSV[j]===6)RSV[j]=0;}RAIL=null;}}
  if(ver>=26&&RAIL){/* 26판(2026-12-17): 강 철교는 앞뒤 5칸 비탈로 차 높이만큼 올려 길이 그 밑(물 위 칸)으로 지나가게 한다 — 비탈 칸엔 건널목을 두지 않는다. 비탈 자리가 모자라면(역·선로 끝) 25판처럼 철교 둘레 3칸에서 길이 건너지 않는다 */
   const [ax,r,a,b,Lr]=RAIL,at=t=>ax===1?id(t,r):id(r,t),br=t=>water(at(t))||LVL[at(t)]<Lr,st=t=>RSV[at(t)]===1,K=5;RNX=new Uint8Array(NN);
   for(let p=a;p<=b;p++){if(!br(p))continue;let q=p;while(q+1<=b&&br(q+1))q++;let wt=false;for(let t=p;t<=q;t++)if(water(at(t)))wt=true;
    const fr=(t0,sg)=>{let c=0;for(let t=t0;t>=a&&t<=b&&c<K;t+=sg){if(br(t)||st(t))break;c++;}return c;};
    if(wt&&fr(p-1,-1)>=K&&fr(q+1,1)>=K){for(let k=1;k<=K;k++){RNX[at(p-k)]=1;RNX[at(q+k)]=1;}}else for(let k=p-3;k<=q+3;k++)if(k>=a&&k<=b)RNX[at(k)]=1;p=q;}}
   for(const W0 of WANT){const [f,w,d,r0,r1,co,alt]=W0;if(alt&&alt.done)continue;if(f===2&&RSL.some(q=>q[0]===2))continue;/* 24판: 역은 선로 위에 먼저 놓였다 */if(f===2&&ver>=32)continue;/* 32판(2026-12-20): 역은 지상 선로 위에만 — 선로가 없는 섬(휴양섬·선로 자리를 못 찾은 섬)엔 역을 두지 않는다(옛 고가역 삭제) */let best=null,bs=-1e9;for(let y0=4;y0+d<N-4;y0++)for(let x0=4;x0+w<N-4;x0++){const cr=cdist(x0+w/2,y0+d/2)/RAD;if(!co&&(cr<r0||cr>r1))continue;if(co&&(!HP||Math.hypot(x0+w/2-HP[0],y0+d/2-HP[1])>30*Sc*(ver>=29&&f==='ferry'&&!W0[7]?9:1)))continue;/* 29판 여객선 터미널은 섬 어느 바닷가든 */let ok=true,mn=99,mx=0,dv=0,tot=0,cmin=99,shr=0,fdr=null,fsc=0,fwc=0;if(ver>=29&&f==='ferry'&&!W0[7]){/* 뒤 가운데 4칸 바로 밖(둘레 길 너머 1~3칸)에 바다가 있어야 한다 — 거기에 잔교를 놓는다 */const oc=(x,y)=>{if(!In(x,y))return 0;const j=id(x,y);return water(j)||(shape==='sea'&&ocean[j]&&Math.hypot(x-cx,y-cy)/(44*Sc)+(fbm(x/18/Sc+7,y/18/Sc)-.5)*.3<1)?1:0;}/* 진짜 물: 강·호수, 바다섬의 바다(섬 밖 하늘은 아님) */,hz=w>=d,sd=(sg)=>{let n=0;for(let t=0;t<(hz?w:d);t++){let hit=0;for(let k=2;k<=4&&!hit;k++){const x=hz?x0+t:(sg<0?x0-k:x0+w-1+k),y=hz?(sg<0?y0-k:y0+d-1+k):y0+t;if(oc(x,y))hit=k;}const mid=t>=(hz?w:d)/2-2&&t<(hz?w:d)/2+2;if(mid&&hit!==2&&!(shape==='sea'&&hit===3))return -1;/* 가운데 4칸은 둘레 길 바로 밖이 물(바다섬은 한 칸 떨어져도 — 그 칸은 놓을 때 바다로 판다) */if(hit)n++;}return n;},c0=sd(-1),c1=sd(1),wc=Math.max(c0,c1);fwc=wc;fdr=hz?(c0>=c1?'z+':'z-'):(c0>=c1?'x+':'x-');fsc=wc*.4;}
     for(let yy=y0-1;yy<=y0+d&&ok;yy++)for(let xx=x0-1;xx<=x0+w;xx++){const j=id(xx,yy);if(ver>=23&&RSV[j]===2&&(xx<x0||yy<y0||xx>=x0+w||yy>=y0+d)&&!ABUF[j]&&!water(j)){shr++;const L=LVL[j];if(L<mn)mn=L;if(L>mx)mx=L;if(mx-mn>1){ok=false;break;}tot++;dv++;continue;}/* 23판(2026-12-14): 둘레 길은 이웃 시설과 나눠 쓴다 — 시설끼리 길 하나를 사이에 두고 맞붙는다 */if(!land(j)||water(j)||cd[j]<(fdr?1:co?2:3)/* 29판 여객선 터미널: 둘레 길이 물가에 바로 닿아도 된다 */||RSV[j]||ABUF[j]){ok=false;break;}const L=LVL[j];if(L<mn)mn=L;if(L>mx)mx=L;if(mx-mn>(ver>=29&&f==='botanicCx'?3:ver>=31&&f==='campCx'?2:(V4&&f===4)||(ver>=29&&f==='ferry')?2:1)){ok=false;break;}tot++;if(dev(xx,yy))dv++;if(cd[j]<cmin)cmin=cd[j];}
     if(!ok||(!co&&dv<tot*(ver>=29&&f==='botanicCx'?.12:ver>=31&&f==='campCx'?0/* 캠핑장은 시가지 밖 숲에 */:(V4&&f===4)?.3:.6))||(co&&cmin>3&&!fdr))continue;/* 둘레 바깥 한 줄이 한 단 넘게 낮으면 둘레 길이 깎여 내려가므로 뺀다 */for(let yy=y0-2;yy<=y0+d+1&&ok;yy++)for(let xx=x0-2;xx<=x0+w+1;xx++){if(yy>y0-2&&yy<y0+d+1&&xx>x0-2&&xx<x0+w+1)continue;const j=id(xx,yy);if(co&&ocean[j])continue;if(!land(j)||LVL[j]<mn-1||(ver>=17&&RSV[j]===2&&!(ver>=23&&RSV[id(Math.min(Math.max(xx,x0-1),x0+w),Math.min(Math.max(yy,y0-1),y0+d))]===2))/* 17판: 다른 시설의 둘레 길과 맞붙지 않게(두 줄짜리 길이 되어 버린다). 23판: 바로 안쪽 칸도 나눠 쓰는 둘레 길이면 같은 길이라 괜찮다 */){ok=false;break;}}if(!ok)continue;
     if(fdr&&fwc<0)continue;
     const sc=co?-(mx-mn)*3-Math.hypot(x0+w/2-HP[0],y0+d/2-HP[1])*.25+R()*.5+fsc:-(mx-mn)*3-Math.abs(cr-(r0+r1)/2)*4+R()*.5+(ver>=23?shr*.35:0)/* 23판: 길을 많이 나눠 쓰는 자리(이웃 시설에 붙는 자리)를 고른다 */-(ver>=31&&f==='campCx'?dv/Math.max(1,tot)*12+shr*.7:0)/* 31판 캠핑장: 도심이 아니라 숲속 — 시가지 칸이 적고 다른 시설과 떨어진 자리를 고른다 */;if(sc>bs){bs=sc;best=[x0,y0,mn,fdr];}}
    if(!best)continue;const [x0,y0,L0]=best;for(let yy=y0-1;yy<=y0+d;yy++)for(let xx=x0-1;xx<=x0+w;xx++){const j=id(xx,yy);if(ver>=23&&RSV[j]===2)continue;/* 나눠 쓰는 둘레 길은 먼저 놓인 높이 그대로 */RSV[j]=xx>=x0&&xx<x0+w&&yy>=y0&&yy<y0+d?1:2;LVL[j]=L0;}if(best[3]&&shape==='sea'){const hz=w>=d,sg=best[3]==='z+'||best[3]==='x+'?-1:1,n=hz?w:d;for(let t=n/2-2;t<n/2+2;t++){const x=hz?x0+t:(sg<0?x0-2:x0+w+1),y=hz?(sg<0?y0-2:y0+d+1):y0+t,j=id(x,y);if(In(x,y)&&!ocean[j]&&!RSV[j])ocean[j]=1;}}RSL.push(best[3]?[f,x0,y0,w,d,best[3]]:[f,x0,y0,w,d]);if(ver>=31&&f==='campCx'){CAMPH=new Uint8Array(NN);for(let yy=y0-7;yy<y0+d+7;yy++)for(let xx=x0-7;xx<x0+w+7;xx++)if(In(xx,yy)&&(xx<x0-1||xx>x0+w||yy<y0-1||yy>y0+d))CAMPH[id(xx,yy)]=1;}W0.done=1;}
   relax();}
  if(V3){/* v3 비정형 시가지: 동네(가장 가까운 중심)마다 블록 가로·세로 크기와 기준선이 따로라 동네 경계에서 길이 어긋나 T자로 만난다.
     길 한 토막마다 가끔 한 칸 꺾이고(어긋난 네거리), 가끔 끊겨 두 블록이 한 블록이 된다. 간선도로는 비용 경로로 땅 모양을 따라 굽는다 */
   const DS=centres.map((_,k)=>({sx:S-1+((R()*3)|0),sy:S-1+((R()*3)|0),ox:(R()*12)|0,oy:(R()*12)|0,h:1+((R()*1e6)|0)}));
   const hh=(a,b,c)=>{let v=Math.imul(a,73856093)^Math.imul(b,19349663)^Math.imul(c,83492791);v=Math.imul(v^(v>>>13),1274126177);return ((v^(v>>>16))>>>0)/4294967296;};
   const dk=(x,y)=>{let bk=0,bm=1e9;for(let k=0;k<centres.length;k++){const v=Math.hypot(x-centres[k][0],y-centres[k][1])/CW[k]+(fbm(x/9+k*13,y/9)-.5)*10;if(v<bm){bm=v;bk=k;}}return bk;};
   for(let y=2;y<N-2;y++)for(let x=2;x<N-2;x++){const i=id(x,y);if(!land(i))continue;if(RSV[i]===1)continue;if(RSV[i]===2||RSV[i]===3){kind[i]=K.ROAD;continue;}/* 큰 시설 둘레는 차도 */if(!dev(x,y))continue;
    const D=DS[dk(x,y)],ux=x-D.ox+120,uy=y-D.oy+120,c=Math.floor(ux/D.sx),r=Math.floor(uy/D.sy),fx=ux-c*D.sx,fy=uy-r*D.sy;
    const jv=hh(D.h,c,r)<.28?1:0,jh=hh(D.h+7,r,c)<.28?1:0,dv=hh(D.h+3,c,r)<.17,dh=hh(D.h+5,r,c)<.17;
    const sideR=(ex,ey)=>{if(ver>=23){for(let k=1;k<=3;k++)for(const sg of [1,-1]){const xx=x+ex*k*sg,yy=y+ey*k*sg;if(In(xx,yy)&&(RSV[id(xx,yy)]===2||RSV[id(xx,yy)]===3))return true;}return false;}/* 23판(2026-12-14): 둘레 길·간선과 3칸 안에 나란한 길을 내지 않는다(폭 3칸 자투리 블록엔 인도만 남고 건물이 못 들어갔다) */return ver>=18&&(RSV[id(x+ex,y+ey)]===2||RSV[id(x-ex,y-ey)]===2);};/* 18판: 큰 시설 둘레 길 바로 옆에 나란한 길을 내지 않는다(두 줄로 붙은 길) */if((!(RSV[i]===6&&RAIL&&RAIL[0]===2)&&fx===jv&&!dv&&!(ABUF[i]&2)&&!sideR(1,0))||(!(RSV[i]===6&&RAIL&&RAIL[0]===1)&&fy===jh&&!dh&&!(ABUF[i]&1)&&!sideR(0,1)))kind[i]=K.ROAD;/* 간선 옆 두 줄에는 나란한 길을 내지 않는다(17판) */}
   const art=(a,goal)=>{const P=route(a,goal);if(P)for(const j of P)if(RSV[j]!==1)kind[j]=K.ROAD;};
   for(let k=1;k<centres.length;k++){const g=id(centres[k-1][0],centres[k-1][1]);art(id(centres[k][0],centres[k][1]),i=>i===g);}
   /* 중심에서 바닷가 쪽으로 두세 갈래 간선(17판부터는 위의 곧은 간선이 대신한다) */if(ver<17)for(const [a,b] of centres){const nr=2+((R()*2)|0),a0=R()*6.283;for(let q=0;q<nr;q++){const th=a0+q/nr*6.283+(R()-.5)*.6;let tx=a,ty=b;for(let st=0;st<120;st++){const xx=Math.round(a+Math.cos(th)*st),yy=Math.round(b+Math.sin(th)*st);if(!In(xx,yy)||!land(id(xx,yy))||cd[id(xx,yy)]<6*Sc)break;tx=xx;ty=yy;}if(Math.hypot(tx-a,ty-b)<10)continue;const g=id(tx,ty);art(id(a,b),i=>i===g);}}
   /* 막다른 짧은 꼬리(꺾임·끊김·시가지 끝에서 생긴 토막, 6칸까지)는 걷어 낸다 */for(let p=0;p<6;p++){const del=[];for(let i=0;i<NN;i++){if(!isR(i)||RSV[i])continue;const x=i%N,y=(i/N)|0;let n=0;for(const [dx,dy] of D4)if(In(x+dx,y+dy)&&isR(id(x+dx,y+dy)))n++;if(n<=1)del.push(i);}for(const i of del)kind[i]=0;}if(ver>=17)artTrim();
  }else{
  for(let y=2;y<N-2;y++)for(let x=2;x<N-2;x++){const i=id(x,y);if(!land(i))continue;if(RSV[i]===1)continue;if(RSV[i]===2){kind[i]=K.ROAD;continue;}/* 큰 시설 둘레는 차도 */if(((x-ox)%S===0||(y-oy)%S===0)&&dev(x,y))kind[i]=K.ROAD;}
  /* trunk roads from each centre to the others */for(let k=1;k<centres.length;k++){let [x,y]=centres[k-1];const [tx,ty]=centres[k];let g=0;while((x!==tx||y!==ty)&&g++<400){const i=id(x,y);if(land(i)&&RSV[i]!==1)kind[i]=K.ROAD;if(x!==tx)x+=Math.sign(tx-x);else y+=Math.sign(ty-y);}}}}
 /* roads never climb more than one level between neighbours: flatten along them */
 for(let p=0;p<3;p++)for(let i=0;i<NN;i++)if(isR(i)){const x=i%N,y=(i/N)|0;for(const [dx,dy] of D4){const k=id(x+dx,y+dy);if(isR(k)&&LVL[k]>LVL[i]+1)LVL[k]=LVL[i]+1;}}
 /* drop tiny road crumbs */
 {const lab=new Int32Array(NN).fill(-1);for(let i=0;i<NN;i++){if(!isR(i)||lab[i]>=0)continue;const q=[i],c=[i];lab[i]=i;while(q.length){const j=q.pop(),x=j%N,y=(j/N)|0;for(const [dx,dy] of D4){const k=id(x+dx,y+dy);if(In(x+dx,y+dy)&&isR(k)&&lab[k]<0){lab[k]=i;q.push(k);c.push(k);}}}if(c.length<8)for(const j of c)kind[j]=0;}}
 /* v3 대교: 떨어진 섬끼리 가장 짧은 곧은 바다 구간(양옆 한 칸도 바다)에 바다 위 차도를 놓고, 양끝을 섬 안 길에 잇는다. 작은 섬끼리는 잇지 않는다 */
 if(V3){const lab=new Int32Array(NN).fill(-1),cs=[];for(let i=0;i<NN;i++){if(ocean[i]||lab[i]>=0)continue;const q=[i];lab[i]=cs.length;for(let h=0;h<q.length;h++){const j=q[h],x=j%N,y=(j/N)|0;for(const [dx,dy] of D4){const xx=x+dx,yy=y+dy;if(!In(xx,yy))continue;const k=id(xx,yy);if(!ocean[k]&&lab[k]<0){lab[k]=cs.length;q.push(k);}}}cs.push(q.length);}
  if(cs.length>1){const E=new Map();for(let i=0;i<NN;i++){if(ocean[i]||cd[i]!==1||water(i))continue;const x=i%N,y=(i/N)|0;for(const [dx,dy] of D4){let g=0,xx=x+dx,yy=y+dy;while(In(xx,yy)&&ocean[id(xx,yy)]&&g<40){g++;xx+=dx;yy+=dy;}if(!g||!In(xx,yy)||ocean[id(xx,yy)])continue;const j=id(xx,yy),A=lab[i],B=lab[j];if(A===B||water(j)||cs[A]<30||cs[B]<30)continue;
     let ok=true;for(let st=1;st<=g&&ok;st++)for(const sg of [1,-1]){const px=x+dx*st+dy*sg,py=y+dy*st+dx*sg;if(In(px,py)&&!ocean[id(px,py)]){ok=false;break;}}if(!ok)continue;const key=Math.min(A,B)+','+Math.max(A,B),sc=g+(LVL[i]+LVL[j])*.5;if(!E.has(key)||E.get(key)[0]>sc)E.set(key,[sc,i,j,dx,dy,g,A,B]);}}
   const par=cs.map((_,k)=>k),fd=k=>par[k]===k?k:(par[k]=fd(par[k]));
   for(const [,i,j,dx,dy,g,A,B] of [...E.values()].sort((a,b)=>a[0]-b[0])){if(fd(A)===fd(B))continue;par[fd(A)]=fd(B);const x=i%N,y=(i/N)|0;for(let st=0;st<=g+1;st++)kind[id(x+dx*st,y+dy*st)]=K.ROAD;LVL[i]=Math.min(LVL[i],1);LVL[j]=Math.min(LVL[j],1);
    for(const e of [i,j]){const L=lab[e],P=route(e,k=>k!==e&&isR(k)&&lab[k]===L&&cd[k]>1);if(P)for(const k of P)kind[k]=K.ROAD;else{let m=-1,mc=0;for(let k=0;k<NN;k++)if(lab[k]===L&&cd[k]>mc&&!water(k)){mc=cd[k];m=k;}if(m>=0){const P2=route(e,k=>k===m);if(P2)for(const k of P2)kind[k]=K.ROAD;}}}}
   relax();for(let p=0;p<3;p++)for(let i=0;i<NN;i++)if(isR(i)&&!ocean[i]){const x=i%N,y=(i/N)|0;for(const [dx,dy] of D4){const k=id(x+dx,y+dy);if(isR(k)&&!ocean[k]&&LVL[k]>LVL[i]+1)LVL[k]=LVL[i]+1;}}}}
  /* 5b. (14판~) 도로망 정리 — roadNet(위): 모든 길을 한 덩어리로 잇고 막다른 길을 없앤다. 15판: 의미 없는 잇기를 줄인다(가까운 길로 곧게·짧게 이을 수 있을 때만 잇고 아니면 걷는다, 고리는 속이 세 칸 이상) */
 /* 19판: 물 위 길은 곧게 건너는 다리만 — 물 위 갈림길은 곧은 줄만 남기고 옆 가지(물 위 구간)를 걷고, 물 위에서 꺾인 칸도 걷는다. 끊긴 곳은 아래 도로망 정리가 다시 잇는다(이을 때도 물 위에서 꺾거나 옆으로 붙지 않게) */
 const WTR=i=>terr[i]===TWA||ocean[i];
 if(ver>=19)for(let pass=0;pass<6;pass++){let ch=0;for(let i=0;i<NN;i++){if(!isR(i)||!WTR(i))continue;const x=i%N,y=(i/N)|0,o=D4.filter(([dx,dy])=>In(x+dx,y+dy)&&isR(id(x+dx,y+dy)));if(o.length<=1)continue;const st=o.length===2&&o[0][0]===-o[1][0]&&o[0][1]===-o[1][1];if(st)continue;
   let keep=null;for(const [dx,dy] of o)if(o.some(([ex,ey])=>ex===-dx&&ey===-dy)){keep=[dx,dy];break;}
   if(!keep){kind[i]=0;ch++;continue;}
   for(const [dx,dy] of o){if((dx===keep[0]&&dy===keep[1])||(dx===-keep[0]&&dy===-keep[1]))continue;{const sx=x+dx,sy=y+dy,ln=s=>In(sx+keep[0]*s,sy+keep[1]*s)&&isR(id(sx+keep[0]*s,sy+keep[1]*s));if(ln(1)&&ln(-1))continue;/* 넓은 길의 나란한 차로는 남긴다 */}let xx=x+dx,yy=y+dy;while(In(xx,yy)&&isR(id(xx,yy))&&WTR(id(xx,yy))){kind[id(xx,yy)]=0;ch++;xx+=dx;yy+=dy;}}}if(!ch)break;}
 if(ver>=25&&RNX)for(let i=0;i<NN;i++)if(RNX[i]&&kind[i]===K.ROAD)kind[i]=0;/* 25판: 철교 둘레 건널목은 지우고(간선·격자 길이 놓았어도) 아래 도로망 정리가 다른 데로 잇는다 */
 if(ver>=14){roadNet({N,isR,put:j=>{kind[j]=K.ROAD;},del:j=>{kind[j]=0;},sea:true,
   cost:(i,j,d,dr,iR,nearPen,sea)=>{const xx=j%N,yy=(j/N)|0,dx=D4[d][0],dy=D4[d][1];if(RSV[j]===1)return -1;if(RAIL&&(RSV[j]===6||RSV[i]===6)&&(RAIL[0]===1?dy===0:dx===0))return -1;if(RNX&&RNX[j])return -1;/* 25판: 철교 둘레 선로 칸은 못 건넌다 *//* 24판: 선로는 직각으로만 건넌다 */if(ver>=19){if(WTR(j)&&WTR(i)&&d!==dr)return -1;for(const [ex,ey] of D4){const ax=xx+ex,ay=yy+ey;if(!In(ax,ay))continue;const k=id(ax,ay);if(k===i||!isR(k))continue;if(WTR(j))return -1;/* 물 위 칸에 옆길이 붙으면 물 위 갈림길 */if(WTR(k)){const kx=ax,ky=ay;let n=0;for(const [fx,fy] of D4)if(In(kx+fx,ky+fy)&&isR(id(kx+fx,ky+fy)))n++;if(n>=2||ex!==dx||ey!==dy)return -1;}}}if(ocean[j]){if(!sea||(ocean[i]&&d!==dr))return -1;const sx=xx+dy,sy=yy+dx,tx=xx-dy,ty=yy-dx;if(!In(sx,sy)||!In(tx,ty)||!ocean[id(sx,sy)]||!ocean[id(tx,ty)]||xx<3||yy<3||xx>N-4||yy>N-4)return -1;}else{if(ocean[i]){if(d!==dr)return -1;}else if(Math.abs(LVL[j]-LVL[i])>1)return -1;if(cd[j]<2&&!sea)return -1;}
    return 1+MT[j]*26+(terr[j]===TWA?(terr[i]===TWA?3:9):0)+(!ocean[j]&&!ocean[i]&&LVL[j]!==LVL[i]?2:0)+fbm(xx/6,yy/6+3,2)*1.2+(d!==dr&&!iR?6:0)+nearPen+(ocean[j]?(ocean[i]?3:30):0)+(!ocean[j]&&cd[j]<2?5:0);},
   /* 대교 양끝 땅은 1단으로 낮춘다(기존 대교와 같게) */bridged:Pth=>{for(const j of Pth)if(ocean[j]){const x=j%N,y=(j/N)|0;for(const [dx,dy] of D4){const k=id(x+dx,y+dy);if(In(x+dx,y+dy)&&!ocean[k]&&isR(k))LVL[k]=Math.min(LVL[k],1);}}},afterSea:relax},
  ver>=15?{gd:12,cap:30,long:8,capLong:200,back:10,clr:3}:{gd:8,cap:46,long:8,capLong:260,back:7,clr:2});if(ver>=17)artTrim();if(ver>=18){/* 간선을 걷어 낸 자리에 남은 막다른 꼬리를 마저 걷는다 */for(let p=0;p<80;p++){const del=[];for(let i=0;i<NN;i++){if(!isR(i))continue;const x=i%N,y=(i/N)|0;let n=0;for(const [dx,dy] of D4)if(In(x+dx,y+dy)&&isR(id(x+dx,y+dy)))n++;if(n<=1)del.push(i);}if(!del.length)break;for(const i of del){kind[i]=0;if(RSV[i]===3)RSV[i]=0;}if(p%8===7)artTrim();}artTrim();}
  for(let p=0;p<3;p++)for(let i=0;i<NN;i++)if(isR(i)&&!ocean[i]){const x=i%N,y=(i/N)|0;for(const [dx,dy] of D4){const k=id(x+dx,y+dy);if(In(x+dx,y+dy)&&isR(k)&&!ocean[k]&&LVL[k]>LVL[i]+1)LVL[k]=LVL[i]+1;}}}
 if(ver>=17)artLvl();
 /* 18판: 길의 단 차이는 경사를 놓을 수 있는 자리에서만 — 한 단 차이 나는 두 길 칸 가운데 어느 쪽도 경사를 맡을 수 없으면(둘 다 옆으로 다른 길이 붙은 갈림길) 길이 턱에서 끊겨 보인다.
    그런 턱은 높은 칸을 낮춰 단 차이를 옆 칸으로 민다(곧은 칸을 만날 때까지). 3D 쪽 경사 규칙(rFree)과 같은 조건 */
 if(ver>=18){const RD=(x,y)=>In(x,y)&&isR(id(x,y))&&!ocean[id(x,y)],jn=(x,y,dx,dy)=>{for(const sg of [1,-1]){const px=x+dy*sg,py=y+dx*sg;if(RD(px,py)&&!(RD(px+dx,py+dy)||RD(px-dx,py-dy)))return true;}return false;},/* 19판: 옆으로 붙은 길이 나란한 차로가 아니면 갈림길 */
  free=(x,y,dx,dy)=>{const h=LVL[id(x,y)],hy=LVL[id(x+dx,y+dy)];if(ver>=19&&(jn(x,y,dx,dy)||jn(x+dx,y+dy,dx,dy)))return false;for(const sg of [1,-1]){const px=x+dy*sg,py=y+dx*sg;if(!RD(px,py))continue;if(LVL[id(px,py)]!==h||!RD(px+dx,py+dy)||LVL[id(px+dx,py+dy)]!==hy)return false;}return true;};
  for(let p=0;p<40;p++){let ch=0;for(let i=0;i<NN;i++){if(!isR(i)||ocean[i])continue;const x=i%N,y=(i/N)|0;for(const [dx,dy] of D4){if(!RD(x+dx,y+dy))continue;const k=id(x+dx,y+dy);if(LVL[k]!==LVL[i]+1)continue;if(free(x+dx,y+dy,-dx,-dy)||free(x,y,dx,dy))continue;LVL[k]=LVL[i];ch++;}}if(!ch)break;for(let q=0;q<3;q++)for(let i=0;i<NN;i++)if(isR(i)&&!ocean[i]){const x=i%N,y=(i/N)|0;for(const [dx,dy] of D4){const k=id(x+dx,y+dy);if(In(x+dx,y+dy)&&isR(k)&&!ocean[k]&&LVL[k]>LVL[i]+1)LVL[k]=LVL[i]+1;}}}artLvl();
  if(ver>=19)for(let g=0;g<30;g++){let c=0;for(let i=0;i<NN;i++)if(isR(i)&&!ocean[i]){const x=i%N,y=(i/N)|0;for(const [dx,dy] of D4){const k=id(x+dx,y+dy);if(In(x+dx,y+dy)&&isR(k)&&!ocean[k]&&LVL[k]>LVL[i]+1){LVL[k]=LVL[i]+1;c++;}}}if(!c)break;}/* 19판: 경사를 밀어낸 뒤 남은 두 단 턱을 마저 깎는다 */}
 const nearR=i=>{const x=i%N,y=(i/N)|0;for(const [dx,dy] of D4){const k=id(x+dx,y+dy);if(In(x+dx,y+dy)&&isR(k)&&LVL[k]===LVL[i])return true;}return false;};
 /* 횡단보도 끝 칸이 될 자리: 옆 도로 칸이 갈림길(세 갈래 이상) 바로 다음의 곧은 칸 — 소품을 두지 않는다 */const rdeg=(x,y)=>D4.reduce((n,[dx,dy])=>n+(In(x+dx,y+dy)&&isR(id(x+dx,y+dy))?1:0),0),nearCW=i=>{const x=i%N,y=(i/N)|0;for(const [dx,dy] of D4){const ax=x+dx,ay=y+dy;if(!In(ax,ay)||!isR(id(ax,ay))||rdeg(ax,ay)!==2)continue;if(D4.some(([ex,ey])=>In(ax+ex,ay+ey)&&isR(id(ax+ex,ay+ey))&&rdeg(ax+ex,ay+ey)>=3))return true;}return false;};
 /* 6. blocks: flood the tiles between roads */
 const RLc=i=>RSV[i]===6&&!isR(i)/* 24판: 선로 칸은 블록을 나눈다 */,blk=new Int32Array(NN).fill(-1),BL=[];for(let i=0;i<NN;i++){if(!land(i)||isR(i)||water(i)||RLc(i)||blk[i]>=0)continue;const q=[i],c=[];blk[i]=BL.length;while(q.length){const j=q.pop();c.push(j);const x=j%N,y=(j/N)|0;for(const [dx,dy] of D4){const xx=x+dx,yy=y+dy;if(!In(xx,yy))continue;const k=id(xx,yy);if(land(k)&&!isR(k)&&!water(k)&&!RLc(k)&&blk[k]<0){blk[k]=BL.length;q.push(k);}}}BL.push(c);}
 const pave=i=>{pv[i]=1+((fbm((i%N)/5,((i/N)|0)/5)*3)|0)%3;};
 const tree=i=>{deco[i]=1+((R()*20)|0);};
 let nPlaza=0;
 /* 물(강·둠벙)까지 거리 */
 const WD=new Int16Array(NN),wDist=()=>{WD.fill(999);const q=[];for(let i=0;i<NN;i++)if(water(i)){WD[i]=0;q.push(i);}for(let h=0;h<q.length;h++){const i=q[h],x=i%N,y=(i/N)|0;for(const [dx,dy] of D4){if(!In(x+dx,y+dy))continue;const k=id(x+dx,y+dy);if(WD[k]>WD[i]+1){WD[k]=WD[i]+1;q.push(k);}}}};wDist();
 /* 소품 번호(PN 순서): 짚뭉치 28, 경운기 29, 원두막 30 — 하위 4비트 + 방향 + 5번째 비트 */
 const pEnc=(n,r)=>(n&15)|((1+((r*4)|0))<<4)|((n>>4)<<7),hayP=r=>pEnc(28,r),hutP=r=>pEnc(30,r),stopP=r=>pEnc(31,r);
 /* 큰 건물: 블록 앞줄에 규모대로(2×2 타워, 3×2 마트 …) 길을 바라보게 놓고 둘레 한 칸은 비워 보행로로 남긴다 */
 const GB={res:'terraceApt 2 2|mixedTower 2 2|hanok 2 2|peanut 1 1|cornerShop 1 1|container 1 1|country 1 1|cityHome 1 1|penthouse 1 1',
  mres:'terraceApt 2 2|mixedTower 2 2|cityHome 1 1|penthouse 1 1|cornerShop 1 1',
  com:'pocha 2 1|hypermarket 3 2|dept 3 3|cafe 1 1|ramen 1 1|icecream 1 1|stationery 1 1|optician 1 1|petshop 1 1|karaoke 1 1',
  off:'twinTower 2 2|roundTower 2 2|lab 2 2|convention 3 2|datacenter 2 1|hotel 2 1|bankHQ 2 1|setback 1 1|broadcast 1 1|cowork 1 1',
  ind:'coldStore 2 1|brewery 2 1|recycle 2 1|sawmill 2 1|truckDepot 2 1|dairy 2 1|bakery 2 1|foundry 2 1|paperMill 2 2|chemTanks 2 2|solarFarm 2 2|containerYard 2 2|oilTanks 2 2|cementPlant 2 2|carPlant 3 2|fab 3 2|kiln 1 1|waterTower 1 1|pylon 1 1|printShop 1 1|silo 2 2|wind 2 2',
  pub:'church 1 1|chapel 2 2|kinder 1 1|policeBox 1 1|fireStation 1 1|observatory 1 1|lectureHall 2 1|natatorium 2 1|temple 2 2',
  fac:'tennis 2 1|basketball 2 1|miniGolf 2 2|festival 2 2|iceRink 2 2|nightMarket 2 2|bigWheel 2 2|viewTower 2 2|lakePark 3 3|botanic 3 2|market 3 2|zoo 3 3|aquarium 3 3|arena 3 3|waterpark 3 3|driveIn 3 3|golfRange 3 2',
  tow:'tw2 2 2|tw3 2 2|tw5 2 2|tw8 2 2|tw17 2 2|twinTower 2 2|roundTower 2 2|mixedTower 2 2',
  farm:'barn 2 1|farmhouse 2 2|riceMill 1 1|flourMill 2 2|greenhouseFarm 4 3|silo 2 2|wind 2 2|dairy 2 1|equestrian 4 3|waterTower 1 1',vil:'hanok 2 2|cabin 1 1|country 1 1|peanut 1 1|farmhouse 2 2',wild:'campsite 3 2|observatory 1 1|lighthouse 1 1'};
 const BIGS=[],bigm=new Uint8Array(NN),used={};
 for(const [f,x0,y0,w,d,dr] of RSL){for(let yy=y0;yy<y0+d;yy++)for(let xx=x0;xx<x0+w;xx++){const j=id(xx,yy);bigm[j]=1;pv[j]=0;deco[j]=0;prop[j]=0;}BIGS.push([f,x0,y0,w,d,dr||'z+']);if(ver>=29)for(const j of fwCells(f,x0,y0,w,d,dr||'z+',N))terr[j]=TWA;/* 29판: 시설 안 연못은 진짜 물 칸 */}
 /* v2: 실제 크기 비율로 커진 건물 — 자리를 따로 잡은 것(마트·극장·아레나·차 공장)은 블록 목록에서 빼고, 커진 것은 크기를 고친다 */
 if(V2){const rep={hypermarket:'',driveIn:'',arena:'',carPlant:'',fab:'',hotel:'4 2',cityHome:'2 2',policeBox:'2 2',campsite:'8 5'};for(const k in GB)GB[k]=GB[k].split('|').map(e=>{const f=e.split(' ')[0];return f in rep?(rep[f]?f+' '+rep[f]:''):e;}).filter(Boolean).join('|');}
 if(V5){const rep={container:'2 1',country:'3 3',penthouse:'2 2',karaoke:'2 2',pocha:'3 2',cowork:'2 2',broadcast:'2 2',lab:'3 3',datacenter:'4 2',setback:'3 3',bankHQ:'3 2',twinTower:'4 4',roundTower:'4 4',policeBox:'2 2',fireStation:'2 2',kinder:'2 2',lectureHall:'3 2',observatory:'2 2',church:'2 3',lighthouse:'2 2',miniGolf:'4 4',festival:'4 4',
   terraceApt:'',mixedTower:'',dept:'',hotel:'',convention:'',truckDepot:'',dairy:'',bakery:'',foundry:'',paperMill:'',chemTanks:'',containerYard:'',cementPlant:'',natatorium:'',tennis:'',basketball:'',iceRink:'',golfRange:'',lakePark:''};for(const k in GB)GB[k]=GB[k].split('|').map(e=>{const f=e.split(' ')[0];return f in rep?(rep[f]?f+' '+rep[f]:''):e;}).filter(Boolean).join('|');}
 if(ver>=31){/* 31판(2026-12-19): 캠핑장은 템플릿(campCx 22×15)으로 — 블록 목록에서 뺀다 */const rep={campsite:''};for(const k in GB)GB[k]=GB[k].split('|').map(e=>{const f=e.split(' ')[0];return f in rep?(rep[f]?f+' '+rep[f]:''):e;}).filter(Boolean).join('|');}
  if(ver>=29){/* 29판: 커진 식물원은 큰 시설 자리로만 */const rep={botanic:''};for(const k in GB)GB[k]=GB[k].split('|').map(e=>{const f=e.split(' ')[0];return f in rep?(rep[f]?f+' '+rep[f]:''):e;}).filter(Boolean).join('|');}
 if(ver>=28){/* 28판(2026-12-18): 삭제(대관람차·미니골프·호수공원·실내수영장·사찰 2×2)·템플릿으로 바뀐 것(야시장)은 블록 목록에서 뺀다 */const rep={bigWheel:'',miniGolf:'',lakePark:'',natatorium:'',temple:'',nightMarket:'',viewTower:'',festival:''};for(const k in GB)GB[k]=GB[k].split('|').map(e=>{const f=e.split(' ')[0];return f in rep?(rep[f]?f+' '+rep[f]:''):e;}).filter(Boolean).join('|');}
 if(V6){const rep={container:'3 2',cabin:'2 2',penthouse:'3 3',setback:'4 4',datacenter:'',bankHQ:'',twinTower:'',roundTower:''};for(const k in GB)GB[k]=GB[k].split('|').map(e=>{const f=e.split(' ')[0];return f in rep?(rep[f]?f+' '+rep[f]:''):e;}).filter(Boolean).join('|');}
 if(V7){const rep={kinder:'',policeBox:'3 2'};for(const k in GB)GB[k]=GB[k].split('|').map(e=>{const f=e.split(' ')[0];return f in rep?(rep[f]?f+' '+rep[f]:''):e;}).filter(Boolean).join('|');}  if(ver>=21){const rep={container:''};/* 21판(2026-12-14): 컨테이너하우스 삭제 */for(const k in GB)GB[k]=GB[k].split('|').map(e=>{const f=e.split(' ')[0];return f in rep?(rep[f]?f+' '+rep[f]:''):e;}).filter(Boolean).join('|');}
 const poolOf=(z,L)=>{const t=type,q=R();if(t==='metro')return z==='com'?(L>=4?'tow':q<.65?'off':'com'):z==='res'?'mres':z==='park'?'fac':null;if(t==='city')return z==='ind'?'ind':z==='wild'?'wild':z==='com'?(q<.3?'off':'com'):z==='res'?'res':z==='pub'?'pub':z==='park'?'fac':null;
  if(t==='ind')return z==='ind'?'ind':z==='com'?'com':z==='res'?'res':null;if(t==='farm')return z==='field'?'farm':z==='res'?(R()<.5?'farm':'vil'):z==='com'?'vil':null;return z==='res'?'vil':z==='wild'?'wild':null;};
 const placeBig=(c,pk,b)=>{const L=GB[pk].split('|').map(e=>e.split(' ')).sort((a,b2)=>(used[a[0]]||0)-(used[b2[0]]||0)+(R()-.5)*1.5);
  for(const [f,ws,ds] of L.slice(0,4)){const w=+ws,d=+ds;for(let t=0;t<30;t++){const i=c[(R()*c.length)|0],x=i%N,y=(i/N)|0,Lv=LVL[i];
   for(const [dx,dy,dir] of [[0,1,'z+'],[0,-1,'z-'],[1,0,'x+'],[-1,0,'x-']]){const k=id(x+dx,y+dy);if(!In(x+dx,y+dy)||!isR(k)||LVL[k]!==Lv)continue;const W=dx?d:w,Dd=dx?w:d;
    /* 건물과 차도 사이에 보도 한 줄: 길에 붙은 칸(x,y)은 보도, 건물은 그 안쪽부터 */const x0=dx>0?x-W:dx<0?x+1:x-((R()*W)|0),y0=dy>0?y-Dd:dy<0?y+1:y-((R()*Dd)|0);let ok=true;
    for(let yy=y0-1;yy<=y0+Dd&&ok;yy++)for(let xx=x0-1;xx<=x0+W;xx++){if(!In(xx,yy)){ok=false;break;}const j=id(xx,yy),inn=xx>=x0&&xx<x0+W&&yy>=y0&&yy<y0+Dd;if(bigm[j]||isR(j)){ok=false;break;}if(!inn)continue;if(blk[j]!==b||kind[j]||lmkA[j]>=0||LVL[j]!==Lv||water(j)){ok=false;break;}}
    if(ok){let hi=0,rn=0;for(let yy=y0-1;yy<=y0+Dd;yy++)for(let xx=x0-1;xx<=x0+W;xx++){if(xx>=x0&&xx<x0+W&&yy>=y0&&yy<y0+Dd)continue;const j=id(xx,yy);if(ocean[j]||isR(j))continue;rn++;if(LVL[j]>Lv)hi++;}if(hi*3>rn)ok=false;}
    const SWK=[];if(ok)for(let e=0;e<(dx?Dd:W)&&ok;e++){const fx=dx>0?x0+W:dx<0?x0-1:dx?0:x0+e,fy=dy>0?y0+Dd:dy<0?y0-1:dy?0:y0+e,gx=dx?fx:x0+e,gy=dy?fy:y0+e,j=id(gx,gy),r2=id(gx+dx,gy+dy);if(!In(gx+dx,gy+dy)||isR(j)||water(j)||kind[j]||blk[j]!==b||LVL[j]!==Lv||!isR(r2)||LVL[r2]!==Lv)ok=false;else SWK.push(j);}
    if(!ok)continue;for(const j of SWK){if(!pv[j])pv[j]=1+((fbm((j%N)/5,((j/N)|0)/5)*3)|0)%3;deco[j]=0;prop[j]=0;if(terr[j]===10||terr[j]===12)terr[j]=0;}for(let yy=y0;yy<y0+Dd;yy++)for(let xx=x0;xx<x0+W;xx++){const j=id(xx,yy);bigm[j]=1;pv[j]=0;deco[j]=0;prop[j]=0;}used[f]=(used[f]||0)+1;BIGS.push([f,x0,y0,W,Dd,dir]);return true;}}}return false;};
 /* 농촌 채우기: 산자락 마을(집은 안길을 보고 띄엄띄엄) → 길가 농가 시설·비닐하우스 단지 → 들의 경지(정리된 논 + 농로, 굽은 경계의 밭) → 산은 숲 */
 const FFILL=()=>{const ox=Math.cos(FTH),oy=Math.sin(FTH),alongX=Math.abs(ox)>=Math.abs(oy),vd=(x,y)=>{let m=1e9;for(const [a,b] of VIL)m=Math.min(m,Math.hypot(a-x,b-y));return m;},VR=8*Sc;
  const front=[];for(let i=0;i<NN;i++)if(land(i)&&!water(i)&&!isR(i)&&blk[i]>=0&&nearR(i))front.push(i);
  const pb=(cands,pool)=>{if(!cands.length)return false;const i=cands[(R()*cands.length)|0],b=blk[i],c=cands.filter(j=>blk[j]===b);const sv=GB.farm;GB.farm=pool;const ok=placeBig(c,'farm',b);GB.farm=sv;return ok;};
  const nearV=front.filter(i=>vd(i%N,(i/N)|0)<VR),midV=front.filter(i=>{const d=vd(i%N,(i/N)|0);return d>=VR*.7&&d<VR*1.8;}),plain=front.filter(i=>MT[i]<.05&&vd(i%N,(i/N)|0)>VR*1.4);
  /* 버스터미널: 첫(가장 큰) 마을 */{const t=nearV.filter(i=>Math.hypot(i%N-VIL[VIL.length-1][0],((i/N)|0)-VIL[VIL.length-1][1])<VR*1.4);pb(t.length?t:nearV,'busTerminal 2 1');}
  /* 큰 마을: 마을회관·경로당, 마을마트·농약사, 교회 / 마을마다 어귀(들 쪽)에 정자목 */{const V0=VIL[VIL.length-1],t=nearV.filter(i=>Math.hypot(i%N-V0[0],((i/N)|0)-V0[1])<VR*1.4);pb(t.length?t:nearV,'villageHall 3 2');pb(t.length?t:nearV,'villageMart 2 1');pb(nearV,'farmSupply 1 1');pb(nearV,'chapel 2 2');}
  for(const [vx,vy] of VIL){const e=front.filter(i=>{const d=Math.hypot(i%N-vx,((i/N)|0)-vy);return d>VR*.55&&d<VR*1.3&&MT[i]<.12;});if(e.length)pb(e,'villageTree 2 2');}
  /* 집이 2×2로 커져 자리 찾기가 어려우니 더 여러 번 시도 */for(let k=0;k<VIL.length*36;k++)pb(nearV,'slateHouse 2 2|yangok 2 2|yangokBlue 2 2|farmhouse 2 2|slateHouse 2 2|hanok 2 2|yangok 2 2');
  /* 들 가운데엔 들에 어울리는 시설(창고 컨테이너·하우스·양수장)만 — 축사·정미소·헛간·사일로는 마을 언저리 */const edgeV=front.filter(i=>{const d=vd(i%N,(i/N)|0);return d>=VR*.5&&d<VR*1.05;});for(let k=0;k<VIL.length*2;k++)pb(edgeV,'cowshed 3 2|riceMill 1 1|barn 2 1|silo 2 2|flourMill 2 2');for(let k=0;k<VIL.length;k++)pb(midV,'containerStore 1 1');
  /* 물가 양수장 */for(let k=0;k<2;k++)pb(front.filter(i=>WD[i]<=3*Sc),'pumpHouse 1 1');
  for(let k=0;k<3+((R()*3)|0);k++)pb(plain,'greenhouseFarm 4 3');
  if(R()<.6)pb(edgeV,'equestrian 4 3');/* 풍력발전기는 바람 센 바닷가나 산자락에 */if(R()<.75){const wc=front.filter(i=>cd[i]>0&&cd[i]<=4*Sc||MT[i]>=.12);pb(wc.length?wc:plain,'wind 2 2');}
  /* 경지: 논은 물(강·저수지) 가까운 낮은 들에 8×3칸 직사각 필지, 9칸마다 가로 농로, 두 필지마다 세로 농로 */
  const ao=(R()*9)|0,bo=(R()*7)|0,h2=(a,b)=>((Math.imul(a,73856093)^Math.imul(b,19349663))>>>0);
  for(let i=0;i<NN;i++){if(!land(i)||water(i)||isR(i)||bigm[i]||kind[i]||prop[i])continue;const x=i%N,y=(i/N)|0,a=alongX?x:y,b=alongX?y:x,v=vd(x,y),m=MT[i];
   if(v<VR){/* 마을 안: 텃밭은 몇 칸씩 붙은 덩어리로, 나머지는 마당 나무 */if(fbm(x/3.2+51,y/3.2+17)>.63){terr[i]=10;lvl[i]=1+(h2(x>>2,y>>2)%250);}else if(R()<.2)tree(i);continue;}
   if(m>=.3||LVL[i]>=4){/* 산: 빽빽한 숲, 꼭대기엔 바위 */if(LVL[i]>=5&&fbm(x/5,y/5+7)>.62)terr[i]=9;else if(R()<.86){tree(i);if(R()<.75)deco[i]=21;/* 산은 소나무가 주인, 활엽수는 사이사이(가을 단풍) */}continue;}
   if(m>=.1){/* 산자락: 물 가까운 골짜기엔 다랑논(단마다 따로 필지) · 과수원 줄나무 · 비탈밭 · 풀밭 */const z=fbm(x/9+11,y/9);if(WD[i]<=12*Sc&&fbm(x/12+60,y/12)>.48){terr[i]=12;lvl[i]=1+(h2(LVL[i]*97+Math.floor(a/4),Math.floor(b/3)+300)%250);continue;}if(z<.42){if((a%2===0)&&(b%2===0))tree(i);}else if(z<.62){terr[i]=10;lvl[i]=1+(h2(Math.floor((a+fbm(x/5,y/5)*3)/5),Math.floor(b/3)+77)%250);}else if(R()<.25)tree(i);continue;}
   const pa=a-ao,pB=b-bo,ra=((pa%9)+9)%9,rb=((pB%7)+7)%7;
   if(WD[i]<=(7+fbm(x/14+40,y/14)*9)*Sc&&LVL[i]<=2){if(ra===8||rb===6){terr[i]=0;if(rb===6&&ra!==8&&(((Math.floor(pB/7)%2)+2)%2===0))pv[i]=6;continue;}terr[i]=12;lvl[i]=1+(h2(Math.floor(pa/9),Math.floor(pB/7)*2+(rb>=3?1:0))%250);continue;}
   /* 밭: 경계가 조금씩 굽은 필지. 열에 하나는 풀밭(짚뭉치) */const ka=Math.floor((a+fbm(x/7+3,y/7)*4)/6),kb=Math.floor((b+fbm(x/7,y/7+3)*4)/4),hh=h2(ka,kb+500);
   if(hh%10===0)continue;if(ra===8&&hh%3===0){terr[i]=0;continue;}terr[i]=10;lvl[i]=1+(hh%250);}
  /* 들에 어울리지 않는 건물은 둘레 한 칸을 논밭 대신 풀 마당으로 */{const FIT=new Set(['greenhouseFarm','pumpHouse','containerStore','villageTree','wind','grave']);for(const [f,x0,y0,W,Dd] of BIGS){if(FIT.has(f))continue;for(let yy=y0-1;yy<=y0+Dd;yy++)for(let xx=x0-1;xx<=x0+W;xx++){if(!In(xx,yy))continue;const j=id(xx,yy);if(terr[j]===10||terr[j]===12){terr[j]=0;lvl[j]=0;}}}}
  /* 둑길: 들판을 지나는 강 양옆 한 칸은 농로(자전거·경운기 길) */for(let i=0;i<NN;i++){if(!land(i)||water(i)||isR(i)||bigm[i]||kind[i]||LVL[i]>2||MT[i]>.1)continue;const x=i%N,y=(i/N)|0;if(!D4.some(([dx,dy])=>In(x+dx,y+dy)&&terr[id(x+dx,y+dy)]===TWA&&!ocean[id(x+dx,y+dy)]))continue;if(terr[i]!==0&&terr[i]!==10&&terr[i]!==12)continue;terr[i]=0;lvl[i]=0;pv[i]=6;prop[i]=0;deco[i]=0;}
  /* 산소는 두지 않는다 */
  /* 길가 밭 한쪽에 원두막 */for(let k=0;k<4;k++){const c=front.filter(i=>terr[i]===10&&!prop[i]&&!bigm[i]&&vd(i%N,(i/N)|0)>VR);if(!c.length)break;const i=c[(R()*c.length)|0];terr[i]=0;lvl[i]=0;prop[i]=hutP(R());}};
 /* 농로 잇기: 차도에 닿지 않은 농로 묶음은 풀밭(필요하면 논밭 가장자리)을 지나 가장 가까운 같은 높이 차도까지 길을 내고, 끝내 못 닿으면 풀밭으로 되돌린다 */
 const FLINK=()=>{const seen=new Uint8Array(NN),isRd=i=>kind[i]===K.ROAD;
  for(let s0=0;s0<NN;s0++){if(pv[s0]!==6||seen[s0])continue;const comp=[s0];seen[s0]=1;for(let h=0;h<comp.length;h++){const i=comp[h],x=i%N,y=(i/N)|0;for(const [dx,dy] of D4){const xx=x+dx,yy=y+dy;if(!In(xx,yy))continue;const j=id(xx,yy);if(pv[j]===6&&!seen[j]){seen[j]=1;comp.push(j);}}}
   const touch=comp.some(i=>{const x=i%N,y=(i/N)|0;return D4.some(([dx,dy])=>{const xx=x+dx,yy=y+dy;if(!In(xx,yy))return false;const j=id(xx,yy);return isRd(j)&&LVL[j]===LVL[i];});});if(touch)continue;
   const dist=new Map(),from=new Map(),H=[];for(const i of comp){dist.set(i,0);H.push([0,i]);}let goal=-1;
   const hp=e=>{H.push(e);let k=H.length-1;while(k){const q=(k-1)>>1;if(H[q][0]<=H[k][0])break;[H[q],H[k]]=[H[k],H[q]];k=q;}},hpop=()=>{const t=H[0],l=H.pop();if(H.length){H[0]=l;let k=0;for(;;){const a2=2*k+1,b2=a2+1;let m=k;if(a2<H.length&&H[a2][0]<H[m][0])m=a2;if(b2<H.length&&H[b2][0]<H[m][0])m=b2;if(m===k)break;[H[m],H[k]]=[H[k],H[m]];k=m;}}return t;};
   while(H.length&&goal<0){const [d,i]=hpop();if(d>dist.get(i)||d>40)continue;const x=i%N,y=(i/N)|0;
    for(const [dx,dy] of D4){const xx=x+dx,yy=y+dy;if(!In(xx,yy))continue;const j=id(xx,yy);if(LVL[j]!==LVL[i])continue;if(isRd(j)){goal=i;break;}
     if(ocean[j]||terr[j]===TWA||kind[j]||bigm[j]||pv[j]===6)continue;const c=(terr[j]===0?1:terr[j]===10||terr[j]===12?3:6)+(prop[j]?4:0)+(deco[j]?1:0),nd=d+c;if(!dist.has(j)||nd<dist.get(j)){dist.set(j,nd);from.set(j,i);hp([nd,j]);}}}
   if(goal>=0){let j=goal;while(j!==undefined&&pv[j]!==6){pv[j]=6;terr[j]=0;prop[j]=0;deco[j]=0;lvl[j]=0;j=from.get(j);}}else for(const i of comp)pv[i]=0;}};
 if(FV){FFILL();FLINK();}else for(const c of BL){if(c.length>(ver>=23?400:220))continue;/* 23판: 시설 사이 큰 블록도 비워 두지 않는다 */let x0=1e9,x1=-1,y0=1e9,y1=-1,mx=0,my=0;for(const i of c){const x=i%N,y=(i/N)|0;x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y);mx+=x;my+=y;}mx/=c.length;my/=c.length;
  const d=cdist(mx,my)/RAD,front=c.filter(nearR),devd=dev(Math.round(mx),Math.round(my));if(!front.length||!devd)continue;
  /* v3: 길이 꺾이고 어긋나 생긴 가는 자투리 블록(폭 2칸 이하)은 쌈지 공원 */if(V3&&Math.min(x1-x0+1,y1-y0+1)<=2&&c.length<16){for(const i of c){if(bigm[i])continue;kind[i]=K.PARK;if(R()<.45)tree(i);}continue;}
  let mcd=0;for(const i of c)mcd+=cd[i];mcd/=c.length;
  /* zone for the block */
  const r=R();let z='res',L=1;
  if(type==='metro'){if(d<.35){z=r<.08?'park':'com';L=r<.5?4:3;}else if(d<.7){z=r<.1?'park':r<.5?'com':'res';L=z==='com'?2+((R()*2)|0):2;}else{z=r<.28?'park':'res';L=2;}}
  else if(type==='city'&&ver>=18&&T0==='port'&&(mx-cx)*ca+(my-cy)*sa>0&&d>.3){z='ind';}/* 18판 항구도시: 한쪽 변두리는 공장 지대 */
  else if(type==='city'&&ver>=18&&T0==='resort'&&d>.5&&r<.5){z='wild';L=1;}/* 18판 휴양섬: 변두리는 숲속 집 */
  else if(type==='city'){if(d<.3){z=r<.1?'park':'com';L=r<.4?3:2;}else if(d<.65){z=r<.18?'park':r<.28?'pub':r<.45?'com':'res';L=z==='com'?(R()<.5?1:2):(R()<.6?2:1);}else{z=r<.24?'park':'res';L=1;}}
  else if(type==='ind'){const side=(mx-cx)*ca+(my-cy)*sa;if(side>0&&d>.15){z='ind';}else if(d<.3){z='com';L=r<.5?2:1;}else{z=r<.1?'park':'res';L=r<.5?2:1;}}
  else if(type==='farm'){if(d<.22){z=r<.3?'com':'res';L=1;}else if(r<.12){z='res';L=1;}else{z='field';}}
  else{z=d<.55?'res':'wild';L=1;}
  if(ver>=23&&type==='city'&&T0==='city'&&z==='park'&&R()<(ver>=33?.8:.5)){z='res';L=1;}/* 33판(2026-12-20): 공원 블록을 더 줄인다(작고 빽빽한 섬) *//* 23판(2026-12-14): 도시 섬은 공원 블록을 절반으로 — 시설 사이를 집·상가로 채운다 */
  if(V3&&T0==='resort'){z=V4?(d<.3?(r<.4?'com':'park'):r<.5?'park':'res'):d<.3?(r<.55?'com':'park'):r<.32?'park':'res';L=1;}/* v4: 공원 비율을 높여 한적하게 */
  /* v3: 바닷가(평균 바다 거리 8칸 미만) 블록은 낮은 집·공원만(33판부터 도시 섬은 바닷가도 그대로) */if(V3&&!(ver>=33&&type==='city')&&mcd<8*Sc&&(z==='com'||z==='pub'||(z==='res'&&L>1))){z=R()<.3?'park':'res';L=1;}
  /* plazas: a square block big enough for a fountain */
  const w=x1-x0+1,h=y1-y0+1;
  if((type==='city'||type==='metro')&&w>=5&&h>=5&&c.length>=w*h-2&&R()<(nPlaza<3?.22:.06)){nPlaza++;const s=w>=7&&h>=7?6:4,ax=x0+((w-s)>>1),ay=y0+((h-s)>>1),a=id(ax,ay),L0=LVL[a];
   /* 14판: 블록 모서리로 파고든 길 칸(큰 시설 둘레 길의 모퉁이)을 광장이 덮어 길이 끊기던 것 — 길 칸이 끼면 광장을 놓지 않는다 */let okp=true;if(ver>=14)for(let yy=ay;yy<ay+s&&okp;yy++)for(let xx=ax;xx<ax+s;xx++)if(isR(id(xx,yy))){okp=false;break;}
   if(okp){for(const i of c){pave(i);}for(let yy=ay;yy<ay+s;yy++)for(let xx=ax;xx<ax+s;xx++){const i=id(xx,yy);kind[i]=K.LMK;lmkA[i]=a;LVL[i]=L0;pv[i]=0;}continue;}nPlaza--;}
  /* 23판(2026-12-14): 대지 조성 — 시가지 블록 안 땅은 둘레 길에서 가장 많은 높이 하나로 평평하게(둘레와 두 단 넘게 차이 나는 칸은 그대로). 계단처럼 갈린 땅에서는 2×2 필지가 거의 안 잡혀 블록이 비어 있었다 */
  if(ver>=23&&(z==='res'||z==='com'||z==='pub'||z==='ind')){const cnt=new Map();for(const i of c){if(bigm[i]||water(i))continue;const x=i%N,y=(i/N)|0;for(const [dx,dy] of D4){if(!In(x+dx,y+dy))continue;const k=id(x+dx,y+dy);if(isR(k)&&!ocean[k])cnt.set(LVL[k],(cnt.get(LVL[k])||0)+1);}}
   let T=-1,tb=-1;for(const [l,n] of cnt)if(n>tb||(n===tb&&l<T)){tb=n;T=l;}
   if(T>0)for(const i of c){if(bigm[i]||water(i))continue;const x=i%N,y=(i/N)|0;let ok=true;for(const [dx,dy] of D4){if(!In(x+dx,y+dy))continue;const k=id(x+dx,y+dy);if((isR(k)||blk[k]!==blk[i])&&!ocean[k]&&Math.abs(LVL[k]-T)>1){ok=false;break;}}if(ok)LVL[i]=T;}}
  {const b=blk[c[0]],pk=poolOf(z,L);if(pk){const n=z==='ind'?(R()<.6?2:1):pk==='fac'?(R()<.55?1:0):pk==='farm'?(R()<.75?1:0)+(c.length>36&&R()<.4?1:0):pk==='wild'?(R()<.35?1:0):pk==='vil'?(R()<.3?1:0):pk==='tow'?2+(c.length>30?1:0):type==='metro'?(R()<.5?1:0)+(c.length>40&&R()<.25?1:0):(R()<.45?1:0);for(let k=0;k<n;k++)placeBig(c,pk,b);}}
  if(z==='park'){for(const i of c){if(bigm[i]){pave(i);continue;}kind[i]=K.PARK;if(R()<.3)tree(i);}const m=c[(c.length/2)|0];if(!bigm[m])prop[m]=1;continue;}
  if(z==='field'){
   /* 농경지: 물에서 가까우면 논, 멀면 밭·풀밭(짚뭉치)·과수. 물이 멀고 블록이 크면 둠벙(작은 저수지)을 판다 */
   let wmin=1e9;for(const i of c)wmin=Math.min(wmin,WD[i]);
   if(wmin>9&&c.length>=20&&R()<.7){for(let t=0;t<40;t++){const i=c[(R()*c.length)|0],x=i%N,y=(i/N)|0,r=1.3+R()*1.1,q=[];let ok=true;for(let yy=Math.floor(y-r-1);yy<=y+r+1&&ok;yy++)for(let xx=Math.floor(x-r-1);xx<=x+r+1;xx++){const a=Math.atan2(yy-y,xx-x),rr=r*(1+.35*(fbm(Math.cos(a)+i,Math.sin(a),2)-.5)*2);if(Math.hypot(xx-x,yy-y)>=rr)continue;const j=id(xx,yy);if(!In(xx,yy)||blk[j]!==blk[i]||bigm[j]||nearR(j)||LVL[j]!==LVL[i]){ok=false;break;}q.push(j);}if(!ok||q.length<3)continue;for(const j of q){terr[j]=TWA;}wDist();wmin=0;break;}}
   const q0=R(),kindF=wmin<=10&&q0<.36?'paddy':q0<.74?'field':q0<.9?'pasture':'orchard';
   for(const i of c){if(bigm[i]||water(i))continue;
    const k=kindF==='paddy'&&WD[i]>12?'field':kindF;
    if(k==='paddy')terr[i]=12;else if(k==='field')terr[i]=10;else if(k==='pasture'){if(R()<.07)prop[i]=hayP(R());else if(R()<.04)tree(i);}else{if((i%N+((i/N)|0))%2===0)tree(i);}}
   {const ed=c.filter(i=>!bigm[i]&&!water(i)&&!kind[i]&&nearR(i)&&!prop[i]);if(ed.length&&R()<.5){const i=ed[(R()*ed.length)|0];terr[i]=0;prop[i]=hutP(R());}}
   continue;}
  if(z==='wild'){for(const i of c)if(!bigm[i]&&R()<.55)tree(i);continue;}
  /* frontage: a building on most road-facing tiles, every few a walkway through to the middle */
  const kd=z==='com'?K.COM:z==='ind'?K.IND:z==='pub'?(V8?K.COM:[K.POLICE,K.FIRE,K.POWER][(R()*3)|0]):K.RES;
  const SW=true;/* 모든 섬: 길가 한 줄은 인도, 건물은 그 안쪽 줄부터(좁은 블록이면 건물 없이 인도·마당만) *//* 도시: 길가 한 줄은 인도(주민이 걸어 다니고 횡단보도로 건넌다), 건물은 그 안쪽 줄부터 */
  if(SW)for(const i of c)if(nearR(i)&&!bigm[i]&&!kind[i]&&!water(i))pave(i);
  const sideW=i=>{const x=i%N,y=(i/N)|0;for(const [dx,dy] of D4){if(!In(x+dx,y+dy))continue;const k=id(x+dx,y+dy);if(blk[k]===blk[i]&&nearR(k)&&pv[k]&&LVL[k]===LVL[i])return [dx,dy];}return null;},fRow=SW?(i=>!nearR(i)&&!pv[i]&&!water(i)&&!!sideW(i)):nearR;
  let fi=0;for(const i of c){if(!fRow(i)||bigm[i])continue;const x=i%N,y=(i/N)|0;const gap=type==='forest'?R()<.45:ver>=33?(z==='res'&&L===1?(x+y*2)%9===0:(x+y*3)%11===0)/* 33판: 틈을 더 드물게 */:ver>=23?(z==='res'&&L===1?(x+y*2)%5===0:(x+y*3)%7===0)/* 23판: 틈은 2칸 필지 두세 채마다 하나(오밀조밀하게) */:ver>=21?(z==='res'&&L===1?(x+y*2)%3===0:(x+y*3)%5===0)/* 21판: 틈 사이가 2칸 필지 1~2개로 딱 나뉘게(3칸 간격이면 1칸이 남았다) */:((x+y*3)%(z==='res'&&L===1?3:4)===0);if(gap){pave(i);continue;}
   /* 빈 필지: 앞줄을 다 채우지 않는다 — 바깥으로 갈수록 잔디·나무·쉼터가 늘어난다 */
   {const pE=({metro:z==='com'?.14:.26,city:z==='com'?.16:.3,ind:.16}[type]||0)*(1+Math.max(0,d-.4)*1.5)*(ver>=33?.1:ver>=23?.35:1)/* 23판: 빈 필지를 줄인다, 33판: 더 */;if(R()<pE){const q=R();if(q<.2)pave(i);else if(q<.82)tree(i);else prop[i]=[1,2,3][(R()*3)|0];continue;}}
   if(kind[i])continue;const kk=z==='pub'&&fi>0?K.RES:kd,ll=z==='pub'&&fi>0?2:L;kind[i]=kk;lvl[i]=ll;fi++;
   /* 사람 크기에 맞게 건물 한 채가 2×2 필지를 쓴다: 길 반대쪽(안쪽)과 옆 칸까지 같은 건물 칸으로 */if(type!=='forest'&&kk!==K.POLICE&&kk!==K.FIRE&&kk!==K.POWER){let ix=0,iy=0;{const sw=SW?sideW(i):null;if(sw){ix=-sw[0];iy=-sw[1];}else for(const [dx,dy] of D4){if(In(x+dx,y+dy)&&isR(id(x+dx,y+dy))){ix=-dx;iy=-dy;break;}}}
    const fr=j=>blk[j]===blk[i]&&!isR(j)&&!kind[j]&&!bigm[j]&&!pv[j]&&LVL[j]===LVL[i]&&!water(j)&&lmkA[j]<0;
    let got=false;if(ix||iy){for(const sd of [1,-1]){const sx=iy?sd:0,sy=ix?sd:0;if(!In(x+ix+sx,y+iy+sy))continue;const q=[id(x+ix,y+iy),id(x+sx,y+sy),id(x+ix+sx,y+iy+sy)];if(q.every(fr)){for(const j of q){kind[j]=kk;lvl[j]=ll;}got=true;break;}}}
    /* 21판(2026-12-14): 집·상가는 2×2 필지 모델만 짓는다 — 2×2를 못 잡은 길가 칸은 빈 건물 자리로 두지 않고 마당(포장·나무·쉼터)으로 */if(!got&&ver>=21){kind[i]=0;lvl[i]=0;fi--;const q=R();if(q<.35)pave(i);else if(q<.85)tree(i);else prop[i]=[1,2,3][(R()*3)|0];}}}
  /* metro: apartment complexes as 2×2 groups inside large residential blocks */
  if(type==='metro'&&z!=='com'){for(const i of c){const x=i%N,y=(i/N)|0;if(nearR(i)||kind[i]||bigm[i])continue;{const q3=[];for(let a=0;a<3;a++)for(let b=0;b<3;b++)q3.push(i+a*N+b);if(q3.every(k=>blk[k]===blk[i]&&!nearR(k)&&!kind[k]&&!bigm[k]&&LVL[k]===LVL[i])&&R()<(ver>=33?.85:.45)){for(const k of q3){kind[k]=K.COM;lmkA[k]=i;lvl[k]=2;}continue;}}const q=[i,i+1,i+N,i+N+1];if(q.every(k=>blk[k]===blk[i]&&!nearR(k)&&!kind[k]&&!bigm[k]&&LVL[k]===LVL[i])&&R()<(ver>=33?.85:.35)){for(const k of q){kind[k]=K.COM;lmkA[k]=i;lvl[k]=2;}}}}
  /* 23판(2026-12-14): 블록 안쪽도 짓는다 — 앞줄 뒤에 남은 2×2 자리(골목·보도에 닿는 곳)에 같은 용도 건물을 등을 맞대고 앉힌다 */
  if(ver>=23&&(z==='res'||z==='com')&&type!=='forest'){const kd2=z==='com'?K.COM:K.RES,fr2=j=>blk[j]===blk[c[0]]&&!isR(j)&&!kind[j]&&!bigm[j]&&!pv[j]&&!water(j)&&lmkA[j]<0&&!deco[j]&&!prop[j];
   for(const i of c){const x=i%N,y=(i/N)|0;if(!In(x+1,y+1))continue;const q=[i,id(x+1,y),id(x,y+1),id(x+1,y+1)];if(!q.every(j=>fr2(j)&&LVL[j]===LVL[i]))continue;let acc=false;for(const [ax,ay] of [[-1,0],[-1,1],[2,0],[2,1],[0,-1],[1,-1],[0,2],[1,2]]){if(!In(x+ax,y+ay))continue;const j=id(x+ax,y+ay);if(pv[j]&&LVL[j]===LVL[i]&&!kind[j]){acc=true;break;}}if(!acc||R()<.15)continue;for(const j of q){kind[j]=kd2;lvl[j]=L;}}}
  /* the middle: paved path ring + lawn with a tree or a bench */
  for(const i of c){if(kind[i]||pv[i]||bigm[i])continue;const x=i%N,y=(i/N)|0;let nb=0;for(const [dx,dy] of D4){const k=id(x+dx,y+dy);if(kind[k]&&kind[k]!==K.ROAD)nb++;}if(type==='forest'){if(R()<.35)tree(i);continue;}if(ver>=23){let sp=false;for(const [dx,dy] of D4){const k=id(x+dx,y+dy);if(In(x+dx,y+dy)&&LVL[k]===LVL[i]&&((kind[k]&&kind[k]!==K.ROAD)||pv[k]))sp=true;}if(sp&&R()<.75)pave(i);else if(R()<.45)tree(i);continue;}/* 23판: 남은 안쪽은 건물·보도에 같은 높이로 붙은 칸만 골목·마당 포장, 나머지는 나무·잔디(층진 땅을 포장하면 돌무더기처럼 보였다) */if((nb&&R()<.55)||z==='ind'||(z==='com'&&R()<.6))pave(i);else if(R()<.4)tree(i);else if(R()<.12)prop[i]=[1,2,3][(R()*3)|0];}}
 /* 농촌: 마을 중심 가까이 버스터미널 1곳, 길가 곳곳에 버스정류장 */
 if(type==='farm'){const cs=[];if(!FV)for(const [bi,b] of BL.entries()){if(!b.length)continue;let mx=0,my=0;for(const i of b){mx+=i%N;my+=(i/N)|0;}mx/=b.length;my/=b.length;cs.push([cdist(mx,my),b,bi]);}cs.sort((a,b)=>a[0]-b[0]);
  const sv=GB.farm;GB.farm='busTerminal 2 1';for(const [,b,bi] of cs.slice(0,8))if(placeBig(b,'farm',bi))break;GB.farm=sv;
  let last=[];for(let i=0;i<NN;i++){if(!land(i)||water(i)||kind[i]||bigm[i]||prop[i]||terr[i]===10||terr[i]===12||!nearR(i))continue;const x=i%N,y=(i/N)|0;if(last.some(([a,b])=>Math.abs(a-x)+Math.abs(b-y)<26))continue;if(R()<.6)continue;let dr=0;D4.forEach(([dx,dy],k)=>{const j=id(x+dx,y+dy);if(isR(j))dr=k;});prop[i]=stopP([.25,.75,0,.5][dr]);/* 정류장 앞(+z)이 길을 본다 */last.push([x,y]);}}
 /* 7. terrace edges in town: a ramp (lawn) or stairs (paved) here and there so people can climb */
 const walk=i=>land(i)&&!water(i)&&!isR(i)&&(kind[i]===0||kind[i]===K.PARK)&&lmkA[i]<0&&!bigm[i];
 for(let y=2;y<N-2;y++)for(let x=2;x<N-2;x++){const b=id(x,y);if(!walk(b)||sl[b]||deco[b]||prop[b]||cdist(x,y)>RAD*1.2)continue;D4.forEach(([dx,dy],di)=>{if(sl[b])return;const a=id(x-dx,y-dy),c2=id(x+dx,y+dy);if(!walk(a)||!walk(c2))return;if(LVL[a]===LVL[b]-1&&LVL[c2]===LVL[b]){let near=false;for(let r=-3;r<=3&&!near;r++)for(let s=-3;s<=3;s++){const k=id(x+r,y+s);if(In(x+r,y+s)&&sl[k]){near=true;break;}}if(near||R()>.5)return;const dir=dx===1?2:dx===-1?4:dy===1?1:3;sl[b]=dir+(pv[b]?4:0);}});}
 /* 7b. 물 둑(마크 규칙): 물보다 낮은 땅이 물 바로 옆에 있으면 물이 그쪽으로 쏟아지므로, 그 땅을 물 높이로 올려 둑을 만든다. 올릴 수 없는 칸(길·건물·경사·시설)이면 물을 그 높이로 낮춘다 */
 for(let it=0;it<8;it++){let ch=0;for(let i=0;i<NN;i++){if(!land(i)||!water(i))continue;const x=i%N,y=(i/N)|0;for(const [dx,dy] of D4){if(!In(x+dx,y+dy))continue;const j=id(x+dx,y+dy);if(!land(j)||water(j)||LVL[j]>=LVL[i])continue;if(!isR(j)&&(!kind[j]||kind[j]===K.PARK)&&!bigm[j]&&lmkA[j]<0&&!sl[j])LVL[j]=LVL[i];else LVL[i]=LVL[j];ch++;}}if(!ch)break;}
 /* 8. nature: forests, beaches, rocky tops */
 const fth=ver>=18&&T0==='resort'?.44:{forest:.42,farm:.56,ind:.56,city:.52,metro:.6}[type];/* 18판 휴양섬: 숲이 짙다 */
 if(!FV)for(let i=0;i<NN;i++){if(!land(i)||water(i)||kind[i]||pv[i]||deco[i]||prop[i]||terr[i]===10||terr[i]===12||bigm[i])continue;const x=i%N,y=(i/N)|0;const f=fbm(x/11+90,y/11);if(blk[i]<0||!dev(x,y)){if(ver>=20&&T0==='resort'&&cd[i]<=5&&fbm(x/9,y/9+50)>.2+cd[i]*.05)terr[i]=6;/* 20판 휴양섬(2026-12-13): 바닷가 모래사장을 더 넓게(해안에서 5칸까지, 숲보다 먼저) — 해수욕장·리조트 자리 */else if(f>fth)tree(i);else if((cd[i]===1||(T0==='resort'&&cd[i]<=3))&&fbm(x/9,y/9+50)>(T0==='resort'?.35:.55))terr[i]=6;/* 휴양섬은 모래사장이 넓다 */else if(LVL[i]>=4&&fbm(x/7+20,y/7)>.7)terr[i]=9;else if(f<.3&&R()<.05)terr[i]=11;}}
 const TPLT=[['templeHall',3,1,5,3,0],['yosa',9,1,1,3,-Math.PI/2],['sanshin',1,0,1,1,0],['buddhaShrine',0,2,3,3,Math.PI/2],['stoneLantern',5,4,1,1,0],['stonePagoda',5,5,1,1,0],['bellPavilion',1,6,2,2,0],['iljumun',4,9,3,1,0],['lotusLanterns',4,7,3,1,0],['lotusLanterns',7,4,3,1,0],['danggan',3,8,1,1,0],['stoneCairn',8,8,1,1,0],['stoneCairn',0,5,1,1,0]],TPLS=new Set(TPLT.map(e=>e[0]).concat(['templeComplex']));
 /* 8b. 산사(산지가람): 농촌·숲 섬의 산 중턱이나 꼭대기(3단 이상), 높이 차 1단 안쪽인 10×10 터. 일주문은 길에서 걸어 올라오기 가장 가까운 쪽을 보고, 그 길을 박석 산길(단 차이는 돌계단)로 잇는다 */
 if(type==='farm'||type==='forest'||(ver>=18&&T0==='resort')){const S=10,dist=new Int32Array(NN).fill(-1),par=new Int32Array(NN).fill(-1),q=[];for(let i=0;i<NN;i++)if(isR(i)){dist[i]=0;q.push(i);}
  for(let h=0;h<q.length;h++){const i=q[h],x=i%N,y=(i/N)|0;for(const [dx,dy] of D4){if(!In(x+dx,y+dy))continue;const j=id(x+dx,y+dy);if(dist[j]>=0||ocean[j]||water(j)||kind[j]||bigm[j]||lmkA[j]>=0||Math.abs(LVL[j]-LVL[i])>1)continue;dist[j]=dist[i]+1;par[j]=i;q.push(j);}}
  const SA={'z+':0,'x+':Math.PI/2,'z-':Math.PI,'x-':-Math.PI/2},atw=(x0,y0,dir,c,r)=>{const sa=SA[dir],cs=Math.round(Math.cos(sa)),sn=Math.round(Math.sin(sa)),lx=c+.5-S/2,lz=r+.5-S/2,X=Math.floor(x0+S/2+lx*cs+lz*sn),Y=Math.floor(y0+S/2-lx*sn+lz*cs);return In(X,Y)?id(X,Y):-1;};
  let best=null,bs=-1e9;for(const [MN,SP] of [[3,1],[2,1],[3,2]]){if(best)break;for(let y0=1;y0+S<N-1;y0++)for(let x0=1;x0+S<N-1;x0++){let mn=99,mx=0,ok=true;
   for(let yy=y0;yy<y0+S&&ok;yy++)for(let xx=x0;xx<x0+S;xx++){const j=id(xx,yy);if(ocean[j]||water(j)||kind[j]||bigm[j]||lmkA[j]>=0||cd[j]<2||terr[j]===10||terr[j]===12){ok=false;break;}const L=LVL[j];if(L<mn)mn=L;if(L>mx)mx=L;}
   if(!ok||mn<MN||mx-mn>SP)continue;
   for(const dir of ['z+','z-','x+','x-']){const F=atw(x0,y0,dir,5,S);if(F<0||dist[F]<0||ocean[F]||LVL[F]>mx||LVL[F]<mx-1)continue;if(LVL[F]<mx&&(isR(F)||(par[F]>=0&&LVL[par[F]]<mx-1)))continue;
    const sc=-dist[F]+mx*.6+R()*.5;if(sc>bs){bs=sc;best=[x0,y0,S,S,dir,mx,F];}}}}
  if(best){const [x0,y0,w,d,dir,L0,F]=best;for(let yy=y0-1;yy<=y0+d;yy++)for(let xx=x0-1;xx<=x0+w;xx++){if(!In(xx,yy))continue;const j=id(xx,yy);if(xx<x0||yy<y0||xx>=x0+w||yy>=y0+d){if(!isR(j))sl[j]=0;continue;}sl[j]=0;LVL[j]=L0;terr[j]=0;deco[j]=0;lvl[j]=0;pv[j]=0;prop[j]=0;}
   /* 산길: 일주문 앞에서 길까지 */if(!isR(F))LVL[F]=L0;{const code=(a,b)=>{const dx=(a%N)-(b%N),dy=((a/N)|0)-((b/N)|0);return (dx===1?2:dx===-1?4:dy===1?1:3)+4;};let k=F,g=0;while(k>=0&&!isR(k)&&g++<400){pv[k]=1;deco[k]=0;prop[k]=0;terr[k]=0;lvl[k]=0;sl[k]=0;k=par[k];}
    k=F;g=0;while(k>=0&&!isR(k)&&g++<400){const n=par[k];if(n>=0){if(LVL[n]===LVL[k]-1)sl[k]=code(k,n);else if(LVL[n]===LVL[k]+1&&!isR(n))sl[n]=code(n,k);}k=n;}}
   /* 사찰 틀(지역 10열×10행, 앞 = 10행 쪽): 전각·석물·석불단·연등은 각각 따로 놓인 건물이라 하나씩 옮기고 지울 수 있다. 마당은 모래, 축선 길은 박석, 빈자리는 숲 */
   const sa=SA[dir],cs=Math.round(Math.cos(sa)),sn=Math.round(Math.sin(sa)),DN=a=>{const k=((Math.round(a/(Math.PI/2))%4)+4)%4;return ['z+','x+','z-','x-'][k];},at=(c,r)=>atw(x0,y0,dir,c,r),used=new Set();
   for(const [f,c0,r0,lw,ld,ia] of TPLT){const lx=c0+lw/2-S/2,lz=r0+ld/2-S/2,cx=x0+S/2+lx*cs+lz*sn,cz=y0+S/2-lx*sn+lz*cs,fw=sn?ld:lw,fd=sn?lw:ld,bx0=Math.round(cx-fw/2),by0=Math.round(cz-fd/2);
    BIGS.push([f,bx0,by0,fw,fd,DN(sa+ia)]);for(let yy=by0;yy<by0+fd;yy++)for(let xx=bx0;xx<bx0+fw;xx++){const j=id(xx,yy);bigm[j]=1;used.add(j);}}
   for(let r=0;r<S;r++)for(let c=0;c<S;c++){const j=at(c,r);if(used.has(j))continue;if((r>=4&&r<=8&&c>=3&&c<=8)||(c===8&&r>=1&&r<=3)||(c===2&&r===5))terr[j]=6;else tree(j);}for(const r of [6,8]){const j=at(5,r);if(!used.has(j)){terr[j]=0;pv[j]=1;}}
   /* 절 아랫마을: 산사에서 조금 떨어진(5~22칸) 집은 한옥으로 — 2×2 집터는 그대로 바꾸고, 붙은 1칸 집 네 칸은 한옥 한 채로 */
   const tcx=x0+w/2,tcy=y0+d/2,RESN=new Set(['farmhouse','slateHouse','yangok','yangokBlue','terraceApt','mixedTower','country','cityHome','peanut','cabin','container','penthouse']),dd=(x,y)=>Math.hypot(x-tcx,y-tcy);
   for(const b of BIGS){if(!b||!RESN.has(b[0])||b[3]!==2||b[4]!==2)continue;const q=dd(b[1]+1,b[2]+1);if(q>=5&&q<=22&&R()<.85)b[0]='hanok';}
   for(let y=1;y<N-2;y++)for(let x=1;x<N-2;x++){const q=dd(x+1,y+1);if(q<5||q>22)continue;const c4=[id(x,y),id(x+1,y),id(x,y+1),id(x+1,y+1)];if(!c4.every(j=>kind[j]===K.RES&&!bigm[j]&&lmkA[j]<0&&LVL[j]===LVL[c4[0]]))continue;if(R()<.3)continue;let hd='z+';if(ver>=23){hd='';const L4=LVL[c4[0]],wk=(a,b)=>In(a,b)&&LVL[id(a,b)]===L4&&(isR(id(a,b))||pv[id(a,b)]);for(const [dn,p1] of [['z+',[x+1,y+2]],['z-',[x+1,y-1]],['x+',[x+2,y+1]],['x-',[x-1,y+1]]])if(wk(...p1)){hd=dn;break;}/* 대문 칸(3D __DOOR와 같은 자리) */if(!hd)continue;}/* 23판: 한옥 대문은 길·보도 쪽으로(닿는 쪽이 없으면 바꾸지 않는다) */for(const j of c4){kind[j]=0;lvl[j]=0;bigm[j]=1;}BIGS.push(['hanok',x,y,2,2,hd]);}
   /* 빈 땅에도 한옥 몇 채: 길에 붙은(같은 높이) 평평한 2×2 자리, 서로 3칸 넘게 떨어지게 */{const placed=[];const FD={'z+':[0,1],'z-':[0,-1],'x+':[1,0],'x-':[-1,0]};for(let t=0;t<4000&&placed.length<5;t++){const x=1+((R()*(N-4))|0),y=1+((R()*(N-4))|0),q=dd(x+1,y+1);if(q<6||q>20)continue;const c4=[id(x,y),id(x+1,y),id(x,y+1),id(x+1,y+1)],L=LVL[c4[0]];
    if(!c4.every(j=>!ocean[j]&&!water(j)&&!kind[j]&&!bigm[j]&&lmkA[j]<0&&!pv[j]&&!sl[j]&&LVL[j]===L&&terr[j]!==10&&terr[j]!==12))continue;if(placed.some(([a,b])=>Math.abs(a-x)<4&&Math.abs(b-y)<4))continue;
    let dir=null;for(const [dn,[fx,fy]] of Object.entries(FD)){const r1=fx>0?[[x+2,y],[x+2,y+1]]:fx<0?[[x-1,y],[x-1,y+1]]:fy>0?[[x,y+2],[x+1,y+2]]:[[x,y-1],[x+1,y-1]];if(r1.every(([a,b])=>In(a,b)&&isR(id(a,b))&&LVL[id(a,b)]===L)){dir=dn;break;}}if(!dir)continue;
    for(const j of c4){deco[j]=0;terr[j]=0;lvl[j]=0;prop[j]=0;bigm[j]=1;}BIGS.push(['hanok',x,y,2,2,dir]);placed.push([x,y]);}}}}
 /* 사찰은 섬에 하나: 산사가 섰으면 다른 사찰(2×2)은 빼고, 없으면 사찰 하나만 남긴다 */{let keep=BIGS.some(b=>b&&b[0]==='templeHall');for(let k=BIGS.length-1;k>=0;k--){const b=BIGS[k];if(!b||b[0]!=='temple')continue;if(!keep){keep=true;continue;}for(let yy=b[2];yy<b[2]+b[4];yy++)for(let xx=b[1];xx<b[1]+b[3];xx++)bigm[id(xx,yy)]=0;BIGS.splice(k,1);}}
 /* 9. 고립 건물 없애기: 길에서 걸어서(같은 높이, 또는 경사로 한 단) 못 닿는 건물 칸은 이웃 길·마당 높이로 땅을 맞추고, 그래도 안 되면 비워 풀밭으로 */
 {const bld=i=>(kind[i]>=K.RES&&kind[i]!==K.WATER&&kind[i]!==K.PARK)||bigm[i];
  for(let pass=0;pass<3;pass++){const seen=new Uint8Array(NN),q=[];for(let i=0;i<NN;i++)if(isR(i)){seen[i]=1;q.push(i);}
   for(let h=0;h<q.length;h++){const i=q[h],x=i%N,y=(i/N)|0;for(const [dx,dy] of D4){if(!In(x+dx,y+dy))continue;const j=id(x+dx,y+dy);if(seen[j]||ocean[j]||water(j))continue;if(!(LVL[j]===LVL[i]||((sl[i]||sl[j])&&Math.abs(LVL[j]-LVL[i])<=1)))continue;if(bld(j)){seen[j]=2;continue;}seen[j]=1;q.push(j);}}
   const G=new Map();for(let i=0;i<NN;i++){if(!bld(i))continue;let g=lmkA[i]>=0?'l'+lmkA[i]:'t'+i;if(bigm[i]){const b=BIGS.find(([,x0,y0,w,d])=>i%N>=x0&&i%N<x0+w&&((i/N)|0)>=y0&&((i/N)|0)<y0+d);g=b?'b'+BIGS.indexOf(b):g;}if(!G.has(g))G.set(g,[]);G.get(g).push(i);}
   let fixed=0;for(const [g,cells] of G){if(cells.some(i=>seen[i]===2))continue;if(g[0]==='b'&&BIGS[+g.slice(1)]&&(BIGS[+g.slice(1)][0]==='grave'||TPLS.has(BIGS[+g.slice(1)][0])))continue;/* 산소는 산길로 오르니 길 연결 없이 둔다 */
    if(cells.length===1&&!bigm[cells[0]]){const i=cells[0],x=i%N,y=(i/N)|0;let lv=-1;for(const [dx,dy] of D4){if(!In(x+dx,y+dy))continue;const j=id(x+dx,y+dy);if(seen[j]===1&&!sl[j]&&Math.abs(LVL[j]-LVL[i])===1){const ok=D4.every(([ex,ey])=>{if(!In(x+ex,y+ey))return true;const k=id(x+ex,y+ey);return ocean[k]||(Math.abs(LVL[k]-LVL[j])<=1&&!sl[k]);});if(ok){lv=LVL[j];break;}}}
     if(lv>0){LVL[i]=lv;fixed++;continue;}}
    if(pass<2)continue;/* 마지막: 비운다 */for(const i of cells){kind[i]=0;lmkA[i]=-1;bigm[i]=0;lvl[i]=0;pv[i]=0;}const bi=g[0]==='b'?+g.slice(1):-1;if(bi>=0)BIGS[bi]=null;fixed++;}
   if(!fixed&&pass<2)continue;}
  for(let k=BIGS.length-1;k>=0;k--)if(!BIGS[k])BIGS.splice(k,1);}
 if(ver>=19)for(let g=0;g<30;g++){let c=0;for(let i=0;i<NN;i++)if(kind[i]===K.ROAD&&!ocean[i]){const x=i%N,y=(i/N)|0;for(const [dx,dy] of D4){const k=id(x+dx,y+dy);if(In(x+dx,y+dy)&&kind[k]===K.ROAD&&!ocean[k]&&LVL[k]>LVL[i]+1){LVL[k]=LVL[i]+1;c++;}}}if(!c)break;}/* 19판: 마지막에 한 번 더 — 길끼리 두 단 넘는 턱 없게 */
 const H=new Uint8Array(HN*HN);for(let y=0;y<HN;y++)for(let x=0;x<HN;x++)H[y*HN+x]=Math.max(0,(LVL[id(Math.min(x,N-1),Math.min(y,N-1))]||1)-1);
 const FARMB=new Uint8Array(NN);{const FIT=new Set(['greenhouseFarm','pumpHouse','containerStore','villageTree','wind','barn','silo','cowshed','riceMill','flourMill','farmhouse','equestrian','dairy','hut','tiller']);for(const [f,x0,y0,W,Dd] of BIGS){if(!FIT.has(f))continue;for(let yy=y0;yy<y0+Dd;yy++)for(let xx=x0;xx<x0+W;xx++)if(In(xx,yy))FARMB[id(xx,yy)]=1;}}
 /* 논밭 자리: 차도 바로 옆·섬 바깥 가장자리·산비탈에는 두지 않는다(평야에만) — 그런 칸은 풀밭(가끔 나무)으로 */{const CR=Math.max(3,Math.round(N/45));for(let i=0;i<NN;i++){const t=terr[i];if(t!==10&&t!==12)continue;const x=i%N,y=(i/N)|0;const nearRd=D4.some(([dx,dy])=>In(x+dx,y+dy)&&isR(id(x+dx,y+dy)))||[[1,0],[-1,0],[0,1],[0,-1],[1,1],[1,-1],[-1,1],[-1,-1]].some(([dx,dy])=>{if(!In(x+dx,y+dy))return false;const j=id(x+dx,y+dy);return (kind[j]>=K.RES&&kind[j]!==K.PARK&&kind[j]!==K.ROAD)||(bigm[j]&&!FARMB[j]);})/* 논밭 옆에는 농사 시설 말고 일반 건물이 붙지 않게 */;if(nearRd||cd[i]<=CR||MT[i]>=.1){terr[i]=0;lvl[i]=0;if(!nearRd&&!prop[i]&&!kind[i]&&R()<.2)tree(i);}}}
 /* 논밭 정돈: 같은 높이로 이어진 논·밭 묶음이 작으면(흩뿌려진 조각) 풀밭으로 */{const seen=new Uint8Array(NN);for(let s0=0;s0<NN;s0++){const t=terr[s0];if(seen[s0]||(t!==10&&t!==12))continue;const c=[s0];seen[s0]=1;for(let h=0;h<c.length;h++){const i=c[h],x=i%N,y=(i/N)|0;for(const [dx,dy] of D4){if(!In(x+dx,y+dy))continue;const j=id(x+dx,y+dy);if(!seen[j]&&terr[j]===t&&LVL[j]===LVL[i]){seen[j]=1;c.push(j);}}}if(c.length<(t===12?6:5))for(const i of c){terr[i]=0;lvl[i]=0;}}}
 /* 밭·논과 잔디 사이엔 경사를 두지 않는다(단차가 생김) */for(let i=0;i<NN;i++){if(!sl[i]||sl[i]>4)continue;const x=i%N,y=(i/N)|0,D=[null,[0,1],[1,0],[0,-1],[-1,0]][sl[i]],j=In(x+D[0],y+D[1])?id(x+D[0],y+D[1]):-1,f=k=>k>=0&&(terr[k]===10||terr[k]===12);if(f(i)||f(j))sl[i]=0;}
 /* 논 사이엔 경사가 없다 — 논 칸의 경사는 없애 계단식 단으로(밭 경사는 밭흙 경사로 남긴다). 섬 가장자리 절벽에 바로 붙은 논은 풀 둔치로 */for(let i=0;i<NN;i++){if(sl[i]&&terr[i]===12&&!isR(i)&&pv[i]!==6)sl[i]=0;}
 for(let i=0;i<NN;i++){if(terr[i]!==12)continue;const x=i%N,y=(i/N)|0;let e=false;for(let a=-1;a<=1&&!e;a++)for(let b=-1;b<=1;b++){if(!In(x+b,y+a)||!land(id(x+b,y+a))){e=true;break;}}if(e){terr[i]=0;lvl[i]=0;}}
 if(shape==='sea'){/* 둥근 섬 테두리 안의 바다는 섬 위의 물(1단)로: 가장자리는 섬 밖으로 쏟아지는 폭포가 된다 */for(let y=3;y<N-3;y++)for(let x=3;x<N-3;x++){const i=id(x,y);if(!ocean[i])continue;if(Math.hypot(x-cx,y-cy)/(44*Sc)+(fbm(x/18/Sc+7,y/18/Sc)-.5)*.3>=1)continue;ocean[i]=0;terr[i]=TWA;LVL[i]=1;if(!(ver>=14&&kind[i]===K.ROAD))kind[i]=0;/* 14판: 섬 사이 다리는 남긴다(길이 끊기지 않게) */deco[i]=0;pv[i]=0;sl[i]=0;prop[i]=0;lvl[i]=0;}}
 /* 23판(2026-12-14): 시가지에 남은 빈 땅 채우기 — 건물 둘레(4칸 안)의 빈 칸에 길·보도로 드나들 수 있는 2×2 자리가 있으면 상가를, 그래도 남는 잔디·빈 포장은 나무로. 인도와 건물에 붙은 포장(대문 앞·골목)은 그대로 둔다 */
 if(ver>=23&&type!=='farm'){const isB=j=>kind[j]===K.RES||kind[j]===K.COM||kind[j]===K.IND||bigm[j]||lmkA[j]>=0,town=new Uint8Array(NN);
  for(let i=0;i<NN;i++){if(!isB(i))continue;const x=i%N,y=(i/N)|0;for(let a=-4;a<=4;a++)for(let b=-4;b<=4;b++)if(In(x+b,y+a))town[id(x+b,y+a)]=1;}
  {const SAC=new Set(['templeHall','yosa','sanshin','buddhaShrine','stoneLantern','stonePagoda','bellPavilion','iljumun','lotusLanterns','danggan','stoneCairn','grave']);/* 산사 경내는 손대지 않고, 모든 큰 건물의 대문 칸과 그 앞 칸은 비워 둔다 */
   for(const [f,x0,y0,w,d,dir] of BIGS){if(SAC.has(f)){for(let yy=y0-4;yy<y0+d+4;yy++)for(let xx=x0-4;xx<x0+w+4;xx++)if(In(xx,yy))town[id(xx,yy)]=0;continue;}const cx=x0+Math.floor(w/2),cy=y0+Math.floor(d/2),D={'z-':[cx,y0-1,0,-1],'x+':[x0+w,cy,1,0],'x-':[x0-1,cy,-1,0]}[dir]||[cx,y0+d,0,1];for(const t of [0,1,2])for(const o of [-1,0,1]){const xx=D[0]+D[2]*t+(D[3]?o:0),yy=D[1]+D[3]*t+(D[2]?o:0);if(In(xx,yy))town[id(xx,yy)]=0;}}}
  const side=i=>{if(!pv[i])return false;const x=i%N,y=(i/N)|0;for(const [dx,dy] of D4){if(!In(x+dx,y+dy))continue;const k=id(x+dx,y+dy);if(isR(k)||isB(k))return true;}return false;}/* 인도·대문 앞 포장 */
  const free=i=>town[i]&&RSV[i]!==6&&land(i)&&!water(i)&&!isR(i)&&!isB(i)&&!kind[i]&&!prop[i]&&!sl[i]&&terr[i]!==10&&terr[i]!==12&&!side(i);
  for(let y=1;y<N-2;y++)for(let x=1;x<N-2;x++){const i=id(x,y);if(!free(i))continue;const q=[i,id(x+1,y),id(x,y+1),id(x+1,y+1)];if(!q.every(j=>free(j)&&LVL[j]===LVL[i]))continue;
   let acc=false,cl=0;for(const [ax,ay] of [[-1,0],[-1,1],[2,0],[2,1],[0,-1],[1,-1],[0,2],[1,2]]){if(!In(x+ax,y+ay))continue;const j=id(x+ax,y+ay);if(LVL[j]!==LVL[i])continue;if(isR(j)||(pv[j]&&!isB(j)))acc=true;if(kind[j]===K.COM&&lvl[j])cl=lvl[j];}
   if(!acc||R()<.15)continue;for(const j of q){kind[j]=K.COM;lvl[j]=cl||(1+((R()*2)|0));pv[j]=0;deco[j]=0;}}
  for(let i=0;i<NN;i++){if(!free(i)||deco[i])continue;if(R()<.7){pv[i]=0;tree(i);}}}
 /* 21판(2026-12-14): 집·상가는 2×2 필지 모델만 지으므로, 다 만든 뒤 2×2로 못 묶이는 건물 칸(높이가 갈렸거나 길이 끼어든 칸)은 빈 자리로 두지 않고 마당으로. 짓는 쪽(block3d)과 같은 순서·같은 조건으로 묶어 본다 */
 if(ver>=21){const dn=new Uint8Array(NN),isB=i=>kind[i]===K.RES||kind[i]===K.COM||kind[i]===K.IND;for(let y=1;y<N-1;y++)for(let x=1;x<N-1;x++){const i=id(x,y);if(dn[i]||!isB(i)||bigm[i]||lmkA[i]>=0)continue;
   const okT=(xx,yy)=>{if(xx<1||yy<1||xx>=N-1||yy>=N-1)return false;const j=id(xx,yy);if(j===i)return true;if(dn[j]||bigm[j]||lmkA[j]>=0||kind[j]===K.ROAD||LVL[j]!==LVL[i]||sl[j])return false;if(kind[j]===kind[i])return true;return (kind[j]===K.EMPTY||kind[j]===K.PARK)&&!pv[j]&&!deco[j]&&!prop[j];};
   let mg=false;for(const ay of [y,y-1]){for(const ax of [x,x-1])if(okT(ax,ay)&&okT(ax+1,ay)&&okT(ax,ay+1)&&okT(ax+1,ay+1)){for(const [u,v] of [[0,0],[1,0],[0,1],[1,1]])dn[id(ax+u,ay+v)]=1;mg=true;break;}if(mg)break;}
   if(!mg){kind[i]=0;lvl[i]=0;const h=((i*2654435761)>>>0)%100;if(!pv[i]){if(h<45&&!sl[i])deco[i]=1+(h%20);else pave(i);}}}}
 /* 벤치는 공원에만: 공원이 아니게 된 칸에 남은 벤치(1)는 치운다. 횡단보도 끝 칸에 놓인 원두막(30)·정류장(31)도 치운다.
    (만드는 도중이 아니라 맨 끝에서 지운다 — 난수 순서가 그대로라 같은 씨앗의 섬 모양은 바뀌지 않는다) */for(let i=0;i<NN;i++){if(prop[i]===1&&kind[i]!==K.PARK)prop[i]=0;const t=(prop[i]&15)|((prop[i]>>7)<<4);if((t===30||t===31)&&nearCW(i))prop[i]=0;}
 /* 24판: 선로 띠 마무리 — 나중 단계(도로망 정리·집 채우기·높이 고르기)가 띠를 건드렸으면 그 칸에서 바깥쪽을 자른다. 땅 위 칸은 풀밭으로 비운다 */
 const railFin=()=>{if(!RAIL||RAIL.length<7)return null;const [ax,r,a0,b0,L0,s0,s1]=RAIL,at=t=>ax===1?id(t,r):id(r,t),pp=(t,k)=>ax===1?id(t,r+k):id(r+k,t),okc=t=>{const j=at(t);if(isR(j))return isR(pp(t,-1))&&isR(pp(t,1))?2:0;/* 건널목: 선로를 직각으로 건너는 길 */if(bigm[j]||lmkA[j]>=0||(kind[j]&&kind[j]!==K.PARK))return 0;if(water(j)||LVL[j]<L0)return 3;return LVL[j]===L0?1:0;};
  const S2=RAIL.length>=9,inS=t=>(t>=s0&&t<=s1)||(S2&&t>=RAIL[7]&&t<=RAIL[8]);let a=a0,b=b0;if(S2){/* 34판: 양 끝이 역 — 자르지 않는다 */}else{for(let t=s1+1;t<=b0;t++)if(!okc(t)){b=t-1;break;}for(let t=s0-1;t>=a0;t--)if(!okc(t)){a=t+1;break;}while(b>s1&&okc(b)!==1)b--;while(a<s0&&okc(a)!==1)a++;if(b-s1<4)b=s1;if(s0-a<4)a=s0;if(b-s1+s0-a<8)return null;}
  for(let t=a;t<=b;t++){if(inS(t))continue;const j=at(t),v=S2&&okc(t)===0&&!bigm[j]&&!(lmkA[j]>=0)&&!isR(j)?1:okc(t);if(v===1){deco[j]=0;prop[j]=0;pv[j]=0;kind[j]=0;if(terr[j]!==TWA)terr[j]=0;lvl[j]=0;}else if(v===3){deco[j]=0;prop[j]=0;}}if(ver>=27&&L0>=2){/* 27판(2026-12-17) 지하차도: 같은 단에서 길이 선로를 곧게 건너는 곳은 길을 한 단 내려 선로 밑으로 지나가게 한다 — 건널목 칸과 그 앞뒤 한 칸(비탈)을 한 단 낮추고, 비탈 다음 칸은 원래 단의 길이어야 한다. 선로는 그 칸에서 낮은 땅 위 다리가 되고(놀이 쪽 철교 규칙), 앞뒤 선로 칸이 비어 있어야 철교가 차 높이만큼 오른다 */
   const rd=j=>j>=0&&isR(j)&&LVL[j]===L0,plain=t=>t>=a&&t<=b&&okc(t)===1&&!inS(t);
   for(let t=a;t<=b;t++){if(okc(t)!==2||LVL[at(t)]!==L0)continue;let q=t;while(q+1<=b&&okc(q+1)===2&&LVL[at(q+1)]===L0)q++;
    let ok=plain(t-1)&&plain(q+1);for(let k=t;k<=q&&ok;k++)for(const sg of [-1,1]){if(!rd(pp(k,sg))||!rd(pp(k,2*sg)))ok=false;}
    for(const sg of [-1,1])for(const e of [t-1,q+1])if(ok&&isR(pp(e,sg)))ok=false;/* 비탈 칸 옆(선로 방향)에 다른 길이 붙으면 교차로라 못 내린다 */
    if(ok)for(let k=t;k<=q;k++){LVL[at(k)]=L0-1;for(const sg of [-1,1])LVL[pp(k,sg)]=L0-1;}t=q;}}
  return [ax,r,a,b,L0,s0,s1];};
 if(CAMPH){/* 31판: 캠핑장 둘레 숲 — 비어 있는 땅에 나무를 빽빽이(침엽수 섞어) */for(let i=0;i<NN;i++)if(CAMPH[i]&&land(i)&&!water(i)&&!kind[i]&&!bigm[i]&&!pv[i]&&!deco[i]&&!prop[i]&&R()<.72)deco[i]=R()<.45?21:1+((R()*20)|0);}const RF_=ver>=27?railFin():undefined;/* 27판: 지하차도가 LVL을 바꾸므로 내보내기(b64e) 전에(26판 이전은 예전 순서 그대로) */return {N,HN,K,TWA,H:b64e(H),terr:b64e(terr),kind:b64e(kind),lvl:b64e(lvl),deco:b64e(deco),ocean:b64e(ocean),LVL:b64e(LVL),lmkA:b64e(new Uint8Array(lmkA.buffer)),gv:ver,pv:b64e(pv),sl:b64e(sl),prop:b64e(prop),big:BIGS,rail:ver>=27?RF_:railFin(),auto:type!=='farm'&&type!=='forest',hmin:0,hmax:FV?7:maxL};};
