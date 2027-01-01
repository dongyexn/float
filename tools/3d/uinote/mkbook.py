# 사진첩 책 재료 굽기(2027-01-01, NumPy·SciPy): 오톨도톨한 가죽·종이 결·놋쇠 모서리. 높이 지도를 만들고 왼쪽 위 빛으로 비춘다. 이어 붙는 무늬는 wrap으로
import numpy as np,os
from scipy.ndimage import gaussian_filter as G,distance_transform_edt as DT,binary_erosion
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__));R=np.random.default_rng(7)
def lit(h,k):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;n=np.sqrt(gx*gx+gy*gy+1);return (gx*.45+gy*.62+.64)/n/.64   # 빛은 왼쪽 위
def save(a,n,q=82,al=None):
    a=np.clip(a,0,255).astype(np.uint8);im=Image.fromarray(a if al is None else np.dstack([a,np.clip(al*255,0,255).astype(np.uint8)]));im.save(f'{D}/{n}.webp',quality=q,method=6);print(n,os.path.getsize(f'{D}/{n}.webp'))
nz=lambda s,n,m='wrap':(lambda v:(v-v.mean())/v.std())(G(R.standard_normal((n,n)),s,mode=m))
# 가죽: 알갱이(가장 가까운 점과 둘째 점의 거리 차 = 골) + 큰 주름 + 잔 모공
n=320;P=[];
while len(P)<1500:
    c=R.random(2)*n
    if all((min(abs(c[0]-q[0]),n-abs(c[0]-q[0]))**2+min(abs(c[1]-q[1]),n-abs(c[1]-q[1]))**2)>42 for q in P[-1500:]):P.append(c)
    elif R.random()<.002:break
from scipy.spatial import cKDTree
P=np.array(P);Q=np.vstack([P+[i*n,j*n] for i in(-1,0,1) for j in(-1,0,1)]);yy,xx=np.mgrid[:n,:n];wx=xx+nz(5,n)*1.1;wy=yy+nz(5,n)*1.1
d,_=cKDTree(Q).query(np.dstack([wy,wx]).reshape(-1,2),k=2);e=(d[:,1]-d[:,0]).reshape(n,n);h=1-np.exp(-e/1.5);h=G(h,.8,mode='wrap')*1.15+nz(14,n)*.10+nz(.9,n)*.035
L=lit(h,.62);tone=1+.045*nz(26,n)-.10*(1-np.clip(e/2.2,0,1))
save(np.array([86,118,96])[None,None]*(L*tone)[...,None]**1.0,'leather',76)
# 종이: 흐린 얼룩 + 누운 섬유 + 아주 얕은 요철
n=420;h=nz(1.1,n)*.5+nz(3,n)*.5;f=np.zeros((n,n))
for _ in range(520):
    x,y=R.random(2)*n;a=R.random()*6.28;k=R.normal()*.03;w=R.random()*.8+.3
    for t in range(int(8+R.random()*26)):
        f[int(y)%n,int(x)%n]+=w;x+=np.cos(a);y+=np.sin(a);a+=k
f=G(f,.7,mode='wrap');L=1+(lit(h,.045)-1)*.55;c=np.array([250,241,221])[None,None]*(L*(1+.010*nz(40,n)))[...,None];c-=f[...,None]*np.array([20,26,38]);save(c,'bpage',80)
# 놋쇠 모서리: 둥근 바깥, 오목한 안쪽, 볼록한 테와 못 하나. 긁힘·때는 골에만
n=138;s=2;yy,xx=np.mgrid[:n,:n]/s-1.5;r=15;out=(xx<r)&(yy<r)&(np.hypot(xx-r,yy-r)>r);u=(xx+yy);M=(~out)&(xx<62)&(yy<62)&(np.hypot(xx-66,yy-66)>47.5)
M=G(M.astype(float),.9)>.5;t=DT(M)/s;h=np.clip(t/3.4,0,1);h=np.sin(h*np.pi/2)*3-1.2*np.exp(-((t-6.2)/1.1)**2);q=np.hypot(xx-15,yy-15);h+=np.where(q<5,np.sqrt(np.maximum(0,25-q*q))*.62,0)-1.3*np.exp(-((q-5.6)/.8)**2);h=G(h,1.1)
L=lit(h,.62);sc=nz(.8,n,'reflect');scr=G(R.standard_normal((n,n)),(.5,7));scr/=scr.std();base=np.array([214,170,88]);a=base[None,None]*(np.clip(L,.35,1.55)*(1+.018*sc+.02*scr))[...,None];hi=np.clip(L-1.12,0,1)[...,None]*np.array([150,140,110])*1.5;grime=(np.exp(-((t-6.2)/1.4)**2)*.25+np.exp(-((q-5.8)/1.1)**2)*.3)[...,None];a=(a+hi)*(1-grime)
save(a,'bcorn',88,np.clip(t/.55,0,1)*M)
