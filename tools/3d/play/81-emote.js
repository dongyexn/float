/* ---- 동작·감정과 숫자키(2026-12-28 사용자: "3번이 나을듯"): 숫자키 1~0은 창을 열지 않아도 바로 나가고, 무엇이 나갈지는 F 창에서 끌어다 놓아 고른다.
   동작은 몸으로 하고(ACTS), 감정은 얼굴과 머리 위 그림으로 한다 — 걷거나 앉은 채로도 된다. 고른 것은 UIP.em에 적는다(섬과 상관없이 이 기기 하나) ---- */
/* n 이름, f 표정(face.js FX), s 목소리, d 그림: [길, 색, 굵기(없으면 채움)], r 가까운 이웃의 반응 [그림이나 말, 표정] */
const EMG={
 joy:{n:'웃음',f:'활짝',s:'하하하',r:['@joy','활짝'],d:[['M12 2.500a9.500 9.500 0 1 0 0 19 9.500 9.500 0 0 0 0-19z','#F6C65B'],['M6.800 10.300q1.700-2.300 3.400 0M13.800 10.300q1.700-2.300 3.400 0','#5E4030',1.7],['M7.200 13.500h9.600c-.3 3-2.200 4.900-4.800 4.900s-4.500-1.900-4.800-4.900z','#A6483A']]},
 love:{n:'하트',f:'반함',s:'좋아해',r:['@love','부끄러움'],d:[['M12 21C5 16 2.500 12.500 2.500 8.900A4.900 4.900 0 0 1 12 7.100a4.900 4.900 0 0 1 9.500 1.800c0 3.600-2.500 7.100-9.500 12.100z','#E46A82'],['M5.800 9.300q.1-2.300 2.100-2.700','#FFFFFF',1.7]]},
 wow:{n:'놀람',f:'깜짝',s:'어!',r:['@wow','놀람'],d:[['M12 3v10.500','#F0913A',4.4],['M12 20v.01','#F0913A',5],['M5 5l1.500 2.500M19 5l-1.500 2.500M3.500 11.500H6M20.500 11.500H18','#F0913A',1.8]]},
 mad:{n:'화남',f:'버럭',s:'흥',r:['!','놀람'],d:[['M9.500 3.500v3.200a2.800 2.800 0 0 1-2.800 2.800H3.500M14.500 3.500v3.200a2.800 2.800 0 0 0 2.800 2.800h3.200M9.500 20.500v-3.200a2.800 2.800 0 0 0-2.800-2.800H3.500M14.500 20.500v-3.200a2.800 2.800 0 0 1 2.800-2.800h3.200','#D8503C',3]]},
 sad:{n:'슬픔',f:'울음',s:'훌쩍',r:['괜찮아?','슬픔'],d:[['M9 5.500c3.200 4 5.500 6.700 5.500 9.700a5.500 5.500 0 0 1-11 0c0-3 2.300-5.700 5.500-9.700z','#5FA9DC'],['M18 2.500c1.800 2.300 3 3.800 3 5.500a3 3 0 0 1-6 0c0-1.700 1.200-3.200 3-5.500z','#5FA9DC'],['M6.300 15.300q.2 2.200 2.200 2.800','#FFFFFF',1.6]]},
 zz:{n:'졸림',f:'하품',s:'하암',r:['@zz','하품'],d:[['M3.500 10.500h8.500l-8.500 10h8.500','#7F78C8',3],['M14.500 3.500h6l-6 7h6','#7F78C8',2.5]]}};
const EMSVG=k=>'<svg class="g" viewBox="0 0 24 24" aria-hidden="true">'+EMG[k].d.map(([d,c,w])=>w?'<path d="'+d+'" fill="none" stroke="'+c+'" stroke-width="'+w+'"/>':'<path d="'+d+'" fill="'+c+'" stroke="none"/>').join('')+'</svg>';
/* 말풍선 안에 그리기(emoTex가 부른다) */const emDraw=(g,k,x,y,s)=>{g.save();g.translate(x-s/2,y-s/2);g.scale(s/24,s/24);g.lineCap=g.lineJoin='round';for(const [d,c,w] of EMG[k].d){const p=new Path2D(d);if(w){g.strokeStyle=c;g.lineWidth=w;g.stroke(p);}else{g.fillStyle=c;g.fill(p);}}g.restore();};
const EMA=[...ACTO,...Object.keys(EMG),'um'],EMD=['hi','joy','love','cheer','dance','wow','sad','mad','sit','um'];
const emOk=k=>EMA.includes(k),emSlot=()=>{if(!Array.isArray(UIP.em)||UIP.em.length!==10||!UIP.em.every(emOk))UIP.em=EMD.slice();return UIP.em;};
const emNm=k=>k==='um'?(CTL&&umNeed(CTL)?'우산 접기':'우산 펴기'):(ACTS[k]||EMG[k]).n,emIc=k=>EMG[k]?EMSVG(k):'<svg viewBox="0 0 24 24" aria-hidden="true">'+ACTI[k]+'</svg>';
/* 하나 하기 */const emGo=k=>{const p=CTL;if(!p||!emOk(k))return;if(k==='um')ctlUm();else if(ACTS[k])ctlEm(k);else emFeel(p,k);};
/* 숫자키: n 0~9(0 글쇠가 9) */const emKey=n=>emGo(emSlot()[n]);
const emShow=(p,k,s,f,d)=>{emo(p,k,d);if(s)try{voxSay(p,s);}catch(_){}p.fe={k:f,t:UT.value+d,hi:1};need=true;};
const emFeel=(p,k)=>{const G=EMG[k];actBar(false);emShow(p,'@'+k,G.s,G.f,2.6);
 if(!p.hl&&!p.clb&&!p.sw&&!(p.jy>.02)&&p.sit<0&&!(p.mv>.1)&&T3.on&&T3.m!==3){p.fcT=Math.atan2(Math.cos(T3.a),Math.sin(T3.a));p.bkf=true;}/* 서 있으면 얼굴이 보이게 돌아선다 */
 /* 가까운 이웃 둘까지 알아본다 */const L=PPL.P.filter(o=>o!==p&&!o.hid&&!o.held&&!o.czf&&!(o.away>0)&&!o.em&&!(o.wv>0)&&!EMT.get(o)&&Math.hypot(o.px-p.px,o.pz-p.pz)<1.6).sort((a,b)=>Math.hypot(a.px-p.px,a.pz-p.pz)-Math.hypot(b.px-p.px,b.pz-p.pz)).slice(0,2);
 for(const o of L){if(o.sit<0&&!o.cart){o.hd=Math.atan2(p.px-o.px,p.pz-o.pz);o.wait=Math.max(o.wait||0,2.6);o.mv=0;}setTimeout(()=>{if(CTL!==p||o.hid||o.em)return;const [b,f]=G.r;emShow(o,b,b[0]==='@'?EMG[b.slice(1)].s:'',f,2.2);if((k==='love'||k==='joy')&&!(UT.value-(o.emA||-99)<60)){o.emA=UT.value;affAdd(p,o,4);}},450+Math.random()*500);}};
/* F 창: 위는 할 수 있는 것 전부(누르면 한다), 아래는 숫자키 열 칸(끌어다 놓아 바꾼다). 폰은 글쇠가 없어 위만 */
const emOpen=()=>{const S=emSlot(),b=document.createElement('div');b.id='actb';b.className='em';b.setAttribute('role','toolbar');b.setAttribute('aria-label','동작과 감정');
 const g=document.createElement('div');g.className='all';const it=(k,n)=>{const x=document.createElement('button');x.type='button';x.dataset.k=k;if(n!==undefined)x.dataset.n=n;x.setAttribute('aria-label',(n!==undefined?'숫자 '+(n+1)%10+' ':'')+emNm(k));x.innerHTML=emIc(k)+(n===undefined?'<span>'+emNm(k)+'</span>':'<kbd>'+(n+1)%10+'</kbd>');return x;};
 for(const k of EMA)g.appendChild(it(k));b.appendChild(g);let r=null;const row=()=>r.replaceChildren(...S.map((k,n)=>it(k,n)));
 if(!TOUCH){r=document.createElement('div');r.className='sl';row();b.appendChild(r);const h=document.createElement('p');h.textContent='끌어서 숫자에 놓기';b.appendChild(h);}
 let D=null;const end=()=>{if(D&&D.o)D.o.remove();b.classList.remove('dr');r&&r.querySelectorAll('.to').forEach(e=>e.classList.remove('to'));D=null;},at=e=>{const q=document.elementFromPoint(e.clientX,e.clientY),w=q&&q.closest&&q.closest('#actb .sl button');return w||null;};
 b.addEventListener('pointerdown',e=>{const x=e.target.closest('button');if(!x||e.button)return;e.stopPropagation();D={k:x.dataset.k,n:x.dataset.n===undefined?-1:+x.dataset.n,x:e.clientX,y:e.clientY,o:null};});
 b._mv=e=>{if(!D||!r)return;if(!D.o){if(Math.hypot(e.clientX-D.x,e.clientY-D.y)<6)return;D.o=document.createElement('div');D.o.id='emgh';D.o.innerHTML=emIc(D.k);document.body.appendChild(D.o);b.classList.add('dr');}D.o.style.left=e.clientX+'px';D.o.style.top=e.clientY+'px';const w=at(e);r.querySelectorAll('.to').forEach(q=>q!==w&&q.classList.remove('to'));if(w)w.classList.add('to');};
 b._up=e=>{if(!D)return;const d=D,w=d.o&&at(e);if(!d.o){end();const x=e.target.closest&&e.target.closest('#actb button');if(x&&x.dataset.k===d.k){actBar(false);emGo(d.k);}return;}end();if(!w)return;const n=+w.dataset.n,o=d.n>=0?d.n:S.indexOf(d.k);if(o===n)return;/* 이미 다른 칸에 있으면 서로 바꾼다 */if(o>=0)S[o]=S[n];S[n]=d.k;saveUI();SND.ui('tap');row();};
 addEventListener('pointermove',b._mv);addEventListener('pointerup',b._up);b._ca=end;addEventListener('pointercancel',end);
 /* 글쇠로 초점을 옮겨 Enter */b.addEventListener('click',e=>{e.stopPropagation();if(e.detail===0){const x=e.target.closest('button');if(x){const k=x.dataset.k;actBar(false);emGo(k);}}});
 document.body.appendChild(b);plUnlock();};
const emShut=b=>{if(!b._mv)return;b._ca();removeEventListener('pointermove',b._mv);removeEventListener('pointerup',b._up);removeEventListener('pointercancel',b._ca);};
/* 바깥을 누르면 닫는다 */addEventListener('pointerdown',e=>{const b=$('actb');if(b&&b.classList.contains('em')&&!b.contains(e.target)&&!(e.target.closest&&e.target.closest('[data-k=em]')))actBar(false);},true);
