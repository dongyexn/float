# 판정용: python3 js.py <폴더> n[:c] … → 한 마리 한 장(3×2: 반측면·정면·옆 / 뒤·앉기 반측면·앉기 옆)
import subprocess,sys,cv2,os
R,*L=sys.argv[1:];os.makedirs(R,exist_ok=True)
L=L or 'mix shiba jindo corgi poodle bichon dachs husky golden bull kshort kshort:3 siam persian munch fold'.split();A=[]
for l in L:
    n,c=(l.split(':')+['0'])[:2];x='+.45' if n=='dachs' else '';C=','.join(f"{{n:'{n}',c:{c},a:'{a}',sec:2.5,ry:{ry},el:{el},ds:{ds}{x},ty:.50}}" for a,ry,el,ds in(('stand',.55,.14,3.3),('stand',0,.08,3.3),('stand',1.57,.08,3.6),('stand',2.45,.25,3.6),('sit',.55,.14,3.3),('sit',1.57,.08,3.5)))
    A.append(f"{R}/{n}{c if c!='0' else ''}.png::shots([{C}],3,{{asp:.94}})")
subprocess.run(['python3','r2.py',*A],stdout=subprocess.DEVNULL)
