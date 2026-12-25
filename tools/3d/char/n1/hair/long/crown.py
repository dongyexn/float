# 윗머리 결 확대 → /tmp/crown.png
import sys;sys.path.insert(0,'/home/claude/new/game')
from gs import go
B="hc:'#523629',top:'반팔티',body:'#3d5a8a',hr:5,fk:54,bt:'fem'"
S=["{%s,hh:.17,f:[%s,.90],ry:%s,cam:[0,%s,%s]}"%(B,fx,a,c,z) for a,c,z,fx in((0,3.2,3,0),(-.75,1.6,4,0),(.75,1.6,4,0),(3.1416,3.2,3,0))]
go(S,'/tmp/x.png',4,1000);go(S,'/tmp/crown.png',4,1000)
