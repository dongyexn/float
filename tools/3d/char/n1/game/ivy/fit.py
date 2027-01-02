"""겉선 맞추기: 시안(ref.png)과 게임 화면의 머리 겉선을 OpenCV로 따서, 가운데(HO)에서 본 각도마다 거리 비율을 fit.json에 적는다. pre.py가 부피에 곱한다.
   python3 fit.py <앞·옆 게임 그림(900칸 둘, 초록 바탕)> <대조 그림>"""
import sys,os,json,cv2,numpy as np
from scipy.ndimage import gaussian_filter1d as g1
D=os.path.dirname(os.path.abspath(__file__));G=cv2.imread(sys.argv[1]);r=cv2.imread(D+'/ref.png');S=.812
big=lambda m:(lambda q:(q[1]==1+q[2][1:,4].argmax()).astype('u1'))(cv2.connectedComponentsWithStats(m))
def cont(m):return cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0][0][:,0].astype(float)
sx=lambda x:np.interp(x,[0,88,320,415,808,900],[-10,97,379,464,908,1012]);gs=lambda x:np.interp(x,[-203,97,415,507,895,1195],[-152,82,330,409,745,989])
C=json.load(open('/tmp/sp/ho.json'));F=D+'/fit.json';old=json.load(open(F)) if os.path.exists(F) else {};O=[];new={}
TH=np.arange(-30,211,3.)
for i,(x0,y0,k) in enumerate(((74,39,'F'),(74,470,'S'))):
    c=cv2.resize(r[y0:y0+221,x0:x0+240],None,fx=3.75,fy=3.75,interpolation=2);m=big(cv2.morphologyEx((c.max(2)<118).astype('u1'),cv2.MORPH_OPEN,np.ones((7,7))));p=cont(m);x,y=p.T
    X=450+(x-440)*1.078*S if k=='F' else gs(sx(x-30));Y=521+(18+1.078*y-680)*S;P=np.c_[X,Y]
    q=G[:,900*i:900*i+900].astype(int);g=big((~((q[...,1]>q[...,0]+40)&(q[...,1]>q[...,2]+40))).astype('u1'));g[int(C[k][1])+90:]=0;Q=cont(g)
    def pol(A):
        d=A-np.array(C[k]);a=np.degrees(np.arctan2(-d[:,1],d[:,0]));a=np.where(a<-90,a+360,a);R=np.hypot(*d.T);return np.array([R[np.abs(a-t)<2.5].max() if (np.abs(a-t)<2.5).any() else np.nan for t in TH])      # 0=오른쪽 90=위 180=왼쪽
    a,b=pol(P),pol(Q);ra=a/b;lo,hi=(0,180) if k=='F' else (-10,138);ok=(TH>=lo)&(TH<=hi)&np.isfinite(ra);ra=np.interp(TH,TH[ok],ra[ok]);print(k,'어긋남(칸)',[(int(t),round(float(u-v),0)) for t,u,v in zip(TH,a,b) if t%15==0])
    ra=g1(ra,1.6,mode='nearest');new[k]=(np.array(old.get(k,[1]*len(TH)))*np.clip(ra,.85,1.15)).round(4).tolist()
    im=np.full((900,900,3),255,'u1');cv2.fillPoly(im,[P.astype(int)],(235,205,170));cv2.polylines(im,[P.astype(int)],True,(200,60,0),2);cv2.polylines(im,[Q.astype(int)],True,(0,0,220),2);O.append(im[:640,80:850])
cv2.imwrite(sys.argv[2],np.hstack(O))
if len(sys.argv)>3:json.dump(new,open(F,'w'))
