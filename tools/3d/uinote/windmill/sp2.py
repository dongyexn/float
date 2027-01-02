import json,sys;sys.path.insert(0,'/tmp/w')
from sp1 import run,shot,E
import os;os.makedirs('/tmp/w/sp',exist_ok=True)
exec(open('/tmp/zn/wm.py').read().split("s=subprocess")[0]);src=open('/tmp/zn/wm.py').read();i=src.index('P=[');exec(src[i:src.index('I=[')])
mode=sys.argv[1]
B={'myHome':(3,3),'hanok':(2,2),'cabin':(2,2),'farmhouse':(2,2),'slateHouse':(2,2),'yangok':(2,2),'yangokBlue':(2,2),'cityHome':(2,2),'country':(3,3),'petHouse':(3,3),'terraceBakery':(4,3),'pierCafe':(5,3),'bgCafe':(3,2),'bgShop':(4,2),'postOffice':(3,2),'policeBox':(3,2),'villageHall':(3,2),'villageMart':(3,2),'cinema':(4,3),'aquarium':(3,3),'chapel':(2,2),'church':(2,3),'community':(3,3),'health':(3,3),'library':(4,4),'hotel':(5,3),'motel':(5,3),'brewery':(3,2),'sawmill':(3,2),'bgMill':(3,3),'lighthouse':(2,2),'villageTree':(2,2),'bgTulip':(4,2),'bgPav':(2,2),'bellPavilion':(2,2),'silo':(2,2),'barn':(3,2),'cowshed':(4,3),'greenhouseFarm':(4,3),'gardenPondL':(4,3),'plazaF':(3,3),'templeR':(3,3),'gateP':(3,1),'playground':(3,3),'pavRest':(2,2)}
PR=[1,2,3,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,24,25,26,28,29,30,41,43,44,45,46,47,48,49,50,51,52,53,54,60,61,62,65,66,67,68,69,70,71,72,73,75,78,79,80,81,85,87,86,88,89,90,91,92]
TR=['t1','t2','t3','t4','t5','t7','t9','t10']
if mode=='base':
    H=E()
    print(run(P,H)[0]);  # 바탕 px: pt(0,0)=(1150,130.93)
    # 중심점(8.5,8) → px
    cx,cz=8.5,8;x=1150+(cx-cz)*62.225;y=130.93+(cx+cz)*29.213
    W,Hh=1800,1500;print('원점',x-W/2,y-Hh*.4);shot('/tmp/w/sp/base.png',12,16+cx,16+cz,W,Hh,88,False,{'ay':.4})
if mode=='big2':
    B={'cpGlamp':(2,2),'cpFire':(2,2),'cpPlay':(2,2),'bgClock':(2,2),'bgHerb':(4,3),'bgFount':(2,2),'rCarousel':(3,3),'market':(3,2),'stonePagoda':(1,1),'waterTower':(1,1),'observatory':(2,2),'cafe':(1,1),'icecream':(1,1),'stationery':(1,1),'petshop':(1,1),'riceMill':(1,1),'ramen':(1,1),'optician':(1,1)};mode='big'
if mode=='prop2':PR=[74,76,77,84,85,66,67,22,55,40];TR=[];mode='prop'
if mode=='big':
    L=[(k,w,d,r) for k,(w,d) in B.items() for r in (0,1)][int(sys.argv[2])*9:][:9]
    it=[];C=[]
    for i,(k,w,d,r) in enumerate(L):
        x,y=2+(i%3)*10,2+(i//3)*10;it.append([k,x,y,r,[w,d]]);ww,dd=(d,w) if r else (w,d);C.append((k,r,x+ww/2,y+dd/2))
    print(run(['1'*30]*30,E(it))[0])
    for k,r,x,y in C:shot(f'/tmp/w/sp/{k}_{r}.png',12,16+x,16+y,560,620,63.36,True,{'ay':.68})
if mode=='prop':
    L=[('p%d'%n,r) for n in PR for r in range(4)]+[(t,0) for t in TR]+[('palm',0)]
    L=L[int(sys.argv[2])*100:][:100];it=[];C=[];hp=[list('1'*31) for _ in range(31)]
    for i,(k,r) in enumerate(L):
        x,y=1+(i%10)*3,1+(i//10)*3;it.append([k,x,y,r]);C.append((k,r,x+.5,y+.5))
        if k=='palm':hp[y][x]='s'
    print(run([''.join(q) for q in hp],E(it))[0])
    for k,r,x,y in C:shot(f'/tmp/w/sp/{k}_{r}.png',12,16+x,16+y,150,190,63.36,True,{'ay':.72})
