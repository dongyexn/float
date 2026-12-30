"""시안 스케치(빨강)를 결과 위에 겹쳐 본다: python3 over.py <4면 렌더 4000×1000: 앞·옆·뒤·위> <나갈 그림> — 렌더는 base.VW 카메라"""
import sys,cv2,numpy as np,base
from skimage.morphology import skeletonize,remove_small_objects
def lines(im,th=2.2,k=2.2):      # 밝기의 골(가닥 사이 그늘)만 한 줄로
    L=cv2.bilateralFilter(cv2.cvtColor(im,cv2.COLOR_BGR2LAB)[...,0].astype(np.float32),7,12,5);best=np.zeros(L.shape,np.float32)
    for s in(k,k*1.8):
        g=cv2.GaussianBlur(L,(0,0),s);xx,yy,xy=[cv2.Sobel(g,cv2.CV_32F,a,b,ksize=5) for a,b in((2,0),(0,2),(1,1))];best=np.maximum(best,((xx+yy)/2+np.sqrt(((xx-yy)/2)**2+xy**2))*s*s/60)
    return remove_small_objects(skeletonize(remove_small_objects(best>th,110)),34,connectivity=2)
if __name__=='__main__':
    g=cv2.imread(sys.argv[1]);o=[]
    for i,k in enumerate(('front','side','back','top')):
        f=base.refimg(k);c=cv2.addWeighted(g[:,i*1000:i*1000+1000],.75,np.full_like(f,255),.25,0);q,_=cv2.findContours(base.mask(f),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(c,q,-1,(40,40,230),2);c[cv2.dilate(lines(f).astype(np.uint8),np.ones((3,3)))>0]=(40,40,230);o.append(c[30:870])
    cv2.imwrite(sys.argv[2],np.vstack([np.hstack(o[:2]),np.hstack(o[2:])]))
