"""산타(2027-01-01, 펫 산타 망토와 커플룩). 코트 = 오버핏 몸판에 폭신한 흰 털단(깃·앞·밑단·소매)과 검은 띠·금 버클, 원피스 = 긴팔 몸판을 치마('산타 스커트')에 넣어 입고 펫과 같은 방울 끈을 맨다.
   결과: n1game.json one['산타']. 모자는 play/34-santahat.js. 실행: python3 skirt.py; python3 santa.py"""
import sys;sys.argv=sys.argv[:1]
from onep import *
from hanbok import flat
from skirt import lump
def fur(T,X,r,wt,closed=0,k=18,seed=1,N0=None,wd=1.):
    """폭신한 털단: 밧줄처럼 결이 줄지지 않게, 자리로 정한 뭉치로 겉을 울퉁불퉁하게 한다"""
    X=np.array(X);n=len(X);t=un(np.gradient(X,axis=0) if not closed else np.roll(X,-1,0)-np.roll(X,1,0));N=np.array([T.near(x)[1] for x in X]) if N0 is None else N0
    for _ in range(8):N=un(np.r_[N[:1],(N[:-2]+2*N[1:-1]+N[2:])/4,N[-1:]] if not closed else np.roll(N,1,0)+2*N+np.roll(N,-1,0))
    b=un(np.cross(t,N));N=un(np.cross(b,t));P=[];K=[];a=np.arange(k)/k*2*np.pi
    for i in range(n):
        e=1. if closed else float(np.sqrt(np.clip(1-(1-min(i,n-1-i)/5.)**2,.02,1))) if min(i,n-1-i)<5 else 1.;g=X[i]+N[i]*(np.cos(a)*r)[:,None]+b[i]*(np.sin(a)*r*wd)[:,None];q=np.clip(lump(g+seed*.37),0,1);z=r*(.86+.30*q)*e;P.append(X[i]+N[i]*(np.cos(a)*z)[:,None]+b[i]*(np.sin(a)*z*wd)[:,None]);K+=list(.86+.14*q)
    Q=[[i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k] for i in range(n if closed else n-1) for j in range(k)];P=np.vstack(P);f=Q[len(Q)//2];c=X[(len(Q)//2)//k]
    if np.cross(P[f[2]]-P[f[0]],P[f[3]]-P[f[1]])@(P[f[0]]-c)<0:Q=[g[::-1] for g in Q]
    w=np.array([wt(x) for x in X])
    for _ in range(14 if closed else 3):w=(np.roll(w,1,0)+2*w+np.roll(w,-1,0))/4 if closed else np.r_[w[:1],(w[:-2]+2*w[1:-1]+w[2:])/4,w[-1:]]
    return P,Q,[v for v in w for _ in range(k)],K
def even(X,n,closed=0):
    X=np.array(X);Y=np.r_[X,X[:1]] if closed else X;s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Y,axis=0),axis=1))];u=np.linspace(0,s[-1],n+closed);u=u[:-1] if closed else u;return np.stack([np.interp(u,s,Y[:,k]) for k in range(3)],1)
def relax(X,k,closed=0):
    for _ in range(k):X=(np.roll(X,1,0)+2*X+np.roll(X,-1,0))/4 if closed else np.r_[X[:1],(X[:-2]+2*X[1:-1]+X[2:])/4,X[-1:]]
    return X
def pom(T,c,r,w,seed=0):
    R=[];K=[];m=26
    for i in range(15):
        h=.10+(np.pi-.20)*i/14;a=np.arange(m)/m*2*np.pi;v=np.stack([np.sin(h)*np.sin(a),np.full(m,np.cos(h)),np.sin(h)*np.cos(a)],1);q=np.sin(v[:,0]*17+v[:,1]*9+seed)*np.sin(v[:,1]*19+v[:,2]*7)*np.sin(v[:,2]*16+v[:,0]*5);R.append(c+v*(r*(1+.11*q))[:,None]);K.append(1.)
    return solid(T,R,K,w)
def neckfur(T,r,of,lift,gap=0):
    L=T.P[T.f[T.neck]];la=np.arctan2(L[:,0],L[:,2]-ZC);o=np.argsort(la);la,L=la[o],L[o];X=[]
    for h in np.linspace(-np.pi,np.pi,161)[:-1]:
        q=np.array([np.interp(h,np.r_[la[-1]-2*np.pi,la,la[0]+2*np.pi],np.r_[L[-1,c],L[:,c],L[0,c]]) for c in range(3)]);e=un(np.array([q[0],0,q[2]-ZC]));X.append(q+e*of+[0,lift,0])
    X=relax(even(X,150,1),14,1);c=X.mean(0);return fur(T,X,r,T.wt,1,seed=5,N0=un((X-c)*[1,.2,1]+[0,.02,0]))
def frontfur(T,TB,ya,yb,r,of=.0032,wd=1.25):
    ys=np.linspace(ya,yb,70);Q=[TB.at(0,y) for y in ys];X=relax(np.array([q+n*of for q,n in Q]),6);return fur(T,X,r,TB.wt,0,seed=6,wd=wd)
def cufffur(T,TA,t,r,wd,of=.0020,m=40):
    from body import AX
    L=[]
    for s in(1,-1):
        c=AX.at(t);u=np.arange(m)/m*2*np.pi;d=flat(AX,t,AX.ring(np.full(m,t),u,np.full(m,.02))-c);X=cast(TA,np.tile(c*[s,1,1],(m,1)),d*[s,1,1]);g=np.linalg.norm(X-c*[s,1,1],axis=1);g=np.where(np.isnan(g),np.nanmedian(g),g);F=np.fft.rfft(g);F[3:]=0;g=np.fft.irfft(F,m)
        X=c*[s,1,1]+d*[s,1,1]*(g+of)[:,None];w=np.mean([TA.wt(x) for x in X],0);L.append(fur(T,X,r,lambda x:w,1,seed=7,N0=d*[s,1,1],wd=wd))
    return L
def coat():
    T=exact(mk('오버긴'));TB,TA=armsplit(T);O={}
    # 밑단: 옆이 올라간 자락을 따라간다
    a=np.linspace(-np.pi,np.pi,181)[:-1];b=np.arctan2(TB.P[:,0],TB.P[:,2]-ZC);he=relax(np.array([TB.P[np.abs((b-q+np.pi)%(2*np.pi)-np.pi)<.09][:,1].min() for q in a])[:,None],12,1)[:,0];print('밑단',he.min().round(4),he.max().round(4))
    d=np.stack([np.sin(a),0*a,np.cos(a)],1);X=relax(cast(TB,np.stack([0*a,he+.0110,0*a+ZC],1),d),6,1)+d*.0030;hm=fur(T,X,.0145,TB.wt,1,seed=8,N0=d,wd=1.15)
    O['털']=out(join([neckfur(T,.0205,.0085,.0020),frontfur(T,T,.6020,he[90]+.016,.0155),hm]+cufffur(T,TA,.1690,.0135,1.35)),T)
    y0,y1=.3960,.4230;O['띠']=ring_(T,TB,y0,y1);buck(O,T,TB,(y0+y1)/2,.0215,.0200,.0165);return O
def ring_(T,TB,y0,y1,th=.0052,m=120):
    a=np.arange(m)/m*2*np.pi;d=np.stack([np.sin(a),0*a,np.cos(a)],1);ys=[y0,y0+.0007,*np.linspace(y0,y1,5)[1:-1],y1-.0007,y1];g=np.array([np.linalg.norm(cast(TB,np.stack([0*a,0*a+y,0*a+ZC],1),d)-[0,y,ZC],axis=1) for y in ys]).max(0);F=np.fft.rfft(g);F[9:]=0;g=np.maximum(np.fft.irfft(F,m),g-.0006)+.0006-.0075*np.abs(np.sin(a))**5   # 옆구리는 팔을 내리면 몸판이 들어가 그만큼 들인다
    G=np.array([d*g[:,None]+[0,y,ZC] for y in ys]);N=np.array([d]*len(ys));yc=(y0+y1)/2;w0=(TB.wt(TB.at(0,yc)[0])+TB.wt(TB.at(0,yc,1)[0]))/2;W=np.array([TB.wt(x) for x in d*g[:,None]+[0,yc,ZC]]);W=W*.5+w0*.5
    for _ in range(10):W=(np.roll(W,1,0)+2*W+np.roll(W,-1,0))/4
    q=out(join([sheet(G,N,[w for _ in ys for w in W],th,1)]),T);q['g']=b64(np.zeros(len(U(q['g'],'u1'))),'u1');return q
def buck(O,T,TB,y,w,h,z):
    q,n=TB.at(0,y);t=np.arange(36)/36*2*np.pi;c,s=np.cos(t),np.sin(t);r=(np.abs(c)**5+np.abs(s)**5)**(-.2);wt=TB.wt(q);R=[q+n*(z+d_)+np.stack([c*r*w*k,s*r*h*k,0*t],1) for k,d_ in((.97,-.0060),(1.,-.0012),(1.,.0016),(.93,.0032),(.74,.0032),(.66,.0016),(.64,-.0060))];P,Q,K,_=(*solid(T,R[:-1],[.7,.95,1,1,1,.8],wt)[:2],None,None)
    # 가운데는 뚫린 것처럼 띠 색을 비춘다: 금 테와 걸쇠만 금색, 속은 따로
    g=solid(T,R[:-1],[.7,.95,1,1,1,.8],wt);O['버클']=out(join([g,solid(T,[q+n*(z+d_)+np.stack([c*r*w*.16+w*.05,s*r*h*.13,0*t],1)*[2.4*k,k,1] for k,d_ in((1.,.0000),(1.,.0042),(.8,.0052))],[.8,1,1],wt)]),T)
    O['버클속']=out(join([solid(T,[q+n*(z+d_)+np.stack([c*r*w*k,s*r*h*k,0*t],1) for k,d_ in((.72,.0000),(.72,.0024),(.60,.0025))],[.8,.9,.9],wt)]),T)
def dress():
    T=exact(mk('긴팔티'));TB,TA=armsplit(T,'긴팔티');O={}
    O['털치']=out(join([neckfur(T,.0195,.0080,.0010),frontfur(T,T,.5960,.3830,.0135)]+cufffur(T,TA,.1660,.0130,1.35)),T)
    y0,y1=.3560,.3850;O['띠치']=out(join([waist(T,y0,y1,of=.0055)]),T);F=FIT['jeans'];z=F['f'][0];yc=(y0+y1)/2;t=np.arange(36)/36*2*np.pi;c,s=np.cos(t),np.sin(t);r=(np.abs(c)**5+np.abs(s)**5)**(-.2);w=np.zeros(27);w[0]=.86;w[1]=.14;W,H_,e=.0195,.0185,.0110
    f=lambda k,d_,kx=1,ky=1:np.stack([c*r*W*k*kx,yc+s*r*H_*k*ky,0*t+z+e+d_],1)
    O['버클치']=out(join([solid(T,[f(k,d_) for k,d_ in((.97,-.0060),(1.,-.0012),(1.,.0016),(.93,.0032),(.74,.0032),(.66,.0016))],[.7,.95,1,1,1,.8],w),solid(T,[f(1,d_,.40*k,.14*k) for k,d_ in((1.,.0),(1.,.0042),(.8,.0052))],[.8,1,1],w)]),T);O['버클속치']=out(join([solid(T,[f(k,d_) for k,d_ in((.72,.0),(.72,.0024),(.60,.0025))],[.8,.9,.9],w)]),T)
    # 방울 끈: 목 털 밑에서 맨 리본 고리 둘과 길이가 다른 두 가닥, 끝마다 털방울
    q,n=T.at(0,.5600);n=un(n*[0,1,1]);w0=T.wt(T.at(0,.5450)[0]);ux=np.array([1.,0,0]);uy=np.cross(n,ux);o=q+n*.0190;B=[];P=[]
    for s_ in(1,-1):
        X=np.array([o+ux*s_*(.0025+.0300*np.sin(h/2))*np.ones(1)+uy*(.0120*np.sin(h)*1.0+.0035*np.sin(h/2))+n*(.0035*np.sin(h/2)) for h in np.linspace(0,2*np.pi,26)]);R=ends(pipe(X,.0036,10),X,.0036);B.append(solid(T,R,[1]*len(R),w0))
        ln=.060 if s_>0 else .074;Y=[]
        for v in np.linspace(0,1,14):
            x=s_*(.004+.0200*v**.8);y=.5590-ln*v;p,nn=T.at(x,y);Y.append(p+nn*(.0190*(1-v)**1.5+.0075+.006*v))
        Y=relax(np.array(Y),3);R=ends(pipe(Y,.0032,10),Y,.0032);a_=solid(T,R,[1]*len(R));B.append((a_[0],a_[1],[T.wt(p) for p in a_[0]],a_[3]));p,nn=T.at(*Y[-1][:2]);P.append(pom(T,Y[-1]+[0,-.0100,0]+nn*.0050,.0150,T.wt(Y[-1]),s_))
    B.append(pom(T,o+n*.002,.0072,w0));O['끈']=out(join(B),T);O['방울']=out(join(P),T);return O
if __name__=='__main__':
    O={**coat(),**dress()};J=json.load(open(GJ));J['one']['산타']=O;json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print({k:len(U(b['p'],'<i2'))//3 for k,b in O.items()})
