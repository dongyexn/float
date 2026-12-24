from gs import go
go(['{hr:2}','{hr:3}'],'/tmp/x.png')
L=[]
for t,c in(('반팔티','#3d5a8a'),('긴팔티','#ece6d8')):
    for a,ry in((0,.0),(0,.7),(.5,.2),(1.0,.2),(1.5,.2),(1.5,3.3)):L.append("{hh:.15,f:[%s,.40],cam:[0,.1,4],ry:%s,hr:3,top:'%s',body:'%s',fx:(T,Z)=>{Z('upper_armL',%s);Z('upper_armR',%s);}}"%(-.13,ry,t,c,a,-a))
go(L,'/tmp/ap.png',cols=6,px=330)
