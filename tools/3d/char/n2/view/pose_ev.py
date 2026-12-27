import json,numpy as np,sys,base64
sys.path.insert(0,'/home/claude/float/tools/3d/char/n2')
D=json.load(open('/tmp/pose.json'));R=D['R']
def qm(M):  # rot->quat xyzw
    from scipy.spatial.transform import Rotation as Ro
    return Ro.from_matrix(M).as_quat()
BM=[]
for r in R:
    B=np.array(r[2]).reshape(-1,4,4).transpose(0,2,1);b=np.array(r[4]).reshape(4,4).T;bi=np.array(r[5]).reshape(4,4).T;BM.append(bi@B@b)
BM=np.array(BM)[:,:27];NM=[(r[0],r[1]) for r in R]
def skin(k,P,J,W,N=None):
    M=BM[k];q=qm(M[:,:3,:3]);t=M[:,:3,3];d=np.c_[.5*(t*q[:,3:]+np.cross(t,q[:,:3])),-.5*(t*q[:,:3]).sum(1)]
    r=q[J];dd=d[J];s=np.where((r*r[:,:1]).sum(2)<0,-1.,1.)[:,:,None]*W[:,:,None];A=(r*s).sum(1);B=(dd*s).sum(1);l=np.linalg.norm(A,axis=1)[:,None];A/=l;B/=l
    rot=lambda v:v+2*np.cross(A[:,:3],np.cross(A[:,:3],v)+A[:,3:]*v)
    T=2*(A[:,3:]*B[:,:3]-B[:,3:]*A[:,:3]+np.cross(A[:,:3],B[:,:3]));return rot(P)+T,(rot(N) if N is not None else None)
def fn(X,Q):return np.cross(X[Q[:,2]]-X[Q[:,0]],X[Q[:,3]]-X[Q[:,1]])
U=lambda s,t:np.frombuffer(base64.b64decode(s),t)
def load(o):
    P=U(o['p'],'<i2').reshape(-1,3)/16384.;I=U(o['i'],'<u2').reshape(-1,6);J=U(o['j'],'u1').reshape(-1,4).astype(int);W=(U(o['w'],'<u2') if len(U(o['w'],'u1'))==len(P)*8 else U(o['w'],'u1')).reshape(-1,4).astype(float);W=W/W.sum(1)[:,None];return P,I[:,[0,1,2,5]],J,W
