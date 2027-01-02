"""스카프만 다시(요리사복·기관사복). python3 rescarf.py"""
import json;from onep import *
GJ=H+'/../n1game.json';raw=open(GJ,encoding='utf-8').read();O=json.loads(raw)['one'];J=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'))
for k,t,a in(('요리사복','오버긴',(-.0012,-.0012)),('기관사복','긴팔티',(.0035,.0005))):
    T=exact(mk(t));B=armsplit(T,t)[0];s=J(O[k]['스카프']);assert raw.count('"스카프":'+s)==1,k;n=scarf(T,B,*a);raw=raw.replace('"스카프":'+s,'"스카프":'+J(n));print(k)
open(GJ,'w',encoding='utf-8').write(raw)
