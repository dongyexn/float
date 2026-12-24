from gs import go
B="hh:.24,top:'반팔티',body:'#ece6d8',hr:4,fk:54,hc:'#6b4632'"
S=["{%s,hat:'%s',f:[%s,.80],ry:%s,cam:[0,%s,4]}"%(B,t,x,r,c) for t in('베레모','페도라') for x,r,c in((0,.6,.6),(0,0,.1),(0,1.4,.3),(0,-.9,.4))]
go(S,'/tmp/x.png',4,480);go(S,'/tmp/hat.png',4,480)
