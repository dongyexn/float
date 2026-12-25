import base64,numpy as np
import json
T='/home/claude/float/tools/3d/node_modules/three/build/three.min.js'
now=json.load(open('now.json'));N=[]
for j,m in enumerate(now):
    e=lambda a,t:base64.b64encode(np.asarray(a).astype(t).tobytes()).decode()
    N.append(dict(name=m['name'],p=e(np.round(np.array(m['p'])/.27*16384),'<i2'),i=e(m['i'],'<u4'),uv=e(m['uv'],'<f4') if m['uv'] and j<2 else None,tex=m['tex'],side=m['side']) if m['name'] else dict(name=''))
INFO=json.load(open('info.json'));D=json.load(open('pp.json'))
s=open('view.html').read().replace('<script type="module">/*THREE*/','<script>'+open(T).read()+'</script><script type="module">').replace('/*DATA*/',json.dumps(D,separators=(',',':'))).replace('/*NOW*/',json.dumps(N,separators=(',',':'))).replace('/*INFO*/',json.dumps(INFO,ensure_ascii=False))
open('out.html','w').write(s);print(len(s)//1000,'KB')
