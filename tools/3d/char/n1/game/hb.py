# 모자 밑 머리 비침 확인: 빨간 머리에 초록 모자 — 머리 넷 × 모자
import sys
from gs import go
B="hh:.42,f:[0,.68],hc:'#d02010',top:'반팔티',body:'#ece6d8'"
S=["{%s,hat:'%s',hr:%d,ry:%s,cam:[0,%s,4]}"%(B,t,h,r,c) for t in(sys.argv[2:] or ['버킷']) for r,c in((3.14,1.2),(1.57,.4)) for h in(0,1,2,3)]
go(S,'/tmp/x.png',4,450);go(S,sys.argv[1],4,450)
