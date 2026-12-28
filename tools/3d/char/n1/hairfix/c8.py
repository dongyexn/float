from c5 import *
def extend(m,az=180.,el=80.5,U0=9.,V0=-15.,V1=9.,nu=41,nv=61,deg=5):
    c=dirv(az,el);up=un(np.array([0,0,1.])-c*c[2]);sd=np.cross(up,c);sd=sd*np.sign(sd[0]);uu=np.linspace(-U0,U0,nu);vv=np.linspace(V0,V1,nv);Ug,Vg=np.meshgrid(uu,vv);d=un(c+np.tan(np.radians(Ug))[...,None]*sd+np.tan(np.radians(Vg))[...,None]*up);dd=d.reshape(-1,3)
    t=trimesh.Trimesh(m['P'],m['I'],process=False);loc,ir,ti=t.ray.intersects_location(C+dd*2,-dd,multiple_hits=False);K=np.full(len(dd),-1);r=np.full(len(dd),np.nan);K[ir]=m['K'][m['I'][ti,0]];r[ir]=np.linalg.norm(loc-C,axis=1);K=K.reshape(nv,nu);r=r.reshape(nv,nu)
    ok=((K==3)&(Vg<-5.5))|((K==14)&(Vg>1.2));B=lambda u_,v_:np.stack([(u_/U0)**i*(v_/12)**j for i in range(deg+1) for j in range(deg+1-i)],-1)
    A=B(Ug[ok],Vg[ok]);w=np.where(Vg[ok]>0,2.,1.)[:,None];q=np.linalg.solve((A*w).T@A+np.eye(A.shape[1])*1e-3,(A*w).T@r[ok]);y=B(Ug,Vg)@q;res=(y-r)[ok];print('맞춤 오차 mm',np.percentile(abs(res)*1000,[50,95,100]).round(2),ok.sum())
    lip=(K==3)&(Vg>-5.5)|(K==14);y=y+np.maximum((r-y)[lip].max() if lip.any() else 0,0)*np.exp(-(Ug/6)**2-((Vg+2.5)/4.5)**2)+.0009
    y=y-.008*ss(-9.,-13.,Vg)      # 아래 끝은 가운데 가닥 밑으로
    ot=rad(m,[1,5,2,4,9,11],dd,0.).reshape(nv,nu);y=y
    for _ in range(3):# 옆 가닥보다 높은 만큼을 넓게 번지게 해서 매끈하게 내린다
        e=np.where(ot>0,np.maximum(y-ot+.0015,0),0.);e[:, :]=np.where(np.abs(Ug)<1.2,0,e);y=y-1.15*gaussian_filter(e,(3.2,3.2),mode='nearest')*ss(-9.5,-5.5,Vg)
    P=(C+d*y[...,None]).reshape(-1,3);I=np.arange(nv*nu).reshape(nv,nu);q=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4);T=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]);f=fn(P,T);T=T[:,::-1] if (f*(P[T].mean(1)-C)).sum()<0 else T;f=fn(P,T);N=np.zeros_like(P)
    for k in range(3):np.add.at(N,T[:,k],f)
    N=un(N);v3=np.nonzero(m['K']==3)[0];D3=un(m['P'][v3]-C);g3=(m['N'][v3]*D3).sum(1)>.2;v3=v3[g3];ve=(D3[g3]@up)/(D3[g3]@c);v3=v3[(D3[g3]@c>.5)&(np.degrees(np.arctan(ve))<-5.5)];k=cKDTree(m['P'][v3]);ds,ix=k.query(P,k=5);w=1/(ds+3e-3)**2;w/=w.sum(1)[:,None];src=v3[ix];s_=(.72+.28*ss(-5.5,-8.5,Vg.ravel()))[:,None];N=un(N*(1-s_)+un((m['N'][src]*w[...,None]).sum(1))*s_);A=(m['A'][src]*w).sum(1);Uv=(m['U'][src]*w[...,None]).sum(1)
    e=np.concatenate([T[:,[0,1]],T[:,[1,2]]]);return dict(P=P,N=N,I=T,U=Uv,S=np.zeros(len(P)),A=A)
def nolip(m,az=180.,el=80.5):# 가운데 가닥의 말린 끝은 연장한 면 밑으로 내린다
    m=dict(m,P=m['P'].copy());c=dirv(az,el);up=un(np.array([0,0,1.])-c*c[2]);v=np.nonzero(m['K']==3)[0];Q=m['P'][v]-C;r=np.linalg.norm(Q,axis=1);d=un(Q);V=np.degrees(np.arctan((d@up)/np.maximum(d@c,1e-3)));k=(d@c>.7);m['P'][v]=C+d*(r-.012*ss(-6.5,-4.,V)*k)[:,None];return m
def crown(m):
    L=extend(m);m=nolip(m);m=dict(m,I=m['I'][m['K'][m['I'][:,0]]!=14]);return add(m,L,q=203)
