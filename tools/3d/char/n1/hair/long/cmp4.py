# 사용자 시안 넷(위)과 게임(아래)을 같은 배율로: 앞·옆·뒤·위 → /tmp/c4.png
import sys;sys.path.insert(0,'/home/claude/new/game')
from gs import go
from PIL import Image
B="hc:'#523629',top:'반팔티',body:'#3d5a8a',hr:%s,fk:54,bt:'fem'"%(sys.argv[1] if len(sys.argv)>1 else 5)
S=["{%s,hh:.56,f:[0,.5],ry:%s,cam:[0,%s,4]}"%(B,r,c) for r,c in((0,.05),(-1.5708,.05),(3.14159,.05),(3.14159,4.2))]
go(S,'/tmp/x.png',4,900);go(S,'/tmp/u.png',4,900)
g=Image.open('/tmp/u.png').convert('RGB');c=Image.new('RGB',(3600,1800));c.paste(g,(0,900))
for i,(k,o) in enumerate((('F',(62,68)),('S',(126,61)),('B',(62,70)),('T',(62,90)))):c.paste(Image.open('/tmp/t%s.png'%k).convert('RGB').crop((*o,o[0]+900,o[1]+900)),(i*900,0))
c.save('/tmp/c4.png');c.crop((0,0,1800,1800)).save('/tmp/c4a.png');c.crop((1800,0,3600,1800)).save('/tmp/c4b.png')
