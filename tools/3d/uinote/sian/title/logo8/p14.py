import re,numpy as np
from PIL import Image
R=[]
for k,n in zip('abc','123'):
    i=Image.open(f'/tmp/w/n8/f{n}.png').convert('RGBA');i=i.crop(i.getchannel('A').point(lambda v:255*(v>8)).getbbox())
    a=np.asarray(i).astype(np.float32);c=a[...,:3]/255;c=1-(1-c)**1.22;g=c.mean(-1,keepdims=True);c=np.clip(g+(c-g)*1.08,0,1);a[...,:3]=c*255;Image.fromarray(a.round().astype(np.uint8)).save(f'/tmp/w/gm/lg{k}.png');R.append(round(i.width/i.height,4))
print(R);s=open('proto.html').read()
s=re.sub(r"LR=\{[^}]*\}","LR={a:%s,b:%s,c:%s}"%tuple(R),s);i=s.index('<div id="pk">');j=s.index('</div>',i)+6
s=s[:i]+'<div id="pk"><button data-l="a">1 살구</button><button data-l="b">2 산호</button><button data-l="c">3 꿀</button></div>'+s[j:]
s=s.replace("rw*1.06:rw*1.2","rw*.94:rw*1.04");open('proto.html','w').write(s)
