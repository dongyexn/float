# 시안에서 윤곽 자동 추출(앞 그림은 좌우 평균, 옆 그림은 그대로)
import sys,numpy as np;from PIL import Image;from scipy.ndimage import label,binary_opening,gaussian_filter1d as g1
ST=sys.argv[1];a=np.asarray(Image.open(f'ref/r{ST}.png').convert('RGB')).astype(int);h=(a.mean(2)<122)&(a[...,2]<a[...,0]+4)&(a[...,0]-a[...,2]<75)
def ms(i):m=binary_opening(h[:,i*700:i*700+700],iterations=2);l,n=label(m);return l==np.argmax(np.bincount(l.ravel())[1:])+1
C=(350,374)   # 두상 중심(화면)
def ray(m,A):
    o=[]
    for t in A:
        r=np.arange(120,420);x=(C[0]+r*np.cos(np.radians(t))).astype(int);y=(C[1]-r*np.sin(np.radians(t))).astype(int);k=(x>=0)&(x<700)&(y>=0)&(y<700);q=np.zeros(len(r),bool);q[k]=m[y[k],x[k]];o.append(r[q].max() if q.any() else np.nan)
    return np.array(o,float)
def cl(A,r,flick=9):
    k=~np.isnan(r);r=np.interp(A,A[k],r[k]);from scipy.ndimage import median_filter as mf;return g1(mf(r,flick,mode='nearest'),2.2,mode='nearest')
A=np.arange(-22,90,2.);F=ms(0);rR=ray(F,A);rL=ray(F,180-A);R=cl(A,np.nanmean([rR,rL],0));top=np.array([[C[0]+q*np.cos(np.radians(t)),C[1]-q*np.sin(np.radians(t))] for t,q in zip(A,R)])
B=np.arange(-4,222,3.);Rs=cl(B,ray(ms(1),180-B),5);sd=np.array([[C[0]-q*np.cos(np.radians(t)),C[1]-q*np.sin(np.radians(t))] for t,q in zip(B,Rs)])
np.savez(f'/tmp/outl{ST}.npz',OF=top,OS=sd);print('윤곽',ST,top[-1].round(),sd[len(sd)//2].round())
