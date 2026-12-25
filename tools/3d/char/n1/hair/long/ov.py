# 정면 겹쳐 보기: 시안 / 게임 / 게임 위 시안 윤곽 → /tmp/ov.png (3배, 시안 (250,60)부터)
import sys;sys.path.insert(0,'/home/claude/new/game')
from gs import go
from PIL import Image
import numpy as np
B="hc:'#523629',top:'반팔티',body:'#3d5a8a',hr:5,fk:54,bt:'fem'"
go(["{%s,hh:.56,f:[0,.5],ry:0,cam:[0,.05,4]}"%B],'/tmp/x.png',1,1800);go(["{%s,hh:.56,f:[0,.5],ry:0,cam:[0,.05,4]}"%B],'/tmp/ug.png',1,1800)
g=Image.open('/tmp/ug.png').convert('RGB');t=Image.open('/tmp/tF.png').convert('RGB')
b=(60,20,330,500);T=t.crop((62+b[0],68+b[1],62+b[2],68+b[3])).resize((810,1440),3);G=g.crop(tuple(v*2 for v in b)).resize((810,1440),3)
A=np.array(G).astype(int);import scipy.ndimage as nd;l=nd.gaussian_filter(np.array(T.convert('L')).astype(float),1.5);e=np.hypot(nd.sobel(l,0),nd.sobel(l,1))>45;A[e]=(0,230,255)
o=Image.new('RGB',(2430,1440));o.paste(T,(0,0));o.paste(G,(810,0));o.paste(Image.fromarray(A.astype('uint8')),(1620,0));o.save('/tmp/ov.png')

# v4: 3/4·옆 확대 → /tmp/ov2.png
S=["{%s,hh:.56,f:[0,.5],ry:%s,cam:[0,.05,4]}"%(B,r) for r in(-.45,-.8,-1.5708)]
go(S,'/tmp/ug2.png',3,1500);q=Image.open('/tmp/ug2.png').convert('RGB');W=Image.new('RGB',(2400,1000))
for i in range(3):W.paste(q.crop((i*1500+330,60,i*1500+1130,1060)),(i*800,0))
W.save('/tmp/ov2.png')
