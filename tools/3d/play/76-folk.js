/* ---- 이웃의 옷장(2027-01-02 사용자): 이웃도 지금까지 만든 옷을 자유롭게 입는다. 아침마다(5시~7시 반, 저마다 다른 때) 계절에 맞는 새 차림으로 갈아입는다.
   차림은 섬·이웃 번호·날짜에서 바로 셈하므로 저장하지 않는다(같은 날 다시 들어와도 같은 옷). 저장된 코디(p.cz)는 그대로 두고 czEff가 이것을 먼저 본다.
   직업복(간호사복·경찰복·방화복·요리사복·멜빵복·어부복…)은 여기 넣지 않는다: 그 직업 이웃이 일할 때만 입는다(75-dress.js JUNI). 내 캐릭터·스님·신부·수녀·환자는 빠진다 ---- */
const FOLK=(()=>{
 const wp=(R,L)=>{let s=0;for(const q of L)s+=q[1];let r=R()*s;for(const q of L)if((r-=q[1])<0)return q[0];return L[L.length-1][0];},pk=(R,a)=>a[Math.floor(R()*a.length)],
  NEU=['#f4f4f2','#efe6d2','#2b2d33','#26324a','#9a9ea6'],SNK=['#f2f0ea','#f2f0ea','#2f3640','#4f78b0','#d8574a','#a3785a','#6b7078','#4f8a68'],SDR=['#1c1c1e','#3b2418','#6b3f24','#a8703f','#5a1f24','#1f2a3d'],ANI=['공룡','꿀벌','딸기','사자','거북','펭귄'],
  OUTF={'가디건':[cdCol,CDR],'후리스':[flCol,FLR],'바람막이':[wbCol,WBR],'트렌치':[trCol,TRR],'떡볶이':[dfCol,DFR],'바시티':[jkCol,JKR],'데님':[dnCol,DNR],'블레이저':[bzCol,BZR],'숏패딩':[pdCol,PDR],'롱패딩':[pdCol,PDR]},
  /* 취향: 0 편한 옷 · 1 단정 · 2 운동 · 3 포근 */
  OW={'0|0':[['데님',3],['바람막이',3],['가디건',1],['바시티',1]],'0|1':[['트렌치',3],['블레이저',3],['가디건',2]],'0|2':[['바람막이',4],['바시티',3]],'0|3':[['가디건',5],['데님',1]],
   '2|0':[['데님',3],['바시티',2],['후리스',2],['바람막이',1]],'2|1':[['트렌치',4],['블레이저',3],['가디건',2]],'2|2':[['바시티',3],['바람막이',3]],'2|3':[['가디건',3],['후리스',4]],
   '3|0':[['숏패딩',4],['후리스',2],['떡볶이',2],['롱패딩',1]],'3|1':[['떡볶이',4],['트렌치',2],['롱패딩',2],['블레이저',1]],'3|2':[['숏패딩',4],['롱패딩',3],['바시티',1]],'3|3':[['후리스',3],['떡볶이',3],['숏패딩',2]]},
  TW=[[['긴팔티',3],['셔츠',2],['맨투맨',2],['반팔티',2],['카라니트',1.2],['니트',1],['카라티',1],['후드티',1]],[['반팔티',5],['반팔셔츠',2],['카라티',2],['민소매',1.2],['반팔니트',1.2]],[['맨투맨',2.5],['니트',2],['셔츠',2],['긴팔티',2],['카라니트',1.5],['후드티',1.5],['목폴라',1.2]],[['니트',4],['목폴라',3],['맨투맨',2],['후드티',2],['카라니트',1],['셔츠',.7]]],
  TS=[{'맨투맨':1.5,'후드티':1.6},{'셔츠':2.6,'반팔셔츠':2.4,'카라니트':2,'카라티':1.6,'후드티':.1,'민소매':.1},{'맨투맨':1.8,'후드티':1.8,'셔츠':.15,'카라니트':.3},{'니트':2,'목폴라':1.5,'반팔니트':2.2,'카라니트':1.5}],
  BW=[[['스트레이트진',4],['카고 바지',2],['조거팬츠',1.5],['슬랙스',1]],[['슬랙스',4],['코듀로이 바지',1.5],['스트레이트진',1.2]],[['조거팬츠',3],['트레이닝팬츠',3],['스트레이트진',.6]],[['코듀로이 바지',3],['스트레이트진',2],['조거팬츠',1],['슬랙스',1]]];
 const ok=p=>!!(p&&p.cz&&CHR&&PPL&&!p.me&&!p.monk&&!p.cl&&!p.cz.hold&&!/^(환자복|신부복|수녀복|승복)$/.test(p.cz.one||'')&&p!==(typeof heroP==='function'?heroP():null));
 const key=p=>{const id=p.nb&&p.nb.id!==undefined?'n'+p.nb.id:p._fi||(p._fi='p'+PPL.P.indexOf(p));if(p._fw!==id){p._fw=id;p._fwk=5+2.5*pRnd((typeof META!=='undefined'&&META?META.cur:'')+'|wk|'+id)();}
  return (window.__RESORT?4:ENV.sea||0)+'|'+((ENV.day||0)-(ENV.t<p._fwk?1:0))+'|'+id+'|'+(p.sex||'');};
 const gen=(k,p)=>{const[s_,day,id,sx]=k.split('|'),rs=s_==='4',sea=rs?1:+s_,cur=typeof META!=='undefined'&&META?META.cur:'',S=pRnd(cur+'|sty|'+id),R=pRnd(cur+'|wear|'+k),f=sx==='f',UI=CHR.UI,
   st=wp(S,[[0,.34],[1,.22],[2,.16],[3,.28]]),sS=[S(),S(),S(),S()],z=CHR.rand(R,f);for(let i=0;i<3;i++)R();
  Object.assign(z,{one:'',tx:'',bx:'',hat:'없음',outer:'없음',vest:'없음',tie:'없음',nk:'없음',bk:'',ap:'',hd:'',band:'없음',eye:'',hold:'',sx,shoe:true});z.c.tuck=0;z.c.hart='없음';
  const has=n=>!!(CHR.n1&&CHR.n1.one&&CHR.n1.one[n]),hat=(n,c)=>{z.hat=n;z.c.hat=c||pk(R,HATR);},shoe=(n,c)=>{z.shoe=n;z.c.shoe=c;},one=(n,o)=>{const a=pk(R,Object.keys(ONEC[n]));z.one=n;z.c.one={a,b:ONEC[n][a],...o};},hx=(D,t,n,o)=>{const q=ONEC[D[n][0]],a=pk(R,Object.keys(q));z[t]=n;z.c[t+'o']={a,b:q[a],...o};},wr=()=>z.shoe===true||z.shoe==='ss'||z.shoe==='ch';
  /* 안경은 늘 쓰는 이웃만. 선글라스는 여름에 */
  if(sS[0]<.15||sea===1&&R()<.08){const e=sea===1&&(sS[0]>=.15||R()<.3)?pk(R,['선글라스','까만 선글라스',...(f?['캣아이 선글라스','하트 선글라스']:[])]):sS[1]<.45?'뿔테 안경':sS[1]<.85?'동글 안경':'투명테 안경',C=Object.keys(EYC[e]),a=C[Math.floor(sS[2]*C.length)];z.eye=e;z.c.eye={a,l:EYC[e][a]||''};}
  /* 한 벌로 입는 날 */
  const SETS=[['',82],['트레이닝복',st===2?10:2],...(f&&sea!==3?[['멜빵원피스',7]]:[]),...(sea!==3?[['마린복',2]]:[]),...(sea===1?[['하와이안',rs?9:6],['래시가드',rs?8:1],...(f?[['프릴수영복',rs?6:1]]:[])]:[['한복',2],['동물',2.5]]),...(sea===3?[['산타',4]]:[]),['태권도복',.8],['연미복',st===1?1.5:.3]].filter(q=>!q[0]||q[0]==='동물'||has(q[0]));
  const set=wp(R,SETS);
  if(set){const n=set==='동물'?pk(R,ANI.filter(a=>has(a+'잠옷')))+'잠옷':set;
   if(n==='하와이안'){one(n,{v:f&&R()<.55?'원피스':'셔츠',p:pk(R,['열대잎','히비스커스','야자잎'])});shoe(R()<.6?'sd':'sl',pk(R,['#8a5a3c','#26324a','#c9a27a']));if(R()<.5)hat('밀짚모자','#c9b79a');else if(R()<.3){z.nk='꽃목걸이';z.c.lei={a:pk(R,Object.keys(LEIC))};}}
   else if(n==='래시가드'||n==='프릴수영복'){one(n,n==='래시가드'?{v:pk(R,['긴팔','반팔']),p:pk(R,SWPS)}:{});shoe('sl',pk(R,['#26324a','#f2f0ea','#d8574a']));}
   else if(n==='한복'){one(n,{v:f?'치마저고리':R()<.5?'바지저고리':'누비 배자',p:R()<.3?'색동':'끝동'});shoe(f?'ks':'gs',f?'#4f9a8c':'#f4f1ea');if(!f&&R()<.4)hat('갓','#26262c');else if(f&&sea===3&&R()<.4)hat('조바위','#25222b');}
   else if(n==='산타'){one(n,{v:f&&R()<.6?'원피스':'코트'});hat('산타 모자',z.c.one.a==='#f1ece0'?'#c4262b':z.c.one.a);shoe('bt','#2b2b30');}
   else if(n==='트레이닝복'){one(n,{v:sea===1?'반바지':'긴바지',p:R()<.6?'배색':'단색'});shoe(pk(R,['ss','ch']),'#f2f0ea');if(sea===3){z.outer=pk(R,['숏패딩','롱패딩']);pdCol(z,pk(R,PDR));}else if(R()<.25)hat('볼캡');}
   else if(n==='마린복'){one(n,{v:f?'치마':'바지',p:sea===1?'반팔':'긴팔'});if(f)shoe('mj','#1c1c1e');else shoe(true,'#f2f0ea');if(R()<.5)hat('마린 모자',z.c.one.a);}
   else if(n==='멜빵원피스'){one(n,{v:sea===1?'반팔':'긴팔'});shoe(pk(R,sea===1?['sd','mj']:['mj','lf']),pk(R,['#6b3f24','#1c1c1e','#a8703f']));if(R()<.2)hat('베레모');}
   else if(n==='연미복'){one(n,{});shoe('db','#1c1c1e');hat(R()<.5?'톱햇':'볼러햇','#26262c');}
   else if(n==='태권도복'){one(n,{v:pk(R,['검은 띠','빨간 띠','파란 띠','노란 띠','흰 띠'])});shoe(true,'#f2f0ea');}
   else{one(n,{});shoe(true,'#f2f0ea');}
   return z;}
  /* 겉옷부터 정한다: 긴 코트에는 바지, 속에는 무난한 색 */
  const po=[.42,.03,.52,.88][sea];if(R()<po){const o=sea===1?'바람막이':wp(R,OW[sea+'|'+st]),q=OUTF[o];z.outer=o;q[0](z,pk(R,q[1]));if(/패딩/.test(o))pdCol(z,null,R()<.25?'유광':'무광',R()<.25?'민무늬':'누빔');}
  const ol=z.outer,LO=ol==='트렌치'||ol==='떡볶이'||ol==='롱패딩';
  /* 윗옷 */
  let t=wp(R,TW[sea].map(q=>[q[0],q[1]*(TS[st][q[0]]??1)]).filter(q=>CHR.TOPS.includes(q[0])));const art=z.c.art,pat=z.c.pat;CHR.setTop(z,t);
  z.c.body=ol!=='없음'&&R()<.65?pk(R,NEU):pk(R,TOPR[t]||UI.TOP_COLS);z.c.bodyM='단색';
  if(/^(반팔티|긴팔티|민소매|맨투맨|후드티)$/.test(t)){z.c.art=ol==='없음'?art:'없음';z.c.pat=/맨투맨|후드티/.test(t)?'무지':pat;}
  else if(/니트|목폴라/.test(t)){z.c.art='없음';z.c.pat='무지';const r=R();if(r<.14&&sea===3&&t!=='카라니트'){z.c.pat='눈꽃';z.c.body=pk(R,NORC);z.c.acc='#f5e9d8';}else if(r<.28){z.c.pat='줄무늬';z.c.acc=/^#[ef]/.test(z.c.body)?'#26324a':'#efe6d2';}}
  /* 아래옷 */
  const KS=UI.BOT_ITEMS.map(x=>x.k).filter(k=>/스커트/.test(k)),sk=f&&!LO&&R()<(st===2?.12:.46)&&KS.length;let b;
  if(sk)b=pk(R,ol!=='없음'&&ol!=='가디건'?KS.filter(k=>!/롱|티어드/.test(k)):KS);else b=wp(R,[...BW[st].map(q=>[q[0],q[1]*(sea===1?.55:1)]),...(sea===1?[['반바지',5]]:sea===0?[['반바지',.5]]:[])]);
  CHR.setBot(z,b);{const C=CHR.botCols(z.c),H={},D=C.filter(c=>{new THREE.Color(String(c).split('|')[0]).getHSL(H);return !(H.s>.3&&H.h>.68&&H.h<.88);});CHR.botCol(z.c,pk(R,D.length?D:C));}/* 쨍한 보라 바지는 뺀다 */
  if(sk&&sea===3)z.c.skt='op';
  /* 나눠 입는 한벌옷 */
  const r=R(),plain=ol==='없음';
  if(r<(st===2?.20:.05)&&sea!==1&&ol!=='떡볶이'&&ol!=='바람막이'&&!LO)hx(CHR.HTX,'tx','트레이닝 집업',{p:R()<.7?'배색':'단색'});
  else if(plain&&sea===1&&r<.16)hx(CHR.HTX,'tx','하와이안 셔츠',{p:pk(R,['열대잎','히비스커스','야자잎'])});
  else if(plain&&r<.20&&r>.16)hx(CHR.HTX,'tx','세일러 셔츠',{p:sea===1?'반팔':'긴팔'});
  else if(sea===3&&r>.20&&r<.25){z.outer='없음';hx(CHR.HTX,'tx',R()<.6?'산타 코트':'누비 배자');}
  const r2=R();
  if(!sk){if(st===2&&r2<.30)hx(CHR.HBX,'bx','트레이닝 바지',{v:sea===1?'반바지':'긴바지'});
   else if(plain&&!z.tx&&/맨투맨|후드티|^(긴|반)팔티/.test(t)&&r2>.96)hx(CHR.HBX,'bx','파자마 바지',{v:pk(R,['별','구름','달'])});
   else if(plain&&!z.tx&&CHR.BIBT[t]&&st!==1&&r2>.80)hx(CHR.HBX,'bx','멜빵바지');}
  else if(sea===1&&r2<.18)hx(CHR.HBX,'bx','꽃무늬 치마',{p:pk(R,['열대잎','히비스커스','야자잎'])});
  /* 조끼·넥타이·넣어 입기 */
  if(!z.tx&&!z.bx){if(plain&&sea!==1&&/^(셔츠|긴팔티)$/.test(t)&&R()<.35){z.vest='니트조끼';z.c.vknit=pk(R,VKNC);z.c.body=pk(R,['#f4f1ea','#a9c7e2','#efe6d2']);}
   if(/셔츠/.test(t)){z.c.tuck=R()<(st===1?.7:.35)&&!/조거|트레이닝/.test(z.bot)?1:0;if(st===1&&R()<.35){z.c.tuck=1;z.tie=R()<.85?'넥타이':'나비넥타이';tieCol(z,pk(R,TIER),pk(R,['단색','사선 줄','물방울']));}}}
  /* 신발 */
  const SW=[[[true,3],['ss',3],['ch',1]],[['lf',3],['db',2],...(f?[['mj',2],['bf',sea===3?0:1]]:[])],[['ss',2],['ch',3],[true,1]],[[true,2],['ss',1],['lf',1],...(f?[['mj',1]]:[])]][st].slice();if(sea===1&&st!==1)SW.push(['sd',2],['sl',1]);if(sea===3||sea===2&&st===3)SW.push(['bt',2.5]);
  let w=wp(R,SW);if(z.bx==='파자마 바지')w='sl';if(/트레이닝|조거/.test(z.bx+z.bot)&&!wrK(w))w='ss';shoe(w,w===true||w==='ss'||w==='ch'?pk(R,SNK):w==='lf'||w==='db'?pk(R,SDR):w==='mj'?pk(R,['#1c1c1e','#7a2e35','#6b3f24','#f2f0ea']):w==='bf'?pk(R,['#e9b8b8','#efe6d2','#2b2d33']):w==='bt'?pk(R,['#a8703f','#3b2418','#1c1c1e','#c9a27a']):pk(R,['#8a5a3c','#26324a','#c9a27a','#2b2d33']));
  /* 목·머리 */
  if(sea===3&&t!=='후드티'&&!/^(롱패딩|떡볶이|바람막이)$/.test(ol)&&z.tx!=='산타 코트'&&z.vest==='없음'&&R()<.38){const a=pk(R,Object.keys(MUFC));z.nk='털목도리';z.c.muf={a,b:MUFC[a]};}
  const h=R();
  if(z.tx==='산타 코트'&&h<.6)hat('산타 모자','#c4262b');
  else if(h<(sS[3]<.3?.62:.18)){const n=wp(R,sea===3?[['비니',4],['방울 털모자',3],['베레모',1.2],['볼캡',st===2?2:.5]]:sea===1?[['볼캡',3],['버킷',2.5],['밀짚모자',1.5]]:[['볼캡',3],['베레모',1.8],['버킷',1.5],['비니',sea===2?1.5:.4],['페도라',1],['볼러햇',st===1?.6:.05]]);hat(n,n==='방울 털모자'?pk(R,['#b5453b','#3d5078','#4a7257','#8a5a3c']):n==='밀짚모자'?'#c9b79a':0);}
  else if(sea!==1&&h>.975)hat(pk(R,Object.keys(RHH)),0),z.c.hat=pk(R,Object.keys(ONEC[RHH[z.hat]]));
  else if(f&&h>.86){if(h>.93){z.band='머리띠';z.c.band=pk(R,BDC);}else{const k=sea===0&&R()<.35?'화관':'꽃핀',a=pk(R,Object.keys(HDC[k]));z.hd=k;z.c.hd={a,b:HDC[k][a]};}}
  return z;};
 const wrK=w=>w===true||w==='ss'||w==='ch';
 return{ok,key,gen,of:p=>{const k=key(p);if(p._fk!==k||!p._fz){p._fk=k;p._fz=gen(k,p);}return p._fz;}};
})();
