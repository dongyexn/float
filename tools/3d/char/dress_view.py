"""캐릭터 수정 창만 따로 보는 페이지. python3 tools/3d/char/dress_view.py <나갈 폴더>  → index.html + chr.json + chr2.json(한 파일 32MB 한도라 반으로 나눈다)
   게임(play.html)을 그대로 쓰되 ① 작은 빈 섬으로 열고 ② 그릴 때 내 캐릭터 말고는 숨기고 ③ 수정 창을 연 채 닫히지 않게 한다. 게임 원본은 고치지 않는다."""
import os,re,sys,json,subprocess
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));O=sys.argv[1];os.makedirs(O,exist_ok=True)
subprocess.run([sys.executable,D+'/mkplay.py','11'],check=True,stdout=subprocess.DEVNULL);s=open(D+'/play.html',encoding='utf-8').read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]);s=s.replace(a,b)
i=s.index('/* 폰은 언제나 가로');i=s.rindex('<script>',0,i);j=s.index('</script>',i)+9;s=s[:i]+s[j:]      # 세로로도 볼 수 있게 가로 고정은 뺀다
m=re.search(r'(id="sfx">)(.*?)(</script>)',s,re.S);s=s[:m.start(2)]+'{}'+s[m.end(2):]                       # 효과음 없음
m=re.search(r'(id="chr">)(.*?)(</script>)',s,re.S);h_=len(m[2])//2;open(O+'/chr.json','w',encoding='utf-8').write(m[2][:h_]);open(O+'/chr2.json','w',encoding='utf-8').write(m[2][h_:]);s=s[:m.start(2)]+s[m.end(2):]   # 몸·옷 자료는 옆 파일로(한 쪽 16MB 한도)
R("if(window.__OUT)await new Promise(()=>{});","{const r=await Promise.all(['chr.json','chr2.json'].map(async f=>{const r=await fetch(f);if(!r.ok)throw new Error(f+' '+r.status);return r.text();}));document.getElementById('chr').textContent=r.join('');}")
R("let zH=null;if(T3.on&&T3.zm","if(window.__DVB)window.__DVB(W.sc);let zH=null;if(T3.on&&T3.zm")
R("const czClose=()=>{if(!CZ)return;","const czClose=()=>{if(!CZ||window.__DV)return;")
R("window.__dbg={","window.__DV={THREE,cam:()=>P3,me:()=>CTL,cz:()=>CZ,head:p=>czHead(p),open:()=>czOpen(CTL),env:()=>ENV,need:()=>{need=true;},X:()=>({SHC,SHD,CHS,LT,r,T3,dr:czDress})};window.__dbg={")
Z={"c":{"pat":"무지","body":"#f2efe8","body2":None,"bodyM":"단색","bodyF":0,"acc":"#e9b8b8","pant":"#7f93ad","pant2":None,"pantM":"단색","pantF":0,"pfront":"없음","stc":"#b39a74","pmat":"면","roll":"없음","art":"없음","ppos":"앞 가운데","psz":.7,"pcol":"#4c6727","ptxt":"FLOAT","pfont":0,"pline":"없음","shoe":"#f2f0ea","tsl":"긴팔","tfr":"없음","tin":"#ffffff","tbt":"#f4f1ea","tpk":"없음","trb":"없음","tfront":"없음","tpock":"없음","tcol":"없음","tbtn":"#d9cfc0","plen":"긴바지","pfit":"일자","bitem":"스트레이트진","ptex":"면","pcur":"#7f93ad","titem":"셔츠"},"top":"셔츠","bot":"스트레이트진","shoe":True,"hat":"없음"}
css='''<style>body.dv{background:#dde7ec}body.dv>*:not(canvas):not(#coord):not(#ofpop):not(#ld):not(#dvn):not(script):not(style){display:none!important}#coord button[aria-label="닫기"]{display:none!important}
#dvn{position:fixed;left:16px;bottom:14px;z-index:20;font:500 13px/1.5 MISO,system-ui,sans-serif;color:#4c5a63;pointer-events:none}@media(max-width:760px){#dvn{display:none}}</style>'''
pre='''<script>document.body.classList.add("dv");try{localStorage.setItem("isle3d-meta",JSON.stringify({cur:1,slots:{1:{seed:"g:resort:bay:77:50:41",blank:true,sty:"kr",t:1,name:"섬"}}}));localStorage.setItem("isle3d-bgm",JSON.stringify({t:-1,v:0,on:false,s:true,r2:1}));if(!localStorage.getItem("isle3d-hero"))localStorage.setItem("isle3d-hero",%s);}catch(e){}
/* 게임 단축키는 막는다(글자 넣는 칸은 그대로) */for(const e of ["keydown","keyup"])addEventListener(e,v=>{if(!/INPUT|TEXTAREA/.test(v.target.tagName)&&!/^(Tab|Enter| |Arrow.*)$/.test(v.key))v.stopImmediatePropagation();},true);</script>'''%json.dumps(json.dumps(dict(nm='섬지기',sex='f',fc='F07',hr=4,sk='#eac2a3',hc='#5f4433',cz=Z),ensure_ascii=False),ensure_ascii=False)
post='''<div id="dvn">끌어서 돌리기 · 휠로 확대</div><script>{const t=setInterval(()=>{const D=window.__DV,p=D&&window.__ready===1&&D.me();if(!p||!p.b15)return;clearInterval(t);
const LW=new WeakMap(),has=(o,h)=>{let v=LW.get(o);if(v===undefined){v=false;o.traverse(m=>{if(m.isLight)v=true;});LW.set(o,v);}if(v)return true;for(let q=h;q;q=q.parent)if(q===o)return true;return false;},BG=new D.THREE.Color("#dde7ec");
window.__DVB=sc=>{const h=p.b15.g;for(const o of sc.children)if(o.visible&&!has(o,h))o.visible=false;sc.fog=null;sc.background=BG;/* 배경이 없으니 풀밭에서 올라오던 연둣빛은 뺀다 */for(const o of sc.children)if(o.isHemisphereLight){o.color.set('#d6e8f4');o.groundColor.set('#d8c2b6');}};
const E=D.env();E.auto=false;E.t=13;E.wx="clear";D.open();setInterval(()=>{if(!D.cz())D.open();},500);D.need();},150);}</script>'''
i=s.index('<script type="module">');s=s[:i]+css+pre+s[i:]+post
t=s.index('</style>')+8
s='<!DOCTYPE html>\n<html lang="ko"><head><meta charset="utf-8"><title>FLOAT 캐릭터 수정</title>\n<meta name="claude:search" content="FLOAT 게임의 캐릭터 수정 창만 따로 뗀 페이지. 3D 캐릭터의 얼굴, 머리, 옷, 모자, 액세서리와 색을 고르고 돌려 보며 동작을 확인한다. 캐릭터 꾸미기, 코디 창, 아바타 에디터.">\n<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">\n'+s[:t]+'</head><body>'+s[t:]+'</body></html>'
open(O+'/index.html','w',encoding='utf-8').write(s);print({f:os.path.getsize(O+'/'+f)//1024 for f in('index.html','chr.json','chr2.json')})
