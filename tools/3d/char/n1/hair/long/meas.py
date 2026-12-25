# 시안 윤곽을 머리 단위로 잰다
import numpy as np
from PIL import Image
def hair(p):
    a=np.asarray(Image.open(p).convert('RGB')).astype(int);r,g,b=a[...,0],a[...,1],a[...,2]
    return (r-b>12)&(r<185)&(g<130)&(r-g>8), (np.abs(a-a[5,5]).sum(-1)>40)
if __name__=='__main__':
    F,Fa=hair('/tmp/tF.png');S,Sa=hair('/tmp/tS.png');B,_=hair('/tmp/tB.png')
    print('front: py y half | side: y zf zb | back')
    for py in range(84,745,12):
        f=np.where(F[py+0])[0];s=np.where(S[py])[0];b=np.where(B[py])[0]
        o=[py]
        o+= [round(1.452-.0019*(py-73),3),f.min(),f.max(),round((f.max()-f.min())/2*.00188,3)] if len(f) else ['-']*4
        o+= [round(1.452-.0019*(py-64),3),s.min(),s.max(),round(.430+(-11-(s.min()-312))*.001875,3),round(.430+(-11-(s.max()-312))*.001875,3)] if len(s) else ['-']*5
        o+= [b.min(),b.max(),round((b.max()-b.min())/2*.00188,3)] if len(b) else []
        print(*o)
