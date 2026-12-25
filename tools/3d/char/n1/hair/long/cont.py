# 정면 윤곽을 픽셀로: 바깥 폭(행마다), 앞머리 아래 살이 보이는 구간 → 시안/게임
import cv2,numpy as np
G=cv2.imread('/tmp/skg.png')[:1800,:1800];t=cv2.imread('/tmp/tF.png');t=cv2.copyMakeBorder(t,0,200,0,200,cv2.BORDER_REPLICATE)[68:968,62:962];T=cv2.resize(t,(1800,1800),interpolation=cv2.INTER_CUBIC)
def ext(im,y):
    d=np.abs(im[y].astype(int)-im[8,8]).sum(1)>90;x=np.nonzero(d[:1600])[0];return x.min(),x.max()
Y=lambda r:1.4615-.0019*r/2
U=lambda x:350+((x/2+62)-512)*1.313;Vv=lambda r:1.284*(r/2+68)-61.9
def skin(im):      # 살: 밝고 붉은 기 적은 곳
    h=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(int);return h[...,0]>150
if __name__=='__main__':
    for r in range(70,640,30):
        a,b=ext(T,r),ext(G,r);print(r,round(Y(r),3),a,b,round((a[1]-a[0])/(b[1]-b[0]),4))
    A,B=skin(T),skin(G)
    for r in range(370,585,10):
        f=lambda m:[(int(s),int(e)) for s,e in (lambda d:zip(np.nonzero(d==1)[0]+1,np.nonzero(d==-1)[0]+1))(np.diff(np.r_[0,m[r,520:905].astype(int),0])) if e-s>4]
        print(r,round(float(Vv(r)),1),[(s+519,e+519) for s,e in f(A)],[(s+519,e+519) for s,e in f(B)])
