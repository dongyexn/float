import sys;sys.path.insert(0,'/home/claude/new/game')
from gs import go
B="hc:'#523629',top:'반팔티',body:'#3d5a8a',hr:5,fk:54,bt:'fem'"
S=["{%s,hh:%s,f:[0,%s],ry:%s,cam:[0,%s,4]}"%(B,h,f,r,c) for h,f,r,c in((.24,.62,-1.4,.2),(.24,.74,0,.05),(.26,.80,-.5,2.6),(.2,.95,.9,1.4))]
go(S,'/tmp/x.png',4,700);go(S,'/tmp/lk.png',4,700)
