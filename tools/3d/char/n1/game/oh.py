from gs import go
B="hh:.42,f:[0,.62],hc:'#6b4a3a',top:'반팔티',body:'#ece6d8'"
S=["{%s,hr:%d,ry:%s,cam:[0,.6,4],hat:'%s'}"%(B,h,r,k) for h,r,k in((0,.5,'볼캡'),(0,2.5,'볼캡'),(1,.5,'베레모'),(1,2.5,'베레모'),(2,.5,'볼캡'),(3,2.5,'볼캡'))]+["{%s,bald:true,ry:%s,cam:[0,.6,4]}"%(B,r) for r in(.5,2.5)]
go(S,'/tmp/oh.png',px=420)
