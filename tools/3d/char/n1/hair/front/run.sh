cd /home/claude/new/front && python3 front.py /tmp/g0.json /home/claude/float/tools/3d/char/n1/hairs/garma.json && cd ../game && python3 pack.py|tail -1 && python3 patch.py && python3 patch2.py; (cd /home/claude/float/tools/3d;python3 tcli.py --reload); python3 gf.py;python3 gc.py
python3 -c "
from PIL import Image
a=Image.open('/tmp/gf.png').convert('RGB')
s=Image.new('RGB',(1600,1600))
for i,b in enumerate([(100,70,340,310),(640,460,880,700),(560,20,880,340),(120,460,360,700)]):s.paste(a.crop(b).resize((800,800),3),(i%2*800,i//2*800))
s.save('/tmp/z.png')"
