"""시안 겉선과 모델 겉선을 각도마다 재는 도구(mix/mix.py의 fit이 쓴다)"""
from base import *
TH=np.arange(-50,231,1.);C0=PJ['front'](HO[None])[0,:2]
def polar(m,c):
    f=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.);r=np.arange(120,520,.25);a=np.radians(TH);s=cv2.remap(f,(c[0]+np.cos(a)[:,None]*r).astype(np.float32),(c[1]-np.sin(a)[:,None]*r).astype(np.float32),cv2.INTER_LINEAR)>.5
    return np.array([r[np.nonzero(q)[0].max()] if q.any() else np.nan for q in s])
def mm(V,Q,k):
    p=PJ[k](V)[:,:2];m=np.zeros((PX,PX),np.uint8);T=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]])
    for t in np.round(p[T]*16).astype(np.int32):cv2.fillConvexPoly(m,t,1,shift=4)
    return m
VK=('front','side','back');cen={k:PJ[k](HO[None])[0,:2] for k in VK};from_=__import__('scipy.ndimage',fromlist=['x']).grey_opening;tg={k:polar(mask(refimg(k)),cen[k]) for k in VK};tg={k:from_(v,23) if k!='side' else v for k,v in tg.items()}      # 뻗친 끝은 부피에 넣지 않는다
RG=dict(front=(TH>-17)&(TH<197),back=(TH>-8)&(TH<188),side=(TH>-28)&(TH<186))
