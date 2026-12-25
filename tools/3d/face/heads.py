import sys;sys.path.insert(0,'/home/claude/fp')
from shot import go
import numpy as np,json,base64,io
from PIL import Image
B="hc:'%s',top:'반팔티',body:'%s',hr:%d,fk:54,bt:'%s',hh:.36,f:[0,.695],cam:[0,.05,4]"
H=[('가르마',2,'#4a3329','','#4d7fb5'),('댄디컷',3,'#3a2c26','','#5b9a6e'),('보브컷',4,'#5a3a2b','fem','#e08a7a'),('긴생머리',5,'#523629','fem','#5b84c4')];it=[]
for n,h,c,b,t in H:
    for cc in(c,'#00ff00'):it.append(("{"+B%(cc,t,h,b)+"}","'hide'"))
it.append(("{"+B%('#523629','#fff',2,'')+"}","'<circle cx=\"400\" cy=\"600\" r=\"40\" fill=\"#f0f\"/><circle cx=\"1648\" cy=\"600\" r=\"40\" fill=\"#f0f\"/><circle cx=\"1024\" cy=\"1200\" r=\"40\" fill=\"#f0f\"/>'"))
P=900;go(it,'/tmp/hx.png',9,P);go(it,'/tmp/hx.png',9,P)
I=np.asarray(Image.open('/tmp/hx.png').convert('RGBA')).astype(int);S=lambda i:I[:,i*P:(i+1)*P]
m=S(8);k=(m[...,0]>150)&(m[...,1]<120)&(m[...,2]>150);from scipy import ndimage as nd
l,n=nd.label(k);c=sorted([q for q in nd.center_of_mass(k,l,range(1,n+1)) if (l==l[int(q[0]),int(q[1])]).sum()>60],key=lambda q:q[1]);print(c)
sx=(c[2][1]-c[0][1])/1248;x0=c[0][1]-400*sx;sy=(c[1][0]-(c[0][0]+c[2][0])/2)/600;y0=c[1][0]-1200*sy;print('배율',sx,sy,x0,y0)
enc=lambda a:(lambda b:(Image.fromarray(a.astype(np.uint8)).save(b,'WEBP',quality=88),'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode())[1])(io.BytesIO())
o=[]
for i,(n,*_) in enumerate(H):
    a,g=S(i*2),S(i*2+1);d=np.abs(a[...,:3]-g[...,:3]).sum(-1)>26;d=nd.binary_opening(nd.binary_closing(d,iterations=2),iterations=1);h=a.copy();al=nd.gaussian_filter(d.astype(float),.8);h[...,3]=np.minimum(h[...,3],al*255);o.append([n,enc(a),enc(h)])
json.dump(dict(m=[x0/P*100,y0/P*100,sx*2048/P*100,sy*1536/P*100],h=o),open('heads.json','w'),ensure_ascii=False)
Image.fromarray(np.concatenate([S(1),S(3)],1).astype(np.uint8)).save('/tmp/hm.png')
import os
im={k:'data:image/webp;base64,'+base64.b64encode(open('/tmp/img_bak/%s.webp'%k,'rb').read()).decode() for k in json.load(open('eyes.json'))}
open('assets.js','w').write('const HEADS='+open('heads.json').read()+';\nconst ORG='+json.dumps(im)+';\n');print(os.path.getsize('assets.js'))
