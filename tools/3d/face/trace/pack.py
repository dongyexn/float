import json,os
D='/home/claude/fp/tr/';N=json.load(open(D+'names.json'));P=json.load(open(D+'pre.json'));T={}
for k in N:
    f=D+'out2/%s.json'%k
    if os.path.exists(f):
        try:r=json.load(open(f));T[k]={'P':r['P'],'pos':r['pos'],**({'s':r['s']} if 's' in r else {})}
        except ValueError:print('깨짐',k)
s='/* 원본 얼굴 24개를 옮긴 면(자동 생성: tools/3d/face/trace/all.py → pack.py). 단위 반 화소 */\nwindow.FACE_NAME='+json.dumps(N,ensure_ascii=False,separators=(',',':'))+';\nwindow.FACE_TR='+json.dumps(T,ensure_ascii=False,separators=(',',':'))+';\n'
open('/home/claude/fp/tr.js','w').write(s)
pr={k:{**v,'p':T[k]['pos']} for k,v in P.items() if k in T}
open('/home/claude/fp/presets3.js','w').write('/* 시작 얼굴 = 원본. p = 원본에서 잰 부위 자리 */\nFACE.F='+json.dumps(pr,ensure_ascii=False,separators=(',',':'))+';\n');print(len(T),len(s))
import gzip;print('gz',len(gzip.compress(s.encode())))
