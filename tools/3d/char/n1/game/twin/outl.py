"""겉선 견주기: 시안(ref.py)과 렌더의 머리 겉선을 머리 가운데에서 각도마다 잰다. python3 outl.py <4면 렌더 3600x900>"""
import cv2,numpy as np,sys,ref
def pol(m,c,TH):
    r=np.arange(60,480,.5);a=np.radians(TH);s=cv2.remap(cv2.GaussianBlur(m.astype(np.float32),(0,0),1),(c[0]+np.cos(a)[:,None]*r).astype(np.float32),(c[1]-np.sin(a)[:,None]*r).astype(np.float32),cv2.INTER_LINEAR)>.5
    return np.array([r[np.nonzero(q)[0].max()] if q.any() else np.nan for q in s])
g=cv2.imread(sys.argv[1]);C=(450,300)
for i,k in enumerate(('front','side','back')):
    a=ref.hair(ref.img(k));b=ref.hair(g[:900,i*900:i*900+900]);TH=np.arange(-30,211,10) if k=='side' else np.arange(30,151,8);c=(380,300) if k=='side' else C;p,q=pol(a,c,TH),pol(b,c,TH);print(k,[(int(t),int(x),int(y-x)) for t,x,y in zip(TH,p,q)])
