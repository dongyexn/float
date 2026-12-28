"""헤어 결함 손질. 모양은 그대로 두고 ① 뒤집힌 면 ② 가닥 밑 빈 속(안감) ③ 들쭉날쭉한 교차 ④ 튀어나온 속 조각만 고친다"""
from hv import *
import trimesh
from scipy.ndimage import gaussian_filter,minimum_filter,median_filter
from scipy.spatial import cKDTree
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def dirv(a,e):a,e=np.radians(a),np.radians(e);return np.stack([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)],-1)
azel=lambda d:(np.degrees(np.arctan2(d[...,0],d[...,2])),np.degrees(np.arcsin(np.clip(d[...,1],-1,1))))
def sph(n):i=np.arange(n)+.5;y=1-2*i/n;f=np.pi*(1+5**.5)*i;return np.stack([np.cos(f)*np.sqrt(1-y*y),y,np.sin(f)*np.sqrt(1-y*y)],1)
fn=lambda P,I:np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]])
HP=C+BL[1]*skin(BL[1])[:,None]
def world(m):return trimesh.Trimesh(np.r_[m['P'],HP],np.r_[m['I'],BL[2]+len(m['P'])],process=False)
def seen(m,n=260,lo=-.8):# 면마다 앞·뒤에서 보이는 횟수
    t=world(m);c=m['P'][m['I']].mean(1);N=un(fn(m['P'],m['I']));F=np.zeros((len(c),2))
    for w in sph(n):
        if w[1]<lo:continue
        g=N@w;s=np.sign(g);k=np.nonzero(abs(g)>.05)[0];o=c[k]+N[k]*(s[k]*2.5e-4)[:,None]+w*2e-4;h=t.ray.intersects_any(o,np.repeat(w[None],len(k),0));k=k[~h];F[k,(g[k]<0).astype(int)]+=abs(g[k])
    return F
def orient(m):
    F=seen(m);b=F[:,1]>F[:,0]*1.2+.2
    # 이웃끼리 뜻을 모은다(가닥 한 줄 안에서 뒤집힘이 섞이지 않게)
    f=np.zeros(len(m['P']));c=np.zeros(len(m['P']));w=F.sum(1)+.05;v=np.where(b,1.,-1.)*w
    for k in range(3):np.add.at(f,m['I'][:,k],v);np.add.at(c,m['I'][:,k],w)
    s=(f/np.maximum(c,1e-9))[m['I']].mean(1);b=np.where(F.sum(1)<.3,s>.25,b&(s>-.55));I=m['I'].copy();I[b]=I[b][:,::-1]
    # 뒤집은 뒤 면 방향이 어긋난 점은 제 면 방향으로
    f3=fn(m['P'],I);vN=np.zeros_like(m['P'])
    for k in range(3):np.add.at(vN,I[:,k],f3)
    vN=un(vN);t=np.zeros(len(m['P']),bool);t[I[b]]=True;d=(vN*m['N']).sum(1);N=m['N'].copy();k=t&(d<.35);N[k]=un(vN[k]+.35*un(m['P'][k]-C));print('뒤집은 면',b.sum(),'방향 고친 점',k.sum());return dict(m,I=I,N=N)
def first(m,d,mask=None):# 살에서 바깥으로 처음 만나는 머리, 가장 바깥 머리
    I=m['I'] if mask is None else m['I'][mask];t=trimesh.Trimesh(m['P'],I,process=False);lo=np.full(len(d),9.);hi=np.full(len(d),-1.);s=skin(d)
    for j in([0,0,0],[1,.3,.2],[-.8,.5,-.4]):
        q=un(d+np.array(j)*.0009);loc,ir,_=t.ray.intersects_location(np.repeat(C[None],len(d),0),q,multiple_hits=True);r=np.linalg.norm(loc-C,axis=1);k=r>s[ir]+.0015;np.minimum.at(lo,ir[k],r[k]);np.maximum.at(hi,ir,r)
    return lo,hi,s
def lining(m,a0,a1,e0,e1,na,ne,gap=.0025,ao=.62,sm=1.0):
    A=np.linspace(a0,a1,na);E=np.linspace(0,1,ne)[:,None]*(e1-e0)+e0;d=dirv(np.broadcast_to(A,(ne,na)),E*np.ones((1,na)));dd=d.reshape(-1,3);lo,hi,s=first(m,dd);r=np.where(lo<8,lo,np.nan).reshape(ne,na);S=s.reshape(ne,na)
    r=r-S;md=np.nanmedian(r)
    for _ in range(60):# 빈 곳은 둘레 값으로
        z=np.isnan(r)
        if not z.any():break
        p=np.pad(r,1,constant_values=np.nan);q=np.stack([p[:-2,1:-1],p[2:,1:-1],p[1:-1,:-2],p[1:-1,2:]]);import warnings;warnings.simplefilter('ignore');r=np.where(z,np.nanmin(q,0),r)
    h=np.where(lo<8,lo-s,9.).reshape(ne,na);r=minimum_filter(r,(3,3),mode='nearest');r=np.minimum(gaussian_filter(r,sm,mode='nearest'),h)-gap;r=np.maximum(r,.0006);P=(C+d*(S+r)[...,None]).reshape(-1,3)
    I=np.arange(ne*na).reshape(ne,na);q=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4);T=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]);f=fn(P,T);T=T[:,::-1] if (f*(P[T].mean(1)-C)).sum()<0 else T;f=fn(P,T);N=np.zeros_like(P)
    for k in range(3):np.add.at(N,T[:,k],f)
    return dict(P=P,N=un(un(N)*.6+dd*.4),I=T,U=np.tile([.5,.45],(len(P),1)),S=np.zeros(len(P)),A=np.full(len(P),250*ao))
def add(m,L,q=4,vis=True):
    n=len(m['P']);K=int(m['K'].max())+1;o=dict(m)
    for k in 'PNUSA':o[k]=np.concatenate([m[k],L[k]])
    o['K']=np.r_[m['K'],np.full(len(L['P']),K)];o['Q']=None if m['Q'] is None else np.r_[m['Q'],np.full(len(L['P']),float(q))];o['I']=np.r_[L['I']*0+L['I']+n,m['I']];o['nl']=len(L['I'])
    if vis:# 어디서도 안 보이는 면은 뺀다(둘레 한 줄은 남긴다)
        F=seen(o,420).sum(1)>0;F[o['nl']:]=True;v=np.zeros(len(o['P']),bool);v[L_:=np.unique(o['I'][:o['nl']][F[:o['nl']]])]=True
        F[:o['nl']]|=v[o['I'][:o['nl']]].any(1);o['I']=o['I'][F];u_=np.unique(o['I']);mp=np.full(len(o['P']),-1);mp[u_]=np.arange(len(u_));o['I']=mp[o['I']]
        for k in 'PNUSAKQ':
            if o[k] is not None:o[k]=o[k][u_]
        print('안감 면',F[:o['nl']].sum())
    if o['fl']:o['fl']=o['fl']+(len(o['I'])-len(m['I']))*3
    return o
def pick(m,cm,pts,S=520):# 그림 자리의 가닥 번호(가까운 순)
    p=np.array(cm['p']);f=un(np.array(cm['t'])-p);r=un(np.cross(f,[0,1,0]));up=np.cross(r,f);k=np.tan(np.radians(cm['f'])/2);t=trimesh.Trimesh(m['P'],m['I'],process=False)
    for x,y in pts:
        d=un(f+r*k*(x/S*2-1)-up*k*(y/S*2-1));loc,_,ti=t.ray.intersects_location(p[None],d[None],multiple_hits=True);o=np.argsort(np.linalg.norm(loc-p,axis=1));print((x,y),[(int(m['K'][m['I'][ti[j],0]]),round(float(np.linalg.norm(loc[j]-C)-skin(un(loc[j]-C)[None])[0]),4)) for j in o[:5]])
