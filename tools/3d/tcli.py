"""시험 서버(tsrv.py)에 단계 목록을 보낸다.
   tcli.py '<JSON 단계 목록>'   예: '[["eval","1+1"],["shot","/tmp/a.png"]]'
   tcli.py @steps.json           파일에서 읽기
   tcli.py --reload              mkplay.py로 play.html을 다시 만들고 페이지를 다시 연다(원본을 고친 뒤)
   tcli.py --stop                서버 끄기
   단계: eval · shot <경로> [대기ms] · save <식> <경로> · click <버튼 이름> · key · mouse move|down|up x y [left|right] · wait ms · reload · viewport w h.
   결과는 단계마다 [걸린 초, 값] 한 줄, 끝에 페이지 오류(있으면)."""
import socket,sys,json,os,subprocess,time
D=os.path.dirname(os.path.abspath(__file__));port=int(os.environ.get('TPORT','8765'))
arg=sys.argv[1] if len(sys.argv)>1 else '[]'
if arg=='--stop':req='stop'
elif arg=='--reload':subprocess.run([sys.executable,os.path.join(D,'mkplay.py')],check=True,stdout=subprocess.DEVNULL);req=[['reload']]
elif arg.startswith('@'):req=json.load(open(arg[1:]))
else:req=json.loads(arg)
s=socket.create_connection(('127.0.0.1',port));s.sendall((json.dumps(req)+'\n').encode());buf=b''
while not buf.endswith(b'\n'):
    c=s.recv(1<<20)
    if not c:break
    buf+=c
r=json.loads(buf.decode() or '{}')
if isinstance(r,dict):
    for o in r.get('out',[]):print(json.dumps(o,ensure_ascii=False)[:4000])
    for e in r.get('err',[]):print(e)
else:print(r)
