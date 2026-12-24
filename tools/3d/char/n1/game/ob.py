from gs import go
B="hh:.42,f:[0,.62],hc:'#c8553a',top:'반팔티',body:'#ece6d8'"
S=["{%s,hr:%d,ry:%s,cam:[0,%s,4]}"%(B,h,r,c) for h in(0,1) for r,c in((0,.1),(1.57,.1),(3.14,.1),(2.6,1.5))]
go(S,'/tmp/ob.png',px=420)
