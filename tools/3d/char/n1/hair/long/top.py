# 정수리·옆·3/4 확대 → /tmp/top.png
import sys;sys.path.insert(0,'/home/claude/new/game')
from gs import go
from PIL import Image
B="hc:'#523629',top:'반팔티',body:'#3d5a8a',hr:5,fk:54,bt:'fem'"
S=["{%s,hh:.36,f:[0,.74],ry:%s,cam:[0,%s,%s]}"%(B,a,c,z) for a,c,z in((0,4,1.2),(-.9,.35,4),(-1.5708,.05,4),(0,.05,4),(-.6,2.6,3),(3.1416,2.6,3))]
go(S,'/tmp/x.png',3,800);go(S,'/tmp/top.png',3,800)
