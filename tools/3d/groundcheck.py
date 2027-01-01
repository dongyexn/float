"""바닥 여덟 가지에 소품·나무·집을 똑같이 놓고 뜨거나 묻힌 것을 찾는다(groundcheck.js). tsrv.py를 띄운 뒤: python3 groundcheck.py → 뜬 것이 있으면 적고 1로 끝난다.
   원본에 높이를 숫자로 박은 곳(hT+.125)이 새로 생겼는지도 본다 — 물건은 gB(칸)/__GB(칸)로 세운다."""
import json,os,re,socket,sys,glob
D=os.path.dirname(os.path.abspath(__file__));bad=[]
def T(S):
    s=socket.create_connection(('127.0.0.1',int(os.environ.get('TPORT','8765'))));s.sendall((json.dumps(S)+'\n').encode());b=b''
    while not b.endswith(b'\n'):
        c=s.recv(1<<20)
        if not c:break
        b+=c
    return json.loads(b.decode())
n={f:len(re.findall(r'hT\([^;{}]{0,40}?\)\s*\+\s*(?:\.1[23]\d?|B0|PY)\b',open(f,encoding='utf8').read())) for f in [D+'/block3d.html']+glob.glob(D+'/play/*.js')}
OK={'block3d.html':12,'65-feedback.js':2,'45-transit.js':1,'80-view.js':1,'60-save-edit.js':1,'50-shade.js':1,'36-ride.js':1}  # 지금 남은 것: 풀밭에만 나는 풀·꽃·밭 이랑·분수 광장, 철교, 이펙트
for f,c in n.items():
    k=os.path.basename(f);m=OK.get(k,0)
    if c>m:bad.append(f'{k}: 높이를 숫자로 박은 곳 {c}(허용 {m})')
r=T([['eval',open(D+'/groundcheck.js',encoding='utf8').read()],['eval','(async()=>{await __dbg.mkIsl(1,4242,true);await __lane();return 1})()'],['wait',4000],['eval','__meas()']])
t=r['out'][-1][1]
if 'grass' not in str(t):sys.exit('재지 못함: '+str(t)[:300])
for l in t.split('\n'):
    q=l.index('{');o=json.loads(l[q:])
    for g,v in o.items():
        if isinstance(v,(int,float)) and not -.08<v<.015:bad.append(f'{l[:q].strip()} @ {g}: {v:+}칸')
print('\n'.join(bad) or '모두 바닥에 앉음',*r['err'][:3]);sys.exit(1 if bad or r['err'] else 0)
