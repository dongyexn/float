# 옆모습 크게(왼·오른) → /tmp/side.png
import sys;sys.path.insert(0,'/home/claude/new/game')
from gs import go
B="hc:'#523629',top:'반팔티',body:'#3d5a8a',hr:5,fk:54,bt:'fem'"
S=["{%s,hh:.56,f:[0,.5],ry:%s,cam:[0,%s,4]}"%(B,r,c) for r,c in((-1.5708,.05),(-1.1,.3),(-2.0,.3))]
go(S,'/tmp/x.png',3,900);go(S,'/tmp/side.png',3,900)
