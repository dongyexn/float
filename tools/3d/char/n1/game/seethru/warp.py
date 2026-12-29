"""게임이 머리를 불러올 때 거는 변형(char.js headW → n1Head)과 그 역. 만들 때는 게임에 나온 뒤의 모양으로 만들고, 저장할 때 거꾸로 푼다.
 이걸 빼먹으면 반듯하게 만든 가닥이 게임에서 S자로 휘고, 두상 표의 칸(3.75도)대로 뒤통수가 각진다"""
import json,base64,os,numpy as np
D0=os.path.dirname(os.path.abspath(__file__));_h=json.load(open(os.environ.get('HSRC',D0+'/../../../n1game.json')))['head']
b=lambda s:np.frombuffer(base64.b64decode(s),'<i2').astype(float);C=np.array(_h['c'],float);U,VN,S=_h['nu'],_h['nv'],_h['s'];r_=b(_h['r'])/32768;q_=b(_h['q']).reshape(-1,3)/16384
def fwd(P):
    P=np.asarray(P,float);sh=P.shape;P=P.reshape(-1,3);o=np.array([0,.80,.10]);v=P-o;l=np.linalg.norm(v,axis=1)+1e-9;w=(1-(v[:,2]*.893-v[:,1]*.45)/l)/2;P=o+v*(1-.065*w*np.minimum(1,l/.25))[:,None]
    x=P-C;l=np.linalg.norm(x,axis=1)+1e-9;fu=(np.arctan2(x[:,0],x[:,2])/(2*np.pi)%1)*U;fv=np.arccos((x[:,1]/l).clip(-1,1))/np.pi*(VN-1);u=np.floor(fu).astype(int);v=np.minimum(VN-2,np.floor(fv).astype(int));a=fu-u;c=fv-v;u0=u%U;u1=(u+1)%U
    rr=0;X=0
    for k,w in((v*U+u0,(1-a)*(1-c)),(v*U+u1,a*(1-c)),((v+1)*U+u0,(1-a)*c),((v+1)*U+u1,a*c)):rr=rr+w*r_[k];X=X+w[:,None]*q_[k]
    return (X+x*((l-rr)*S/l)[:,None]).reshape(sh)
def inv(P,n=60):
    P=np.asarray(P,float);X=P.copy()
    for i in range(n):
        d=fwd(X)-P;X=X-d*.8
        if np.abs(d).max()<2e-5:break
    return X
