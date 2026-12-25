import sys;sys.path.insert(0,'/home/claude/new/game')
from gs import go
B="hc:'#523629',top:'반팔티',body:'#3d5a8a',hr:5,fk:54,bt:'fem'"
S=["{%s,hh:%s,f:[%s,%s],ry:%s,cam:[0,%s,4]}"%(B,h,x,y,r,c) for h,x,y,r,c in((.36,0,.69,0,.05),(.36,0,.69,-1.57,.05),(.36,0,.69,-.6,.5),(.2,0,.78,0,.1),(.26,0,.26,3.14,.1),(.24,0,.5,1.2,.1),(.3,0,.8,2.5,2),(.26,0,.26,.5,.0))]
go(S,'/tmp/x.png',4,500);go(S,sys.argv[1],4,500)
