import sys
from gs import go
B="hh:.40,f:[0,.68],hc:'#2b2320',top:'반팔티',body:'#ece6d8'"
S=["{%s,hr:3,ry:%s,sk:'%s',cam:[0,%s,4]}"%(B,r,k,c) for k in('#f8e3d2','#d39f7a','#86573b','#593726') for r,c in((0,.1),(.7,.1),(.75,-1.6))]
go(S,'/tmp/x.png',6,350);go(S,sys.argv[1],6,350)
