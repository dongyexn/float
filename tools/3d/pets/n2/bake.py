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
def rcone(P,a,b,r1,r2):
    """양 끝 공을 매끈하게 잇는 진짜 원뿔 — 가파르게 모여도 끝에 혹이 생기지 않는다"""
    a,b=A(a,float),A(b,float);ba=b-a;l=np.linalg.norm(ba);n=ba/l;q=P-a;y=q@n;x=np.linalg.norm(q-y[:,None]*n,axis=1);s_=np.clip((r1-r2)/l,-.98,.98);c_=np.sqrt(1-s_*s_);k=y*c_-x*s_
    return np.where(k<0,np.hypot(x,y)-r1,np.where(k>c_*l,np.hypot(x,y-l)-r2,x*c_+y*s_-r1))
def flat(P,c,R,ln,r1,r2,th,bend=0,tip=False,inn=None):
    """납작한 귀: 제 좌표에서 y로 ln만큼 뻗고, 앞뒤(z)는 th배로 얇다"""
    q=(P-A(c))@R;q=q.copy();q[:,2]+=bend*np.clip(q[:,1]/ln,0,1.3)**2*ln
    u=np.clip(q[:,1]/ln,0,1);tq=th+(.90-th)*u**3 if tip else th;z=q[:,2].copy();q[:,2]/=tq;d=cone(q,(0,0,0),(0,ln,0),r1,r2)*(.55+.45*tq)
    if inn:
        q[:,2]=z;c2=ell(q,(0,ln*.36,r1*th*1.02),(r1*inn*.92,ln*.62,r1*th*.62));d=-smin(-d,c2,.014)
    return d,(P-A(c))@R
def pinna(P,c,R,w,ln,inn,rd=.035,h=.027):
    """세모 귀: 모서리가 둥근 세모판(밑변 2w, 높이 ln), 앞은 얕게 파이고 뒤는 볼록하다"""
    q=(P-A(c))@R;x=np.abs(q[:,0]);y=q[:,1];z=q[:,2]
    n=A([ln,w])/np.hypot(ln,w);e=(x-w)*n[0]+y*n[1]            # 옆변
    t=np.clip(((x-w)*-w+y*ln)/(w*w+ln*ln),0,1);cor=np.hypot(x-(w-w*t),y-ln*t);d2=np.where((e>0)|(y<0),np.where(y<0,np.where(x<w,-y,np.hypot(x-w,y)),cor),np.maximum(e,-y))
    k=np.clip(y/ln,0,1);hh=h*(2.15-1.95*k);lowb=np.clip(.34-y/ln,0,1)*.085;zz=np.abs(z+.010*(1-k))-hh
    d=np.hypot(np.maximum(d2,0),np.maximum(zz,0))+np.minimum(np.maximum(d2,zz),0)-rd+lowb
    if inn:
        v=ell(q,(0,ln*.56,h*1.12+rd+.012),(w*.60,ln*.44,.019));d=-smin(-d,v,.030)
    return d,q
BN=['pel','che','head','earL','earR','t1','t2','t3']+[a+b for a in('FL','FR','HL','HR') for b in('u','l','p')];BI={n:i for i,n in enumerate(BN)}

# ---------------- 품종 ----------------
BASE=dict(leg=.27,lr=.074,paw=.088,lx=.115,fz=.15,hz=-.235,br=(.155,.150),chest=1.06,belly=1.0,head=(.300,.272,.268),hc=(0,.150,.115),
  cheek=.0,muz=None,ear='drop',tail='up',fluff=None,nose=(.040,.028,.026),eye=dict(x=28,y=-4,w=.044,h=.057),scale=.186)
def B(**k):
    b={**BASE,**k};b['eye']={**BASE['eye'],**k.get('eye',{})};return b
BREED={
 'mix':  B(kind='dog',ear='button',tail='mid',muz=(.136,.098,.118,-.092,.200)),
 'shiba':B(kind='dog',ear='tri',tail='curl',muz=(.116,.084,.118,-.092,.200),cheek=.025,head=(.296,.268,.260),eye=dict(x=27.5,w=.042,h=.053)),
 'corgi':B(kind='dog',ear='big',tail='stub',leg=.160,lr=.080,paw=.090,fz=.19,hz=-.290,br=(.176,.166),muz=(.112,.082,.128,-.090,.200),cheek=.05,head=(.290,.258,.258),scale=.186),
 'poodle':B(kind='dog',ear='puff',tail='pom',leg=.285,lr=.064,paw=.070,br=(.140,.135),fluff='poodle',head=(.262,.236,.236),muz=(.098,.080,.128,-.080,.180),eye=dict(x=29,w=.042,h=.053)),
 'bichon':B(kind='dog',ear='none',tail='puff',leg=.200,lr=.082,paw=.086,br=(.165,.158),fluff='bichon',head=(.262,.240,.240),muz=(.104,.080,.095,-.075,.180),eye=dict(x=28,w=.044,h=.053,y=-2)),
 'dachs':B(kind='dog',ear='long',tail='thin',leg=.140,lr=.070,paw=.084,fz=.26,hz=-.36,br=(.144,.138),head=(.258,.236,.244),hc=(0,.165,.120),muz=(.098,.086,.166,-.072,.184),eye=dict(x=29,w=.041,h=.052)),
 'husky':B(kind='dog',ear='tri',tail='brush',leg=.275,lr=.076,br=(.158,.154),muz=(.116,.086,.132,-.090,.200),cheek=.075,head=(.294,.264,.260),fluff='ruff',eye=dict(x=27.5,w=.042,h=.053)),
 'golden':B(kind='dog',ear='gold',tail='feather',leg=.255,lr=.082,lx=.126,fz=.175,hz=-.300,br=(.184,.176),head=(.264,.240,.256),hc=(0,.172,.150),muz=(.144,.108,.212,-.070,.200),fluff='gold',eye=dict(x=30,y=2,w=.041,h=.052)),
 'bull':B(kind='dog',ear='rose',tail='nub',leg=.150,lr=.090,paw=.092,lx=.182,fz=.165,hz=-.215,br=(.212,.172),chest=1.20,head=(.316,.236,.250),hc=(0,.126,.140),muz=(.120,.078,.070,-.052,.212),nose=(.050,.032,.020),eye=dict(x=31,y=9,w=.042,h=.050)),
 'kshort':B(kind='cat',ear='cat',tail='cat',lr=.066,paw=.078,lx=.105,br=(.140,.140),head=(.300,.255,.255),muz=(.094,.060,.050,-.098,.222),nose=(.024,.017,.016),eye=dict(x=28.5,y=-4,w=.052,h=.059)),
 'siam': B(kind='cat',ear='catbig',tail='whip',leg=.312,lr=.050,paw=.062,lx=.086,br=(.108,.116),head=(.246,.226,.240),muz=(.084,.060,.080,-.082,.205),nose=(.023,.016,.016),eye=dict(x=29,y=-1,w=.048,h=.053)),
 'persian':B(kind='cat',ear='catsmall',tail='plume',leg=.172,lr=.082,paw=.088,lx=.120,br=(.186,.170),fluff='long',head=(.310,.274,.246),muz=(.092,.052,.040,-.066,.226),nose=(.024,.016,.012),eye=dict(x=28,y=-4,w=.055,h=.060)),
 'munch':B(kind='cat',ear='cat',tail='catlong',leg=.118,lr=.068,paw=.080,lx=.110,fz=.18,hz=-.30,br=(.146,.142),head=(.300,.255,.255),muz=(.094,.060,.050,-.098,.222),nose=(.024,.017,.016),eye=dict(x=28.5,y=-4,w=.054,h=.062)),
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
    PR.append(('neck',lambda P:cone(P,(0,by+.02,fz-.01),(0,hc[1]-.10,hc[2]-.07),rx*.92,.172),lambda P:(lambda t:{1:1-t,2:t})(ss(by+.05,by+.15,P[:,1]+(P[:,2]-fz)*.5)),.075))
    for f in('F','H'):
        for s,x in(('L',1),('R',-1)):
            u,l,p=J[f+s+'u'],J[f+s+'l'],J[f+s+'p'];iu,il,ip=BI[f+s+'u'],BI[f+s+'l'],BI[f+s+'p'];lr=b['lr'];tk=1.0
            def wl(P,u=u,l=l,p=p,iu=iu,il=il,ip=ip,f=f):
                y=P[:,1];h=(u[1]-p[1])/2;a=ss(l[1]+h*.42,l[1]-h*.42,y);c=ss(p[1]+h*.50,p[1]-h*.15,y);r=ss(u[1]+.055,u[1]-.035,y);bd=0 if f=='H' else 1
                return {bd:1-r,iu:r*(1-a),il:r*a*(1-c),ip:r*a*c}
            def dl(P,u=u,p=p,f=f,x=x):
                d=cone(P,(u[0]*.94,u[1]+.02,u[2]),(p[0],p[1]+.005,p[2]),lr*(1.34 if f=='H' else 1.20),lr*1.00)
                pa=ell(P,(p[0],lr*.60,p[2]+lr*.26),(lr*1.12,lr*.80,lr*1.30));pa=np.maximum(pa,-(P[:,1]-.0))  # 발바닥은 평평하게
                return -smin(-smin(np.maximum(d,-P[:,1]+.0),pa,.055),P[:,1],.026)
            PR.append(('leg'+f+s,dl,wl,.045))
    # 머리: 둥근 공 + 볼 + 주둥이
    hr=b['head'];ck=b['cheek'];mz=b['muz'];oh=one('head')
    def dh(P):
        d=ell(P,hc,hr);q=P-hc
        d=smin(d,ell(P,hc+A([0,-hr[1]*.30,hr[2]*.06]),(hr[0]*((.985 if b['_n']!='siam' else .86)+ck*.7),hr[1]*.70,hr[2]*.94)),.07)
        if ck:
            for x in(1,-1):d=smin(d,ell(P,hc+A([x*hr[0]*.70,-hr[1]*.34,hr[2]*.20]),(.115+ck*.3,.105,.12)),.06)
        w,h,l,my,mz_=mz;d=smin(d,ell(P,hc+A([0,my,mz_]),(w,h,l)),.055 if b['kind']=='dog' else .035)
        if b['_n']=='bull':
            for x in(1,-1):d=smin(d,ell(P,hc+A([x*.092,my-.078,mz_+.006]),(.108,.096,.076)),.022)   # 늘어진 볼살
            d=smin(d,ell(P,hc+A([0,my-.128,mz_+.034]),(.096,.046,.052)),.040)                       # 내민 아래턱
            for x in(1,-1):d=smin(d,cone(P,hc+A([0,my+.104,mz_-.004]),hc+A([x*.105,my+.066,mz_-.008]),.030,.022),.012)   # 코 위 주름
        return d
    PR.append(('head',dh,oh,.045))
    if b['_n']=='bichon':PR.append(('head',lambda P:ell(P,hc+A([0,.022,-.082]),(.338,.312,.296)),oh,.030));PR.append(('head',lambda P:smin(ell(P,hc+A([.150,-.110,-.020]),(.205,.185,.205)),ell(P,hc+A([-.150,-.110,-.020]),(.205,.185,.205)),.06),oh,.05))
    # 귀
    E=b['ear'];ears=[]
    for s,x in(('L',1),('R',-1)):
        n='ear'+s
        def tri(c,R,w,ln,inn=.7,k=.068):
            c=hc+A(c)*A([x,1,1]);J[n]=tuple(c)
            PR.append((n,lambda P,c=c,R=R:pinna(P,c,R,w,ln,inn)[0],lambda P,c=c,R=R,i=BI[n]:(lambda t:{2:1-t,i:t})(ss(.02,ln*.55,((P-c)@R)[:,1])),k));ears.append((n,c,R,ln,w,.0,1,inn))
        def add(c,R,ln,r1,r2,th,bend=0,k=.022,inner=None,top=.55):
            c=hc+A(c)*A([x,1,1]);J[n]=tuple(c)
            def f(P,c=c,R=R):return flat(P,c,R,ln,r1,r2,th,bend,bool(inner),inner)[0]
            def w(P,c=c,R=R,i=BI[n]):
                t=ss(-.01,ln*top*.6,((P-c)@R)[:,1]);return {2:1-t,i:t}
            PR.append((n,f,w,k));ears.append((n,c,R,ln,r1,r2,th,inner))
        hx,hy,hz_=hr
        if E=='drop':add((hx*.93,hy*.44,-.030),rot(0,0,-x*163)@rot(0,x*58,0),.205,.052,.092,.60,k=.050)
        elif E=='long':add((hx*.93,hy*.36,-.030),rot(0,0,-x*166)@rot(0,x*58,0),.262,.050,.092,.56,k=.050)
        elif E=='tri':tri((hx*.44,hy*.62,-.02),rot(-2,x*16,-x*24),.086,.158)
        elif E=='big':tri((hx*.43,hy*.60,-.02),rot(-2,x*14,-x*26),.088,.216)
        elif E=='cat':tri((hx*.45,hy*.60,-.02),rot(-2,x*16,-x*28),.098,.158)
        elif E=='catbig':tri((hx*.44,hy*.55,-.02),rot(-2,x*16,-x*34),.110,.196)
        elif E=='catsmall':tri((hx*.54,hy*.70,-.02),rot(-2,x*16,-x*33),.070,.106)
        elif E=='rose':# 불독: 옆으로 접혀 내려온 작고 둥근 귀
            c=hc+A([x*hx*.80,hy*.62,.005]);J[n]=tuple(c);Rr=rot(0,0,-x*52)@rot(18,0,0)
            PR.append((n,lambda P,c=c,Rr=Rr,x=x:smin(ell(P,c+Rr@A([x*.030,.030,.006]),(.066,.034,.060),Rr),ell(P,c+A([x*.052,-.030,.022]),(.032,.050,.042),rot(0,0,x*20)),.030),lambda P,c=c,i_=BI[n]:(lambda t:{2:1-t,i_:t})(ss(-.02,.04,np.abs(P[:,0])-abs(c[0]))),.020))
        elif E in('fold','button','gold'):# 접힌 귀: 머리에 낮게 앉은 도톰한 뿌리 + 앞·아래로 덮인 둥근 세모 끝
            bt=E!='fold';gd=E=='gold';u=A([x*.86,.46,-.10]) if gd else A([x*.70,.70,-.04]) if bt else A([x*.62,.76,.02]);u/=np.linalg.norm(u);p0=u*A(hr);c=hc+p0*.985;nn=p0/A(hr)**2;nn/=np.linalg.norm(nn);J[n]=tuple(c)
            t_=A([x*.34,-1,.16]) if gd else A([x*.80,-.55,.42]) if bt else A([x*.42,-.42,.80]);t_-=nn*(t_@nn);t_/=np.linalg.norm(t_);Rr=np.stack([np.cross(t_,nn),t_,nn],1)
            def ff(P,c=c,Rr=Rr,ln=.165 if gd else .185 if bt else .105,rb=.086 if gd else .086 if bt else .092,rt=.072 if gd else .060 if bt else .032):
                q=(P-c)@Rr;q=q.copy();q[:,2]-=.014-.10*np.clip(q[:,1],0,.2);q[:,2]=np.where(q[:,2]>0,q[:,2]/.50,q[:,2]*.55)   # 머리에 얹힌 도톰한 세모, 끝만 살짝 들린다
                return rcone(q,(0,-.020,0),(0,ln,0),rb,rt)*.58
            PR.append((n,ff,lambda P,c=c,Rr=Rr,i_=BI[n]:(lambda t:{2:1-t,i_:t})(ss(-.02,.07,((P-c)@Rr)[:,1])),.012))
        elif E=='puff':
            c=hc+A([x*hx*.92,hy*.30,-.02]);J[n]=tuple(c)
            for (dx,dy,dz,r) in((.0,.0,0,.074),(.040,-.075,.005,.088),(.055,-.165,.0,.094),(.045,-.245,.005,.084)):
                PR.append((n,lambda P,q=c+A([x*dx,dy,dz]),r=r:ell(P,q,(r*.86,r,r)),lambda P,c=c,i_=BI[n]:(lambda t:{2:1-t,i_:t})(ss(.06,-.04,P[:,1]-c[1])),.020))
        else:
            c=hc+A([x*hx*1.10,hy*.34,-.035]);J[n]=tuple(c)
            PR.append((n,lambda P,c=c,x=x:smin(smin(ell(P,c+A([x*.014,-.030,.0]),(.066,.076,.080)),ell(P,c+A([x*.036,-.115,.012]),(.066,.076,.084)),.022),ell(P,c+A([x*.034,-.190,-.004]),(.056,.064,.070)),.022),lambda P,c=c,i_=BI[n]:(lambda t:{2:1-t,i_:t})(ss(.02,-.08,P[:,1]-c[1])),.020))
    # 꼬리: 세 마디
    T=b['tail'];z0=hz-rx*.80;y0=by+ry*.50
    pt={'mid':[(0,0,0),(0,.095,-.070),(0,.190,-.075),(0,.255,-.020)],'up':[(0,0,0),(0,.08,-.05),(0,.16,-.08),(0,.24,-.08)],
        'curl':[(0,0,0),(0,.140,-.066),(0,.240,.020),(0,.185,.105)],'brush':[(0,0,0),(0,.115,-.070),(0,.215,-.030),(0,.225,.065)],'feather':[(0,0,0),(0,.040,-.120),(0,.110,-.225),(0,.235,-.275)],'nub':[(0,0,0),(0,.022,-.022),(0,.036,-.030),(0,.048,-.028)],'stub':[(0,0,0),(0,.030,-.030),(0,.052,-.046),(0,.066,-.054)],
        'thin':[(0,0,0),(0,.045,-.085),(0,.105,-.160),(0,.185,-.215)],'puff':[(0,0,0),(0,.055,-.030),(0,.105,-.040),(0,.140,-.030)],'pom':[(0,0,0),(0,.075,-.040),(0,.145,-.060),(0,.200,-.060)],
        'cat':[(0,0,0),(0,.075,-.100),(0,.175,-.150),(0,.285,-.140)],'catlong':[(0,0,0),(0,.085,-.115),(0,.205,-.165),(0,.340,-.140)],
        'whip':[(0,0,0),(0,.095,-.115),(0,.225,-.165),(0,.385,-.120)],'catfat':[(0,0,0),(0,.065,-.095),(0,.155,-.150),(0,.255,-.155)],'plume':[(0,0,0),(0,.080,-.110),(0,.185,-.165),(0,.275,-.155)]}[T]
    tr={'mid':(.052,.056,.054,.036),'up':(.05,.05,.05,.04),'curl':(.062,.080,.084,.066),'brush':(.064,.092,.098,.070),'feather':(.052,.082,.098,.046),'nub':(.056,.052,.048,.044),'stub':(.052,.050,.046,.040),'thin':(.046,.038,.030,.022),'puff':(.060,.066,.070,.070),'pom':(.036,.034,.034,.034),
        'cat':(.044,.042,.041,.040),'catlong':(.038,.036,.035,.034),'whip':(.040,.036,.031,.024),'catfat':(.056,.058,.058,.052),'plume':(.078,.104,.132,.088)}[T]
    pt=[A([0,y0,z0])+A(p) for p in pt];J['t1'],J['t2'],J['t3'],J['_te']=[tuple(p) for p in pt]
    def wt(P):
        d=[]
        acc=0
        best=np.full(len(P),9.);tt=np.zeros(len(P))
        for i in range(3):
            ba=pt[i+1]-pt[i];t=np.clip(((P-pt[i])@ba)/(ba@ba),0,1);e=np.linalg.norm(P-pt[i]-t[:,None]*ba,axis=1);m=e<best;tt=np.where(m,i+t,tt);best=np.minimum(best,e)
        a=ss(.0,.30,tt);c=ss(.8,1.2,tt);e=ss(1.8,2.2,tt);return {0:1-a,5:a*(1-c),6:c*(1-e),7:e},tt
    def dt(P):
        q=[2*pt[0]-pt[1]]+pt+[2*pt[3]-pt[2]];L=[];d=np.full(len(P),9.)
        for i in range(3):
            for u in(0,.25,.5,.75):
                a_,b_,c_,e_=q[i:i+4];L.append((.5*((2*b_)+(c_-a_)*u+(2*a_-5*b_+4*c_-e_)*u*u+(-a_+3*b_-3*c_+e_)*u**3),tr[i]+(tr[i+1]-tr[i])*u))
        L.append((pt[3],tr[3]))
        for (a_,ra),(b_,rb) in zip(L,L[1:]):d=smin(d,cone(P,a_,b_,ra,rb),.006)
        return d
    PR.append(('tail',dt,lambda P:wt(P)[0],.035))
    if T in('pom','puff'):
        q=pt[3]
        for i in range(9):
            a=i*2.399;h=1-2*(i+.5)/9;r=np.sqrt(1-h*h);f_=1.35 if T=='puff' else 1;c=q+.056*f_*A([r*np.cos(a),h,r*np.sin(a)]);PR.append(('tail',lambda P,c=c,f_=f_:np.linalg.norm(P-c,axis=1)-.052*f_,one('t3'),.016))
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
    isH&=(np.linalg.norm(q/A(hr),axis=1)<(1.6 if F=='bichon' else 1.35))
    def scatter(mask,sp,r,sink,k,W):
        idx=np.flatnonzero(mask);rng.shuffle(idx);sel=[]
        half=idx[V[idx,0]>=-.001]
        for i in half:
            p=V[i]*A([1 if V[i,0]>sp*.35 else 0,1,1])
            if all(np.linalg.norm(p-s)>sp for s,_ in sel):sel.append((p,N[i]))
        for p,n in sel:
            for x in((1,-1) if p[0]>1e-6 else (1,)):
                c=(p-n*sink)*A([x,1,1]);R=r*(.84+.34*rng.random());out.append(('puff',lambda P,c=c,R=R:np.linalg.norm(P-c,axis=1)-R,W,k))
    face=isH&(ang<56)&(q[:,1]<hr[1]*.42)
    def near(P):# 바탕의 가중치를 그대로 물려받는다
        return weights(P,PR,raw=True)
    if F=='poodle':
        scatter(isH&((q[:,1]>hr[1]*.30)|(ang>66))&~face,.104,.088,.022,.030,near)
        scatter(~isH&(V[:,1]>b['leg']*1.12)&(V[:,2]>b['hz']-b['br'][0]*.95),.112,.082,.034,.032,near)
        for f in('F','H'):
            for x,s_ in((1,'L'),(-1,'R')):
                for i in range(6):
                    a=i*np.pi/3+.52;c=A([x*b['lx']+.040*np.cos(a),b['paw']*1.75,J[f+s_+'u'][2]+.040*np.sin(a)]);out.append(('puff',lambda P,c=c:ell(P,c,(.056,.066,.056)),near,.018))
    if F=='bichon':
        er=(np.abs(q[:,0])>hr[0]*1.20)&(q[:,1]<hr[1]*.35)
        n_=46
        for i in range(n_):
            h_=1-2*(i+.5)/n_;a=i*2.39996;d_=A([np.sqrt(1-h_*h_)*np.cos(a),h_,np.sqrt(1-h_*h_)*np.sin(a)])
            if d_[0]<-.02:continue
            if d_[2]>.58 and d_[1]<.36 or d_[1]<-.80:continue
            for x in((1,-1) if d_[0]>.02 else (1,)):
                c=hc+A([0,.022,-.082])+d_*A([.338,.312,.296])*.80*A([x,1,1]);out.append(('puff',lambda P,c=c:np.linalg.norm(P-c,axis=1)-.092,near,.024))
        scatter(~isH&~er&(V[:,1]>b['leg']*.80)&(V[:,1]<by+b['br'][1]*1.05)&(V[:,2]>b['hz']-b['br'][0]*1.02),.104,.080,.040,.036,near)
    def big(c,r,R=None,k=.05):out.append(('puff',lambda P,c=A(c,float),r=r:ell(P,c,r,R),near,k))
    def lock(c,d,ln,r1,r2,k=.030):# 끝이 모이는 털 갈래 하나(좌우 한 쌍)
        c=A(c,float);d=A(d,float);d=d/np.linalg.norm(d)
        for x in((1,-1) if abs(c[0])>.012 else (1,)):
            m=A([x,1,1]);out.append(('puff',lambda P,a=c*m,e=(c+d*ln)*m:rcone(P,a,e,r1,r2),near,k))
    X,Y,Z=hc;fz=b['fz'];hz=b['hz'];rx,ry=b['br']
    tlz=V[:,2]<hz-rx*1.02
    if F=='gold':
        big((0,by+.045,fz+.035),(.200,.180,.165));big((0,by+.050,fz+.050),(.200,.172,.165),k=.050)      # 목둘레 갈기
        for a in(0,40,80):# 가슴 털: 짧고 둥근 뭉치
            q_=np.radians(a)
            for x in((1,-1) if a else (1,)):big((x*.150*np.sin(q_),by-.035+.050*(1-np.cos(q_)),fz+.050+.125*np.cos(q_)),(.086,.115,.078),rot(0,x*a,0),k=.034)
        for x in(1,-1):big((x*(b['lx']-.004),b['leg']*.92,hz-.050),(.080,.125,.090),rot(-14,0,0),k=.030);big((x*(b['lx']-.004),b['leg']*.56,hz-.062),(.060,.070,.062),k=.024);big((x*b['lx'],b['leg']*.78,fz-.044),(.056,.105,.060),rot(-10,0,0),k=.045)   # 다리 뒤 깃털
    if F=='ruff':# 가슴 털과 볼 털만 도톰하게
        def tf(c,d,ln,r1,r2,k=.034):
            c=A(c,float);d=A(d,float);d=d/np.linalg.norm(d)
            for x in((1,-1) if abs(c[0])>.012 else (1,)):
                m=A([x,1,1]);out.append(('puff',lambda P,a=c*m,e=(c+d*ln)*m:cone(P,a,e,r1,r2),near,k))
        big((0,by+.0,fz+.060),(.150,.165,.125),k=.045)
        if b['_n']=='husky':
            for (dx,dy,dz,ln) in((.225,-.075,.030,.060),(.205,-.120,.050,.050)):tf((dx,hc[1]+dy,hc[2]+dz),(.62,-.78,-.05),ln,.070,.034)
    if F=='long':
        def tuft(c,d,ln,r1,r2,k=.026,W=near):
            c=A(c,float);d=A(d,float);d=d/np.linalg.norm(d)
            for x in((1,-1) if abs(c[0])>.012 else (1,)):
                m=A([x,1,1]);out.append(('puff',lambda P,a=c*m,e=(c+d*ln)*m:cone(P,a,e,r1,r2),W,k))
        X,Y,Z=hc
        for x in(1,-1):
            big((x*.205,Y-.055,Z+.000),(.140,.150,.165),k=.050)
            big((x*.060,by-.020,(fz+hz)/2-.02),(.150,.160,.250),k=.050);big((x*.085,by+.02,hz-.070),(.112,.135,.100),k=.050)
        big((0,by+.030,fz+.050),(.205,.165,.150),k=.045)
        scatter(isH&(q[:,1]<-.015)&(ang>60)&(q[:,2]>-.16),.128,.096,.034,.030,near)
        scatter(~isH&(V[:,1]>b['leg']*.86)&(V[:,2]>fz-.02)&(V[:,1]<by+.14),.122,.094,.030,.028,near)
        scatter(~isH&(V[:,1]>b['leg']*.86)&(V[:,2]<=fz-.02)&~tlz&(V[:,1]<by+.03),.128,.090,.030,.034,near)
        scatter(tlz,.120,.080,.028,.034,near)
        big((.085,by-.030,hz-.030),(.120,.125,.125),k=.040);big((-.085,by-.030,hz-.030),(.120,.125,.125),k=.040)
    if F=='bichon':
        big((0,by+.105,fz-.130),(.185,.135,.150),k=.060)   # 목 뒤 골을 메운다
        for x,y_,z_ in((0,-.030,.150),(.105,.010,.118),(-.105,.010,.118)):big((x,by+y_,fz+z_),(.082,.086,.066),k=.024)
    if F=='long':
        pass
    return out
def weights(P,PR,raw=False,k=.022):
    W=np.zeros((len(P),len(BN)));Ds=[f(P) for n,f,w,kk in PR];m=np.min(Ds,0)
    for (n,f,w,kk),d in zip(PR,Ds):
        a=np.exp(-np.maximum(d-m,0)/k);a[d-m>.14]=0
        if a.max()<1e-4:continue
        for i,x in w(P).items():W[:,i]+=a*x
    W/=W.sum(1,keepdims=True)
    return {i:W[:,i] for i in range(len(BN)) if W[:,i].max()>0} if raw else W

def marks(b,P,N,W,hc,J,PR):
    """무늬 값(양수 = 안쪽, 단위 = 거리): 흰1 주둥이·가슴·배·발 / 흰2 크게(이마 줄·가슴·다리) / 짙은(귀·얼굴 가운데·발·꼬리) / 얼룩"""
    q=P-hc;hr=A(b['head']);r=np.linalg.norm(q,axis=1);ax=np.abs(P[:,0]);H=W[:,2]+W[:,3]+W[:,4];by=b['_by'];w,h,l,my,mz=b['muz'];dog=b['kind']=='dog'
    front=np.where(q[:,2]>0,0,-9.*np.abs(q[:,2]));ear=W[:,3]+W[:,4];tt=b['_wt'](P)[1];tail=W[:,5]+W[:,6]+W[:,7];bd=1-np.clip(H*1.6,0,1);T=lambda *f:np.max(f,0)
    E2=lambda cx,cy,rx,ry:(1-np.hypot((q[:,0]-cx)/rx,(q[:,1]-cy)/ry))*min(rx,ry)
    El=lambda cx,cy,rx,ry:(1-np.hypot((ax-cx)/rx,(q[:,1]-cy)/ry))*min(rx,ry)
    hm=np.where(H>.5,0,-(.5-H)*.5);off=np.where(H<=.5,0,-(H-.5)*.5);ne=-ear*.4
    legm=np.max([W[:,i] for i in range(8,20)],0)*0+W[:,8:20].sum(1)
    dE=np.min([f(P) for n,f,w_,k_ in PR if n in('earL','earR')],0);dH=np.min([f(P) for n,f,w_,k_ in PR if n=='head'],0);seam=np.clip((.020-dE)*2.,-.2,.2)
    paw=lambda y:np.minimum(y-P[:,1],(legm-.30)*.4)
    chest=(1-np.hypot(P[:,0]/.112,np.where(P[:,1]>by+.01,(P[:,1]-(by+.01))/.17,(P[:,1]-(by+.01))/.125)))*.11-np.maximum(b['fz']+.05-P[:,2],0)*1.2
    chest=np.minimum(np.minimum(chest,(bd-.05)*.3),(.80-legm)*.20)
    belly=np.minimum(np.minimum(by-b['br'][1]*.50-P[:,1],(.42-legm)*.16),np.minimum(.14-ax,(P[:,2]-b['hz']-.09)*.4))+off
    tip=np.minimum((tt-2.25)*.10,(tail-.3)*.6)
    muzE=np.minimum(E2(0,my-.012,w*1.20,h*1.22),.2)+front+ne+hm if dog else np.minimum(T(El(w*.46,my-.004,w*.80,h*1.10),E2(0,my-.045,w*1.15,h*.85)),.2)+front+ne+hm
    W1=T(muzE,chest,belly,paw(b['paw']*.62));k=b['_n']
    cheekW=np.minimum(T(El(hr[0]*.50,-hr[1]*.46,hr[0]*.46,hr[1]*.42),E2(0,my,w*1.25,h*1.35)),.2)+front+ne+hm
    blaze=np.minimum(.045-np.abs(q[:,0])*1.0+np.maximum(-q[:,1]-.02,0)*.75,hr[1]*1.02-q[:,1])+np.where(q[:,2]>0,0,-.3)+ne+hm
    under=T(cheekW,np.where(H<.98,1,0)*-.2)
    if k=='shiba':W1=T(cheekW,chest+.02,belly,paw(b['leg']*.42),np.minimum(np.minimum((tt-1.2)*.08,(N[:,2]*.75+N[:,1]*-.45+.10)*.06),(tail-.3)*.6))
    if k=='corgi':W1=T(blaze,muzE+.012,chest+.080,np.minimum(np.minimum(b['hz']-b['br'][0]*.62-P[:,2],by+.050-P[:,1]),(bd-.3)*.4)+off,belly+.02,paw(b['leg']*.95),np.minimum(.085-np.abs(P[:,2]-(b['fz']+.045))*.9,(bd-.3)*.3)+off)
    if k=='poodle':W1=muzE+.006
    if k=='mix':seam=np.clip((.015-dE)*2.,-.2,.2);DK=T(seam,np.minimum((tt-2.0)*.09,(tail-.3)*.6),paw(b['paw']*.95),.118-np.linalg.norm(P-(hc+A([.150,.030,.200])),axis=1))
    if k=='golden':seam=np.clip((.008-dE)*2.5,-.2,.2)
    if k in('persian','siam'):seam=seam+.03
    if k=='persian':W1=T(muzE+.010,chest+.05,belly,paw(b['leg']*.5))
    if k=='husky':
        W1=T(cheekW+.012,np.minimum(El(.092,.064,.056,.058),.2)+front+ne+hm,chest+.035,belly+.02,paw(b['leg']*.80),np.minimum((tt-1.9)*.09,(tail-.3)*.6))
    if k=='golden':
        lg=np.where(P[:,2]>(b['fz']+b['hz'])/2,b['fz'],b['hz']);back=np.minimum(np.minimum((lg-.040-P[:,2])*.9,(legm-.25)*.4),b['leg']*1.05-P[:,1])
        W1=T(np.minimum(E2(0,my-.01,w*1.05,h*1.05),.2)+front+ne+hm-.006,chest+.034,np.minimum(belly+.022,.2),-.2+0*ax)
    if k=='bull':W1=T(blaze+.006,cheekW,chest+.03,belly+.02,paw(b['leg']*.80))
    W2=T(blaze+.004,cheekW*.9,chest+.045,belly+.035,paw(b['leg']*.86),tip)
    if k=='kshort':# 턱시도: 눈은 검은 탈 안에, 미간으로 뾰족하게 올라가는 흰 주둥이 + 턱받이 + 양말
        tux=np.minimum(np.minimum(.006-np.abs(q[:,0])+np.maximum(.075-q[:,1],0)*.62,.080-q[:,1]),.2)+front+ne+hm
        W2=T(tux,muzE+.012,chest+.030,belly+.01,paw(b['leg']*.50),tip)
    DK=T(seam,paw(b['leg']*.62),np.minimum((tt-.75)*.09,(tail-.1)*.6))
    if k=='poodle':DK=T(seam,paw(b['leg']*.62),np.minimum((tt-.75)*.09,(tail-.1)*.6))
    if k=='bichon':DK=-.2+0*ax
    if k=='fold':DK=seam
    if k=='siam':DK=T(DK,np.minimum(E2(0,-.052,.150,.128),.2)+front+ne+hm)
    if k in('mix','dachs','golden','husky','bull'):DK=T(seam,np.minimum((tt-2.0)*.09,(tail-.3)*.6),paw(b['paw']*.95) if k=='mix' else -.2+0*ax)
    if k=='husky':DK=T(seam,np.minimum(.050-np.abs(q[:,0])*.55+(q[:,1]-.05)*.35,.2)*1.+front+ne+hm)
    if k=='mix':DK=T(DK,.118-np.linalg.norm(P-(hc+A([.150,.030,.200])),axis=1))
    if k=='golden':DK=seam
    if k=='dachs':
        W1=T(np.minimum(E2(0,my-.02,w*1.15,h*1.0),.2)+front+ne+hm,chest-.022,paw(b['leg']*.62))
    if k=='mix':W1=T(muzE,np.minimum(np.minimum(.004-np.abs(q[:,0])+np.maximum(.10-q[:,1],0)*.24,.10-q[:,1]),.2)+front+ne+hm,tip,chest,belly,-.2+0*ax)
    S3=lambda c,rr:rr-np.linalg.norm(P-A(c),axis=1)
    SP=T(S3(hc+A([.19,.13,.10]),.185)+ne*0,S3((-.10,by+.12,b['hz']+.04),.150),S3((.13,by+.02,.0),.115),S3(tuple(b['_pt'][2]),.105),(W[:,4]-.35)*.1)
    if k=='bull':SP=T(S3(hc+A([.205,.090,.130]),.150),S3((.150,by+.085,b['hz']+.075),.165),(tail-.3)*.4,np.where(P[:,0]>0,seam,-.2))
    if k=='persian':SP=np.minimum(E2(0,-.045,.128,.112),.2)-.004+front+ne+hm;DK=T(seam,np.minimum((tt-.55)*.045,(tail-.2)*.6),paw(b['leg']*.62))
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
def build(name,h=None):
    h=h or (.0200 if name in('fold','golden','persian','mix') else .0228)   # 얇은 귀·털끝이 있는 품종은 조금 촘촘하게
    b=BREED[name];b['_n']=name;J,PR,hc=model(b);PQ=puffs(b,PR,J,hc)
    V,Q=nets(PQ,A([-.75,-.0601,-.95]),A([.75,1.5,.85]),h);V=relax(V,Q,PQ);N=grad(V,PQ)
    # 떨어진 조각 버리기
    import scipy.sparse as sp;from scipy.sparse.csgraph import connected_components as cc
    e=np.concatenate([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]]]);_,lb=cc(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(V),)*2));keep=lb==np.bincount(lb).argmax();mp=np.cumsum(keep)-1;Q=mp[Q[keep[Q[:,0]]]];V,N=V[keep],N[keep]
    flo=V[:,1]<1e-4;N[flo]=(0,-1,0)
    W=weights(V,PQ);F,SP2,tt,tail,H=marks(b,V,N,W,hc,J,PR)
    E=np.unique(np.sort(np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)]),1),axis=0);cn=np.bincount(E.ravel(),minlength=len(V))[:,None]
    F=np.clip(np.c_[F,SP2],-.2,.2)
    for _ in range(8):
        Z=np.zeros_like(F);np.add.at(Z,E[:,0],F[E[:,1]]);np.add.at(Z,E[:,1],F[E[:,0]]);F=F*.4+Z/cn*.6
    F,SP2=F[:,:4],F[:,4]
    if name in('shiba','dachs'):# 눈썹 점은 다듬기에 지워지지 않게 나중에
        q=V-hc;bx,by_,rx,ry=(.088,.062,.034,.026) if name=='shiba' else (.090,.074,.030,.024);F[:,0]=np.maximum(F[:,0],np.where(q[:,2]>0,(1-np.hypot((np.abs(q[:,0])-bx)/rx,(q[:,1]-by_)/ry))*ry,-.2))
    ao=np.ones(len(V))
    for d,w in((.03,.42),(.07,.36),(.14,.30)):ao-=w*np.clip(1-field(V+N*d,PQ)/d,0,1)
    G=np.zeros((len(V),4));G[:,0]=-.3;G[:,1]=SP2;G[:,2]=np.where(tail>.05,tt,-1);G[:,3]=np.clip(ao,0,1)
    for n,c,R,ln,r1,r2,th,inn in b['_ears']:
        if not inn:continue
        q=(V-c)@R;nl=N@R;rr=r1+(r2-r1)*np.clip(q[:,1]/ln,0,1);t=(r1*.92*(1-np.clip(q[:,1],-.02,ln)/(ln*.98))-np.abs(q[:,0]))*.85;t=np.minimum(t,(nl[:,2]-.25)*.10);t=np.minimum(t,(q[:,1]-ln*.30)*.8);ao=np.maximum(ao,.86*ss(ln*1.75,ln*1.15,np.linalg.norm(q,axis=1)));G[:,0]=np.maximum(G[:,0],np.where(np.linalg.norm(q,axis=1)<ln*1.6,t,-.3))
    g0=np.clip(G[:,0],-.12,.12)
    for _ in range(4):
        Z=np.zeros(len(V));np.add.at(Z,E[:,0],g0[E[:,1]]);np.add.at(Z,E[:,1],g0[E[:,0]]);g0=g0*.4+Z/cn[:,0]*.6
    G[:,0]=g0;G[:,3]=np.clip(ao,0,1)
    if b['ear'] in('fold','rose'):
        for s_ in('earL','earR'):G[:,3]=np.maximum(G[:,3],.72*ss(.20,.13,np.linalg.norm(V-A(J[s_]),axis=1)))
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
