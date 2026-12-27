/* ---- 동작·감정과 숫자키(2026-12-28 사용자: "3번이 나을듯"): 숫자키 1~0은 창을 열지 않아도 바로 나가고, 무엇이 나갈지는 F 창에서 끌어다 놓아 고른다.
   동작은 몸으로 하고(ACTS), 감정은 얼굴과 머리 위 그림으로 한다 — 걷거나 앉은 채로도 된다. 고른 것은 UIP.em에 적는다(섬과 상관없이 이 기기 하나) ---- */
/* n 이름, f 표정(face.js FX), s 목소리, d 그림: [길, 색, 굵기(없으면 채움)], r 가까운 이웃의 반응 [그림이나 말, 표정] */
const EMG={
 joy:{n:'웃음',f:'활짝',s:'하하하',r:['@joy','활짝'],d:[['M9.500 4.500c.9 5 2.500 6.600 7.500 7.500-5 .9-6.600 2.500-7.500 7.500-.9-5-2.500-6.600-7.500-7.500 5-.9 6.600-2.500 7.500-7.500z','#F2B33D'],['M18.700 2.500c.5 2.600 1.300 3.400 3.900 3.900-2.600.5-3.400 1.300-3.900 3.900-.5-2.600-1.300-3.400-3.900-3.900 2.600-.5 3.400-1.300 3.900-3.900z','#F2B33D'],['M18.500 16.200c.4 1.900 1 2.500 2.900 2.900-1.900.4-2.500 1-2.900 2.900-.4-1.900-1-2.500-2.900-2.900 1.900-.4 2.500-1 2.900-2.900z','#F2B33D']]},
 love:{n:'하트',f:'반함',s:'좋아해',r:['@love','부끄러움'],d:[['M12 21C5 16 2.500 12.500 2.500 8.900A4.900 4.900 0 0 1 12 7.100a4.900 4.900 0 0 1 9.500 1.800c0 3.600-2.500 7.100-9.500 12.100z','#E46A82'],['M5.800 9.300q.1-2.300 2.100-2.700','#FFFFFF',1.7]]},
 wow:{n:'놀람',f:'깜짝',s:'어!',r:['@wow','놀람'],d:[['M12 3v10.500','#F0913A',4.4],['M12 20v.01','#F0913A',5],['M5 5l1.500 2.500M19 5l-1.500 2.500M3.500 11.500H6M20.500 11.500H18','#F0913A',1.8]]},
 mad:{n:'화남',f:'버럭',s:'흥',r:['!','놀람'],d:[['M9.500 3.500v3.200a2.800 2.800 0 0 1-2.800 2.800H3.500M14.500 3.500v3.200a2.800 2.800 0 0 0 2.800 2.800h3.200M9.500 20.500v-3.200a2.800 2.800 0 0 0-2.800-2.800H3.500M14.500 20.500v-3.200a2.800 2.800 0 0 1 2.800-2.800h3.200','#D8503C',3]]},
 sad:{n:'슬픔',f:'울음',s:'훌쩍',r:['괜찮아?','슬픔'],d:[['M9 5.500c3.200 4 5.500 6.700 5.500 9.700a5.500 5.500 0 0 1-11 0c0-3 2.300-5.700 5.500-9.700z','#5FA9DC'],['M18 2.500c1.800 2.300 3 3.800 3 5.500a3 3 0 0 1-6 0c0-1.700 1.200-3.200 3-5.500z','#5FA9DC'],['M6.300 15.300q.2 2.200 2.200 2.800','#FFFFFF',1.6]]},
 zz:{n:'졸림',f:'하품',s:'하암',r:['@zz','하품'],d:[['M3.500 10.500h8.500l-8.500 10h8.500','#7F78C8',3],['M14.500 3.500h6l-6 7h6','#7F78C8',2.5]]}};
/* 동작·감정 그림(2026-12-28 사용자: "일관성 있는 스타일로 전부"): 머리 큰 작은 사람 하나가 모든 것을 연기한다. 칠만 쓰고 테두리선은 없다. 32칸 그림판.
   동작 = 온몸, 감정 = 얼굴 크게 + 오른쪽 위 표시(말풍선 그림과 같은 것) */
const EMI=(()=>{const SK='#F9D7B5',HR='#6A4937',TX='#5B4032',SH='#62AEDB',PT='#4C6C93',SW='#FFFFFF',
 P=(d,c,w)=>w?'<path d="'+d+'" fill="none" stroke="'+c+'" stroke-width="'+w+'"/>':'<path d="'+d+'" fill="'+c+'"/>',O=(x,y,r,c,o)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'"'+(o?' opacity="'+o+'"':'')+'/>',
 /* 머리: 반지름 10 기준으로 그려 줄인다. f 표정 */
 EY={dot:O(-3.9,1.6,1.5,TX)+O(3.9,1.6,1.5,TX),up:O(-2.6,.4,1.5,TX)+O(5,.4,1.5,TX),joy:P('M-6 2.200q2.100-3.200 4.200 0M1.800 2.200q2.100-3.200 4.200 0',TX,1.7),nap:P('M-6 1.500q2.100 2.600 4.200 0M1.800 1.500q2.100 2.600 4.200 0',TX,1.7),love:'',wow:O(-4,1.2,2.9,'#FFF')+O(4,1.2,2.9,'#FFF')+O(-4,1.2,1.3,TX)+O(4,1.2,1.3,TX),mad:O(-3.8,2.4,1.5,TX)+O(3.8,2.4,1.5,TX)+P('M-6.600-1.700-2-.1M6.600-1.700 2-.1',TX,1.8),sad:O(-3.9,1.9,1.5,TX)+O(3.9,1.9,1.5,TX)+P('M-6.400-.3-2.600-1.900M6.400-.3 2.600-1.900',TX,1.4)},
 HT='M0 3.400C-2.700 1.500-3.500.3-3.500-1.100A1.900 1.900 0 0 1 0-1.900 1.900 1.900 0 0 1 3.500-1.100C3.500.3 2.700 1.500 0 3.400z',
 MO={s:P('M-1.900 5q1.900 1.800 3.800 0',TX,1.5),o:P('M-3 4.400h6c-.2 2.300-1.300 3.500-3 3.500s-2.800-1.200-3-3.500z','#A6483A'),w:'<ellipse cx="0" cy="6.300" rx="1.500" ry="1.900" fill="#A6483A"/>',m:P('M-2.200 6.600q2.200-2.200 4.400 0',TX,1.6),h:P('M-1.400 5.600h2.800',TX,1.5),y:'<ellipse cx="0" cy="6" rx="1.900" ry="2.300" fill="#A6483A"/>',c:P('M-2.600 5.300q1.300 1.500 2.600 0 1.300 1.500 2.600 0',TX,1.3)},
 H=(x,y,r,e,m,a,o)=>{o=o||{};return '<g transform="translate('+x+' '+y+') rotate('+(a||0)+') scale('+r/10+')">'+O(0,0,10,o.sk||SK)+O(-6.4,4.6,1.9,'#F29C93',o.bl||.55)+O(6.4,4.6,1.9,'#F29C93',o.bl||.55)+EY[e]+(e==='love'?'<g transform="translate(-4 1.200)">'+P(HT,'#E3607B')+'</g><g transform="translate(4 1.200)">'+P(HT,'#E3607B')+'</g>':'')+MO[m]+P('M-10.700 1.200C-11.600-6.600-6.600-11.200 0-11.200S11.600-6.600 10.700 1.200C10-1.600 8.400-3.600 6-4.500 3.400-2.500-2.800-2.300-6-4.300-8.400-3.300-10-1.600-10.700 1.200z',HR)+'</g>';},
 /* 팔·다리: 굵은 선 끝에 손 */A=(d,x,y)=>P(d,SH,3.2)+O(x,y,2.1,SK),L=d=>P(d,PT,3.4),B=(x,y,a)=>'<rect x="-4.500" y="-4.700" width="9" height="9.600" rx="3.800" fill="'+SH+'" transform="translate('+x+' '+y+') rotate('+(a||0)+')"/>',
 LG=L('M14.200 25v4M17.800 25v4'),
 /* 오른쪽 위 표시: 24칸 그림(EMG.d)을 줄여 */MK=(k,x,y,s)=>'<g transform="translate('+x+' '+y+') scale('+s/24+')">'+EMG[k].d.map(([d,c,w])=>P(d,c,w&&w*1.25)).join('')+'</g>',
 F=(k,e,m,o)=>H(14.6,18,11.6,e,m,o&&o.a,o)+MK(k,20.6,.6,11),
 G={
 hi:()=>LG+A('M12.600 20.500 9 24.500',8.6,25)+B(16,22)+P('M19.400 20.500 25 17.500V13',SH,3.2)+O(25,11.6,2.4,SK)+H(15,10.6,7.4,'joy','o',-6)+P('M28.300 8.200q1.500 1.900 1 4.300M22.900 7.200q.8-1.500 2.400-1.900','#F0A83C',1.5),
 bow:()=>L('M21.500 24v5M24.500 24v5')+B(19.6,20.6,-52)+A('M17.500 21.500 15.500 26',15.3,26.8)+H(11,15.2,7.4,'nap','s',-42),
 mz:()=>LG+B(16,22)+A('M12.300 20.500 10.500 24 14.300 23.600',14.7,23)+A('M19.700 20.500 21.500 24 17.700 23.600',17.3,23)+H(16,10.6,7.4,'joy','s')+P('M6.800 19.500 4.300 18M6 23.500H3M25.200 19.500l2.500-1.500M26 23.500h3','#F0A83C',1.7),
 cheer:()=>P('M2.800 13.500 1.300 14.800M2.200 3.800.9 2.600M29.200 13.500l1.500 1.300M29.800 3.800l1.300-1.200','#F0A83C',1.6)+L('M14 24.500 11.500 28.500M18 24.500l2.500 4')+A('M12.500 20 6.500 15.500 6 8.500',6,7)+A('M19.500 20l6-4.500.5-7',26,7)+B(16,21.500)+H(16,12,7.4,'joy','o'),
 dance:()=>L('M14.500 24.500 13.500 29M18.500 24 23 26.500')+A('M12.500 20.500 7 22.500 4.500 19',4.3,17.8)+A('M19.700 20 25 16.500 25.500 10.500',25.5,9)+B(16.2,21.8,10)+H(14.6,11,7.4,'joy','s',-10)+P('M29 3.500v5.200','#E3607B',1.6)+P('M29 3.500q-.2 0-.2-.1 2 .4 2 2.400','#E3607B',1.5)+O(28.1,9,1.6,'#E3607B'),
 shy:()=>LG+B(16,22.500)+H(16,11,7.4,'nap','c',5,{bl:1})+A('M12.300 21 8.500 19.500 10 15.600',10.3,15)+A('M19.700 21l3.800-1.500-1.500-3.900',21.900,15.6),
 think:()=>LG+B(16,22)+A('M12.600 20.500 9 23.500 12.500 25',12.8,25)+H(15,10.6,7.4,'up','h',6)+A('M19.700 21 22 23.500 18.500 19',18.2,18.2)+O(24.4,8.6,1.2,'#B9A78E')+O(27,5.200,1.600,'#B9A78E')+O(28.9,2.2,1.900,'#B9A78E'),
 shrug:()=>LG+A('M12.500 19.500 7.500 23 4 18.500',3.8,17.6)+A('M19.500 19.500l5 3.500 3.500-4.500',28.2,17.600)+B(16,22)+H(16,11.400,7.4,'up','h',12),
 sit:()=>'<rect x="4" y="28" width="24" height="2" rx="1" fill="#D9CBB0"/>'+A('M19.500 20.500 24.500 24.500',24.9,25.400)+B(18,22.200,8)+L('M16.500 25.700 7 26')+O(6,24.800,2,SW)+O(6,24.800,2,'#C9BBA2',.55)+A('M15.500 20.500 13 23.500',12.700,24)+H(17,10.8,7.4,'joy','s',4),
 joy:()=>F('joy','joy','o'),love:()=>F('love','love','o',{bl:.9}),wow:()=>F('wow','wow','w'),mad:()=>F('mad','mad','m',{sk:'#F6B7A0'}),
 sad:()=>F('sad','sad','m')+P('M9.200 22v5.500M20 22v5.500','#6FB6E6',2.2),zz:()=>F('zz','nap','y',{a:-7}),
 um:()=>LG+A('M12.600 21.500 9.500 24.500',9.300,25)+B(16,23)+P('M24 9v14','#8A6A50',1.5)+A('M19.700 21.500 23.600 21.800',24,21.500)+H(14.8,14.600,6.600,'joy','s')+P('M4.500 10.500C5 4 10.500.8 17 .8s11.500 3.200 12 9.700q-2-1.500-4.100 0-2-1.500-4.050 0-2-1.500-4.050 0-2-1.500-4.100 0-2-1.500-4.100 0-2-1.500-4.100 0z','#F6C65B')+P('M17 .8C13.500 3 12.500 6.500 12.700 10.400q2-1.400 4.100 0 2-1.400 4.050 0C21 6.500 20.500 3 17 .8z','#EDB13E'),
 walk:()=>L('M15 25 12.500 29M17.500 25 20 28.700')+A('M12.600 20.500 10.500 24.500',10.300,25)+B(16,22)+A('M19.400 20.500 22 24',22.300,24.500)+H(16,10.600,7.4,'dot','s'),
 run:()=>L('M15 24.500 9.500 26M18 24.500 21.500 25.500 21 29')+A('M12.600 20.500 8 21.500 8.500 17.500',8.600,16.800)+B(16.500,21.800,14)+A('M19.700 20.500 23.500 22.500 26.500 19.500',27,18.900)+H(18,10.600,7.4,'joy','o',8)+P('M3 12.500h4M2 17h3.500M4 21.500h2','#B9A78E',1.6),
 jump:()=>L('M14 23 11 25.500 12.500 28M18 23l3 2.500-1.500 2.500')+A('M12.500 18.500 7.500 16.500 6.500 12',6.400,11)+A('M19.500 18.500l5-2 1-4.500',25.600,11)+B(16,20)+H(16,9.600,7.4,'joy','o')+'<ellipse cx="16" cy="30.800" rx="6" ry="1" fill="#D9CBB0"/>'};
 return k=>'<svg class="g" viewBox="0 0 32 32" aria-hidden="true"><g stroke="none" stroke-linecap="round" stroke-linejoin="round">'+G[k]()+'</g></svg>';})();
/* 말풍선 안에 그리기(emoTex가 부른다) */const emDraw=(g,k,x,y,s)=>{g.save();g.translate(x-s/2,y-s/2);g.scale(s/24,s/24);g.lineCap=g.lineJoin='round';for(const [d,c,w] of EMG[k].d){const p=new Path2D(d);if(w){g.strokeStyle=c;g.lineWidth=w;g.stroke(p);}else{g.fillStyle=c;g.fill(p);}}g.restore();};
const EMA=[...ACTO,...Object.keys(EMG),'um'],EMD=['hi','joy','love','cheer','dance','wow','sad','mad','sit','um'];
const emOk=k=>EMA.includes(k),emSlot=()=>{if(!Array.isArray(UIP.em)||UIP.em.length!==10||!UIP.em.every(emOk))UIP.em=EMD.slice();return UIP.em;};
const emNm=k=>k==='um'?(CTL&&umNeed(CTL)?'우산 접기':'우산 펴기'):(ACTS[k]||EMG[k]).n,emIc=EMI;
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
