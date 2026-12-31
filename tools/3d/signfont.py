"""간판 서체 굽기: 간판에 쓰는 글자의 윤곽만 뽑아 signfont.js로(글꼴 파일을 불러오지 않으므로 늦게 뜨거나 깨지지 않는다)
   python3 signfont.py <node_modules 폴더>      kmod.js의 이름·부제(SN·NMS·SHW)나 서체 배정(FNO)을 바꾸면 다시 돌린다
   받는 곳: npm i @kfonts/{bm-euljiro,maruburi,line-seed-sans-kr} @noonnu/{cafe24-classic-type-regular,cafe24-danjunghae,cafe24-ohsquare,cafe24-ssurround,cafe24-shiningstar} @fontsource/{jost,dela-gothic-one,josefin-sans,cinzel,dm-serif-display,bebas-neue,yuji-boku},
     KCC간판체 = raw.githubusercontent.com/projectnoonnu/noonfonts_2302/main/KCC-Ganpan.woff2 → kcc/ 에. 모두 SIL OFL 1.1(ASSETS.md)
   필요: pip install fonttools brotli opencv-python-headless.  좌표: 한 칸 = 1000, x는 왼쪽부터, y는 가운데가 0(아래로 +)"""
import sys,os,re,glob,json,subprocess
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
import numpy as np,cv2
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
D=os.path.dirname(os.path.abspath(__file__));SRC=sys.argv[1]
# 서체: (파일 — 폴더 아래 경로 또는 @fontsource의 (이름, 굵기), 크기 배율, 획 덧살(칸의 1/1000), 자간)
F={'miso':(D+'/uinote/MisoB.woff2',1,0,0),'eul':('@kfonts/bm-euljiro/BMEULJIROTTF.woff2',1.06,0,0),'kcc':('kcc/KCC-Ganpan.woff2',1.0,0,0),'clas':('@noonnu/cafe24-classic-type-regular/fonts/*.woff2',1.0,6,0),'danj':('@noonnu/cafe24-danjunghae/fonts/*.woff',1.02,8,10),'maru':('@kfonts/maruburi/MaruBuri-Bold.woff2',1.0,14,0),
   'seed':('@kfonts/line-seed-sans-kr/LINESeedKR-Bd.woff2',1.0,0,-10),'ohsq':('@noonnu/cafe24-ohsquare/fonts/*.woff',1.02,0,-10),'ssur':('@noonnu/cafe24-ssurround/fonts/*.woff',1.0,0,-20),'shin':('@noonnu/cafe24-shiningstar/fonts/*.woff',1.12,34,-10),'jost':(('jost',600),1.0,6,0),'dela':(('dela-gothic-one',400),1.0,0,0),'jose':(('josefin-sans',600),1.0,0,0),'cinz':(('cinzel',600),1.0,0,0),'dmse':(('dm-serif-display',400),1.04,6,12),'bebs':(('bebas-neue',400),1.18,4,14),'yuji':(('yuji-boku',400),1.06,46,0)}
KR=re.compile('[가-힣]');JP=re.compile('[ぁ-んァ-ン]')
def subf(f,u):  # front.js sfOf와 같다
    return 'dela' if JP.search(u) else (f if f in('eul','kcc','ssur') else 'seed') if KR.search(u) else 'maru' if f in('clas','danj','maru','shin','dmse') else 'jost'
use=json.loads(subprocess.run(['node','-e','''const s=require("fs").readFileSync(process.argv[1],"utf8"),cut=(a,b)=>{const i=s.indexOf(a)+a.length;return s.slice(i,s.indexOf(b,i));};
const U=[];const SN=eval("("+cut("const SN=",";{const PL")+")"),NMS=eval("("+cut("const NMS=",",\\n NK=")+")"),SHW=eval("("+cut("SHW=",",\\n")+")"),FNO=eval(cut("FNO=",",/*FNO*/"));const O={};const add=(f,t)=>{O[f]=(O[f]||"")+t;};
for(const k in SN)if(!NMS[k])add(FNO(k),SN[k][0]);for(const k in NMS)for(const n of NMS[k]){const [t,f,u,m,st,sl]=n.split("|");add(f||FNO(k),t);if(u)U.push([f||FNO(k),u]);if(sl)add("dela",sl);}for(const k in SHW)add(FNO(k),SHW[k]);const BRN=eval("("+cut("const BRN=",";/*BRN*/")+")");for(const f in BRN)add(f,BRN[f]);console.log(JSON.stringify([O,U]))''',D+'/kmod.js'],capture_output=True,text=True,check=True).stdout)
use,U=use
for f,u in U:use[subf(f,u)]=use.get(subf(f,u),'')+u
def faces(k):
    d=F[k][0]
    return [TTFont(p) for p in (glob.glob(f'{SRC}/@fontsource/{d[0]}/files/*-{d[1]}-normal*.woff2') if isinstance(d,tuple) else [d] if d[0]=='/' else glob.glob(f'{SRC}/{d}'))]
def find(T,c):
    for t in T:
        n=t.getBestCmap().get(ord(c))
        if n:return t,n
def meas(T,cs):
    h=[];m=[]
    for c in cs:
        r=find(T,c)
        if not r:continue
        t,n=r;gs=t.getGlyphSet();b=BoundsPen(gs);gs[n].draw(b);u=t['head'].unitsPerEm
        if b.bounds:h.append((b.bounds[3]-b.bounds[1])/u);m.append((b.bounds[3]+b.bounds[1])/2/u)
    return sum(h)/len(h),sum(m)/len(m)
def path(gs,n,M):
    """곡선을 잘게 편 뒤 OpenCV로 점을 줄인다(어긋남 1.6/1000칸 = 구울 때 0.1픽셀). 상대 좌표 정수로 적는다"""
    r=DecomposingRecordingPen(gs);gs[n].draw(TransformPen(r,M));C=[];cur=None
    for op,a in r.value:
        if op=='moveTo':C.append([a[0]]);cur=a[0]
        elif op=='lineTo':C[-1].append(a[0]);cur=a[0]
        elif op=='curveTo':
            p0,p1,p2,p3=map(np.array,(cur,*a));C[-1]+=[tuple((1-t)**3*p0+3*(1-t)**2*t*p1+3*(1-t)*t*t*p2+t**3*p3) for t in np.linspace(0,1,9)[1:]];cur=a[-1]
        elif op=='qCurveTo':
            a=list(a)
            if a[-1] is None:a=a[:-1];s=tuple((np.array(a[-1])+a[0])/2);C.append([s]);cur=s;a.append(s)
            for i,c in enumerate(a[:-1]):
                e=a[-1] if i==len(a)-2 else tuple((np.array(c)+a[i+1])/2);p0,p1,p2=map(np.array,(cur,c,e));C[-1]+=[tuple((1-t)**2*p0+2*(1-t)*t*p1+t*t*p2) for t in np.linspace(0,1,7)[1:]];cur=e
    s='';x=y=0
    for c in C:
        q=cv2.approxPolyDP(np.array(c,np.float32)[:,None],1.6,True)[:,0].round().astype(int)
        if len(q)<3:continue
        for i,(a,b) in enumerate(q):
            d=f'{a-x} {b-y}'.replace(' -','-');s+=('m' if i==0 else 'l' if i==1 else '' if d[0]=='-' else ' ')+d;x,y=a,b
        s+='z';x,y=q[0]
    return s
LA=('jost','jose','cinz','dmse','bebs');PR='구름빵집책방꽃치킨커피';H0=.86;out={};miss=[]
for k,txt in use.items():
    T=faces(k);h,mid=meas(T,'HEOLN' if k in LA else 'らめん雲' if k in('dela','yuji') else PR);S=F[k][1]*(.70 if k in LA else H0)/h;o={}
    for c in sorted(set(txt)-{' '}):
        r=find(T,c)
        if not r:miss.append((k,c));continue
        t,n=r;gs=t.getGlyphSet();q=S*1000/t['head'].unitsPerEm;o[c]=[round(gs[n].width*q)+F[k][3],path(gs,n,(q,0,0,-q,0,mid*S*1000))]
    out[k]={'e':F[k][2],'g':o};print(k,len(o),'자')
print('빠진 글자',miss);js='/* signfont.py가 만든다 — 손으로 고치지 않는다. 간판 서체 윤곽(출처·라이선스: ASSETS.md) */window.__SGF='+json.dumps(out,ensure_ascii=False,separators=(',',':'))+';\n'
open(D+'/signfont.js','w').write(js);print(len(js)//1024,'KB')
