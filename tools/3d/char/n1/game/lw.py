# 하관 확인: 움직임·표정·옷·모자·뒷모습
import sys
from gs import go
B="hh:.42,f:[0,.66],cam:[0,.1,4],hc:'#523b30',body:'#ece6d8'"
r=lambda s:"fx:(T)=>{%s}"%s
R="const R=(n,x,y,z)=>{const b=arguments[2]};"
S=["{%s,hr:2,ry:1.57}"%B,"{%s,hr:3,ry:2.5}"%B,"{%s,hr:2,ry:3.14}"%B,"{%s,hr:3,ry:1.2,top:'셔츠'}"%B,"{%s,hr:2,ry:.35,top:'셔츠'}"%B,
"{%s,hr:3,ry:.9,pose:{head:[.35,0,0]}}"%B,"{%s,hr:3,ry:1.57,pose:{head:[-.35,0,0]}}"%B,"{%s,hr:3,ry:.5,pose:{head:[0,.6,0]}}"%B,"{%s,hr:3,ry:.2,pose:{head:[0,0,.28]}}"%B,"{%s,hr:0,ry:1.4}"%B,
"{%s,hr:1,ry:1.4,fk:3}"%B,"{%s,hr:3,ry:.4,fk:5}"%B,"{%s,hr:2,ry:.2,fk:8}"%B,"{%s,hr:3,ry:1.2,hat:'볼캡',fk:11}"%B,"{%s,bald:true,ry:1.3,top:'긴팔티'}"%B]
go(S,'/tmp/x.png',5,360);go(S,sys.argv[1],5,360)
