/* 강아지·고양이 새 판(시안, 2026-12-28): 모양 pets2.json(bake.py) + 털색 셰이더 + 발부터 맞추는 동작.
   · 털색: 점마다 적힌 '무늬까지 거리'를 화면 점마다 끊어 칠한다. 눈·코·입은 그 위에 따로 그려 어떤 털색에도 물들지 않는다
   · 걷기: 디딘 발은 땅의 그 자리에 못 박고, 몸이 간 거리만큼만 걸음이 나아간다 → 빠르기가 어떻게 바뀌어도 미끄러지지 않는다
   · 자세: 앉기·엎드리기 높이는 겉점(hull)이 땅에 닿을 때까지 풀어 정한다 → 묻히지 않는다
   PETKIT(THREE).make(자료, 품종, 색) → {g, act(이름), tick(dt,{x,y,z,hd,gy})}. g의 자리·방향은 부르는 쪽이 정한다 */
export const PETN2={mix:'시골 강아지',shiba:'시바견',corgi:'웰시코기',poodle:'푸들',bichon:'비숑',dachs:'닥스훈트',husky:'허스키',golden:'리트리버',bull:'불독',kshort:'코리안 숏헤어',siam:'샴',persian:'페르시안',munch:'먼치킨',fold:'스코티시 폴드'};
const X=-9;/* 안 쓰는 무늬 */
/* n 이름 · b 바탕 · w 흰 자리 · d 짙은 자리 · s,s2 얼룩 · th [흰1,흰2,짙은,얼룩,얼룩2] 경계 옮김(X = 없음) · t 줄무늬 색, ta 진하기 · i 귓속 · e 눈동자 · no 코 · m 입 · lid 눈가 */
const DE='#3b2417',V=(n,b,w,d,o={})=>({n,b,w,d,s:'#d98a3f',s2:'#3f3835',th:[0,X,X,X,X],t:'#7a5a3c',ta:0,i:'#efb7a4',e:DE,no:'#33241f',m:'#4a3029',lid:null,...o});
export const PETC2={
 mix:[V('누렁이','#ecbd6c','#fff3da','#8f552c',{th:[0,X,0,X,X]}),V('백구','#f7eedd','#fffaf0','#e3c79c',{th:[0,X,0,X,X]}),V('초코','#83543a','#e9c9a2','#5d3826',{th:[0,X,0,X,X]}),V('검둥이','#4b4442','#e6d3bb','#3a3433',{th:[0,X,0,X,X],lid:'#7b706b'}),V('바둑이','#fff6e8','#fffaf2','#4d413c',{s:'#4d413c',th:[X,X,-.05,0,X]})],
 shiba:[V('적시바','#df9147','#fff4e2','#c87a35'),V('흑시바','#47403f','#f7e6cc','#3a3434',{lid:'#7d706a'}),V('백시바','#f6ead6','#fffbf3','#ead3ae'),V('참깨','#a8784f','#fbeedb','#5c4638',{t:'#5c4638',ta:.0})],
 corgi:[V('레드','#e39a52','#fff7ea','#c57a38'),V('세이블','#b4723f','#fff5e6','#7b4a2b'),V('트라이','#4a4341','#fff6ea','#d99555',{lid:'#7d706a'})],
 poodle:[V('레드','#cd8a5c','#e6b894','#b97546',{th:[0,X,0,X,X],i:'#d99a86'}),V('크림','#f4e2c4','#f9edd8','#ecd2ab',{th:[X,X,0,X,X]}),V('초코','#7f5542','#b08a72','#6b4433',{th:[0,X,0,X,X],m:'#3b241c'}),V('실버','#a9a7a8','#c4c2c2','#97959a',{th:[X,X,0,X,X]}),V('블랙','#4a4546','#4a4546','#413c3e',{th:[X,X,0,X,X],lid:'#857b79',m:'#1f1a1a',no:'#1d1718'})],
 bichon:[V('화이트','#fffaf1','#fffdf8','#f8e9d0',{th:[X,X,0,X,X]}),V('살구','#f9e3c6','#fff6e8','#f2d2a8',{th:[0,X,0,X,X]})],
 dachs:[V('블랙탄','#4a413e','#d8955a','#6e4c3a',{lid:'#8a6248',th:[0,X,0,X,X]}),V('레드','#b8673a','#dfa06a','#98512c',{th:[0,X,0,X,X]}),V('크림','#eccf9f','#f9e9cb','#c99d66',{th:[0,X,0,X,X]}),V('초코탄','#6d4534','#d59a68','#57352a')],
 husky:[V('그레이','#8b909a','#fffaf2','#666b76',{th:[0,X,0,X,X],e:'#3d7fb0',i:'#e6bdb0'}),V('블랙','#4d4a50','#fffaf2','#3c393f',{th:[0,X,0,X,X],e:'#3d7fb0',i:'#d9b0a4'}),V('레드','#bf7a4c','#fff6e8','#98582f',{th:[0,X,0,X,X],e:'#6a3d1f'})],
 golden:[V('골든','#e0a656','#f7dfb2','#c08038',{th:[0,X,0,X,X]}),V('크림','#f6e4c2','#fff6e4','#ebcf9f',{th:[0,X,0,X,X]}),V('레드골든','#c98445','#efc68c','#ab6831',{th:[0,X,0,X,X]}),V('블랙 래브라도','#4b4546','#5a5253','#3d3839',{th:[X,X,0,X,X],e:'#6a4020',lid:'#857b79',m:'#1f1a1a',no:'#1d1718'})],
 bull:[V('화이트 브라운','#fff6e9','#fffaf2','#c98a52',{s:'#cf9058',th:[0,X,-.03,0,X],m:'#5a3a30'}),V('폰','#dba86e','#fff6e8','#b98046',{th:[0,X,0,X,X],m:'#5a3a30'}),V('브린들','#7d6252','#fff6ea','#5d463a',{th:[0,X,0,X,X],m:'#4a3029'})],
 kshort:[V('치즈','#f0b062','#fff4e0','#d98a3f',{t:'#cc7529',ta:1,i:'#f0957c',e:DE,no:'#e08a86',m:'#7a4a38'}),V('고등어','#a9a39a','#fbf7ef','#6c665f',{t:'#5f5953',ta:.85,e:DE,no:'#d98d88',m:'#55423b'}),V('삼색이','#fff6e9','#fffaf2','#3f3835',{s:'#e79c4e',s2:'#4b4340',th:[0,X,X,0,0],e:DE,no:'#e59a94',m:'#7a5044'}),V('턱시도','#454044','#fffaf2','#393438',{th:[X,0,X,X,X],e:'#6e4526',no:'#e39a94',m:'#6a4c46',lid:'#7a7378'}),V('까망이','#4b464a','#4b464a','#403b3f',{th:[X,X,X,X,X],e:'#744a28',no:'#2c2527',m:'#231d1f',i:'#eea48c',lid:'#7c757a'}),V('하양이','#fffaf2','#ffffff','#f3e8da',{th:[0,X,X,X,X],e:DE,no:'#eba19b',m:'#a0705f'})],
 siam:[V('실포인트','#f3e5cd','#fbf2e2','#5d4537',{th:[X,X,0,X,X],e:'#1f5688',no:'#2a1b17',m:'#c99f82',i:'#eea48c',lid:'#c8ad92'}),V('블루포인트','#eceaea','#f7f6f5','#7f8794',{th:[X,X,0,X,X],e:'#1f5688',no:'#565c68',m:'#444a55',i:'#eea48c',lid:'#c5c9d0'}),V('라일락','#f7ece6','#fdf6f2','#c3a59c',{th:[X,X,0,X,X],e:'#1f5688',no:'#b98a84',m:'#8b655f',i:'#eea48c'})],
 persian:[V('크림 포인트','#fff6ea','#ffffff','#d9a873',{s:'#efc18c',th:[X,X,0,0,X],e:DE,no:'#eba19b',m:'#a0705f'}),V('실버','#d3d4d6','#faf9f7','#a9adb6',{s:'#c3c5ca',th:[X,X,0,0,X],e:DE,no:'#d58f8b',m:'#6b5a58'}),V('레드','#f3cf9f','#fff5e4','#d99a5c',{s:'#e9b983',th:[X,X,0,0,X],e:DE,no:'#e59a90',m:'#94644f'})],
 munch:[V('브라운 태비','#b58d66','#fbf0de','#6b4c35',{t:'#5f4330',ta:1,e:DE,no:'#d58c80',m:'#5e4335'}),V('치즈','#f3b76c','#fff5e2','#d98a3f',{th:[X,0,X,X,X],t:'#dc8f45',ta:.8,e:DE,no:'#e5938c',m:'#84513d'}),V('까치','#fff8ee','#fffaf2','#4b4548',{s:'#4b4548',s2:'#4b4548',th:[0,X,X,.01,X],e:DE,no:'#e59a94',m:'#7a5a54'})],
 fold:[V('블루','#a2a9b8','#e6e6e6','#8a909b',{t:'#6a7282',ta:1,th:[0,X,0,X,X],e:DE,no:'#6b7180',m:'#4d5360',i:'#eea48c'}),V('실버 태비','#cfcfce','#faf8f4','#77777a',{t:'#7d7c7e',ta:.8,e:DE,no:'#d98d88',m:'#5d5353'}),V('크림','#f6dfbf','#fff6e8','#ecc798',{th:[0,X,0,X,X],e:DE,no:'#e59a90',m:'#94644f'})]};
/* 다닐 때 빠르기(칸/초): 다리가 짧으면 천천히 */
export const PETV2={mix:.15,shiba:.15,corgi:.12,poodle:.15,bichon:.13,dachs:.10,husky:.15,golden:.14,bull:.10,kshort:.12,siam:.13,persian:.10,munch:.095,fold:.11};
export function PETKIT(THREE,FILL=1){/* FILL: 그늘진 쪽을 얼마나 밝힐지 — 본편은 해를 등지면 흰 털이 회색이 되어 주민처럼 밝혀 준다 */
 const BN=['pel','che','head','earL','earR','t1','t2','t3'];for(const a of['FL','FR','HL','HR'])for(const b of'ulp')BN.push(a+b);
 const b64=s=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u.buffer;};
 const GC=new Map(),geo=(D,n)=>{let g=GC.get(n);if(g)return g;const d=D[n],p=new Uint16Array(b64(d.p)),P=new Float32Array(p.length);for(let i=0;i<p.length;i++)P[i]=p[i]/16383-1;g=new THREE.BufferGeometry();
  g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('normal',new THREE.BufferAttribute(new Int8Array(b64(d.q)),3,true));g.setAttribute('aF',new THREE.BufferAttribute(new Int8Array(b64(d.f)),4,true));g.setAttribute('aG',new THREE.BufferAttribute(new Int8Array(b64(d.g)),4,true));
  g.setAttribute('skinIndex',new THREE.BufferAttribute(new Uint8Array(b64(d.i)),4));g.setAttribute('skinWeight',new THREE.BufferAttribute(new Uint8Array(b64(d.w)),4,true));g.setIndex(new THREE.BufferAttribute(new Uint16Array(b64(d.t)),1));g.boundingSphere=new THREE.Sphere(new THREE.Vector3(0,.5,0),1.1);GC.set(n,g);return g;};
 const VS='attribute vec4 aF,aG;varying vec3 vR;varying vec4 vF,vG;varying float vUp;\n',FS=`varying vec3 vR;varying vec4 vF,vG;varying float vUp;uniform float uBd;uniform vec2 uTf;uniform vec3 uTc;uniform vec3 cB,cW,cD,cS,cS2,cT,cI,cE,cN,cM,cL,uHC,uHR,uNo;uniform vec4 uTh,uEy;uniform vec4 uFc;uniform vec3 uPt;
float pE(float d,float s){float w=max(min(fwidth(d)*.8,.02),s);return smoothstep(-w,w,d);}
vec2 pR(vec2 p,float a){float c=cos(a),s=sin(a);return vec2(c*p.x-s*p.y,s*p.x+c*p.y);}
float pS(vec2 p,vec2 a,vec2 b){vec2 q=p-a,e=b-a;return length(q-e*clamp(dot(q,e)/dot(e,e),0.,1.));}
float tuf(vec2 p){float d=-1.;for(int i=-1;i<2;i++){float f=float(i);vec2 a=p-vec2(f*.021,abs(f)*.010);a.x-=f*a.y*-.18;float v=clamp((a.y+.024)/.048,0.,1.);d=max(d,.0058*sin(3.1416*min(v*.62+.08,1.))-abs(a.x)-max(abs(a.y)-.024,0.));}return d;}
vec3 petCol(out float gl){gl=0.;float st=0.;vec4 F=vF*.25,G=vG;if(G.x>.9)return mix(cN*mix(.75,1.15,smoothstep(-.8,.8,vUp)),vec3(1.,.94,.90),.34*smoothstep(.80,.98,vUp));vec3 q=vR-uHC,c=cB;{/* 붓결: 무늬 경계를 털처럼 살짝 흔든다 */float w=sin(vR.x*83.+sin(vR.y*57.)*1.7)*sin(vR.y*71.+vR.z*64.)+.6*sin(vR.y*149.+vR.x*120.)*sin(vR.z*131.);F+=w*.0006;}float hd=step(.0,1.-length(q/uHR)/(q.z>.12&&q.y>-uHR.y*.92?2.3:1.45)),ca=uPt.x;
 vec2 A=vec2(atan(q.x,q.z),atan(q.y/uHR.y,length(q.xz/uHR.xz)))*uHR.x;float fr=smoothstep(-.02,.06,q.z),ax=abs(A.x);
 /* 줄무늬: 이마 세 줄·볼 줄·등허리 띠·꼬리 고리 */if(uPt.y>0.){float s=-1.;
  if(G.z<-.05&&G.z>-.25)s=-1.;else if(q.y>-uHR.y*.9&&G.z<0.&&hd>.5){float t=clamp((A.y-.13)/.20,0.,1.);s=max(s,.0185*sin(3.1416*t)-.003-abs(A.x)-step(t,.0)-step(1.,t));vec2 b=vec2(ax-.062-t*.018,0.);s=max(s,.0170*sin(3.1416*clamp((A.y-.115)/.17,0.,1.))-.003-abs(b.x)-step(A.y,.115)-step(.285,A.y));
   s=max(s,.0085-pS(vec2(ax,A.y),vec2(.262,-.050),vec2(.345,-.035)));s=max(s,.0085-pS(vec2(ax,A.y),vec2(.258,-.100),vec2(.335,-.110)));s=min(s,(q.z+.02)*.3);
   {float k=smoothstep(.0,.06,-q.z)*smoothstep(.0,.16,q.y);s=max(s,k*.0375-.025-min(abs(q.x)+(1.-smoothstep(.20,.25,q.y))*.05,abs(abs(q.x)-.070)));}}
  else if(G.z>.30)s=.019-abs(fract(G.z*3.175/.62)-.5)*.098;
  else{float y=clamp((vR.y-uPt.z)/.16,0.,1.);s=(.047*y*smoothstep(1.35,1.60,length(q/uHR))-.025)-abs(fract((vR.z+abs(vR.x)*.35)/.105)-.5)*.105;}
  st=pE(s+.002,.0085)*uPt.y;c=mix(c,cT,st);}
 float sf=.017;c=mix(c,cS,pE(F.w+uTh.w,uBd<-.5?.06:sf));c=mix(c,cS2,pE(G.y*.25+uFc.w,sf));c=mix(c,cD,pE(F.z+uTh.z,uBd<-.5?.055:.028));c=mix(c,cW,max(pE(F.x+uTh.x,sf),pE(F.y+uTh.y,sf)));
 c=mix(c,cI,pE(G.x*.25,.006)*.9);
 /* 위는 볕에 바랜 듯 밝게, 아래는 조금 짙게 */{float l=dot(c,vec3(.3,.6,.1)),t=smoothstep(.05,1.,vUp)*mix(.75,smoothstep(-.1,1.,q.y/uHR.y),smoothstep(1.55,1.10,length(q/uHR)));c=mix(c,mix(c*1.35+.02,vec3(1.,.95,.86),.55),(t*.42*smoothstep(.0,.30,l)+t*.12)*(1.-st*.75));c*=mix(vec3(1.),vec3(1.,.87,.90),smoothstep(.1,-.9,vUp)*.55);}
 float ao=clamp(G.w,0.,1.);c*=mix(vec3(.70,.64,.60),vec3(1.),smoothstep(.15,.95,ao));
 vec3 c0=c;float fm=hd*step(0.,q.z);float lum=dot(c,vec3(.3,.6,.1));
 /* 볼터치 */{vec2 b=(vec2(ax,A.y)-vec2(uEy.x+.050,uEy.y-uEy.w-.034))/vec2(.074,.050);c=mix(c,c*vec3(1.02,.60,.48)+vec3(.075,.012,.0),exp(-dot(b,b)*1.5)*mix(.0,.62,smoothstep(.10,.45,lum)));}
 /* 눈 */{vec2 e=vec2(ax-uEy.x,A.y-uEy.y);float sx=sign(A.x);vec2 wh=uEy.zw;float bl=uFc.x,hp=uFc.y;
  if(hp>.5||bl>.93){/* 감은 눈: 웃으면 ∩, 자면 ∪ */float k=hp>.5?1.:-1.;vec2 a=vec2(e.x,e.y*k+wh.x*.35);float d=.0082-abs(length(a)-wh.x*.92);d=min(d,a.y-wh.x*.18);c=mix(c,mix(cM*.75,cL,step(lum,.09)*.9),pE(d,.002));}
  else{vec2 w2=vec2(wh.x*(1.+bl*.08),wh.y*(1.-bl));float r=length(e/w2),d=(1.-r)*min(w2.x,w2.y);vec3 k=vec3(.020,.013,.012);/* 까만 눈 하나에 반짝임만(2026-12-29: 심플할수록 귀엽다) */
   c=mix(c,cL,pE(d+.0060,.003)*uFc.z*.42);c=mix(c,k,pE(d,.0022));
   vec2 g1=vec2(A.x*sx*sx-sx*uEy.x,e.y)-vec2(-.30*wh.x*1.,.36*wh.y),g2=vec2(A.x-sx*uEy.x,e.y)-vec2(.34*wh.x,-.40*wh.y);float o=1.-smoothstep(.35,.8,bl);float h1=pE(wh.x*.30-length(g1*vec2(1.,.9)),.0025)*o,h2=pE(wh.x*.145-length(g2),.0025)*o;c=mix(c,vec3(1.),max(h1,h2*.9)*step(r,1.02));gl=max(h1,h2*.8);}}
 /* 입 */{vec2 p=vec2(q.x,vR.y-uNo.y);float my=uNo.z,a=ca>.5?.026:(uBd>.5&&uBd<1.5)?.046:.034,lw=ca>.5?.0050:.0058;vec2 b=vec2(abs(p.x)-a,p.y+my);float d=lw-abs(length(b)-a);d=min(d,-b.y+.002);d=max(d,lw-pS(p,vec2(0.,-.005),vec2(0.,-my)));
  float tg=uFc.w>5.?0.:uPt.z*0.;if(uNo.x>.01){float O=uNo.x;vec2 m=vec2(p.x,p.y+my+a*.62);float od=min((1.-length(vec2(m.x/(a*1.02),(m.y+.0)/(a*1.55*O+.001))))*a*.9,-m.y);c=mix(c,vec3(.23,.05,.05),pE(od,.0025));vec2 t=vec2(m.x/(a*.66),(m.y+a*1.25*O)/(a*.95*O+.001));c=mix(c,vec3(.86,.30,.30),pE(min((1.-length(t))*a*.5,od),.003));}
  if(uBd>.5&&uBd<1.5){/* 불독: 코 위 굵은 주름 두 줄 + 아래에서 솟은 작은 송곳니 */vec2 w=vec2(p.x,(p.y+.050)*1.25);float w1=.0068-abs(length(w)-.112),w2=.0052-abs(length(w-vec2(0.,.012))-.150);float wr=max(min(w1,p.y-.012),min(w2,p.y-.070));c=mix(c,c*vec3(.56,.40,.34),pE(wr+.001,.005)*.9);
}
  c=mix(c,cM,pE(d,.0024));}
 gl*=fm;return mix(c0,c,fm);}
`;
 const mats=(c,cfg,n)=>{const u={},C=(k,v)=>u[k]={value:new THREE.Color(v)},d=cfg;C('cB',c.b);C('cW',c.w);C('cD',c.d);C('cS',c.s);C('cS2',c.s2);C('cT',c.t);C('cI',c.i);C('cE',c.e);C('cN',c.no);C('cM',c.m);C('cL',c.lid||c.b);
  u.uHC={value:new THREE.Vector3(...d.J._hc)};u.uHR={value:new THREE.Vector3(...d.head)};const R=d.head[0],e=d.eye;u.uEy={value:new THREE.Vector4(e.x*Math.PI/180*R,e.y*Math.PI/180*R,e.w,e.h)};u.uTh={value:new THREE.Vector4(c.th[0],c.th[1],c.th[2],c.th[3])};
  u.uBd={value:n==='golden'?2:n==='bull'?1:n==='persian'?-2:n==='siam'?-1:0};u.uTf={value:new THREE.Vector2(d.J.HLu[2],d.J.FLu[2])};u.uTc={value:n==='poodle'?new THREE.Vector3(.93,.88,.84):new THREE.Vector3(.90,.85,.80)};u.uFc={value:new THREE.Vector4(0,0,c.lid?1:0,c.th[4])};u.uPt={value:new THREE.Vector3(d.kind==='cat'?1:0,c.ta,d.J.pel[1]-.03)};u.uNo={value:new THREE.Vector3(0,d.nose[1]-(d.kind==='cat'?.012:.020),d.kind==='cat'?.020:.030)};
  const m=new THREE.MeshStandardMaterial({roughness:.92,metalness:0,shadowSide:THREE.DoubleSide});m.envMapIntensity=.3;m.userData.u=u;m.onBeforeCompile=sh=>{Object.assign(sh.uniforms,u);sh.vertexShader=VS+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvR=position;vUp=normal.y;vF=aF;vG=vec4(aG.x,aG.y,aG.z,aG.w);');sh.fragmentShader=sh.fragmentShader.replace('#include <common>','#include <common>\n'+FS).replace('#include <map_fragment>','float petGl;diffuseColor.rgb=petCol(petGl);'+(FILL>1?'diffuseColor.rgb=max(mix(vec3(dot(diffuseColor.rgb,vec3(.3,.6,.1))),diffuseColor.rgb,1.08),0.);':'')).replace('#include <lights_fragment_end>','#include <lights_fragment_end>\n'+(FILL>1?'{float ld=dot(reflectedLight.directDiffuse,vec3(.333))/max(dot(diffuseColor.rgb,vec3(.333)),.02);reflectedLight.indirectDiffuse*=mix('+FILL.toFixed(2)+',1.05,smoothstep(.05,.75,ld))*vec3(1.03,1.,.96);}':'')).replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\ntotalEmissiveRadiance+=vec3(petGl*.35);{float fr=1.-clamp(dot(normalize(vViewPosition),normal),0.,1.);diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*1.25+.05,fr*fr*fr*.6);}');};m.customProgramCacheKey=()=>'pet2';return m;};
 /* ---- 자세 풀기 ---- */
 const v3=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),Q=()=>new THREE.Quaternion(),E_=new THREE.Euler(),qE=(q,x,y,z)=>q.setFromEuler(E_.set(x,y,z,'YXZ')),DN=v3(0,-1,0),t1=v3(),t2=v3(),t3=v3(),t4=v3(),q1=Q(),q2=Q();
 const LG=['FL','FR','HL','HR'],PI=Math.PI,cl=(a,b,x)=>Math.max(a,Math.min(b,x)),sm=(a,b,x)=>{const t=cl(0,1,(x-a)/(b-a));return t*t*(3-2*t);},lp=(a,b,t)=>a+(b-a)*t;
 const RIG=new Map(),rig=(D,n)=>{let r=RIG.get(n);if(r)return r;const d=D[n],J={};for(const k in d.J)J[k]=v3(...d.J[k]);const H={};for(const k in d.hull)H[k]=d.hull[k].map(p=>v3(...p));const cat=d.kind==='cat';
  r={d,J,H,cat,Lf:J.FLu.y-J.FLp.y,ay:J.FLp.y,fz:J.FLu.z,hz:J.HLu.z,lx:J.FLu.x,by:J.pel.y,toe:d.lr*1.30};
  const base=()=>({y:r.by,z:J.pel.z,rp:0,ry:0,rr:0,cp:0,cy:0,hp:0,hy:0,hr:0,ho:[0,0,0],f:LG.map(k=>[J[k+'u'].x,0,J[k+'u'].z,0]),tp:0,tc:0,ty:0,ear:0});r.base=base;
  /* 겉점이 땅에 닿는 골반 높이 */const low=(P,ids)=>{let lo=9;const pq=qE(q1,P.rp,P.ry,P.rr),cq=qE(q2,P.rp+P.cp,P.ry+P.cy,P.rr),cj=t1.copy(J.che).sub(J.pel).applyQuaternion(pq);for(const i of ids)for(const h of H[i]||[]){let y;if(i===0)y=t2.copy(h).sub(J.pel).applyQuaternion(pq).y;else y=t2.copy(h).sub(J.che).applyQuaternion(cq).y+cj.y;lo=Math.min(lo,y);}return -lo;};r.low=low;
  const at=(P,j,b)=>{const pq=qE(q1,P.rp,P.ry,P.rr),o=v3(0,P.y,P.z);if(!b)return o.add(t2.copy(j).sub(J.pel).applyQuaternion(pq));const cq=qE(q2,P.rp+P.cp,P.ry+P.cy,P.rr);return o.add(t1.copy(J.che).sub(J.pel).applyQuaternion(pq)).add(t2.copy(j).sub(J.che).applyQuaternion(cq));};r.at=at;
  const headLow=(P)=>{const hq=qE(Q(),P.hp,P.hy,P.hr);let lo=9;for(const h of H[2])lo=Math.min(lo,t2.copy(h).sub(J.head).applyQuaternion(hq).y);return at(P,J.head,1).y+P.ho[1]+lo;};
  const S={};const st=base();st.y-=r.Lf*.012;S.stand=st;
  /* 앉기: 엉덩이가 땅에 닿고 앞다리가 곧게 서는 기울기를 찾는다 */{let a=0,b=1.05,P;for(let k=0;k<22;k++){const m=(a+b)/2;P=base();P.rp=-m;P.cp=m*.30;P.y=low(P,[0])-.012;const h=at(P,J.FLu,1);if(h.y>J.FLu.y*.985)b=m;else a=m;}P.z+=r.fz-at(P,J.FLu,1).z-.01;const hh=at(P,J.HLu,0),fh=at(P,J.FLu,1);P.f=[[r.lx*.86,0,fh.z+.012,0],[-r.lx*.86,0,fh.z+.012,0],[r.lx+.060,0,hh.z+r.Lf*.52+.05,0],[-r.lx-.060,0,hh.z+r.Lf*.52+.05,0]];P.tp=P.rp*-.2;P.sit=1;S.sit=P;}
  /* 엎드리기 */{const P=base();P.rp=-.03;P.cp=-.05;P.y=low(P,[0,1])-.012;const fh=at(P,J.FLu,1),hh=at(P,J.HLu,0);const up=.024;P.f=cat?[[r.lx*.62,up,fh.z+r.Lf*.50,0],[-r.lx*.62,up,fh.z+r.Lf*.50,0],[r.lx+.045,up*.5,hh.z+r.Lf*.42,0],[-r.lx-.045,up*.5,hh.z+r.Lf*.42,0]]:[[r.lx*.95,up,fh.z+r.Lf*.93,0],[-r.lx*.95,up,fh.z+r.Lf*.93,0],[r.lx+.060,up*.5,hh.z+r.Lf*.50,0],[-r.lx-.060,up*.5,hh.z+r.Lf*.50,0]];P.lie=1;P.tp=-.85;S.lie=P;}
  /* 잠자기: 엎드린 채 고개를 땅에 */{const P=JSON.parse(JSON.stringify(S.lie));P.cp=.02;P.y=low(P,[0,1])-.012;P.hp=.10;P.hy=.42;P.hr=.16;P.ho=[.03,0,.045];P.ho[1]=-headLow(P)+.004;P.ear=d.tail==='thin'?.8:.25;P.slp=1;P.tp=-1.1;P.ty=.35;S.sleep=P;}
  /* 기지개: 앞은 낮추고 엉덩이는 높게 */{const P=base();let a=0,b=.9;for(let k=0;k<20;k++){const m=(a+b)/2;P.rp=m;P.cp=-m*.15;P.y=r.by-r.Lf*.03;P.y-=at(P,J.HLu,0).y-J.HLu.y+r.Lf*.05;const g=low(P,[1]);const y=P.y;if(y<g+.012)b=m;else a=m;}const hh=at(P,J.HLu,0);P.z+=r.hz-hh.z-.02;const fh=at(P,J.FLu,1);P.f[0]=[r.lx*1.05,.020,fh.z+r.Lf*.90,0];P.f[1]=[-r.lx*1.05,.020,fh.z+r.Lf*.90,0];P.hp=-.12;P.tp=.5;S.stretch=P;}
  /* 세수(고양이)·손(강아지): 앉아서 앞발 하나를 든다 */{const P=JSON.parse(JSON.stringify(S.sit));P.up=1;const h=at(P,J.FLu,1);P.f[0]=[cat?.150:.10,cat?h.y+.055:h.y-r.Lf*.30,h.z+(cat?.235:r.Lf*.92),cat?-1.3:-.35];P.hp=cat?.20:-.06;P.hr=cat?-.16:.12;P.hy=cat?.30:0;if(cat)P.ho=[-.02,-.01,-.055];P.rr=0;S.paw=P;}
  {const P=base();P.y-=r.Lf*.03;P.hp=-.16;P.tp=.35;P.joy=1;S.happy=P;}
  {const P=base();P.rp=-.42;P.cp=.05;P.air=1;P.hp=.02;const a=at(P,J.FLu,1),h=at(P,J.HLu,0);P.f=[[r.lx*.9,a.y-r.Lf*.93,a.z+.06,.5],[-r.lx*.9,a.y-r.Lf*.93,a.z+.06,.5],[r.lx*.9,h.y-r.Lf*.96,h.z+.03,.7],[-r.lx*.9,h.y-r.Lf*.96,h.z+.03,.7]];P.f.forEach(f=>f[1]-=0);P.tp=-1.0;S.held=P;}
  r.S=S;RIG.set(n,r);return r;};
 const NUM=['y','z','rp','ry','rr','cp','cy','hp','hy','hr','tp','tc','ty','ear'];
 /* 걸음걸이: [디딘 몫, 앞뒤 발 차례] — 걷기(뒤·앞 번갈아 네 박) / 총총(대각선 두 박) / 달리기 */
 const GT=[{b:.64,o:[.25,.75,0,.5],c:1.00},{b:.50,o:[.5,0,0,.5],c:1.02},{b:.36,o:[.52,.62,0,.10],c:1.10}];
 class Pet{
  constructor(D,n,ci=0){const r=this.r=rig(D,n),d=r.d;this.n=n;this.S=d.scale;this.g=new THREE.Group();this.g.scale.setScalar(this.S);const mat=this.mat=mats(PETC2[n][ci]||PETC2[n][0],d,n);const m=this.m=new THREE.SkinnedMesh(geo(D,n),mat);m.castShadow=true;m.receiveShadow=false;/* 기존 펫처럼 그림자를 받지 않는다(작은 몸에선 칼자국 같은 조각이 된다 — 음영은 구워 둔 것) */m.frustumCulled=false;
   this.B=BN.map(k=>{const b=new THREE.Bone();b.name=k;b.position.copy(r.J[k]);this.g.add(b);return b;});m.bind(new THREE.Skeleton(this.B,BN.map(k=>new THREE.Matrix4().makeTranslation(-r.J[k].x,-r.J[k].y,-r.J[k].z))),new THREE.Matrix4());this.g.add(m);
   this.P=JSON.parse(JSON.stringify(r.S.stand));this.cur='stand';this.ph=Math.random();this.t=Math.random()*20;this.v=0;this.F=null;this.bk=1+Math.random()*3;this.bt=-1;this.mvA=0;this.seed=Math.random()*9;this.wag=0;this.look=0;this.lookT=0;this.hdL=null;this.turn=0;}
  color(ci){const o=this.mat;this.mat=this.m.material=mats(PETC2[this.n][ci],this.r.d,this.n);o.dispose();}
  act(n){if(!this.r.S[n]||this.cur===n)return;this.cur=n;this.fresh=1;}
  /* o: {x,y,z,hd, gy(x,z)=>땅 높이} — 부르는 쪽이 옮겨 놓은 자리 */
  tick(dt,o){const r=this.r,J=r.J,S=this.S,g=this.g;dt=Math.min(dt,.05);this.t+=dt;const T=this.t,c=Math.cos(o.hd),s=Math.sin(o.hd),gy=o.gy||(()=>o.y);
   const W=(x,z)=>[o.x+S*(x*c+z*s),o.z+S*(-x*s+z*c)],Lx=(wx,wz)=>((wx-o.x)*c-(wz-o.z)*s)/S,Lz=(wx,wz)=>((wx-o.x)*s+(wz-o.z)*c)/S;
   let dx=0,dz=0;if(this.lx!==undefined){dx=o.x-this.lx;dz=o.z-this.lz;}const D=Math.hypot(dx,dz);if(D>S*1.2)this.F=null;this.lx=o.x;this.lz=o.z;const v=dt>0&&D<S*1.2?D/dt/S:0;this.v+=(v-this.v)*Math.min(1,dt*10);
   if(this.hdL!==null&&dt>0){let e=o.hd-this.hdL;e=Math.atan2(Math.sin(e),Math.cos(e));this.turn+=(cl(-4,4,e/dt)-this.turn)*Math.min(1,dt*8);}this.hdL=o.hd;
   const pose=r.S[this.cur],loco=!pose.sit&&!pose.lie&&!pose.air&&this.cur!=='stretch';if(!this.F){this.F=pose.f.map(f=>{const w=W(f[0],f[2]);return {x:w[0],z:w[1],y:0,l:f[1],p:f[3],sw:-1};});for(const k of NUM)this.P[k]=pose[k];this.P.ho=[...pose.ho];this.fresh=0;}
   const F=this.F,mv=loco&&this.v>.06,La=r.Lf;this.mvA+=((mv?1:0)-this.mvA)*Math.min(1,dt*9);
   /* 걸음 */
   const vr=this.v/La,u=vr<4.2?sm(1.7,3.0,vr):1+sm(6.5,9.5,vr),a=GT[Math.min(1,u|0)],b=GT[Math.min(2,(u|0)+1)],ut=u>=2?1:u-(u|0),be=lp(a.b,b.b,ut),stp=lp(a.c,b.c,ut)*La*(1-.04*sm(.22,.10,La)),lam=stp/be;
   if(mv&&D>0){this.ph=(this.ph+D/S/lam)%1;const ux=dx/D,uz=dz/D;
    for(let i=0;i<4;i++){const f=F[i],n=pose.f[i],off=a.o[i]+(((b.o[i]-a.o[i]+1.5)%1)-.5)*ut,ph=((this.ph+off)%1+1)%1,hw=W(n[0]*.86,n[2]+(i<2?.012:-.012));
     if(ph>=be){if(f.st!==2){f.st=2;f.a=f.x;f.b=f.z;f.ay=f.l;f.s0=ph;}const t=cl(0,1,(ph-f.s0)/Math.max(.08,1-f.s0)),e=lp(t*t*(3-2*t),1-Math.pow(1-t,2.2),.35)*sm(0,.12,t+.02),lead=S*(lam*(1-ph)+stp*.5),tx=hw[0]+ux*lead,tz=hw[1]+uz*lead;f.x=lp(f.a,tx,e);f.z=lp(f.b,tz,e);const up=Math.pow(Math.sin(PI*Math.pow(t,.72)),1.25);f.l=up*La*(i<2?.22:.18)*(1+.45*Math.min(1.5,u));/* 이른 때 높이 들고 끝은 낮게 뻗는다 */f.p=(f.p0||0)*(1-sm(0,.18,t))+(i<2?1.05:.80)*Math.pow(Math.sin(PI*Math.min(1,t*1.22)),1.1)*(t<.82?1:0)-.20*sm(.62,.90,t)*(1-sm(.92,1,t));}
     else{f.st=1;f.l=0;/* 디딘 끝에는 발뒤꿈치가 먼저 들린다 */{const h=sm(be*.66,be,ph);f.p=f.p0=h*(.42+.12*u);}/* 디딘 발은 그 자리 그대로 */
      /* 방향이 크게 바뀌어 다리가 안 닿으면 그때만 뗀다 */if(Math.hypot(f.x-hw[0],f.z-hw[1])>S*stp*.95){const q=S*stp*.95/Math.hypot(f.x-hw[0],f.z-hw[1]);f.x=hw[0]+(f.x-hw[0])*q;f.z=hw[1]+(f.z-hw[1])*q;this.slip=(this.slip||0)+1;}}}
    this.fresh=1;this.rt=0;}
   else{/* 섰을 때: 어긋난 발만 두 발씩 살짝 떼어 제자리로 */let busy=0;for(const f of F)if(f.st===3)busy++;const du=pose.lie||pose.sit||pose.air?.30:.17;
    for(let k=0;k<4;k++){const i=[0,3,1,2][k],f=F[i],n=pose.f[i];if(f.st===2){f.st=3;f.a=f.x;f.b=f.z;f.ay=f.l;f.ap=f.p;f.q=0;f.fl=1;busy++;}
     if(f.st!==3){const w=W(n[0],n[2]),e=Math.hypot(f.x-w[0],f.z-w[1])/S+Math.abs(f.l-n[1])+Math.abs(f.p-n[3])*.1;if((e>.030&&this.fresh)||e>.075||pose.air){if(busy<2||this.fresh&&!loco||pose.air){f.st=3;f.a=f.x;f.b=f.z;f.ay=f.l;f.ap=f.p;f.q=pose.air?0:-k*.04;f.fl=0;busy++;}}}
     if(f.st===3){f.q+=dt/du;const t=cl(0,1,f.q),e=t*t*(3-2*t),w=W(n[0],n[2]);f.x=lp(f.a,w[0],e);f.z=lp(f.b,w[1],e);f.l=lp(f.ay,n[1],e)+(f.fl||pose.lie||pose.air?0:Math.sin(PI*t)*.045);f.p=lp(f.ap||0,n[3],e);if(t>=1){f.st=1;f.l=n[1];f.p=n[3];}}}
    this.rt=(this.rt||0)+dt;if(this.rt>.9)this.fresh=0;}
   /* 몸 */
   const P=this.P,k=Math.min(1,dt*(pose.lie||pose.sit||P.lieK>.2?6.5:9)),M=this.mvA;for(const n of NUM)P[n]+=(pose[n]-P[n])*k;for(let i=0;i<3;i++)P.ho[i]+=(pose.ho[i]-P.ho[i])*k;P.lieK=(P.lieK||0)+((pose.lie||pose.sit||this.cur==='stretch'?1:0)-(P.lieK||0))*k;
   const w2=2*PI*this.ph,run=sm(1.05,2,u),br=Math.sin(T*(pose.slp?1.5:2.3)+this.seed),cat=r.cat;let y=P.y,z=P.z,rp=P.rp,ry=P.ry,rr=P.rr,cp=P.cp,cy=P.cy,hp=P.hp,hy=P.hy,hr=P.hr,sx=0,cr=0,hdY=0,hdZ=0;
   {const wk=M*(1-run),h2=w2,f2=w2+PI*.5;/* 뒷다리 박자, 앞다리 박자(반의 반 늦다) */
    const tr=sm(.35,1,u)*(1-run);
    y+=M*(-La*(.105+.035*sm(.22,.12,La)))+wk*La*lp(.014,.034,tr)*Math.cos(2*w2+lp(.5,1.4,tr))+M*run*La*.045*Math.sin(w2+2.6);
    sx=wk*.006*Math.sin(h2+.55);rr+=wk*.018*Math.sin(h2+.35);ry+=wk*.022*Math.cos(h2+.30);
    cr=wk*(.015*Math.sin(f2+.35)-.018*Math.sin(h2+.35));cy+=wk*(-.016*Math.cos(f2+.10)-.022*Math.cos(h2+.30))+cl(-.16,.16,this.turn*.08)*M;
    rp+=wk*.012*Math.sin(2*w2+1.2)+M*run*.10*Math.sin(w2+1.1);cp-=wk*.014*Math.sin(2*w2+.4)+M*run*.08*Math.sin(w2+.6);
    /* 머리: 앞발을 디딜 때 살짝 끄덕이고, 몸이 도는 만큼 되돌려 앞을 본다 */
    hp+=wk*(cat?.008:.013)*Math.sin(2*w2+2.4)+M*run*.03*Math.sin(w2+2.0);hdY=wk*La*(cat?.010:.018)*Math.sin(2*w2+1.5);hdZ=wk*La*.030*Math.sin(2*w2+.6);hy+=cl(-.25,.25,this.turn*.10);}
   /* 비탈: 앞뒤 발 밑 높이 차만큼 기울인다 */{const A=W(0,r.fz),B=W(0,r.hz),ga=gy(A[0],A[1]),gb=gy(B[0],B[1]);if(!pose.air){const sl=Math.atan2((ga-gb)/S,r.fz-r.hz);this.sl=(this.sl||0)+(cl(-.7,.7,sl)-(this.sl||0))*Math.min(1,dt*10);this.gm=((ga+gb)/2-o.y)/S;}else{this.sl=0;this.gm=0;}rp-=this.sl;y+=this.gm-Math.sin(this.sl)*P.z*0;}
   /* 두리번·꼬리·기분 */if((this.lookT-=dt)<0){this.lookT=1.6+Math.random()*3;this.look=pose.slp||mv?0:(Math.random()-.5)*(Math.random()<.35?0:.95);}this.lk=(this.lk||0)+(this.look-(this.lk||0))*Math.min(1,dt*4);hy+=this.lk*(1-M);hr+=this.lk*.12*(1-M);hp+=.012*br;
   const joy=pose.joy?1:0;this.wag+=((joy?1:pose.slp?0:cat?.16:pose.sit?.55:.38)-this.wag)*Math.min(1,dt*5);if(joy){y+=La*.03*Math.abs(Math.sin(T*9));rr+=.05*Math.sin(T*18)*(cat?0:1);}
   if(this.cur==='paw'){const f=F[0];if(f.st!==3){const q=T*(cat?5.2:2.2);const w=W(pose.f[0][0]+(cat?.012*Math.sin(q):0),pose.f[0][2]);f.x=w[0];f.z=w[1];f.l=pose.f[0][1]+(cat?.030:.012)*Math.sin(q);if(cat)hp+=.075*Math.sin(q+.9);}}
   if(pose.air)for(let i=0;i<4;i++){const f=F[i];if(f.st!==3){const n=pose.f[i],w=W(n[0],n[2]+.055*Math.sin(T*11+[0,PI,PI,0][i]));f.x=w[0];f.z=w[1];f.l=n[1]+.02*Math.sin(T*11+1+[0,PI,PI,0][i]);}}
   /* 어느 순간에도 몸통이 땅 밑으로 가지 않게(자세가 바뀌는 사이) */if(!pose.air&&(P.lieK>.02||this.cur!=='stand'&&!mv)){const lo=r.low({rp:rp+this.sl,ry,rr,cp,cy},[0,1])-.016+(this.gm||0);if(y<lo)y=lo;}
   /* 뼈: 골반 → 가슴 → 머리 */
   const B=this.B,bp=B[0],bc=B[1],bh=B[2];bp.position.set(sx,y,z);qE(bp.quaternion,rp,ry,rr);
   /* 다리가 닿을 만큼만 몸을 낮춘다 */const hip=(i,out)=>{const b=i<2?bc:bp,j=i<2?J.che:J.pel;out.copy(J[LG[i]+'u']).sub(j);if(M>.001&&!pose.air){const f=F[i],n=pose.f[i],dz=cl(-1,1,(Lz(f.x,f.z)-n[2])/(La*.55));out.z+=M*La*(i<2?.17:.10)*dz;out.y+=M*La*(i<2?.055:.035)*(f.st===2?-.4:cl(-1,1,dz*.2+.6));out.x*=1-M*.05;}return out.applyQuaternion(b.quaternion).add(b.position);};const setC=()=>{bc.position.copy(J.che).sub(J.pel).applyQuaternion(bp.quaternion).add(bp.position);qE(bc.quaternion,rp+cp,ry+cy,rr+cr);};setC();
   const T_=[];for(let i=0;i<4;i++){const f=F[i],yy=pose.air?0:(gy(f.x,f.z)-o.y)/S;T_.push([Lx(f.x,f.z),yy+f.l+r.ay+M*Math.max(0,Math.sin(f.p))*r.toe*.85,Lz(f.x,f.z)+M*(1-Math.cos(f.p))*r.toe*.6,f.p]);}
   if(!pose.air){let low=0;const mx=La*1.03;for(let i=0;i<4;i++){hip(i,t1);const h=Math.hypot(t1.x-T_[i][0],t1.z-T_[i][2]),up=t1.y-T_[i][1],al=Math.sqrt(Math.max(.0001,mx*mx-h*h));if(F[i].l<.004&&up-al>low)low=up-al;}low=Math.min(low,La*.35);this.lw=(this.lw||0)+(low-(this.lw||0))*Math.min(1,dt*30);if(this.lw>1e-4&&low>0){bp.position.y-=Math.max(low,this.lw*.0);setC();}}
   const bs=1+.010*br*(1+(pose.slp?.8:0));bc.scale.setScalar(bs);
   bh.position.copy(J.head).sub(J.che).applyQuaternion(bc.quaternion).add(bc.position);bh.position.x+=P.ho[0];bh.position.z+=hdZ;bh.position.y+=hdY+P.ho[1]+(pose.slp?.002*br:0);bh.position.z+=P.ho[2];qE(bh.quaternion,hp-this.sl*.35*(P.lieK>.5?1:1),(ry+cy)*.35+hy,(rr+cr)*.35+hr);
   /* 귀: 걸음과 고갯짓을 조금 늦게 따른다 */{const e=M*.10*Math.sin(2*w2-.6)*(1+run)+joy*.10*Math.sin(T*18)+P.ear;this.tw=(this.tw||0)-dt;if(this.tw<-3-this.seed){this.tw=.28;this.te=Math.random()<.5?3:4;}for(const i of[3,4]){const b=B[i],x=i===3?1:-1,tw=this.tw>0&&this.te===i?.28*Math.sin(this.tw/.28*PI*2):0;b.position.copy(J[BN[i]]).sub(J.head).applyQuaternion(bh.quaternion).add(bh.position);qE(q1,-e*.8+(cat?-run*.4*M:0),0,-x*(e*.5+tw));b.quaternion.copy(bh.quaternion).multiply(q1);}}
   /* 꼬리: 마디마다 늦게 흔들고, 끝이 땅에 닿으면 그만큼 든다 */{const wg=this.wag,sp=joy?17:cat?2.1:pose.sit?7:8,am=joy?.55:cat?.9*wg+.05:.75*wg,rt=[.045,.045,.045],K=[J.t1,J.t2,J.t3,J._te];q2.copy(bp.quaternion);t3.copy(J.t1).sub(J.pel).applyQuaternion(bp.quaternion).add(bp.position);const lift=P.tp+(cat?M*.30:M*.05);
    for(let i=0;i<3;i++){const b=B[5+i],yw=M*(1-run)*.16*Math.sin(w2-.5-i*.7)+am*(1-M*.45)*(i?.55:.8)*Math.sin(T*sp-i*.75+this.seed)+((pose.lie?.40:pose.sit?.22:0)+P.ty)*(P.lieK||0),px=(i?lift*.25+(cat?.05*Math.sin(T*1.7-i):0):lift);b.position.copy(t3);qE(q1,px,yw,0);q2.multiply(q1);t4.copy(K[i+1]).sub(K[i]);const l=t4.length();const gnd=(this.gm||0)+(r.d.tail==='plume'?.105:r.d.tail==='pom'&&i===2?.09:.048);
     for(let n=0;n<14;n++){t2.copy(t4).applyQuaternion(q2);if(pose.air||t3.y+t2.y>=gnd-1e-3)break;/* 뒤로 눕힌 채 끝을 들어 올린다 */t1.set(t2.z,0,-t2.x);if(t1.lengthSq()<1e-8)t1.set(-1,0,0);t1.normalize();q1.setFromAxisAngle(t1,-.10);q2.premultiply(q1);}
     b.quaternion.copy(q2);t3.add(t2.copy(t4).applyQuaternion(q2));}}
   /* 다리: 두 마디를 발 자리에 맞춘다(앞은 팔꿈치 뒤로, 뒤는 무릎 앞으로) */
   for(let i=0;i<4;i++){const n=LG[i],bu=B[8+i*3],bl=B[9+i*3],bf=B[10+i*3],l1=J[n+'u'].y-J[n+'l'].y,l2=J[n+'l'].y-J[n+'p'].y,f=T_[i];hip(i,t1);t2.set(f[0],f[1],f[2]).sub(t1);let d=t2.length();const st=i===0&&this.cur==='paw'&&r.cat?1.30:1,mx=(l1+l2)*(st>1?st:1.03);t2.divideScalar(d||1);d=cl(Math.abs(l1-l2)+.02,mx,d);const sk=Math.max(1,d/(l1+l2)*1.0002);const c1=cl(-1,1,(l1*l1*sk*sk+d*d-l2*l2*sk*sk)/(2*l1*sk*d)),a1=Math.acos(c1);
    t3.set(P.lieK*(i%2?-1:1)*(i<2?.30:.55),P.lieK*(i<2?(pose.lie?1.6:.1):.55),i<2?-1:1);t3.addScaledVector(t2,-t3.dot(t2)).normalize();const k1=t4.copy(t2).multiplyScalar(Math.cos(a1)).addScaledVector(t3,Math.sin(a1));bu.position.copy(t1);bu.quaternion.setFromUnitVectors(DN,k1);bl.position.copy(t1).addScaledVector(k1,l1*sk);t3.copy(t1).addScaledVector(t2,d).sub(bl.position).normalize();bl.quaternion.setFromUnitVectors(DN,t3);bf.position.copy(t1).addScaledVector(t2,d);qE(bf.quaternion,f[3]-(f[3]===0&&!pose.air?this.sl:0)*(P.lieK>.5?.0:1),0,0);}
   /* 눈: 깜빡임·감기 */const U=this.mat.userData.u;let bl=0;if((this.bk-=dt)<0){this.bk=2+Math.random()*4;this.bt=0;}if(this.bt>=0){this.bt+=dt/.16;bl=Math.sin(PI*cl(0,1,this.bt));if(this.bt>=1)this.bt=-1;}this.cle=(this.cle||0)+((pose.slp?1:this.cur==='stretch'?.0:0)-(this.cle||0))*Math.min(1,dt*5);U.uFc.value.x=Math.max(bl,this.cle);U.uFc.value.y=joy||this.cur==='stretch'||this.cur==='paw'&&cat?1:0;const op=!cat&&(joy||run>.3&&mv)?1:0;this.op=(this.op||0)+(op-(this.op||0))*Math.min(1,dt*9);U.uNo.value.x=this.op;
   g.updateMatrixWorld(true);}
 }
 return {Pet,rig,make:(D,n,c)=>new Pet(D,n,c)};
}
