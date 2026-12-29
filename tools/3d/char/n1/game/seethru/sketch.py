"""그림에서 선을 따서(윤곽+결) 우리 렌더에 겹친다. 배율은 정수리~턱(얼굴 크기) 기준"""
import cv2,numpy as np,sys
im=cv2.imread('/mnt/user-data/uploads/7adcef3d-image.png')
# 칸: (x0,y0) 원본 왼위, 크기 280x250 → 3배
CR=dict(front=(180,30),side=(690,30),back=(200,455),top=(670,500))
def crop(k):x,y=CR[k];return cv2.resize(im[y:y+250,x:x+280],None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC)
def lines(k):
    c=crop(k);g=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY).astype(np.float32);b=cv2.GaussianBlur(g,(0,0),2.0);loc=cv2.GaussianBlur(g,(0,0),16);sd=np.sqrt(cv2.GaussianBlur((g-loc)**2,(0,0),16))+4;n=(b-loc)/sd
    # 어두운 골(능선 검출)
    H=[cv2.Sobel(n,cv2.CV_32F,*d,ksize=5) for d in((2,0),(0,2),(1,1))];t=(H[0]+H[1])/2;s=np.sqrt(((H[0]-H[1])/2)**2+H[2]**2);r=np.clip((t+s)/np.percentile(t+s,97),0,1)
    hair=(g<105).astype(np.uint8);hair=cv2.morphologyEx(hair,cv2.MORPH_OPEN,np.ones((3,3)));e=cv2.Canny((cv2.GaussianBlur(hair.astype(np.float32),(0,0),1.5)*255).astype(np.uint8),80,160)
    return r*cv2.GaussianBlur(hair.astype(np.float32),(0,0),2),e
if __name__=='__main__':
    for k in CR:
        r,e=lines(k);c=255-(r**1.5*170).astype(np.uint8);c=cv2.cvtColor(c,cv2.COLOR_GRAY2BGR);c[cv2.dilate(e,np.ones((2,2)))>0]=(30,30,200)
        z=crop(k);z=np.clip((z.astype(float)-15)*2.1,0,255).astype(np.uint8)
        for v in range(0,840,60):
            for q in(c,z):cv2.line(q,(v,0),(v,749),(200,160,60),1);cv2.putText(q,str(v),(v+2,10),0,.36,(0,120,255),1)
        for v in range(0,750,60):
            for q in(c,z):cv2.line(q,(0,v),(839,v),(200,160,60),1);cv2.putText(q,str(v),(2,v+12),0,.36,(0,120,255),1)
        cv2.imwrite(f'/tmp/sk/{k}.png',np.hstack([z,c]))
