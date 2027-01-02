# python3 tools/3d/pages.py  -> index.html (GitHub Pages: 3D 섬 도시). mkplay.py 결과(play.html)를 문서 머리말·매니페스트·서비스워커와 함께 감싼다.
import os,subprocess,sys
D=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(os.path.dirname(D))
subprocess.run([sys.executable,os.path.join(D,'mkplay.py'),'11'],check=True,stdout=subprocess.DEVNULL)
body=open(os.path.join(D,'play.html')).read()
t=body.index('</style>')+len('</style>')
head='<!doctype html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">\n<meta name="theme-color" content="#3fa2f5">\n<meta name="description" content="구름 위 작은 섬마을에서 이웃과 지내고, 섬과 집을 내 손으로 꾸며요">\n<meta property="og:type" content="website">\n<meta property="og:url" content="https://dongyexn.github.io/float/">\n<meta property="og:title" content="FLOAT">\n<meta property="og:description" content="구름 위 작은 섬마을에서 이웃과 지내고, 섬과 집을 내 손으로 꾸며요">\n<meta property="og:image" content="https://dongyexn.github.io/float/icons/og.jpg?g3">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n<meta property="og:locale" content="ko_KR">\n<meta name="twitter:card" content="summary_large_image">\n<link rel="manifest" href="manifest.webmanifest">\n<link rel="icon" type="image/png" sizes="16x16" href="icons/favicon-16.png?g2">\n<link rel="icon" type="image/png" sizes="32x32" href="icons/favicon-32.png?g2">\n<link rel="icon" type="image/png" sizes="96x96" href="icons/favicon-96.png?g2">\n<link rel="apple-touch-icon" href="icons/apple-touch-icon.png?g2">\n'
out=head+body[:t]+'\n</head>\n<body>\n<script>window.__PUB=1</script>\n'+body[t:]+"<script>if('serviceWorker' in navigator)addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}));</script>\n</body>\n</html>\n"
# 큰 자료(주민·얼굴·소리…)는 pk/<내용 지문>.bin(gzip)으로 떼어 낸다(2026-12-28): 내용이 같으면 이름도 같아 폰에 남은 것을 그대로 쓰고, 새 판에서는 바뀐 조각만 받는다. 읽는 쪽은 uinote/load/pk.js
import re,json,gzip,hashlib,shutil
PK=os.path.join(R,'pk');shutil.rmtree(PK,ignore_errors=True);os.makedirs(PK)
import sys as _s;_s.path.insert(0,os.path.join(D,'bake'));from fp import fp as _fp
# 미리 구운 나무 등(bake/README.md): 원본 코드의 지문이 맞는 묶음만 싣는다. 안 맞으면 게임이 예전처럼 켤 때 계산한다
_bk=json.load(open(os.path.join(D,'bake/bake.json')));_ok={g:x for g,x in _bk.items() if x['fp']==_fp(g)};[print('굽기 낡음:',g,'→ python3 tools/3d/bake/bake.py') for g in _bk if g not in _ok]
_a='<script type="application/json" id="b15">';assert out.count(_a)==1;out=out.replace(_a,'<script type="application/json" id="bake">'+json.dumps(_ok,separators=(',',':'))+'</script>\n'+_a)
IDS=('bake','chr','fp-parts','sfx','b15','pets','pool','maps');BIG=150000;_dp=lambda v:json.dumps(v,ensure_ascii=False,separators=(',',':'))
def cut(v,out):# JSON 글을 조각내되 이어 붙이면 그대로가 되게. 큰 가지는 들어가서, 큰 잎은 제 조각으로
    t=_dp(v)
    if len(t)<BIG or not isinstance(v,(dict,list)):
        if len(t)>=BIG:out+=[None,t,None]
        else:out.append(t)
        return
    D=isinstance(v,dict);out.append('{' if D else '[')
    for i,x in enumerate(v.items() if D else v):
        k,w=x if D else ('',x);b=len(_dp(w))>=BIG
        out.append((',' if i else '')+(json.dumps(k,ensure_ascii=False)+':' if D else ''))
        if b:out.append(None);cut(w,out);out.append(None)
        else:cut(w,out)
    out.append('}' if D else ']')
def pieces(v):
    o=[];cut(v,o);L=[''];[L.append('') if x is None else L.__setitem__(-1,L[-1]+x) for x in o];M=[]
    for x in L:# 자잘한 이음(쉼표·이름)은 앞 조각에 붙인다
        if not x:continue
        if M and (len(x)<2000 or len(M[-1])<2000):M[-1]+=x
        else:M.append(x)
    assert json.loads(''.join(M))==v;return M
LIST={};LAZY={}   # 펫은 품종마다 따로, 필요할 때만 받는다(2026-12-30)
def _take(m):
    k=m[1]
    if k not in IDS:return m[0]
    if k=='pets':
        for n,v in json.loads(m[2]).items():
            b=_dp(v).encode();h=hashlib.sha1(b).hexdigest()[:14];z=gzip.compress(b,9,mtime=0);open(os.path.join(PK,h+'.bin'),'wb').write(z);LAZY[n]=[h,len(z)]
        LIST[k]=[];return '<script type="application/json" id="pets"></script>\n'
    LIST[k]=[]
    for x in pieces(json.loads(m[2])):
        b=x.encode();h=hashlib.sha1(b).hexdigest()[:14];z=gzip.compress(b,9,mtime=0);open(os.path.join(PK,h+'.bin'),'wb').write(z);LIST[k].append([h,len(z)])
    return '<script type="application/json" id="%s"></script>\n'%k
out=re.sub(r'<script type="application/json" id="([\w-]+)">(.*?)</script>\n',_take,out,flags=re.S);assert set(LIST)==set(IDS),LIST.keys()
out,_n=re.subn(r'<script>__LD\.dl\([\d.]+\)</script>\n','',out)
def _one(a,b):
    global out
    assert out.count(a)==1,(out.count(a),a[:60]);out=out.replace(a,b)
_one('<script id="fp-code">','<script type="text/plain" id="fp-code">')  # 얼굴 자료를 받은 뒤 pk.js가 돌린다
_one('<script type="module">if(window.__OUT)await new Promise(()=>{});','<script type="module">if(window.__OUT)await new Promise(()=>{});if(window.__TTL)await __TTL.first;await window.__PK();'+open(os.path.join(D,'bake/unbake.js'),encoding='utf-8').read())
_i=out.index('window.__LD');_i=out.index('</script>',_i)+9
out=out[:_i]+'\n<script>if(!window.__OUT){'+open(os.path.join(D,'uinote/load/pk.js'),encoding='utf-8').read().replace('@LIST@',_dp({k:v for k,v in LIST.items() if v})).replace('@LAZY@',_dp(LAZY))+'}</script>'+out[_i:]
import shutil;os.makedirs(os.path.join(R,'bgm'),exist_ok=True)
for f in os.listdir(os.path.join(D,'bgm')):
    if f.endswith('.mp3'):shutil.copy(os.path.join(D,'bgm',f),os.path.join(R,'bgm',f))   # 배경음 파일은 index.html 옆 bgm/에
os.makedirs(os.path.join(R,'amb'),exist_ok=True)
for f in os.listdir(os.path.join(D,'amb')):
    if f.endswith('.mp3'):shutil.copy(os.path.join(D,'amb',f),os.path.join(R,'amb',f))   # 환경음(2026-12-19, sfx/mkamb.py)도 index.html 옆 amb/에
open(os.path.join(R,'index.html'),'w').write(out);os.remove(os.path.join(D,'play.html'));print('index.html',len(out))
