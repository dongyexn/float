# 두 단계 살 음영 시험(게임 재질은 안 고침): 완만한 그늘 구간의 면 방향을 '밝은 쪽'과 '그늘 쪽' 둘로만 나눈다
import sys
from gs import go
B="hh:.40,f:[0,.68],hc:'#523b30',top:'반팔티',body:'#ece6d8'"
C=["{%s,hr:3,ry:%s,cam:[0,%s,4]"%(B if r<1 else B.replace('[0,.68]','[.035,.68]'),r,c) for r,c in((0,.1),(.6,.1),(1.57,.1),(.75,-.9),(2.3,.1),(2.9,.1))]+["{hh:.56,f:[0,.5],hc:'#523b30',top:'반팔티',body:'#3d5a8a',hr:2,ry:.6,cam:[0,.5,4]"]
S=[c+"}" for c in C]
go(S,'/tmp/x.png',7,420);go(S,sys.argv[1],7,420)
