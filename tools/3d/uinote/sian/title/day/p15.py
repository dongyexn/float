import re,json
R=json.load(open('/tmp/w/art10/r.json'));s=open('/tmp/w/proto9.html').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:90];s=s.replace(a,b) if n==0 else s.replace(a,b,n)
# 겹쳐 두고 시각에 따라 섞는 그림
rep("#s{position:absolute;left:0;top:0;transform-origin:0 0}","""#s{position:absolute;left:0;top:0;transform-origin:0 0}
/* 시각 네 단계를 겹친다: 낮이 바탕, 아침·저녁·밤을 위에 섞는다 */
.q{display:block;position:relative}.q img{position:absolute;inset:0;width:100%;height:100%}.q img:first-child{position:relative;height:auto}.q .t1{opacity:var(--w1)}.q .t2{opacity:var(--w2)}.q .t3{opacity:var(--w3)}.b .q{position:absolute}
.i13 img{opacity:0;visibility:hidden}.i13 img:first-child{position:relative}.amb{filter:var(--amb)}

.isb{animation:isb 7.6s ease-in-out infinite alternate}@keyframes isb{from{transform:translateY(-1.7%) rotate(-.45deg)}to{transform:translateY(1.9%) rotate(.45deg)}}.csb{animation:csb 9.2s ease-in-out -3s infinite alternate}@keyframes csb{from{transform:translate(-3%,7%)}to{transform:translate(3%,-7%)}}@media (prefers-reduced-motion:reduce){.isb,.csb{animation:none}}
#sky i{position:absolute;border-radius:50%;background:#fff;box-shadow:0 0 4px 1px rgba(220,230,255,.7);animation:tw var(--d) ease-in-out var(--l) infinite alternate}@keyframes tw{from{opacity:var(--a)}to{opacity:.12}}
#sky,#sky>div{position:absolute;inset:0}#sky .o{inset:auto;width:0;height:0}.o img{position:absolute;left:-66px;top:-66px;width:132px;}#su .ry{animation:ry 120s linear infinite}@keyframes ry{to{rotate:360deg}}#su b{position:absolute;width:76px;height:76px;left:-38px;top:-38px;border-radius:50%;background:radial-gradient(circle at 40% 36%,#4a5372,#2a3048);opacity:0}@media (max-height:480px){.o{zoom:.72}}#su::before{content:"";position:absolute;width:190px;height:190px;margin:-95px;border-radius:50%;background:radial-gradient(circle closest-side,rgba(255,236,190,.42) 20%,rgba(255,228,170,.16) 46%,rgba(255,222,165,0))}#mn::before{content:"";position:absolute;width:210px;height:210px;margin:-105px;border-radius:50%;background:radial-gradient(circle closest-side,rgba(206,216,250,.13) 20%,rgba(200,214,255,.045) 55%,rgba(200,214,255,0))}
[data-w="w"] .b .x{color:#74533E;text-shadow:0 .05em .02em rgba(255,250,238,.5)}[data-w="w"] .b .x svg{filter:drop-shadow(0 .05em .02em rgba(255,250,238,.5))}[data-f="1"] .mc,[data-f="0"] .mf{display:none}#pk span{align-self:center;padding:0 4px 0 9px}#pk input{width:110px;margin:0 6px;accent-color:#FFC83D}#pk output{min-width:3em;align-self:center;text-align:center}""")
rep(".i13 img{","@media (max-height:480px){#pk{transform:scale(.82);transform-origin:0 100%}}.i13 img{")
i=s.index('<div id="pk">');j=s.index('</div>',i)+6
s=s[:i]+'<div id="pk"><button data-w="s">팻말 1</button><button data-w="w">팻말 2</button><button data-k="s">일식 보기</button><button data-k="m">월식 보기</button><i></i><button data-v="1">빨리 보기</button><button data-v="0">게임 속도</button><input type="range" min="0" max="24" step=".05" value="10" aria-label="시각"><output>10:00</output></div>'+s[j:]
s=re.sub(r"LR=\{[^}]*\}","LR={a:%.4f,b:%.4f}"%(R['la'],R['lb']),s)
s=re.sub(r"AR=\{[^}]*\}","AR={city:%.4f,port:%.4f,resort:%.4f,farm:%.4f,flat:2.6}"%tuple(R[k] for k in('city','port','resort','farm')),s)
# 네 단계 그림
rep("const ic=k=>","let PV='s';for(const [n,k] of [['dawn','i03'],['day','i05'],['dusk','i09'],['night','i12']])A['city_'+n]=A[k];const q4=(k,st='',c='')=>`<span class=\"q ${c}\" style=\"${st}\">`+['day','dawn','dusk','night'].map((n,i)=>`<img ${i?`class=\"t${i}\"`:''} src=\"${A[k+'_'+n]}\">`).join('')+'</span>',i13=(st='')=>`<span class=\"q i13\" style=\"${st}\">`+T13.map((_,k)=>`<img src=\"${A['i'+String(k).padStart(2,'0')]}\">`).join('')+'</span>',T13=[0,5,5.7,6.5,8,10.5,13,15.5,17,17.9,18.7,19.6,21.5];const ic=k=>")
rep('<img src="${A[ST+im]}" style="left:${-W*P[0]}px;top:${-H*P[1]}px;width:${W}px;height:${H}px">','${q4(PV+im,`left:${-W*P[0]}px;top:${-H*P[1]}px;width:${W}px;height:${H}px`)}')
rep('<img src="${A.city}" style="width:100%;filter:drop-shadow(0 18px 22px rgba(10,50,120,.28))"><img class="c" src="${A.c1}" style="left:-4%;bottom:-3%;width:30%">','<div class="isb">${i13()}</div>${q4("c1","position:absolute;left:-3%;bottom:4%;width:27%","csb")}${q4("c3","position:absolute;right:-2%;bottom:12%;width:21%;animation-delay:-6.5s","csb")}')
rep('width:${hw0}px"><div class="fl">','width:${hw0}px"><div>')
rep('<div class="fl" style="animation-delay:-${i*1.3}s">','<div class="isb" style="animation-delay:-${i*2.3}s">')
rep("home=`<div class=\"c\" style=\"left:${(lw-hw0)/2+(ph?6:10)}px;top:${cy-hw0*.652*.47}px","home=`<div class=\"c\" style=\"left:${(lw-hw0)/2+(ph?6:10)}px;top:${cy-hw0/AR.city*.47}px")
rep('<img class="fl" src="${A["lg"+LO]}" style="width:${lg}px;animation-duration:3.6s;filter:drop-shadow(0 9px 11px rgba(10,50,120,.26))">','<div class="fl" style="width:${lg}px;animation-duration:3.6s;filter:drop-shadow(0 9px 11px rgba(50,40,120,.42))">${q4("l"+LO)}</div>')
rep("""`<img class="k" src="${A[n]}" style="top:${y*H}px;width:${w*W/120}px;animation-duration:${t}s;animation-delay:${-t*[.33,.55,.29,.47,.42][i]}s">`""","""q4(n,`position:absolute;top:${y*H}px;width:${w*W/120}px;animation-duration:${t}s;animation-delay:${-t*[.33,.55,.29,.47,.42][i]}s`,'k')""")
rep("['c0',.8,13,130]","['c3',.8,13,130]")
rep('.k{position:absolute;opacity:.8;','.k{position:absolute;opacity:.92;')
rep("""`<img class="im" src="${A[q[1]]}">`""","""q4(q[1],'','im')""")
rep('<img class="im" src="${A.c1}">',"${q4('c1','','im')}")
rep(".it img.im{width:100%;filter:drop-shadow(0 18px 20px rgba(10,50,120,.28))}",".it .im{width:100%}")
rep(".it:hover img.im{filter:drop-shadow(0 18px 20px rgba(10,50,120,.28)) brightness(1.06)}",".it:hover .im{filter:brightness(1.05)}")
rep("function geo(){","function geo(){")
rep("const pot=(x,y,z,grow)=>`<div class=\"c\"","const pot=(x,y,z,grow)=>`<div class=\"c amb\"")
rep("const me=`<div class=\"c\"","const me=`<div class=\"c amb\"")
# 하늘은 게임 계산식(40-weather.js applyEnv) 그대로
rep("addEventListener('resize',build);","""
const SKY={day:['#7fd0ff','#3fa2f5','#1f6fe0'],dusk:['#ffd9ad','#f4ae9f','#9a93d0'],night:['#41528f','#2d3d78','#1d2a5c']},ss=(a,b,x)=>{x=Math.max(0,Math.min(1,(x-a)/(b-a)));return x*x*(3-2*x);};
const lin=h=>[1,3,5].map(i=>{const c=parseInt(h.slice(i,i+2),16)/255;return c<=.04045?c/12.92:((c+.055)/1.055)**2.4;}),mixc=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t),css=c=>'rgb('+c.map(v=>Math.round(255*(v<=.0031308?v*12.92:1.055*v**(1/2.4)-.055))).join()+')';
let DAY=0,TM=+(new URLSearchParams(location.search).get('t')||10),SPD=1;const OE=document.getElementById('o'),SE=document.getElementById('sky'),SR=document.querySelector('#pk input'),TO=document.querySelector('#pk output');
SE.innerHTML='<div id="st">'+Array.from({length:110},()=>{const s=Math.random()<.12?2.6:Math.random()<.4?1.8:1.2;return `<i style="left:${Math.random()*100}%;top:${Math.random()**1.6*70}%;width:${s}px;height:${s}px;--a:${.55+Math.random()*.45};--d:${1.2+Math.random()*3.5}s;--l:-${Math.random()*5}s"></i>`;}).join('')+`</div><div class="o" id="su"><img class="ry" src="${A.os_rays}"><img src="${A.os_body}"><b></b></div><div class="o" id="mn"><img class="mf" src="${A.os_full}"><img class="mc" src="${A.os_cres}"></div>`;
const ST_=document.getElementById('st'),SU=document.getElementById('su'),MN=document.getElementById('mn');
const tick=()=>{const t=TM,e=Math.sin((t-6)/12*Math.PI),day=ss(-.08,.42,e),tw=Math.exp(-(((e-.04)/.24)**2)),nt=1-ss(-.36,.04,e),gold=tw*(1-day*.75),g=Math.min(1,gold*1.15)*(1-nt);
 const se=DAY%2===1&&(DAY>>3)%4===0&&Math.floor(DAY/2)%4===0&&t>11&&t<13.4?(t-11)/2.4:-1,ev=se<0?0:ss(0,1,1-Math.abs(se-.5)*2.3*34/31),nd=t<12?DAY-1:DAY,fu=(nd%2+2)%2===0,le=fu&&(1+Math.floor(nd/2))%4===2&&(nd>>3)%4===2?ss(0,1,1-Math.abs((t<12?t+24:t)-24.5)/1.6):0,dk=Math.max(nt,ev*.72);OE.dataset.f=fu?1:0;SU.children[0].style.opacity=1-ev;{const b=SU.children[2];b.style.opacity=se<0?0:ss(0,.16,se)*(1-ss(.84,1,se));b.style.translate=(se-.5)*2.3*85+'px';}MN.style.filter=le?`brightness(${1-.32*le}) sepia(${le}) saturate(${1+2.6*le}) hue-rotate(${-32*le}deg)`:'';\n const sky=SKY.day.map((c,i)=>mixc(mixc(lin(c),lin(SKY.dusk[i]),gold*.9),lin(SKY.night[i]),Math.max(nt*.95,ev*.8))).map(css);OE.style.background=`linear-gradient(${sky[0]},${sky[1]} 55%,${sky[2]})`;
 const S=OE.style;S.setProperty('--w1',t<12?g.toFixed(3):0);S.setProperty('--w2',t>=12?g.toFixed(3):0);S.setProperty('--w3',dk.toFixed(3));S.setProperty('--amb',nt+g<.02?'none':`brightness(${1-.14*nt}) saturate(${1-.05*nt+.08*g}) sepia(${.16*g}) hue-rotate(${6*nt}deg)`);
 let k=T13.length-1;while(k>0&&T13[k]>t)k--;const n=(k+1)%T13.length,f=(t-T13[k])/((n?T13[n]:24)-T13[k]);for(const q of document.querySelectorAll('.i13'))[...q.children].forEach((m,i)=>{const on=i===k||i===n,o=!on?0:i===k?1:f;/* 뒤 그림은 앞 그림 위에 겹쳐 떠오른다 */m.style.opacity=o;m.style.visibility=on?'visible':'hidden';if(ev>0&&i===12&&!on){m.style.opacity=ev*.72;m.style.visibility='visible';m.style.zIndex=3;}else m.style.zIndex=i===n?2:1;});
 const arc=f=>[6+88*f,27-13*Math.sin(Math.PI*Math.min(1,Math.max(0,f)))],vis=f=>f<0||f>1?0:ss(0,.05,f)*(1-ss(.95,1,f)),fs=(t-5.5)/13,fm=((t-18.5+24)%24)/11;for(const [el,f,v] of [[SU,fs,vis(fs)],[MN,fm,vis(fm)*ss(.1,.6,nt)]]){const a=arc(f);el.style.left=a[0]+'%';el.style.top=a[1]+'%';el.style.opacity=v;el.style.visibility=v>.01?'visible':'hidden';}
 const so=Math.max(ss(.25,.85,nt),ev*.5);ST_.style.opacity=so;ST_.style.display=so>.01?'':'none';SR.value=t;TO.textContent=(t|0)+':'+String(t%1*60|0).padStart(2,'0');};
let t0=performance.now();const loop=()=>{const n=performance.now(),d=Math.min(.5,(n-t0)/1000);t0=n;if(!document.hidden&&!loop.hold){/* 게임: 1초에 1분. 빨리 보기: 하루 1분 */const q=TM+d*(SPD?24/60:1/60);if(q>=24)DAY++;TM=q%24;tick();}setTimeout(loop,SPD?50:250);};
SR.addEventListener('pointerdown',e=>{loop.hold=1;});SR.addEventListener('input',e=>{TM=+SR.value%24;tick();e.stopPropagation();});for(const k of ['pointerup','pointercancel','change'])SR.addEventListener(k,()=>loop.hold=0);window.__t=(t,h=1,d=DAY)=>{TM=t;DAY=d;loop.hold=h;tick();};
addEventListener('resize',build);""")
rep('<div id="s"></div>','<div id="sky"></div><div id="s"></div>')
rep("if(pk.dataset.l)LO=pk.dataset.l;","if(pk.dataset.w){PV=pk.dataset.w;OE.dataset.w=PV;build();pks();return;}if(pk.dataset.k){/* 게임의 날짜 규칙 그대로: 여름 둘째 날 낮, 가을 보름밤 */DAY=pk.dataset.k==='s'?1:18;TM=pk.dataset.k==='s'?10.9:23;tick();return;}if(pk.dataset.v){SPD=+pk.dataset.v;pks();return;}if(pk.dataset.l)LO=pk.dataset.l;")
rep("b.classList.toggle('on',b.dataset.l?b.dataset.l===LO:+b.dataset.n===ST)","b.classList.toggle('on',b.dataset.w?b.dataset.w===PV:b.dataset.k?false:b.dataset.v?+b.dataset.v===SPD:b.dataset.l?b.dataset.l===LO:+b.dataset.n===ST)")
rep("lay('isl');lay('new');};","lay('isl');lay('new');if(window.__t)tick();};")
rep("build();pks();window.__show=show;","build();pks();tick();loop();window.__show=show;")
rep("if(e.target.type==='range'){siz","if(e.target.type==='range'&&e.target.closest('.sz')){siz")
rep("W*.50);return","W*.50);return")
rep('text-shadow:0 .06em 0 rgba(48,24,10,.75)','text-shadow:0 .05em .04em rgba(88,58,40,.42)');rep('filter:drop-shadow(0 .05em 0 rgba(48,24,10,.75))','filter:drop-shadow(0 .05em .03em rgba(88,58,40,.36))');rep('color:#FFF1D6','color:#FFF7E8');rep('drop-shadow(0 7px 7px rgba(10,50,120,.28))','drop-shadow(0 7px 9px rgba(30,50,110,.17))')
open('/tmp/w/proto.html','w').write(s)
m=open('/tmp/w/mkp.py').read()
if 'art10' not in m:
    a=m.index("A={i+n");b=m.index("A['hero']")
    m=m[:a]+"""import glob,os
A={os.path.basename(p)[:-5]:u(open(p,'rb').read(),'image/webp') for p in sorted(glob.glob('/tmp/w/art10/*.webp'))}
A.update({n:u(open(D+'load/'+n+'.webp','rb').read(),'image/webp') for n in('gdb','gdo','gds','gdj','block','blockf','pot','stem','leaf','flower')})
"""+m[b:];open('/tmp/w/mkp.py','w').write(m)
