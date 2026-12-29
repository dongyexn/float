import numpy as np,json,math,base64
from skimage.measure import marching_cubes
P=math.pi
arc=lambda cx,cy,rx,ry,a0,a1,n=40:[(cx+rx*math.cos(a),cy+ry*math.sin(a)) for a in np.linspace(a0,a1,n)]
# 몸(관): 읽히는 뼈대 / 봉우리 [x,y,r,z]: 위쪽·어깨에 크고 작게, 앞면에도 몇 개 / 밑은 반듯하게
W={
'F':([([(.02,.0),(.02,.95),(.58,.97)],.27),([(.02,.44),(.48,.44)],.205)],
     [(-.06,1.08,.275,0),(.20,1.24,.265,0),(.50,1.20,.225,0),(.71,1.03,.235,0),(.34,.52,.19,0),(.55,.46,.215,0)]),
'L':([([(0,1.0),(0,.0),(.64,.0)],.275)],
     [(-.01,1.13,.285,0),(.36,.12,.225,0),(.60,.17,.235,0),(.80,.03,.235,0)]),
'O':([(arc(.56,.50,.44,.45,0,2*P),.27)],
     [(.36,1.10,.245,0),(.64,1.17,.265,0),(.92,1.02,.235,0),(.11,.90,.235,0),(1.10,.74,.215,0)]),
'A':([([(0,0),(.38,.93),(.74,.93),(1.12,0)],.255),([(.24,.25),(.88,.25)],.18)],
     [(.30,.98,.235,0),(.54,1.18,.26,0),(.82,1.03,.235,0),(.10,.55,.20,0),(1.02,.55,.20,0)]),
'T':([([(0,1.0),(1.14,1.0)],.265),([(.57,1.0),(.57,0)],.28)],
     [(-.08,1.03,.25,0),(.18,1.20,.245,0),(.50,1.29,.265,0),(.82,1.22,.24,0),(1.06,1.12,.23,0),(1.24,.99,.225,0)])}
adv={'F':1.06,'L':1.03,'O':1.38,'A':1.27,'T':0};off={'F':.03,'L':-.05,'O':.02,'A':-.04,'T':.05};rz={'F':.05,'L':-.03,'O':0,'A':.02,'T':-.05};zz={'F':0,'L':.10,'O':-.02,'A':.10,'T':0}
K=.055;s=.018
def seg(X,Y,Z,pl):
    d=9.
    for (a,b),(c,e) in zip(pl[:-1],pl[1:]):
        dx,dy=c-a,e-b;t=np.clip(((X-a)*dx+(Y-b)*dy)/(dx*dx+dy*dy+1e-12),0,1);d=np.minimum(d,(X-a-dx*t)**2+(Y-b-dy*t)**2)
    return np.sqrt(d+Z*Z)
def sm(d,e,k):h=np.clip(.5+.5*(d-e)/k,0,1);return d+(e-d)*h-k*h*(1-h)
X0={};x=0
for c in 'FLOAT':X0[c]=x;x+=adv[c]
def fld(c,X,Y,Z):
    X,Y,Z=np.broadcast_arrays(X,Y,Z);cx,cy=X0[c]+.5,.55+off[c];ca,sa=math.cos(rz[c]),math.sin(rz[c]);u,v=X-cx,Y-cy;U=ca*u+sa*v+.5;V=-sa*u+ca*v+.55;z=Z-zz[c];d=np.full(U.shape,9.)
    for pl,r in W[c][0]:d=sm(d,seg(U,V,z,pl)-r,.12)
    for a,b,r,q in W[c][1]:d=sm(d,np.sqrt((U-a)**2+(V-b)**2+(z-q)**2)-r,K)
    return d
def every(p,me):return np.min([fld(c,*p.T) for c in 'FLOAT' if abs(X0[c]-X0[me])<1.9],0)
O=[]
for c in 'FLOAT':
    X=np.arange(X0[c]-.45,X0[c]+1.65,s);Y=np.arange(-.45,1.75,s);Z=np.arange(-.38,.52,s);V=fld(c,X[:,None,None],Y[None,:,None],Z[None,None,:]);v,f,_,_=marching_cubes(V.astype(np.float32),0,spacing=(s,)*3);v+=np.array([X[0],Y[0],Z[0]])
    e=.004;E=np.eye(3)*e;g=np.stack([fld(c,*(v+E[k]).T)-fld(c,*(v-E[k]).T) for k in range(3)],1);g/=np.linalg.norm(g,axis=1,keepdims=True);v-=g*fld(c,*v.T)[:,None]
    t=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);f=f if (t*g[f[:,0]]).sum()>0 else f[:,::-1];ao=sum(np.clip(every(v+g*q,c)/q,0,1) for q in(.05,.13,.26))/3
    ed=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);import scipy.sparse as sp;M=sp.coo_matrix((np.ones(len(ed)*2),(np.r_[ed[:,0],ed[:,1]],np.r_[ed[:,1],ed[:,0]])),shape=(len(v),)*2).tocsr();D=sp.diags(1/np.asarray(M.sum(1)).ravel())@M
    for _ in range(14):ao=.4*ao+.6*(D@ao);g=.7*g+.3*(D@g)
    g/=np.linalg.norm(g,axis=1,keepdims=True);O.append((v,f,g,ao))
A=np.concatenate([o[0] for o in O]);lo,hi=A.min(0),A.max(0);b=lambda a,t:base64.b64encode(np.concatenate(a).astype(t).tobytes()).decode();I=[];k=0
for o in O:I.append(o[1]+k);k+=len(o[0])
json.dump(dict(p=b([o[0]-(lo+hi)/2 for o in O],'<f4'),n=b([o[2] for o in O],'<f4'),o=b([np.stack([o[3],(o[0][:,1]-lo[1])/(hi-lo)[1]],1) for o in O],'<f4'),i=b(I,'<u4'),w=float((hi-lo)[0]),h=float((hi-lo)[1])),open('/tmp/w/n8/cloud15.json','w'));print(k,(hi-lo).round(2))
