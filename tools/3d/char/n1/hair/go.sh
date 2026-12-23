cd /home/claude/new/hair; bash gr5.sh 2>&1 | grep "rror\|전체" ; bash zoom.sh; bash look.sh; python3 -c "
from PIL import Image
a=Image.open('zz.png').crop((0,0,1200,1200));b=Image.open('t.png').crop((0,0,2100,1400)).resize((1800,1200));o=Image.new('RGB',(3000,1200));o.paste(a,(0,0));o.paste(b,(1200,0));o.save('/tmp/cc.png')"
