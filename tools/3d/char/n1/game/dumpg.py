"""게임 안에서 입힌 옷·몸의 새 몸 좌표를 뜬다 → /tmp/dg.npz"""
import json,subprocess,base64,numpy as np
js=r"""(()=>{const b=a=>{const u=new Uint8Array(a.buffer.slice(a.byteOffset,a.byteOffset+a.byteLength));let s='';for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode.apply(null,u.subarray(i,i+8192));return btoa(s);};const R={};
for(const [t,bo] of [['반팔티','슬랙스'],['긴팔티','스트레이트진'],['민소매','반바지']]){const o=__dbg.chShot({obj:1,hr:3,top:t,bot:bo,shoe:false});o.g.traverse(m=>{if(!m.isSkinnedMesh)return;const g=m.geometry,A=g.attributes;if(!A.position||A.position.count>9000)return;const k=t+'/'+(m.name||'')+A.position.count;const e={i:b(Uint32Array.from(g.index.array))};for(const q of['position','normal','op','rc','skinWeight'])if(A[q])e[q]=b(Float32Array.from(A[q].array));if(A.skinIndex)e.skinIndex=b(Float32Array.from(A.skinIndex.array));e.at=Object.keys(A).join(',');R[k]=e;});}
return JSON.stringify(R);})()"""
json.dump([["save","(()=>{const s=%s;return 'data:,'+btoa(unescape(encodeURIComponent(s)));})()"%js,"/tmp/dg.json"]],open('/tmp/dg_s.json','w'))
print(subprocess.run(['python3','/home/claude/float/tools/3d/tcli.py','@/tmp/dg_s.json'],capture_output=True,text=True).stdout[-400:])
d=json.load(open('/tmp/dg.json'));o={}
for k,e in d.items():
    print(k,e['at'])
    for q,v in e.items():
        if q!='at':o[k+'|'+q]=np.frombuffer(base64.b64decode(v),'<u4' if q=='i' else '<f4')
np.savez('/tmp/dg.npz',**o)
