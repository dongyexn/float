"""앞머리 안쪽 면(2026-12-30 사용자: 사이드뱅 머리 안쪽 공간이 보인다): python3 inner.py 들어갈n1game.json 나갈.json
 얇은 겉면만 있는 앞머리는 옆·아래에서 보면 뒷면이 까맣게 드러난다. 밖에서 뒷면이 보이는 면만 골라 안쪽에 한 장 더 대고(겉면과 같은 방향의 빛, 조금 어둡게),
 이마 헤어라인의 톱니와 이마 위 속머리의 패인 골을 고른다. 이미 한 자료에 두 번 돌리지 않는다. sideb.py·run.py 다음에 돌린다."""
import sys,copy
from util import *
from scipy.sparse import coo_matrix,diags
def adj(m):
    I=m['I'];n=len(m['P']);key=np.round(m['P']*2e4).astype(int);_,g=np.unique(np.c_[key,m['K']],axis=0,return_inverse=True);g=g.ravel();J=g[I];k=g.max()+1
    a=np.r_[J[:,0],J[:,1],J[:,2]];b=np.r_[J[:,1],J[:,2],J[:,0]];A=coo_matrix((np.ones(len(a)),(a,b)),shape=(k,k)).tocsr();A=((A+A.T)>0).astype(float);return g,k,diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def hairline(m,f=26,rng=(-64,64),bw=5.,lift=.0035):      # 이마 헤어라인: 테두리 점의 올려본각을 방위별로 매끈하게 다시 놓고(위로 갈수록 사라진다), 살에 스치지 않게 조금 띄운다
    I=m['I'];v=m['K']==f;g,k,_=adj(m);J=g[I[v[I].all(1)]];e=Counter(tuple(sorted((t[i],t[(i+1)%3]))) for t in J for i in range(3));b=np.zeros(k,bool);b[[x for q,n in e.items() if n==1 for x in q]]=True
    P=m['P'];h=hgt(P);a,el=azel(un(P-C));q=b[g]&v&(P[:,2]>0)&(el<40)&(np.abs(h)<.003);A,E_=a[q],el[q];ga=np.arange(rng[0],rng[1]+.5,.5);sm=[]
    for x in ga:
        w=np.exp(-.5*((A-x)/bw)**2);M=np.c_[np.ones(len(A)),A-x,(A-x)**2]*w[:,None];sm.append(np.linalg.lstsq(M,E_*w,rcond=None)[0][0])
    o=np.argsort(A);d=np.interp(a,ga,sm)-np.interp(a,A[o],E_[o]);up=el-np.interp(a,A[o],E_[o]);w=v*(P[:,2]>0)*ss(12,0,up)*ss(rng[0],rng[0]+8,a)*ss(rng[1],rng[1]-8,a)*(h<.05)
    print('헤어라인 물결(도) 최대',round(float(np.abs(d[q]*w[q]).max()),2));e2=np.radians(el+d*w);r=np.radians(a);D_=np.stack([np.sin(r)*np.cos(e2),np.sin(e2),np.cos(r)*np.cos(e2)],-1)
    h2=h+np.maximum(lift-h,0)*w;P2=C+D_*(skin(D_)+h2)[:,None];return dict(m,P=np.where((w>0)[:,None],P2,P))
def fill(m,f=26,a0=-58,a1=-9,n=22,k=12):      # 가르마 반대쪽 앞머리 밑은 속머리가 없어 이마가 비쳤다: 헤어라인을 좌우로 옮겨 살 위에 한 장 잇는다
    v=m['K']==f;P=m['P'][v];a,e=azel(un(P-C));h=hgt(P);az=np.linspace(a1,a0,n);T=cKDTree(np.c_[a,e]);lo=lambda x:np.array([e[(np.abs(a-y)<2)&(P[:,2]>0)].min() for y in np.abs(x)])
    L=lo(az);L=np.convolve(np.pad(L,3,mode='edge'),np.ones(7)/7,'valid');s=np.linspace(0,1,k)**1.2;AZ,_=np.meshgrid(az,s);EL=L[None]+(56-L[None])*s[:,None];r=np.radians(AZ);q=np.radians(EL);d=np.stack([np.sin(r)*np.cos(q),np.sin(q),np.cos(r)*np.cos(q)],-1).reshape(-1,3)
    j=T.query(np.c_[np.maximum(AZ.ravel(),a.min()+3),EL.ravel()],k=6)[1];H_=h[j].mean(1);sr=skin(d);o=C+d*sr[:,None];t=world(m);loc,ir,_=t.ray.intersects_location(o+d*1e-3,d,multiple_hits=False);cl=np.full(len(d),9.);cl[ir]=np.linalg.norm(loc-o[ir],axis=1)
    edge=ss(a1,a1-6,AZ.ravel());H_=np.maximum(np.minimum(np.minimum(H_,.022),cl*.6+(1-edge)*0),.0035)-(1-edge)*.0015      # 이어지는 쪽은 살짝 밑으로
    P2=C+d*(sr+H_)[:,None];I=np.arange(k*n).reshape(k,n);F=np.concatenate([np.stack([I[:-1,:-1],I[1:,1:],I[1:,:-1]],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:]],-1).reshape(-1,3)])
    if (fn(P2,F)*d[F[:,0]]).sum()<0:F=F[:,::-1]
    N=np.zeros_like(P2);ff=fn(P2,F)
    for q_ in range(3):np.add.at(N,F[:,q_],ff)
    g=lambda x:x[v][j].mean(1);print('속머리 이음',len(F));return dict(P=P2,N=un(N),I=F,U=m['U'][v][j[:,0]],S=g(m['S']),A=g(m['A']))
def plug(m,c,rad=.013,n=10):      # 가닥 셋이 만나는 자리의 바늘구멍: 겉면 바로 밑에 작은 덮개
    c=np.array(c);d=un(c-C);x=un(np.cross(d,[0,0,1.]));y=np.cross(d,x);t=np.linspace(0,2*np.pi,n,endpoint=False);j=np.argmin(np.linalg.norm(m['P']-c,axis=1));P=np.r_[c[None],c+rad*(np.cos(t)[:,None]*x+np.sin(t)[:,None]*y)-d*.004];I=np.array([[0,1+i,1+(i+1)%n] for i in range(n)])
    if (fn(P,I)@d).sum()<0:I=I[:,::-1]
    return dict(P=P,N=np.repeat(m['N'][j][None],n+1,0),I=I,U=np.repeat(m['U'][j][None],n+1,0),S=np.full(n+1,m['S'][j]),A=np.full(n+1,m['A'][j]))
def dent(m,Ks,az,el,it=120):      # 앞머리 밑 속머리의 가르마 골: 여기서는 때처럼 보인다
    g,k,A=adj(m);m=dict(m,P=m['P'].copy(),N=m['N'].copy(),A=m['A'].copy());v=np.isin(m['K'],Ks);Q=m['P']-C;r=np.linalg.norm(Q,axis=1);a,e=azel(Q/r[:,None]);w=ss(az[0]-8,az[0],a)*ss(az[1]+8,az[1],a)*ss(el+14,el,e)*v;W=np.zeros(k);W[g]=w
    for q in('A',0,1,2):
        x=r if q=='r' else m['A'] if q=='A' else m['N'][:,q];X=np.zeros(k);X[g]=x;X0=X.copy()
        for _ in range(it):X=X*(1-.6*W)+(A@X)*.6*W
        if q=='A':m['A']=np.where(v,X[g],m['A'])
        else:m['N'][:,q]=np.where(v,X[g],m['N'][:,q])
    m['N']=un(m['N']);return m      # 자리는 그대로 두고 음영만(자리를 옮기면 헤어라인이 상한다)
def backs(m,n=700):      # 게임에서 볼 수 있는 방향(옆·위·조금 아래)에서 뒷면이 보이는 면
    t=world(m);I=m['I'];N=un(fn(m['P'],I));V=m['P'][I];B=np.zeros(len(I),int);S=[(1/3,1/3,1/3),(.7,.15,.15),(.15,.7,.15),(.15,.15,.7)]
    for w in sph(n):
        if w[1]<-.55:continue
        j=np.nonzero((N@w)<-.02)[0]
        for s in S:
            c=np.einsum('i,nij->nj',np.array(s),V[j]);h=t.ray.intersects_any(c-N[j]*3e-4+w*3e-4,np.repeat(w[None],len(j),0));np.add.at(B,j[~h],1)
    return B
def lit(N):      # 속에서 보이는 면의 빛: 아래를 보는 면이 검은 줄이 되지 않게
    N=un(N)+np.array([0,.55,.25]);N=un(N);N[:,1]=np.maximum(N[:,1],.22);return un(N)
def inner(m,front,gap=.016,ao=.80,ring=2):
    B=backs(m);I=m['I'];top=((un(fn(m['P'],I))*un(m['P'][I].mean(1)-C)).sum(1)>.25)&np.isin(m['K'][I[:,0]],front);s=(B>0)&top      # 겉면만. 옆벽은 이미 안쪽을 본다
    for _ in range(ring):v=np.zeros(len(m['P']),bool);v[I[s].ravel()]=True;s=v[I].any(1)&top      # 이웃까지 넓혀 가장자리에 틈이 없게
    u,J=np.unique(I[s].ravel(),return_inverse=True);J=J.reshape(-1,3);P0=m['P'][u];e=Counter(tuple(sorted((t[i],t[(i+1)%3]))) for t in J for i in range(3))
    # 가닥 테두리에서는 겉면에 붙고 안으로 갈수록 두꺼워지는 렌즈. 테두리는 조금 안으로 들여 겉으로 새지 않게
    T=I[top];eo=Counter(tuple(sorted((t[i],t[(i+1)%3]))) for t in T for i in range(3));key=lambda i:(int(m['K'][i]),)+tuple(np.round(m['P'][i]*2e4).astype(int));ec=Counter()
    for (a,b_),n_ in eo.items():ec[tuple(sorted((key(a),key(b_))))]+=n_
    rk={x for q,n_ in ec.items() if n_==1 for x in q};R_=np.array([key(i) in rk for i in u]);tr=cKDTree(P0[R_]);kk=m['K'][u];ds=np.full(len(u),9.)
    for k_ in np.unique(kk):
        q=(kk==k_)&R_
        if q.any():ds[kk==k_]=cKDTree(P0[q]).query(P0[kk==k_])[0]
    pf=np.sqrt(np.maximum(1-(1-np.clip(ds/.030,0,1))**2,0));d=un(P0-C);nb=np.zeros_like(P0);nc=np.zeros(len(u))
    for a in range(3):
        for b_ in range(3):
            if a!=b_:q=~R_[J[:,b_]];np.add.at(nb,J[q,a],P0[J[q,b_]]);np.add.at(nc,J[q,a],1)
    P=np.where((R_&(nc>0))[:,None],P0*.65+nb/np.maximum(nc,1)[:,None]*.35,P0);P=P-d*(.002+gap*pf)[:,None];h=hgt(P);P=P+d*np.maximum(np.minimum(.002,hgt(P0)*.5)-h,0)[:,None]
    F=J[:,::-1];N=np.zeros_like(P);f=fn(P,F)
    for a in range(3):np.add.at(N,F[:,a],f)
    print('뒷면이 보이던 면',int((B>0).sum()),'→ 안쪽 면',len(J));return dict(P=P,N=lit(N),I=F,U=m['U'][u],S=m['S'][u],A=m['A'][u]*ao)
def walls(m,front):      # 가닥 옆벽의 안쪽 줄: 바깥 방향으로 빛을 받아 속에서 보면 까맣다 → 제 방향으로
    I=m['I'];f=un(fn(m['P'],I));N=np.zeros_like(m['P'])
    for a in range(3):np.add.at(N,I[:,a],fn(m['P'],I))
    N=un(N);d=un(m['P']-C);v=np.isin(m['K'],front)&((N*d).sum(1)<-.25);w=v*ss(-.40,-.75,(N*d).sum(1));m=dict(m,N=un(m['N']*(1-w[:,None])+lit(N)*w[:,None]));print('옆벽 안쪽 점',int(v.sum()));return m
if __name__=='__main__':
    m=load('sideb');K=m['K'];n0=len(m['I'])
    F_=sorted(set(K.tolist())-{26,44});m=dent(m,[44,26],(-4,34),30);m=hairline(m);m=add(m,fill(m),vis=False);m=add(m,plug(m,[.0972,1.4082,.3485],.004),vis=False);m=add(walls(m,F_),inner(m,F_),vis=False)
    print('사이드뱅',n0,'→',len(m['I']),'점',len(m['P']));assert len(m['P'])<65536
    b=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode();D=copy.deepcopy(G);h=next(h for h in D['hairs'] if h['id']=='sideb')
    h.update(p=b(np.round(m['P']*16384).clip(-32767,32767).astype('<i2')),n=b(np.round(un(m['N'])*127).astype('i1')),i=b(m['I'].astype('<u2')),uv=b(np.round(m['U'].clip(0,1)*65535).astype('<u2')),sw=b(np.round(m['S']).astype('u1')),k=b(m['K'].astype('u1')),ao=b(np.round(m['A']).clip(0,255).astype('u1')))
    if m.get('fl'):h['fl']=int(m['fl'])
    json.dump(D,open(sys.argv[2],'w'),separators=(',',':'),ensure_ascii=False)
