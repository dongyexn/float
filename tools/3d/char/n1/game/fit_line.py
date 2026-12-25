import json,base64,numpy as np,cv2,sys
from scipy.interpolate import PchipInterpolator as PC,make_interp_spline
from scipy.ndimage import gaussian_filter1d as gf
b=json.load(open('/tmp/vb0.json'))['body'];P=np.frombuffer(base64.b64decode(b['p']),'<i2').reshape(-1,3)/16384
S=380.1;toz=lambda x:(np.asarray(x)-210)/S+.0483;toy=lambda r:.9453-(np.asarray(r)-210)/S-.014+.010
C=np.array([.098,.80])
def pol(x,r):z,y=toz(x),toy(r);return np.degrees(np.arctan2(C[1]-y,C[0]-z)),np.hypot(C[0]-z,C[1]-y)
im=cv2.imread('/tmp/e0.png')[:,840:1260].astype(int);m=(np.abs(im-im[2,2]).sum(2)>14).astype(np.uint8)
c=max(cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len)[:,0];c=c[(c[:,0]<176)&(c[:,1]>60)&(c[:,1]<343)]
ec,rc=pol(c[:,0],c[:,1])
sk=P[4045:4045+4058];q=sk[np.abs(sk[:,0])<.02];q=q[(q[:,1]<.62)&(q[:,2]<.12)];es=np.degrees(np.arctan2(C[1]-(q[:,1]-.004),C[0]-q[:,2]));rs=np.hypot(C[1]-(q[:,1]-.004),C[0]-q[:,2])
E=np.arange(-45,91,1.);o=np.argsort(ec);r0=np.interp(E,ec[o],rc[o]);j=(es>62)&(es<95);o=np.argsort(es[j]);r0=np.where(E>66,np.interp(E,es[j][o],rs[j][o]),r0)
T=np.array(json.loads(sys.argv[1]),float);et,rt=pol(T[:,0],T[:,1]);o=np.argsort(et);print(np.c_[T,et,rt/np.interp(et,E,r0)].round(3))
r1=make_interp_spline(et[o],rt[o],k=3)(E) if 0 else PC(et[o],rt[o])(np.clip(E,et.min(),et.max()));k=np.where(E<et.min(),1,r1/r0);k=gf(np.r_[k,np.full(20,k[-1])],4)[:len(E)]
G=np.arange(-45,91,5);print(json.dumps([round(float(v),4) for v in np.interp(G,E,k)]))
r=np.load('/tmp/red.npy');er,rr=pol(r[:,0],r[:,1]);ref=r0*k
im=cv2.imread('/tmp/e0.png')[:,840:1260].copy();X=C[0]-ref*np.cos(np.radians(E));Y=C[1]-ref*np.sin(np.radians(E));px=np.c_[(X-.0483)*S+210,210+(.9453-(Y+.004))*S]
im=cv2.resize(im,None,fx=2,fy=2);cv2.polylines(im,[np.int32(px*2)],False,(0,160,0),2);cv2.polylines(im,[np.int32(r*2)],False,(0,0,255),2);cv2.imwrite('/tmp/fit.png',im)
