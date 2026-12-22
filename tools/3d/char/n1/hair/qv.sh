cd /home/claude/new/hair && python3 put.py /tmp/q4.npz hair && python3 cam.py && python3 -c "
from PIL import Image
o=Image.new('RGB',(864*4,1500))
for i,(k,y) in enumerate(dict(F=20,S=10,B=20,T=100).items()):
    o.paste(Image.open(f'ref/h{k}.png').convert('RGB').crop((0,y,864,y+750)),(i*864,0));o.paste(Image.open(f'/tmp/cam{k}.png').crop((0,y,864,y+750)),(i*864,750))
o.resize((2304,1000),3).save('c5.png')"
bash look.sh
cd /home/claude/new && timeout 100 python3 zs.py hair/w.png '[[{"mv":"stand","ry":0,"rx":0.07,"dress":true,"head":"hair","hs":"hair","face":"F12","wire":true},0,[0,1.0,0],0.52],[{"ry":-1.33,"rx":0.1},0,[0,1.0,0],0.52],[{"ry":3.14,"rx":0.15},0,[0,1.0,0],0.52],[{"ry":-0.6,"rx":0.7},0,[0,1.05,0],0.52]]' 4
cd hair && python3 -c "
from PIL import Image
o=Image.new('RGB',(2304,2616));o.paste(Image.open('c5.png'),(0,0));o.paste(Image.open('t.png').resize((1560,1040)),(0,1000));o.paste(Image.open('w.png').resize((2304,576)),(0,2040));o.save('/tmp/dd.png')"
