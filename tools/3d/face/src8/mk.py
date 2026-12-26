# 6판 엔진 → 8판. 바뀐 곳만 갈아 끼운다
import re
s=open('base6.js').read()
def r(a,b,n=1):
    global s
    assert a in s,'없음: '+a[:100]
    s=s.replace(a,b,n)
r("/* FLOAT 얼굴 3판","/* FLOAT 얼굴 8판(6판 엔진 + 그림체 통일 + 표정은 변화량) — 원래 설명: 3판")
# ── 흰자 그늘: 모든 눈매가 같은 색·같은 번짐. 높이만 눈 크기를 따른다
a=s.index(" if(S.w===1){const g=id();s+=lin(g,[[0,'#a9a9a0'");b=s.index(" s+=`<g transform=\"translate(${n1(gx)}",a)
s=s[:a]+""" {const g=id(),h=Math.max(30,Math.min(52,(S.bot-S.lid)*.135));s+=lin(g,[[0,'#a99a9d',.88],[1,'#c4b4b2',.74]],0,lidY,0,lidY+170)+pa(band(h,14),`url(#${g})`,`filter="url(#${F2})"`)+el(-168,40,56,120,'#e9d3c8',0,`opacity=".5" filter="url(#${F1})"`);}
"""+s[b:]
# ── 눈: 부위 옮김(눈동자)·젖은 눈·흐린 눈
r("s+=`<g transform=\"translate(${n1(gx)} ${n1(f.gy||0)}) translate(${x} ${y}) scale(${f.is||1}) translate(${-x} ${-y})\">${iris(S,f,flip,lidY-(f.gy||0),lc)}</g>`;",
  "s+=`<g transform=\"translate(${n1(gx)} ${n1(gy)}) translate(${x} ${y})${T.r?` rotate(${T.r})`:''} scale(${is}) translate(${-x} ${-y})\">${iris(S,f,flip,y+(lidY-gy-y)/is,lc)}</g>`;")
r("cx=\"${n1(x+gx)}\" cy=\"${n1(y+(f.gy||0))}\" rx=\"${n1(a*(f.is||1))}\" ry=\"${n1(b*(f.is||1))}\"/></clipPath><g clip-path=\"url(#${J})\"><path","cx=\"${n1(x+gx)}\" cy=\"${n1(y+gy)}\" rx=\"${n1(a*is)}\" ry=\"${n1(b*is)}\"/></clipPath><g clip-path=\"url(#${J})\"><path")
r("gx=(flip?-1:1)*(f.gx||0),A=id()","T=(f.t&&f.t.ir)||{},is=(f.is||1)*(T.s||1),gx=(flip?-1:1)*(f.gx||0)+(T.x||0),gy=(f.gy||0)+(T.y||0),A=id()")
# 속눈썹 칠을 떼어 감은 눈도 같은 붓을 쓴다
a=s.index(" const K1=id(),lk=mix(lc,'#1a1013',.50);");b=s.index(" if(S.x){const sh=",a)
s=s[:a]+" const lk=mix(lc,'#1a1013',.50);s+=ink(la,lo,path(P.o,false),lc,S.top,S.cn);\n"+s[b:]
r("const eye=(f,flip)=>{","""/* 속눈썹 붓: 뜬 눈·감은 눈·찡그린 눈이 모두 이 칠을 쓴다. 면은 위가 진하고 아래가 풀리며, 바깥선에만 먹이 고인다 */
const ink=(la,lo,edge,lc,top,cn)=>{const H=id(),K=id(),F=id();return lin(H,[[0,mix(lc,'#181012',.12)],[.45,lc],[1,mix(lc,'#4a2828',.22)]],0,top,0,top+300)+`<filter id="${F}" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3"/></filter><path d="${lo}" fill="none" stroke="${mix(lc,'#1a1013',.5)}" stroke-width="5" stroke-linejoin="${cn?'miter':'round'}" stroke-linecap="round"/><path d="${la}" fill="url(#${H})"/><clipPath id="${K}"><path d="${la}"/></clipPath><g clip-path="url(#${K})"><path d="${edge}" fill="none" stroke="${mix(lc,'#150f13',.72)}" stroke-width="16" opacity=".55" filter="url(#${F})"/></g>`;};
/* 쌍꺼풀: 뜬 눈과 감은 눈이 같은 선을 쓴다 */
const fold2=(S,lc,dy,k=1)=>{if(!S.c)return '';const C=S.cc?mix(S.cc,'#6e3f3a',.35):mix(lc,'#a05a50',.62),g=id();return lin(g,[[0,C],[1,mix(C,'#d59a86',S.cc?.15:.45)]],0,0,1,0,0)+pa(taper(S.c.map(q=>[q[0],q[1]+dy]),t=>2+8*Math.sin(Math.PI*Math.min(1,t*.9+.06))**.8),`url(#${g})`,`opacity="${.86*k}"`);};
const eye=(f,flip)=>{""")
a=s.index(" if(S.c&&!f.nocr){");b=s.index("\n",a);s=s[:a]+" s+=fold2(S,lc,(P.i[42][1]-S.i[42][1])*.4);"+s[b:]
# 젖은 눈·흐린 눈: 자기 무늬 위에 얹는다
r(" const vis=(y+b-lidY)/(2*b);(I.hi||[]).forEach("," if(o.wet){const wq=(a_,k,z)=>Q.P(a_,mix(c.l,'#fff6ee',.72),k,z);s+=`<g clip-path=\"url(#${q})\">`+wq([[-.80,.60],[-.62,.48],[-.44,.56],[-.24,.70],[-.40,.84],[-.68,.80]],.9,1)+wq([[-.16,.80],[.2,.72],[.60,.70],[.52,.86],[.1,.94],[-.2,.90]],.82,1.5)+'</g>';}\n const vis=(y+b-lidY)/(2*b),HI=o.dull?[]:o.wet?[[(I.hi[0]||[-.4])[0],(I.hi[0]||[0,-.4])[1],.38,.33,-22],[.56,.40,.18,.16,16],[.20,-.20,.10,.08,30]]:I.hi||[];HI.forEach(")
r("if(!n&&I.hi[0][5]===undefined","if(!n&&(o.wet||I.hi[0][5]===undefined)")
r("I=IR[o.ir]||IR['기본'],","I0=IR[o.ir]||IR['기본'],I=o.sym?{...I0,u:0,x:IR[o.sym].x,hi:IR[o.sym].hi}:o.dull?{...I0,wk:.35}:I0,")
# ── 감은 눈: 그 얼굴의 눈꺼풀 굵기·폭·속눈썹·쌍꺼풀로
a=s.index("const GA={'감음'");b=s.index("'뱅글':(c,f,fl)",a)
s=s[:a]+"""/* 눈매에서 잰 값: 폭의 양 끝, 눈꺼풀 굵기 */
const MZ=new Map(),meas=k=>{let m=MZ.get(k);if(!m){const S=SH[k]||SH['동글'],X=S.o.map(p=>p[0]),t=[];for(let j=Math.round(S.t0+14);j<56;j++)t.push(Math.hypot(S.o[j][0]-S.i[j][0],S.o[j][1]-S.i[j][1]));t.sort((a,b)=>a-b);MZ.set(k,m={x0:Math.min(...X),x1:Math.max(...X),w:Math.max(26,Math.min(44,t[t.length>>1]*.92))});}return m;};
/* 감은 눈 뼈대: [폭 안 자리 0(눈꼬리)~1, 높이]. 활짝 ∩, 감음 ∪, 졸음 = 안쪽이 올라간 선 */
const CV={'활짝':[[0,4],[.10,-44],[.24,-88],[.42,-112],[.60,-108],[.78,-78],[.91,-36],[1,6]],'감음':[[0,-30],[.12,-6],[.28,16],[.46,26],[.64,22],[.82,4],[1,-28]],'졸음':[[0,14],[.14,18],[.32,12],[.52,-2],[.70,-20],[.86,-38],[1,-52]]};
const closed=(kind,f)=>{const S=SH[f.sh]||SH['동글'],L=LA[f.la]||LA['깔끔'],lc=f.lash||'#4d3c38',M=meas(f.sh),pad=(M.x1-M.x0)*.03,X0=M.x0+pad,W=M.x1-pad-X0,up=kind==='활짝',C=even(sample(CV[kind].map(q=>[X0+q[0]*W,q[1]-14])),64),wd=t=>M.w*(t<.12?.62+.38*(t/.12):t<.55?1:Math.max(.12,1-((t-.55)/.45)**1.5*.9)),T=[],B=[];C.forEach((q,i)=>{const [x,y]=nor(C,i),h=wd(i/64)/2;T.push([q[0]+x*h,q[1]+y*h]);B.push([q[0]-x*h,q[1]-y*h]);});
 /* 눈꼬리는 뾰족하게 빠지고, 가닥은 원래 눈의 것과 같은 수·길이로 난다 */
 const d0=C[0],d1=C[3],v=[d0[0]-d1[0],d0[1]-d1[1]],vl=Math.hypot(...v)||1,tip=[d0[0]+v[0]/vl*M.w*.62,d0[1]+v[1]/vl*M.w*.62+(up?-6:-10)];
 let d=path([tip,...T,...B.slice().reverse()]);const fl=L.s.length?L.s:[];for(const [u,len,bw] of fl){if(u<-.02)continue;const j=Math.max(2,Math.min(46,Math.round(3+u*64*1.05))),E=up?T:B,q=E[j],[nx,ny]=nor(C,j),sg=up?1:-1,a=[nx*sg-.75,ny*sg+(up?.05:.15)],al=Math.hypot(...a),k=len*(up?.86:.78),r_=C[j],e=[q[0]+a[0]/al*k,q[1]+a[1]/al*k],m=[(q[0]+e[0])/2+ny*sg*k*.10,(q[1]+e[1])/2-nx*sg*k*.10+(up?4:-4)];d+=taper([r_,q,m,e],t=>Math.max(1.5,bw*.80*(1-t)**.75),16);}
 return ink(d,d,path(up?T:B,false),lc,up?-170:-70,0)+fold2(S,lc,up?(-150-(S.c?S.c[1][1]:0))*.55:(-90-(S.c?S.c[1][1]:0))*.62,.95);};
/* 찡그린 눈 > < */
const squint=f=>{const M=meas(f.sh),lc=f.lash||'#4d3c38',x0=M.x0+36,x1=M.x1-26,w=M.w*1.02,wd=t=>w*(.42+.58*Math.sin(Math.PI*Math.min(1,t*.9+.12))**.6),A=taper([[x0,-206],[(x0+x1)/2-10,-142],[x1,-64]],t=>w*(.40+.60*Math.min(1,t*1.5)),30),B=taper([[x0+8,72],[(x0+x1)/2,6],[x1,-58]],t=>w*(.36+.64*Math.min(1,t*1.5)),30);return ink(A+B,A+B,A,lc,-220,0);};
const GA={'감음':(c,f)=>closed('감음',f),'졸음':(c,f)=>closed('졸음',f),'활짝':(c,f)=>closed('활짝',f),'꺅':(c,f)=>squint(f),
"""+s[b:]
# 어질: 자기 눈 흰자 안에서 도는 소용돌이
r("const star=(x,y,r,f,q='',k=.16)","const swirl=(x,y,R,c)=>{const P=[];for(let a=0;a<=1010;a+=14){const t=a*Math.PI/180,k=R*(.06+.94*a/1010);P.push([x+Math.sin(t)*k*.92,y-Math.cos(t)*k]);}return pa(taper(P,t=>R*.13*(.45+.55*Math.min(1,t*3))*(t>.94?(1-t)/.06*.7+.3:1),110),c);};\nconst star=(x,y,r,f,q='',k=.16)")
r(" let s=el(x,y,a+3,b+3,`url(#${g})`);defs+="," if(o.spin)return swirl(x,y,Math.min(a*1.12,(y+b-lidY)*.60),mix(p,'#2a1416',.35));\n let s=el(x,y,a+3,b+3,`url(#${g})`);defs+=")
# ── 눈썹: 모양은 그대로, 돌리고 옮기기만
a=s.index("const HD=[0,0];\nconst brow=(f,fl)=>");b=s.index("/* ── 입. 모두",a)
s=s[:a]+"""const HD=[0,0];
/* 표정의 눈썹 = 바탕 눈썹을 통째로 돌리고(+ 안쪽이 내려감) 올리고 내린다. 모양·굵기·색은 절대 바꾸지 않는다.
   f.bp = {to: 이 기울기까지, by: 적어도 이만큼, y: 세로, x: 안쪽으로} · f.bp2 = 오른쪽 */
const BM=new Map(),brow=(f,fl)=>{HD[fl?1:0]=0;const B=BR[f.b];if(!B)return '';const c=f.brow||'#63504b',p=(fl&&f.bp2)||f.bp||{},S=SH[f.sh];let M=BM.get(f.b);
 if(!M){const cl=B.t.map((q,i)=>[(q[0]+B.b[i][0])/2,(q[1]+B.b[i][1])/2]),mx=(B.t[0][0]+B.t[48][0])/2,my=cl.reduce((a,q)=>a+q[1],0)/49;let sx=0,sy=0;for(const q of cl){sx+=(q[0]-mx)*(q[1]-my);sy+=(q[0]-mx)**2;}BM.set(f.b,M={mx,my,a:Math.atan(sx/sy)*57.2958,d:path([...B.t,...B.b.slice().reverse()]),lo:path(B.b,false),up:path(B.t,false),w:B.t[48][0]-B.t[0][0]});}
 let r=0;if(p.to!=null){const s=Math.sign(p.by||1);r=s*Math.max(Math.abs(p.by||0),Math.min(p.max||27,s*(p.to-M.a)));}else r=p.by||0;
 const q=(f.t&&f.t.br)||{},R=r*Math.PI/180,cs=Math.cos(R),sn=Math.sin(R),at=z=>[M.mx+(z[0]-M.mx)*cs-(z[1]-M.my)*sn+(p.x||0),M.my+(z[0]-M.mx)*sn+(z[1]-M.my)*cs+(p.y||0)];
 /* 눈꺼풀에 파묻히지 않게 필요한 만큼만 올린다. 바탕 얼굴에서 이미 겹쳐 있던 만큼은 그대로 둔다 */
 let up=0;if((r||p.y)&&S&&!GA[f.gag]){const o=pose(S,f,{}).o,lt=(O,x)=>{let m=1e9;for(const z of O)if(Math.abs(z[0]-x)<16)m=Math.min(m,z[1]);return m;};for(let i=5;i<46;i+=4){const z=at(B.b[i]),z0=B.b[i],m=lt(o,z[0]),m0=lt(S.o,z0[0]);if(m<1e8)up=Math.min(up,m-5-z[1]-Math.min(0,m0<1e8?m0-5-z0[1]:0));}}
 {const h=at([(B.t[46][0]+B.b[46][0])/2,(B.t[46][1]+B.b[46][1])/2]);HD[fl?1:0]=[h[0],h[1]+up];}
 /* 칠: 한 가지 색 면 + 눈꼬리 쪽만 살짝 진하게 + 얇은 먹 테 + 아랫변 그늘 */
 const g=id(),k=id(),F=id(),dk=mix(c,'#17100f',.55);
 return lin(g,[[0,mix(c,'#17100f',.50)],[.16,mix(c,'#17100f',.30)],[.40,mix(c,'#17100f',.06)],[.80,c],[1,mix(c,'#17100f',.10)]],0,0,1,0,0)+`<filter id="${F}" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="2.5"/></filter><clipPath id="${k}"><path d="${M.d}"/></clipPath><g transform="translate(${n1(p.x||0)} ${n1((p.y||0)+up)}) rotate(${n1(r)} ${n1(M.mx)} ${n1(M.my)})"><path d="${M.d}" fill="url(#${g})" stroke="${dk}" stroke-width="4.5" stroke-linejoin="round" paint-order="stroke"/><g clip-path="url(#${k})"><path d="${M.lo}" fill="none" stroke="${dk}" stroke-width="12" opacity=".42" filter="url(#${F})"/><path d="${M.up}" fill="none" stroke="${mix(c,'#fff0e6',.35)}" stroke-width="9" opacity=".20" filter="url(#${F})"/></g></g>`;};
"""+s[b:]
# ── 표정
a=s.index("/* 표정: 바탕 얼굴의 부위는");b=s.index("R.FACE={FX,SH",a)
s=s[:a]+"""/* 표정 = 바탕 얼굴 + 변화량. 바꿔도 되는 것은 입뿐이다.
   눈썹 bp(기울기·높이) · 눈꺼풀 open(1 = 그대로)·lid(기울기) · 눈동자 is(크기)·gx·gy(시선)·wet(젖음)·dull(흐림)·sym(별·하트)·spin · 감은 눈 gag · 홍조 fl(1 조금, 2 진하게, 3 얼굴 가득) · 덧붙는 꾸밈 px */
const MAD={to:15,by:9,y:22,x:8},SAD={to:-19,by:-9,y:-10};
const FX={'기본':{},'미소':{m:'미소',bp:{y:-6}},'웃음':{m:'방긋',bp:{y:-16}},'활짝':{gag:'활짝',m:'활짝웃음',fl:1,bp:{y:-22}},'윙크':{wink:1,m:'씩',bp:{y:-20},bp2:{by:4,y:10}},'말하기':{m:'작은 웃음'},'뿌듯':{gag:'활짝',m:'뿌듯',fl:1,bp:{y:-18}},
'화남':{bp:MAD,lid:13,open:.86,m:'성난 입',px:['성난 주름']},'버럭':{bp:{...MAD,to:20,by:13,y:28},lid:15,open:.92,is:.88,m:'이 악문',px:['성난 주름','화남 표시']},'삐짐':{bp:{...MAD,by:7,to:10,y:14},lid:7,open:.84,m:'삐침',fl:2,gx:-40},'질색':{gag:'꺅',bp:{to:14,by:9,y:26},m:'빵빵',px:['미간 주름']},
'슬픔':{bp:SAD,lid:-8,open:.92,gy:8,wet:1,m:'울컥',fl:1,px:['눈물 맺힘']},'울음':{bp:{...SAD,to:-23,by:-12},lid:-8,open:.94,wet:1,m:'엉엉',fl:2,px:['펑펑']},'훌쩍':{bp:SAD,lid:-6,open:.93,wet:1,m:'울상',fl:1,px:['진주 눈물']},
'놀람':{is:.76,open:1.12,bp:{y:-46},m:'작은 오'},'깜짝':{is:.54,open:1.17,bp:{y:-62},m:'놀란 입'},'부끄러움':{fl:3,bp:{...SAD,by:-7,to:-13},lid:-4,open:.9,gx:34,gy:10,m:'수줍은 미소'},
'졸림':{open:.50,bp:{y:6,by:-3},m:'맥빠짐',px:['다크서클']},'하품':{gag:'졸음',bp:{by:-8,y:-14},m:'하품',px:['눈물 맺힘']},'잠':{gag:'졸음',m:'침 흘림'},'쿨쿨':{gag:'감음',m:'자는 고양이',px:['콧물방울']},
'시큰둥':{open:.56,bp:{y:12},m:'긴 일자'},'능청':{open:.64,gx:70,m:'곡선 고양이',bp:{by:6,y:14},bp2:{by:-4,y:-34}},'꺅':{gag:'꺅',m:'활짝웃음',fl:3,bp:{by:-7,y:-10}},'메롱':{gag:'꺅',m:'메롱',bp:{y:-10}},
'반짝':{sym:'별',m:'활짝웃음',fl:1,bp:{y:-20},px:['반짝반짝']},'반함':{sym:'하트',fl:3,m:'활짝웃음',bp:{y:-20}},'땀 삐질':{is:.62,open:1.06,gx:-58,gy:4,m:'작은 벌벌',bp:{...SAD,y:-22},px:['이마 땀','떨림']},'덜덜':{is:.46,open:1.10,m:'벌벌',bp:{...SAD,to:-22,by:-11,y:-26},px:['그늘','떨림']},
'멍':{dull:1,open:.94,is:.94,m:'멍',bp:{y:-14}},'군침':{gag:'감음',m:'군침',bp:{y:-14}},'어질':{spin:1,open:1.04,m:'물결',bp:{...SAD,y:-14}}};
"""+s[b:]
# ── 조립
a=s.index(" svg(f,lit){");b=s.index(" el(f,cls=''){",a)
s=s[:a]+""" /* f.t = 부위별 옮김 {ey|ir|br|mo|ck|xt:{x,y,s,r}} */
 svg(f,lit){const bc=f.blush||'#ee8474',F=id(),t=f.t||{},at={ey:[57,-70],br:[40,-330],ck:CC},tr=(q,[cx,cy])=>q&&(q.x||q.y||q.r||(q.s&&q.s!==1))?`translate(${n1((q.x||0)+cx)} ${n1((q.y||0)+cy)}) rotate(${n1(q.r||0)}) scale(${q.s||1}) translate(${n1(-cx)} ${n1(-cy)})`:'',G=(k,h,o)=>{const m=tr(t[k],o||at[k]);return h&&(m?`<g transform="${m}">${h}</g>`:h);},lay=(h,k)=>h?`<g opacity="${k}">${h}</g>`:'';
  let s=`<filter id="${F}" filterUnits="userSpaceOnUse" x="0" y="0" width="2048" height="1536" color-interpolation-filters="sRGB">${lit?`<feComponentTransfer>${['R','G','B'].map(c=>`<feFunc${c} type="table" tableValues="${this.LIT}"/>`).join('')}</feComponentTransfer>`:'<feOffset/>'}</filter><g${lit?` filter="url(#${F})"`:''}>`;
  /* 홍조: 표정은 바탕 홍조를 더 붉게 할 뿐, 없을 때만 은은하게 얹는다 */
  const own=f.c&&f.c!=='없음'&&(CH[f.c]||f.c==='얼굴 가득'),L=f.fl||0;if(f.c==='얼굴 가득'||L===3)s+=lay(nose(bc),.8);if(own&&f.c!=='얼굴 가득'&&L!==3)s+=lay(two(()=>G('ck',CH[f.c](bc))),L?.95:.8);else if(!own&&(L===1||L===2))s+=lay(two(()=>G('ck',CH['발그레'](bc))),L===1?.6:.85);
  s+=two(fl=>{const g=f.gag||(f.wink&&fl?'활짝':''),h=GA[g]?GA[g](mix(f.lash||'#4d3c38','#120a0b',.08),f,fl):f.sh?eye(f,fl):'';return G('ey',h);});
  s+=two(fl=>G('br',brow(f,fl)));
  if(MO[f.m]){const h=`<g transform="translate(1024 1126)">${MO[f.m]()}</g>`;s+=G('mo',h,[1024,1126]);}
  const X=[...new Set([].concat(f.x||[],f.px||[]))].filter(x=>EX[x]);for(const x of X)s+=[].concat(f.x||[]).includes(x)?G('xt',EX[x](f),XC[x]||[1024,900]):EX[x](f);return s+'</g>';},
"""+s[b:]
r("const has=(f,k)=>Array.isArray(f.x)?f.x.includes(k):f.x===k;","const has=(f,k)=>[].concat(f.x||[],f.px||[]).includes(k);")
r("f.gag?46:","GA[f.gag]?30:");s=s.replace("f.gag?0:","GA[f.gag]?0:")

# ── 다듬기
r("(I.hi||[])[0]","(I.hi||[])[0]") if "(I.hi||[])[0]" in s else None
# 반짝임: 원본처럼 또렷한 흰색. 그 자리의 눈꺼풀 바로 밑까지만 올라가 잘리지 않는다
r("const iris=(S,o,flip,lidY,lc)=>{","const iris=(S,o,flip,lidY,lc,lidAt)=>{")
r("/is,lc)}</g>`;","/is,lc,u=>{let m=lidY,X=x+gx+(u-x)*is;for(let j=1;j<P.i.length;j++){const p=P.i[j-1],q=P.i[j];if(p[0]<=X&&q[0]>=X)m=p[1]+(q[1]-p[1])*(X-p[0])/((q[0]-p[0])||1);}return y+(m-gy-y)/is;})}</g>`;")
r("hy=Math.max(hy,lidY+rb*1.3);}else if(n&&v<.3)hy=Math.max(hy,lidY+rb*1.6);","{const X0=x+u*a*m,L=lidAt?Math.max(lidAt(X0-ru*a*.7),lidAt(X0),lidAt(X0+ru*a*.7)):lidY;hy=Math.min(y+b*.42,Math.max(hy,L+rb*1.12+3));}}else if(n&&v<.3)hy=Math.max(hy,(lidAt?lidAt(x+u*a*m):lidY)+rb*1.5);")
r("opacity=\"${n1(k*.95*100)/100}\"","opacity=\"${k}\"")
# 눈동자 테두리
r("ed=mix(p,'#1d1114',.50);let defs","ed=mix(p,'#1d1114',.62);let defs")
r("[[0,ed,.25],[.3,ed,.75],[1,mix(ed,'#120a0c',.25),.95]]","[[0,ed,.35],[.3,ed,.88],[1,mix(ed,'#120a0c',.3),1]]")
# 쌍꺼풀
r("t=>2+8*Math.sin(Math.PI*Math.min(1,t*.9+.06))**.8),`url(#${g})`,`opacity=\"${.86*k}\"`","t=>2.4+9*Math.sin(Math.PI*Math.min(1,t*.9+.06))**.8),`url(#${g})`,`opacity=\"${.95*k}\"`")
# 속눈썹 갈래(F42)
r("'아래 갈래':{s:[[-.07,46,20,.35],[-.16,34,15,.2]]}","'아래 갈래':{s:[[-.13,44,20,.05],[-.215,34,16,-.15]]}")
# 아이섀도: 번진 얼룩이 아니라 눈꺼풀 위 칠한 면 + 얇은 윗선
r('<feGaussianBlur stdDeviation="15"/></filter>`+lin(g,','<feGaussianBlur stdDeviation="5"/></filter>`+lin(g,')
r("h=74*Math.sin(","h=66*Math.sin(")
r("`filter=\"url(#${g}f)\"`);}\n","`filter=\"url(#${g}f)\"`)+pa(taper(top.filter((_,i)=>i%6===0),t=>2+7*Math.sin(Math.PI*Math.min(1,t*.9+.06))**.8),mix(lc,'#8a4456',.6),'opacity=\".8\"');}\n")
# ── 입: 선 색은 둘(먹·붉은 갈색), 굵기는 한 벌
r("const LN='#3c1b22',ln=(pts,w=12,e0=.34,e1=.34,c=LN)=>pa(taper(pts,bell(w*1.42,e0,e1)),c);","const LN='#3a1f22',LR='#84393a',LC=c=>{const [r,g,b]=rgb(c);return r-g>52?LR:r>120?mix(LN,'#eeddcb',.45):LN;},ln=(pts,w=12,e0=.34,e1=.34,c=LN)=>pa(taper(pts,bell((w<9?w:12.6+(w-12.6)*.35)*1.42,Math.max(.25,Math.min(.6,e0)),Math.max(.25,Math.min(.6,e1)))),LC(c));")
r("const MO={","const MO={'작은 일자':()=>`<g transform=\"translate(0 -86)\">${ln([[-66,0],[0,2],[66,0]],12,.6,.6)}</g>`,")

r("r-g>52?LR","r-g>52&&r>116?LR")
# 갈라져 따진 눈썹 끝(누끼 오류)을 하나로
r("'갈래':{t:[[84,107],[130,107],[177,114,1],[158,92],[133,75,1],[230,120]","'갈래':{t:[[92,96],[122,80],[160,84],[240,122]")
r("b:[[84,107],[150,150]","b:[[92,96],[150,146]")
# 벌린 입: 두 붓을 한 색·한 선으로
s=re.sub(r",tc2?:'#[0-9a-f]+'","",s);s=s.replace(",dk:1","").replace("dk:1,","")
r("[0,'#4c1c20'],[.5,'#33131a'],[1,'#200c13']","[0,'#6a2c2c'],[.45,'#481f24'],[1,'#33161e']")
r("[[0,RED?'#87302c':o.dk?'#5c2422':'#904a43'],[.55,o.dk?'#7d3632':'#aa5d54'],[1,o.dk?'#8f423c':'#b3695f']]","[[0,'#843f39'],[.5,'#9b4e45'],[1,'#a1554a']]")
r("[[0,o.tc||'#e2877c'],[1,o.tc2||'#dc7a71']]","[[0,'#e38b80'],[1,'#d9796f']]")

r("+el(...mq([[327,46]],84)[0].slice(0,2),16,21,'#5a3a2c',10)","")
s=s.replace("'갈래':{t:","'치솟은 각':{t:")
r("MAD={to:15,by:9,y:22,x:8}","MAD={to:17,by:9,y:26,x:8,max:34}");r("lid:13,open:.86,m:'성난 입'","lid:15,open:.84,m:'성난 입'")
r("w=M.w*1.02,wd=","w=M.w*1.22,wd=")

# 놀람: 가는 눈일수록 더 크게 뜬다
r("(f.open??1),sl=","((v,h)=>v>1?1+(v-1)*Math.max(1,Math.min(2.9,(360/h)**1.15)):v)(f.open??1,H0),sl=")
# 웃는 표정: 치켜뜬 눈썹은 힘이 풀린다(모양은 그대로 조금 돌아갈 뿐)
r("}else r=p.by||0;","}else{r=p.by||0;if(p.ease&&Math.abs(M.a)>p.ease)r-=Math.sign(M.a)*Math.min(13,Math.abs(M.a)-p.ease);}")
for k in ("'미소':{m:'미소',bp:{","'웃음':{m:'방긋',bp:{","m:'활짝웃음',fl:1,bp:{","m:'뿌듯',fl:1,bp:{","sym:'하트',fl:3,m:'활짝웃음',bp:{","m:'군침',bp:{","m:'메롱',bp:{","m:'활짝웃음',fl:3,bp:{","'윙크':{wink:1,m:'씩',bp:{"):
    n=s.count(k);assert n,k;s=s.replace(k,k+"ease:12,")
for k in ('잠','쿨쿨'):
    r("'%s':{gag:"%k,"'%s':{bp:{ease:12,y:-4},gag:"%k)
for k in ('웃음','활짝','뿌듯','놀람','깜짝','부끄러움','졸림','하품','잠','쿨쿨','꺅','메롱','반짝','반함','멍','군침','슬픔','울음','훌쩍','땀 삐질','덜덜'):
    r("'%s':{"%k,"'%s':{calm:1,"%k)
r("const X=[...new Set([].concat(f.x||[],f.px||[]))]","const X=[...new Set([].concat(f.x||[],f.px||[]))].filter(x=>!(x==='성난 주름'&&(f.gag==='점눈'||(f.calm&&!(f.px||[]).includes(x)))))")
r("L===1?.6:.85","L===1?.42:.75")
# 점눈도 표정을 따라 커지고 감기고 움직인다
i=s.index("'점눈':c=>");j=s.index(",\n",i);e=s[i+len("'점눈':c=>"):j]
s=s[:i]+"'점눈':(c,f,fl)=>{const o=f.open??1,y=o>1?1+(o-1)*1.6:Math.max(.16,o**1.6),k=(o>1?1.06:1)*(f.is&&f.is<.8?.86:1);return `<g transform=\"translate(${n1(57+(fl?-1:1)*(f.gx||0)*.5)} ${n1(-80+(1-Math.min(1,y))*34)}) rotate(${n1(-(f.lid||0)*.8)}) scale(${k} ${n1(y*100)/100}) translate(-57 80)\">${"+e+"}</g>`;}"+s[j:]

# ── 9회차: 판정 반영
# 아이섀도: 뜬 눈·감은 눈·찡그린 눈이 같은 칠
a=s.index(" if(has(f,'아이섀도')){");b=s.index("\n",a)
s=s[:a]+" if(has(f,'아이섀도'))s+=shade(P.o.slice(Math.round(S.t0+6),62),66,f.shadow,lc,S.top);"+s[b:]
r("/* 쌍꺼풀: 뜬 눈과 감은 눈이","""const shade=(up,H,c0,lc,top0)=>{const g=id(),n=up.length-1,top=up.map((q,j)=>{const t=j/n;return [q[0]+10*(1-t),q[1]-H*Math.sin(Math.PI*Math.min(1,t*.92+.03))**.75];}),c=c0||'#d49aa6';return `<filter id="${g}f" x="-20%" y="-40%" width="140%" height="180%"><feGaussianBlur stdDeviation="5"/></filter>`+lin(g,[[0,mix(c,'#eaa08e',.6),.25],[.35,mix(c,'#dc8d86',.55),.78],[1,mix(c,'#a8707e',.5),1]],0,top0-H-12,0,top0+40)+pa(path([...up.map(q=>[q[0],q[1]+16]),...top.slice().reverse()]),`url(#${g})`,`filter="url(#${g}f)"`)+pa(taper(top.filter((_,i)=>i%6===0),t=>2+7*Math.sin(Math.PI*Math.min(1,t*.9+.06))**.8),mix(lc,'#8a4456',.6),'opacity=".8"');};
/* 쌍꺼풀: 뜬 눈과 감은 눈이""")
r("return ink(d,d,path(up?T:B,false),lc,up?-170:-70,0)+fold2(","return (has(f,'아이섀도')?shade(T.slice(6,61),up?56:62,f.shadow,lc,Math.min(...T.map(q=>q[1]))):'')+ink(d,d,path(up?T:B,false),lc,up?-170:-70,0)+(f.nocr?'':1)*0+(f.nocr?'':fold2(")
s=s.replace("(-90-(S.c?S.c[1][1]:0))*.62,.95);};","(-90-(S.c?S.c[1][1]:0))*.62,.95));};",1).replace("+(f.nocr?'':1)*0","")
r("s+=fold2(S,lc,(P.i[42][1]-S.i[42][1])*.4);","if(!f.nocr&&!(f.bp&&f.bp.y>12&&S.c&&S.c[1][1]-S.lid<-56))s+=fold2(S,lc,(P.i[42][1]-S.i[42][1])*.4);")
# 찡그린 눈: 안쪽 꼭짓점에서 한 덩어리로 만나고, 자기 속눈썹 가닥이 남는다
a=s.index("const squint=f=>{");b=s.index("\n",a)
s=s[:a]+"""const SQ=M=>[[M.x0+36,-206],[(M.x0+M.x1)/2,-140],[M.x1-26,-68]];
const squint=f=>{const M=meas(f.sh),L=LA[f.la]||LA['깔끔'],lc=f.lash||'#4d3c38',w=M.w*1.18,x1=M.x1-26,tp=even(sample(SQ(M)),30),bt=even(sample([[M.x0+44,72],[(M.x0+M.x1)/2,4],[x1,-68]]),30),h=t=>w*(.16+.40*Math.min(1,t*1.6))*(t>.86?1-(t-.86)/.14*.45:1),off=(c,sg)=>c.map((q,i)=>{const [x,y]=nor(c,i),k=h(i/30)*sg;return [q[0]+x*k,q[1]+y*k];}),a=off(tp,1),b=off(tp,-1),c=off(bt,1),d=off(bt,-1);let k=30;while(k>1&&b[k][1]>c[k][1]-1)k--;let p=path([[tp[0][0]-w*.45,tp[0][1]-w*.26],...a,[x1+w*.34,-66],...d.slice().reverse(),[bt[0][0]-w*.45,bt[0][1]+w*.28],...c.slice(0,k+1),...b.slice(0,k+1).reverse()]);
 for(const [u,len,bw] of L.s.slice(0,3)){if(u<-.02)continue;const j=Math.round(2+u*42),q=a[j],e=[q[0]-len*.66,q[1]-len*.56];p+=taper([tp[j],q,[(q[0]+e[0])/2-2,(q[1]+e[1])/2+5],e],t=>Math.max(1.5,bw*.72*(1-t)**.75),14);}
 return (has(f,'아이섀도')?shade(a.slice(2,30).flatMap((q,i,A)=>i<A.length-1?[q,[(q[0]+A[i+1][0])/2,(q[1]+A[i+1][1])/2]]:[q]),48,f.shadow,lc,-190):'')+ink(p,p,path(a.slice(0,25),false),lc,-220,0);};"""+s[b:]
# 눈썹과 눈 사이: 감은 눈·찡그린 눈도 피한다
a=s.index(" let up=0;if((r||p.y)&&S&&!GA[f.gag]){");b=s.index("\n",a)
s=s[:a]+""" let up=0;const gg=f.gag||(f.wink&&fl?'활짝':'');if((r||p.y)&&S&&gg!=='점눈'){const M2=meas(f.sh),alt=gg==='꺅'?even(sample(SQ(M2)),40).map(q=>[q[0],q[1]-M2.w*.75]):CV[gg]?even(sample(CV[gg].map(q=>[M2.x0+q[0]*(M2.x1-M2.x0),q[1]-14-M2.w*.6])),40):0,o=alt||pose(S,f,{}).o,lt=(O,x)=>{let m=1e9;for(const z of O)if(Math.abs(z[0]-x)<16)m=Math.min(m,z[1]);return m;};for(let i=1;i<48;i+=3){const z=at(B.b[i]),z0=B.b[i],m=lt(o,z[0]),m0=alt?1e9:lt(S.o,z0[0]);if(m<1e8)up=Math.min(up,m-9-z[1]-Math.min(0,m0<1e8?m0-9-z0[1]:0));}}"""+s[b:]
r("+el(0,24,20,6,'#ffd9b8',0,'opacity=\".7\"')","")
# 젖은 눈의 큰 빛은 보이는 높이에 맞춘다
r(".38,.33,-22],[.56,.40,.18,.16,16],[.20,-.20,.10,.08,30]]","...(vis<.72?[.27,.22]:[.38,.33]),-22],...(vis<.72?[[.50,.42,.14,.11,16]]:[[.56,.40,.18,.16,16],[.20,-.20,.10,.08,30]])]")
# 별·하트: 보이는 칸 한가운데에 맞춰 줄이고, 눈꺼풀 그늘 위에 그린다
r("+(I.x?I.x(Q,c):'');","+(I.x&&!o.sym?I.x(Q,c):'');")
r(" const ring=id();defs+="," if(o.sym){const bt=Math.min(y+b,S.bot-6),vh=bt-lidY,k=Math.min(1,vh/(2*b)*1.02),cy=vh<2*b*.9?(lidY+bt)/2+3:y;s+=`<g transform=\"translate(${x} ${n1(cy)}) scale(${n1(Math.max(k,.42)*100)/100}) translate(${-x} ${-y})\">${I.x(Q,o.sym==='별'?{...c,l:mix(c.l,'#ffe27a',.6)}:c)}</g>`;}\n const ring=id();defs+=")
r("hi:IR[o.sym].hi}","hi:[]}")
r("if(o.spin)return swirl(x,y,Math.min(a*1.12,(y+b-lidY)*.60),","if(o.spin){const bt=Math.min(y+b,S.bot-8);return swirl(x,(lidY+bt)/2+4,Math.min(a*1.10,(bt-lidY)*.50),");r("mix(p,'#2a1416',.35));\n let s=el(x,y,a+3","mix(p,'#2a1416',.35));}\n let s=el(x,y,a+3")
# 반짝임 높이는 두 눈이 같게
r("const X0=x+u*a*m,L=lidAt?Math.max(lidAt(X0-ru*a*.7),lidAt(X0),lidAt(X0+ru*a*.7)):lidY;","const L=lidAt?Math.max(...[-1,1].flatMap(z=>[-.7,0,.7].map(e=>lidAt(x+z*(u*a+e*ru*a))))):lidY;")
# 촉촉: 각진 조각 → 둥근 물기
r("G:(pt,f,k=1)=>`<path d=\"M${pt.map(z=>P2([x+z[0]*a*m,y+z[1]*b])).join('L')}Z\"","G:(pt,f,k=1)=>`<path d=\"${cpath(loop(pt.map(z=>[x+z[0]*a*m,y+z[1]*b])))}\"")
# 점눈: 쌍꺼풀 없음, 별·하트·소용돌이는 점 대신 그 모양
r("'점눈':(c,f,fl)=>{","'점눈':(c,f,fl)=>{if(f.sym==='별')return star(57,-80,104,mix(c,'#1a1010',.2),`stroke=\"${mix(c,'#1a1010',.2)}\" stroke-width=\"12\" stroke-linejoin=\"round\"`,.2)+star(57,-80,62,'#f6cf6a','',.2);if(f.sym==='하트')return heart(57,-80,8.6,'#c94a63')+heart(57,-80,6.6,'#f08a9c');if(f.spin)return swirl(57,-80,92,mix(c,'#1a1010',.2));")
# 놀람: 위 눈꺼풀이 둥글게 들린다
r("return (1-op)*(yb-q[1])*(w>0?1:0)+","return (1-op)*(yb-q[1])*(w>0?1:0)-(op>1?(op-1)*H*.42*Math.sin(Math.PI*Math.max(0,Math.min(1,(q[0]-xl)/(xr-xl))))*w:0)+")
r("k=L.k||1,g=q=>{","k=L.k||1,xl=S.o[S.t0][0],xr=S.o[S.o.length-1][0],g=q=>{")
r("Math.min(2.9,(360/h)**1.15)","Math.min(3.4,(360/h)**1.25)")
r("'놀람':{calm:1,is:.76,open:1.12,bp:{y:-46}","'놀람':{calm:1,is:.76,open:1.12,bp:{ease:8,y:-46}");r("open:1.17,bp:{y:-62}","open:1.17,bp:{ease:6,y:-62}")
r("y:26,x:8,max:34}","y:26,x:8,max:46}")
# M09 눈 안쪽 아래 이음매
r("[425,360],[440,320],[458,280],[442,216]],e:[303,240,107,150]","[424,360],[444,322],[455,276],[447,216]],e:[303,240,107,150]")
r("[[248,131],[258,152],[277,164],[293,152],[296,126]]","[[256,130],[252,148],[259,165],[274,171],[288,164],[294,147],[292,126]]")

r('`<path d="M${P2(q[0])}Q${P2(q[1])} ${P2(q[2])}Q${P2(q[3])} ${P2(q[4])}Z" fill="#f7f4f2"','`<path d="${cpath(loop(q))}" fill="#eef7fb"')
r("vh/(2*b)*1.02","vh/(2*b)*1.22");r("return swirl(57,-80,92,","return swirl(57,-80,112,")
r("pa('M-150 -10C-90 14","(o=>o)(ln([[-178,-34],[-90,-2],[-28,4],[0,0],[28,4],[90,-4],[176,-46]],8,.3,.3,'#84393a'))+pa('M-150 -10C-90 14") if 0 else None

# ── 10회차
s=s.replace("const g=f.gag||(f.wink&&fl?'활짝':'')","const g=(f.wink&&fl?'활짝':'')||f.gag||''").replace("gg=f.gag||(f.wink&&fl?'활짝':'')","gg=(f.wink&&fl?'활짝':'')||f.gag||''")
# 쌍꺼풀은 늘 남는다: 눈꺼풀이 들리면 같이 들리고, 눈썹이 내려오면 같이 눌린다
r("if(!f.nocr&&!(f.bp&&f.bp.y>12&&S.c&&S.c[1][1]-S.lid<-56))s+=fold2(S,lc,(P.i[42][1]-S.i[42][1])*.4);","if(!f.nocr&&!has(f,'아이섀도')){const v=Math.min(...P.i.slice(20,50).map(q=>q[1]))-S.lid;s+=fold2(S,lc,v<0?v*1.05:v*.4+(f.bp&&f.bp.y>8&&S.c&&S.c[1][1]-S.lid<-60?Math.min(30,(S.lid-S.c[1][1])*.3):0));}")
r("f.nocr?'':fold2(","f.nocr||has(f,'아이섀도')?'':fold2(")
r("66,f.shadow,lc,S.top);","66,f.shadow,lc,Math.min(...P.o.slice(Math.round(S.t0+6),62).map(q=>q[1])));")
# 화난 눈썹은 눈 바로 위까지 내려온다
r("let up=0;const gg=","let up=0,sl=1e9;const mg=p.to<0?17:10,gg=")
r("if(m<1e8)up=Math.min(up,m-9-z[1]-Math.min(0,m0<1e8?m0-9-z0[1]:0));}}","if(m<1e8){const e=m-mg-z[1]-Math.min(0,m0<1e8?m0-mg-z0[1]:0);up=Math.min(up,e);sl=Math.min(sl,e);}}if(p.near&&sl>0&&sl<1e8)up=sl*p.near;}")
r("y:26,x:8,max:46}","y:26,x:14,max:46,near:.62}");r("lid:15,open:.84,m:'성난 입'","lid:18,open:.82,m:'성난 입'");r("lid:15,open:.92,is:.88","lid:19,open:.90,is:.88")
r("bp2:{by:4,y:10}}","bp2:{ease:12,y:-8}}")
for k in ('윙크','미소','말하기'):r("'%s':{"%k,"'%s':{calm:1,"%k)
r("m:'울컥',fl:1","m:'울먹',fl:1");r("gx:70,m:'곡선","gx:50,m:'곡선")
# 점눈: 크기에 맞는 감은 눈, 기운 눈꺼풀, 눈물 자리
r("const SQ=M=>","const small=(f,h)=>f.nocr?`<g transform=\"translate(57 -80) scale(.64) translate(-48 74)\">${h}</g>`:h;\nconst SQ=M=>")
r("'감음':(c,f)=>closed('감음',f),'졸음':(c,f)=>closed('졸음',f),'활짝':(c,f)=>closed('활짝',f),'꺅':(c,f)=>squint(f)","'감음':(c,f)=>small(f,closed('감음',f)),'졸음':(c,f)=>small(f,closed('졸음',f)),'활짝':(c,f)=>small(f,closed('활짝',f)),'꺅':(c,f)=>small(f,squint(f))")
r("const o=f.open??1,y=o>1","const z=id(),L=f.lid||0,cut=L?`<clipPath id=\"${z}\"><path d=\"M-60 ${n1(-128-L*2.6)}L174 ${n1(-128+L*2.6)}V60H-60Z\"/></clipPath>`:'',o=f.lid?1:f.open??1,y=o>1")
r("rotate(${n1(-(f.lid||0)*.8)}) scale(${k} ${n1(y*100)/100}) translate(-57 80)\">${","scale(${k} ${n1(y*100)/100}) translate(-57 80)\">${cut}<g${cut?` clip-path=\"url(#${z})\"`:''}>${")
i=s.index("${cut}<g${cut?");j=s.index("}</g>`;}",i);s=s[:j]+"}</g></g>`;}"+s[j+len("}</g>`;}"):]
# 입
i=s.index("'삐침':()=>");j=s.index(",\n",i);s=s[:i]+"'삐침':()=>ln([[-92,24],[-52,-4],[-4,-14],[44,-10],[88,6]],12.5,.35,.6)"+s[j:]
r("el(0,-20,110,62,'#ad6462')+el(0,46,72,18,'#efc4a6')+el(0,30,60,7,'#d98f86',0,'opacity=\".6\"')","el(0,48,64,18,'#fff3e8')+el(0,29,58,6,'#d98f86',0,'opacity=\".55\"')")
r("+(o.u?pa(cpath(loop(mq(o.u,cy)))","+(o.flat?pa(cpath(loop(mq(p,cy).map(q=>[q[0]*.86,q[1]+(y1-y0)*.52]))),'#dd7f75'):'')+(o.u?pa(cpath(loop(mq(o.u,cy)))")
r("o.flat?[[0,'#c96f64'],[1,'#d67c70']]:","")
# 화장한 입술(F18)은 표정에서도 색이 남는다
r("LC=c=>{","LC=c=>{if(LIP)return LIP;")
r("const LN='#3a1f22'","let LIP=null;const LN='#3a1f22'")
s=s.replace("[[0,'#6a2c2c'],[.45,'#481f24'],[1,'#33161e']]","LIP?[[0,LIP],[1,mix(LIP,'#5a2030',.35)]]:[[0,'#6a2c2c'],[.45,'#481f24'],[1,'#33161e']]")
r("if(MO[f.m]){const h=","if(MO[f.m]){LIP=f.lip&&f.m!=='입술'?f.lip:null;const h=");r("s+=G('mo',h,[1024,1126]);}","LIP=null;s+=G('mo',h,[1024,1126]);}")
# 눈: 좁을 때 작은 빛은 숨기고, 하트 바탕은 분홍, 크게 뜬 눈은 아래 선을 이어 준다
r("I.hi||[];HI.forEach(","(vis<.5?(I.hi||[]).slice(0,1):I.hi||[]);HI.forEach(")
r("q.E(0,0,.95,.95,'#d8506c',.42,10)","q.E(0,0,1.02,1.02,'#b8455f',.78,6)")
r("t=>1+4.5*(1-t)**.8),mix(lc,'#8a3a34',.6),'opacity=\".75\"')","t=>2+4.2*(1-t)**.8),mix(lc,'#8a3a34',.6),'opacity=\".85\"')")
r("s+=pa(taper(P.l.slice(0,44)","s+=pa(taper(P.l.slice(0,(f.open||1)>1?60:46)")
r("'#6c5558','opacity=\".5\"'","'#8d6068','opacity=\".36\"'");r("'#574340','opacity=\".26\"'","'#6e4a50','opacity=\".18\"'")
r("</clipPath><g clip-path=\"url(#${J})\"><path","</clipPath><g clip-path=\"url(#${J})\"${f.spin?' display=\"none\"':''}><path")
# 눈물·화남 표시와 겹치는 볼 장식은 그동안 숨긴다
r("const own=f.c&&","const HC=(f.px||[]).some(x=>/눈물|펑펑|화남 표시|반짝반짝/.test(x))?{'볼터치 반짝':'볼터치','볼터치 클로버':'볼터치'}:{};if(HC[f.c])f={...f,c:HC[f.c]};const own=f.c&&")

# ── 11회차: 쌍꺼풀은 언제나 눈썹 아래·눈꺼풀 위. 사이가 좁아지면 옅어진다
r("const HD=[0,0];","const HD=[0,0],LOW=[null,null];")
r("const fold2=(S,lc,dy,k=1)=>{if(!S.c)return '';","const LOWY=(fl,x)=>{const L=LOW[fl?1:0];if(!L)return -1e9;let m=-1e9;for(const q of L)if(Math.abs(q[0]-x)<9)m=Math.max(m,q[1]);return m;};\nconst fold2=(S,lc,dy,k=1,fl=0,lid=null)=>{if(!S.c)return '';if(lid){let nd=0,gap=1e9;for(const q of S.c)nd=Math.max(nd,LOWY(fl,q[0])+16-(q[1]+dy));dy+=nd;for(const q of S.c)for(const z of lid)if(Math.abs(z[0]-q[0])<10)gap=Math.min(gap,z[1]-(q[1]+dy));k*=Math.max(0,Math.min(1,(gap-8)/16));if(k<.05)return '';}")
i=s.index("{const v=Math.min(...P.i.slice(20,50)");j=s.index(":0));}",i)+len(":0));}")
s=s[:i]+"{const v=Math.min(...P.i.slice(20,50).map(q=>q[1]))-S.lid;s+=fold2(S,lc,v<0?v*1.05:v*.62,1,flip,f.bp?P.o:null);}"+s[j:]
i=s.index("fold2(S,lc,up?(-150-");j=s.index(",.95));};",i)
s=s[:i]+"fold2(S,lc,(up?-172:kind==='졸음'?-156:-112)-(S.c?Math.min(...S.c.map(q=>q[1])):0),.8,fl,T));};"+s[j+len(",.95));};"):]
r("const closed=(kind,f)=>{","const closed=(kind,f,fl)=>{");s=s.replace("const fl=L.s.length?L.s:[];for(const [u,len,bw] of fl)","for(const [u,len,bw] of L.s)")
for k in ('감음','졸음','활짝'):r("'%s':(c,f)=>small(f,closed('%s',f))"%(k,k),"'%s':(c,f,fl)=>small(f,closed('%s',f,fl))"%(k,k))
r("{const h=at([(B.t[46][0]","LOW[fl?1:0]=r||p.y||up?B.b.map(q=>{const z=at(q);return [z[0],z[1]+up];}):null;{const h=at([(B.t[46][0]")
# 눈썹 자리를 먼저 정하고 눈을 그린다
r("  s+=two(fl=>{const g=(f.wink","  LOW[0]=LOW[1]=null;const BRW=two(fl=>G('br',brow(f,fl)));\n  s+=two(fl=>{const g=(f.wink")
r("  s+=two(fl=>G('br',brow(f,fl)));\n","  s+=BRW;\n")
# 찡그린 눈: 가닥은 바깥에 깨끗한 하나만
r("L.s.slice(0,3)){if(u<-.02)continue;const j=Math.round(2+u*42)","L.s.slice(0,1)){const j=2");r("q[0]-len*.66,q[1]-len*.56]","q[0]-Math.min(74,len)*.62,q[1]-Math.min(74,len)*.62]")
r("q[1]-M2.w*.75]","q[1]-M2.w*1.35]")
# 웃을 때 눈썹 힘 빼기
s=s.replace("ease:12","ease:7");r("Math.min(13,Math.abs(M.a)-p.ease)","Math.min(20,Math.abs(M.a)-p.ease)")
# 반짝임: 눈을 찌푸리거나 시선을 돌리면 가운데 작은 빛은 뺀다
r("(vis<.5?(I.hi||[]).slice(0,1):I.hi||[])","(vis<.5?(I.hi||[]).slice(0,1):(o.lid>6||Math.abs(o.gx||0)>30)?(I.hi||[]).filter((h,i)=>!i||h[1]>.3):I.hi||[])")
# 침·물방울은 눈물과 같은 파란 선
for a_,b_ in (("#4a2329","#54789c"),("#6d3038","#54789c"),("#4a3134","#54789c")):s=s.replace('stroke="'+a_+'"','stroke="'+b_+'"')
s=s.replace("'#8a4a3c')","'#c59687')")

# ── 12회차(9판, 2026-12-26 사용자 정리): 눈매+속눈썹 단일화, 눈썹은 유형 몇 가지 + 두께·각도·위치, 홍조 넷, 입은 다문 입
r("const o=P.o,N=o.length-1,T=[];for(const [d,len,bw,up] of L.s)","const o=P.o,N=o.length-1,T=[];for(const [d,len,bw,up] of L.s)")
# 속눈썹: 가운데 위로 솟던 가시를 빼고 눈꼬리 쪽에 모은다
r("'풍성':{s:[[.0,58,32,.1],[.11,56,26,.45],[.23,56,24,.7],[.37,48,20,.9]]}","'풍성':{s:[[.0,62,34,.12],[.10,56,28,.42],[.20,46,24,.62]]}")
r("'인형':{s:[[.0,60,32,.05],[.12,60,28,.45],[.25,60,28,.7],[.41,50,24,.5]],low:3}","'인형':{s:[[.0,66,34,.08],[.11,58,28,.42],[.22,46,24,.62]],low:3}")
r("'도도':{s:[[.02,92,50,.55],[.17,58,28,.75],[.38,50,22,.85]],low:3}","'도도':{s:[[.02,92,50,.55],[.13,44,24,.62]]}")
# 눈썹: 조절값(두께 w·각도 r·높이 y·간격 x)을 모양 자체에 먹이고, 눈꺼풀을 덮으면 그만큼 올린다
r("const HD=[0,0],LOW=[null,null];","{const rot=(B,r)=>{const R=r*Math.PI/180,c=Math.cos(R),s=Math.sin(R),A=[...B.t,...B.b],mx=A.reduce((a,q)=>a+q[0],0)/A.length,my=A.reduce((a,q)=>a+q[1],0)/A.length,f=q=>[mx+(q[0]-mx)*c-(q[1]-my)*s,my+(q[0]-mx)*s+(q[1]-my)*c];return {t:B.t.map(f),b:B.b.map(f)};};const dn=(B,y)=>({t:B.t.map(q=>[q[0],q[1]+y]),b:B.b.map(q=>[q[0],q[1]+y])});/* 앞머리에 가리지 않게 조금 내린다 */Object.assign(BR,{'아치':dn(BR['부드러운 아치'],44),'짧고 통통':dn(BR['짧고 통통'],34),'점 눈썹':dn(BR['점 눈썹'],40),'각':rot(BR['굵은 각'],-9),'가는 각':rot(BR['도도한 각'],-4)});}\nconst HD=[0,0],LOW=[null,null];")
r("const B=BR[f.b];if(!B)return '';const c=f.brow||'#63504b'","const B0=BR[f.b];if(!B0)return '';const bt=(f.t&&f.t.br)||{},c=f.brow||'#5a4640'")
r("let M=BM.get(f.b);","const bk=[f.b,f.gag==='점눈'?'':f.sh,bt.x||0,bt.y||0,bt.r||0,bt.w||1].join();let M=BM.get(bk);")
r(" if(!M){const cl=B.t.map(",""" if(!M){const C=B0.t.map((q,i)=>[(q[0]+B0.b[i][0])/2,(q[1]+B0.b[i][1])/2]),cx=(C[0][0]+C[48][0])/2,cy=C.reduce((a,q)=>a+q[1],0)/49,w=bt.w||1,R=(bt.r||0)*Math.PI/180,cs=Math.cos(R),sn=Math.sin(R),T=(q,i)=>{const X=C[i][0]+(q[0]-C[i][0])*w-cx,Y=C[i][1]+(q[1]-C[i][1])*w-cy;return [cx+X*cs-Y*sn,cy+X*sn+Y*cs];};let B={t:B0.t.map(T),b:B0.b.map(T)},up=0;
  if(S&&f.gag!=='점눈')for(let i=2;i<47;i++){const q=B.b[i];let m=1e9;for(const z of S.o)if(Math.abs(z[0]-q[0])<14)m=Math.min(m,z[1]);if(m<1e8)up=Math.min(up,m-16-q[1]);}
  const mv=q=>[q[0]+(bt.x||0),q[1]+up+(bt.y||0)];B={t:B.t.map(mv),b:B.b.map(mv)};if(BM.size>300)BM.clear();const cl=B.t.map(""")
r("BM.set(f.b,M={mx,","BM.set(bk,M={B,mx,")
r("w:B.t[48][0]-B.t[0][0]});}","w:B.t[48][0]-B.t[0][0]});}\n const B=M.B;")
r("LOW[fl?1:0]=r||p.y||up?B.b.map(","LOW[fl?1:0]=1?B.b.map(")
r("flip,f.bp?P.o:null);}","flip,P.o);}")
r("two(fl=>G('br',brow(f,fl)))","two(fl=>brow(f,fl))")
# 눈 하나 = 눈매 + 정해진 속눈썹, 속눈썹 색은 하나
r("const S=SH[f.sh]||SH['동글'],L=LA[f.la]||LA['깔끔']","const S=SH[f.sh]||SH['동글'],L=LA[f.la]||LA['깔끔']")
r(" svg(f,lit){const bc=f.blush||'#ee8474'"," EYE:{'동글':'깔끔','강아지':'깔끔','당찬':'깔끔','열혈':'깔끔','날카':'깔끔','매서운':'깔끔','졸린':'깔끔','새초롬':'깔끔','별눈':'풍성','인형':'인형','온화':'꼬리','단아':'꼬리','새침':'도도','화려':'고양이 꼬리'},\n svg(f,lit){f={...f,la:this.EYE[f.sh]||'깔끔',lash:'#463833'};const bc='#ef8f7e'")
# 표정에서도 성난 주름·미간 주름은 쓰지 않는다(꾸밈에서 뺀 것과 같은 까닭)
s=s.replace(",px:['성난 주름']}",'}').replace("px:['성난 주름','화남 표시']","px:['화남 표시']").replace(",px:['미간 주름']}",'}')
# 홍조 넷, 전체로 연하게
r("CH={'빨간 빗금':","CH={'색':c=>soft(c,205,132,.62),'선':c=>slash(c),'둘 다':c=>soft(c,205,132,.58)+slash(c),'넓게':c=>soft(c,330,170,.62),'빨간 빗금':")
s=s.replace("CH['발그레'](bc)","CH['색'](bc)")
r("two(()=>G('ck',CH[f.c](bc))),L?.95:.8)","two(()=>G('ck',CH[f.c](bc))),L?1:.92)");r("L===1?.42:.75)","L===1?.5:.8)");r("s+=lay(nose(bc),.8)","s+=lay(nose(bc),.62)")
# 다문 입
r("const MO={'작은 일자':","const LL=y=>ln([[-40,y],[0,y+6],[40,y]],5.5,.3,.3,'#8a7470'),MO={'기본 입':()=>ln([[-100,-8],[-54,6],[0,11],[54,6],[100,-8]],12,.34,.34),'입꼬리':()=>ln([[-122,-28],[-108,-8],[-68,5],[0,9],[68,5],[108,-8],[122,-28]],12,.5,.5),'새부리':()=>ln([[-66,26],[-34,2],[0,-20,1],[34,2],[66,26]],12.5,.5,.5),'고양이 입':()=>ln([[-116,-24],[-102,4],[-62,18],[-24,6],[0,-16,1],[24,6],[62,18],[102,4],[116,-24]],12,.5,.5),'옅은 입술':()=>{const b=id();return `<filter id=\"${b}\" x=\"-30%\" y=\"-60%\" width=\"160%\" height=\"220%\"><feGaussianBlur stdDeviation=\"6\"/></filter>`+pa(cpath(loop([[-92,-2],[-44,-22],[-14,-27],[0,-21],[14,-27],[44,-22],[92,-2],[56,34],[0,46],[-56,34]])),'#e0857a',`opacity=\".62\" filter=\"url(#${b})\"`)+ln([[-100,-8],[-50,4],[0,7],[50,4],[100,-8]],10.5,.34,.34);},'넓은 미소':()=>ln([[-206,-26],[-110,8],[0,20],[110,8],[206,-26]],13,.3,.3)+LL(78),'입술':()=>`<g transform=\"scale(.8 .86)\">${MO['도톰']()}</g>`,'작은 일자':")

# ── 13회차(2026-12-26 사용자): 삼백안·사백안 없애기, 무늬 눈동자 다시, 홍조 선
# 눈동자는 원래 크기 그대로 두고 **눈매를 줄여** 맞춘다(2026-12-26 사용자: 눈동자를 키우지 말 것). 넨도로이드처럼 윗눈꺼풀이 눈동자 위를 덮고, 아랫눈꺼풀은 눈동자 끝에 닿고, 흰자는 양옆에 조금만.
# [눈꼬리 쪽 흰자, 눈머리 쪽 흰자, 위 덮임, 아래 덮임, 눈동자 배율]
r("const LOWY=(fl,x)","""{const e={'동글':[46,22,46,10],'강아지':[46,16,40,14],'별눈':[48,24,44,10],'인형':[48,26,46,10],'단아':[54,30,46,12],'온화':[54,26,46,12],'새침':[62,38,46,10],'화려':[70,50,46,12],'당찬':[60,40,46,12],'열혈':[52,28,44,10],'날카':[76,46,46,12],'매서운':[70,44,40,12,1.22],'졸린':[62,28,46,12],'새초롬':[64,36,46,14]};
for(const k in e){const S=SH[k];if(!S)continue;const [L,Rr,T,Bt,m=1]=e[k];S.e=[S.e[0],S.e[1],S.e[2]*m,S.e[3]*(m>1?1+(m-1)*.8:1)];const [xc,yc,a,b]=S.e,at=(P,x)=>{let d=1e9,v=0;for(const q of P){const z=Math.abs(q[0]-x);if(z<d){d=z;v=q[1];}}return v;},X=S.i.map(q=>q[0]),kl=Math.min(1,(a+L)/(xc-Math.min(...X))),kr=Math.min(1,(a+Rr)/(Math.max(...X)-xc)),hu=yc-at(S.i,xc),hd=at(S.l,xc)-yc,ku=Math.min(1,(b-T)/hu),kd=Math.min(1,(b-Bt)/hd),F=q=>[xc+(q[0]-xc)*(q[0]<xc?kl:kr),yc+(q[1]-yc)*(q[1]<yc?ku:kd),q[2]||0],i0=S.i,lid0=S.lid;
 const i=i0.map(F);S.o=S.o.map((q,j)=>[i[j][0]+q[0]-i0[j][0],i[j][1]+q[1]-i0[j][1],q[2]||0]);S.i=i;S.l=S.l.map(F);S.top=Math.min(...S.o.map(p=>p[1]));S.lid=Math.min(...S.i.map(p=>p[1]));S.bot=Math.max(...S.l.map(p=>p[1]));if(S.c)S.c=S.c.map(q=>[F(q)[0],q[1]+S.lid-lid0,q[2]||0]);}}
const LOWY=(fl,x)""")
# 놀라도 눈동자가 점처럼 작아지지 않게
for a_,b_ in (("is:.76,open:1.12","is:.94,open:1.07"),("is:.54,open:1.17","is:.87,open:1.10"),("is:.62,open:1.06","is:.90,open:1.0"),("is:.46,open:1.10","is:.82,open:1.05")):r(a_,b_)
def IRset(k,v):
    global s
    i=s.index("'"+k+"':{",s.index("/* 눈동자 무늬"));j=s.index("\n'",i) if "\n'" in s[i:s.index("const iris=",i)] else s.index("};\nconst iris=",i);s=s[:i]+"'"+k+"':{"+v+"}"+(',' if s[j-1]==',' else '')+s[j:]
W9="w:[[-1,.30],[-.5,.38],[0,.42],[.5,.34],[1,.24]],wb:9"
IRset('빛없는',"w:[[-1,.16],[-.4,.40],[0,.46],[.4,.40],[1,.16]],wb:16,wk:.6,u:[.42,.44,.1],hi:[]")
# 마름모는 지웠다(2026-12-26 사용자)
i=s.index("'마름모':{",s.index("/* 눈동자 무늬"));s=s[:i]+s[s.index("\n'",i)+1:]
# 꽃: 동공 자체가 다섯 잎(제 눈 색의 짙은 톤), 가운데만 밝다
IRset('꽃',W9+",u:0,hi:[[-.44,-.42,.30,.27,-18]],x:(q,c)=>{const X=q.x(0),Y=q.y(.08),R=q.a*.40,P=[...Array(5)].map((_,i)=>{const t=(i*72-90)*Math.PI/180;return el(X+Math.cos(t)*R*.56,Y+Math.sin(t)*R*.60,R*.46,R*.42,c.p,i*72-90);}).join('');return q.E(0,.08,.50,.46,mix(c.l,c.t,.4),.45,10)+`<g opacity=\".95\">${P}</g>`+el(X,Y,R*.24,R*.25,mix(c.l,'#fff6e0',.35));}")
# 별·하트: 홍채를 덮지 않고 동공 크기로, 눈 색은 그대로
i=s.index("'별':{",s.index("/* 눈동자 무늬"));j=s.index("x:(q,c)=>{const d=",i)
s=s[:i]+"'별':{"+W9+",u:[.44,.50,.15],hi:[[-.46,-.46,.26,.24,-18]],"+s[j:]
r("return q.E(0,0,.6,.6,mix(c.l,'#ffe9a0',.5),.35,26)+pa(d(.90,.92,.16),mix(c.p,'#6b3a1c',.4),'opacity=\".55\"')+pa(d(.85,.88,.155),mix(c.l,'#fff0a0',.78));","return q.E(0,.02,.36,.36,mix(c.l,'#ffe9a0',.4),.35,14)+pa(d(.40,.46,.075),mix(c.l,'#fff3c4',.72),'opacity=\".96\"');")
i=s.index("'하트':{",s.index("/* 눈동자 무늬"));j=s.index("},\n",i)
s=s[:i]+"'하트':{"+W9+",u:0,hi:[[-.46,-.46,.26,.24,-18]],x:(q,c)=>q.E(0,.06,.46,.42,mix(c.l,'#ffc4cc',.4),.4,12)+heart(q.x(0),q.y(.10),q.a/25,mix('#d8607a',c.p,.22))+heart(q.x(0),q.y(.085),q.a/31,'#ee8fa0')"+s[j:]
r("o.sym?{...I0,u:0,x:IR[o.sym].x,hi:[]}","o.sym?{...IR[o.sym]}")
r("HI.forEach(([u,v,ru,rv,rt=0,f=W0,k=.98],n)=>{","HI.forEach(([u,v,ru,rv,rt=0,f=W0,k=.98,sh],n)=>{const dab=sh?dia:dab0;")
r("const dab=(x,y,a,b,f,r=0,q='')=>","const dia=(x,y,a,b,f,r=0,q='')=>`<path transform=\"translate(${n1(x)} ${n1(y)}) rotate(${r}) scale(${n1(a)} ${n1(b)})\" d=\"M0 -1Q.16 -.62 .88 0Q.16 .62 0 1Q-.16 .62 -.88 0Q-.16 -.62 0 -1Z\" fill=\"${f}\" ${q}/>`;\nconst dab=(x,y,a,b,f,r=0,q='')=>")
r("const iris=(S,o,","const dab0=dab,iris=(S,o,")
# 눈꺼풀이 내려와도 큰 빛과 작은 빛이 붙지 않게
r("else if(n&&v<.3)hy=Math.max(hy,(lidAt?lidAt(x+u*a*m):lidY)+rb*1.5);","else if(n&&v<.3)hy=Math.max(hy,(lidAt?lidAt(x+u*a*m):lidY)+rb*1.5,I.hi[0]?(HI.y0||-1e9)+Math.abs(I.hi[0][3])*b*.42:-1e9),u=Math.max(u,I.hi[0]?I.hi[0][0]+Math.abs(I.hi[0][2])+Math.abs(ru)*1.5:-9);if(!n)HI.y0=hy;")
# 홍조: 짧고 통통한 선 · 가는 빗금 · 색 · 둘 다 · 넓게 · 얼굴을 가로지르는 것
r("'선':c=>slash(c),'둘 다':c=>soft(c,205,132,.58)+slash(c),","'선':c=>dash(c),'얇은 선':c=>hatch(c,3,14),'둘 다':c=>soft(c,205,132,.62)+dash(c),'가로':c=>'',")
r("CH={'색':","dash=c=>[-1,0,1].map(i=>el(CC[0]+i*56,CC[1]+4,9.5,25,mix(c,'#e2574f',.55),26,'opacity=\".8\"')).join(''),CH={'색':")
s=s.replace("f.c==='얼굴 가득'","f.c==='가로'").replace("f.c!=='얼굴 가득'","f.c!=='가로'")

f3=open('face3.js').read()
a=s.index('/* ── 꾸밈 */');b=s.index('/* 표정 = 바탕 얼굴 + 변화량');q=f3[f3.index('/* ── 꾸밈 */'):f3.index('/* ── 원본에서 옮긴 부위')]
s=s[:a]+q+s[b:]
s=s.replace("f.gag?46:","GA[f.gag]?30:").replace("f.gag?0:","GA[f.gag]?0:")
r("[].concat(f.x||[]).includes(x)?G('xt',EX[x](f),XC[x]||[1024,900]):EX[x](f);","EXD(x,f,[].concat(f.x||[]).includes(x)?t.xt:0,tr);")
r("R.FACE={FX,SH","const EXD=(x,f,q,tr)=>{const c=XC[x]||[1024,900],m=q?tr(q,c):'';if(!m)return EX[x](f);if(c[2]){XF=m;const h=EX[x](f);XF=null;return h;}return `<g transform=\"${m}\">${EX[x](f)}</g>`;};\nR.FACE={FX,SH")
s=s.replace("crease('#a2484a',12,.82)","crease('#8a4a42',11,.8)").replace("crease('#5e3d36',10,.62)","crease('#8a4a42',11,.8)")
s=s.replace("[[838,190,462],[922,150,536],[1016,130,592],[1112,165,530],[1198,210,462]]","[[892,176,430],[956,146,500],[1022,128,548],[1090,156,496],[1154,190,430]]")
i=s.index("'펑펑':f=>two(");s=s[:i]+s[i:].replace(".bot)+16-94)",".bot)*(f.gag==='점눈'?0:1)+(f.gag==='점눈'?34:16)-94)",1)
s=s.replace("[0,'#6f9fb6',.62],[.7,'#6695ae',.6],[1,'#6695ae',.42]","[0,'#54789c',.9],[.7,'#54789c',.85],[1,'#54789c',.6]")
s=s.replace("GA[f.gag]?30:","f.gag==='점눈'?-22:GA[f.gag]?30:")
s=s.replace(".filter(x=>EX[x]);for(const x of X)",".filter(x=>EX[x]&&!((x==='입가 보조개'||x==='입가 주름')&&/om\\(|op2\\(/.test(String(MO[f.m]))));for(const x of X)")
# 14회차(10판 눈, 2026-12-26 사용자: 눈 퀄리티가 원래 얼굴보다 떨어진다) — 눈매·속눈썹·눈동자·칠을 eye10.js로 통째로 갈아 끼운다
E10=open('eye10.js').read();part=lambda k:E10.split('/*@'+k+'*/\n')[1].split('/*@')[0]
def cut(a,b,k):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+part(k)+s[j:]
cut("{const e={'동글':[","const LOWY=",'SHAPE')
cut("const lashPath=(S,L,P)","/* ── 눈동자 색",'LASH')
cut("const dab0=dab,iris=","const has=",'IRIS')
cut("const ink=(la,lo","const shade=",'INK')
cut("const eye=(f,flip)=>","/* ── 표정용 눈",'EYE')
r("lash:'#463833'","lash:'#312927'")
r("'남색':['#3d4963','#2b303d','#647ba1']","'남색':['#33415e','#20273a','#5f7aa6']")
# 눈 간격: 눈 하나 폭에 가깝게 모은다(2026-12-26 사용자: 맹해 보이는 얼굴 정리). 눈·눈썹·홍조가 같이 옮는다
r("let OE=[548,742]","let OE=[578,742]")
open('../face.js','w').write(s)
