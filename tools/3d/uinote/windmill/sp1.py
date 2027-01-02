import sys,base64,json;sys.path.insert(0,'/tmp/w')
from t import T
import time;K=[int(time.time())%900000]
def run(hp,hl):
    K[0]+=1
    return T([["eval",f"window.__HP={json.dumps(hp)};window.__HL_={json.dumps(hl)};1"],["eval",f"(async()=>{{await __dbg.mkIsl(2,'g:resort:hand:{K[0]}:50:43',false,'kr');return 1}})()"],["wait",3500],["eval",open('/tmp/w/spr.js').read()+";1"]])
def shot(f,*a):
    r,e,_=T([["eval",f"__SP({','.join(json.dumps(x) for x in a)})"]])
    if not str(r[0]).startswith('data:'):print('X',f,str(r)[:200],e[:1]);return False
    open(f,'wb').write(base64.b64decode(r[0].split(',')[1]));return True
E=lambda it=[]:{"items":it,"path":[],"bridge":[],"flower":[],"stair":[]}
