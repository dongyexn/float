"""얼굴 조합을 실제 게임 위에서 보는 시험판. python3 tools/3d/face/live/build.py [나갈 파일] [--code]
   기본 = 원본에서 오린 부위 조합판(cut/, ui_part.js), --pick = 원본 116장에서 뺄 것 고르기(ui_img.js), --code = 코드로 그린 얼굴 조합판(ui.js)
   mkplay.py가 만든 게임(play.html)을 그대로 쓰고 ① 옛 얼굴 그림·효과음을 빼고 ② 얼굴 재질·카메라 고리 셋만 끼운 뒤 ③ 얼굴 창을 얹는다. 게임 원본(play_game.js)은 고치지 않는다."""
import os,re,sys,json,subprocess
L=os.path.dirname(os.path.abspath(__file__));F=os.path.dirname(L);D=os.path.dirname(F);CODE="--code" in sys.argv;PICKS="--pick" in sys.argv;PART=not CODE and not PICKS;sys.argv=[a for a in sys.argv if a not in("--code","--pick")];out=sys.argv[1] if len(sys.argv)>1 else os.path.join(L,'live.html');rd=lambda *a:open(os.path.join(*a),encoding='utf-8').read()
subprocess.run([sys.executable,D+'/mkplay.py','11'],check=True,stdout=subprocess.DEVNULL);s=rd(D,'play.html')
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]);s=s.replace(a,b)
i=s.index('/* 폰은 언제나 가로');i=s.rindex('<script>',0,i);j=s.index('</script>',i)+9;s=s[:i]+s[j:]  # 세로로 들고도 볼 수 있게 가로 고정 틀은 뺀다
m=re.search(r'(id="sfx">)(.*?)(</script>)',s,re.S);s=s[:m.start(2)]+'{}'+s[m.end(2):]
m=re.search(r'(id="b15">)(.*?)(</script>)',s,re.S);b=json.loads(m[2]);b['fx']['img']=b['fx']['img'] if PICKS else {} if CODE else dict.fromkeys(b['fx']['img'],'UklGRhoAAABXRUJQVlA4TA0AAAAvAAAAEAcQERGIiP4HAA==');s=s[:m.start(2)]+json.dumps(b)+s[m.end(2):]
R("const fxMat=k=>{if(FXM[k])return FXM[k];","const fxMat=k=>{if(window.__FC)return window.__FC.mat(k,THREE);if(FXM[k])return FXM[k];" if CODE else "const fxMat=k=>{if(FXM[k])return FXM[k];")
if not CODE:R("const FK=fx?fx.g.keys.slice():[]","if(fx)window.__FX={mat:fxMat,keys:fx.g.keys,names:fx.g.names};const FK=fx?fx.g.keys.slice():[]")  # 원본 얼굴 이미지를 게임 재질 그대로
R("P3.updateProjectionMatrix();P3.updateMatrixWorld();P3.layers.mask=cam.layers.mask;};","P3.updateProjectionMatrix();P3.updateMatrixWorld();P3.layers.mask=cam.layers.mask;if(window.__FCAM)window.__FCAM(P3);};")
R("o.g.visible=vis;if(o.jp","if(p.me)vis=true;o.g.visible=vis;if(o.jp")  # 얼굴 가까이에선 몸 가운데가 화면 밖이라 안 그려졌다
R("let zH=null;if(T3.on&&T3.zm","if(window.__FBARE)window.__FBARE(W.sc);let zH=null;if(T3.on&&T3.zm")  # 배경 없이 캐릭터만
R("window.__dbg={","window.__FG={need:()=>{need=true;},rend:()=>rend(),head:p=>czHead(p),hairs:()=>{const H=B15TT.head,n=['가르마','댄디컷','보브컷','긴생머리'],a=[];for(let i=H.NO;i<H.NH;i++){const k=n.indexOf(H.NAME(i));if(k>=0)a[k]=i;}return n.map((_,i)=>a[i]||H.NO);}};window.__dbg={")
html=rd(F,'index.html');k=html.index('<div id="coord"');pan='<div id="view" aria-label="끌어서 돌려 보기"></div><div id="vb"><div class="sg" id="vz" role="group" aria-label="거리"></div></div>'+html[k:html.index('<script',k)]
add='<style>body.fcv>*:not(canvas):not(#fpanel):not(#ld):not(script):not(style){display:none!important}</style><script type="text/plain" id="fp-css">'+rd(L,'panel.css')+rd(L,'view.css')+'</script><template id="fp-html">'+pan+'</template>\n'+('' if CODE else '<script type="application/json" id="fp-th">'+(rd(F,'cut','thumbs.json') if PART else rd(L,'thumbs.json'))+'</script>\n')+('<script type="application/json" id="fp-parts">'+rd(F,'cut','parts.json')+'</script>\n' if PART else '')
js='<script>document.body.classList.add("fcv");try{localStorage.setItem("isle3d-meta",JSON.stringify({cur:1,slots:{1:{seed:"g:resort:bay:77:50:41",blank:true,sty:"kr",t:1,name:"섬"}}}));localStorage.setItem("isle3d-hero",JSON.stringify({nm:"섬지기",sex:"f",sk:"#eac2a3",hc:"#5f4433",cz:{"c": {"pat": "무지", "body": "#f2efe8", "body2": null, "bodyM": "단색", "bodyF": 0, "acc": "#e9b8b8", "pant": "#7f93ad", "pant2": null, "pantM": "단색", "pantF": 0, "pfront": "없음", "stc": "#b39a74", "pmat": "면", "roll": "없음", "art": "없음", "ppos": "앞 가운데", "psz": 0.7, "pcol": "#4c6727", "ptxt": "FLOAT", "pfont": 0, "pline": "없음", "shoe": "#f2f0ea", "tsl": "긴팔", "tfr": "없음", "tin": "#ffffff", "tbt": "#f4f1ea", "tpk": "없음", "trb": "없음", "tfront": "없음", "tpock": "없음", "tcol": "없음", "tbtn": "#d9cfc0", "plen": "긴바지", "pfit": "일자", "bitem": "스트레이트진", "ptex": "면", "pcur": "#7f93ad", "titem": "셔츠"}, "top": "셔츠", "bot": "스트레이트진", "shoe": true, "hat": "없음"}}));}catch(e){}</script>\n'+''.join('<script>'+x+'</script>\n' for x in ((rd(F,'face.js'),rd(F,'presets.js'),rd(L,'soft.js'),rd(L,'ui.js')) if CODE else (rd(L,'ui_img.js'),) if PICKS else (rd(F,'cut','parts.js'),rd(L,'ui_part.js')))+(rd(L,'glue.js'),))
i=s.index('<script type="module">');s=s[:i]+add+js+s[i:]
t=s.index('</style>')+8;s='<!doctype html>\n<html lang="ko"><head><meta charset="utf-8"><title>FLOAT 얼굴 조합</title><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'+s[:t]+'\n</head><body>\n'+s[t:]+'\n</body></html>'
open(out,'w',encoding='utf-8').write(s);print(out,len(s.encode()))
