"""앞머리 속 막기(사이드뱅·긴웨이브): python3 cove.py 지금n1game.json 나갈.json
겉 가닥은 한 점도 옮기지 않는다. 속에 안감만 더한다 — 긴웨이브는 헤어라인에서 앞머리 밑면까지 오목하게 차오르는 한 장(cove), 사이드뱅은 앞머리 안쪽의 매끈한 벽 한 장(wall)과 관자놀이 위 얇은 덮개(cap). 두 번 돌리지 않는다."""
import sys,copy
from c5 import *
from b5 import HLg,HLw,hits,fill,PC
from scipy.ndimage import distance_transform_edt,maximum_filter
# up 겉 가닥(그 밑면까지 차오른다) · lo 안쪽 머리(그 밑에서 시작) · az 범위 · rs 차오르는 각도 · b0 시작을 헤어라인 위로 · ed 겉 가닥 가장자리에서 물러나는 각도
CV={'wave':dict(up=[0,1,5,6,7,8,9,10,11,12,13,15],lo=[23,24],az=(-84,84),rs=14.,b0=2.,ed=5.,bc=(15,-46,-24))}
def cove(m,up,lo,az,rs,b0,ed,top=62,st=1.,gap=.004,ao=(.84,.58),HL=None,bc=(0,-1,0),et=34):
    A=np.arange(az[0],az[1]+.1,st);na=len(A);at=PC(HL[:,0],HL[:,1]);b=np.maximum(at(np.abs(A)),-14)
    v=np.isin(m['K'],lo);a_,e_=azel(un(m['P'][v]-C));h_=hgt(m['P'][v])
    q=np.array([e_[(abs(a_-x)<1.6)&(h_<.006)].min() if ((abs(a_-x)<1.6)&(h_<.006)).any() else np.nan for x in A]);b=np.where(np.isnan(q),b,np.maximum(q,-14));b=gaussian_filter(b,2.5,mode='nearest')+b0;A_=-np.abs(A) if az[1]>40 else A;b=b+bc[0]*ss(bc[1],bc[2],A_)      # 정면에서 보이는 자리는 더 높은 데서 시작한다(빗어 넘긴 결을 가리지 않게)
    ne=int((top-b.min())/st);V=(np.linspace(0,1,ne)**1.1)[:,None];E=b[None]+(top-b[None])*V;d=dirv(np.broadcast_to(A,(ne,na)),E);dd=d.reshape(-1,3)
    c,_,s=hits(m,up,dd);_,i_,_=hits(m,lo,dd);c,i_,S=(x.reshape(ne,na) for x in(c,i_,s))
    no=np.isnan(c);ds=distance_transform_edt(np.pad(~no,((0,0),(1,1)),constant_values=True)).T[1:-1].T*st if no.any() else np.full(c.shape,99.)
    cf=minimum_filter(np.where(no,9.,c),(3,3),mode='nearest');cf=np.where(cf>8,np.nan,cf);cf=gaussian_filter(fill(cf),1.2,mode='nearest');cf=np.minimum(cf,np.where(no,9,c))-gap
    l0=np.where(np.isnan(i_),.0,i_)-.002;l0=np.maximum(l0,-.001)
    t=ss(0,rs,E-b[None])*ss(1.,ed+1.,ds)*(ss(az[0],az[0]+7,A)*ss(az[1],az[1]-(7 if az[1]>40 else et),A))[None];t=gaussian_filter(t,1.2,mode='nearest')*ss(0,2.5,E-b[None])
    r=np.minimum(l0+np.maximum(cf-l0,0)*t,np.maximum(cf,-.001));P=C+dd*(s+r.ravel())[:,None]
    I=np.arange(ne*na).reshape(ne,na);T=np.concatenate([np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:]],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[1:,1:],I[1:,:-1]],-1).reshape(-1,3)])
    if (fn(P,T)*dd[T[:,0]]).sum()<0:T=T[:,::-1]
    f=fn(P,T);N=np.zeros_like(P)
    for k in range(3):np.add.at(N,T[:,k],f)
    # 결은 앞머리처럼 방위를 따라 은은하게, 속으로 갈수록 그늘
    u=np.isin(m['K'],up);_,j=cKDTree(m['P'][u]).query(P);sw=m['S'][u][j]*t.ravel()
    print('코브 깊이',np.round((r-l0).max(),3),'시작',np.round(b[::12],1))
    return dict(P=P,N=un(un(N)*.55+dd*.45),I=T,U=np.stack([np.broadcast_to(.5+.4*np.sin(A/9.)[None],t.shape),.35+.4*V*np.ones((1,na))],-1).reshape(-1,2),S=sw,A=(250*(ao[0]+(ao[1]-ao[0])*t)).ravel())
def grid(P,ne,na,ok,out=1):
    I=np.arange(ne*na).reshape(ne,na);T=np.concatenate([np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:]],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[1:,1:],I[1:,:-1]],-1).reshape(-1,3)]);T=T[ok.ravel()[T].all(1)]
    if (fn(P,T)*(P[T[:,0]]-C)).sum()*out<0:T=T[:,::-1]
    f=fn(P,T);N=np.zeros_like(P)
    for k in range(3):np.add.at(N,T[:,k],f)
    return T,un(N+1e-9)
def wall(m,up,az,el,gap=.003,st=1.,sm=2.2,ao=.62):
    # 가닥마다 따로 난 안쪽 면(조각·검은 틈)을 매끈한 벽 한 장으로 가린다. 가장자리는 가닥 살 속으로 들어가 끝선이 보이지 않는다
    A=np.arange(az[0],az[1]+.1,st);B=np.arange(el[0],el[1]+.1,st);ne,na=len(B),len(A);d=dirv(np.broadcast_to(A,(ne,na)),B[:,None]*np.ones((1,na)));dd=d.reshape(-1,3)
    c,o,s=hits(m,up,dd);c=c.reshape(ne,na);o=np.nan_to_num(o.reshape(ne,na));no=np.isnan(c);ds=gaussian_filter(distance_transform_edt(~no)*st,1.5)
    q=minimum_filter(np.where(no,9.,c),(5,5),mode='nearest');q=gaussian_filter(fill(np.where(q>8,np.nan,q)),sm,mode='nearest');q=np.minimum(q,np.where(no,9.,c))-gap
    k=3.*ss(-22,-6,A)[None];w=ss(1.+k,3.+2*k,ds);z=np.where(no,0,c);z=z+np.minimum((o-z)*.22,.004);r=np.where(no,q,q*w+z*(1-w));r=np.maximum(r,.0012)
    P=C+dd*(s+r.ravel())[:,None];T,N=grid(P,ne,na,(ds>.8+.75*k)&~no&((B[:,None]>-9)|(ds>3.))&((A[None]<-30)|(B[:,None]>4)|(ds>3.5)),-1);u=np.isin(m['K'],up);_,j=cKDTree(m['P'][u]).query(P)
    return dict(P=P,N=N,I=T,U=np.stack([np.broadcast_to(.5+.3*np.sin(A/9.)[None],c.shape),np.broadcast_to(.55-.004*B[:,None],c.shape)],-1).reshape(-1,2),S=m['S'][u][j],A=np.full(len(P),250*ao))
def cap(m,az,top=50,h=.0035,HL=HLg):   # 관자놀이 위 살이 실처럼 비치는 자리
    A=np.arange(az[0],az[1]+.1,1.5);na=len(A);b=np.maximum(PC(HL[:,0],HL[:,1])(np.abs(A)),-12)+1.2;ne=20;V=np.linspace(0,1,ne)[:,None];E=b[None]+(top-b[None])*V;dd=dirv(np.broadcast_to(A,(ne,na)),E).reshape(-1,3)
    P=C+dd*(skin(dd)+(h*np.minimum(1,V*8+.3)*np.ones((1,na))).ravel())[:,None];T,N=grid(P,ne,na,np.ones(ne*na,bool))
    return dict(P=P,N=un(N*.5+dd*.5),I=T,U=np.tile([.5,.5],(len(P),1)),S=np.zeros(len(P)),A=np.full(len(P),250*.8))
if __name__=='__main__':
    b=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode();D=copy.deepcopy(G)
    for k in('sideb','wave'):
        m=load(k);n0=len(m['I'])
        if k=='wave':m=add(m,cove(m,**CV[k],HL=HLw),q=8)
        else:m=add(add(m,cap(m,(-74,-10)),vis=False),wall(m,list(range(0,26))+[27,28],(-112,14),(-30,64)))
        h=next(h for h in D['hairs'] if h['id']==k)
        h.update(p=b(np.round(m['P']*16384).clip(-32767,32767).astype('<i2')),n=b(np.round(un(m['N'])*127).astype('i1')),i=b(m['I'].astype('<u2')),uv=b(np.round(m['U'].clip(0,1)*65535).astype('<u2')),sw=b(np.round(m['S']).astype('u1')),k=b(m['K'].astype('u1')),ao=b(np.round(m['A']).clip(0,255).astype('u1')))
        if h.get('inn'):h['inn']=b(np.round(m['Q']).clip(0,255).astype('u1'))
        if m['fl']:h['fl']=int(m['fl'])
        print(k,'삼각형',n0,'→',len(m['I']),'점',len(m['P']))
    json.dump(D,open(sys.argv[2],'w'),separators=(',',':'),ensure_ascii=False)
