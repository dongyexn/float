# 뒷머리 면 확인: 새 머리 둘을 뒤·비스듬한 뒤·옆·아래에서 크게
import sys
from gs import go
B="hh:.27,f:[%s,.70],hc:'#6b4a3a',top:'반팔티',body:'#ece6d8',hr:%d"
S=["{%s,ry:%s,cam:[0,%s,4]}"%(B%(f,h),r,c) for h in(3,2) for f,r,c in((0,3.14,.1),(0,2.5,.1),(-.05,1.9,.1),(0,2.9,-1.2))]
go(S,'/tmp/x.png',4,600);go(S,sys.argv[1],4,600)
