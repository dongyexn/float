# 단발 동작·모자·머리색
from gs import go
B="hh:.44,f:[0,.64],cam:[0,.3,4],hc:'#7a4a34',body:'#ece6d8',hr:4,fk:54"
S=["{%s,ry:.9,top:'셔츠',pose:{head:[.35,0,0]}}"%B,"{%s,ry:2.4,pose:{head:[.35,0,0]}}"%B,"{%s,ry:1.57,pose:{head:[-.35,0,0]}}"%B,"{%s,ry:2.6,pose:{head:[-.35,0,0]}}"%B,"{%s,ry:.3,pose:{head:[0,.6,0]}}"%B,"{%s,ry:2.8,pose:{head:[0,.6,0]}}"%B,"{%s,ry:.2,pose:{head:[0,0,.28]}}"%B,"{%s,ry:3.0,pose:{head:[0,0,.28]}}"%B]
S+=["{%s,hat:'%s',ry:%s,cam:[0,%s,4]}"%(B.replace('.64','.70').replace('#7a4a34','#d02010'),t,r,c) for t in('버킷','볼캡','베레모','페도라') for r,c in((.6,.6),(2.4,.9))]
S+=["{hh:.62,f:[0,.55],hc:'%s',top:'반팔티',body:'#ece6d8',hr:4,fk:54,ry:%s,cam:[0,%s,4]}"%(c,r,y) for r,y in((.7,3.2),(2.6,3.2)) for c in('#2b2320','#6b4a3a','#c9a26b','#d9d6d2')]
go(S,'/tmp/x.png',8,300);go(S,'/tmp/bt.png',8,300)
