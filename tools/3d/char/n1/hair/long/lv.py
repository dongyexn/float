# 긴머리 점검표: 온몸 8방향 + 머리 3면·비스듬
import sys;sys.path.insert(0,'/home/claude/new/game')
from gs import go
HR=sys.argv[2] if len(sys.argv)>2 else '5'
B="hc:'#523629',top:'반팔티',body:'#3d5a8a',hr:%s,fk:54,bt:'fem'"%HR
S=["{%s,hh:.56,f:[0,.5],ry:%s,cam:[0,%s,4]}"%(B,r,c) for r,c in((0,.05),(-1.57,.05),(3.14,.05),(-.6,.5),(-2.4,.6),(3.14,1.6),(-.5,2.4),(1.2,.3))]
go(S,'/tmp/x.png',4,500);go(S,sys.argv[1],4,500)
