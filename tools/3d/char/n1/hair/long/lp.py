import sys;sys.path.insert(0,'/home/claude/new/game')
from gs import go
B="hc:'#6b4632',top:'반팔티',body:'#ece6d8',hr:5,fk:2,bt:'fem'"
F="hh:.56,f:[0,.5]"
P=[("fx:(T,Z)=>{T('head',.35)}",-1.3,.2),("fx:(T,Z)=>{T('head',-.3)}",-1.3,.2),("fx:(T,Z,o)=>{o.B.head.b.rotateY(.8)}",0,.3),("fx:(T,Z,o)=>{o.B.head.b.rotateY(.8)}",2.6,.6),("fx:(T,Z,o)=>{o.B.head.b.rotateZ(.3)}",0,.2),
("fx:(T,Z)=>{T('upper_armL',.7);T('upper_armR',-.7);T('thighL',-.5);T('thighR',.5)}",-1.2,.3),("fx:(T,Z)=>{T('upper_armL',.7);T('upper_armR',-.7);T('thighL',-.5);T('thighR',.5)}",.5,.5),("fx:(T,Z)=>{Z('upper_armL',1.4);Z('upper_armR',-1.4)}",0,.2)]
S=["{%s,%s,ry:%s,cam:[0,%s,4],%s}"%(B,F,r,c,p) for p,r,c in P]
S+=["{%s,hh:.42,f:[0,.62],ry:%s,cam:[0,.6,4],hat:'%s',hc:'#c01818'}"%(B.replace("hc:'#6b4632',",''),r,h) for h in('버킷','볼캡','베레모','페도라') for r in(.6,2.6)]
S+=["{%s,%s,ry:%s,cam:[0,1.6,4],hc:'%s'}"%(B.replace("hc:'#6b4632',",''),F,r,h) for r,h in((.5,'#1d1b1e'),(2.6,'#1d1b1e'),(.5,'#e0c070'),(2.6,'#e0c070'),(.5,'#d8d6d6'),(2.6,'#d8d6d6'),(.5,'#d98aa0'),(2.6,'#d98aa0'))]
go(S,'/tmp/x.png',8,300);go(S,sys.argv[1],8,300)
