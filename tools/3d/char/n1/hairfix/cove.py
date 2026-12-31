"""앞머리 속 채우기(사이드뱅·긴웨이브): python3 cove.py 지금n1game.json 나갈.json
겉 가닥은 한 점도 옮기지 않는다. 앞머리는 뿌리에서 접혀 넘어온 덩어리이므로 겉면 밑을 이마·두피까지 살로 채운다(solid). 사이드뱅은 관자놀이 위에 얇은 덮개(cap)도 둔다. 두 번 돌리지 않는다."""
import sys,copy
from c5 import *
from b5 import HLg,HLw,hits,fill,PC
from scipy.ndimage import distance_transform_edt
def grid(P,ne,na,ok,out=1):
    I=np.arange(ne*na).reshape(ne,na);T=np.concatenate([np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:]],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[1:,1:],I[1:,:-1]],-1).reshape(-1,3)]);T=T[ok.ravel()[T].all(1)]
    if (fn(P,T)*(P[T[:,0]]-C)).sum()*out<0:T=T[:,::-1]
    f=fn(P,T);N=np.zeros_like(P)
    for k in range(3):np.add.at(N,T[:,k],f)
    return T,un(N+1e-9)
def cap(m,az,top=50,h=.0035,HL=HLg):   # 관자놀이 위 살이 실처럼 비치는 자리
    A=np.arange(az[0],az[1]+.1,1.5);na=len(A);b=np.maximum(PC(HL[:,0],HL[:,1])(np.abs(A)),-12)+1.2;ne=20;V=np.linspace(0,1,ne)[:,None];E=b[None]+(top-b[None])*V;dd=dirv(np.broadcast_to(A,(ne,na)),E).reshape(-1,3)
    P=C+dd*(skin(dd)+(h*np.minimum(1,V*8+.3)*np.ones((1,na))).ravel())[:,None];T,N=grid(P,ne,na,np.ones(ne*na,bool))
    return dict(P=P,N=un(N*.5+dd*.5),I=T,U=np.tile([.5,.5],(len(P),1)),S=np.zeros(len(P)),A=np.full(len(P),250*.8))
SL={'sideb':dict(up=list(range(0,26))+[27,28],lo=[26,44,45],az=(-112,27),HL=HLg,ed=6.,mg=lambda A:1.3+1.2*ss(-22,-6,A),dn=25.,hf=30,kd=1.4,up_=8.),
    'wave':dict(up=[0,1,5,6,7,8,9,10,11,12,13,15],lo=[23,24],az=(-100,100),HL=HLw,ed=6.,mg=lambda A:1.5+0*A,dn=26.,hf=44,kd=0.,up_=7.)}
def clip(P,T,F):   # F>0인 쪽만 남기고 경계 삼각형을 F=0에서 매끈하게 자른다. 새 점은 (a,b,t)로 돌려준다
    out=[];new={};V=[];n=len(P)
    def cut(a,b):
        k=(min(a,b),max(a,b))
        if k not in new:t=F[k[0]]/(F[k[0]]-F[k[1]]);new[k]=n+len(V);V.append((k[0],k[1],t))
        return new[k]
    p=F[T]>0;c=p.sum(1);out=[tuple(t) for t in T[c==3]]
    for t,q in zip(T[(c>0)&(c<3)],p[(c>0)&(c<3)]):
        i=int(np.argmax(q)) if q.sum()==1 else int(np.argmin(q));a,b,d=t[i],t[(i+1)%3],t[(i+2)%3];x,y=cut(a,b),cut(a,d)
        if q.sum()==1:out.append((a,x,y))
        else:out+=[(x,b,d),(x,d,y)]
    return np.array(out),V
def solid(m,up,lo,az,HL,ed,mg,dn,hf,kd,up_,el=(-34,66),st=.7):
    # 앞머리는 뿌리에서 접혀 넘어온 덩어리다(2026-12-31 사용자): 겉면 밑을 이마·두피까지 살로 채우고, 가장자리는 사분원으로 둥글게 접는다. 헤어라인 아래로는 dn도에 걸쳐 얇아져 끝에서 사라진다
    A=np.arange(az[0],az[1]+.1,st);B=np.arange(el[0],el[1]+.1,st);ne,na=len(B),len(A);d=dirv(np.broadcast_to(A,(ne,na)),B[:,None]*np.ones((1,na)));dd=d.reshape(-1,3);E=B[:,None]
    c,o,s=hits(m,up,dd);_,i_,_=hits(m,lo,dd);c,o,i_=(x.reshape(ne,na) for x in(c,o,i_));no=np.isnan(c);nr=no&(E<hf)
    ds=gaussian_filter((distance_transform_edt(~nr)-distance_transform_edt(nr))*st,1.6/st)
    q=minimum_filter(np.where(no,9.,c),(5,5),mode='nearest');q=gaussian_filter(fill(np.where(q>8,np.nan,q)),2./st,mode='nearest');q=np.minimum(q,np.where(no,9.,c))-.003;zs=gaussian_filter(fill(c.copy()),1./st,mode='nearest')+.0025
    b=gaussian_filter(np.maximum(PC(HL[:,0],HL[:,1])(np.abs(A)),-16),2.,mode='nearest')[None]
    k=mg(A)[None]+kd*ss(1,-5,E-b);x=np.clip((ds-k)/ed,0,1);rd=np.sqrt(np.clip(1-(1-x)**2,0,1));rt=b+up_*ss(74,48,np.abs(A))[None];f=ss(-dn,1.,E-rt)      # 두께는 앞머리가 꺾여 나오는 뿌리(rt: 헤어라인 위 꼭짓점)에서 가장 두껍고 거기서부터 얇아진다(2026-12-31 사용자)
    l0=np.where(np.isnan(i_),0,i_)-.002;l0=gaussian_filter(np.where(E<b+1,-.002,l0),2./st);T=np.maximum(q-l0,0)*f*rd
    w=ss(0,1.2,ds-k);r=(q-T)*w+zs*(1-w);r=gaussian_filter(r,.8);r=np.where(ds>k+2,np.minimum(r,q),r)
    r=np.where(E<b-4,np.minimum(r,np.where(no,r,c)+.0006),r)      # 얇은 가닥 끝을 뚫고 나오지 않게
    dp=np.maximum(q-r,0);dp=gaussian_filter(dp,1.5)      # 가장자리와 나란히 흐르는 결은 깊이로 매긴다
    P=C+dd*(s+r.ravel())[:,None];T_,N=grid(P,ne,na,np.ones((ne,na),bool),-1)
    F=np.minimum(ds-k+.5,np.maximum(E-b+dn+5,(ds-k-1.5)*2)-99*((np.abs(A)[None]<2.6)&(E<b+8)&(kd==0))-99*((A[None]<-46)&(E<-7)&(kd>0))-99*(((A[None]>12.5)&(E<9)|(A[None]>17)&(E>34))&(kd>0))).ravel();T_,V=clip(P,T_,F)
    u=np.isin(m['K'],up);_,j=cKDTree(m['P'][u]).query(P);S=m['S'][u][j]*(1-.7*(f*rd).ravel())
    N=un(np.stack([gaussian_filter(N[:,j_].reshape(ne,na),2.2) for j_ in range(3)],-1).reshape(-1,3));N=un(N*.62+np.array([0,.36,.50])*((.35 if kd else 0)+(.65 if kd else 1)*f).ravel()[:,None])      # 그늘진 구멍으로 읽히지 않게 겉머리처럼 빛을 받는다
    ln=(.5+.5*np.cos(2*np.pi*dp/.026))**3*ss(.006,.02,dp);Ao=(250*(.86-.13*ln-.14*ss(.75,1.,rd)*f)*(.62+.38*f+(.12*(1-f) if kd else 0))).ravel();U=np.stack([(.5+.42*np.sin(dp/.02)),np.broadcast_to(.55-.004*E,c.shape)],-1).reshape(-1,2)
    i0,i1,t=(np.array(v) for v in zip(*V));t=t[:,None];mx=lambda X:np.concatenate([X,X[i0]*(1-t[:,0] if X.ndim==1 else 1-t)+X[i1]*(t[:,0] if X.ndim==1 else t)])
    P,N,U,S,Ao=(mx(X) for X in(P,N,U,S,Ao));cc=trimesh.graph.connected_component_labels(trimesh.graph.face_adjacency(T_),node_count=len(T_));T_=T_[np.bincount(cc)[cc]>150];g=np.unique(T_);mp=np.full(len(P),-1);mp[g]=np.arange(len(g))
    print('채운 두께 최대 %.3f'%T.max());return dict(P=P[g],N=un(N[g]),I=mp[T_],U=U[g],S=S[g],A=Ao[g])
if __name__=='__main__':
    b=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode();D=copy.deepcopy(G)
    for k in('sideb','wave'):
        m=load(k);n0=len(m['I'])
        if k=='sideb':m=add(m,cap(m,(-74,-10)),vis=False)
        m=add(m,solid(m,**SL[k]),q=8)
        h=next(h for h in D['hairs'] if h['id']==k)
        h.update(p=b(np.round(m['P']*16384).clip(-32767,32767).astype('<i2')),n=b(np.round(un(m['N'])*127).astype('i1')),i=b(m['I'].astype('<u2')),uv=b(np.round(m['U'].clip(0,1)*65535).astype('<u2')),sw=b(np.round(m['S']).astype('u1')),k=b(m['K'].astype('u1')),ao=b(np.round(m['A']).clip(0,255).astype('u1')))
        if h.get('inn'):h['inn']=b(np.round(m['Q']).clip(0,255).astype('u1'))
        if m['fl']:h['fl']=int(m['fl'])
        print(k,'삼각형',n0,'→',len(m['I']),'점',len(m['P']))
    json.dump(D,open(sys.argv[2],'w'),separators=(',',':'),ensure_ascii=False)
