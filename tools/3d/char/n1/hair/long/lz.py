# 옆머리 확대 대조: 시안(왼) / 게임(오른) — 옆, 정면 왼쪽 → /tmp/lz.png
import sys;sys.path.insert(0,'/home/claude/new/game')
from gs import go
from PIL import Image
B="hc:'#523629',top:'반팔티',body:'#3d5a8a',hr:5,fk:54,bt:'fem'"
S=["{%s,hh:.56,f:[0,.5],ry:%s,cam:[0,.05,4]}"%(B,r) for r in(-1.5708,0)]
go(S,'/tmp/x.png',2,1800);go(S,'/tmp/u.png',2,1800)
g=Image.open('/tmp/u.png').convert('RGB');o=Image.new('RGB',(2000,1000),'white')
for i,(n,ox,oy,cx) in enumerate((('S',126,61,250),('F',62,68,190))):
    t=Image.open('/tmp/t%s.png'%n).convert('RGB');b=(cx,20,cx+240,500)
    o.paste(t.crop((ox+b[0],oy+b[1],ox+b[2],oy+b[3])).resize((500,1000),3),(i*1000,0));o.paste(g.crop((i*1800+b[0]*2,b[1]*2,i*1800+b[2]*2,b[3]*2)).resize((500,1000),3),(i*1000+500,0))
o.save('/tmp/lz.png')
