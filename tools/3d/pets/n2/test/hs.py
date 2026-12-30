import subprocess,sys,json,cv2
o,*L=sys.argv[1:];D=json.load(open('/home/claude/float/tools/3d/pets/n2/pets2.json'));L=L or list(D)
I=[]
def shot(L,f,cols):
    C=[]
    for l in L:
        n,c=(l.split(':')+['0'])[:2];y=D[n]['J']['_hc'][1]*1.0;z=D[n]['J']['_hc'][2]
        for ry in(1.57,.0,.62):
            import math
            C.append(f"{{n:'{n}',c:{c},a:'stand',sec:1,ry:{ry},el:.06,ds:{2.05},ty:{y+.02:.3f},tz:{z+.04:.3f}}}")
    subprocess.run(['python3','r2.py',f"{f}::shots([{','.join(C)}],{cols},{{asp:.94}})"])
for i in range(0,len(L),8):shot(L[i:i+8]+(L[:8-len(L[i:i+8])] if len(L)>8 else []),o.replace('.png',f'{i//8}.png'),6)
