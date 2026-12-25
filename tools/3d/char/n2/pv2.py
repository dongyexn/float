from pv import *;import body as B,cloth as C,sys
f,X,N,Q,I=B.body();X,(N,),Q,o,s=B.mirror(X,[N],Q);b=(X,N,Q,SK)
for i,k in enumerate(sys.argv[1:]):
    t=C.top(k);T=(t['p'],t['n'],t['q'],(.62,.74,.9) if k!='조끼' else (.85,.9,.35));draw([b,T],'/tmp/c%d.png'%i,angs=(0,35,90,150),cy=.49,hh=.18)
