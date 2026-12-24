# 뒷머리 위쪽(가르마 바로 밑) 확대
import sys
from gs import go
B="hh:.20,f:[0,%s],hc:'#6b4a3a',top:'반팔티',body:'#ece6d8',hr:3"
S=["{%s,ry:%s,cam:[0,%s,4]}"%(B%f,r,c) for f,r,c in((.90,3.14,.1),(.90,3.14,1.8),(.92,3.14,4.5),(.90,2.7,.8))]
go(S,'/tmp/x.png',4,600);go(S,sys.argv[1],4,600)
