import numpy as np
from PIL import Image
G='/tmp/w/gm/';O='/home/claude/float/tools/3d/uinote/title/'
for n in'h':
    rd=lambda f:np.asarray(Image.open(G+f).convert('RGBA')).astype(np.float32);d=rd(f'g1{n}.png');A=d[...,3]>200;ys,xs=np.where(A);H,W=A.shape;print(n,W,H,'box',xs.min()/W,ys.min()/H,(xs.max()-xs.min())/W,(ys.max()-ys.min())/H,W/H)
    for s in('day','dawn','dusk','night'):
        a=d if s=='day' else rd(f'{s}_{n}.png')
        if s=='dusk':a=a*.35+d*.65
        if s=='dawn':a=a*.5+d*.5
        if s=='night':a=a*np.array([.88,.88,.92,1],np.float32)
        a=a*np.array([.90,.88,.87,1],np.float32)
        Image.fromarray(a.round().astype(np.uint8)).resize((1100,round(1100*H/W)),Image.LANCZOS).save(O+f'sign_{s}.webp',quality=86,method=6)
