cd /home/claude/new/bob && python3 paint.py; cd ../long && python3 long.py >/tmp/long.log 2>&1 || { tail -5 /tmp/long.log; exit 1; }; tail -2 /tmp/long.log
python3 ../bob/reg.py long 긴생머리 && cd ../game && python3 pack.py >/tmp/pk.log 2>&1 || tail -5 /tmp/pk.log; cd /home/claude/float/tools/3d && python3 tcli.py --reload | tail -1; cd /home/claude/new/long && python3 lv.py /tmp/l1.png
python3 lh.py /tmp/l2.png; python3 -c "
from PIL import Image
c=Image.new('RGB',(2000,2000))
c.paste(Image.open('/tmp/l1.png').convert('RGB'),(0,0));c.paste(Image.open('/tmp/l2.png').convert('RGB'),(0,1000));c.save('/tmp/l3.png')"
