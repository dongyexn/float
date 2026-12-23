/* FLOAT UI — 하늘 수첩: 단추 그림 바꾸기, 음악을 설정 안으로, 시각 단추에 구름이 */
(()=>{const I=window.__NIC,$=i=>document.getElementById(i);
const ic=(k,a,b,x='')=>'<svg class="nic" viewBox="0 0 48 48" aria-hidden="true" style="--a:'+a+';--b:'+(b||a)+x+'">'+I[k]+'</svg>';
const NC={gift:['#D9553A','#F2B53A'],walk:['#2E7AA8','#6FB5DB'],cam:['#4C9BCB','#F2B53A'],chat:['#4C9BCB'],home:['#D9553A','#8A5A2C',';--w:#F3DDB5'],shirt:['#4C9BCB','#CDE6F4'],bye:['#8FC4E2'],back:['#75675A'],flower:['#F08FB0','#F6C644'],snack:['#C98B4F','#7A4E28'],goods:['#7DBB45','#5FA235'],pin:['#D9553A'],mail:['#D9553A','#C9B68C'],ok:['#5FA235']};window.__NI=k=>ic(k,...(NC[k]||['#75675A']));
const put=(id,h)=>{const b=$(id);if(!b)return;const s=b.querySelector('svg');if(s)s.outerHTML=h;else b.insertAdjacentHTML('afterbegin',h);};
put('hamb',ic('book','#4C9BCB','#2E7AA8'));put('undo',ic('undo','#5E5146'));put('redo',ic('redo','#5E5146'));put('rotv',ic('spin','#5E5146'));
put('nbb',ic('book','#4C9BCB','#2E7AA8'));put('islb',ic('isle','#6FAE3E','#B98350',';--w:#FBF7EC'));put('setb',ic('gear','#8A7A68',0,';--w:#FBF7EC'));
/* 음악: 설정의 배경음 줄 아래로(창 하나 줄이기). 소리 크기는 두 곳에 있던 것을 설정 쪽 하나로 */
{const set=$('set'),row=$('bgv').closest('.br'),bl=$('blist');row.append($('bplay'),$('bshuf'));row.after(bl);}
/* 날씨·계절 단추 */
const W={clear:['sun','#F0AE2E'],rain:['rain','#7FA9C4','#4C9BCB'],snow:['snow','#9DB9CB','#8FCBEA']},S=[['s0','#F08FB0','#F6C644'],['s1','#7DBB45','#5FA235'],['s2','#E58337'],['s3','#5FAFDA']];
document.querySelectorAll('#env [data-wx]').forEach(b=>{const s=b.querySelector('svg');if(s)s.outerHTML=ic(...W[b.dataset.wx]);});
document.querySelectorAll('#env [data-sea]').forEach(b=>{const s=b.querySelector('svg');if(s)s.outerHTML=ic(...S[+b.dataset.sea]);});
/* 구름이: 낮·밤·날씨가 얼굴에 드러난다 */
const eb=$('envb'),clk=document.createElement('span');clk.className='clk';clk.innerHTML='<small></small><b></b><em></em>';document.body.append(eb);/* 시계는 왼쪽 위, 오른쪽 단추 줄과 같은 높이(누르면 시간·날씨 창) */let last='';
const face=(n,wx)=>{const cl=n?['#8FA6C8','#DCE5F2']:wx==='rain'?['#8FAABD','#DDE6EC']:['#9CC7E0','#fff'],e=n?'<path d="M34 52q5 5 10 0M58 52q5 5 10 0" class="f"/>':wx==='clear'?'<circle cx="39" cy="51" r="4.500"/><circle cx="63" cy="51" r="4.500"/>':'<path d="M34 53q5-6 10 0M58 53q5-6 10 0" class="f"/>';
 return '<svg class="mas" viewBox="0 0 102 88" aria-hidden="true">'+(n?'<path d="M92 4a13 13 0 1 0 8 20 11 11 0 0 1-8-20z" fill="#F0C75A"/>':wx==='clear'?'<circle cx="80" cy="17" r="15" fill="#F6BE45"/>':'')+'<g fill="'+cl[0]+'" stroke="'+cl[0]+'" stroke-width="7"><circle cx="24" cy="54" r="20"/><circle cx="40" cy="34" r="22"/><circle cx="66" cy="36" r="19"/><circle cx="80" cy="56" r="18"/><rect x="18" y="42" width="66" height="32" rx="16"/></g><g fill="'+cl[1]+'"><circle cx="24" cy="54" r="20"/><circle cx="40" cy="34" r="22"/><circle cx="66" cy="36" r="19"/><circle cx="80" cy="56" r="18"/><rect x="18" y="42" width="66" height="32" rx="16"/></g><g fill="#4B4038">'+e.replace(/class="f"/g,'fill="none" stroke="#4B4038" stroke-width="4" stroke-linecap="round"')+'</g><path d="M46 58q5 6 10 0" fill="none" stroke="#4B4038" stroke-width="4" stroke-linecap="round"/><g fill="#F6A793"><ellipse cx="29" cy="60" rx="6" ry="4"/><ellipse cx="73" cy="60" rx="6" ry="4"/></g>'+(wx==='rain'?'<path d="M34 80l-3 8M52 80l-3 8M70 80l-3 8" stroke="#4C9BCB" stroke-width="5" stroke-linecap="round"/>':wx==='snow'?'<g fill="#7FC0E4"><circle cx="32" cy="84" r="4"/><circle cx="51" cy="86" r="4"/><circle cx="70" cy="84" r="4"/></g>':'')+'</svg>';};
eb.querySelector('svg').style.display='none';/* 게임이 해·달로 갈아 끼우는 원래 그림은 숨겨 두기만 한다 */eb.append(clk);
/* 3D 구름이: 게임이 뜨면 지금 상태의 36장을 조금씩 구워 두고 돌린다. 못 구우면 그림 얼굴 그대로 */
const M3={on:0,want:'',key:'',C:null,i:0,b:null,cache:new Map()},PX=192,RM=matchMedia('(prefers-reduced-motion:reduce)');
const m3cv=document.createElement('canvas');m3cv.width=m3cv.height=PX;m3cv.className='mas c3';m3cv.setAttribute('aria-hidden','true');const m3x=m3cv.getContext('2d');
const m3bake=()=>{const T=window.__T3&&window.__ready&&window.__T3();if(!T)return;if(!M3.C)M3.C=window.__CLD(T.THREE);const k=M3.want,n=M3.C.NF;
 if(!M3.b||M3.b.k!==k){const c=document.createElement('canvas');c.width=c.height=PX*6;M3.b={k,c,x:c.getContext('2d'),i:0};}
 const b=M3.b,rr=T.rr,z=rr.getSize(new T.THREE.Vector2()),w=z.x,h=z.y;rr.setSize(PX,PX,false);try{for(let q=0;q<4&&b.i<n;q++,b.i++){M3.C.draw(rr,k,b.i);b.x.drawImage(T.c,b.i%6*PX,(b.i/6|0)*PX);}}finally{rr.setSize(w,h,false);}
 if(b.i>=n){M3.cache.set(k,b.c);if(M3.cache.size>3)M3.cache.delete([...M3.cache.keys()].find(q=>q!==k));M3.b=null;}};
const m3tick=()=>{if(document.hidden||!M3.want||M3.off)return;try{if(M3.key!==M3.want){if(!M3.cache.has(M3.want))m3bake();if(M3.cache.has(M3.want)){M3.key=M3.want;if(!M3.on){M3.on=1;const o=eb.querySelector('.mas');if(o)o.remove();clk.before(m3cv);}m3draw();}}}catch(e){console.warn('구름이',e);M3.off=1;}
 if(M3.on&&!RM.matches&&eb.offsetParent!==undefined&&getComputedStyle(eb).display!=='none'){M3.i=(M3.i+1)%36;m3draw();}};
const m3draw=()=>{const c=M3.cache.get(M3.key);if(!c)return;m3x.clearRect(0,0,PX,PX);m3x.drawImage(c,M3.i%6*PX,(M3.i/6|0)*PX,PX,PX,0,0,PX,PX);};
setInterval(m3tick,85);window.__M3=M3;
eb.addEventListener('click',()=>{const o=eb.querySelector('.mas');if(o&&!RM.matches)o.animate([{transform:'none'},{transform:'scale(1.12,.84)',offset:.2},{transform:'translateY(-12px) scale(.94,1.1)',offset:.5},{transform:'scale(1.07,.92)',offset:.78},{transform:'none'}],{duration:460,easing:'ease-out'});});
const sync=()=>{const t=$('tlab').textContent,h=parseFloat($('tval').value),w=document.querySelector('#env [data-wx][aria-pressed="true"]'),wx=w?w.dataset.wx:'clear',n=h<5.5||h>=19.5,k=n+wx;if(k!==last){last=k;if(!M3.on){const o=eb.querySelector('.mas');if(o)o.remove();clk.insertAdjacentHTML('beforebegin',face(n,wx));}M3.want=(n?'1':'0')+wx;}{const H=+t.slice(0,2),se=document.querySelector('#env [data-sea][aria-pressed="true"]'),v=[H<12?'오전':'오후',(H%12||12)+t.slice(2),(se?se.title:'')+' · '+({clear:'맑음',rain:'비',snow:'눈'})[wx]];[...clk.children].forEach((e,i)=>{if(e.textContent!==v[i])e.textContent=v[i];});eb.setAttribute('aria-label','시간·날씨 '+v.join(' '));}document.body.classList.toggle('nt',n);};
new MutationObserver(sync).observe($('env'),{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:['aria-pressed']});sync();
/* 분류 탭 그림 */
const CI={'주거':['home','#D9553A','#8A5A2C',';--w:#F3DDB5'],'상업':['shop','#2F8F6B','#F2B53A',';--w:#F3DDB5'],'업무':['office','#4B7FC0','#F2B53A'],'공업':['fac','#8A7763','#F2B53A'],'기반시설':['bolt','#E3902E'],'공공':['flag','#3F86B8'],'교육·문화':['cap','#7A64B8','#F2B53A'],'여가':['ball','#D8557F','#F2B53A'],'교통':['bus','#2B8F88','#F2B53A'],'농촌':['sprout','#5E9130','#8DBB45']};
const cats=$('cats'),ci=()=>{for(const b of cats.querySelectorAll('.cscr>button')){const c=CI[b.textContent];if(c&&!b.querySelector('svg')){b.innerHTML=ic(...c)+'<span>'+b.textContent+'</span>';}}};new MutationObserver(ci).observe(cats,{childList:true});ci();
/* 화면이 크면 UI도 함께 커진다. 1280×800에서 1.14배가 기준(1.36은 컸고 1은 작았다) */
const zs=()=>{const w=innerWidth,h=innerHeight,ph=w<=600,z=ph?1:Math.max(1,Math.min(1.8,1.14*Math.min(w/1280,h/800)));window.__UZ=ph?1:z/1.14;document.documentElement.style.setProperty('--z',z.toFixed(3));};zs();addEventListener('resize',zs);
if(document.fonts){document.fonts.load('600 14px NSR','가');document.fonts.load('800 14px NSR','가');}
})();
