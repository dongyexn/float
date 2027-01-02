"""겉선 맞추기: 시안(ref.png)과 게임 화면의 머리 겉선을 OpenCV로 따서 견주고, 앞·옆에서 잰 비율을 fit.json에 적는다(shadow.py의 press가 쓴다).
   시안은 절대로 늘이지 않는다(같은 배율, 옮기기만). 머리 전체(정수리~목덜미)와 반측면·뒤까지 잰다.
   python3 fit.py <게임 그림: 앞·반측면 둘·옆·뒤 900칸 다섯, 머리만 파랑 #1030ff> <대조 그림> [write]"""
import sys,os,json,cv2,numpy as np
from scipy.ndimage import gaussian_filter1d as g1
D=os.path.dirname(os.path.abspath(__file__));G=cv2.imread(sys.argv[1]);r=cv2.imread(D+'/ref.png');a=3.75*1.078*.812
big=lambda m:(lambda q:(q[1]==1+q[2][1:,4].argmax()).astype('u1'))(cv2.connectedComponentsWithStats(m))
cont=lambda m:cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0][0][:,0].astype(float)
C=json.load(open('/tmp/sp/ho.json'));F=D+'/fit.json';old=json.load(open(F)) if os.path.exists(F) else {};O=[];new={};TH=np.arange(-60,241,3.)
for i,(x0,y0,cx,dy,n,k) in enumerate(((74,39,440,0,'앞','F'),(450,39,470,0,'반측면우',0),(840,39,452,0,'반측면좌',0),(74,470,470,0,'옆','S'),(450,470,470,-8,'뒤',0))):
    w=np.full((r.shape[0],r.shape[1]),0,'u1');w[y0:y0+222,x0:x0+245]=255
    M=np.float32([[a,0,450+(-x0*3.75-cx)*1.078*.812],[0,a,521+(18-680+(-y0*3.75+dy)*1.078)*.812]]);R=cv2.warpAffine(r,M,(900,900),flags=2);W=cv2.warpAffine(w,M,(900,900))
    hs=cv2.cvtColor(R,cv2.COLOR_BGR2HSV);hm=big(cv2.morphologyEx(((R.max(2)<112)&(W>200)).astype('u1'),cv2.MORPH_OPEN,np.ones((7,7))));hm=cv2.morphologyEx(hm,cv2.MORPH_CLOSE,np.ones((9,9)))
    q=G[:,900*i:900*i+900].astype(int);hg=big(((q[...,0]>q[...,2]+18)&(q[...,0]>q[...,1]+12)).astype('u1'));hg=cv2.morphologyEx(hg,cv2.MORPH_CLOSE,np.ones((9,9)))
    # 옮기기: 머리 겹침이 가장 큰 자리(가로만, 옆·반측면은 우리 얼굴이 시안보다 앞뒤로 길어 자리가 다르다)
    best=max((( (np.roll(hm,s,1)&hg).sum()/(np.roll(hm,s,1)|hg).sum()),s) for s in (range(-60,61,2) if k!='F' and n!='뒤' else (0,)));hm=np.roll(hm,best[1],1);P,Q=cont(hm),cont(hg)
    d=cv2.distanceTransform(1-cv2.drawContours(np.zeros((900,900),'u1'),[Q.astype(int)],-1,1,1),cv2.DIST_L2,5);dv=d[P[:,1].astype(int),P[:,0].astype(int)];up=P[:,1]<np.median(P[:,1])
    print('%s 겹침 %.1f%% 옮김 %d칸 어긋남 평균 %.1f 95%% %.1f 최대 %.1f'%(n,best[0]*100,best[1],dv.mean(),np.percentile(dv,95),dv.max()))
    im=np.full((900,900,3),255,'u1');im[hm>0]=(235,205,170);cv2.drawContours(im,[P.astype(int)],-1,(200,60,0),2);cv2.drawContours(im,[Q.astype(int)],-1,(0,0,220),2);O.append(im[:700,90:830])
    if k:
        c=np.array(C[k])
        def pol(A):
            d=A-c;t=np.degrees(np.arctan2(-d[:,1],d[:,0]));t=np.where(t<-90,t+360,t);R=np.hypot(*d.T);return np.array([R[np.abs(t-h)<2.5].max() if (np.abs(t-h)<2.5).any() else np.nan for h in TH])
        u,v=pol(P),pol(Q);ra=u/v;lo,hi=(-24,204) if k=='F' else (-54,126);ok=(TH>=lo)&(TH<=hi)&np.isfinite(ra);print('  각도별',[(int(t),round(float(x-y))) for t,x,y in zip(TH,u,v) if t%15==0 and lo<=t<=hi and x==x and y==y]);ra=np.interp(TH,TH[ok],ra[ok])
        new[k]=(np.array(old.get(k,[1]*len(TH)))*np.clip(g1(ra,1.4,mode='nearest'),.85,1.15)).round(4).tolist()
cv2.imwrite(sys.argv[2],np.hstack(O))
if len(sys.argv)>3:json.dump(new,open(F,'w'))
