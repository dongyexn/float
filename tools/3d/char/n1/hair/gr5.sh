cd /home/claude/new/hair && OUT=/tmp/p4.npz python3 recon4.py && python3 put.py /tmp/p4.npz hair && python3 cam.py && python3 -c "
from PIL import Image
o=Image.new('RGB',(864*4,1500))
for i,(k,y) in enumerate(dict(F=20,S=10,B=20,T=100).items()):
    o.paste(Image.open(f'ref/h{k}.png').convert('RGB').crop((0,y,864,y+750)),(i*864,0));o.paste(Image.open(f'/tmp/cam{k}.png').crop((0,y,864,y+750)),(i*864,750))
o.resize((2304,1000),3).save('c5.png')"
