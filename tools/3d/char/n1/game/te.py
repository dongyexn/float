from gs import go
go(['{hr:2}','{hr:3}'],'/tmp/x.png')
B="hh:.18,cam:[0,.25,4],hr:3,f:[0,.40]"
UP="fx:(T,Z)=>{Z('upper_armL',%s);Z('upper_armR',%s);}"
go(["{%s,ry:%s,top:'%s',body:'%s'}"%(B,r,t,c) for t,c in(('반팔티','#ece6d8'),('긴팔티','#3d5a8a'),('민소매','#ece6d8')) for r in(0,.7,3.14)]+["{%s,ry:.3,top:'%s',body:'#ece6d8',%s}"%(B,t,UP%(a,b)) for t,a,b in(('반팔티','1.2,0','-1.2,0'),('긴팔티','1.2,0','-1.2,0'),('반팔티','0,-1.2','0,.9'))],'/tmp/te.png',cols=3,px=480)
B="hh:.13,cam:[0,.05,4],hr:3"
go(["{%s,f:[0,.23],bot:'%s'}"%(B,b) for b in('슬랙스','스트레이트진','반바지')]+["{%s,f:[0,.23],bot:'%s',ry:.6}"%(B,b) for b in('슬랙스','스트레이트진','반바지')],'/tmp/cr.png',cols=3,px=460)
