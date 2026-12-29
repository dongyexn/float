cd /home/claude/float/tools/3d
for q in port:bay resort:round farm:round; do k=${q%%:*}; s=${q##*:}
nohup python3 tsrv.py --w 900 --h 600 > /tmp/w/ts_$k.log 2>&1 &
for i in $(seq 60); do sleep 3; grep -q READY /tmp/w/ts_$k.log && break; done
python3 - $k $s <<'P'
import sys,json
k,s=sys.argv[1:]
c=open('/tmp/w/cap14.js').read()
json.dump([["eval","localStorage.clear();const q=JSON.stringify({cur:1,slots:{1:{seed:'g:%s:%s:5:80:41',sty:'kr',t:Date.now(),name:'x'}}});localStorage.setItem('isle3d-meta',q);localStorage.setItem('isle3d-meta-bak',q);1"%(k,s)],["reload"],["eval",c+";1"],["eval","JSON.stringify([__dbg.GS().N,localStorage.getItem('isle3d-meta')])"]]+[["save","__TT(%s,{w:1100,h:850,f:15,d:300*__dbg.GS().N/96,y:-6})"%t,"/tmp/w/day/%s_%s.png"%(k,n)] for n,t in(('dawn',6.5),('day',11),('dusk',17.9),('night',21.5))],open('/tmp/w/sT.json','w'))
P
python3 tcli.py @/tmp/w/sT.json; python3 tcli.py --stop; sleep 4; done; echo ALLDONE
