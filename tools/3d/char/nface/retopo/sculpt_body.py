from load import vn
import numpy as np,scipy.sparse as sp,scipy.sparse.linalg as sl
from scipy.spatial import cKDTree
z=np.load('body_final.npz');X0,Q,T,ed=z['X'],z['Q'],z['T'],z['ed'];N=len(X0);M=np.array([-1,1,1.]);_,mi=cKDTree(X0*M).query(X0)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
X=X0.copy();x,y,zz=X.T;tor=(abs(x)<.135)&(y>.12)&(y<.52)
# 팔 뺀 몸통만: 겨드랑이 위로는 서서히 놓는다
ys=np.linspace(.14,.50,73);fr=[];bk=[];sd=[]
for h in ys:
    m=tor&(abs(y-h)<.010)&((h<.42)|(abs(x)<.095));fr.append(zz[m&(abs(x)<.085)].max());bk.append(zz[m&(abs(x)<.085)].min());m2=tor&(abs(y-min(h,.418))<.006);sd.append(abs(x[m2]).max())
g=lambda a:np.convolve(np.pad(a,4,'edge'),np.ones(9)/9,'valid');fr,bk,sd=map(lambda a:g(np.array(a)),(fr,bk,sd))
I=lambda a:np.interp(y,ys,a)
def line(a,y0,y1):
    b=a.copy();m=(ys>=y0)&(ys<=y1);b[m]=np.interp(ys[m],[y0,y1],[np.interp(y0,ys,a),np.interp(y1,ys,a)]);return g(b)
fr2,bk2,sd2=line(fr,.235,.46),line(bk,.235,.46),line(sd,.19,.415);bk2=bk2*.75+bk*.25
print('앞 줄어든 최대 %.4f 뒤 %.4f 옆 %.4f'%((fr-fr2).max(),(bk2-bk).max(),(sd-sd2).max()))
zc=(I(fr)+I(bk))/2;w=ss(.50,.45,y)*(y>.12)*(abs(x)<.16)*(1-ss(.100,.128,abs(x))*ss(.37,.44,y))*(1-ss(.135,.155,abs(x)));k=np.where(zz>zc,(I(fr2)-zc)/(I(fr)-zc),(zc-I(bk2))/(zc-I(bk)))
X[:,2]=zz+w*((zc+(zz-zc)*k)-zz);X[:,0]=x+w*ss(.45,.38,y)*(x*(I(sd2)/I(sd))-x)
# 가랑이 앞: 골을 메워 평평하게(뒤는 그대로)
x,y,zz=X.T;n=vn(X,T);front=ss(-.05,.35,n[:,2])*(zz>.095)
H=np.linspace(.22,.42,41);R=np.array([np.interp(.062,*(lambda o:(abs(x)[o][np.argsort(abs(x)[o])],zz[o][np.argsort(abs(x)[o])]))(np.where((abs(y-h)<.006)&(abs(x)<.075)&(abs(x)>.045)&(zz>.13))[0])) for h in H]);R=np.convolve(np.pad(R,3,'edge'),np.ones(7)/7,'valid')
tz=np.interp(y,H,R)+.0022*(1-np.clip(abs(x)/.062,0,1)**2);wg=front*ss(.262,.292,y)*ss(.42,.36,y)*ss(.066,.050,abs(x));dz=np.maximum(tz-zz,0)*wg;print('앞 골 메움 최대 %.4f'%dz.max());X[:,2]+=dz
X=(X+X[mi]*M)/2
# 만진 곳만 고르게
mv=np.linalg.norm(X-X0,axis=1);A=sp.coo_matrix((np.ones(len(ed)*2),(np.r_[ed[:,0],ed[:,1]],np.r_[ed[:,1],ed[:,0]])),shape=(N,N)).tocsr();dg=np.asarray(A.sum(1)).ravel();L0=sp.diags(1/dg)@A-sp.eye(N)
r=ss(.16,.22,X[:,1])*ss(.47,.42,X[:,1])*(abs(X[:,0])<.14);L=sp.diags(r)@L0;lam=.012*r+1.*(1-r)
Y=np.stack([sl.spsolve((sp.diags(lam)+L.T@L).tocsc(),lam*X[:,c]) for c in range(3)],1);Y=X+(Y-X)*r[:,None];Y=(Y+Y[mi]*M)/2
np.savez('body_s.npz',X=Y,Q=Q,T=T,ed=ed);np.savez('bs.npz',p=Y,n=vn(Y,T),i=T,e=ed);print('좌우',abs(Y-Y[mi]*M).max(),'움직임 최대 %.4f'%np.linalg.norm(Y-X0,axis=1).max())
