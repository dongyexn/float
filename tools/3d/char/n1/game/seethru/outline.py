"""윤곽 맞춤: OpenCV로 시안의 겉선을 읽고(머리 중심에서 각도마다 반지름), 지금 모델을 같은 카메라로 비춘 겉선과 견줘
 부피를 고칠 양을 푼다 → outline.json. python3 outline.py <시안.png> [몇 번]
 카메라: 게임 chShot과 같은 직교, 3.58도 내려다봄. 단위는 그림 화소(칸마다 세 배)"""
import cv2,numpy as np,json,os,sys,subprocess
from scipy.ndimage import gaussian_filter1d as g1
D=os.path.dirname(os.path.abspath(__file__));K=json.load(open(D+'/cam.json'))['K'];PH=np.arctan2(.25,4);HO=np.array([0,1.10,.05]);TH=np.arange(-60,241,1.)      # 0=오른쪽, 90=위, 180=왼쪽
CROP=dict(front=(180,30),side=(690,30),back=(200,455));VC=json.load(open(D+'/cam.json')) if os.path.exists(D+'/cam.json') else dict(front=[448,0],side=[0,0],back=[395,0])
def proj(P,k):
    x,y,z=np.asarray(P,float).T;h,dp=dict(front=(x,z),side=(-z,x),back=(-x,-z))[k];s=y*np.cos(PH)-dp*np.sin(PH);u0,v0=VC[k];return np.stack([u0+h/K,v0-s/K],-1)
def refmask(im,k):
    x,y=CROP[k];b=cv2.resize(im[y:y+250,x:x+280],None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC);L=cv2.cvtColor(b,cv2.COLOR_BGR2LAB).astype(float);m=(np.linalg.norm(L-L[5:40,5:40].reshape(-1,3).mean(0),axis=2)>18).astype(np.uint8)
    return cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
def meshmask(V,Q,k):
    p=proj(V,k);m=np.zeros((750,840),np.uint8);T=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]) if Q.shape[1]==4 else Q
    for t in np.round(p[T]*16).astype(np.int32):cv2.fillConvexPoly(m,t,1,shift=4)
    return m
def polar(m,c):
    """겉선(가장 바깥 둘레)을 중심 c에서 각도마다 반지름으로(소수 화소)"""
    f=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.);r=np.arange(120,460,.25);a=np.radians(TH);X=(c[0]+np.cos(a)[:,None]*r).astype(np.float32);Y=(c[1]-np.sin(a)[:,None]*r).astype(np.float32);s=cv2.remap(f,X,Y,cv2.INTER_LINEAR)>.5
    return np.array([r[np.nonzero(q)[0].max()] if q.any() else np.nan for q in s])
def target(im):
    o={}
    for k in CROP:o[k]=polar(refmask(im,k),proj(HO[None],k)[0])
    # 바람에 날린 쪽(앞 그림 왼쪽·뒤 그림 오른쪽)은 반대쪽을 뒤집어 쓴다. 옆 그림의 머리띠는 앞뒤 머리 사이를 이어 넘긴다
    o['front']=np.where(TH>90,np.interp(180-TH,TH,o['front']),o['front']);o['back']=np.where(TH<90,np.interp(180-TH,TH,o['back']),o['back'])
    w=(TH<118)|(TH>152);from scipy.interpolate import PchipInterpolator as PC;o['side']=np.where(w,o['side'],PC(TH[w],o['side'][w])(TH));
    n=(TH<74)|(TH>106)      # 가르마 홈은 따로 파므로 겉선에서는 이어 넘긴다
    for k in('front','back'):o[k]=np.where(n,o[k],PC(TH[n],o[k][n])(TH))
    return {k:g1(v,1.5,mode='nearest') for k,v in o.items()}
def model():
    f='/tmp/_st_fit.npz';subprocess.run([sys.executable,D+'/seethru.py',os.environ.get('BASE','/tmp/n1_t.json'),'/dev/null'],env=dict(os.environ,FITONLY=f),check=True,stdout=subprocess.DEVNULL);z=np.load(f);return z['V'],z['Q']
def measure(V,Q):return {k:polar(meshmask(V,Q,k),proj(HO[None],k)[0]) for k in CROP}
# 비교하는 각도: 옆 뒤통수 / 옆 앞이마 / 앞·뒤 양옆(끝단·얼굴은 뺀다)
RNG=dict(back=(-38,90),front=(100,166),side=(-38,90))
def report(t,m):
    for n,k,s in(('옆 뒤통수','side',(TH>=-35)&(TH<=90)),('옆 앞이마','side',(TH>100)&(TH<190)),('앞 양옆','front',(TH>=-40)&(TH<=220)),('뒤 양옆','back',(TH>=-40)&(TH<=220))):
        d=(m[k]-t[k])[s];print('%s  평균 %.1f  최대 %.1f 화소 (그림 원본으로 %.1f)'%(n,np.abs(d).mean(),np.abs(d).max(),np.abs(d).max()/3))
if __name__=='__main__':
    im=cv2.imread(sys.argv[1]);n=int(sys.argv[2]) if len(sys.argv)>2 else 5;t=target(im);J=D+'/outline.json';E=np.arange(-85,91,1.);c=json.load(open(J)) if os.path.exists(J) else {k:[0.]*len(E) for k in('back','front','side')};c={k:np.array(v) for k,v in c.items()}
    for i in range(n+1):
        V,Q=model();m=measure(V,Q);print('---',i);report(t,m)
        if i==n:break
        g_=(TH<76)|(TH>104);m={k:(np.interp(TH,TH[g_],v[g_]) if k!='side' else v) for k,v in m.items()};rs=(t['side']/m['side']);rf=(t['front']/m['front']+t['back']/m['back'])/2;hf=lambda a,lo:np.where(E<lo,a[E>=lo][0],a)
        b=np.interp(E,TH,rs);f=np.interp(180-E[::-1],TH,rs)[::-1];s=np.interp(E,TH,rf)
        for k,a,lo in(('back',b,-38),('front',f,-10),('side',s,-42)):
            q=hf(a,lo)-1;q=q if k=='side' else np.where(E>68,q[E==68][0],q);c[k]=np.clip(g1(c[k]+q*.8,3.,mode='nearest'),-.09,.12)      # 두피에 막혀 못 들어가는 곳에서 값이 끝없이 쌓이지 않게
        json.dump({k:[round(float(x),5) for x in v] for k,v in c.items()},open(J,'w'))
    print('옆 뒤통수 차이(각도: 화소)',[(int(a),round(float(d),1)) for a,d in zip(TH,m['side']-t['side']) if -40<=a<=92 and a%6==0]);print('앞',[(int(a),round(float(d),1)) for a,d in zip(TH,m['front']-t['front']) if -40<=a<=92 and a%6==0])
