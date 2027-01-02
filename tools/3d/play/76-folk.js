/* ---- 이웃의 옷장(2027-01-02 사용자): 이웃도 지금까지 만든 옷을 입는다. 아침마다(5시~7시 반, 저마다 다른 때) 계절에 맞는 새 차림으로 갈아입는다.
   · 평상복은 한 벌씩 맞춰 고른다: 취향(편한·단정·운동·포근)마다 정해 둔 윗옷·아래옷·겉옷·신발·모자 안에서, 색은 배색표(PAL) 하나로. 무늬는 한 벌에 하나, 눈에 띄는 것(겉옷 색·모자)도 하나.
   · 상황 옷(수영복·하와이안·도복·한복·마린·연미복·산타·동물 잠옷·파자마)은 평상복에 섞지 않는다. 그 장소로 나들이 가서, 닿으면 위아래 한 벌로 갈아입고 떠나면 돌아온다(OCC).
   차림은 섬·이웃 번호·날짜에서 바로 셈하므로 저장하지 않는다. 저장된 코디(p.cz)는 그대로 두고 czEff가 이것을 먼저 본다.
   직업복은 여기 넣지 않는다: 그 직업 이웃이 일할 때만 입는다(75-dress.js JUNI). 내 캐릭터·스님·신부·수녀·환자는 빠진다 ---- */
const FOLK=(()=>{
 const wp=(R,L)=>{let s=0;for(const q of L)s+=q[1];let r=R()*s;for(const q of L)if((r-=q[1])<0)return q[0];return L[L.length-1][0];},pk=(R,a)=>a[Math.floor(R()*a.length)],cur=()=>typeof META!=='undefined'&&META?META.cur:'',
  rgb=h=>{const n=parseInt(String(h).split('|')[0].slice(1),16);return[n>>16,n>>8&255,n&255];},/* 목록에서 가장 가까운 색 */near=(L,h)=>{const a=rgb(h);let b=L[0],bd=1e9;for(const c of L){if(/\|[cm]$/.test(c))continue;const q=rgb(c),m=(a[0]+q[0])/2,d=(2+m/256)*(a[0]-q[0])**2+4*(a[1]-q[1])**2+(3-m/256)*(a[2]-q[2])**2;if(d<bd){bd=d;b=c;}}return b;},
  /* 배색표: [윗옷, 아래옷, 겉옷, 포인트(조끼·모자·목도리), 구두·부츠, 운동화] */
  PAL=[['#efe6d2','#5b7ba4','#b98f62','#7a2e35','#6b3f24','#f2f0ea'],['#f4f4f2','#c2a67c','#26324a','#26324a','#6b3f24','#f2f0ea'],['#26324a','#c9ccd2','#8a8d94','#8a8d94','#1c1c1e','#f2f0ea'],['#9a9ea6','#2b2d33','#26282d','#b8473e','#1c1c1e','#2f3640'],['#a9c7e2','#f4f1ea','#3b4763','#26324a','#6b3f24','#f2f0ea'],
   ['#efe6d2','#5d6650','#5f7458','#5f7458','#a8703f','#a3785a'],['#f4f4f2','#3c465c','#7a2e35','#7a2e35','#3b2418','#f2f0ea'],['#efe6d2','#8a8d94','#e3a9b4','#d98fa0','#6b3f24','#f2f0ea'],['#f4f4f2','#2b2d33','#8d9097','#2b2d33','#1c1c1e','#2f3640'],['#93a287','#e3d8c3','#dccdb0','#93a287','#a8703f','#f2f0ea'],['#c9b594','#4a5568','#3b4763','#8a5a3c','#3b2418','#a3785a'],['#2b2d33','#8a8467','#8a6f56','#7d8b6a','#3b2418','#2f3640'],['#e9b8b8','#f4f1ea','#8d9097','#9a9ea6','#6b3f24','#f2f0ea'],['#7a2e35','#c2a67c','#c9b28c','#c9b28c','#3b2418','#f2f0ea']],
  OUTF={'가디건':[cdCol,CDR],'후리스':[flCol,FLR],'바람막이':[wbCol,WBR],'트렌치':[trCol,TRR],'떡볶이':[dfCol,DFR],'바시티':[jkCol,JKR],'데님':[dnCol,DNR],'블레이저':[bzCol,BZR],'숏패딩':[pdCol,PDR],'롱패딩':[pdCol,PDR]},
  /* 취향마다 한 벌의 재료. 줄 = [봄, 여름, 가을, 겨울] */
  ST=[
   {t:[[['긴팔티',3],['맨투맨',3],['반팔티',2],['후드티',1.5]],[['반팔티',6],['민소매',1]],[['맨투맨',3],['긴팔티',2],['후드티',2]],[['맨투맨',3],['후드티',2],['니트',1]]],o:[[['데님',3],['바람막이',1.5],['바시티',1]],[],[['데님',3],['바시티',2],['후리스',1]],[['숏패딩',4],['후리스',2],['롱패딩',1]]],b:[['스트레이트진',5],['카고 바지',2]],k:['테니스 스커트'],s:[[true,3],['ss',3]],h:['볼캡','버킷','볼캡','비니']},
   {t:[[['셔츠',4],['카라니트',2]],[['반팔셔츠',4],['카라티',3]],[['셔츠',3],['카라니트',2],['니트',2],['목폴라',1]],[['목폴라',3],['니트',3],['셔츠',1]]],o:[[['트렌치',3],['블레이저',3],['가디건',2]],[],[['트렌치',4],['블레이저',3]],[['떡볶이',4],['트렌치',2],['롱패딩',2]]],b:[['슬랙스',5],['코듀로이 바지',1]],k:['롱스커트','체크 스커트'],s:[['lf',3],['db',2]],h:['베레모','','베레모','베레모']},
   {t:[[['맨투맨',3],['반팔티',2]],[['반팔티',5],['민소매',1.5]],[['맨투맨',3],['후드티',2]],[['후드티',3],['맨투맨',3]]],o:[[['바람막이',4],['바시티',1]],[],[['바시티',3],['바람막이',2]],[['숏패딩',4],['롱패딩',3]]],b:[['조거팬츠',3],['트레이닝팬츠',3]],k:[],s:[['ss',2],['ch',3]],h:['볼캡','볼캡','볼캡','비니']},
   {t:[[['니트',3],['카라니트',2],['긴팔티',2]],[['반팔니트',4],['반팔티',3]],[['니트',4],['카라니트',2],['맨투맨',1]],[['니트',4],['목폴라',3]]],o:[[['가디건',5]],[],[['가디건',4],['후리스',3]],[['후리스',3],['떡볶이',4]]],b:[['코듀로이 바지',3],['스트레이트진',3]],k:['롱스커트','티어드 스커트'],s:[['lf',2],[true,2]],h:['','버킷','비니','방울 털모자']}],
  ANI=['공룡','꿀벌','딸기','사자','거북','펭귄'];
 /* 상황: 장소 이름, 계절, 이웃 정보창 말 */const OCC={
  '물':{re:/워터파크|물놀이|파라솔|노천탕|해수욕/,sea:[1],say:'물놀이 중'},'운동':{re:/체육관|농구장|테니스장|운동장|야구장|종합경기장|배드민턴/,say:'운동하는 중'},'놀이공원':{re:/^놀이공원|대관람차/,sea:[0,2,3],say:'놀이공원 구경 중'},
  '한옥':{re:/고궁|산사|사찰|대웅전|한옥|석탑/,sea:[0,2,3],say:'고즈넉하게 산책 중'},'항구':{re:/여객선터미널|등대|부두|마리나/,sea:[0,1,2],say:'바다 구경 중'},'잔치':{re:/^호텔|컨벤션|리조트 본관|웨딩/,say:'잔치 구경 중'},'성탄':{re:/성탄|축제광장/,sea:[3],say:'성탄 구경 중'},'밤':{say:'자기 전 산책 중'}};
 const ok=p=>!!(p&&p.cz&&CHR&&PPL&&!p.me&&!p.monk&&!p.cl&&!p.cz.hold&&!/^(환자복|신부복|수녀복|승복)$/.test(p.cz.one||'')&&p!==(typeof heroP==='function'?heroP():null));
 const idOf=p=>p.nb&&p.nb.id!==undefined?'n'+p.nb.id:p._fi||(p._fi='p'+PPL.P.indexOf(p));
 const key=p=>{const id=idOf(p);if(p._fw!==id){p._fw=id;p._fwk=5+2.5*pRnd(cur()+'|wk|'+id)();}
  return (window.__RESORT?4:ENV.sea||0)+'|'+((ENV.day||0)-(ENV.t<p._fwk?1:0))+'|'+id+'|'+(p.sex||'')+(p.oc?'|'+p.oc:'');};
 const gen=(k,p)=>{const[s_,day,id,sx,oc]=k.split('|'),rs=s_==='4',sea=rs?1:+s_,S=pRnd(cur()+'|sty|'+id),R=pRnd(cur()+'|wear|'+k),f=sx==='f',UI=CHR.UI,
   st=wp(S,[[0,.34],[1,.24],[2,.14],[3,.28]]),sS=[S(),S(),S(),S()],z=CHR.rand(R,f);for(let i=0;i<3;i++)R();
  Object.assign(z,{one:'',tx:'',bx:'',hat:'없음',outer:'없음',vest:'없음',tie:'없음',nk:'없음',bk:'',ap:'',hd:'',band:'없음',eye:'',hold:'',sx,shoe:true});z.c.tuck=0;z.c.hart='없음';z.c.art='없음';z.c.pat='무지';
  const has=n=>!!(CHR.n1&&CHR.n1.one&&CHR.n1.one[n]),hat=(n,c)=>{if(!n)return;z.hat=n;z.c.hat=c;},shoe=(n,c)=>{z.shoe=n;z.c.shoe=c;},one=(n,o,a)=>{const K=Object.keys(ONEC[n]);a=a||pk(R,K);z.one=n;z.c.one={a,b:ONEC[n][a],...o};return a;},hx=(D,t,n,a,o)=>{const q=ONEC[D[n][0]];a=near(Object.keys(q),a);z[t]=n;z.c[t+'o']={a,b:q[a],...o};};
  /* 안경은 늘 쓰는 이웃만 */if(sS[0]<.15){const e=sS[1]<.5?'뿔테 안경':'동글 안경',C=Object.keys(EYC[e]),a=C[Math.floor(sS[2]*C.length)];z.eye=e;z.c.eye={a,l:EYC[e][a]||''};}
  const sun=()=>{const e=pk(R,['선글라스','까만 선글라스']),a=Object.keys(EYC[e])[0];z.eye=e;z.c.eye={a,l:EYC[e][a]||''};};
  /* ---- 상황 옷: 언제나 머리부터 발끝까지 한 벌 ---- */
  if(oc){const r=R();
   if(oc==='물'){if(r<.45){const n=f&&R()<.45&&has('프릴수영복')?'프릴수영복':'래시가드';one(n,n==='래시가드'?{v:pk(R,['긴팔','반팔']),p:pk(R,SWPS)}:{});shoe('sl','#f2f0ea');if(R()<.3)sun();}
     else{one('하와이안',{v:f&&R()<.55?'원피스':'셔츠',p:pk(R,['열대잎','히비스커스','야자잎'])});shoe('sd','#8a5a3c');const q=R();if(q<.4)hat('밀짚모자','#c9b79a');else if(q<.6)sun();else if(q<.8){z.nk='꽃목걸이';z.c.lei={a:pk(R,Object.keys(LEIC))};}}}
   else if(oc==='운동'){if(r<.15&&has('태권도복')){one('태권도복',{v:pk(R,['검은 띠','빨간 띠','파란 띠','노란 띠','흰 띠'])});shoe(true,'#f2f0ea');}else{one('트레이닝복',{v:sea===1?'반바지':'긴바지',p:R()<.6?'배색':'단색'});shoe('ss','#f2f0ea');}}
   else if(oc==='놀이공원'){one(pk(R,ANI.filter(a=>has(a+'잠옷')))+'잠옷',{});shoe(true,'#f2f0ea');z.eye='';}
   else if(oc==='한옥'){one('한복',{v:f?'치마저고리':R()<.6?'바지저고리':'누비 배자',p:R()<.25?'색동':'끝동'});shoe(f?'ks':'gs',f?'#4f9a8c':'#f4f1ea');if(!f&&R()<.5)hat('갓','#26262c');else if(f&&sea===3)hat('조바위','#25222b');}
   else if(oc==='항구'){const a=one('마린복',{v:f?'치마':'바지',p:sea===1?'반팔':'긴팔'});shoe(f?'mj':true,f?'#1c1c1e':'#f2f0ea');if(R()<.6)hat('마린 모자',a);}
   else if(oc==='잔치'){if(f){CHR.setTop(z,sea===1?'반팔셔츠':'셔츠');z.c.body='#fbfaf5';z.c.bodyM='단색';CHR.setBot(z,'롱스커트');CHR.botCol(z.c,near(CHR.botCols(z.c),pk(R,['#26324a','#7a2e35','#2b2d33'])));z.c.tuck=1;z.tie='나비넥타이';tieCol(z,near(TIER,String(z.c.pant)));shoe('mj','#1c1c1e');}else{one('연미복',{});shoe('db','#1c1c1e');if(R()<.5)hat(R()<.5?'톱햇':'볼러햇','#26262c');}}
   else if(oc==='성탄'){const a=one('산타',{v:f?'원피스':'코트'},pk(R,['#c4262b','#c4262b','#c4262b','#2f7a4c']));hat('산타 모자',a);shoe('bt','#2b2b30');}
   else if(oc==='밤'){if(r<.35)one(pk(R,ANI.filter(a=>has(a+'잠옷')))+'잠옷',{});else{const a=one('파자마',{v:pk(R,['별','구름','달'])});if(R()<.5)hat('수면 모자',a);}shoe('sl','#f2f0ea');z.eye='';}
   return z;}
  /* ---- 평상복 ---- */
  const D=ST[st],P=pk(R,PAL),sk=f&&D.k.length&&R()<.5;
  /* 한 장으로 입는 날 */if(f&&(st===1||st===3)&&sea!==3&&has('멜빵원피스')&&R()<.16){one('멜빵원피스',{v:sea===1?'반팔':'긴팔'});shoe('lf','#6b3f24');if(R()<.25)hat('베레모','#8a5a3c');return z;}
  /* 트레이닝복은 평상복이기도 하다(사용자 2027-01-02): 위아래 한 벌로. 운동 취향은 자주, 편한·포근 취향은 가끔 */if(st!==1&&has('트레이닝복')&&R()<(st===2?.6:st===0?.2:.1)){one('트레이닝복',{v:sea===1?'반바지':'긴바지',p:R()<.6?'배색':'단색'},near(Object.keys(ONEC['트레이닝복']),pk(R,[P[0],P[1],P[2],P[3]])));shoe(R()<.6?'ss':'ch','#f2f0ea');if(sea===3){z.outer=R()<.6?'숏패딩':'롱패딩';pdCol(z,near(PDR,P[2]),'무광','누빔');}else if(R()<.25)hat('볼캡',near(HATR,P[3]));return z;}
  let o='없음';const po=[.45,0,.55,.9][sea];if(R()<po&&D.o[sea].length){let L=D.o[sea];if(sk)L=L.filter(q=>!/트렌치|떡볶이|롱패딩/.test(q[0]));if(L.length){o=wp(R,L);z.outer=o;OUTF[o][0](z,near(OUTF[o][1],P[2]));if(/패딩/.test(o))pdCol(z,null,'무광','누빔');}}
  const t=wp(R,D.t[sea].filter(q=>CHR.TOPS.includes(q[0])));CHR.setTop(z,t);z.c.art='없음';z.c.pat='무지';z.c.bodyM='단색';z.c.body=near(TOPR[t]||UI.TOP_COLS,P[0]);
  const b=sk?pk(R,D.k.filter(k=>o==='없음'||o==='가디건'||!/롱|티어드/.test(k)).concat(D.k.some(k=>!/롱|티어드/.test(k))||o==='없음'||o==='가디건'?[]:['테니스 스커트'])):sea===1&&st!==1&&R()<.6?'반바지':wp(R,o==='데님'?[['카고 바지',2],['슬랙스',1]]/* 위아래 청은 피한다 */:D.b);
  CHR.setBot(z,b);CHR.botCol(z.c,near(CHR.botCols(z.c),P[1]));if(sk&&sea===3)z.c.skt='op';
  let busy=b==='체크 스커트'?1:0;/* 무늬는 한 벌에 하나 */
  /* 멜빵바지: 흰 티나 줄무늬 티 위에만 */if(!sk&&o==='없음'&&(st===0||st===3)&&sea!==3&&/^(긴|반)팔티$/.test(t)&&R()<.28){hx(CHR.HBX,'bx','멜빵바지',pk(R,['#5a7fae','#34486b','#e9e2d2']));z.c.body='#f4f4f2';if(R()<.5){z.c.pat='줄무늬';z.c.acc='#26324a';}busy=1;}
  if(!busy){const r=R();if(/^(긴|반)팔티$/.test(t)){if(r<.22){z.c.pat='줄무늬';z.c.acc=/^#[def]/.test(z.c.body)?'#26324a':'#efe6d2';}else if(r<.5&&o==='없음'){const A=CHR.PK.prints.filter(n=>n!=='문자'&&!(CHR.PK.printHide||[]).includes(n));z.c.art=pk(R,A);z.c.ppos=R()<.5?'오른쪽 가슴':'앞 가운데';z.c.psz=z.c.ppos==='앞 가운데'?1:.7;z.c.pcol=/^#[def]/.test(z.c.body)?P[3]:'#f4f1ea';}}
   else if(/^(니트|목폴라|반팔니트)$/.test(t)&&o==='없음'){if(r<.16&&sea===3){z.c.pat='눈꽃';z.c.body=near(NORC,P[3]);z.c.acc='#f5e9d8';busy=2;}else if(r<.34){z.c.pat='줄무늬';z.c.acc=/^#[def]/.test(z.c.body)?'#26324a':'#efe6d2';}}}
  /* 단정: 조끼나 넥타이 하나만 */
  if(st===1&&/셔츠/.test(t)&&!sk||st===1&&t==='셔츠'){z.c.tuck=R()<.7?1:0;const r=R();if(o==='없음'&&sea!==1&&r<.35&&t==='셔츠'){z.vest='니트조끼';z.c.vknit=near(VKNC,P[3]);}else if(!sk&&r<.55){z.c.tuck=1;z.tie='넥타이';tieCol(z,near(TIER,P[3]),pk(R,['단색','사선 줄']));}}
  /* 신발 */
  const SW=D.s.slice();if(f&&(st===1||st===3))SW.push(['mj',2]);if(sea===1&&st===0)SW.push(['sd',2]);if(sea===3&&st!==2&&st!==1)SW.push(['bt',3]);const w=wp(R,SW);shoe(w,w===true||w==='ss'||w==='ch'?P[5]:w==='sd'?'#8a5a3c':w==='mj'?(R()<.6?'#1c1c1e':P[4]):P[4]);
  /* 눈에 띄는 것은 하나: 목도리나 모자나 머리띠 */
  const h=R(),hn=D.h[sea];
  if(sea===3&&h<.28&&t!=='후드티'&&!/^(롱패딩|떡볶이)$/.test(o)&&z.vest==='없음'){const a=near(Object.keys(MUFC),P[3]);z.nk='털목도리';z.c.muf={a,b:MUFC[a]};}
  else if(hn&&h<(sS[3]<.3?.75:.42)&&h>.28&&!(busy===2&&hn==='방울 털모자'))hat(hn,hn==='방울 털모자'?near(['#b5453b','#3d5078','#4a7257','#8a5a3c'],P[3]):o!=='없음'&&/^#[2-4]/.test(P[3])?P[3]:near(HATR,P[3]));
  else if(f&&st!==2&&h>.86){if(h>.93){z.band='머리띠';z.c.band=near(BDC,P[3]);}else{const a=Object.keys(HDC['꽃핀'])[3]||Object.keys(HDC['꽃핀'])[0];z.hd='꽃핀';z.c.hd={a,b:HDC['꽃핀'][a]};}}
  return z;};
 /* ---- 나들이: 쉬는 이웃이 하루에 한 번 그 장소로 걸어가 놀다 온다 ---- */
 let ZL=null,ZT=-99,ZM='';const zones=()=>{if(ZL&&UT.value-ZT<25&&ZM===cur())return ZL;if(ZM!==cur())BAD.clear();ZT=UT.value;ZM=cur();const L=[],add=(k,x0,z0,x1,z1)=>L.push({k,x0,z0,x1,z1,cx:(x0+x1)/2,cz:(z0+z1)/2});
  for(const b of (ED.big||[])){const e=window.__O.BIG[b[0]];if(!e)continue;for(const k in OCC)if(OCC[k].re&&OCC[k].re.test(e[0]))add(k,b[1]-1,b[2]-1,b[1]+b[3]+1,b[2]+b[4]+1);}
  const SD=window.__SAND,B=[];if(SD&&W.riv)for(let z=2;z<N-2;z++)for(let x=2;x<N-2;x++){if(!SD[z*N+x]||!pWalk(x,z)||B.some(q=>Math.abs(q[0]-x)+Math.abs(q[1]-z)<7))continue;let w=0;for(let d=-5;d<=5&&!w;d++)for(let e=-5;e<=5&&!w;e++)if(W.riv(x+e,z+d))w=1;if(w&&B.length<16){B.push([x,z]);add('물',x-2,z-2,x+3,z+3);}}
  const xt=window.__O.PN?window.__O.PN.findIndex(e=>e[1]==='xmasTree')+7:0;if(xt>6&&GS.prop)for(let i=0;i<N*N;i++){const q=GS.prop[i];if(q&&((q&15)|((q>>7)<<4))===xt)add('성탄',i%N-3,((i/N)|0)-3,i%N+4,((i/N)|0)+4);}
  return ZL=L;};
 /* 한곳에 몰리지 않게: 같은 상황은 이만큼만 */const CAP={'물':6,'운동':4,'놀이공원':4,'한옥':4,'항구':2,'잔치':3,'성탄':4};
 const inZ=(q,p,m=0)=>p.px>q.x0-m&&p.px<q.x1+m&&p.pz>q.z0-m&&p.pz<q.z1+m;
 /* 걸어서 가장 가까운 곳까지(절벽 밑 물가처럼 못 가는 곳은 저절로 빠진다). 한 번 훑어 여러 곳을 같이 본다 — goPath와 같은 걸음 */
 /* 길찾기는 갈 수 있다는데 소품이 꽉 차 발 디딜 자리가 없는 칸: 막혀 보고 알게 되면 모두가 돌아간다 */const BAD=new Map(),bad=j=>BAD.get(j)>UT.value;
 const goAny=(p,A)=>{const G=new Map();for(const z of A)for(let y=Math.max(1,Math.ceil(z.z0+.9));y<Math.min(N-1,z.z1-1);y++)for(let x=Math.max(1,Math.ceil(z.x0+.9));x<Math.min(N-1,z.x1-1);x++)if(pWalk(x,y))G.set(y*N+x,z);if(!G.size)return null;const s0=p.z*N+p.x,V=new Map([[s0,-1]]),q=[s0];for(let h=0;h<q.length&&q.length<6000;h++){const i=q[h],x=i%N,z=(i/N)|0,t=G.get(i);if(t&&i!==s0){const P=[];for(let j=i;j!==s0;j=V.get(j))P.push(j);return{z:t,p:P.reverse(),b:[x,z]};}for(const[dx,dz]of DIRS){let nx=x+dx,nz=z+dz;if(!(pWalk(nx,nz)&&canStep(x,z,nx,nz))){const c=pCross({x,z},dx,dz);if(!c)continue;nx=x+(c+1)*dx;nz=z+(c+1)*dz;}const j=nz*N+nx;if(!V.has(j)&&!bad(j)){V.set(j,i);q.push(j);}}}return null;};
 const done=p=>{if(p.og&&p.og.st===2)p.leash=null;if(p.og)p.og.st=3;};
 const set=(p,k)=>{if((p.oc||'')===k)return;p.oc=k;if(k&&p.b15&&p.b15.g.visible)emo(p,'♪',1.2);};
 const tick=p=>{if((p.ogT||0)>UT.value)return;p.ogT=UT.value+.5+.4*(p.r||0);const d=p.dly;if(!d||!d.on||!ok(p)||p===CTL)return;const T=ENV.t,dy=ENV.day||0,q=p.og;
  /* 떠났으면 평상복으로 */if(p.oc){if(p.oc==='밤'){if(p.hid||T<d.bed-1.2&&T>4)set(p,'');}else if(!q||q.st===3&&(p.hid||!inZ(q.z,p,1)))set(p,'');}
  if(p.dl!=='out'){if(q&&q.st<3)done(p);return;}
  if(!p.oc&&T>d.bed-1&&Math.hypot(p.px-d.home[0]-.5,p.pz-d.home[1]-.5)<5&&(!q||q.st===0||q.st===3)&&pRnd(cur()+'|pj|'+idOf(p))()<.3){set(p,'밤');return;}
  if(!q||q.dy!==dy||q.m!==cur()||q.s!==(window.__RESORT?4:ENV.sea||0)){if(q&&q.st===2)done(p);const sea=window.__RESORT?1:ENV.sea||0,R=pRnd(cur()+'|og|'+idOf(p)+'|'+dy+'|'+sea),g=p.og={dy,m:cur(),s:window.__RESORT?4:sea,st:3,z:null};
   if(R()<(window.__RESORT?.7:.5)){const C=zones().filter(c=>(!OCC[c.k].sea||OCC[c.k].sea.includes(sea))&&Math.hypot(c.cx-d.home[0],c.cz-d.home[1])<30),K=[...new Set(C.map(c=>c.k))];const K2=K.filter(k=>PPL.P.filter(o=>o!==p&&o.og&&o.og.dy===dy&&o.og.st<3&&o.og.z&&o.og.z.k===k).length<CAP[k]);if(K2.length){const k=pk(R,K2),A=C.filter(c=>c.k===k).sort((a,b)=>Math.hypot(a.cx-d.home[0],a.cz-d.home[1])-Math.hypot(b.cx-d.home[0],b.cz-d.home[1]));g.A=A.length>4?A.filter(()=>R()<.6):A;if(!g.A.length)g.A=A;g.z=g.A[0];g.alt=C.filter(c=>c.k!==k&&K2.includes(c.k));g.t0=d.work?d.off+.2:Math.max(d.wake+.5,9.5+R()*4);g.t1=Math.min(d.bed-.6,g.t0+3.5+R()*1.5);g.st=0;if(g.t1-g.t0<1)g.st=3;}}return;}
  if(q.st===3)return;if(T>=q.t1){done(p);return;}
  if(ENV.wx==='rain'&&q.z.k!=='잔치'){done(p);return;}
  if(q.st===0){if(T<q.t0||p.path||p.fol||p.qu||p.trip||p.sit>=0||p.hl||p.wait>3)return;if(q.A.some(a=>inZ(a,p))){q.z=q.A.find(a=>inZ(a,p));q.st=2;}else{const P=goAny(p,q.A);if(!P){if(q.alt.length){q.A=q.alt;q.alt=[];}else q.st=3;return;}q.z=P.z;p.path=P.p;p.goal=null;p.pw=0;q.st=1;q.b=P.b;q.n=0;}}
  if(q.st===1){if(p.q&&p.q.length)return;if(inZ(q.z,p)){q.st=2;}else if(!p.trip&&!p.qu&&!(p.sit>=0)&&(!p.path||(p.pw||0)>=3)){const j=p.path&&p.path[0];if(j!==undefined&&j!==null){if(Math.abs(j%N-p.x)+Math.abs(((j/N)|0)-p.z)!==1)return;/* 건널목 앞에서 차를 기다리는 중 *//* 먼저 건물 사이 좁은 틈을 촘촘한 길로 비켜 가 본다 */for(const e of[1,0]){const c=p.path[e];if(c===undefined||e&&Math.abs(c%N-j%N)+Math.abs(((c/N)|0)-((j/N)|0))!==1)continue;FPT=0;const L=finePath(p.px,p.pz,c%N+.5,((c/N)|0)+.5);if(L&&L.length>1){p.path.splice(0,e+1);p.pw=0;p.wait=0;p.cw=-1;p.q=L.slice(1);[p.tx,p.tz]=p.q.shift();return;}}BAD.set(j,UT.value+60);}if(++q.n>30){p.path=null;q.st=3;return;}let P=goAny(p,[q.z]);if(!P){/* 막힌 줄 알았던 칸이 길목이면 다시 그리로 */BAD.clear();P=goAny(p,[q.z]);}if(!P){p.path=null;q.st=3;return;}p.path=P.p;p.goal=null;p.pw=0;p.wait=0;return;}}
  if(q.st===2){if(!p.leash)p.leash=[q.z.cx,q.z.cz,Math.max(2,Math.min(q.z.x1-q.z.x0,q.z.z1-q.z.z0)/2)];set(p,q.z.k);}};
 return{ok,key,gen,zones,tick,OCC,say:p=>p.oc&&OCC[p.oc]?OCC[p.oc].say:p.og&&p.og.st===1?'나들이 가는 중':'',of:p=>{const k=key(p);if(p._fk!==k||!p._fz){p._fk=k;p._fz=gen(k,p);}return p._fz;}};
})();
