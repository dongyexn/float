"""사이드뱅 앞머리를 이마에 붙인다(2026-12-30 사용자: "겉면을 머리에 안착시키면 되는 거 아닌가"): python3 seat.py 손질한n1game.json 나갈.json
 앞머리 끝이 이마에서 머리 반지름의 3분의 1쯤 떠 있어 옆에서 속이 들여다보였다. 떠 있던 만큼만 안으로 옮기고(seat), 옆벽을 이마까지 내려오는 옆면으로 바꾸고(close),
 이마 헤어라인 톱니를 편다(hairline). 이미 한 자료에 두 번 돌리지 않는다. sideb.py·run.py 다음에 한 번."""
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
    edge=ss(a1,a1-6,AZ.ravel());H_=np.maximum(np.where(edge>.5,np.minimum(cl*.85,.075),np.minimum(H_,cl*.6)),.0035)-(1-edge)*.0015      # 이어지는 쪽은 살짝 밑으로
    P2=C+d*(sr+H_)[:,None];I=np.arange(k*n).reshape(k,n);F=np.concatenate([np.stack([I[:-1,:-1],I[1:,1:],I[1:,:-1]],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:]],-1).reshape(-1,3)])
    if (fn(P2,F)*d[F[:,0]]).sum()<0:F=F[:,::-1]
    N=np.zeros_like(P2);ff=fn(P2,F)
    for q_ in range(3):np.add.at(N,F[:,q_],ff)
    g=lambda x:x[v][j].mean(1);print('속머리 이음',len(F));return dict(P=P2,N=un(N),I=F,U=m['U'][v][j[:,0]],S=g(m['S']),A=g(m['A']))
def close(m,tops=(4,6,8,10,12,14,16,18,20,22,24),el=(46,60)):      # 앞머리 옆벽을 새로: 원본은 벽이 중간에서 끝나고 절반은 뒤집혀 있어 안쪽이 까맣게 보였다. 가닥 테두리에서 살까지 바로 내려오는 옆면으로 바꾼다
    I=m['I'];K=m['K'];new=[];old=np.zeros(len(I),bool)
    for k in tops:
        f=I[(K[I]==k).all(1)];key=np.unique(np.round(m['P'][K==k]*2e4).astype(int),axis=0,return_inverse=True)[1].ravel();g=np.full(len(K),-1);g[K==k]=key;ids=np.nonzero(K==k)[0];rep=np.zeros(key.max()+1,int);rep[key]=ids
        e={}
        for t in f:
            for x in range(3):a,b=g[t[x]],g[t[(x+1)%3]];e[(a,b)]=(t[x],t[(x+1)%3])
        E=[(rep[a],rep[b]) for (a,b) in e if (b,a) not in e and a!=b];E=np.array(E);P=m['P'];a_,e_=azel(un(P[E].mean(1)-C));E=E[(e_<el[1])]
        if not len(E):continue
        u,J=np.unique(E.ravel(),return_inverse=True);J=J.reshape(-1,2);Q=P[u];d=un(Q-C);h=hgt(Q);_,eu=azel(d);T=m['P'][K==k];kt=cKDTree(T);mid=np.array([T[q].mean(0) for q in kt.query_ball_point(Q,.05)]);inn=un(mid-C)-d;inn-=d*(inn*d).sum(1)[:,None];L=np.linalg.norm(inn,axis=1);inn=inn/np.maximum(L,1e-6)[:,None]
        tp=T[np.argmin(azel(un(T-C))[1])];w=(1-ss(el[0],el[1],eu))*(.30+.70*ss(.015,.09,np.linalg.norm(Q-tp,axis=1)));rows=[Q];out=[-inn]
        for z,gi in((.22,.004),(.60,.011),(1.,.020)):dn=un(d+inn*np.minimum(gi,L*.6)[:,None]/np.linalg.norm(Q-C,axis=1)[:,None]);dep=np.maximum(h-.0012,0)*z*w+(1-w)*np.minimum(h*.5,.03)*z;rows.append(C+dn*(skin(dn)+h-dep)[:,None])
        n=len(u);R_=np.concatenate(rows);F=[]
        for r in range(3):
            A,B=J[:,0]+r*n,J[:,1]+r*n;F+=[np.stack([A,A+n,B],1),np.stack([B,A+n,B+n],1)]      # 겉면 테두리와 이어 돌아 바깥을 본다
        F=np.concatenate(F);N=np.zeros_like(R_);fq=fn(R_,F)
        for x in range(3):np.add.at(N,F[:,x],fq)
        if (fq*(-inn)[F[:,0]%n]).sum()<0:F=F[:,::-1];N=-N
        N=un(N);nt=m['N'][u];N[:n]=nt;N[n:]=un(un(N[n:]*np.array([1,.6,1]))+np.array([0,.35,.15])+np.repeat([.6,.3,.1],n)[:,None]*np.tile(nt,(3,1)))
        up=np.tile(ss(12,28,eu),4)[:,None];sk_=un(np.tile(d,(4,1))*np.array([1,.5,1])+np.array([0,.45,.25]));N=un(N*(1-up)+un(np.tile(nt,(4,1))*.5+sk_*.5)*up)      # 가르마 밑 아치는 아래를 보는 면이라 까만 홈으로 보인다: 겉면과 비슷하게 빛을 받게
        ao=np.repeat([1.,.94,.88,.80],n);ao=ao+(np.repeat([1.,.98,.95,.92],n)-ao)*up[:,0];new.append(dict(P=R_,N=N,I=F,U=np.tile(m['U'][u],(4,1)),S=np.tile(m['S'][u],4),A=np.tile(m['A'][u],4)*ao));old|=(K[I]==k+1).all(1)
    fl=m.get('fl');keep=~old;m=dict(m,I=I[keep],fl=None if not fl else int(fl-3*old[:fl//3].sum()));used=np.zeros(len(K),bool);used[m['I']]=True;ix=np.cumsum(used)-1;m['I']=ix[m['I']]
    for q in('P','N','U','S','K','A','Q'):
        if m.get(q) is not None:m[q]=m[q][used]
    for x in new:m=add(m,x,vis=False)
    print('옛 옆벽',int(old.sum()),'→ 새 옆면',sum(len(x['I']) for x in new));return m
def dent(m,Ks,az,el,it=120):      # 앞머리 밑 속머리의 가르마 골: 여기서는 때처럼 보인다
    g,k,A=adj(m);m=dict(m,P=m['P'].copy(),N=m['N'].copy(),A=m['A'].copy());v=np.isin(m['K'],Ks);Q=m['P']-C;r=np.linalg.norm(Q,axis=1);a,e=azel(Q/r[:,None]);w=ss(az[0]-8,az[0],a)*ss(az[1]+8,az[1],a)*ss(el+14,el,e)*v;W=np.zeros(k);W[g]=w
    for q in('A',0,1,2):
        x=r if q=='r' else m['A'] if q=='A' else m['N'][:,q];X=np.zeros(k);X[g]=x;X0=X.copy()
        for _ in range(it):X=X*(1-.6*W)+(A@X)*.6*W
        if q=='A':m['A']=np.where(v,X[g],m['A'])
        else:m['N'][:,q]=np.where(v,X[g],m['N'][:,q])
    m['N']=un(m['N']);return m      # 자리는 그대로 두고 음영만(자리를 옮기면 헤어라인이 상한다)
def seat(m,t=((-35,.018),(-20,.022),(0,.031),(15,.045),(28,.074),(40,.108),(60,.15)),el=(26,68),az=(62,92)):      # 겉면을 이마에 안착(2026-12-30 사용자): 앞머리가 살에서 떠 있던 만큼만 안으로 옮긴다. 두께·골은 그대로이고, 한 방향의 가닥은 높이 순서대로만 옮겨서 겹친 순서가 바뀌지 않는다
    from scipy.ndimage import gaussian_filter;from scipy.interpolate import RegularGridInterpolator as RI,PchipInterpolator;PC_=lambda e:PchipInterpolator(*np.array(t,float).T)(np.clip(e,-35,60))      # t: 올려본각마다 앞머리 겉이 놓일 높이
    g=np.radians(np.arange(-180,180,2.));q=np.radians(np.arange(-89,90,2.));A,E=np.meshgrid(g,q);D=np.stack([np.sin(A)*np.cos(E),np.sin(E),np.cos(A)*np.cos(E)],-1);md=('nearest','wrap');f=lambda F,a,e:RI((q,g),F,bounds_error=False,fill_value=None)(np.radians(np.c_[e,a]))
    S0=skin(D);S1=gaussian_filter(np.maximum(gaussian_filter(S0,(3,3),mode=md),S0),(1.5,1.5),mode=md)      # 눈두덩·코의 굴곡이 머리에 찍히지 않게 고른 살
    X=rad(m,sorted(set(m['K'].tolist())-{26,44,45,46}),D.reshape(-1,3)).reshape(A.shape);ok=(X>0).astype(float);X=np.where(X>0,X-S1,0);num=den=0
    for sg,w_ in((3.,1.),(8.,.02),(20.,.0005)):num=num+w_*gaussian_filter(X*ok,(sg,sg),mode=md);den=den+w_*gaussian_filter(ok,(sg,sg),mode=md)
    HO_=gaussian_filter(num/den,(1.5,1.5),mode=md)      # 방향마다 맨 바깥 가닥의 높이(고른 값)
    P=m['P'];d=un(P-C);r=np.linalg.norm(P-C,axis=1);a,e=azel(d);s0=skin(d);sk=np.maximum(f(S1,a,e),s0);h=r-sk;w=(1-ss(el[0],el[1],e))*(1-ss(az[0],az[1],np.abs(a)))
    T_=PC_(e);tau=.006;bs=np.where(h<.015,h,.015+.12*(h-.015));sh=np.maximum(f(HO_,a,e)-T_,0);h2=bs+tau*np.logaddexp(0,(h-bs-sh)/tau)-tau*np.logaddexp(0,-sh/tau)      # 살에 붙은 속머리(1.5cm 밑)는 그대로 둔다
    h2=np.minimum(h2,h);r2=np.where(r-s0>0,np.maximum(sk+h+(h2-h)*w,np.minimum(r,s0+.0008)),r);P2=C+d*r2[:,None]
    G_,n,_=adj(m);I=m['I']
    def vn(P):
        N=np.zeros((n,3));F=fn(P,I)
        for i in range(3):np.add.at(N,G_[I[:,i]],F)
        return un(N)[G_]
    N=un(m['N']+(vn(P2)-vn(P))*(w>0)[:,None]);print('안착: 최대 이동 %.3f, 앞머리 끝 높이 %.3f → %.3f'%((r-r2).max(),np.percentile(h[(w>.9)],95),np.percentile((r2-s0)[w>.9],95)));return dict(m,P=P2,N=N)
if __name__=='__main__':
    m=load('sideb');K=m['K'];n0=len(m['I'])
    m=dent(m,[44,26],(-4,34),30);m=hairline(m);m=add(m,fill(m),vis=False);m=close(seat(m))
    print('사이드뱅',n0,'→',len(m['I']),'점',len(m['P']));assert len(m['P'])<65536
    b=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode();D=copy.deepcopy(G);h=next(h for h in D['hairs'] if h['id']=='sideb')
    h.update(p=b(np.round(m['P']*16384).clip(-32767,32767).astype('<i2')),n=b(np.round(un(m['N'])*127).astype('i1')),i=b(m['I'].astype('<u2')),uv=b(np.round(m['U'].clip(0,1)*65535).astype('<u2')),sw=b(np.round(m['S']).astype('u1')),k=b(m['K'].astype('u1')),ao=b(np.round(m['A']).clip(0,255).astype('u1')))
    if m.get('fl'):h['fl']=int(m['fl'])
    json.dump(D,open(sys.argv[2],'w'),separators=(',',':'),ensure_ascii=False)
