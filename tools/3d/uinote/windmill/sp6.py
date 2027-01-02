import sys;sys.path.insert(0,'/tmp/w')
from sp1 import run,shot,E
m=sys.argv[1];O='/tmp/w/sp6/'
if m!='prop':
    B=[{'bgMill':(3,3),'bgCafe':(3,2),'bgShop':(4,2),'observatory':(2,2)},{'cpGlamp':(2,2),'cpFire':(2,2),'cpPlay':(2,2),'bgHerb':(4,3)}][int(m)]
    L=[(k,w,d,r) for k,(w,d) in B.items() for r in (0,1)];it=[];C=[]
    for i,(k,w,d,r) in enumerate(L):
        x,y=2+(i%3)*10,2+(i//3)*10;it.append([k,x,y,r,[w,d]]);ww,dd=(d,w) if r else (w,d);C.append((k,r,x+ww/2,y+dd/2))
    print(run(['1'*30]*30,E(it))[1][:2])
    for k,r,x,y in C:shot(f'{O}{k}_{r}.png',12,16+x,16+y,560,620,63.36,True,{'ay':.68})
else:
    hp=[list('1'*20) for _ in range(20)];it=[];C=[]
    for r in range(4):
        it.append(['p93',2+r*4,3,r]);C.append(('p93',r,2.5+r*4,3.5,True));x=2+r*4
        for a in(-1,0,1):
            for b in(-1,0,1):hp[10+a][x+b]='w'
        it.append(['p94',x,10,r]);C.append(('p94',r,x+.5,10.5,.05))
    print(run([''.join(q) for q in hp],E(it))[1][:2])
    for k,r,x,y,cl in C:shot(f'{O}{k}_{r}.png',12,16+x,16+y,200,230,63.36,cl,{'ay':.72})
