import subprocess,sys,cv2,numpy as np
# q.py 출력 품종[:색] … → 네 각도 한 장
o=sys.argv[1];L=sys.argv[2:];A=[]
C=','.join(f"...[[.5,.14],[0,.08],[1.57,.08,3.9],[2.4,.3,3.9]].map(([ry,el,ds=3.0])=>({{n:'{l.split(':')[0]}',c:{(l+':0').split(':')[1]},ry,el,ds:ds+(ry>1&&'{l}'.startsWith('dachs')?.6:0),ty:.50}}))" for l in L)
subprocess.run(['python3','r2.py',f"{o}::shots([{C}],4,{{asp:1.1}})"])
a=cv2.imread(o);rows=len(L);h=min(1000//rows,440);cv2.imwrite(o,a[:h*rows])
