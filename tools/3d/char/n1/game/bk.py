from gs import go
B="hh:.30,f:[0,.68],cam:[0,.2,4],hc:'#523b30'"
go(['{hr:2}','{hr:3}'],'/tmp/x.png')
go(["{%s,hr:%d,ry:%s}"%(B,h,r) for h in(3,2) for r in(3.14,2.4,1.9)],'/tmp/bk.png',cols=3,px=560)
