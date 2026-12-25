import sys,base64,io;sys.path.insert(0,'/home/claude/fp')
from shot import go
from PIL import Image
B="hc:'#523629',top:'반팔티',body:'#3d5a8a',hr:%d,fk:54,bt:'%s',hh:.27,f:[0,.76],ry:0,cam:[0,.2,4]"
A=[]
for i,k in enumerate(sys.argv[2].split()):
    im=Image.open('/mnt/user-data/outputs/facepng/v2/%s.png'%k).resize((1024,768),Image.LANCZOS);b=io.BytesIO();im.save(b,'webp',quality=92)
    u='data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode();fem=k[0]=='F';h=B%(4 if fem else 2,'fem' if fem else '')
    A+=[("{"+h+"}","'<image href=\"%s\" width=\"2048\" height=\"1536\"/>'"%u),("{"+h+"}","FACE.F.%s"%k)]
go(A,sys.argv[1],6,420)
