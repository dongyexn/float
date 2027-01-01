"""연미복(2027-01-01 사용자: 턱시도는 뒤가 갈라지는 것으로). 블레이저 몸판을 허리까지 줄여(밑단 접음은 그대로) 앞은 짧게, 뒤는 두 갈래 자락을 따로 달고 흰 조끼를 받친다.
   결과: n1game.json outer['연미복'], one['연미복']. 실행: python3 tailcoat.py (jacket.py 블레이저 뒤)"""
import sys;sys.argv=sys.argv[:1]
import cape as CP
from onep import *
from cape import star
from scipy.ndimage import gaussian_filter as GF,gaussian_filter1d as G1
from beads import cov,outer
ARM=CP.ARM;J=json.load(open(GJ));PT=lambda s,t='<i2':U(s,t)
HEM=lambda a:np.interp(np.abs(a),[0,.25,.55,1.0,1.6,np.pi],[.3700,.3725,.3740,.3660,.3620,.3620])   # 방향(앞 0)마다 밑단 높이: 앞 끝이 살짝 뾰족하게 내려온다
def body():
    q=json.loads(json.dumps(J['outer']['블레이저']));P=PT(q['p']).reshape(-1,3)/16384.;I=PT(q['i'],'<u2').reshape(-1,3);W=PT(q['w'],'<u2').reshape(-1,4)/65535.;Jn=PT(q['j'],'u1').reshape(-1,4);aw=(W*np.isin(Jn,ARM)).sum(1)
    arm=(aw>.40)&(np.abs(P[:,0])>.10);a=np.arctan2(P[:,0],P[:,2]-ZC);r=np.hypot(P[:,0],P[:,2]-ZC);tb=~arm&(P[:,1]<.47)
    # 겉면 반지름표: 방향 × 높이
    ab=np.linspace(-np.pi,np.pi,73);yb=np.linspace(.30,.48,37);ja=PT(q['ja']).reshape(-1,4)/16384.;jb=PT(q['jb']).reshape(-1,4)/16384.;ou=~arm&(jb[:,3]<.5);tr=cKDTree(np.c_[a[ou]*.10,P[ou,1]]);R=np.zeros((73,37))
    for i,x in enumerate(ab):
        for k,y in enumerate(yb):d,j=tr.query([x*.10,y],6);w=1/(d+.003)**2;R[i,k]=(r[ou][j]*w).sum()/w.sum()
    R=GF(R,(1.2,1.5),mode=('wrap','nearest'));from scipy.interpolate import RegularGridInterpolator as RG;f=RG((ab,yb),R,bounds_error=False,fill_value=None)
    Y0,y0=.455,.302;h=HEM(a);y=P[:,1];k=np.clip((Y0-y)/(Y0-y0),0,1);yn=np.where(tb&(y<Y0),Y0-(Y0-h)*k,y);m=tb&(y<Y0);P2=P.copy();P2[m,1]=yn[m];dr=f(np.c_[a[m],yn[m]])-f(np.c_[a[m],np.clip(y[m],.30,.48)]);s=(r[m]+dr)/r[m];P2[m,0]*=s;P2[m,2]=ZC+(P2[m,2]-ZC)*s
    # 무게: 새 높이의 블레이저 무게를 물려받는다
    t=cKDTree(P[ou]);D=np.zeros((len(P),27));np.add.at(D,(np.arange(len(P))[:,None],Jn),W);ix=np.nonzero(m)[0];d,j=t.query(P2[ix],6);w=1/(d+.004)**2;w/=w.sum(1)[:,None];D[ix]=(D[ou][j]*w[...,None]).sum(1);o=np.argsort(-D,1)[:,:4];V=np.take_along_axis(D,o,1);V/=V.sum(1)[:,None]
    # 덮개 주머니는 뺀다
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc
    n=len(P);e=np.vstack([I[:,[0,1]],I[:,[1,2]]]);_,l=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False);cnt=np.bincount(l);fl=(cnt[l]>20)&(np.abs(ja[:,1]*10-2)<.2);print('주머니',fl.sum());I=I[~fl[I].any(1)]
    N=PT(q['n'],'i1').reshape(-1,3)/127.
    q.update(p=b64(np.round(P2.ravel()*16384),'<i2'),i=b64(I.ravel(),'<u2'),j=b64(o.ravel(),'u1'),w=b64(np.round(V.ravel()*65535),'<u2'))
    # 단추: 소매 단추 넷은 그대로, 앞 단추는 여섯 알로
    s=q['snap'];K={k:PT(s[k],t).reshape(-1,c) for k,t,c in(('p','<i2',3),('n','i1',3),('j','u1',4),('w','u1',4),('g','u1',1),('k','u1',1))};si=PT(s['i'],'<u2').reshape(-1,3);b0=si[(si<70).all(1)];cf=si[(si>=140).all(1)]-140;O={k:[v[140:420]] for k,v in K.items()};F=[cf];c0=K['p'][:70].mean(0)/16384.;ot=cKDTree(P2[ou][:,:2]);Pu=P2[ou];fr=Pu[:,2]>ZC+.02;ot=cKDTree(Pu[fr][:,:2]);Df=D[ou][fr]
    for sx in(1,-1):
        for x,y in((.0700,.4560),(.0640,.4280),(.0580,.4000)):
            d,j=ot.query([sx*x,y],10);z=np.sort(Pu[fr][j][:,2])[-5:].mean();p=K['p'][:70]/16384.-c0;p[:,0]*=1;p=p*[1,1,1]+[sx*x,y,z+.0010];wv=Df[j].mean(0);oj=np.argsort(-wv)[:4];wv=wv[oj]/wv[oj].sum();F.append(b0+sum(len(v) for v in O['p']))
            O['p'].append(np.round(p*16384));O['n'].append(K['n'][:70]);O['j'].append(np.tile(oj,(70,1)));O['w'].append(np.tile(np.round(wv*255),(70,1)));O['g'].append(K['g'][:70]);O['k'].append(K['k'][:70])
    q['snap']={**{k:b64(np.vstack(O[k]).ravel(),t) for k,t in(('p','<i2'),('n','i1'),('j','u1'),('w','u1'),('g','u1'),('k','u1'))},'i':b64(np.vstack(F).ravel(),'<u2')}
    # 가리는 자리: 새 밑단보다 위만
    PS={'body':J['n2']['body'],**{k:J['n2']['tops'][k] for k in J['n2']['tops']},**{'니트_'+k:v for k,v in J['n2'].get('knit',{}).items()},**{k+'/'+a_:v for k,qq in J['shirt2'].items() for a_,v in qq.items()}}
    for k,v in list(q['hide'].items()):
        if k not in PS:print('없음',k);continue
        pp=PT(PS[k]['p']).reshape(-1,3)/16384.;h_=np.unpackbits(np.frombuffer(base64.b64decode(v),np.uint8),bitorder='little')[:len(pp)].astype(bool);aa=np.arctan2(pp[:,0],pp[:,2]-ZC);isarm=np.abs(pp[:,0])>.135;h_&=isarm|(pp[:,1]>HEM(aa)+.026);q['hide'][k]=base64.b64encode(np.packbits(h_.astype('u1'),bitorder='little').tobytes()).decode()
    return q,P2[ou],D[ou],P2[~arm]
def tails(Pj,Dj):
    """두 갈래 뒷자락: 허리 밑단 속에서 나와 엉덩이를 스치지 않고 곧게 떨어진다. 바깥 선은 옆구리에서 뒤로 둥글게 깎여 내려가고 끝은 둥근 네모"""
    S=np.vstack([PT(J['n2']['pants']['slacks']['p']).reshape(-1,3)/16384.,Pj]);S=S[np.abs(S[:,0])<.16];a=np.arctan2(S[:,0],-(S[:,2]-ZC));r=np.hypot(S[:,0],S[:,2]-ZC)
    PJ,NJ,WJ=outer('장삼');b=(WJ[:,ARM].sum(1)<.25)&(PJ[:,2]<ZC+.03);PJ,WJ=PJ[b],WJ[b].copy();WJ[:,ARM]=0;WJ/=WJ.sum(1)[:,None];TJ=cKDTree(PJ);hb=Pj[:,1]<.45;Pj,Dj=Pj[hb],Dj[hb];tj=cKDTree(Pj);R=[]
    yT,yB=.4020,.1560;nv,nu=40,25;v=np.linspace(0,1,nv);y=yT+(yB-yT)*v
    def rad(t,yy):
        m=(np.abs(np.arctan2(np.sin(a-t),np.cos(a-t)))<.11)&(np.abs(S[:,1]-yy)<.008);return r[m].max() if m.any() else np.nan
    ts=np.linspace(0,1.75,30);Rm=np.array([[rad(t,yy) for t in ts] for yy in y])
    for k in range(30):g=np.isnan(Rm[:,k]);Rm[g,k]=np.interp(y[g],y[~g],Rm[~g,k])
    jh=Rm[1].copy()                                   # 허리에서 자켓 겉면
    H=np.zeros_like(Rm)
    for k in range(30):                               # 곧은 선: 허리에서 밑단까지 한 기울기
        sl=max([(Rm[i,k]+.0034-jh[k])/(v[i]-v[1]) for i in range(5,nv)]+[.016*max(0,np.cos(ts[k]))**2]);H[:,k]=jh[k]+.0016+np.maximum(v-v[1],0)*sl
        H[:10,k]=np.maximum(H[:10,k],0)*.0+np.maximum(jh[k]+.0016,np.maximum.accumulate(Rm[:10,k])+.0022)*(1-np.linspace(0,1,10)**2)+H[:10,k]*np.linspace(0,1,10)**2
    H=GF(H,(1.3,2),mode='nearest');H[0]-=.0026
    for s in(1,-1):
        t0=.001+.066*v**1.15;t1=np.interp(v,[0,.07,.16,.30,.50,.75,1],[1.30,1.29,1.20,1.00,.84,.70,.60]);t1=G1(t1,1.5,mode='nearest');u=np.linspace(0,1,nu);X=np.zeros((nv,nu,3))
        for i in range(nv):
            t=t0[i]+(t1[i]-t0[i])*u;q=np.interp(t,ts,H[i]);X[i]=np.stack([s*np.sin(t)*q,np.full(nu,y[i]),ZC-np.cos(t)*q],1)
        rd=.030;e=np.minimum(u,1-u)*np.linalg.norm(X[-1,0]-X[-1,-1]);X[...,1]+=np.where(e<rd,(rd-np.sqrt(np.maximum(0,rd**2-(rd-e)**2)))*.55,0)*(v[:,None]**6)   # 끝 모서리 둥글게
        n=un(np.cross(np.gradient(X,axis=1),np.gradient(X,axis=0)));c=X.mean((0,1));n*=np.sign((n*(X-[0,0,ZC])*[1,0,1]).sum(2).mean())
        W=[]
        for i in range(nv):
            for p in X[i]:
                d,j=TJ.query([p[0],max(p[1],.105),p[2]],10);w=1/(d+.01)**2;wa=(WJ[j]*w[:,None]).sum(0)/w.sum();d,j=tj.query(p,8);w=1/(d+.006)**2;wb=(Dj[j]*w[:,None]).sum(0)/w.sum();wb[ARM]=0;wb/=wb.sum();k=float(sm(.16,.62,v[i]));W.append(wa*k+wb*(1-k))
        W=GF(np.array(W).reshape(nv,nu,-1),(2.2,1.6,0),mode='nearest');W/=W.sum(2)[...,None];K=np.ones((nv,nu));K[:,[1,-2]]=.90;K[-2]=.90;K[:,[0,-1]]=.74;K[-1]=.74
        R.append(CP.shell(X+n*.0022,X-n*.0022,W.reshape(nv*nu,-1),K))
    return O_(join(R),S)
class FT:
    def __init__(s,P):s.P=P;s.ga=lambda x:0.
O_=lambda b,P:out(b,FT(P))
def vest(PA):
    """흰 조끼: 깊은 V, 숄 깃, 단추 셋, 앞 끝이 두 갈래로 뾰족하다. 옆은 연미복 속으로 들어간다"""
    T=exact(mk('긴팔티'));R={};of=lambda x,y:.0095-.0050*float(sm(.060,.105,abs(x)))+.0030*float(sm(.400,.372,y));yV=.4700;xi=lambda y:float(np.interp(y,[yV,.49,.53,.580],[0,.0150,.0370,.0590]))
    fr=PA[PA[:,2]>ZC];tf=cKDTree(fr[:,:2])
    def ins(G,N,e=.0052):
        """연미복 앞판에 덮이는 자리는 안감보다 안쪽으로"""
        D=np.zeros(G.shape[:2])
        for i in np.ndindex(D.shape):
            j=tf.query_ball_point(G[i][:2],.0062)
            if len(j)>1:D[i]=max(0,(G[i][2]+e-fr[j,2].min()))
        D=np.maximum(D,GF(D,1.2,mode='nearest'))*sm(.026,.036,np.abs(G[...,0]));return G-N*D[...,None]
    L=[];B=[]
    for s in(-1,1):
        nv,nu=40,17;ys=np.linspace(.5860,0,nv);G=[];N=[]
        for i in range(nv):
            a,b=[],[]
            for k in range(nu):
                u=k/(nu-1);x_=.1180*u;yb=float(np.interp(x_,[0,.0221,.0516,.1180],[.3600,.3480,.3640,.3800]));y=.5860+(yb-.5860)*i/(nv-1);x0=xi(y)-(.0050 if s>0 else .0035)*float(sm(yV+.006,yV-.004,y));x=x0+(.1180-x0)*u;q,m=T.at(s*x,y) if abs(x)>1e-4 else T.at(s*1e-4,y);m=un(m);a.append(q+m*of(x,y));b.append(m)
            G.append(a);N.append(b)
        G,N=np.array(G),np.array(N)
        for _ in range(3):G[1:-1]=(G[:-2]+2*G[1:-1]+G[2:])/4;N[1:-1]=(N[:-2]+2*N[1:-1]+N[2:])/4
        N=un(N);G=G+N*(.0012 if s>0 else 0);G=ins(G,N);L.append(sheet(G,N,[T.wt(x) for x in G.reshape(-1,3)],.0034))
        e=G[:int(nv*.60),0]+N[:int(nv*.60),0]*0;j=e[:,1]>yV-.012;X=e[j]+np.array([s*.0085,0,0]);Tg=cKDTree(G.reshape(-1,3));Gf,Nf=G.reshape(-1,3),N.reshape(-1,3);B.append(ribbon(T,X,.0080,lambda q:max(.0010,float(((Gf[Tg.query(q+np.array([0,0,.006]))[1]]-q)*Nf[Tg.query(q+np.array([0,0,.006]))[1]]).sum()))+.0026,.0030))
    R['조끼']=O_(join(L),T.P);R['조끼깃']=O_(join(B),T.P);S_=[]
    for y in(.4480,.4200,.3920):
        q,n=T.at(.0008,y);n=un(n*[0,1,1]);S_.append(solid(T,disc(q*[0,1,1]+n*(of(0,y)+.0040),n,[(.0060,-.0030),(.0064,.0006),(.0054,.0024),(.0026,.0030)],16),[.7,1,1,1],T.wt(q)))
    R['조끼단추']=O_(join(S_),T.P);return R
def backbuttons(Pj,Dj):
    L=[];bk=Pj[:,2]<ZC;t=cKDTree(Pj[bk][:,:2])
    for s in(1,-1):
        d,j=t.query([s*.0330,.3900],10);z=np.sort(Pj[bk][j][:,2])[:5].mean();n=un(np.array([s*.15,0,-1.]));w=Dj[bk][j].mean(0);L.append(solid(None,disc(np.array([s*.0330,.3900,z])+n*.0052,n,[(.0070,-.0030),(.0076,.0006),(.0064,.0026),(.0030,.0034)],16),[.7,1,1,1],w))
    return O_(join(L),Pj)
if __name__=='__main__':
    q,Pj,Dj,PA=body();O=dict(뒷자락=tails(Pj,Dj),뒷단추=backbuttons(Pj,Dj),**vest(PA));J=json.load(open(GJ));J['outer']['연미복']=q;J['one']['연미복']=O;json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print({k:len(U(b['p'],'<i2'))//3 for k,b in O.items()})
