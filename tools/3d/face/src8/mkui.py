import re
s=open('ui0.js').read()
def r(a,b,n=1):
    global s
    assert a in s,'없음 '+a[:90]
    s=s.replace(a,b,n)
r("FACE.svg({hq:.09,...f},lit)","FACE.svg(f,lit)")
r("const prep=async()=>{const v=ver,e=FACE.FX[ex];if(e.gag||cur.gag||e.wink)return;","const prep=async()=>{const v=ver,e=FACE.FX[ex],dot=cur.gag==='점눈';if(e.gag||(cur.gag&&!dot)||e.wink)return;")
r("live({gag:'감음'})","live(dot?{open:.05}:{gag:'감음'})")
r("rect($('fc'));rect($('org'));","rect($('fc'));")
# 자리: 폰에서는 창 위에 남은 칸에 머리 전체(정수리 .03 ~ 턱 .83)가 들어가게
a=s.index("const pw=p?0:");b=s.index("};addEventListener('resize'",a)
s=s[:a]+"const c=$('char'),f=H.f||[.5,.42];if(p){const A=$('coord').getBoundingClientRect().top-6,q=Math.min(w*1.06,(A-10)/.80);Object.assign(c.style,{width:q+'px',left:w/2-q*f[0]+'px',top:5+(A-10-q*.80)/2-q*.03+'px'});return;}const pw=($('coord').offsetWidth+14)*z,W=w-pw,s=Math.min(W*.94,h*1.18);Object.assign(c.style,{width:s+'px',left:W/2-s*f[0]+'px',top:h*.5-s*f[1]+'px'});"+s[b:]
r("(img,f,vb,w=200)","(img,f,vb,w=DP)");r("const memo=new Map()","const DP=Math.round(120*Math.max(2,Math.min(3,devicePixelRatio||1))),memo=new Map()")
r("lazy(b,f,'0 0 2048 1536',300)","lazy(b,f,'0 0 2048 1536',DP)")
r("own=q=>N(FACE.OWN[q])","own=q=>[...new Set(K.map(k=>F[k][q]).filter(v=>v&&v!=='없음'))]")
r("const VB={sh:'170 330 900 763',la:'170 330 900 763',ir:'300 420 610 517',b:'200 60 720 610',m:'724 850 600 508',c:'250 830 600 508'}","const VB={sh:'110 290 870 737',la:'110 290 870 737',ir:'300 404 610 517',b:'205 85 780 661',m:'724 872 600 508',c:'196 714 600 508'}")
a=s.index("const items=()=>");b=s.index("const sel=v=>",a)
s=s[:a]+"""const more=(q,o,skip=[])=>{const a=own(q);return [...a,...N(o).filter(k=>k!=='없음'&&!a.includes(k)&&!skip.includes(k))];};
const items=()=>tab==='sh'?[...N(FACE.SH),'점눈']:tab==='la'?more('la',FACE.LA):tab==='ir'?more('ir',FACE.IR):tab==='b'?[...more('b',FACE.BR),'']:tab==='m'?more('m',FACE.MO):tab==='c'?['없음',...more('c',FACE.CH),'얼굴 가득']:['없음',...more('x',FACE.EX,TEAR)];
"""+s[b:]
r(",p:{ey:[605,690],br:[545,330],ck:[560,1080],mo:[1024,1104]}}","}")
for t in (",p:E.p}",",p:E.p}",",p:E.p}",",p:E.p}"): s=s.replace(t,"}",1)
r("p:{...E.p,ck:[500,1010]},","")
s=s.replace("delete o.p;","")
# 원래 색 = 그 얼굴의 원래 색
r("b.setAttribute('aria-pressed',(cur[k]||'')===(c||''));b.onclick=()=>{const u=snap();if(c)cur[k]=c;else delete cur[k];","const o0=F[key][k]||'';b.setAttribute('aria-pressed',c?cur[k]===c&&c!==o0:(cur[k]||'')===o0);b.onclick=()=>{const u=snap();if(c||o0)cur[k]=c||o0;else delete cur[k];")
r("Q[","Q[") if "Q[" in s else None
a=s.index("/* 원본 겹치기 */");b=s.index("const ui=()=>",a);s=s[:a]+s[b:]
r("const v=ver,i=await bake(live())","const v=ver,i=await bake(live())")
s=s.replace("draw.b=setTimeout(prep,350);sync();","draw.b=setTimeout(prep,350);")
s=re.sub(r"document\.body\.insertAdjacentHTML\('beforeend',`<svg width=\"0\".*?\n","",s,flags=re.S) if "id=\"lit\"" in s else s
r("'170 170 1708 1342',112)","'170 170 1708 1342',DP)")
r("if(v==='점눈')cur.gag=v;else{delete cur.gag;","if(v==='점눈'){cur.gag=v;cur.nocr=1;}else{delete cur.gag;delete cur.nocr;")
r("}else cur[tab]=v;push(u)","}else{cur[tab]=v;if(tab==='m'){if(v==='도톰')cur.lip='#a34a5c';else delete cur.lip;}}push(u)")
r("cur=JSON.parse(JSON.stringify({...b,","cur=JSON.parse(JSON.stringify({...b,lip:undefined,")
open('ui.js','w').write(s)
h=open('index0.html').read()
h=h.replace('<img id="org" alt="" hidden>','').replace('<script src="tr.js"></script>','')
h=re.sub(r'<div id="ov".*?</div>\n','',h,flags=re.S);h=re.sub(r"/\* 원본 겹치기 \*/\n#ov\{.*?\n","",h,flags=re.S)
h=re.sub(r"#ov\{left:8px.*?border-width:5px\}","",h).replace("#char canvas,#char #org{inset:auto}","#char canvas{inset:auto}").replace(" 원본 그림을 위에 겹쳐 비교하고 표정 31가지를 눌러 본다."," 표정 31가지를 눌러 본다.").replace("height:59%;zoom:1","height:57%;zoom:1")
open('index.html','w').write(h)
