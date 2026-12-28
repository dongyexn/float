"""메뉴의 건물·조경·소품을 평평한 빈 섬에 하나씩 놓아 보고, 공중에 뜬 덩어리를 찾는다.
   tsrv.py를 띄운 뒤: python3 floatcheck.py [시작 끝] [한 번에 놓을 수=4]   → 이름 [x, 땅에서 높이, z, 폭, 높이, 깊이]
   페이지가 메모리로 죽으면 tsrv.py를 다시 띄우고 멈춘 번호부터 이어서 돌린다. 놓을 때 튀는 꽃잎·주민 머리(.3칸, 높이 .66)는 걸러 읽는다."""
import json,os,socket,sys
D=os.path.dirname(os.path.abspath(__file__));A=[int(v) for v in sys.argv[1:]]
def T(S):
    s=socket.create_connection(('127.0.0.1',int(os.environ.get('TPORT','8765'))));s.sendall((json.dumps(S)+'\n').encode());b=b''
    while not b.endswith(b'\n'):
        c=s.recv(1<<20)
        if not c:break
        b+=c
    return [o[1] if isinstance(o,list) and len(o)>1 else o for o in json.loads(b.decode())['out']]
n=T([["eval","(async()=>{await __dbg.mkIsl(1,4242,true);return 1})()"],["wait",6000],["eval",open(D+'/floatcheck.js').read()],["eval","__flat()"],["wait",3000],["eval","__dbg.cz(-1);__mkA()"]])[-1]
i,e,k=(A+[0,n,4][len(A):])[:3]
while i<min(e,n):
    r=T([["eval",f"__put({i},{k})"],["wait",2500],["eval",f"JSON.stringify(__A.slice({i},{i+k}).map(a=>__aud(a)))"]])
    if not str(r[2]).startswith('['):sys.exit(f'{i}번에서 멈춤: {str(r[2])[:120]}')
    for q in json.loads(r[2]):
        F=[f for f in q['F'] if f[6]>=17 and not(f[1]<.12 and f[4]<.07)]
        if F:print(q['n'],q['k'],[f[:6] for f in F[:4]],flush=True)
    i+=k
print('끝',n)
