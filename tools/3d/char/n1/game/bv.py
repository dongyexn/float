import sys
from gs import go
B="hh:.44,f:[0,.66],hc:'#6b4632',top:'반팔티',body:'#ece6d8',hr:4,fk:2"
S=["{%s,ry:%s,cam:[0,%s,4]}"%(B,r,c) for r,c in((0,.1),(1.57,.1),(3.14,.1),(.6,.4),(2.4,.4),(.5,2.2),(3.14,3.0),(0,6))]
go(S,'/tmp/x.png',4,500);go(S,sys.argv[1],4,500)
