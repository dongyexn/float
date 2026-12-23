from gs import go
import cv2,numpy as np
from walk import fr
P=[k*.3927 for k in range(16)]
for nm,f in(('walk','false'),('run','true')):
    go(["{hh:.2,f:[0,.13],cam:[0,.05,4],hr:3,ry:1.57,bot:'슬랙스'}"]+[fr('',p,1.57,"o.g.position.y+=Q.b15Gait(o,ph,1,%s,false)*o.g.scale.y"%f,"hr:3,bot:'슬랙스'").replace("hh:.6,cam:[0,.3,4]","hh:.2,f:[0,.13],cam:[0,.05,4]") for p in P[:15]],'/tmp/g_%s.png'%nm,cols=8,px=230)
    im=cv2.imread('/tmp/g_%s.png'%nm).astype(int);bg=im[2,2];o=[]
    for i in range(16):
        c=im[i//8*230:(i//8+1)*230,i%8*230:(i%8+1)*230];m=(abs(c-bg).sum(2)>40).any(1);o.append(int(np.where(m)[0].max()))
    print(nm,o[0],[round((o[0]-v)*.4/230*1000,1) for v in o[1:]])
