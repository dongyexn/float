import sys;from gs import go
go(['{hr:2}','{hr:3}'],'/tmp/x.png')
B="hh:.34,f:[0,.72],cam:[0,%s,4],hc:'#523b30'"
go(["{%s,hr:2,ry:%s}"%(B%c,r) for r,c in((0,.2),(.5,.2),(1.0,.2),(1.57,.2),(0,2.2),(.6,2.6),(2.2,1.))]+["{%s,hr:3,ry:.5}"%(B%.2)],'/tmp/gf.png',px=440)
