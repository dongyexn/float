import sys
from gs import go
B="hh:.36,f:[0,.66],cam:[0,.1,4],hc:'#523b30',top:'반팔티',body:'#ece6d8'"
S=["{%s,hr:3,ry:%s}"%(B,r) for r in(0,.6,1.1)]+["{hh:.36,f:[.0,.66],cam:[0,.1,4],hc:\"#523b30\",top:\"반팔티\",body:\"#ece6d8\",hr:3,ry:-1.57}"]
go(S,'/tmp/x.png',px=420);go(S,sys.argv[1],px=420)
