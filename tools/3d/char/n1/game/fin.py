from gs import go
go(['{hr:2}','{hr:3}'],'/tmp/x.png')
L=[]
for h,r,t,b,c in((3,0,'반팔티','슬랙스','#3d5a8a'),(2,.6,'반팔티','스트레이트진','#ece6d8'),(3,1.57,'긴팔티','반바지','#26324a'),(2,.3,'셔츠','슬랙스','#ece6d8')):L.append("{hh:.62,cam:[0,.35,4.5],hr:%d,ry:%s,top:'%s',bot:'%s',pant:'#3a3d45',body:'%s',hc:'#523b30'}"%(h,r,t,b,c))
for h,r,t,f in((3,.6,'반팔티',"o.g.position.y+=Q.b15Gait(o,1.4,1,false,false)*o.g.scale.y"),(2,.9,'반팔티',"o.g.position.y+=Q.b15Gait(o,1.4,1,true,false)*o.g.scale.y"),(3,.3,'반팔티',"Z('upper_armR',-1.7);Z('forearmR',-.5)"),(2,.4,'민소매',"Q.b15Sit(o)")):L.append("{hh:.62,cam:[0,.35,4.5],hr:%d,ry:%s,top:'%s',bot:'슬랙스',pant:'#3a3d45',body:'#3d5a8a',hc:'#523b30',fx:(T,Z,o,Q)=>{%s}}"%(h,r,t,f))
go(L,'/tmp/fin.png')
