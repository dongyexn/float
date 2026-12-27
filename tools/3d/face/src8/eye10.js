/*@SHAPE*/
/* ── 눈매 다듬기(10판). 원본 윤곽을 그대로 쓰되 ① 흰자를 조금만 줄이고(눈동자 크기는 그대로) ② 따라 찍은 점의 각을 풀어 한 붓 곡선으로 만든다.
   [눈꼬리 쪽 흰자, 눈머리 쪽 흰자, 위 덮임, 아래 덮임(-면 살짝 띄움), 눈동자 배율] */
const smooth=(p,n,cor)=>{const c=cor||[],fix=j=>!j||j===p.length-1||c.includes(j);for(;n>0;n--)p=p.map((q,j)=>fix(j)?q:[(p[j-1][0]+2*q[0]+p[j+1][0])/4,(p[j-1][1]+2*q[1]+p[j+1][1])/4]);return p;};
const atX=(P,x)=>{let d=1e9,v=0;for(const q of P){const z=Math.abs(q[0]-x);if(z<d){d=z;v=q[1];}}return v;};
{const e={'동글':[70,28,12,3],'강아지':[64,18,40,30],'별눈':[74,30,12,3],'인형':[76,32,12,4],'단아':[78,34,44,16],'온화':[78,32,60,16],'새침':[88,46,44,3],'화려':[96,58,70,10],'당찬':[92,50,52,8],'열혈':[78,34,14,3],'날카':[116,58,84,14],'매서운':[88,52,46,3,1.22],'졸린':[88,34,120,6],'새초롬':[88,42,130,16]};
/* 눈매마다 가장 예쁜 [크기, 각도(+ 눈꼬리 올림)]. 눈매 14 × 크기·각도 셋을 3D로 찍어 고른 값(2026-12-26 사용자: 크기와 각도에 따라 예뻐진다). 눈동자는 눈과 같은 비율로 커질 뿐 기울지 않는다 */
const FIT={'새침':[1.25,-11],'화려':[1.26,-11],'날카':[1.22,-9],'매서운':[1.32,-9],'당찬':[1.14,-7],'열혈':[1.14,-6],'동글':[1.13,0],'별눈':[1.13,0],'인형':[1.10,0],'강아지':[1.12,7],'온화':[1.26,7],'단아':[1.19,5],'졸린':[1.30,6],'새초롬':[1.22,4]};
for(const k in e){const S=SH[k];if(!S)continue;const [L,Rr,T,Bt,m=1]=e[k];S.e=[S.e[0],S.e[1],S.e[2]*m,S.e[3]*m];const [xc,yc,a,b]=S.e,X=S.i.map(q=>q[0]),kl=Math.min(1,(a+L)/(xc-Math.min(...X))),kr=Math.min(1,(a+Rr)/(Math.max(...X)-xc)),ku=Math.min(1,(b-T)/Math.max(1,yc-atX(S.i,xc))),krl=Math.max(kr,(a+12)/(Math.max(...S.l.map(q=>q[0]))-xc)),kd=(b-Bt)/(atX(S.l,xc)-yc),tl=({'단아':.17})[k]||0/* 처진 눈꼬리를 들어 올린다 */,F=q=>[xc+(q[0]-xc)*(q[0]<xc?kl:kr),yc+(q[1]-yc)*(q[1]<yc?ku:kd)-tl*Math.max(0,xc-q[0]-60)],i0=S.i,lid0=S.lid,R0=RAW[k],cr=(P,w)=>{const z=R0[w].find(p=>p[2]);if(!z)return [];const c=[(z[0]-R0.e[0])*1.32+EC[0],(z[1]-R0.e[1])*1.32+EC[1]];let j=0,d=1e9;P.forEach((p,n)=>{const h=Math.hypot(p[0]-c[0],p[1]-c[1]);if(h<d){d=h;j=n;}});P[j]=c;return [j];},ci=cr(i0,'i'),cn=cr(S.o,'o');
 const i=i0.map(F);S.o=smooth(S.o.map((q,j)=>[i[j][0]+q[0]-i0[j][0],i[j][1]+q[1]-i0[j][1]]),22,cn);S.i=smooth(i,22,ci);S.l=smooth(S.l.map(q=>{const z=F(q),r=z[1];return q[0]>xc?[xc+(q[0]-xc)*(kr+(krl-kr)*Math.min(1,Math.max(0,(r-S.i[S.i.length-1][1])/90))),r]:z;}),14);
 {const [z,r]=FIT[k]||[1,0],R_=r*Math.PI/180,cs=Math.cos(R_)*z,sn=Math.sin(R_)*z,g=q=>[xc+(q[0]-xc)*cs-(q[1]-yc)*sn,yc+(q[0]-xc)*sn+(q[1]-yc)*cs];S.fit=z;S.fg=g;for(const n of['o','i','l'])S[n]=S[n].map(g);S.e=[xc,yc,a*z,b*z];}
 S.top=Math.min(...S.o.map(p=>p[1]));S.lid=Math.min(...S.i.map(p=>p[1]));S.bot=Math.max(...S.l.map(p=>p[1]));
 if(S.c){const c=smooth(even(sample(S.c.map(q=>[xc+(q[0]-xc)*(q[0]<xc?kl:Math.max(kr,.95)),q[1]+Math.min(...i.map(p=>p[1]))-lid0])),24),26);S.c=c.filter((_,j)=>j%4===0).map(S.fg);}}}
/*@LASH*/
/* 속눈썹 가닥: 밑동이 넓게 풀리며 띠에서 자라 나오고, 끝은 위로 말린다 */
const lashPath=(S,L,P)=>{const o=P.o,N=o.length-1,T=[];for(let [d,len,bw,up] of L.s){len*=S.fit||1;bw*=S.fit||1;const j=Math.max(3,Math.min(N-6,Math.round(S.t0+d*N))),q=o[j],[x,y]=nor(o,j),c0=S.cn&&Math.abs(d)<.05,bx=c0?-.95:x*.80-.34-up*.42,by=c0?-.05-up*.45:y*.80-up*.06,m=Math.hypot(bx,by),v=[bx/m,by/m],hb=bw*.72;
  const walk=sg=>{let k=j,l=0;while(k>1&&k<N-1&&l<hb){l+=Math.hypot(o[k+sg][0]-o[k][0],o[k+sg][1]-o[k][1]);k+=sg;}return [...o[k],k];},A=walk(-1),B=walk(1),cu=len*.26/* 끝이 말리는 정도 */,tp=[q[0]+v[0]*len+cu*.10,q[1]+v[1]*len-cu],
  ct=(p,k,u)=>[q[0]+v[0]*len*k+(p[0]-q[0])*u,q[1]+v[1]*len*k+(p[1]-q[1])*u+cu*.42],c1=ct(A,.42,.42),c2=ct(B,.34,.36),in_=k=>{const a=o[k],b=P.i[k];return [(a[0]+b[0])/2,(a[1]+b[1])/2];};
  T.push(`M${P2(in_(A[2]))}L${P2(A)}Q${P2(c1)} ${P2(tp)}Q${P2(c2)} ${P2(B)}L${P2(in_(B[2]))}Z`);}
 return [path([...o,...P.i.slice().reverse()])+T.join(''),path(o,false)+T.join('')];};
/*@IRIS*/
/* ── 눈동자(10판): 원본의 셀 채색 순서. 어두운 위 → 아래 빛(경계 또렷, 얇은 밝은 선) → 웅덩이 → U자 동공 → 눈꺼풀 그늘 → 테 → 빛. 번짐으로 덮지 않는다 */
const dab0=dab,iris=(S,o,flip,lidY,lc,lidAt)=>{const [x,y,a,b]=S.e,I0=IR[o.ir]||IR['기본'],I=o.sym?{...IR[o.sym]}:o.dull?{...I0,wk:.4,pool:0,hi:[]}:I0,[t,p,l]=EY[o.eye]||EY['갈색'],c={t,p,l},q=id(),m=flip?-1:1,dk=mix(p,'#190c12',.30),ed=mix(p,'#160a0e',.66),lt=mix(l,'#fff4ea',.42);let defs='';const bl={},B=v=>{if(!v)return '';if(!bl[v]){bl[v]=id();defs+=`<filter id="${bl[v]}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="${v}"/></filter>`;}return ` filter="url(#${bl[v]})"`;},LG=(st,y1,y2)=>{const g=id();defs+=lin(g,st,0,n1(y1),0,n1(y2));return `url(#${g})`;};
 const Q={a,b,x:u=>x+u*a*m,y:v=>y+v*b,E:(u,v,ru,rv,f,k=1,s=0,rt=0)=>el(x+u*a*m,y+v*b,ru*a,rv*b,f,rt*m,`opacity="${k}"`+B(s)),G:(pt,f,k=1)=>`<path d="${cpath(loop(pt.map(z=>[x+z[0]*a*m,y+z[1]*b])))}" fill="${f}" stroke="${f}" stroke-width="5" stroke-linejoin="round" opacity="${k}"/>`,P:(pt,f,k=1,s=0)=>pa(cpath(loop(pt.map(z=>[x+z[0]*a*m,y+z[1]*b]))),f,`opacity="${k}"`+B(s))};
 if(o.spin){const bt=Math.min(y+b,S.bot-8);return swirl(x,(lidY+bt)/2+4,Math.min(a*1.10,(bt-lidY)*.50),mix(p,'#2a1416',.35));}
 let s=el(x,y,a+3,b+3,LG([[0,dk],[.30,mix(dk,p,.55)],[.62,t],[1,mix(t,l,.25)]],y-b,y+b));
 /* 아래 빛 */
 const wv=sample(I.w.map(z=>[x+z[0]*(a+20)*m,y+z[1]*b]),12),top=wv.map((z,i)=>(i?'L':'M')+P2(z)).join(''),wp=top+`L${n1(x+(a+30)*m)} ${n1(y+b+40)}L${n1(x-(a+30)*m)} ${n1(y+b+40)}Z`;
 s+=pa(wp,LG([[0,mix(t,l,.34)],[.5,mix(t,l,.66)],[1,mix(t,l,.95)]],y,y+b),`opacity="${I.wk??1}"`+B(I.wb));
 if(I.wb<4&&!o.dull)s+=`<path d="${top}" fill="none" stroke="${mix(t,lt,.62)}" stroke-width="3.2" opacity=".55"/>`;
 /* 웅덩이: [가운데 x, y, 반폭, 반높이, 또렷함 0 흐림 ~ 1 테 있음] */
 if(I.pool){const [u,v,ru,rv,k]=I.pool,f=LG([[0,mix(l,'#fff0e4',k?.10:0)],[1,mix(l,'#fff0e4',.34)]],y+(v-rv)*b,y+(v+rv)*b);s+=el(x+u*a*m,y+v*b,ru*a,rv*b,f,0,`opacity="${k?.96:.8}"`+(k?B(.8):B(9)));if(k)s+=`<ellipse cx="${n1(x+u*a*m)}" cy="${n1(y+v*b)}" rx="${n1(ru*a)}" ry="${n1(rv*b)}" fill="none" stroke="${lt}" stroke-width="3" opacity=".6"/>`;}
 /* 동공: 위 그늘에서 이어지는 U. 아래 끝에만 얇은 밝은 선 */
 let up='';if(I.u){const [w,yb]=I.u,W=w*a,y1=y+yb*b,y0=y-b*.62,d=`M${n1(x-W*.90)} ${n1(y0)}C${n1(x-W*1.08)} ${n1(y-b*.02)} ${n1(x-W*.98)} ${n1(y1)} ${x} ${n1(y1)}C${n1(x+W*.98)} ${n1(y1)} ${n1(x+W*1.08)} ${n1(y-b*.02)} ${n1(x+W*.90)} ${n1(y0)}Z`;up=`<path d="${d}" fill="none" stroke="${LG([[0,lt,0],[.62,lt,0],[1,mix(t,lt,.7),.7]],y0,y1)}" stroke-width="9"/>`+pa(d,LG([[0,dk,0],[.42,mix(dk,p,.3),.92],[1,mix(dk,p,.45),1]],y0,y1));}
 s+=up+(I.x&&!o.sym?I.x(Q,c):'');
 if(o.wet&&o.ir!=='글썽'&&!o.sym)s+=TEAR(Q,c);
 /* 안쪽 테: 아래 반만 얇게 비친다 */
 s+=`<ellipse cx="${x}" cy="${y}" rx="${n1(a-14)}" ry="${n1(b-15)}" fill="none" stroke="${LG([[0,lt,0],[.55,lt,0],[.85,lt,.5],[1,lt,.6]],y-b,y+b)}" stroke-width="3"/>`;
 /* 눈꺼풀 그늘: 눈꺼풀 선을 그대로 따라 내려온다 */
 {const h=Math.min(b*.24,(y+b-lidY)*.20),A=[...Array(25)].map((_,i)=>{const u=x-a-6+(2*a+12)*i/24;return [u,(lidAt?lidAt(u):lidY)+h];});s+=pa(path(A,false)+`L${n1(x+a+20)} ${n1(y-b*2.4)}L${n1(x-a-20)} ${n1(y-b*2.4)}Z`,mix(dk,'#1a0d12',.30),'opacity=".46"'+B(5));}
 if(o.sym){const bt=Math.min(y+b,S.bot-6),vh=bt-lidY,k=Math.min(1,vh/(2*b)*1.22),cy=vh<2*b*.9?(lidY+bt)/2+3:y;s+=`<g transform="translate(${x} ${n1(cy)}) scale(${n1(Math.max(k,.42)*100)/100}) translate(${-x} ${-y})">${I.x(Q,o.sym==='별'?{...c,l:mix(c.l,'#ffe27a',.6)}:c)}</g>`;}
 defs+=`<clipPath id="${q}"><ellipse cx="${x}" cy="${y}" rx="${n1(a)}" ry="${n1(b)}"/></clipPath>`;
 s=`<g clip-path="url(#${q})">${s}</g>`+pa(`M${n1(x-a)} ${y}A${n1(a)} ${n1(b)} 0 1 1 ${n1(x+a)} ${y}A${n1(a)} ${n1(b)} 0 1 1 ${n1(x-a)} ${y}ZM${n1(x-a+7.5)} ${n1(y-2)}A${n1(a-7.5)} ${n1(b-7)} 0 1 1 ${n1(x+a-7.5)} ${n1(y-2)}A${n1(a-7.5)} ${n1(b-9)} 0 1 1 ${n1(x-a+7.5)} ${n1(y-2)}Z`,LG([[0,ed,.8],[.5,ed,.95],[1,mix(ed,'#12070b',.25),1]],y-b,y+b),'fill-rule="evenodd"');
 /* 빛: 흰 점은 번지지 않는다. 큰 빛은 눈꺼풀 바로 아래 */
 const vis=(y+b-lidY)/(2*b),nar=vis<.76,src=o.dull?[]:o.wet&&o.ir!=='글썽'?[[(I.hi[0]||[-.38])[0],-.40,.33,.29,-20],...(nar?[]:[[.22,-.22,.09,.075,30]]),[.58,.44,.13,.115,16]]:I.hi||[],HI=vis<.5?src.slice(0,1):(o.lid>6||Math.abs(o.gx||0)>30)?src.filter((h,i)=>!i||h[1]>.3):src;let y0=-1e9;
 HI.forEach(([u,v,ru,rv,rt=0,f='#ffffff',k=1,sh],n)=>{const dd=sh?dia:dab0;let hy=y+v*b,rb=rv*b,ra=ru*a;if(!n){if(o.sh==='당찬'){rb*=.82;ra*=.86;}if(nar){const z=Math.max(.40,Math.min(.64,vis*.80));rb*=z;ra*=1.02;rt*=.45;}const L=lidAt?Math.max(...[-1,1].flatMap(z=>[-.6,0,.6].map(e=>lidAt(x+u*a*z+e*ra)))):lidY;hy=Math.min(y+b*.42,Math.max(nar?L+rb*.86:hy,L+rb*.86));y0=hy;}
  else if(v<.3){hy=Math.max(hy,y0+Math.abs(src[0][3])*b*(nar?.3:.55));u=Math.max(u,src[0][0]+Math.abs(src[0][2])+Math.abs(ru)*1.35);}
  else if(nar)hy=Math.min(hy,Math.min(y+b,S.bot)-rb*1.9);
  s+=dd(x+u*a*m,hy,ra,rb,f,rt*m,`opacity="${k}"`);});
 return `<defs>${defs}</defs>`+s;};
/* 글썽임: 아래 빛 속의 조각들 */
const TEAR=(q,c)=>q.E(0,.80,.70,.30,mix(c.l,'#fff0ea',.28),.95,1)+q.E(-.05,.90,.44,.13,mix(c.l,'#fff6f0',.62),.8,1.5)+[[-.62,.46,.15,.16,-20],[-.47,.68,.09,.09,10],[-.72,.24,.07,.07,0],[.44,.62,.08,.08,0],[.36,.36,.06,.06,0],[.70,.20,.07,.075,10]].map(z=>dab0(q.x(z[0]),q.y(z[1]),z[2]*q.a,z[3]*q.b,mix(c.l,'#fff8f2',.72),z[4],'opacity=".95"')).join('');
IR['기본']={w:[[-1,.16],[-.72,.10],[-.42,.02],[0,.20],[.40,.0],[.70,.07],[1,.14]],wb:2.2,u:[.43,.46],pool:[0,.92,.72,.34,0],hi:[[-.43,-.44,.27,.245,-18]]};
IR['또렷']={w:[[-1,.17],[-.74,.06],[-.44,-.06],[0,.1],[.44,-.06],[.74,.06],[1,.17]],wb:1,u:[.47,.43],pool:[-.02,.76,.55,.30,1],hi:[[-.40,-.45,.30,.265,-24],[-.07,-.17,.09,.085],[.58,.56,.145,.135]]};
IR['글썽']={w:[[-1,.34],[-.74,.20],[-.46,.16],[-.2,.42],[.2,.42],[.46,.16],[.74,.20],[1,.34]],wb:1.5,u:[.44,.44],hi:[[-.34,-.42,.36,.32,-22],[.30,-.36,.11,.10,30],[.60,.44,.17,.155,16]],x:TEAR};
for(const k of['꽃','별','하트','고양이','은하','빛없는']){IR[k].w=IR['기본'].w;IR[k].wb=2.2;IR[k].pool=IR['기본'].pool;delete IR[k].wk;}IR['빛없는'].u=[.43,.46];
Object.assign(LA['풍성'],{s:[[.0,64,32,.12],[.11,56,25,.35],[.22,48,21,.55],[.34,40,18,.70]]});Object.assign(LA['인형'],{s:[[.0,68,32,.08],[.115,58,25,.35],[.235,50,21,.55],[.36,42,18,.70]]});Object.assign(LA['도도'],{s:[[.02,104,50,.55],[.13,56,26,.60],[.27,44,20,.75]],low:3});Object.assign(LA['고양이 꼬리'],{s:[[.02,112,54,.6],[.13,52,34,.8]]});Object.assign(LA['꼬리'],{s:[[.0,54,46,.1]]});
/*@INK*/
/* 속눈썹 붓: 뜬 눈·감은 눈·찡그린 눈이 모두 이 칠. 진한 밤색 면에 바깥선만 얇은 먹. 번지지 않는다 */
const ink=(la,lo,edge,lc,top,cn)=>{const H=id();return lin(H,[[0,mix(lc,'#241719',.32)],[.40,lc],[1,mix(lc,'#54382f',.34)]],0,top,0,top+300)+`<path d="${lo}" fill="none" stroke="${mix(lc,'#170c10',.62)}" stroke-width="5" stroke-linejoin="${cn?'miter':'round'}" stroke-linecap="round"/><path d="${la}" fill="url(#${H})"/>`;};
/*@EYE*/
const eye=(f,flip)=>{const S=SH[f.sh]||SH['동글'],L=LA[f.la]||LA['깔끔'],lc=f.lash||'#312927',P=pose(S,f,L),[x,y,a,b]=S.e,T=(f.t&&f.t.ir)||{},is=(f.is||1)*(T.s||1),gx=(flip?-1:1)*(f.gx||0)+(T.x||0),gy=(f.gy||0)+(T.y||0),A=id(),J=id(),[la,lo]=lashPath(S,L,P),lidY=Math.min(...P.i.map(p=>p[1])),ed=mix((EY[f.eye]||EY['갈색'])[1],'#160a0e',.66);
 /* 흰자는 속눈썹 가운데까지 밑에 깔아 틈이 없다 */
 const mid=P.i.map((q,j)=>[(q[0]*2+P.o[j][0])/3,(q[1]*2+P.o[j][1])/3]),op=path([...mid,...P.l.slice().reverse()]);let s='';
 const F2=id(),W=id(),V=id(),n=P.i.length-1;
 s+=lin(W,[[0,'#f3e6dc'],[.22,'#fffaf3'],[.72,'#fffdf8'],[1,'#fdefdc']],n1(x-a-90),0,n1(x+a+40),0)+`<filter id="${F2}" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="1.6"/></filter><clipPath id="${A}"><path d="${op}"/></clipPath><g clip-path="url(#${A})">`+pa(op,`url(#${W})`);
 /* 흰자 그늘: 눈꼬리 쪽이 두껍고 눈머리로 갈수록 얇아지는 한 겹. 아래 경계는 또렷 */
 {const h=Math.max(30,Math.min(66,(S.bot-S.lid)*.19)),B=P.i.map((q,j)=>{const u=Math.max(0,Math.min(1,(q[0]-(x-a-80))/(2*a+120)));return [q[0]+h*.30*(1-u),q[1]+h*(1.12-.80*u)];});s+=lin(V,[[0,'#a59a97',.95],[1,'#cdc1b8',.85]],0,n1(lidY),0,n1(lidY+190))+pa(path([...mid,...B.reverse()]),`url(#${V})`,`filter="url(#${F2})"`);}
 s+=`<g transform="translate(${n1(gx)} ${n1(gy)}) translate(${x} ${y})${T.r?` rotate(${T.r})`:''} scale(${is}) translate(${-x} ${-y})">${iris(S,f,flip,y+(lidY-gy-y)/is,lc,u=>{let m=lidY,X=x+gx+(u-x)*is;for(let j=1;j<P.i.length;j++){const p=P.i[j-1],q=P.i[j];if(p[0]<=X&&q[0]>=X)m=p[1]+(q[1]-p[1])*(X-p[0])/((q[0]-p[0])||1);}return y+(m-gy-y)/is;})}</g></g>`;
 /* 눈동자 밑이 아랫눈꺼풀에 잘리는 눈: 잘린 자리를 눈동자 테와 같은 먹선으로 받치고 양 끝을 뺀다 */
 if(!f.spin){const Y=y+gy+b*is,q=P.l.filter(z=>{const u=(z[0]-x-gx)/(a*is);return Math.abs(u)<1&&z[1]>y+gy+b*is*.45&&z[1]<y+gy+b*is*Math.sqrt(1-u*u)-6;});if(q.length>3){const d=q.length-1,E=[q[0],q[d]],v=[[E[0][0]-9,E[0][1]-1],...q.filter((_,i)=>i%3===0||i===d),[E[1][0]+9,E[1][1]-1]];s+=pa(taper(v,t=>2+6.5*Math.sin(Math.PI*Math.min(1,Math.max(0,t)))**.45),ed);}}
 /* 아랫눈꺼풀: 눈꼬리에서 눈동자 앞까지만 옅게. ll 1·2는 조금 더 진한 선 */
 {const q=P.l.filter((z,i)=>z[0]<x+gx-a*is*.36);if(q.length>5){const v=q.filter((_,i)=>i%3===0||i===q.length-1),k=S.ll?1:0;s+=pa(taper(v,t=>(k?6.5:4.6)*(1-t)**.7+1.4),mix(lc,'#7a3c34',k?.25:.5),`opacity="${k?.9:.7}"`);}}
 if(has(f,'다크서클')){const F1=id(),q=P.l.filter((z,j)=>j>4&&j<54&&z[1]>S.bot-58),n=q.length-1,o=(h,p)=>path([...q.map(z=>[z[0],z[1]+2]),...q.map((z,j)=>[z[0]+4,z[1]+4+h*Math.sin(Math.PI*Math.min(1,j/n*.98+.01))**p]).reverse()]);s+=`<filter id="${F1}" x="-30%" y="-60%" width="160%" height="260%"><feGaussianBlur stdDeviation="11"/></filter><g filter="url(#${F1})">`+pa(o(66,.55),'#8d6068','opacity=".36"')+`</g><g filter="url(#${F2})">`+pa(o(22,.6),'#6e4a50','opacity=".18"')+'</g>';}
 if(L.low)for(let k=0;k<L.low;k++){const q=P.l[3+k*4],e=[34,32,25][k];s+=pa(taper([[q[0]+2,q[1]+3],[q[0]-8,q[1]+7+e*.36],[q[0]-24+k*3,q[1]+7+e]],t=>11*(1-t)**.8+1.6,12),mix(lc,'#170c10',.4));}
 if(!f.nocr&&!has(f,'아이섀도')){const v=Math.min(...P.i.slice(20,50).map(q=>q[1]))-S.lid;s+=fold2(S,lc,v<0?v*1.05:v*.62,1,flip,P.o);}
 s+=ink(la,lo,'',lc,S.top,S.cn);
 return s;};
/*@END*/
