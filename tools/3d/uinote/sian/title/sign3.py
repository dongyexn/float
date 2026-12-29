# 팻말 4판: 원목·통나무만. 결을 두 겹(굵은 결+잔섬유)으로, 이 빠진 모서리·갈라진 끝·나무못·새긴 테두리, 이끼와 풀·버섯·꽃
import sys;sys.path.insert(0,'/tmp/w');sys.argv,AV=sys.argv[:1],sys.argv[1:]
exec(open('/tmp/w/sign2.py').read().split("M,T,N_,S=")[0])
def fiber(c,h,X,Y,seed,k=1.):
    s=X.shape;a=noise(*s,PX*.55,PX*.006,seed+41);b=noise(*s,PX*.22,PX*.010,seed+43);t=(a*.6+b*.4-.5)*k;return c*(1+t*.30)[...,None],h-np.clip(-t,0,1)*.35
def notch(f,W,H,seed,n):
    g=rs(seed+77);L_=[]
    for i in range(n):
        e=g.random();L_.append(((g.random()-.5)*W*.86,(H/2 if e<.5 else -H/2)*1.0,.06+.07*g.random(),.012+.016*g.random()) if 1 else (np.sign(g.random()-.5)*W/2,(g.random()-.5)*H*.5,.05+.05*g.random(),.016+.012*g.random()))
    def q(X,Y):
        d=f(X,Y)
        for a,b,rx,ry in L_:
            if abs(a)>W/2-.01:rx,ry=ry+.03,.022
            d=np.maximum(d,(1-np.hypot((X-a)/rx,(Y-b)/ry))*min(rx,ry))
        return d
    return q
def crack(c,h,X,Y,x0,y0,L_,s,seed,dark='#6e3d1b'):  # 끝에서 안으로 갈라진 금
    t=(X-x0)*s;yy=y0+.030*np.sin(t*7+seed)+.012*np.sin(t*19);w=.020*np.clip(1-t/L_,0,1)**.8;m=np.clip((w-np.abs(Y-yy))/.004,0,1)*(t>-.2)*(t<L_);m=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.0)
    return lerp(c,np.broadcast_to(hx(dark)[None,None],c.shape),m*.92),h*(1-m)
def groove(c,h,d,at,w,dark,a=.6):
    g=np.exp(-((d+at)/w)**2);l=np.exp(-((d+at+w*2.0)/(w*.8))**2);c=lerp(c,np.broadcast_to(hx(dark)[None,None],c.shape),g*a);c=lerp(c,np.broadcast_to(hx('#ffe9c0')[None,None],c.shape),l*a*.55);return c,h-g*.85
def moss(pts,seed,n,z,rx=.16,ry=.055,rz=.13,size=.036):
    g=rs(seed);V,F,C=[],[],[];o=0
    for (x,y,sc) in pts:
        k=int(n*sc);u=g.normal(size=(k,3));u/=np.linalg.norm(u,axis=1,keepdims=True);u[:,1]=np.abs(u[:,1])*np.where(g.random(k)<.8,1,-.6);p=u*np.array([rx*sc,ry*sc,rz])+np.array([x,y,z]);nn=u/np.array([rx,ry,rz]);nn/=np.linalg.norm(nn,axis=1,keepdims=True)
        v,f,c=leaves(p,nn,g,size);V.append(v);F.append(f+o);C.append(c);o+=len(v)
        a=np.linspace(0,P,9);b=np.linspace(0,2*P,18,endpoint=False);q=np.stack([np.outer(np.sin(a),np.cos(b))*rx*sc*.96,np.outer(np.cos(a),np.ones(18))*ry*sc*.96,np.outer(np.sin(a),np.sin(b))*rz*.96],-1).reshape(-1,3)+np.array([x,y,z]);i=(np.arange(8)[:,None]*18+np.arange(18)).ravel();j=(np.arange(8)[:,None]*18+(np.arange(18)+1)%18).ravel();add(q,np.stack([i,j,j+18,i+18],1),lin('#3f7a1c'),mat('leafg',.8,0,.2))
    add(np.concatenate(V),np.concatenate(F),np.concatenate(C),mat('leafg',.8,0,.2),False)
def drape(x0,x1,ytop,seed,W=9.,R=.27,z=.215,deep=.17,n=3000):  # 윗모서리를 감싸고 앞으로 늘어진 이끼. 판의 둥근 귀퉁이를 따라간다
    g=rs(seed);x=x0+(x1-x0)*g.random(n);k=np.clip(np.minimum(x-x0,x1-x)/.20,0,1)**.55
    ex=np.clip(np.abs(x)-(W/2-R),0,R*.97);yt=ytop-(R-np.sqrt(R*R-ex*ex))
    lb=.5+.5*np.sin(x*13+seed*1.7);lb2=.5+.5*np.sin(x*29+seed);dp=deep*k*(.38+.45*lb+.17*lb2);th=.050*k*(.7+.5*lb)+.008
    t=g.random(n)**.8;fr=t<.55;q=t/.55;a=(t-.55)/.45*P/2;y=np.where(fr,yt-.075-dp*(1-q),yt-.075+(.075+th)*np.sin(a));zz=np.where(fr,z+th*np.sin(q*P/2+.15),z-.075+(.075+th)*np.cos(a));back=g.random(n)<.18;zz=np.where(back,z-.10-.22*g.random(n),zz);y=np.where(back,yt+th,y)
    nn=np.where(fr[:,None],np.stack([0*x,-.25+.5*q,np.ones(n)],1),np.stack([0*x,np.sin(a),np.cos(a)],1));nn[back]=[0,1,.1];nn[:,0]+=np.cos(x*13+seed*1.7)*.35
    v,f,c=leaves(np.stack([x,y,zz],1),nn/np.linalg.norm(nn,axis=1,keepdims=True),g,.038);add(v,f,c,mat('leafg',.8,0,.2),False)
def shroom(x,y,z,s,tilt=0,cap='#e8553d'):
    def lathe(pr,col,m):
        pr=np.array(pr);b=np.linspace(0,2*P,30,endpoint=False);k=len(pr);v=np.stack([np.outer(pr[:,0],np.cos(b)),np.outer(pr[:,1],np.ones(30)),np.outer(pr[:,0],np.sin(b))],-1).reshape(-1,3);i=(np.arange(k-1)[:,None]*30+np.arange(30)).ravel();j=(np.arange(k-1)[:,None]*30+(np.arange(30)+1)%30).ravel();add(rot(v*s,.12,0,tilt)+np.array([x,y,z]),np.stack([i,j,j+30,i+30],1),lin(col),m)
    M=mat('sh',.4,0,.4);lathe([(.13,-.05),(.12,.1),(.095,.25),(.09,.42)],'#fff6e6',M);a=np.linspace(0,P/2,10);lathe([(.08,.38)]+[(.33*math.sin(P/2+q*0)*math.cos(q) if 0 else .33*math.cos(q),.40+.27*math.sin(q)) for q in a],cap,M)
    for th,ph,r in((.0,.75,.062),(-.75,.35,.05),(.8,.42,.055),(.25,.22,.038),(-.35,1.05,.04)):
        c=np.array([.33*math.cos(ph)*math.sin(th),.40+.27*math.sin(ph),.33*math.cos(ph)*math.cos(th)]);g=rs(1).normal(size=(1,3));b=np.linspace(0,2*P,16,endpoint=False);a2=np.linspace(0,P,8);q=np.stack([np.outer(np.sin(a2),np.cos(b)),np.outer(np.cos(a2),np.ones(16)),np.outer(np.sin(a2),np.sin(b))],-1).reshape(-1,3)*r*np.array([1,.8,.55])+c;i=(np.arange(7)[:,None]*16+np.arange(16)).ravel();j=(np.arange(7)[:,None]*16+(np.arange(16)+1)%16).ravel();add(rot(q*s,.12,0,tilt)+np.array([x,y,z]),np.stack([i,j,j+16,i+16],1),lin('#fff3df'),M)
def peg(x,y,z,r=.055):
    a=np.linspace(0,P/2,7);b=np.linspace(0,2*P,24,endpoint=False);pr=[(r,-.05)]+[(r*(.72+.28*math.cos(q)) if q<1.4 else 0.001,.028*math.sin(q)) for q in a];pr=np.array(pr);v=np.stack([np.outer(pr[:,0],np.cos(b)),np.outer(pr[:,0],np.sin(b)),np.outer(pr[:,1],np.ones(24))],-1).reshape(-1,3)+np.array([x,y,z]);k=len(pr);i=(np.arange(k-1)[:,None]*24+np.arange(24)).ravel();j=(np.arange(k-1)[:,None]*24+(np.arange(24)+1)%24).ravel();add(v,np.stack([i,j,j+24,i+24],1),lin('#8a5128'),mat('peg',.5,0,.4))
def orn(kind,W,H,seed,R):
    t=H/2;D=lambda a,b,sd,**k:drape(a,b,t,sd,W=W,R=R,**k)
    if kind=='main':
        D(-W/2+.05,-W/2+1.45,seed);D(W/2-.95,W/2-.06,seed+3,n=2100);shroom(-W/2+.46,t-.03,.10,.62,.10,'#ec7443');shroom(-W/2+.76,t-.01,.06,.42,-.16,'#f0b04a');sprout(-W/2+1.10,t+.09,.10,.28)
        for a,b,s,q in((W/2-.30,t-.02,.32,.3),(W/2-.57,t+.03,.23,-.5),(-W/2+1.30,t-.06,.17,.2)):card('flower',a,b,.36,s,q,g=1.05)
    if kind=='a':D(-W/2+.04,-W/2+.80,seed,n=1700);sprout(-W/2+.46,t+.07,.10,.24)
    if kind=='b':D(W/2-.72,W/2-.04,seed,n=1500);card('flower',W/2-.36,t-.03,.36,.25,.3,g=1.05)
    if kind=='c':D(W/2-.86,W/2-.05,seed,deep=.14,n=1700);shroom(W/2-.46,t-.02,.08,.46,-.10,'#ec7443')
def w1(n,W,H,seed,kind='',knots=(),pt=.12):
    reset();X,Y=plane(W,H);R=min(W,H)*.24;f0=rr(W,H,R,.014,seed);f=notch(f0,W,H,seed,6 if W>2 else 3);d=f0(X,Y);c,h=wood(X,Y,seed,'#d7934c','#efb878','#9c5a28',knots,k=9.5)
    c,h=fiber(c,h,X,Y,seed);sh=noise(*X.shape,PX*.5,PX*.25,seed+50);c=c*(1-.10*np.clip(sh-.45,0,1)*2)[...,None]
    if min(W,H)>.8:c,h=groove(c,h,d,.115,.0105,'#7d441d',.72)
    for q in((-W/2,.12*H,.34,1),(W/2,-.16*H,.42,-1),(W/2,.22*H,.22,-1))[:3 if W>2 else 1]:c,h=crack(c,h,X,Y,q[0],q[1],q[2],q[3],seed)
    e=np.exp(-(np.maximum(-d,0)/.05)**2);c=lerp(c,np.broadcast_to(hx('#a8642f')[None,None],c.shape),e*.38)
    body(f,W,H,.21,.075,0,imat('a',save(n,c,h),W,H,'#a55f2a',.58,.75,edge=(.22,.60)),s=.011)
    if W>2 and H>.8:
        for sx in(-1,1):
            for sy in(-1,):peg(sx*(W/2-.235),sy*(H/2-.235),.21,.045)
    orn(kind,W,H,seed,R);shot(n,W,H,pt=pt)
def w2(n,W,H,seed,kind='',pt=.12):
    reset();R=min(W,H)*.40;f=rr(W,H,R,.022,seed);X,Y=plane(W,H);A=lambda X,Y:np.arctan2(Y/H,X/W)*(W+H)*.95
    g=lambda X,Y:f(X,Y)+.013*np.sin(A(X,Y)*9+seed+1.5*np.sin(A(X,Y)*3.1))+.003*np.sin(A(X,Y)*21+seed)
    u=A(X,Y);bk=np.sin(u*16+2.2*np.sin(u*3.7+seed)+3*np.sin(Y*5));b=lerp(hx('#5c3419')[None,None],hx('#a06a3c')[None,None],np.clip(bk*.6+.45,0,1)*.8+.2*noise(*X.shape,PX*.05,PX*.05,seed));body(g,W,H,.17,.10,-.02,imat('b',save(n+'k',b,np.clip(bk*.5+.5,0,1)),W,H,'#6b3f21',.88,1.,edge=(.02,.25)),s=.011)
    dd=f(X,Y);q=-dd+.016*np.sin(X*3+seed)+.013*np.sin(Y*5+X)+.006*np.sin(u*7);c,h=wood(X,Y,seed,'#ebc285','#f9dcab','#b87c43',(),k=19.,rings=q);c,h=fiber(c,h,X,Y,seed,.55)
    m=np.clip((-dd-(.21 if min(W,H)>.8 else .16))*9,0,1);c=lerp(c,np.broadcast_to(hx('#f6d7a4')[None,None],c.shape),m*.88);h=h*(1-m*.8)+m*.8
    r=rs(seed+9)  # 나이테를 가로지르는 갈라진 금
    if min(W,H)>.8:
        for q0 in((-W/2+.09,-.10*H,.36,1),(W/2-.09,.14*H,.40,-1),(W/2-.09,-.22*H,.22,-1))[:3 if W>2 else 1]:c,h=crack(c,h,X,Y,*q0,seed,'#8a5628')
    e=np.exp(-(np.maximum(-dd-.085,0)/.035)**2);c=lerp(c,np.broadcast_to(hx('#b67a40')[None,None],c.shape),e*.55)
    inn=lambda X,Y:f(X,Y)+.085;body(inn,W,H,.215,.045,-.01,imat('c',save(n+'f',c,h),W,H,'#c98f50',.55,.6),s=.011);orn(kind,W,H,seed,R);shot(n,W,H,pt=pt)
M,T,N_,S=(4.3,1.12),(1.36,1.24),(2.7,.66),(.92,.92);PM,PT=.46,.34
J={'1m':lambda:w1('1m',*M,3,'main',((1.62,-.22,.05),),PM),'1a':lambda:w1('1a',*T,8,'a',(),PT),'1b':lambda:w1('1b',*T,15,'b',(),PT),'1c':lambda:w1('1c',*T,29,'c',(),PT),'1s':lambda:w1('1s',*S,33),
'2m':lambda:w2('2m',*M,3,'main',PM),'2a':lambda:w2('2a',*T,8,'a',PT),'2b':lambda:w2('2b',*T,15,'b',PT),'2c':lambda:w2('2c',*T,29,'c',PT),'2s':lambda:w2('2s',*S,33)}
for a in AV:J[a]()
