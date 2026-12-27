import cv2,numpy as np
A=cv2.imread('/tmp/nendo/ref_bald8.png')
bgc=np.median(A[20:60,20:1130].reshape(-1,3),0)
lab=cv2.cvtColor(A,cv2.COLOR_BGR2LAB).astype(int);b0=cv2.cvtColor(np.uint8([[bgc]]),cv2.COLOR_BGR2LAB)[0,0].astype(int)
M=((lab[...,2]-b0[2]>7)|(abs(lab[...,0]-b0[0])>60)).astype(np.uint8)
V={'front':(20,90,300,370),'q45':(305,90,590,370),'side':(590,90,860,370),'q135':(860,90,1140,370),'back':(20,480,300,755),'top':(305,480,590,755),'bot':(590,480,860,755),'tilt':(860,480,1140,755)}
def mask(k):
    x0,y0,x1,y1=V[k];m=M[y0:y1,x0:x1];n,l,s,_=cv2.connectedComponentsWithStats(m);i=1+s[1:,4].argmax();m=(l==i).astype(np.uint8);c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(m,c,-1,1,-1);return m,x0,y0
if __name__=='__main__':
    for k in V:
        m,x0,y0=mask(k);ys,xs=np.where(m);print(k,'x',xs.min()+x0,xs.max()+x0,'y',ys.min()+y0,ys.max()+y0)
    for k in('front','side','back'):
        m,x0,y0=mask(k);print(k,[(y+y0,int(np.where(m[y])[0][0]+x0),int(np.where(m[y])[0][-1]+x0)) for y in range(12,m.shape[0]-2,12) if m[y].any()])
    c=lambda x,y,w,h:cv2.resize(A[y:y+h,x:x+w],(900,900),interpolation=cv2.INTER_LANCZOS4)
    cv2.imwrite('r8a.png',cv2.hconcat([c(325,195,170,170),c(600,195,170,170)]))
