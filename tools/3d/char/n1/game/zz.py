import sys
from gs import go
B="hh:.58,f:[0,.5],hc:'#523b30',top:'반팔티',body:'#ece6d8',hr:3"
S=["{%s,ry:%s,cam:[0,.1,4]}"%(B,r) for r in(1.57,.7,2.4,0)]
go(S,'/tmp/x.png',4,500);go(S,sys.argv[1],4,500)
