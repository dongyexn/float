/* ---- 배경음(2026-12-13 새로): 모동숲풍 곡을 파일로 끊김 없이 반복. 게임에 방해되지 않게 — 효과음 대역을 비워 만든 곡, 효과음이 날 때 살짝 낮춤, 3분쯤 듣고 잠깐 쉼, 화면을 떠나면 멈춤.
   2026-12-14: 밤(19~6시)엔 밤 편곡(ns, 같은 길이·같은 반복 구간)으로 같은 자리에서 4초 겹치며 바꾸고, 비·눈 오는 날엔 먹먹하게(저역통과) ---- */
const BGM=(()=>{
 /* 파일: 인트로(처음 한 번) + 반복 구간 ls~le초. mp3 앞 지연이 있어도 구간 길이가 같아 이음매가 맞는다. le는 반올림하지 말고 마디 수로 적는다 — 0.01초로 끊었더니 가을 1ms·여름 3ms 어긋나 이음매가 튀었다(2026-12-22) */
 const TR=[{n:'떠다니는 구름 사이로',src:'bgm/main.mp3',ns:'bgm/main_night.mp3',ls:23.25,le:93.25},{n:'꽃의 행진',sea:0,src:'bgm/spring.mp3',ns:'bgm/spring_night.mp3',ls:24.5833,le:24.5833+224/3},{n:'별하늘밤',sea:1,src:'bgm/summer.mp3',ns:'bgm/summer_night.mp3',ls:29.92,le:29.92+280/3},{n:'트렌치코트',sea:2,src:'bgm/autumn.mp3',ns:'bgm/autumn_night.mp3',ls:28.51,le:28.51+6720/76},{n:'눈 오는 밤',sea:3,src:'bgm/winter.mp3',ns:'bgm/winter_night.mp3',ls:20.39,le:80.39}];/* 메인 테마 + 계절 곡(sea=계절 번호). 2026-12-23: 새로 다듬은 판은 피아노가 깨져 들려 사용자가 되돌림 — 원래 파일 그대로 */
 const FI=3,XF=4,XS=6;/* 낮↔밤 4초 겹침, 계절이 바뀌면 6초 겹쳐 다음 계절 곡으로(2026-12-20: 쉬는 구간 없이 계속 반복 — 쉼이 끊김처럼 들렸다) */
 let ac=null,out=null,duck=null,wxf=null,inr=false,cur=-1,on=true/* shuf = 계절 따라 재생(2026-12-20: 랜덤 대신) *//* 2026-12-20: 처음 연 브라우저도 첫 손짓에 배경음을 튼다(저장된 켬·끔이 있으면 그대로) */,shuf=true/* 기본 랜덤 재생(2026-12-20) */,vol=.5,P=null,buf={},tm=null,gen=0,wxNow='',room=null;
 try{const o=JSON.parse(localStorage.getItem('isle3d-bgm')||'null');if(o){cur=o.t>=0&&o.t<TR.length?o.t:-1;vol=typeof o.v==='number'?o.v:.5;on=!!o.on;shuf=o.r2?!!o.s:true;/* 예전 저장(r2 없음)은 랜덤 재생으로 한 번 바꾼다 */}}catch(_){}
 const sv=()=>{try{localStorage.setItem('isle3d-bgm',JSON.stringify({t:cur,v:vol,on,s:shuf,r2:1}));}catch(_){}};
 let dk=1;const lv=()=>vol*vol*dk*dk;/* 0.5 → -12dB: 효과음보다 한 발 뒤 */
 const seaNow=()=>{if(typeof ENV==='undefined')return 0;return window.__RESORT?(ENV.seaR??1):(ENV.sea||0);},seaK=()=>{const j=TR.findIndex(t=>t.sea===seaNow());return j>=0?j:0;};
 const isNight=()=>{const h=typeof ENV!=='undefined'?+ENV.t:13;return h<6||h>=19;};
 const init=()=>{if(ac)return;const A=window.AudioContext||window.webkitAudioContext;if(!A)return;ac=new A();out=ac.createGain();out.gain.value=0;wxf=ac.createBiquadFilter();wxf.type='lowpass';wxf.frequency.value=20000;wxf.Q.value=.5;duck=ac.createGain();room=ac.createGain();out.connect(wxf);wxf.connect(room);room.connect(duck);duck.connect(ac.destination);
  /* 전화·알림·다른 앱이 소리를 가져가면 아이폰은 'interrupted'로 멈춘 채 둔다 — 다음 손짓에 다시 켠다(2026-12-22) */{const up=()=>{if(on&&!document.hidden&&ac.state!=='running')ac.resume().catch(()=>{});};addEventListener('pointerup',up,true);addEventListener('touchend',up,true);addEventListener('keydown',up,true);}
  document.addEventListener('visibilitychange',()=>{if(!ac)return;if(document.hidden)ac.suspend();else if(on)ac.resume();});setInterval(poll,2000);};
 const load=u=>buf[u]||(buf[u]=fetch(u+'?v=3'/* 곡 길이가 바뀌면 올린다 — 브라우저에 남은 옛 곡이 새 반복 지점과 섞이지 않게 */).then(r=>{if(!r.ok)throw 0;return r.arrayBuffer();}).then(d=>new Promise((ok,no)=>ac.decodeAudioData(d,ok,no))).catch(e=>{delete buf[u];throw e;}));
 /* 풀어 둔 곡 하나가 30~45MB — 지금 곡(낮·밤)만 남기고 버린다(2026-12-22). 안 버리면 사계절을 돌고 나면 400MB가 쌓여 폰 브라우저가 꺼질 수 있다. 다시 필요하면 브라우저 저장본에서 읽는다 */const trim=T=>{for(const u in buf)if(u!==T.src&&u!==T.ns)delete buf[u];};
 const ramp=(v,s)=>{const t=ac.currentTime;out.gain.cancelScheduledValues(t);out.gain.setValueAtTime(out.gain.value,t);out.gain.linearRampToValueAtTime(v,t+s);};
 /* 소리 하나 = 소스 + 자기 음량(낮↔밤 겹칠 때 서로 반대로 움직임) */
 const play1=(T,u,b,off,fade)=>{const s=ac.createBufferSource(),g=ac.createGain();s.buffer=b;s.loop=true;s.loopStart=T.ls;s.loopEnd=T.le;s.connect(g);g.connect(out);const t0=ac.currentTime+.05;g.gain.setValueAtTime(fade?0:1,t0);if(fade)g.gain.linearRampToValueAtTime(1,t0+fade);s.start(t0,off);return {s,g,t0,off,T,u};};
 const posOf=p=>{let x=p.off+(ac.currentTime-p.t0);if(x>p.T.le)x=p.T.ls+((x-p.T.ls)%(p.T.le-p.T.ls));return Math.max(0,x);};
 const drop=(p,s)=>{if(!p)return;const t=ac.currentTime;p.g.gain.cancelScheduledValues(t);p.g.gain.setValueAtTime(p.g.gain.value,t);p.g.gain.linearRampToValueAtTime(0,t+s);try{p.s.stop(t+s+.05);}catch(_){}};
 const kill=(s=0)=>{clearTimeout(tm);tm=null;drop(P,s);P=null;};
 /* 계절 곡을 듣다가 한 바퀴(3분+쉼) 끝났을 때 계절이 바뀌어 있으면 그 계절 곡으로 */
 const nextK=k=>{if(TR[k].sea==null||typeof ENV==='undefined')return k;const j=TR.findIndex(t=>t.sea===(ENV.sea||0));return j>=0?j:k;};
 const startT=k=>{init();if(!ac)return;ac.resume();cur=k;const g=++gen;kill(out.gain.value>.001?1:0);
  const T=TR[k],u=isNight()&&T.ns?T.ns:T.src;
  load(u).then(b=>{if(g!==gen||!on)return;P=play1(T,u,b,0,FI);trim(T);ramp(lv(),.3);/* 새 곡은 자기 음량으로 차오르고 옛 곡은 자기 음량으로 빠진다 — 이미 풀어 둔 곡을 다시 틀 때 뚝 끊기던 것(2026-12-22) */
  }).catch(()=>{setTimeout(()=>{if(g===gen&&on&&!P)startT(k);},8000);/* 받기에 실패하면 8초 뒤 다시 */});};
 /* 실내(내 집)에선 음악이 벽 너머처럼 살짝 먹먹하고 조금 작게(2026-12-23) */const wxSet=s=>{const t=ac.currentTime;wxf.frequency.setTargetAtTime(Math.min(inr?1700:20000,wxNow==='rain'?1100:wxNow==='snow'?2200:20000),t,s);room.gain.setTargetAtTime(inr?.8:1,t,s);};
 /* 2초마다: 날씨(비 1.1kHz·눈 2.2kHz 저역통과) · 낮↔밤 편곡 바꾸기 */
 function poll(){if(!ac)return;const w=typeof ENV!=='undefined'?ENV.wx:'clear';if(w!==wxNow){wxNow=w;wxSet(1.2);}
  if(on&&shuf&&P&&!P.busy&&P.T.sea!=null&&P.T.sea!==seaNow()){const k=seaK();if(TR[k]!==P.T){P.busy=1;const g=gen,old=P,T=TR[k],u=isNight()&&T.ns?T.ns:T.src;load(u).then(b=>{if(g!==gen||P!==old)return;cur=k;sv();P=play1(T,u,b,0,XS);drop(old,XS);trim(T);try{window.__BGMSYNC&&window.__BGMSYNC();}catch(_){}}).catch(()=>{old.busy=0;});return;}}/* 계절이 지나면 다음 계절 곡으로 천천히 겹쳐 바꾼다 */
  if(!on||!P||!P.T.ns)return;const want=isNight()?P.T.ns:P.T.src;if(want===P.u||P.busy)return;P.busy=1;const g=gen,old=P;
  load(want).then(b=>{if(g!==gen||P!==old)return;P=play1(old.T,want,b,posOf(old)+.05/* play1이 .05초 뒤에 시작 */,XF);drop(old,XF);}).catch(()=>{old.busy=0;});}
 window.__BGMPOS=()=>P?{u:P.u,pos:+posOf(P).toFixed(2)}:null;
 /* 효과음이 나면 0.6초 동안 살짝(-3dB) 낮췄다 돌아온다 */
 window.__BGMD=(hold=.12)=>{if(!ac||!on||!duck)return;const t=ac.currentTime;duck.gain.cancelScheduledValues(t);duck.gain.setValueAtTime(duck.gain.value,t);duck.gain.linearRampToValueAtTime(.7,t+.03);duck.gain.setTargetAtTime(1,t+.03+hold,.25);};
 return {TR,get indoor(){return inr;},room(v){v=!!v;if(v===inr)return;inr=v;if(ac)wxSet(.18);},get cur(){return cur;},get on(){return on;},get vol(){return vol;},get shuf(){return shuf;},
  duck(v){dk=v;if(ac&&on&&P){const t=ac.currentTime;out.gain.cancelScheduledValues(t);out.gain.setTargetAtTime(lv(),t,.5);}}/* 내 집 피아노를 치는 동안 배경음을 낮춘다 */,play(k){on=true;startT(k);sv();},stop(){on=false;gen++;if(ac){ramp(0,1.5);kill(1.5);}sv();},
  setShuf(v){shuf=v;sv();},rand(){this.play(seaK());},wake(){if(!ac)return false;if(ac.state!=='running')ac.resume().catch(()=>{});return ac.state==='running';},resume(){this.play(shuf?seaK():(cur>=0?cur:0));},
  setVol(v){vol=v;if(ac&&on&&P){const t=ac.currentTime;out.gain.cancelScheduledValues(t);out.gain.setTargetAtTime(lv(),t,.1);}sv();}};})();
/* ---- 환경음 = 빗소리 하나(2026-12-19 사용자: 나머지는 산만). 비 올 때 화면을 당겨야(줌 30→8) 아주 작게 차오른다. 음량은 설정의 환경음(UIP.amb).
   2026-12-22: 꺼 둔 새·매미·물체 소리 코드를 걷어 냈다(쓰지 않는 칸 훑기가 1초에 네 번 돌고, 소리 장치와 4.5초 울림을 늘 켜 두고 있었다). 효과음과 같은 소리 장치를 쓰고, 비가 올 때만 만든다 ---- */
const AMB=(()=>{const LP=6;let L=null,bf=null,ld=0,acc=0,q=0;
 const lv=()=>{const v=typeof UIP.amb==='number'?UIP.amb:.5;return v*v*1.6;},want=()=>{if(ENV.wx!=='rain')return 0;const z=Math.max(0,Math.min(1,(30-V.k)/22));return z*z*.09*lv()*(BGM.indoor?.5:1);};
 const tick=dt=>{acc+=dt;if(acc<.25)return;acc=0;const g=document.hidden?0:want();if(!L&&g<.0005)return;const a=SND.ac;if(!a||a.state!=='running')return;
  if(!bf){if(!ld){ld=1;fetch('amb/rainl.mp3').then(r=>r.arrayBuffer()).then(d=>new Promise((ok,no)=>a.decodeAudioData(d,ok,no))).then(b=>{bf=b;}).catch(()=>{setTimeout(()=>{ld=0;},15000);});}return;}
  if(!L){const s=a.createBufferSource(),v=a.createGain();s.buffer=bf;s.loop=true;s.loopStart=LP;s.loopEnd=2*LP;v.gain.value=0;s.connect(v);v.connect(a.destination);s.start(0,LP+Math.random()*LP);L={s,v};q=0;}
  L.v.gain.setTargetAtTime(g,a.currentTime,.5);q=g<.0005?q+1:0;if(q>20){try{L.s.stop();}catch(_){}L.v.disconnect();L=null;}};
 /* 화면을 떠나면 바로 멈춘다(그리기가 서면 tick도 서므로 여기서) */document.addEventListener('visibilitychange',()=>{if(document.hidden&&L){try{L.s.stop();}catch(_){}L.v.disconnect();L=null;}});
 window.__AMBT=tick;return window.__AMB={state:()=>L?+L.v.gain.value.toFixed(4):null,want};})();
{const L=$('blist'),syncBgm=()=>{for(const b of L.children)b.setAttribute('aria-pressed',BGM.on&&+b.dataset.k===BGM.cur?'true':'false');const p=$('bplay');p.setAttribute('aria-pressed',BGM.on?'true':'false');p.querySelector('svg').innerHTML=BGM.on?'<path d="M9 5v14"/><path d="M15 5v14"/>':'<path d="M7 4.5v15l12-7.5z"/>';p.title=p.ariaLabel=BGM.on?'멈춤':'재생';$('bvol').value=BGM.vol;$('bgmb').classList.toggle('playing',BGM.on);const sh=$('bshuf');if(sh)sh.setAttribute('aria-pressed',BGM.shuf?'true':'false');};window.__BGMSYNC=()=>syncBgm();
 BGM.TR.forEach((t,k)=>{const b=document.createElement('button');b.textContent=t.n;b.dataset.k=k;b.onclick=()=>{if(BGM.on&&BGM.cur===k)BGM.stop();else{BGM.setShuf(false);BGM.play(k);}/* 곡을 직접 고르면 그 곡을 계속 반복 */syncBgm();};L.appendChild(b);});
 {const sh=$('bshuf');if(sh)sh.onclick=()=>{const v=!BGM.shuf;BGM.setShuf(v);if(v&&!BGM.on)BGM.rand();else if(v)BGM.rand();syncBgm();msg(v?'계절 따라 재생':'계절 따라 재생 끔',1000);};}
 $('bplay').onclick=()=>{if(BGM.on)BGM.stop();else BGM.resume();syncBgm();};$('bvol').oninput=e=>BGM.setVol(+e.target.value);
 $('nbb').onclick=()=>{if($('nb').hidden){piClose();panelOpen('nb');nbDraw();if(!NB.iv)NB.iv=setInterval(()=>{if($('nb').hidden){clearInterval(NB.iv);NB.iv=0;}else if(!window.__SCR)nbDraw();},2500);}else panelClose('nb');};$('bgmb').onclick=()=>{if($('bgm').hidden){syncBgm();panelOpen('bgm');}else panelClose('bgm');};
/* 설정: 효과음 음량·끄기, 커서 크기(마우스가 있고 커서 모듈이 실려 있을 때만) */
const syncSet=()=>{$('sfxv').value=UIP.sfx;$('bgv').value=BGM.vol;$('bgm2').setAttribute('aria-pressed',BGM.on?'false':'true');$('ambv').value=typeof UIP.amb==='number'?UIP.amb:.5;$('ambm').setAttribute('aria-pressed',UIP.ambOff?'true':'false');$('msv').value=UIP.ms||1;$('minv').setAttribute('aria-pressed',UIP.inv?'true':'false');$('acl').setAttribute('aria-pressed',UIP.acl===false?'false':'true');$('sfxm').setAttribute('aria-pressed',UIP.mute?'true':'false');$('voxv').value=UIP.vox;$('voxm').setAttribute('aria-pressed',UIP.voxOff?'true':'false');$('curr').hidden=!(FC&&matchMedia('(pointer:fine)').matches);for(const b of document.querySelectorAll('#set [data-cs]'))b.setAttribute('aria-pressed',+b.dataset.cs===([1,1.25,1.5].includes(UIP.cur)?UIP.cur:1.25)?'true':'false');for(const b of document.querySelectorAll('#set [data-q]'))b.setAttribute('aria-pressed',b.dataset.q===(QL[UIP.q]?UIP.q:'auto')?'true':'false');};
$('setb').onclick=()=>{if($('set').hidden){syncSet();panelOpen('set');}else panelClose('set');};
$('msv').oninput=e=>{UIP.ms=+e.target.value;saveUI();};$('minv').onclick=()=>{UIP.inv=!UIP.inv;saveUI();syncSet();};$('acl').onclick=()=>{UIP.acl=UIP.acl===false;saveUI();syncSet();};/* 조작 설정(2026-12-12): 시점 감도·상하 반전·자동 오르기 */
$('sfxv').oninput=e=>{UIP.sfx=+e.target.value;if(UIP.sfx>0)UIP.mute=false;saveUI();syncSet();};$('sfxv').onchange=()=>{if(SND)SND.ui('tap');};
$('sfxm').onclick=()=>{UIP.mute=!UIP.mute;saveUI();syncSet();};
$('voxv').oninput=e=>{UIP.vox=+e.target.value;if(UIP.vox>0)UIP.voxOff=false;saveUI();syncSet();};$('voxv').onchange=()=>{if(SND)SND.vox('안녕!',{seed:'set',ty:'round',f0:320,rate:1.15,span:3});};$('voxm').onclick=()=>{UIP.voxOff=!UIP.voxOff;saveUI();syncSet();};
/* 설정에서 배경음·환경음도 따로(2026-12-19). 배경음 음량은 배경음 판과 같은 값, 끄기 단추는 재생·멈춤. 환경음 끄기는 음량을 기억해 둔 채 0으로 */
$('bgv').oninput=e=>{BGM.setVol(+e.target.value);const b=$('bvol');if(b)b.value=BGM.vol;};$('bgm2').onclick=()=>{$('bplay').click();syncSet();};
$('ambv').oninput=e=>{UIP.amb=+e.target.value;if(UIP.amb>0)UIP.ambOff=false;UIP.ambSave=UIP.amb;saveUI();syncSet();};$('ambm').onclick=()=>{UIP.ambOff=!UIP.ambOff;if(UIP.ambOff){UIP.ambSave=UIP.amb??.5;UIP.amb=0;}else UIP.amb=UIP.ambSave||.5;saveUI();syncSet();};
