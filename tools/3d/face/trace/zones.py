import sys;sys.path.insert(0,'/home/claude/fp/tr')
from tr import *
RAW=json.load(open('/home/claude/fp/tr/raw.json'))
def spl(p,n=16):
    p=np.array([q[:2] for q in p],float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];from scipy.interpolate import PchipInterpolator as I;u=np.linspace(0,t[-1],n*len(p));return np.stack([I(t,p[:,0])(u),I(t,p[:,1])(u)],1)
def geo(k):
    R=RAW[k];f=lambda p:np.c_[p[:,0]*1.32+200,p[:,1]*1.32+330];return {q:f(spl(R[q])) for q in('o','i','l')}|{'e':np.array([R['e'][0]*1.32+200,R['e'][1]*1.32+330,R['e'][2]*1.32,R['e'][3]*1.32])}
def rgba(k):return np.asarray(Image.open(O+k+'.png').convert('RGBA')).astype(np.float32)
def right(a):
    """왼눈 → 오른눈 옮김(뒤집은 틀에서의 2×3)"""
    f=a[:,::-1];g=lambda z:cv2.GaussianBlur((z[...,:3]@np.array([.3,.59,.11],np.float32))*(z[...,3]/255)+230*(1-z[...,3]/255),(0,0),5)[380:900,150:900][::2,::2]/255
    u,v=g(a),g(f);w=np.array([[1,0,0],[0,1,0]],np.float32)
    try:_,w=cv2.findTransformECC(u,v,w,cv2.MOTION_AFFINE,(3,200,1e-6),None,5)
    except cv2.error as e:print('ecc',e)
    w=w.copy();A=w[:,:2];t=w[:,2]*2;c=np.array([150,380.]);t=t+c-A@c;return np.c_[A,t] # 왼(원)→뒤집은 틀
if __name__=='__main__':
    o=[]
    for k in RAW:
        a=rgba(k);W=right(a);G=geo(k);im=(a[...,:3]*(a[...,3:]/255)+np.array([238,221,203])*(1-a[...,3:]/255)).astype(np.uint8);r=[]
        for s in(0,1):
            m=(im if not s else im[:,::-1]).copy();T=(lambda p:p) if not s else (lambda p:p@W[:,:2].T+W[:,2])
            for q,c in(('o',(255,0,0)),('i',(0,200,0)),('l',(0,80,255))):cv2.polylines(m,[np.round(T(G[q])*8).astype(np.int32)],False,c,2,cv2.LINE_AA,3)
            e=G['e'];t=np.linspace(0,6.283,60);cv2.polylines(m,[np.round(T(np.c_[e[0]+e[2]*np.cos(t),e[1]+e[3]*np.sin(t)])*8).astype(np.int32)],True,(255,0,255),2,cv2.LINE_AA,3);r.append(cv2.resize(m[400:880,190:850],(330,240),interpolation=cv2.INTER_AREA))
        z=np.hstack(r);cv2.putText(z,k,(4,14),0,.5,(0,0,0));o.append(z);print(k,W.round(3).tolist())
    Image.fromarray(np.vstack([np.hstack(o[i:i+3]+[np.zeros_like(o[0])]*(3-len(o[i:i+3]))) for i in range(0,len(o),3)])).save('/tmp/z.png')
