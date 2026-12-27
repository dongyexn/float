import subprocess,cv2,numpy as np,sys,os
R=sys.argv[1];os.makedirs(R,exist_ok=True)
L=['dog','cat','mix','shiba','corgi','poodle','bichon','dachs','husky','golden','bull','kshort:0','kshort:3','siam','persian','munch','fold']
A=[]
for l in L:
    n,c=(l.split(':')+['0'])[:2]
    A.append(f"{R}/{n}{'_tuxedo' if c=='3' else ''}.png::shots([[.45,.15],[0,.08],[1.57,.08,3.9],[2.35,.3,3.9]].map(([ry,el,ds=3.0])=>({{n:'{n}',c:{c},ry,el,ds:ds+(ry>1&&'{n}'==='dachs'?.6:0),ty:.50}})),4,{{asp:1.1}})")
subprocess.run(['python3','r2.py',*A])
for f in os.listdir(R):
    a=cv2.imread(f'{R}/{f}');cv2.imwrite(f'{R}/{f}',a[:440])
ims=[cv2.resize(cv2.imread(f"{R}/{l.split(':')[0]}{'_tuxedo' if l.endswith(':3') else ''}.png"),(800,220)) for l in L]
if len(ims)%2:ims.append(ims[-1]*0+255)
cv2.imwrite(f'{R}/_all.jpg',np.vstack([np.hstack(ims[i:i+2]) for i in range(0,len(ims),2)]))
