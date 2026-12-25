# 판정표: 위 시안 3면, 아래 게임 화면(같은 각도 3 + 비스듬 3)
import sys
from gs import go
from PIL import Image
B="hh:.43,f:[%s,.69],hc:'#523629',top:'반팔티',body:'#3d5a8a',hr:4,fk:54"
S=["{%s,ry:%s,cam:[0,%s,4]}"%(B%x,r,c) for x,r,c in((0,0,.05),(-.045,-1.57,.05),(0,3.14,.05),(0,-.6,.5),(0,-2.4,.6),(0,-.4,2.6))]
go(S,'/tmp/x.png',3,600);go(S,'/tmp/jg.png',3,600)
r=Image.open('/home/claude/new/hair/ref/r3.png').convert('RGB').resize((1800,600));o=Image.open('/tmp/jg.png').convert('RGB');c=Image.new('RGB',(1800,1800));c.paste(r,(0,0));c.paste(o,(0,600));c.save(sys.argv[1])
