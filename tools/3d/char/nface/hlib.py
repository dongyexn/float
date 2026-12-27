from fit2 import *
import art,sys
def newear():
    """귀: 귓바퀴 테·오목한 안쪽·귓불. 옆면에서 30도쯤 앞을 본다"""
    nr,nt=26,48;R=np.linspace(0,1,nr);T=np.arange(nt)/nt*2*np.pi;ca,sa=np.cos(T),np.sin(T);t=np.radians(33);ax=np.array([np.sin(t),0,-np.cos(t)]);n=np.array([np.cos(t),0,np.sin(t)]);up=np.array([0,1.,0]);c=np.array([.352,.803,.034]);V=[];F=[]
    for side in(1,-1):
        for r in R:
            b_=sa*r;hw=.084*(1-.18*ss(.0,-1,b_));hh=.108
            lean=-.044*ss(.15,-1,b_)+.012*ss(.2,1,b_)          # 귓불은 앞(볼) 쪽으로 모여 붙는다
            rim=np.exp(-((r-.80)/.13)**2);op=ss(-1,.1,ca);bowl=ss(.74,.30,r)*(1-.75*ss(-.35,-.8,b_/.5))
            z=(.020*rim*(.55+.45*op)-.009*bowl+.012)*np.sqrt(max(1-r**6,0)) if side>0 else -.016*np.sqrt(max(1-r**4,0))*np.ones(nt)
            z=z-.013*ss(-.2,-1,b_)                              # 귓불을 볼에 눕힌다
            for j in range(nt):V.append(c+ax*(ca[j]*r*hw[j]+lean[j])+up*(b_[j]*hh)+n*z[j])
    V=np.array(V)
    for s in(0,1):
        for i in range(nr-1):
            for j in range(nt):
                a,b=s*nr*nt+i*nt+j,s*nr*nt+i*nt+(j+1)%nt;q=[[a,a+nt,b+nt],[a,b+nt,b]];F+=q if s==0 else [k[::-1] for k in q]
    F=np.array(F);v2=V*[-1,1,1];return np.r_[V,v2],np.r_[F,F[:,::-1]+len(V)]
def normals(P,I,it=6,front=None):
    _,iv=np.unique(np.round(P*4e4).astype(int),axis=0,return_inverse=True);iv=iv.ravel();fn=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);n=iv.max()+1;N=np.zeros((n,3))
    for j in range(3):np.add.at(N,iv[I[:,j]],fn)
    N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    import scipy.sparse as sp;f=iv[I];e=np.r_[f[:,:2],f[:,1:],f[:,[2,0]]];W=sp.csr_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n));W=sp.diags(1/np.maximum(np.asarray(W.sum(1)).ravel(),1))@W
    for _ in range(it):N=.4*N+.6*(W@N)
    return (N/(np.linalg.norm(N,axis=1)[:,None]+1e-12))[iv]
def hmap(P,T,n=400,x0=-.42,y0=.50,s=.0022):
    Z=np.full((n,n),-9.);t=P[T];g=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);t=t[t[:,:,2].max(1)>.05]
    uv=(t[:,:,:2]-[x0,y0])/s
    for q,z in zip(uv,t[:,:,2]):
        lo=np.floor(q.min(0)).astype(int);hi=np.ceil(q.max(0)).astype(int)+1;lo=np.maximum(lo,0);hi=np.minimum(hi,n)
        if (hi<=lo).any():continue
        X,Y=np.meshgrid(np.arange(lo[0],hi[0]),np.arange(lo[1],hi[1]));d=(q[1,0]-q[0,0])*(q[2,1]-q[0,1])-(q[1,1]-q[0,1])*(q[2,0]-q[0,0])
        if abs(d)<1e-9:continue
        u=((X-q[0,0])*(q[2,1]-q[0,1])-(Y-q[0,1])*(q[2,0]-q[0,0]))/d;v=((q[1,0]-q[0,0])*(Y-q[0,1])-(q[1,1]-q[0,1])*(X-q[0,0]))/d;m=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6);zz=z[0]+u*(z[1]-z[0])+v*(z[2]-z[0]);S_=Z[lo[1]:hi[1],lo[0]:hi[0]];S_[m&(zz>S_)]=zz[m&(zz>S_)]
    return lambda x,y:cv2.remap(Z.astype(np.float32),((np.asarray(x)-x0)/s).astype(np.float32),((np.asarray(y)-y0)/s).astype(np.float32),cv2.INTER_LINEAR)
def plate(P,T):
    h=hmap(P,T);gx=np.linspace(-.36,.36,131);gy=np.linspace(.59,1.07,97);X,Y=np.meshgrid(gx,gy);Z=h(X,Y);dx=(h(X+.006,Y)-h(X-.006,Y))/.012;dy=(h(X,Y+.006)-h(X,Y-.006))/.012;l=np.sqrt(dx**2+dy**2+1);ok=(Z>.1)&(l<4.5)
    of_=.0020-.0014*np.exp(-(X/.03)**2-((Y-.748)/.03)**2)
    Q=np.stack([X-dx/l*of_,Y-dy/l*of_,Z+1/l*of_],-1).reshape(-1,3);N=np.stack([-dx*.8,-dy/l*.25+.10,np.ones_like(l)],-1).reshape(-1,3);N/=np.linalg.norm(N,axis=1)[:,None];uv=np.stack([.5+X/.8,(Y-.55)/.6],-1).reshape(-1,2);k=ok.reshape(-1);F=[]
    for i in range(96):
        for j in range(130):
            a=i*131+j;q=(a,a+1,a+132,a+131)
            if k[list(q)].all():F+=[[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
    return Q,N,uv,np.array(F)
PR=dict(e=.034,lc=.03)
def make(t=1.,p=None):
    """t: 0 지금 ~ 1 레퍼런스"""
    P1=build(p or PR);P=P0+(P1-P0)*t;T=I0[(np.arange(len(P0))>=NB)[I0].all(1)&~EAR[I0].any(1)];EV,EF=newear()
    n0=len(P0);body=np.r_[P,EV];I=np.r_[I0[~EAR[I0].any(1)],EF+n0]
    N0=f32(D['body']['normal'][1]).reshape(-1,3);# 음영은 코·눈자리를 뺀 매끈한 얼굴(Pf)의 면 방향을 빌린다. 모양과 옆선은 그대로, 정면 얼룩만 없앤다
    Pf=build(dict(p or PR,flat=1,e=.0),ears=False);Pf=relax(Pf,.7*ss(.10,.25,P[:,2])*ss(.56,.60,P[:,1])*ss(1.2,1.0,P[:,1]),30);Pf=relax(Pf,.8*ss(.70,.62,P[:,1])*ss(.10,.16,np.hypot(P[:,0],P[:,2]-ZC)),60);fz=(ss(.05,.22,P[:,2])*ss(.545,.575,P[:,1])*ss(1.25,1.05,P[:,1]))[:,None]
    Nr=normals(P,T,4);ns_=np.exp(-(P[:,0]/.05)**2-((P[:,1]-.735)/.05)**2)[:,None];kz=(.90-.20*ns_)*fz;N=Nr*(1-kz)+normals(Pf,T,16)*kz;nn=N0.copy();u=np.unique(T);w=1-ss(.62,.585,P[:,1])*ss(.16,.10,np.hypot(P[:,0],P[:,2]-ZC));nn[u]=(N0*(1-w[:,None])+N*w[:,None])[u];sg=np.sign((N[u]*N0[u]).sum());nn[u]=(N0*(1-w[:,None])+N*sg*w[:,None])[u];nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9
    # 목 이음 살의 바깥쪽 면 방향을 머리 것과 같게(목덜미 띠가 안 보이게)
    from scipy.spatial import cKDTree
    fi_=np.where(FL)[0];mi=np.where(MAIN)[0];dd,jj=cKDTree(P[mi]).query(P[fi_],k=6);wq=1/(dd+1e-4);mn=(nn[mi][jj]*wq[...,None]).sum(1);mn/=np.linalg.norm(mn,axis=1)[:,None];r_=np.hypot(P[fi_][:,0],P[fi_][:,2]-ZC);k_=(ss(.060,.105,r_)*ss(.05,.015,dd[:,0]))[:,None];q_=nn[fi_]*(1-k_)+mn*k_;nn[fi_]=q_/np.linalg.norm(q_,axis=1)[:,None]
    EN=normals(EV,EF,3);
    if (EN[:624]*[np.cos(.57),0,np.sin(.57)]).sum()<0:EN=-EN;I[-len(EF):]=I[-len(EF):][:,::-1]
    si=f32(D['body']['skinIndex'][1]).reshape(-1,4);sw=f32(D['body']['skinWeight'][1]).reshape(-1,4);e0=np.where(EAR)[0][0]
    ALL=dict(position=body,normal=np.r_[nn,EN],skinIndex=np.r_[si,np.tile(si[e0],(len(EV),1))],skinWeight=np.r_[sw,np.tile(sw[e0],(len(EV),1))]);Ns=np.r_[nn,EN].copy();u2=np.unique(T);Ns[u2]=(normals(P,T,2)*sg)[u2]
    mk=np.r_[MAIN,np.zeros(len(EV),bool)];hit=mk[I].all(1);E={};X={k:[v] for k,v in ALL.items()};cnt=len(body);new=[]
    ed=np.r_[I[hit][:,[0,1]],I[hit][:,[1,2]],I[hit][:,[2,0]]];ed=np.unique(np.sort(ed,1),axis=0);a_,b_=ed.T;m_=(body[a_]+body[b_])/2;ta=((m_-body[a_])*Ns[a_]).sum(1)[:,None];tb=((m_-body[b_])*Ns[b_]).sum(1)[:,None];X['position'].append(m_-.375*(ta*Ns[a_]+tb*Ns[b_]));q_=ALL['normal'][a_]+ALL['normal'][b_];X['normal'].append(q_/np.linalg.norm(q_,axis=1)[:,None]);X['skinIndex'].append(ALL['skinIndex'][a_]);X['skinWeight'].append(ALL['skinWeight'][a_]);key=dict(zip(map(tuple,ed),range(cnt,cnt+len(ed))));g_=lambda i,j:key[(min(i,j),max(i,j))]
    for t0,t1,t2 in I[hit]:
        x_,y_,z_=g_(t0,t1),g_(t1,t2),g_(t2,t0);new+=[[t0,x_,z_],[x_,t1,y_],[z_,y_,t2],[x_,y_,z_]]
    I=np.r_[I[~hit],np.array(new)];ALL={k:np.concatenate(v) for k,v in X.items()}
    o={'body':dict(i=I,**ALL)};_x=(dict(position=body,normal=np.r_[nn,EN],skinIndex=np.r_[si,np.tile(si[e0],(len(EV),1))],skinWeight=np.r_[sw,np.tile(sw[e0],(len(EV),1))],i=I))
    Q,NQ,uv,F=plate(P,T);o['face']=dict(position=Q,normal=NQ,uv=uv,i=F)
    hw=hairwarp(P);
    for h in('h2','h3','h4','h5','h6','h7'):o[h]=tuck(hw(f32(D[h]['p']).reshape(-1,3)))
    return o,P
def tuck(Q):
    """귀 자리의 머리카락을 귀 뒤로 넘긴다"""
    Q=Q.copy();s=np.where(Q[:,0]<0,-1,1.);t=np.radians(33);ax=np.array([np.sin(t),0,-np.cos(t)]);n=np.array([np.cos(t),0,np.sin(t)]);v=np.stack([abs(Q[:,0]),Q[:,1],Q[:,2]],1)-[.352,.803,.034];b=v[:,1]/.108;a=(v@ax+.044*ss(.15,-1,b))/.084;d=v@n;r=np.hypot(a,b);w=ss(1.22,.92,r)*ss(-.12,-.05,d)*ss(.14,.09,d);nd=np.minimum(d,-.024+.10*(d+.024)*(d>-.024));v=v+n*((nd-d)*w)[:,None];o=v+[.352,.803,.034];o[:,0]*=s;return o
def pack(o):
    b=lambda a,t:base64.b64encode(np.asarray(a,t).tobytes()).decode();r={}
    for k,v in o.items():r[k]={n:b(a,np.uint32 if n=='i' else np.float32) for n,a in v.items()} if isinstance(v,dict) else b(v,np.float32)
    return r
if __name__=='__main__':
    cv2.imwrite('texH.png',art.texH());cv2.imwrite('texH0.png',art.texH(mo=0));cv2.imwrite('texB.png',art.texH(brow='#6b4a3c'));cv2.imwrite('texB0.png',art.texH(brow='#6b4a3c',mo=0));o,P=make();json.dump(pack(o),open('hk.json','w'));print(len(o['face']['i']),np.isnan(o['body']['normal']).sum())
