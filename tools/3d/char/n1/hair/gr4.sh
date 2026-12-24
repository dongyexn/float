cd /home/claude/new/hair && QL=.8 RING=${RING:-99} OUT=/tmp/perm${ST}.npz python3 $1.py && python3 put.py /tmp/perm${ST}.npz hair && cd .. && timeout 100 python3 zs.py hair/n${ST}.png '[[{"mv":"stand","ry":0,"rx":0,"dress":true,"head":"hair","hs":"hair","face":"F12"},0,[0,1.012,0],0.5],[{"ry":-1.5708},0,[0,1.012,0],0.5],[{"ry":3.14159},0,[0,1.012,0],0.5],[{"ry":-0.7,"rx":0.1},0,[0,0.978,0],0.52],[{"ry":0,"rx":0.9},0,[0,1.1,0],0.55],[{"ry":2.4,"rx":0.45},0,[0,1.0,0],0.53]]' 3; python3 -c "
from PIL import Image
a=Image.open('hair/n${ST}.png');b=Image.open('hair/ref/r${ST}.png');o=Image.new('RGB',(2100,2100));o.paste(b,(0,0));o.paste(a,(0,700));o.save('hair/cc${ST}.png')"

cd /home/claude/new/hair; python3 -c "
from PIL import Image
r=Image.open('ref/r${ST}.png').convert('RGB');n=Image.open('n${ST}.png').convert('RGB');o=Image.new('RGB',(2100,1400))
for i,(k,x,y,s) in enumerate([(0,150,20,350),(1,30,30,420),(2,90,200,300)]):
    o.paste(r.crop((k*700+x,y,k*700+x+s,y+s)).resize((700,700),3),(i*700,0));o.paste(n.crop((k*700+x,y,k*700+x+s,y+s)).resize((700,700),3),(i*700,700))
o.save('z${ST}.png')"
