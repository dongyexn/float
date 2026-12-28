# 동작 보기 페이지: python3 char/n2/view/act.py <나올 파일> [new = 결재 전 새 동작(ACTN)을 맨 앞에]. 게임 빌드(play.html)에서 섬 자료를 빼고 act.js를 붙인다. 탈것 모양 veh.json은 게임에서 뽑은 것(block3d.html의 car가 바뀌면 다시 뽑는다)
import re,sys,os,json
NEW='new' in sys.argv[2:]
H=os.path.dirname(os.path.abspath(__file__));D=os.path.abspath(H+'/../../..');s=open(D+'/play.html',encoding='utf-8').read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]);s=s.replace(a,b)
for k,v in(('maps','{}'),('pool','{}'),('pets','{"dog":"","cat":""}'),('sfx','{}')):
    s,n=re.subn(r'(<script type="application/json" id="%s">).*?(</script>)'%k,lambda m:m[1]+v+m[2],s,count=1,flags=re.S);assert n==1,k
R("setTimeout(async()=>{const nr0=window.__NOREND;","setTimeout(async()=>{if(window.__CV==='act')return;const nr0=window.__NOREND;")
R("if(window.__CV){cvRoot();","if(window.__CV&&window.__CV!=='act'){cvRoot();")
s,n=re.subn(r'<script>if\(!window\.__OUT\)\{/\*!\n \* float-cursor\.js.*?</script>\n','',s,count=1,flags=re.S);assert n==1  # 게임 커서는 안 쓴다
a=s.rindex('</script>');s=s[:a]+open(H+'/act.js',encoding='utf-8').read()+s[a:]
i=s.index('</style>')+8
s='<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>FLOAT 동작 보기</title><meta name="claude:search" content="FLOAT 주민의 걷기·달리기·앉기·운전과 인사·꾸벅·박수·만세·춤 같은 동작을 돌려 보는 3D 보기 페이지. 옷·신발·머리를 바꾸고, 느리게 재생하거나 멈춰 한 장면씩 넘기고, 끌어서 돌리고 확대해 본다."><script>window.__CV="act";window.__PUB=1'+(';window.__VIEW="new"' if NEW else '')+'</script><style>html,body{margin:0;background:#dfe7ee}#av0{position:fixed;inset:0;z-index:2147483600;background:#dfe7ee;display:flex;align-items:center;justify-content:center;color:#5b6675;font:14px system-ui,"Noto Sans KR",sans-serif}</style>'+s[:i]+'</head><body><div id="av0">주민을 불러오는 중</div><script type="application/json" id="veh">'+open(H+'/veh.json').read()+'</script>'+s[i:]+'</body></html>'
if NEW:R('<title>FLOAT 동작 보기</title><meta name="claude:search" content="FLOAT 주민의 걷기','<title>FLOAT 새 동작 시안</title><meta name="claude:search" content="FLOAT 주민의 새 동작 시안 13가지(감정·서 있기·춤·기분 걸음)를 맨 앞에 두고, 걷기')
open(sys.argv[1],'w',encoding='utf-8').write(s);print(sys.argv[1],len(s))
