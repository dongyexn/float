cd /home/claude/new/hair && python3 cam.py >/dev/null && python3 -c "
from PIL import Image
o=Image.new('RGB',(2400,1200));B=[('F',560,200,250),('S',80,90,330),('S',330,330,250),('F',300,230,270)]
for i,(k,x,y,s) in enumerate(B):
    for j,f in enumerate((f'ref/h{k}.png',f'/tmp/cam{k}.png')):o.paste(Image.open(f).convert('RGB').crop((x,y,x+s,y+s)).resize((600,600),3),(i*600,j*600))
o.save('zz.png')"
