"""시안 → 스케치. OpenCV로 겉선과 가닥 골(어두운 선)을 읽고, 앵커 몇 개만 주면 그 사이는 골을 따라가는 길(live-wire)로 잇는다.
 그림은 base.refimg(게임 화면 자리로 옮긴 1000칸 그림). python3 sketch.py <나갈 폴더> — 네 면의 스케치와 격자 그림"""
from base import *
from skimage.graph import route_through_array
_C={}
def ridge(k):
    """어두운 골 세기 0~1, 머리 가림, 겉선"""
    if k in _C:return _C[k]
    im=refimg(k);L=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(np.float32);g=L[...,0];o=np.zeros_like(g)
    for sg in(2.5,4.,6.):
        b=cv2.GaussianBlur(g,(0,0),sg);xx,yy,xy=[cv2.Sobel(b,cv2.CV_32F,*d,ksize=5)*sg**2/100 for d in((2,0),(0,2),(1,1))];t=(xx+yy)/2;s=np.sqrt(((xx-yy)/2)**2+xy**2);o=np.maximum(o,t+s)
    m=mask(im);hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);hair=((L[...,0]<176)&(hsv[...,1]>55)&(m>0)).astype(np.uint8);hair=cv2.morphologyEx(cv2.morphologyEx(hair,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8));n,lb,st,_=cv2.connectedComponentsWithStats(hair);hair=(lb==1+np.argmax(st[1:,4])).astype(np.uint8) if n>1 else hair
    r=np.clip(o/np.percentile(o[hair>0],96),0,1)*cv2.GaussianBlur(hair.astype(np.float32),(0,0),2);e=cv2.Canny((cv2.GaussianBlur(hair.astype(np.float32),(0,0),2.)*255).astype(np.uint8),80,160);_C[k]=(r,hair,e);return _C[k]
def wire(k,P,free=.25):
    """앵커 P(화소)를 골을 따라 잇는다"""
    r,_,e=ridge(k);c=1/(free*.25+np.maximum(r**1.3,(cv2.GaussianBlur((e>0).astype(np.float32),(0,0),1.2)*2).clip(0,1)))+0;o=[]
    for a,b in zip(P[:-1],P[1:]):
        q=lambda p:(int(np.clip(p[1],0,PX-1)),int(np.clip(p[0],0,PX-1)));w,_=route_through_array(c,q(a),q(b),fully_connected=True,geometric=True);o+=[(x,y) for y,x in w][(1 if o else 0):]
    o=np.array(o,float);s=max(len(o)/40,2.);o[1:-1]=g1(o,s,axis=0,mode='nearest')[1:-1];return o[np.linspace(0,len(o)-1,max(6,min(16,len(o)//22))).round().astype(int)]
if __name__=='__main__':
    D=sys.argv[1];os.makedirs(D,exist_ok=True)
    for k in PJ:
        r,h,e=ridge(k);c=255-(np.clip(r,0,1)**1.2*225).astype(np.uint8);c=cv2.cvtColor(c,cv2.COLOR_GRAY2BGR);c[cv2.dilate(e,np.ones((2,2)))>0]=(40,40,210);cv2.imwrite(f'{D}/{k}.png',c)
        c=cv2.resize(c,None,fx=1.7,fy=1.7)
        for i in range(0,1000,50):
            j=int(i*1.7);cl=(210,170,90);cv2.line(c,(j,0),(j,1700),cl,1);cv2.line(c,(0,j),(1700,j),cl,1);cv2.putText(c,str(i),(j+2,12),0,.45,(200,90,0),1);cv2.putText(c,str(i),(2,j+14),0,.45,(200,90,0),1)
        cv2.imwrite(f'{D}/{k}_g.png',c[60:1530])
