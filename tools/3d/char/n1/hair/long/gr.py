# 결 비교: 시안 옆·앞 윗머리 확대(위) / 게임(아래) → /tmp/gr.png
import sys;sys.path.insert(0,'/home/claude/new/game')
from gs import go
from PIL import Image
B="hc:'#523629',top:'반팔티',body:'#3d5a8a',hr:5,fk:54,bt:'fem'"
S=["{%s,hh:%s,f:[0,%s],ry:%s,cam:[0,%s,4]}"%(B,h,f,r,c) for h,f,r,c in((.235,.80,-1.5708,.05),(.235,.80,0,.05),(.235,.80,-.7,1.0))]
go(S,'/tmp/x.png',3,900);go(S,'/tmp/u.png',3,900)
g=Image.open('/tmp/u.png').convert('RGB');c=Image.new('RGB',(2700,1800),'white');c.paste(g,(0,900))
k=.235/.56*900
for i,(n,cx,cy) in enumerate((('S',126+450,61+209),('F',62+450,68+209))):
    c.paste(Image.open('/tmp/t%s.png'%n).convert('RGB').crop((int(cx-k/2),int(cy-k/2),int(cx+k/2),int(cy+k/2))).resize((900,900),3),(i*900,0))
c.save('/tmp/gr.png')
