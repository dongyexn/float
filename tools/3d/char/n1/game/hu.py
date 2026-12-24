# 정수리: 바로 위·앞 위·뒤 위·옆 위
import sys
from gs import go
B="hh:%s,f:[0,%s],hc:'#6b4a3a',top:'반팔티',body:'#ece6d8',hr:%d"
S=["{%s,ry:%s,cam:[0,%s,%s]}"%(B%(hh,f,h),r,c,z) for h in(3,2) for hh,f,r,c,z in((.44,.8,3.14,8,.6),(.17,.92,3.14,8,.6),(.24,.92,3.14,4,4),(.24,.92,0,4,4),(.24,.92,1.57,4,4))]
go(S,'/tmp/x.png',5,480);go(S,sys.argv[1],5,480)
