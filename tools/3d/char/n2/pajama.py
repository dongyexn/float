"""잠옷(2027-01-01): 파자마와 동물 후드 잠옷(공룡·꿀벌·펭귄). 바탕은 오버핏 몸판(오버긴)과 조거·슬랙스, 여기서는 얹는 조각만. 머리에 쓴 동물 후드와 수면 모자는 play/34-rainhood.js. 순서: onep.py → rain.py → pajama.py
   동물 잠옷의 색은 펫 옷(pets/n2/wear.js)과 같다 — 커플룩"""
import sys;sys.argv=sys.argv[:1]
from onep import *
from rain import hood
import onep as _O
_c=_O.cast
def cast(T,O_,D_):
    """점과 점 사이로 새는 광선은 살짝 옮겨 다시 쏜다"""
    O_,D_=np.asarray(O_,float),np.asarray(D_,float);R=_c(T,O_,D_)
    for e in(.0004,-.0004,.0010,-.0010,.0020,-.0020):
        k=np.isnan(R).any(1)
        if not k.any():break
        R[k]=_c(T,O_[k]+[e*.7,e,e*.3],D_[k])
    return R
_O.cast=cast
from scipy.interpolate import PchipInterpolator as PI
def fin(T,q,n,t,L,H,W,s=1,m=18,w=None,sink=.004):
    """둥근 지느러미(등 뿔): 밑 길이 L(t 방향), 높이 H, 두께 W. 끝이 뒤로 조금 눕는다"""
    n=un(n);t=un(t-n*(t@n));b=np.cross(n,t);R=[]
    for h in(-sink/H,.0,.25,.5,.72,.88,.97):
        k=max(.0,1-max(h,0))**.72;c=q+n*H*h-t*L*.16*max(h,0)**1.5*s;a=np.arange(m)/m*2*np.pi;R.append(c+np.outer(np.cos(a)*L*.5*k,t)+np.outer(np.sin(a)*W*.5*(.35+.65*k),b))
    return solid(T,R,[.82,.88,1,1,1,1,1],T.wt(q) if w is None else w)
def ball(T,c,r,w,sc=(1,1,1),m=18,k=1.):
    a=np.arange(m)/m*2*np.pi;R=[np.array(c)+np.stack([np.cos(a)*np.sin(h)*r*sc[0],0*a+np.cos(h)*r*sc[1],np.sin(a)*np.sin(h)*r*sc[2]],1) for h in np.linspace(.12,np.pi-.12,11)];return solid(T,R,[k]*len(R),w)
def belly(TB,y0,y1,w,rb=.5,rt=.5):return patch(TB,0,(y0+y1)/2,w,y1-y0,th=.0030,rd=rb,rt=rt,nu=21,nv=25)
def knobs(TB,ys,r=.0078):return join(studs(TB,[(0.,y) for y in ys],r=r,of=.0046))
def back(T,y):q,n=T.at(.0,y,1);return q,un(n)
def tail(T,pts,rr,m=20):
    """엉덩이에 단단히 붙은 꼬리"""
    P=np.array(pts);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];v=np.linspace(0,l[-1],15);X=np.stack([PI(l,P[:,k])(v) for k in range(3)],1);r=PI(l,rr)(v);return X,r
HIP=np.zeros(27);HIP[0]=1.
Y0,Y1=.2640,.4120
def whole():
    """허리 이음매 없는 한 장(완성 자리): 윗옷 허리(.41)에서 바지 골반(.264)까지. 위아래 끝은 천 속으로 스며 단이 보이지 않는다. 돌려주는 것: 조각, 윗옷과 이은 겉면"""
    import apron as A;T,TB=A.cover('잠옷');T,TB=exact(T),exact(TB);q=J['n2']['pants']['jogger|sl'];p=U(q['p'],'<i2').reshape(-1,3)/65536.;n=U(q['n'],'i1').reshape(-1,3)/127.;I=U(q['i'],'<u2').reshape(-1,3).astype(int);o=len(p)
    L=Tee(dict(p=np.vstack([p,p*[-1,1,1]]).ravel(),n=np.vstack([n,n*[-1,1,1]]).ravel(),i=np.vstack([I,I[:,::-1]+o]).ravel(),j=np.zeros((2*o,4),int).ravel(),w=np.tile([1.,0,0,0],(2*o,1)).ravel()));L.g=np.zeros(2*o);L=full(L);pw=pantw();m=128;th=np.arange(m)/m*2*np.pi;D_=np.stack([np.sin(th),0*th,np.cos(th)],1)
    def ring(S_,y):
        g=fillring(cast(S_,np.tile([0,y,ZC],(m,1)),D_));return np.hypot(g[:,0],g[:,2]-ZC)
    ys=np.r_[Y0,Y0+.0035,Y0+.0080,np.linspace(Y0+.0150,Y1-.0150,24),Y1-.0080,Y1-.0035,Y1];R=[]
    for y in ys:
        rp=ring(L,min(y,.330));rt=ring(TB,max(y,.372));k=sm(.318,.386,y);R.append(rp*(1-k)+rt*k)
    R=np.array(R)
    for _ in range(6):R[1:-1]=(R[:-2]+2*R[1:-1]+R[2:])/4;R=(np.roll(R,1,1)+2*R+np.roll(R,-1,1))/4
    for i,y in enumerate(ys):   # 바지와 윗옷 겉면보다 늘 밖으로
        if y<.345:R[i]=np.maximum(R[i],ring(L,min(y,.345))+.0026*sm(Y0+.006,Y0+.040,y))
        if y>.398:R[i]=np.maximum(R[i],ring(TB,y)+.0008)
    for _ in range(3):R=(np.roll(R,1,1)+2*R+np.roll(R,-1,1))/4
    for i,y in enumerate(ys):   # 아래 4cm는 바지 겉면에 그대로 붙어 내려간다(단이 지면 팬티 선처럼 보인다)
        k=sm(Y0+.045,Y0+.012,y)
        if k>0:R[i]=R[i]*(1-k)+(ring(L,y)+.0026*sm(Y0+.006,Y0+.040,y)+.0003)*k
    R+=(-.0016*sm(Y0+.0070,Y0,ys)-.0022*sm(Y1-.0120,Y1,ys))[:,None]
    G=np.stack([np.sin(th)*R,np.repeat(ys[:,None],m,1),ZC+np.cos(th)*R],-1);du=np.roll(G,-1,1)-np.roll(G,1,1);dv=np.gradient(G,axis=0);N=un(np.cross(du,dv));N*=np.sign((N*(G-[0,0,ZC])*[1,0,1]).sum(-1,keepdims=True))
    wt=lambda x:(lambda s:TB.wt(x)*s+pw(x)*(1-s))(sm(.335,.402,x[1]));W=np.array([wt(x) for x in G.reshape(-1,3)])
    Q=[[a*m+i,(a+1)*m+i,(a+1)*m+(i+1)%m,a*m+(i+1)%m] for a in range(len(ys)-1) for i in range(m)];P=G.reshape(-1,3);f=Q[m//2];nn=np.cross(P[f[2]]-P[f[0]],P[f[3]]-P[f[1]])
    if nn@N.reshape(-1,3)[f[0]]<0:Q=[q_[::-1] for q_ in Q]
    def nrm(x,n):   # 위아래 끝의 면 방향은 바로 밑 천과 같게
        a,b=sm(Y0+.045,Y0+.008,x[1]),sm(Y1-.030,Y1-.006,x[1])
        if a>0:n=n*(1-a)+L.near(x)[1]*a
        if b>0:n=n*(1-b)+TB.near(x)[1]*b
        return un(n)
    N=np.array([nrm(x,n) for x,n in zip(G.reshape(-1,3),N.reshape(-1,3))]).reshape(N.shape);piece=(P,Q,list(W),[1.]*len(P),N.reshape(-1,3))
    # 윗옷(.405 위)과 이은 겉면
    c=TB.P[TB.I][:,:,1].min(1)>.405;u,v=np.unique(TB.I[c],return_inverse=True);jj=np.argsort(-W,1)[:,:4];ti=np.array(Q)[:,[0,1,2,0,2,3]].reshape(-1,3);S_=Tee(dict(p=np.vstack([TB.P[u],P]).ravel(),n=np.vstack([TB.N[u],N.reshape(-1,3)]).ravel(),i=np.vstack([v.reshape(-1,3),ti+len(u)]).ravel(),j=np.vstack([TB.J[u],jj]).ravel(),w=np.vstack([TB.W[u],np.take_along_axis(W,jj,1)]).ravel()));S_.g=np.r_[TB.g[u],np.zeros(len(P))];return piece,exact(full(S_))
_W=None
def body_():
    o=out(join([_W[0][:4]]),_W[1]);p=U(o['p'],'<i2').reshape(-1,3)/16384.;o['n']=b64(np.round(_W[0][4][cKDTree(_W[0][0]).query(p)[1]]*127).ravel(),'i1');return o
def base():
    global _W
    if _W is None:_W=whole()
    T=exact(mk('오버긴'));TA=armsplit(T)[1];return T,TA,_W[1],{'몸':body_(),'후드':hood(T),'소매단':out(S['cuffs'](T,dict(nt=44,w=.0150,out=.0042,tube=(.1690,.0412,.0420))),T)}
def tube_(X,r,ky=1.):a=np.arange(20)/20*2*np.pi;return [x+np.outer(np.cos(a),[1,0,0])*q+np.outer(np.sin(a),un(np.cross(t,[1,0,0])))*q*ky for x,q,t in zip(X,r,np.gradient(X,axis=0))]
def dino():
    T,TA,B,O=base();O['배']=out(join([belly(B,.2900,.5660,.1900,.46,.44)]),B);O['단추']=out(knobs(B,(.5200,.4560,.3920)),B);L=[]
    for y,s in((.5480,.0380),(.4900,.0480),(.4260,.0520),(.3600,.0480)):q,n=back(B,y);L.append(fin(B,q,n,np.array([0,-1.,0]),s*1.15,s*.84,.0160))
    z0=back(B,.3300)[0][2];X,r=tail(B,[(0,.3080,z0+.036),(0,.2880,z0-.020),(0,.2460,z0-.0800),(0,.2080,z0-.1400),(0,.2080,z0-.1950)],[.0700,.0640,.0450,.0250,.0070]);Rr=tube_(X,r,.92);O['꼬리']=out(join([solid(B,Rr,[1]*len(Rr),HIP)]),B);G=un(np.gradient(X,axis=0))
    for i,s in((3,.0420),(7,.0340),(10,.0250)):n=un(np.cross([1.,0,0],G[i]));n=n if n[1]>0 or n[2]<0 else -n;L.append(fin(B,X[i]+n*r[i]*.90,n,G[i],s*1.15,s*.85,.0140,w=HIP))
    O['등뿔']=out(join(L),B);return O
def bee():
    T,TA,B,O=base();L=[belt(B,y,y+.0260,.0030,side=.0006) for y in(.3920,.3380,.2840)];O['줄']=out(join(L),B);O['소매줄']=out(join(sleeve(TA,.1180,.1380,.0016)),T);O['단추']=out(knobs(B,(.5400,.5000)),B)
    W_=[];q0,n0=back(B,.4960);w=B.wt(q0)
    for s in(1,-1):
        for a,len_,wd,dz in((.55,.1750,.0800,0.),(-.30,.1250,.0620,.004)):   # 물방울꼴 날개: 위아래 두 쌍, 등에서 뒤로 비스듬히 벌어진다
            d=un(np.array([s*np.cos(a),np.sin(a),-.62]));e=un(np.cross(d,[0,0,1.])*s);nn=un(np.cross(d,e));R=[]
            for u in np.linspace(0,1,17):
                c=q0+np.array([s*.006,(.012 if a>0 else -.016),-.004-dz])+d*len_*u;h=wd*.5*np.sin(np.pi*min(1,max(0,u))**.62)**.9*(1 if 0<u<1 else .02)+.0035*(1-u);t_=.0060*(1-.5*u);b=np.arange(18)/18*2*np.pi;R.append(c+np.outer(np.cos(b)*h,e)+np.outer(np.sin(b)*t_*min(1,h/.004),nn))
            W_.append(solid(B,R,[1]*len(R),w))
    O['날개']=out(join(W_),B);z0=back(B,.3300)[0][2];X,r=tail(B,[(0,.3250,z0+.012),(0,.3150,z0-.0180),(0,.3020,z0-.0480),(0,.2950,z0-.0680)],[.0300,.0270,.0160,.0030]);Rr=tube_(X,r);O['침']=out(join([solid(B,Rr,[1]*len(Rr),HIP)]),B);return O
def penguin():
    T,TA,B,O=base();O['배']=out(join([belly(B,.2820,.5860,.2120,.48,.40)]),B);O['단추']=out(knobs(B,(.5260,.4620,.3980)),B)
    z0=back(B,.3300)[0][2];X,r=tail(B,[(0,.3200,z0+.022),(0,.3000,z0-.0180),(0,.2760,z0-.0560),(0,.2660,z0-.0760)],[.0580,.0500,.0280,.0060]);Rr=tube_(X,r,.55);O['꼬리']=out(join([solid(B,Rr,[1]*len(Rr),HIP)]),B);return O
def pajama():
    """파자마: 벌어진 둥근 노치 깃, 깃·앞단·주머니·소매의 배색 바이핑, 단추 셋"""
    T=exact(mk('오버긴'));TB,TA=armsplit(T);O={};VB=.5250;V=lambda y:max(.0008,.0330*max(0,(y-VB)/(.598-VB))**.90);G=[];N=[]
    for y in np.linspace(.6100,VB-.002,14):r=[T.at(x*(V(y)+.0060+.0100*sm(.580,.600,y)),y) for x in np.linspace(-1,1,11)];G.append([q for q,_ in r]);N.append([n for _,n in r])
    G,N=np.array(G),np.array(N);O['속']=out(join([sheet(G,N,[T.wt(x) for x in G.reshape(-1,3)],.0010)]),T);O['목깃']=out(S['collar'](T,dict(S['col'],**{})),T)
    yo,xo=[VB-.002,.5330,.5420,.5500,.5560,.5620,.5700,.5840,.5990],[.0040,.0270,.0460,.0590,.0640,.0610,.0570,.0560,.0530];L=[];E=[]
    for s,of in((-1,.0004),(1,.0014)):
        G=[];N=[];ed=[]
        for y in np.r_[np.linspace(.5990,.5700,8),.5660,.5620,.5590,.5560,.5530,.5500,.5460,.5420,np.linspace(.5380,VB-.002,8)]:
            a,b=V(y),max(V(y)+.0030,np.interp(y,yo,xo));r=[TB.at(s*(a+(b-a)*k),y) for k in(0,.04,.2,.4,.6,.8,.96,1)];G.append([q for q,_ in r]);N.append([n for _,n in r]);ed.append(len(G)-1)
        G,N=np.array(G),np.array(N)
        for _ in range(3):N[1:-1]=(N[:-2]+2*N[1:-1]+N[2:])/4
        N=un(N);of=of-.0050*sm(.580,.592,G[...,1:2]);L.append(sheet(G+N*of,N,[TB.wt(x) for x in G.reshape(-1,3)],.0048))
        X=(G+N*(of+.0042))[:,6];k=X[:,1]<.5860;X=X[k];n_=N[:,6][k];l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];v=np.linspace(0,l[-1],46);Y=np.stack([np.interp(v,l,X[:,c]) for c in range(3)],1)
        for _ in range(3):Y[1:-1]=(Y[:-2]+2*Y[1:-1]+Y[2:])/4
        R=ends(pipe(Y,.0024,8),Y,.0024);P,Q,_,K=solid(TB,R,[1]*len(R));E.append((P,Q,[TB.wt(x) for x in P],K))
    O['깃']=out(join(L),T)
    ys=np.linspace(VB-.001,.3160,40);E.append(ribbon(TB,[TB.at(.0150*sm(VB,VB-.016,y)+.0006,y)[0] for y in ys],.0018,.0006,.0022))
    O['주머니']=out(join([patch(TB,.0690,.4690,.0460,.0480,rd=.24,th=.0034)]),T);E.append(ribbon(TB,[TB.at(x,.4860)[0]+TB.at(x,.4860)[1]*.0030 for x in np.linspace(.0475,.0905,14)],.0018,.0034,.0020))
    E+=sleeve(TA,.1600,.1632,.0034);O['줄']=out(join(E),T);O['단추']=out(join(studs(TB,[(0.,y) for y in(.4980,.4400,.3820)],r=.0078,of=.0030)),T);return O
if __name__=='__main__':
    R={'공룡잠옷':dino,'꿀벌잠옷':bee,'펭귄잠옷':penguin,'파자마':pajama};N_=os.environ.get('ONLY','').split(',') if os.environ.get('ONLY') else list(R);W={k:R[k]() for k in N_}
    J=json.load(open(GJ));J['one'].update(W);RF.clear();RF['오버긴']=[(k,n) for k in W for n in('소매단','소매줄') if n in W[k]];refit(J);json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print({k:{a:len(U(b['i'],'<u2'))//6 for a,b in v.items()} for k,v in W.items()})
