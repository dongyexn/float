"""겉선 맞춤: 시안 겉선(OpenCV)과 모델을 같은 카메라로 비춘 겉선을 각도마다 견줘 겉부피(hull.npy)를 고친다. python3 outline.py [번]"""
import subprocess
from base import *
TH=np.arange(-50,231,1.);C0=PJ['front'](HO[None])[0,:2]
def polar(m,c):
    f=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.);r=np.arange(120,520,.25);a=np.radians(TH);s=cv2.remap(f,(c[0]+np.cos(a)[:,None]*r).astype(np.float32),(c[1]-np.sin(a)[:,None]*r).astype(np.float32),cv2.INTER_LINEAR)>.5
    return np.array([r[np.nonzero(q)[0].max()] if q.any() else np.nan for q in s])
def model():
    f='/tmp/_ly.npz';subprocess.run([sys.executable,D0+'/layer.py',D0+'/../../../n1game.json','/dev/null'],env=dict(os.environ,FITONLY=f),check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);z=np.load(f);return z['V'],z['Q']
def mm(V,Q,k):
    p=PJ[k](V)[:,:2];m=np.zeros((PX,PX),np.uint8);T=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]])
    for t in np.round(p[T]*16).astype(np.int32):cv2.fillConvexPoly(m,t,1,shift=4)
    return m
VK=('front','side','back');cen={k:PJ[k](HO[None])[0,:2] for k in VK};from_=__import__('scipy.ndimage',fromlist=['x']).grey_opening;tg={k:polar(mask(refimg(k)),cen[k]) for k in VK};tg={k:from_(v,23) if k!='side' else v for k,v in tg.items()}      # 뻗친 끝은 부피에 넣지 않는다
def smt(T):
    """정수리 꼭대기는 각도 격자가 한 점에 몰려 우묵한 구덩이가 생기기 쉽다: 위에서 내려다본 평면에서 고르게 편다"""
    from scipy.interpolate import griddata;d=dirv(A_,E_);d=d.reshape(T.shape+(3,));m=d[...,1]>.80;g=np.linspace(-.62,.62,125);X,Z=np.meshgrid(g,g,indexing='ij');G=griddata(d[m][:,[0,2]],T[m],(X,Z),method='linear');G=np.where(np.isfinite(G),G,griddata(d[m][:,[0,2]],T[m],(X,Z),method='nearest'));B=G2(G,(1.5,9.));v=mc(B,((d[...,0]+.62)/1.24*124,(d[...,2]+.62)/1.24*124),order=1,mode='nearest');w=ss(.86,.95,d[...,1]);return T*(1-w)+v*w
RG=dict(front=(TH>-17)&(TH<197),back=(TH>-8)&(TH<188),side=(TH>-28)&(TH<186))
if __name__=='__main__':
    n=int(sys.argv[1]) if len(sys.argv)>1 else 3;T=np.load(D0+'/hull.npy') if os.path.exists(D0+'/hull.npy') else hull0()
    for it in range(n+1):
        V,Q=model();md={k:polar(mm(V,Q,k),cen[k]) for k in VK};md={k:from_(v,23) if k!='side' else v for k,v in md.items()};print(it,{k:(round(float(np.nanmean(np.abs(md[k]-tg[k])[RG[k]])),1),round(float(np.nanmax(np.abs(md[k]-tg[k])[RG[k]])),1)) for k in VK},'화소(1000칸)')
        if it==n:break
        # 겉선 각도마다의 배율 → 방향 격자. 옆 그림: 0도=뒤, 180도=앞. 앞 그림: 0도=왼(+x), 180도=-x. 좌우는 평균
        q={}
        for k in VK:
            r=np.where(RG[k],tg[k]/md[k],np.nan);i=np.isfinite(r);q[k]=np.clip(g1(np.interp(TH,TH[i],r[i]),2.5 if k!='side' else 6),.9,1.1)
        d=dirv(A_,E_);el=np.degrees(np.arcsin(np.clip(d[...,1],-1,1)))
        fb=(q['front']+q['back'])/2;fb=(fb+fb[::-1])/2                               # TH→180-TH 대칭
        xs=np.interp(el,TH,fb);bk=np.interp(el,TH,q['side']);fr=np.interp(180-el,TH,q['side']);x,z=d[...,0],d[...,2];h=np.sqrt(x*x+z*z)+1e-9;wx=(x/h)**2
        f=wx*xs+(1-wx)*np.where(z>0,fr,bk);f=G2(f,(10,12),mode=('nearest','wrap'));top=ss(48,66,el);y=d[...,1]      # 정수리: 앞·뒤에서 본 둥근 선(가로)과 옆에서 본 선(세로)을 따로 맞춘다
        fx=np.interp(np.degrees(np.arctan2(y,x)),TH,fb);fz=np.interp(np.degrees(np.arctan2(y,-z)),TH,q['side']);f=f*(1-top)+top*(1+(fx-1)*.8+(fz-1)*.4)
        T=smt(T*(1+(f-1)*.75));np.save(D0+'/hull.npy',T)
