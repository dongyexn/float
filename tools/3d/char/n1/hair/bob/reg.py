"""등록: hairs/bob.json (가르마와 같은 꼴 + 그늘 ao, 그림 배율 ts)"""
import numpy as np,json,base64
b=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode();z=np.load('/tmp/bob.npz');V=z['V']-[0,.015,0];a=1-.40*np.clip((z['AO']-.35)/.6,0,1);a=a*np.where(np.array([n.startswith('밑머리') for n in z['names']])[z['K']],.95,1.);a=np.where(np.array([n.endswith('_턱') for n in z['names']])[z['K']],np.maximum(a,.94),a)
a=np.where(np.array([n=='뒷머리' for n in z['names']])[z['K']],(1-(1-a)*.55)*.80,a);a=np.where(np.array([n.startswith('뒤사') for n in z['names']])[z['K']],a*.88,a)
col=np.array([.105,.062,.046])*.74
m=dict(n=len(V),p=b(np.round(V*20000).astype('<i2')),i=b(z['F'].astype('<u2')),no=b(np.round(z['N']*127).astype('i1')),uv=b(np.round(np.clip(z['UV'],0,1)*65535).astype('<u2')),sw=b(np.uint8(np.clip(z['SW'],0,1)*255)),k=b(z['K'].astype('u1')),ao=b(np.uint8(np.clip(a,0,1)*255)),lk=[],col=col.tolist(),nf=len(z['F']),nq=len(z['Q']))
D='/home/claude/float/tools/3d/char/n1/hairs/';json.dump(dict(id='bob',name='단발',body='N1',ts=2.2,ro=1.,kc=.70,mesh=m,texture='data:image/jpeg;base64,'+base64.b64encode(open('/tmp/bpaint.jpg','rb').read()).decode()),open(D+'bob.json','w'),ensure_ascii=False)
import os;print(os.path.getsize(D+'bob.json'),len(z['Q']))
