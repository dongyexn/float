import json,subprocess,sys
js="""(()=>{const C=__dbg.CHR,O={};for(const t of ['반팔티','긴팔티','민소매','없음']){const z=C.rand();C.setTop(z,t);C.setBot(z,'반바지');z.shoe=true;z.vest='없음';const r=C.tpl();C.dress(r,z);r.traverse(m=>{if(!m.isMesh)return;const g=m.geometry,a=g.attributes;if(t==='없음'?m.name!=='chrBody':m.userData.cn!=='티')return;const f=x=>Array.from(x.array,v=>Math.round(v*1e5)/1e5);O[t]={p:f(a.position),n:f(a.normal),j:Array.from(a.skinIndex.array),w:f(a.skinWeight),i:Array.from(g.index.array),arms:a.arms?f(a.arms):0,dnk:a.dnk?f(a.dnk):0,dcf:a.dcf?f(a.dcf):0};});}
const s=JSON.stringify(O);window.__D=s;return s.length})()"""
json.dump([["eval",js]],open('/tmp/dd.json','w'))
T='/home/claude/dongyexn/float/tools/3d/tcli.py'
r=subprocess.run(['python3',T,'@/tmp/dd.json'],capture_output=True,text=True).stdout;print(r[:300]);n=json.loads(r.splitlines()[0])[1]
out='';CH=3000
# 큰 문자열: 3000자씩 여러 단계
i=0
while i<n:
    st=[["eval","__D.slice(%d,%d)"%(k,k+CH)] for k in range(i,min(n,i+CH*200),CH)];json.dump(st,open('/tmp/dd.json','w'))
    for l in subprocess.run(['python3',T,'@/tmp/dd.json'],capture_output=True,text=True).stdout.splitlines():
        if l.startswith('['):
            out+=json.loads(l)[1]
    i+=CH*200
open('/tmp/tees.json','w').write(out);d=json.loads(out);print({k:len(v['p'])//3 for k,v in d.items()})
