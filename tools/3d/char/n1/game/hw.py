# 보통 보는 거리: 쿼터뷰 높이, 머리색 넷
import sys
from gs import go
S=["{hh:.62,f:[0,.55],hc:'%s',top:'반팔티',body:'#ece6d8',hr:3,ry:%s,cam:[0,%s,4]}"%(c,r,y) for r,y in((2.6,3.2),(.7,3.2)) for c in('#2b2320','#6b4a3a','#c9a26b','#d9d6d2')]
go(S,'/tmp/x.png',4,400);go(S,sys.argv[1],4,400)
