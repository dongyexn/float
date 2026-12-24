# 하관 시안 한 줄: 정면·비스듬·옆·살짝 아래에서·가르마 옆·전신 비스듬
import sys
from gs import go
B="hh:.40,f:[0,.68],hc:'#523b30',top:'반팔티',body:'#ece6d8'"
S=["{%s,hr:3,ry:%s,cam:[0,%s,4]}"%(B if r<1 else B.replace('[0,.68]','[.035,.68]'),r,c) for r,c in((0,.1),(.6,.1),(1.57,.1),(.75,-.9))]+["{%s,hr:2,ry:1.2,cam:[0,.1,4]}"%B.replace('[0,.68]','[.035,.68]'),"{hh:.56,f:[0,.5],hc:'#523b30',top:'반팔티',body:'#3d5a8a',hr:2,ry:.6,cam:[0,.5,4]}"]
go(S,'/tmp/x.png',6,360);go(S,sys.argv[1],6,360)
