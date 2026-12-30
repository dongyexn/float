"""돌을 뺀 자리: 섬 끝 폭포가 물길보다 좁아 생기는 틈을, 폭포를 둑까지 넓혀(제 무늬를 거울로) 덮는다. mini.png 2100x1950 전용."""
import sys,cv2,numpy as np
p=sys.argv[1];o=cv2.imread(p,-1).astype(np.float32);a=o.copy();B,G,R=o[...,0],o[...,1],o[...,2]
bank=((B<.72*R)&(np.maximum(R,G)>70)&(o[...,3]>200)).astype(np.uint8);bank=cv2.morphologyEx(bank,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)).astype(np.float32)
bank[1026:,:464]=0;bank[1046:]=0;bank=cv2.GaussianBlur(bank,(3,3),0)
def mir(y,ax,xs):
    u=np.where(xs>ax,2*ax-xs,xs);return o[y,u]
for y in range(984,1500):
    end=465.5+(y-984)*.004;xs=np.arange(426,int(end)+1);k=np.clip((y-1014)/22,0,1);k=k*k*(3-2*k)
    c=mir(y,429,xs)*(1-k)+mir(y,447,xs)*k
    s=np.clip((xs-426)/4,0,1)*np.clip((y-984)/5,0,1);e=np.clip(end-xs+.5,0,1)
    m=(s*e*(1-bank[y,xs]))[:,None];ca=c[:,3:]/255;ba=o[y,xs][:,3:]/255
    if y>=1046:                               # 옅어진 물은 원래 있던 것 위에 겹친다
        soil=(ba>.9)&(o[y,xs][:,2:3]>o[y,xs][:,:1]);mix=np.concatenate([c[:,:3]*ca+o[y,xs][:,:3]*(1-ca),np.full_like(ca,255)],1)
        c=np.where(soil,mix,np.where(ba>=ca,o[y,xs],c))
    a[y,xs]=o[y,xs]*(1-m)+c*m
cv2.imwrite(p,np.clip(a,0,255).astype(np.uint8))
