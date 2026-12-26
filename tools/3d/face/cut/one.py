"""한 얼굴의 눈만 다시 싸서 parts.json에 끼운다: python3 one.py M43 ..."""
import sys,json
src=open('pack.py').read();A=sys.argv[1:];sys.argv=sys.argv[:1];exec(src[:src.index('SAVE={}')])
for k in A:
    for n,d in RT.eyes(k).items():
        for t,p in d.items():put(n,t,p,'top' if t[0]=='e' else None)
from place import place
place(P);J=json.load(open('parts.json'))
for k in P:J[k].update(P[k])
json.dump(J,open('parts.json','w'),separators=(',',':'));print(list(P))
