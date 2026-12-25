import sys;sys.path.insert(0,'/home/claude/new/game')
from gs import go
B="hc:'%s',top:'반팔티',body:'#3d5a8a',hr:5,fk:54,bt:'fem'"
S=["{%s,hh:.27,f:[0,.8],ry:%s,cam:[0,%s,4]}"%(B%h,r,c) for h,r,c in(('#523629',-1.57,.3),('#523629',2.2,.9),('#523629',-2.3,1.6),('#e8d48a',.9,1.6),('#e8d48a',-1.2,1.2),('#e8d48a',3.0,2.4),('#e8d48a',.4,3.),('#e8d48a',1.9,.1))]
go(S,'/tmp/x.png',4,640);go(S,'/tmp/nk.png',4,640)
