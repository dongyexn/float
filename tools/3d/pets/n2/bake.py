"""강아지·고양이 새 모델 굽기: 부피 식(SDF) → 사각형 메시(표면 그물) → 뼈 가중치 + 무늬 값.
   python3 bake.py [품종 …]  → pets2.json (좌표·법선·가중치·무늬 값, base64)
   · 단위: 옛 모델과 같게 키 ≈ 1, y 위, z 앞. 쉬는 자세의 다리는 곧게 선다(걷기는 petkit.js가 발부터 맞춘다)
   · 털색은 여기서 칠하지 않는다. 점마다 '흰 자리·짙은 자리·얼룩까지의 거리'만 적고 색은 셰이더가 고른다 → 어떤 색이든 경계가 깨끗하다"""
import numpy as np,json,base64,sys,os
D=os.path.dirname(os.path.abspath(__file__))
A=np.array
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def smin(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def rot(rx=0,ry=0,rz=0):
    rx,ry,rz=np.radians([rx,ry,rz]);c,s=np.cos,np.sin
    X=A([[1,0,0],[0,c(rx),-s(rx)],[0,s(rx),c(rx)]]);Y=A([[c(ry),0,s(ry)],[0,1,0],[-s(ry),0,c(ry)]]);Z=A([[c(rz),-s(rz),0],[s(rz),c(rz),0],[0,0,1]])
    return Y@X@Z
def ell(P,c,r,R=None):
    q=P-A(c)
    if R is not None:q=q@R
    r=A(r,float);k0=np.linalg.norm(q/r,axis=1);k1=np.linalg.norm(q/(r*r),axis=1)
    return np.where(k1>1e-9,k0*(k0-1)/np.maximum(k1,1e-9),-r.min())
def cone(P,a,b,r1,r2):
    a,b=A(a,float),A(b,float);ba=b-a;t=np.clip(((P-a)@ba)/max(ba@ba,1e-9),0,1)
    return np.linalg.norm(P-a-t[:,None]*ba,axis=1)-(r1+(r2-r1)*t)
def flat(P,c,R,ln,r1,r2,th,bend=0,tip=False):
    """납작한 귀: 제 좌표에서 y로 ln만큼 뻗고, 앞뒤(z)는 th배로 얇다"""
    q=(P-A(c))@R;q=q.copy();q[:,2]+=bend*np.clip(q[:,1]/ln,0,1.3)**2*ln
    u=np.clip(q[:,1]/ln,0,1);tq=th+(.86-th)*u**3 if tip else th;q[:,2]/=tq;return cone(q,(0,0,0),(0,ln,0),r1,r2)*(.55+.45*tq),(P-A(c))@R
BN=['pel','che','head','earL','earR','t1','t2','t3']+[a+b for a in('FL','FR','HL','HR') for b in('u','l','p')];BI={n:i for i,n in enumerate(BN)}

# ---------------- 품종 ----------------
BASE=dict(leg=.27,lr=.074,paw=.088,lx=.115,fz=.15,hz=-.235,br=(.155,.150),chest=1.06,belly=1.0,head=(.300,.272,.268),hc=(0,.150,.115),
  cheek=.0,muz=None,ear='drop',tail='up',fluff=None,nose=(.040,.028,.026),eye=dict(x=28,y=-4,w=.044,h=.057),scale=.186)
def B(**k):
    b={**BASE,**k};b['eye']={**BASE['eye'],**k.get('eye',{})};return b
BREED={
 'mix':  B(kind='dog',ear='drop',tail='mid',muz=(.128,.092,.105,-.095,.196)),
 'shiba':B(kind='dog',ear='tri',tail='curl',muz=(.112,.082,.115,-.092,.200),cheek=.075,head=(.292,.262,.258),eye=dict(x=27.5,w=.042,h=.053)),
 'corgi':B(kind='dog',ear='big',tail='stub',leg=.165,lr=.078,paw=.090,fz=.19,hz=-.285,br=(.170,.160),muz=(.112,.082,.128,-.090,.200),cheek=.05,head=(.290,.258,.258),scale=.186),
 'poodle':B(kind='dog',ear='puff',tail='pom',leg=.285,lr=.064,paw=.070,br=(.140,.135),fluff='poodle',head=(.262,.236,.236),muz=(.098,.080,.128,-.080,.180),eye=dict(x=29,w=.042,h=.053)),
 'bichon':B(kind='dog',ear='none',tail='pom',leg=.200,lr=.082,paw=.086,br=(.165,.158),fluff='bichon',head=(.262,.240,.240),muz=(.104,.080,.095,-.075,.180),eye=dict(x=28,w=.044,h=.053,y=-2)),
 'dachs':B(kind='dog',ear='long',tail='thin',leg=.140,lr=.070,paw=.084,fz=.26,hz=-.36,br=(.142,.136),head=(.258,.236,.244),hc=(0,.165,.120),muz=(.098,.076,.158,-.075,.180),eye=dict(x=29,w=.041,h=.052)),
 'kshort':B(kind='cat',ear='cat',tail='cat',lr=.066,paw=.078,lx=.105,br=(.140,.140),head=(.300,.255,.255),muz=(.094,.060,.050,-.098,.222),nose=(.024,.017,.016),eye=dict(x=28.5,y=-4,w=.052,h=.059)),
 'siam': B(kind='cat',ear='catbig',tail='catlong',leg=.295,lr=.057,paw=.069,lx=.095,br=(.122,.124),head=(.268,.232,.238),muz=(.088,.058,.062,-.088,.208),nose=(.023,.016,.016),eye=dict(x=29,y=-3,w=.051,h=.054)),
 'persian':B(kind='cat',ear='catsmall',tail='plume',leg=.195,lr=.080,paw=.088,br=(.170,.162),fluff='long',head=(.310,.256,.250),muz=(.104,.058,.038,-.100,.222),nose=(.024,.016,.014),eye=dict(x=29,y=-4,w=.056,h=.062)),
 'munch':B(kind='cat',ear='cat',tail='catlong',leg=.140,lr=.068,paw=.082,lx=.108,fz=.17,hz=-.27,br=(.144,.142),head=(.300,.255,.255),muz=(.094,.060,.050,-.098,.222),nose=(.024,.017,.016),eye=dict(x=28.5,y=-4,w=.054,h=.062)),
 'fold': B(kind='cat',ear='fold',tail='catfat',leg=.215,lr=.074,paw=.086,br=(.160,.155),head=(.312,.272,.264),muz=(.098,.062,.046,-.102,.230),nose=(.024,.017,.016),eye=dict(x=28,y=-5,w=.058,h=.064)),
}

def model(b):
    """뼈 자리와 덩어리 목록. 덩어리 = (이름, 거리 함수, 가중치 함수, 붙는 너비)"""
    L=b['leg'];rx,ry=b['br'];by=L+ry*.72;fz,hz,lx=b['fz'],b['hz'],b['lx'];pw=b['paw'];ay=pw*.55
    J={'pel':(0,by,hz+.03),'che':(0,by,fz*.35),}
    hc=A([0,by+b['hc'][1]+b['head'][1]*.55,fz+b['hc'][2]]);J['head']=(0,by+.075,fz+.035);J['_hc']=tuple(hc)
    for s,x in(('L',1),('R',-1)):
        for f,z in(('F',fz),('H',hz)):
            top=L+.035
            J[f+s+'u']=(x*lx,top,z);J[f+s+'p']=(x*lx,ay,z);J[f+s+'l']=(x*lx,(top+ay)/2,z)
    PR=[]
    def one(n):
        i=BI[n];return lambda P:{i:np.ones(len(P))}
    def tor(P):
        t=ss(hz*.75,fz*.75,P[:,2]);return {0:1-t,1:t}
    rc=ry*b['chest'];zb=hz-.005;zf=fz+.0
    PR.append(('body',lambda P:smin(smin(ell(P,(0,by-.004,zb+.02),(rx*1.0,ry*1.02,rx*1.06)),ell(P,(0,by+.012,zf-.01),(rx*b['chest'],rc*1.04,rx*1.08)),.06),
        cone(P*A([ry/rx,1,1]),(0,by,zb+.02),(0,by+.008,zf),ry*.93*b['belly'],ry*.95),.05),tor,.05))
    PR.append(('neck',lambda P:cone(P,(0,by+.02,fz-.01),(0,hc[1]-.10,hc[2]-.07),rx*.86,.150),lambda P:(lambda t:{1:1-t,2:t})(ss(by+.05,by+.15,P[:,1]+(P[:,2]-fz)*.5)),.06))
    for f in('F','H'):
        for s,x in(('L',1),('R',-1)):
            u,l,p=J[f+s+'u'],J[f+s+'l'],J[f+s+'p'];iu,il,ip=BI[f+s+'u'],BI[f+s+'l'],BI[f+s+'p'];lr=b['lr'];tk=1.0
            def wl(P,u=u,l=l,p=p,iu=iu,il=il,ip=ip,f=f):
                y=P[:,1];h=(u[1]-p[1])/2;a=ss(l[1]+h*.42,l[1]-h*.42,y);c=ss(p[1]+h*.50,p[1]-h*.15,y);r=ss(u[1]+.055,u[1]-.035,y);bd=0 if f=='H' else 1
                return {bd:1-r,iu:r*(1-a),il:r*a*(1-c),ip:r*a*c}
            def dl(P,u=u,p=p,f=f,x=x):
                d=cone(P,(u[0]*.94,u[1]+.02,u[2]),(p[0],p[1]+.005,p[2]),lr*(1.22 if f=='H' else 1.12),lr*.96)
                pa=ell(P,(p[0],pw*.50,p[2]+pw*.26),(pw*.98,pw*.66,pw*1.22));pa=np.maximum(pa,-(P[:,1]-.0))  # 발바닥은 평평하게
                return smin(np.maximum(d,-P[:,1]+.0),pa,.030)
            PR.append(('leg'+f+s,dl,wl,.045))
    # 머리: 둥근 공 + 볼 + 주둥이
    hr=b['head'];ck=b['cheek'];mz=b['muz'];oh=one('head')
    def dh(P):
        d=ell(P,hc,hr);q=P-hc
        d=smin(d,ell(P,hc+A([0,-hr[1]*.30,hr[2]*.06]),(hr[0]*(.985+ck*.7),hr[1]*.70,hr[2]*.94)),.07)
        if ck:
            for x in(1,-1):d=smin(d,ell(P,hc+A([x*hr[0]*.70,-hr[1]*.34,hr[2]*.20]),(.115+ck*.3,.105,.12)),.06)
        w,h,l,my,mz_=mz;d=smin(d,ell(P,hc+A([0,my,mz_]),(w,h,l)),.055 if b['kind']=='dog' else .035)
        return d
    PR.append(('head',dh,oh,.045))
    # 귀
    E=b['ear'];ears=[]
    for s,x in(('L',1),('R',-1)):
        n='ear'+s
        def add(c,R,ln,r1,r2,th,bend=0,k=.022,inner=None,top=.55):
            c=hc+A(c)*A([x,1,1]);J[n]=tuple(c)
            def f(P,c=c,R=R):return flat(P,c,R,ln,r1,r2,th,bend,bool(inner))[0]
            def w(P,c=c,R=R,i=BI[n]):
                t=ss(-.01,ln*top*.6,((P-c)@R)[:,1]);return {2:1-t,i:t}
            PR.append((n,f,w,k));ears.append((n,c,R,ln,r1,r2,th,inner))
        hx,hy,hz_=hr
        if E=='drop':add((hx*.70,hy*.62,-.015),rot(6,x*10,-x*150),.260,.066,.094,.50,k=.040)
        elif E=='long':add((hx*.76,hy*.48,-.015),rot(6,x*8,-x*158),.300,.060,.104,.46,k=.036)
        elif E=='tri':add((hx*.58,hy*.70,-.02),rot(2,x*18,-x*17),.150,.122,.030,.46,inner=.62,k=.03)
        elif E=='big':add((hx*.58,hy*.66,-.02),rot(2,x*16,-x*20),.205,.126,.046,.42,inner=.64,k=.03)
        elif E=='cat':add((hx*.60,hy*.66,-.02),rot(2,x*18,-x*19),.160,.130,.027,.42,inner=.64,k=.03)
        elif E=='catbig':add((hx*.62,hy*.60,-.02),rot(2,x*18,-x*27),.205,.136,.027,.38,inner=.66,k=.03)
        elif E=='catsmall':add((hx*.62,hy*.72,-.02),rot(2,x*18,-x*26),.108,.108,.032,.46,inner=.60,k=.03)
        elif E=='fold':add((hx*.55,hy*.80,-.005),rot(112,x*26,0)@rot(0,0,-x*8),.105,.076,.050,.52,k=.020,top=1.2)
        elif E=='puff':
            c=hc+A([x*hx*.92,hy*.30,-.02]);J[n]=tuple(c)
            for (dx,dy,dz,r) in((.02,.02,0,.070),(.055,-.05,.015,.080),(.045,-.12,-.015,.086),(.075,-.16,.03,.070),(.02,-.18,.02,.070),(.085,-.10,-.035,.066)):
                PR.append((n,lambda P,q=c+A([x*dx,dy,dz]),r=r:np.linalg.norm(P-q,axis=1)-r,lambda P,c=c,i_=BI[n]:(lambda t:{2:1-t,i_:t})(ss(.02,-.06,P[:,1]-c[1])),.022))
        else:J[n]=tuple(hc+A([x*hx*.9,hy*.2,0]))
    # 꼬리: 세 마디
    T=b['tail'];z0=hz-rx*.80;y0=by+ry*.50
    pt={'mid':[(0,0,0),(0,.075,-.065),(0,.155,-.105),(0,.235,-.115)],'up':[(0,0,0),(0,.08,-.05),(0,.16,-.08),(0,.24,-.08)],
        'curl':[(0,0,0),(0,.105,-.055),(0,.185,.010),(0,.150,.085)],'stub':[(0,0,0),(0,.030,-.030),(0,.052,-.046),(0,.066,-.054)],
        'thin':[(0,0,0),(0,.045,-.085),(0,.105,-.160),(0,.185,-.215)],'pom':[(0,0,0),(0,.075,-.040),(0,.145,-.060),(0,.200,-.060)],
        'cat':[(0,0,0),(0,.075,-.100),(0,.175,-.150),(0,.285,-.140)],'catlong':[(0,0,0),(0,.085,-.115),(0,.205,-.165),(0,.340,-.140)],
        'catfat':[(0,0,0),(0,.065,-.095),(0,.155,-.150),(0,.255,-.155)],'plume':[(0,0,0),(0,.075,-.100),(0,.180,-.150),(0,.295,-.145)]}[T]
    tr={'mid':(.052,.056,.054,.036),'up':(.05,.05,.05,.04),'curl':(.060,.070,.072,.050),'stub':(.052,.050,.046,.040),'thin':(.046,.038,.030,.022),'pom':(.036,.034,.034,.034),
        'cat':(.044,.042,.041,.040),'catlong':(.038,.036,.035,.034),'catfat':(.056,.058,.058,.052),'plume':(.060,.092,.108,.070)}[T]
    pt=[A([0,y0,z0])+A(p) for p in pt];J['t1'],J['t2'],J['t3'],J['_te']=[tuple(p) for p in pt]
    def wt(P):
        d=[]
        acc=0
        best=np.full(len(P),9.);tt=np.zeros(len(P))
        for i in range(3):
            ba=pt[i+1]-pt[i];t=np.clip(((P-pt[i])@ba)/(ba@ba),0,1);e=np.linalg.norm(P-pt[i]-t[:,None]*ba,axis=1);m=e<best;tt=np.where(m,i+t,tt);best=np.minimum(best,e)
        a=ss(.0,.30,tt);c=ss(.8,1.2,tt);e=ss(1.8,2.2,tt);return {0:1-a,5:a*(1-c),6:c*(1-e),7:e},tt
    def dt(P):
        d=np.full(len(P),9.)
        for i in range(3):d=smin(d,cone(P,pt[i],pt[i+1],tr[i],tr[i+1]),.012)
        return d
    PR.append(('tail',dt,lambda P:wt(P)[0],.035))
    if T=='pom':
        q=pt[3]
        for i in range(9):
            a=i*2.399;h=1-2*(i+.5)/9;r=np.sqrt(1-h*h);c=q+.048*A([r*np.cos(a),h,r*np.sin(a)]);PR.append(('tail',lambda P,c=c:np.linalg.norm(P-c,axis=1)-.052,one('t3'),.016))
    b['_wt']=wt;b['_ears']=ears;b['_pt']=pt;b['_by']=by
    return J,PR,hc

def field(P,PR):
    """부드럽게 합친 거리. 다리·꼬리·머리는 몸과, 귀는 머리와"""
    d=None
    for n,f,w,k in PR:
        e=f(P);d=e if d is None else smin(d,e,k)
    return d
def grad(P,PR,e=.004):
    G=np.zeros_like(P)
    for i in range(3):
        o=np.zeros(3);o[i]=e;G[:,i]=field(P+o,PR)-field(P-o,PR)
    return G/np.maximum(np.linalg.norm(G,axis=1,keepdims=True),1e-9)
def nets(PR,lo,hi,h):
    n=np.ceil((hi-lo)/h).astype(int)+1;ax=[lo[i]+h*np.arange(n[i]) for i in range(3)]
    X=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3);F=np.concatenate([field(X[i:i+60000],PR) for i in range(0,len(X),60000)]).reshape(n)
    S=F<0;nc=n-1;acc=np.zeros((*nc,3));cnt=np.zeros(nc)
    I=np.stack(np.meshgrid(*[np.arange(m) for m in nc],indexing='ij'),-1)
    C=[(i,j,k) for i in(0,1) for j in(0,1) for k in(0,1)]
    g=lambda c,Z:Z[c[0]:c[0]+nc[0],c[1]:c[1]+nc[1],c[2]:c[2]+nc[2]]
    for a in C:
        for x in range(3):
            if a[x]:continue
            c=list(a);c[x]=1;fa,fb=g(a,F),g(c,F);m=(fa<0)!=(fb<0);t=np.where(m,fa/np.where(m,fa-fb,1),0)
            p=np.broadcast_to(A(a,float),(*nc,3)).copy();p[...,x]+=t;acc+=p*m[...,None];cnt+=m
    M=cnt>0;id_=np.full(nc,-1);id_[M]=np.arange(M.sum());V=lo+h*(I[M]+acc[M]/cnt[M][:,None])
    Q=[]
    for x in range(3):
        y,z=(x+1)%3,(x+2)%3;sl=[slice(None)]*3;s2=[slice(None)]*3;sl[x]=slice(0,-1);s2[x]=slice(1,None)
        a,b=S[tuple(sl)],S[tuple(s2)];W=np.argwhere(a!=b);fl=a[tuple(W.T)]
        ok=(W[:,y]>0)&(W[:,z]>0)&(W[:,y]<nc[y])&(W[:,z]<nc[z]);W,fl=W[ok],fl[ok]
        def at(dy,dz):
            q=W.copy();q[:,y]-=dy;q[:,z]-=dz;return id_[tuple(q.T)]
        q=np.stack([at(1,1),at(0,1),at(0,0),at(1,0)],1);q[~fl]=q[~fl][:,::-1];Q.append(q)
    return V,np.concatenate(Q)
def relax(V,Q,PR,it=6):
    n=len(V);E=np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)]);E=np.unique(np.sort(E,1),axis=0)
    for k in range(it):
        S=np.zeros_like(V);c=np.zeros(n)
        for a,b in((0,1),(1,0)):np.add.at(S,E[:,a],V[E[:,b]]);np.add.at(c,E[:,a],1)
        L=S/c[:,None]-V;N=grad(V,PR);L-=N*(L*N).sum(1,keepdims=True);V=V+L*.5
        for _ in range(2):V=V-grad(V,PR)*np.clip(field(V,PR),-.02,.02)[:,None]*.9
    V[:,1]=np.maximum(V[:,1],0);return V

def puffs(b,PR,J,hc):
    """곱슬(푸들·비숑)·긴 털(페르시안): 바탕 겉면에 몽글몽글한 송이를 고르게 얹는다"""
    F=b['fluff'];
    if not F:return PR
    lo,hi=A([-.75,-.05,-.9]),A([.75,1.5,.8]);V,Q=nets(PR,lo,hi,.035);N=grad(V,PR);rng=np.random.default_rng(3);out=list(PR);by=b['_by'];hr=b['head']
    q=V-hc;ang=np.degrees(np.arctan2(np.abs(q[:,0]),q[:,2]));isH=q[:,1]>-hr[1]*.95
    isH&=(np.linalg.norm(q/A(hr),axis=1)<1.35)
    def scatter(mask,sp,r,sink,k,W):
        idx=np.flatnonzero(mask);rng.shuffle(idx);sel=[]
        half=idx[V[idx,0]>=-.001]
        for i in half:
            p=V[i]*A([1 if V[i,0]>sp*.35 else 0,1,1])
            if all(np.linalg.norm(p-s)>sp for s,_ in sel):sel.append((p,N[i]))
        for p,n in sel:
            for x in((1,-1) if p[0]>1e-6 else (1,)):
                c=(p-n*sink)*A([x,1,1]);R=r*(.92+.16*rng.random());out.append(('puff',lambda P,c=c,R=R:np.linalg.norm(P-c,axis=1)-R,W,k))
    face=isH&(ang<56)&(q[:,1]<hr[1]*.42)
    def near(P):# 바탕의 가중치를 그대로 물려받는다
        return weights(P,PR,raw=True)
    if F=='poodle':
        scatter(isH&(q[:,1]>hr[1]*.30)&~face,.088,.070,.012,.020,near)
        scatter(~isH&(V[:,2]>b['fz']-.12)&(V[:,1]>b['leg']*.95),.080,.058,.018,.018,near)
        scatter(~isH&(V[:,2]<=b['fz']-.12)&(V[:,1]>b['leg']*1.0)&(V[:,2]>b['hz']-b['br'][0]*.95),.078,.050,.022,.018,near)
        for f in('F','H'):
            for x,s in((1,'L'),(-1,'R')):
                for i in range(6):
                    a=i*np.pi/3+.3;c=A([x*b['lx']+.034*np.cos(a),b['paw']*1.55+(.018 if i%2 else 0),J[f+s+'u'][2]+.034*np.sin(a)]);out.append(('puff',lambda P,c=c:np.linalg.norm(P-c,axis=1)-.052,near,.018))
    if F=='bichon':
        scatter(isH&~face,.090,.085,.006,.022,near)
        scatter(isH&(ang>44)&(ang<=62)&(q[:,1]<hr[1]*.42)&(q[:,1]>-hr[1]*.8),.085,.070,.012,.022,near)
        scatter(~isH&(V[:,1]>b['leg']*.55)&(V[:,2]>b['hz']-b['br'][0]*.95),.086,.056,.020,.020,near)
    if F=='long':
        def tuft(c,d,ln,r1,r2,k=.026,W=near):
            c=A(c,float);d=A(d,float);d=d/np.linalg.norm(d)
            for x in((1,-1) if abs(c[0])>.012 else (1,)):
                m=A([x,1,1]);out.append(('puff',lambda P,a=c*m,e=(c+d*ln)*m:cone(P,a,e,r1,r2),W,k))
        X,Y,Z=hc
        for (dx,dy,dz,ux,uy,uz,ln) in((.235,-.045,.055,.62,-.78,-.05,.075),(.190,-.120,.075,.50,-.86,.0,.075),(.120,-.175,.095,.30,-.95,.02,.060),(.250,.015,-.035,.70,-.66,-.25,.085),(.215,-.085,-.050,.55,-.80,-.2,.085)):tuft((dx,Y+dy,Z+dz),(ux,uy,uz),ln,.074,.040,.030)
        for (dx,dy,dz,ln) in((0,.045,.115,.10),(.085,.045,.095,.10),(.140,.03,.03,.09),(.045,-.030,.115,.085),(.115,-.045,.065,.080)):tuft((dx,by+dy,b['fz']+dz-.02),(dx*.7,-.94,.22),ln,.070,.038,.028)
        for i,z in enumerate((-.02,-.115,-.21,-.30)):tuft((b['br'][0]*.80,by-.015,z),(.20,-.95,-.16),.085,.074,.040,.030)
        for z in(.03,-.07,-.17,-.26):tuft((.035,by+b['br'][1]*.72,z),(.5,.1,-.9),.05,.066,.044,.030)
        T=b['_pt']
        for i,(t,a) in enumerate([(t,a) for t in(.9,1.5,2.1,2.6) for a in(0,2.1,4.2)]):
            j=min(2,int(t));u=t-j;c=T[j]*(1-u)+T[j+1]*u;d=T[j+1]-T[j];d=d/np.linalg.norm(d);s=A([1,0,0]);v=np.cross(d,s);o=np.cos(a+i*.4)*s+np.sin(a+i*.4)*v;e=c+o*.045
            out.append(('puff',lambda P,a=e,g=e+o*.026+d*.085:cone(P,a,g,.060,.036),near,.030))
    return out
def weights(P,PR,raw=False,k=.022):
    W=np.zeros((len(P),len(BN)));Ds=[f(P) for n,f,w,kk in PR];m=np.min(Ds,0)
    for (n,f,w,kk),d in zip(PR,Ds):
        a=np.exp(-np.maximum(d-m,0)/k);a[d-m>.14]=0
        if a.max()<1e-4:continue
        for i,x in w(P).items():W[:,i]+=a*x
    W/=W.sum(1,keepdims=True)
    return {i:W[:,i] for i in range(len(BN)) if W[:,i].max()>0} if raw else W

def marks(b,P,N,W,hc,J):
    """무늬 값(양수 = 안쪽, 단위 = 거리): 흰1 주둥이·가슴·배·발 / 흰2 크게(이마 줄·가슴·다리) / 짙은(귀·얼굴 가운데·발·꼬리) / 얼룩"""
    q=P-hc;hr=A(b['head']);r=np.linalg.norm(q,axis=1);ax=np.abs(P[:,0]);H=W[:,2]+W[:,3]+W[:,4];by=b['_by'];w,h,l,my,mz=b['muz'];dog=b['kind']=='dog'
    front=np.where(q[:,2]>0,0,-9.*np.abs(q[:,2]));ear=W[:,3]+W[:,4];tt=b['_wt'](P)[1];tail=W[:,5]+W[:,6]+W[:,7];bd=1-np.clip(H*1.6,0,1);T=lambda *f:np.max(f,0)
    E2=lambda cx,cy,rx,ry:(1-np.hypot((q[:,0]-cx)/rx,(q[:,1]-cy)/ry))*min(rx,ry)
    El=lambda cx,cy,rx,ry:(1-np.hypot((ax-cx)/rx,(q[:,1]-cy)/ry))*min(rx,ry)
    hm=np.where(H>.5,0,-(.5-H)*.5);off=np.where(H<=.5,0,-(H-.5)*.5);ne=-ear*.4
    legm=np.max([W[:,i] for i in range(8,20)],0)*0+W[:,8:20].sum(1)
    paw=lambda y:np.minimum(y-P[:,1],(legm-.30)*.25)
    chest=(1-np.hypot(P[:,0]/.115,np.where(P[:,1]>by-.03,(P[:,1]-(by-.03))/.17,(P[:,1]-(by-.03))/.20)))*.11-np.maximum(b['fz']+.05-P[:,2],0)*1.2
    chest=np.minimum(np.minimum(chest,(bd-.05)*.3),(.80-legm)*.20)
    belly=np.minimum(np.minimum(by-b['br'][1]*.50-P[:,1],(.62-legm)*.16),.14-ax)+off
    tip=np.minimum((tt-2.25)*.10,(tail-.3)*.3)
    muzE=np.minimum(E2(0,my-.012,w*1.20,h*1.22),.2)+front+ne+hm if dog else np.minimum(T(El(w*.46,my-.004,w*.80,h*1.10),E2(0,my-.045,w*1.15,h*.85)),.2)+front+ne+hm
    W1=T(muzE,chest,belly,paw(b['paw']*.62));k=b['_n']
    cheekW=np.minimum(T(El(hr[0]*.50,-hr[1]*.46,hr[0]*.46,hr[1]*.42),E2(0,my,w*1.25,h*1.35)),.2)+front+ne+hm
    blaze=np.minimum(.045-np.abs(q[:,0])*1.0+np.maximum(-q[:,1]-.02,0)*.75,hr[1]*1.02-q[:,1])+np.where(q[:,2]>0,0,-.3)+ne+hm
    under=T(cheekW,np.where(H<.98,1,0)*-.2)
    if k=='shiba':W1=T(cheekW,chest+.02,belly,paw(b['leg']*.42),np.minimum(np.minimum((tt-1.2)*.08,(N[:,2]*.75+N[:,1]*-.45+.10)*.06),(tail-.3)*.3))
    if k=='corgi':W1=T(blaze,muzE+.012,chest+.045,belly+.02,paw(b['leg']*.95),np.minimum(.055-np.abs(P[:,2]-(b['fz']+.02))*.9,(bd-.3)*.3)+off)
    if k=='persian':W1=T(muzE+.010,chest+.05,belly,paw(b['leg']*.5))
    W2=T(blaze+.004,cheekW*.9,chest+.045,belly+.035,paw(b['leg']*.86),tip)
    DK=T((ear-.28)*.12,paw(b['leg']*.62),np.minimum((tt-.75)*.09,(tail-.1)*.3))
    if k=='siam':DK=T(DK,np.minimum(E2(0,-.030,.212,.150),.2)+front+ne+hm)
    if k in('mix','dachs'):DK=T((ear-.16)*.12,np.minimum((tt-2.0)*.09,(tail-.3)*.3),paw(b['paw']*.95) if k=='mix' else -.2+0*ax)
    if k=='dachs':
        W1=T(np.minimum(E2(0,my-.02,w*1.15,h*1.0),.2)+front+ne+hm,chest-.034,paw(b['leg']*.62))
    if k=='mix':W1=T(muzE,chest,belly,-.2+0*ax)
    S3=lambda c,rr:rr-np.linalg.norm(P-A(c),axis=1)
    SP=T(S3(hc+A([.19,.13,.10]),.185)+ne*0,S3((-.10,by+.12,b['hz']+.04),.150),S3((.13,by+.02,.0),.115),S3(tuple(b['_pt'][2]),.105),(W[:,4]-.35)*.1)
    SP2=T(S3(hc+A([-.20,.10,.02]),.175),S3((.10,by+.14,b['hz']+.02),.120),S3((-.13,by+.03,b['fz']-.12),.095))
    return np.stack([W1,W2,DK,SP],1),SP2,tt,tail,H

def ball(c,r,n=10,m=14):
    V=[];Q=[]
    for i in range(n+1):
        for j in range(m):
            a,p=np.pi*i/n,2*np.pi*j/m;V.append([np.sin(a)*np.cos(p),np.cos(a),np.sin(a)*np.sin(p)])
    V=A(V);
    for i in range(n):
        for j in range(m):Q.append([i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j])
    return V,A(Q)
def build(name,h=.0245):
    b=BREED[name];b['_n']=name;J,PR,hc=model(b);PQ=puffs(b,PR,J,hc)
    V,Q=nets(PQ,A([-.75,-.0601,-.95]),A([.75,1.5,.85]),h);V=relax(V,Q,PQ);N=grad(V,PQ)
    # 떨어진 조각 버리기
    import scipy.sparse as sp;from scipy.sparse.csgraph import connected_components as cc
    e=np.concatenate([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]]]);_,lb=cc(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(V),)*2));keep=lb==np.bincount(lb).argmax();mp=np.cumsum(keep)-1;Q=mp[Q[keep[Q[:,0]]]];V,N=V[keep],N[keep]
    flo=V[:,1]<1e-4;N[flo]=(0,-1,0)
    W=weights(V,PQ);F,SP2,tt,tail,H=marks(b,V,N,W,hc,J)
    E=np.unique(np.sort(np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)]),1),axis=0);cn=np.bincount(E.ravel(),minlength=len(V))[:,None]
    F=np.clip(np.c_[F,SP2],-.2,.2)
    for _ in range(4):
        Z=np.zeros_like(F);np.add.at(Z,E[:,0],F[E[:,1]]);np.add.at(Z,E[:,1],F[E[:,0]]);F=F*.4+Z/cn*.6
    F,SP2=F[:,:4],F[:,4]
    if name in('shiba','dachs'):# 눈썹 점은 다듬기에 지워지지 않게 나중에
        q=V-hc;bx,by_,rx,ry=(.088,.062,.034,.026) if name=='shiba' else (.090,.074,.030,.024);F[:,0]=np.maximum(F[:,0],np.where(q[:,2]>0,(1-np.hypot((np.abs(q[:,0])-bx)/rx,(q[:,1]-by_)/ry))*ry,-.2))
    ao=np.ones(len(V))
    for d,w in((.03,.42),(.07,.36),(.14,.30)):ao-=w*np.clip(1-field(V+N*d,PQ)/d,0,1)
    G=np.zeros((len(V),4));G[:,0]=-.3;G[:,1]=SP2;G[:,2]=np.where(tail>.05,tt,-1);G[:,3]=np.clip(ao,0,1)
    for n,c,R,ln,r1,r2,th,inn in b['_ears']:
        if not inn:continue
        q=(V-c)@R;nl=N@R;rr=r1+(r2-r1)*np.clip(q[:,1]/ln,0,1);t=(rr*inn+.004-np.abs(q[:,0]));t=np.minimum(t,np.minimum(ln*.86-q[:,1],q[:,1]+.02));t=np.minimum(t,(nl[:,2]-.10)*.12);t=np.minimum(t,(W[:,BI[n]]-.42)*.12);G[:,0]=np.maximum(G[:,0],np.where(np.linalg.norm(q,axis=1)<ln*1.6,t,-.3))
    # 코: 따로 붙이는 작은 덩어리(색 섞임 없음)
    w,hh,l,my,mz=b['muz'];nr=A(b['nose']);S=A([0,hc[1]+my+hh*(.52 if b['kind']=='dog' else .62),hc[2]+.6]);
    for _ in range(80):S=S-A([0,0,1])*float(field(S[None],PQ)[0])*.8
    bn,bq=ball(0,1);sh=bn.copy();sh[:,0]*=1+.18*sh[:,1];nv=S+A([0,0,-nr[2]*.25])+sh*nr;nn=bn/nr;nn/=np.linalg.norm(nn,axis=1,keepdims=True)
    k=len(V);V=np.r_[V,nv];N=np.r_[N,nn];Q=np.r_[Q,bq+k];w2=np.zeros((len(nv),len(BN)));w2[:,2]=1;W=np.r_[W,w2];F=np.r_[F,np.full((len(nv),4),-.3)];g=np.full((len(nv),4),-.3);g[:,0]=9;g[:,2]=-1;g[:,3]=1;G=np.r_[G,g]
    # 바닥 맞춤용 겉점: 뼈마다 26방향 끝점
    _i=np.arange(90)+.5;_h=1-2*_i/90;_r=np.sqrt(1-_h*_h);dirs=np.c_[_r*np.cos(_i*2.39996),_h,_r*np.sin(_i*2.39996)];HU={}
    top=W.argmax(1)
    for i in(0,1,2,3,4):
        I=np.flatnonzero(top==i)
        if len(I):HU[i]=[[round(float(x),4) for x in V[j]] for j in sorted(set(I[(V[I]@dirs.T).argmax(0)]))]
    o=np.argsort(-W,1)[:,:4];wv=np.take_along_axis(W,o,1);wv/=wv.sum(1,keepdims=True);wq=np.round(wv*255).astype(int);wq[:,0]+=255-wq.sum(1)
    # 사각형을 짧은 대각선으로 가른다
    a=np.linalg.norm(V[Q[:,0]]-V[Q[:,2]],axis=1)<np.linalg.norm(V[Q[:,1]]-V[Q[:,3]],axis=1);TR=np.where(a[:,None],Q[:,[0,1,2,0,2,3]],Q[:,[1,2,3,1,3,0]]).reshape(-1,3)
    f=np.cross(V[TR[:,1]]-V[TR[:,0]],V[TR[:,2]]-V[TR[:,0]]);TR=TR[np.linalg.norm(f,axis=1)>1e-9];f=np.cross(V[TR[:,1]]-V[TR[:,0]],V[TR[:,2]]-V[TR[:,0]]);s=(f*(N[TR].sum(1))).sum(1);print(name,'점',len(V),'사각형',len(Q),'삼각형',len(TR),'뒤집힘 %.4f'%(s<0).mean(),'키 %.3f'%V[:,1].max())
    e64=lambda x,t:base64.b64encode(np.ascontiguousarray(x.astype(t)).tobytes()).decode()
    ey=b['eye']
    return dict(kind=b['kind'],scale=b['scale'],n=len(V),J={k:[round(float(x),4) for x in v] for k,v in J.items()},hull=HU,eye=ey,muz=b['muz'],head=b['head'],leg=b['leg'],paw=b['paw'],nose=[float(x) for x in S],br=b['br'],lr=b['lr'],tail=b['tail'],
      p=e64(np.round((V+1)*16383),'<u2'),q=e64(np.round(N*127),'i1'),f=e64(np.round(np.clip(F,-.25,.25)*508),'i1'),g=e64(np.round(np.c_[np.clip(G[:,0],-.25,.25)*508,np.clip(G[:,1],-.25,.25)*508,np.clip(G[:,2],-1,3)*40,G[:,3]*127])*np.where((G[:,:1]>5)&(np.arange(4)==0),0,1)+np.where((G[:,:1]>5)&(np.arange(4)==0),127,0),'i1'),
      i=e64(o,'u1'),w=e64(wq,'u1'),t=e64(TR,'<u2'))
if __name__=='__main__':
    L=sys.argv[1:] or list(BREED);fn=D+'/pets2.json';O=json.load(open(fn)) if os.path.exists(fn) else {}
    for n in L:O[n]=build(n)
    O={k:O[k] for k in BREED if k in O};json.dump(O,open(fn,'w'),separators=(',',':'));print(os.path.getsize(fn)//1024,'KB')
