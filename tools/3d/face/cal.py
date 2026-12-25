import sys;sys.path.insert(0,'/home/claude/fp')
from shot import go
from PIL import Image
import numpy as np,json
B="hc:'#523629',top:'반팔티',body:'#3d5a8a',hr:2,fk:54,bt:'',hh:.27,f:[0,.76],ry:0,cam:[0,.2,4]"
G=[0,24,48,72,96,128,160,192,224,255]
C=['#%02x%02x%02x'%(g,g,g) for g in G]+['#fb9f86','#a35d24','#fdc35f','#335a63','#8acdc9','#613530','#d95f57','#ffffff','#6a5e7c','#4d3c38']
A=[("{"+B+"}","'<rect width=\"2048\" height=\"1536\" fill=\"%s\"/>'"%c) for c in C]
go(A,'/tmp/cal.png',5,480);go(A,'/tmp/cal.png',5,480)
im=np.array(Image.open('/tmp/cal.png').convert('RGB')).astype(float);R={}
for i,c in enumerate(C):
    x,y=i%5*480,i//5*480;f=lambda px,py:[int(v) for v in np.median(im[y+py-5:y+py+5,x+px-5:x+px+5].reshape(-1,3),0)]
    R[c]=[f(140,340),f(340,340),f(240,430),f(100,410)];print(c,R[c])
json.dump(R,open('/tmp/cal.json','w'))
