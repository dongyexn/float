# 사용자 시안(위)과 게임(아래) 정면 비교
import sys;sys.path.insert(0,'/home/claude/new/game')
from gs import go
from PIL import Image
B="hc:'#523629',top:'반팔티',body:'#3d5a8a',hr:5,fk:54,bt:'fem'"
go(["{%s,hh:.56,f:[0,.5],ry:0,cam:[0,.05,4]}"%B,"{%s,hh:.36,f:[0,.69],ry:0,cam:[0,.05,4]}"%B],'/tmp/x.png',2,900);go(["{%s,hh:.56,f:[0,.5],ry:0,cam:[0,.05,4]}"%B,"{%s,hh:.36,f:[0,.69],ry:0,cam:[0,.05,4]}"%B],'/tmp/u.png',2,900)
u=Image.open('/tmp/uref.png').convert('RGB');g=Image.open('/tmp/u.png').convert('RGB');c=Image.new('RGB',(1800,1800))
c.paste(u.resize((900,900)),(0,0));c.paste(u.crop((212,40,812,640)).resize((900,900)),(900,0));c.paste(g,(0,900));c.save('/tmp/ucmp.png')

go(["{%s,hh:.56,f:[0,.5],ry:3.14159,cam:[0,.05,4]}"%B,"{%s,hh:.26,f:[0,.28],ry:3.14159,cam:[0,.05,4]}"%B],'/tmp/x.png',2,900);go(["{%s,hh:.56,f:[0,.5],ry:3.14159,cam:[0,.05,4]}"%B,"{%s,hh:.26,f:[0,.28],ry:3.14159,cam:[0,.05,4]}"%B],'/tmp/u.png',2,900)
u=Image.open('/tmp/bref.png').convert('RGB');g=Image.open('/tmp/u.png').convert('RGB');c=Image.new('RGB',(1800,1800))
c.paste(u.resize((900,900)),(0,0));c.paste(u.crop((262,420,762,920)).resize((900,900)),(900,0));c.paste(g,(0,900));c.save('/tmp/bcmp.png')
