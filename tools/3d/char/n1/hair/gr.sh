cd /home/claude/new/hair && QL=.8 python3 $1.py && python3 put.py && cd .. && timeout 110 python3 zs.py hair/n.png '[[{"mv":"stand","ry":0,"rx":0.0,"dress":true,"head":"hair","face":"F12"},0,[0,0.978,0],0.5],[{"ry":-1.5708},0,[0,0.978,0],0.5],[{"ry":3.14159},0,[0,0.978,0],0.5],[{"ry":-0.7,"rx":0.1},0,[0,0.978,0],0.52],[{"ry":0.0,"rx":0.9},0,[0,1.1,0],0.55],[{"ry":2.4,"rx":0.45},0,[0,1.0,0],0.53]]' 3 && python3 -c "
from PIL import Image
a=Image.open('hair/n.png');b=Image.open('hair/ref/r$2.png');o=Image.new('RGB',(2100,2100));o.paste(b,(0,0));o.paste(a,(0,700));o.save('hair/cmp.png')"
