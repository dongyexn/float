cd /home/claude/new/hair; OUT=/tmp/q4.npz python3 recon4.py 2>&1 | grep "rror\|사각형\|시작"; bash qv.sh; cd ..
timeout 100 python3 zs.py /tmp/z.png '[[{"mv":"stand","ry":-1.57,"rx":0.03,"dress":true,"head":"hair","hs":"hair","face":"F12","wire":false},0,[-0.15,1.05,0],0.33],[{"ry":-1.1,"rx":0.03},0,[-0.12,1.05,0],0.33],[{"ry":-0.35,"rx":0.05},0,[0.05,1.02,0],0.33],[{"ry":-0.6,"rx":-0.25},0,[0,1.0,0],0.45],[{"ry":0,"rx":0.07},0,[0,1.13,0],0.28],[{"ry":-0.5,"rx":0.7},0,[0,1.1,0],0.42]]' 3
python3 -c "
from PIL import Image
o=Image.new('RGB',(2304,2536));o.paste(Image.open('/home/claude/new/hair/c5.png'),(0,0));o.paste(Image.open('/tmp/z.png').resize((2304,1536)),(0,1000));o.save('/tmp/zz.png')"
