"""새 치비 몸(N1): 치수에서 바로 빚은 겉면 + 사각 격자 + 가중치. 몸통·목·다리 축은 모두 z=0"""
import sys,numpy as np
sys.path.insert(0,'/home/claude/work')
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator as PC
from body2 import Field,ss,s5,rcone,smin
import json
CFG=dict()
# ================= 치수 (키 1.35, 머리 .70 → 1.93등신)
yk=      [.262,.286,.311,.337,.366,.398,.430,.462,.495,.525,.548,.566,.585,.61 ,.70]   # 허리를 2.5cm 줄여 다리가 길어 보이게
A_=PC(yk,[0.1090,0.1175,0.1215,0.1230,0.1232,0.1230,0.1226,0.1210,0.1125,0.0965,0.0790,0.0640,0.0535,0.0465,0.0455])   # 겨드랑이~골반 일자
ZF=PC(yk,[0.0700,0.0830,0.0900,0.0940,0.0960,0.0965,0.0960,0.0940,0.0880,0.0785,0.0690,0.0600,0.0510,0.0450,0.0440])
ZB=PC(yk,[-0.0660,-0.0775,-0.0840,-0.0870,-0.0880,-0.0885,-0.0890,-0.0890,-0.0865,-0.0790,-0.0690,-0.0600,-0.0510,-0.0455,-0.0440])
NN=PC(yk,[2.35,2.35,2.35,2.35,2.35,2.3,2.3,2.25,2.2,2.15,2.1,2.,2.,2.,2.])
def Rf(y,th):
    a=A_(y);s,c=np.abs(np.sin(th)),np.cos(th);d=np.where(c>=0,ZF(y),-ZB(y));n=NN(y);return ((s/a)**n+(np.abs(c)/d)**n)**(-1/n)
def torso(p):
    y=p[...,1];th=np.arctan2(p[...,0],p[...,2]);r=np.hypot(p[...,0],p[...,2]);yy=np.clip(y,.262,.70);R=Rf(yy,th);g=(Rf(np.clip(yy+.004,.262,.70),th)-Rf(np.clip(yy-.004,.262,.70),th))/.008
    return np.maximum((r-R)/np.sqrt(1+g*g),.273-y)
AX0=np.array([.1130,.4870,0.]);YK0=np.array([.028,.516,-.002]);YK1=np.array([.0990,.4860,0.]);YR0,YR1,ARR=.033,.0410,.0430;FX=.0720;AD=np.array([.625,-.781,0.]);AD/=np.linalg.norm(AD);TH=.234;HC=AX0+AD*TH;HR=.0745;RW=.0425;TW=TH-np.sqrt(HR**2-RW**2)
LX=.0630
def limb(q):   # 다리: 허벅지에서 발목으로 가늘어지는 기둥
    return rcone(q*[1,1,.90],[.0615,.287,.006*.9],[.0650,.070,.003*.9],.0605,.0520)
def foot(q):   # 발: 앞이 넓고 둥근 콩
    c=np.array([FX,.036,.034]);d=q-c;w=.0635+.004*np.clip(d[...,2]/.08,-1,1);h=np.where(d[...,1]>0,.047-.010*ss(-.01,.09,d[...,2]),.040);l=np.where(d[...,2]>0,.104,.091)
    e=(np.abs(d[...,0]/w)**2.5+np.abs(d[...,1]/h)**2.5+np.abs(d[...,2]/l)**2.5)**(1/2.5);return np.maximum((e-1)*.045,-q[...,1])
def body_f(p):
    q=p.copy();q[...,0]=np.abs(q[...,0]);t=torso(q)
    yoke=rcone(q,YK0,YK1,YR0,YR1)
    arm=rcone(q,AX0,HC,ARR,RW)
    L=smin(limb(q),foot(q),.035);L=np.where(p[...,0]<-.02,1,L)
    up=smin(smin(t,yoke,.045),arm,.022);return smin(up,L,.045)
nh=28;I0,I1,J0=11,17,8;NR=24;NFAN=10

F0=Field(body_f,(-.05,-.03,-.14),(.35,.72,.16),.0025,.0042)
def crease():   # 팔과 몸통이 만나는 가장 깊은 틈(정면 단면)을 찾아 부채의 축으로 쓴다
    best=(0,0);ys=np.linspace(.34,.50,641)
    for x in np.linspace(.105,.170,131):
        o=F0(np.stack([np.full_like(ys,x),ys,0*ys],1))<=0;k=np.nonzero(o[:-1]&~o[1:])[0]   # 빈틈의 천장(팔 밑면)
        if len(k) and ys[k[-1]]>best[1]:best=(x,ys[k[-1]])
    return best
_c=crease();O_=np.array([_c[0],_c[1]+.0012,0.]);print('crease',O_.round(4))
PH0=np.array([.968,.25,0]);PH0/=np.linalg.norm(PH0);PH1=AD
RO=(lambda w:abs(w[0]*AD[1]-w[1]*AD[0]))(O_-AX0);TS=[.012,.024,.037,.050,.063];_ys=np.linspace(.45,.60,601);YT=_ys[np.nonzero(F0(np.stack([np.full(601,.103),_ys,0*_ys],1))>0)[0][-1]];HOLE=(YT-.004-O_[1])/2;print('shoulder top',YT.round(4))
Y0=.273;LEGY=np.r_[np.linspace(.256,.107,9),.094,.084,.075,.066,.058,.050,.042,.034,.027,.020,.0135,.008,.0035]
def build():
    F=F0;FF=F;V=[];Q=[];QT=[]
    add=lambda p:(V.append(np.array(p,float)),len(V)-1)[1]
    def ringplane(c,n,ang,r1=.12):
        e1=np.array([0,0,1.]);e1-=n*(e1@n);e1/=np.linalg.norm(e1);e2=np.cross(n,e1);return F.cast(c,np.cos(ang)[:,None]*e1+np.sin(ang)[:,None]*e2,.004,r1,first=True)
    a0=np.arctan2(PH0[1],PH0[0]);a1=np.arctan2(PH1[1],PH1[0]);AR=[];cs=[];ang=np.deg2rad(45)+np.arange(NR)*2*np.pi/NR
    for k in range(NFAN+1):
        f=k/NFAN;a=a0+(a1-a0)*f;n=np.array([np.cos(a),np.sin(a),0]);up=np.array([-np.sin(a),np.cos(a),0]);c=O_+up*(HOLE*(1-f)**1.2+RO*(1-(1-f)**1.2));cs.append(c);r_=ringplane(c,n,ang,.10);h_=np.minimum((r_-O_)@up,0) if k else np.zeros(NR);AR.append(r_-h_[:,None]*up)
    tE=(cs[-1]-AX0)@AD
    for t in TS:
        if tE+t>TW-.006:break
        c=AX0+AD*(tE+t);cs.append(c);AR.append(ringplane(c,AD,ang,.06))
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(cs,axis=0),axis=1))];print('fan end',round(tE,4),'wrist',round(TW,4),'n',len(cs),L.round(3))
    yj=O_[1]+.014;ys=np.r_[np.linspace(Y0,yj,J0,endpoint=False),np.linspace(yj,O_[1]+2*HOLE-.014,7)];th=np.linspace(0,np.pi,nh+1)
    def ring(y):
        t=np.linspace(0,np.pi,241);p=np.array([0,y,0])+np.stack([np.sin(t),0*t,np.cos(t)],1)*Rf(np.full_like(t,y),t)[:,None];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];u=np.linspace(0,s[-1],nh+1);return np.stack([np.interp(u,s,p[:,k]) for k in range(3)],1)
    G=[[add(q) for q in ring(y)] for y in ys]
    pn=np.array([0,1,.14]);pn/=np.linalg.norm(pn);NC=np.array([0,.553,0.]);e1=np.array([0,-pn[2],pn[1]]);NL=F.cast(NC,np.sin(th)[:,None]*np.array([1,0,0])+np.cos(th)[:,None]*e1,.02,.13,first=True)
    top=np.array([V[i] for i in G[-1]])
    for f in(.36,.70):
        m=top*(1-f)+NL*f;C=np.array([0,.45,0]);d=m-C;d/=np.linalg.norm(d,axis=1)[:,None];G.append([add(q) for q in F.cast(C,d,.03,.22,first=True)])
    JN=len(G);G.append([add(q) for q in NL])
    for y in(.572,.592,.605,.620):G.append([add(q) for q in F.cast(np.array([0,y,0]),np.stack([np.sin(th),0*th,np.cos(th)],1),.01,.12,first=True)])
    I=np.array(G);hole={(j,i) for j in range(J0,J0+6) for i in range(I0,I1)}
    def quad(q,t):Q.append(q);QT.append(t)
    for j in range(len(G)-1):
        for i in range(nh):
            if (j,i) not in hole:quad([I[j,i],I[j,i+1],I[j+1,i+1],I[j+1,i]],('t',j,i))
    for j in range(J0+1,J0+6):
        for i in range(I0+1,I1):V[I[j,i]]=None
    per=[I[J0,i] for i in range(I0,I1)]+[I[j,I1] for j in range(J0,J0+6)]+[I[J0+6,i] for i in range(I1,I0,-1)]+[I[j,I0] for j in range(J0+6,J0,-1)]
    for m,i in enumerate(per):V[i]=AR[0][m]
    rows=[per]+[[add(p) for p in r] for r in AR[1:]]
    e1=np.array([0,0,1.]);e2=np.cross(AD,e1);dr=np.cos(ang)[:,None]*e1+np.sin(ang)[:,None]*e2
    rw=np.linalg.norm(AR[-1]-cs[-1],axis=1).mean();ph0=np.arcsin(min(1,rw/HR));HND=[]
    for k,ph in enumerate([ph0+.10]+list(np.linspace(ph0+.30,np.pi*.80,7))):
        r=[add(HC+HR*(-AD*np.cos(ph)*(1.00 if np.cos(ph)<0 else 1)+dr[m]*np.sin(ph))) for m in range(NR)];HND+=r;rows.append(r)
    for a,(A,B) in enumerate(zip(rows,rows[1:])):
        for m in range(NR):quad([A[m],A[(m+1)%NR],B[(m+1)%NR],B[m]],('a',a,m))
    cap=np.zeros((7,7),int);last=rows[-1]
    for i in range(6):cap[0,i]=last[i];cap[i,6]=last[6+i];cap[6,6-i]=last[12+i];cap[6-i,0]=last[18+i]
    cv=lambda i,j:V[cap[i,j]]
    for i in range(1,6):
        for j in range(1,6):
            s,t=j/6,i/6;q=(1-s)*cv(i,0)+s*cv(i,6)+(1-t)*cv(0,j)+t*cv(6,j)-((1-s)*(1-t)*cv(0,0)+s*(1-t)*cv(0,6)+(1-s)*t*cv(6,0)+s*t*cv(6,6));u=q-HC;al=u@AD;u2=u-AD*al;u=u2+AD*al/1.00;u/=np.linalg.norm(u);u=u-AD*(u@AD)+AD*(u@AD)*1.00;cap[i,j]=add(HC+u*HR);HND.append(cap[i,j])
    for a in range(6):
        for b in range(6):quad([cap[a,b],cap[a,b+1],cap[a+1,b+1],cap[a+1,b]],('h',a,b))
    b=I[0];fz,bz=V[b[0]],V[b[-1]];cr=[]
    for k in range(1,8):f=k/8;q=bz*(1-f)+fz*f;cr.append(add([0,Y0-.014*np.sin(np.pi*f),q[2]]))
    lr=list(b)+cr;LL=np.array([V[i] for i in lr]);la=np.unwrap(np.arctan2(LL[:,0]-LX,LL[:,2]));sg=np.sign(la[-1]-la[0]);u0=(la-sg*np.arange(36)*2*np.pi/36).mean();la=u0+sg*np.arange(36)*2*np.pi/36;ld=np.stack([np.sin(la),0*la,np.cos(la)],1);prev=lr;LR=[lr];LG=0
    for y in LEGY:
        f=ss(.095,.045,y);p=F.cast(np.array([LX+(FX-LX)*f,y,.004+.030*f]),ld,.005,.15,first=True);p[:,0]=np.maximum(p[:,0],.0025);r=[add(q) for q in p]
        for A in range(36):quad([r[A],r[(A+1)%36],prev[(A+1)%36],prev[A]],('l',LG,A))
        prev=r;LR.append(r);LG+=1
    n1,n2=8,10;cap=np.zeros((9,11),int);off=int(np.argmax([V[i][2] for i in prev]))-4;Lp=[prev[(i+off)%36] for i in range(36)]
    for i in range(n1):cap[i,0]=Lp[i];cap[n1-i,n2]=Lp[n1+n2+i]
    for j in range(n2):cap[n1,j]=Lp[n1+j];cap[0,n2-j]=Lp[2*n1+n2+j]
    for i in range(1,n1):
        for j in range(1,n2):
            s,t=j/n2,i/n1;q=(1-s)*V[cap[i,0]]+s*V[cap[i,n2]]+(1-t)*V[cap[0,j]]+t*V[cap[n1,j]]-((1-s)*(1-t)*V[cap[0,0]]+s*(1-t)*V[cap[0,n2]]+(1-s)*t*V[cap[n1,0]]+s*t*V[cap[n1,n2]]);q[1]=0;cap[i,j]=add(q)
    e=[V[cap[4,5]],V[cap[4,6]],V[cap[5,6]]];fl=np.cross(e[1]-e[0],e[2]-e[1])[1]>0
    for a in range(n1):
        for b_ in range(n2):q=[cap[a,b_],cap[a,b_+1],cap[a+1,b_+1],cap[a+1,b_]];quad(q[::-1] if fl else q,('s',a,b_))
    keep=[i for i,v in enumerate(V) if v is not None];mp={k:n for n,k in enumerate(keep)};X=np.array([V[i] for i in keep]);q=np.array([[mp[i] for i in f] for f in Q]);I=np.array([[mp.get(i,-1) for i in r] for r in I]);rows=[[mp[i] for i in r] for r in rows];HND=[mp[i] for i in HND];LR=[[mp[i] for i in r] for r in LR]
    n=len(X);cnt={}
    for f in q:
        for k in range(4):e=(min(f[k],f[(k+1)%4]),max(f[k],f[(k+1)%4]));cnt[e]=cnt.get(e,0)+1
    E=np.array(sorted(cnt));bd={i for e,c in cnt.items() if c==1 for i in e};S_=np.zeros(n,bool);S_[list(bd)]=True;S_&=np.abs(X[:,0])<.02
    fix=np.zeros(n,bool);fix[I[-1]]=1;fix[I[JN]]=1;fix[HND]=1
    for r in rows:fix[r]=1
    wa=np.where(S_[E[:,0]]&~S_[E[:,1]],2.,1.);wb=np.where(S_[E[:,1]]&~S_[E[:,0]],2.,1.);LRi=np.array(LR[1:])
    for it in range(260):
        S=np.zeros_like(X);C=np.zeros(n);np.add.at(S,E[:,0],X[E[:,1]]*wa[:,None]);np.add.at(C,E[:,0],wa);np.add.at(S,E[:,1],X[E[:,0]]*wb[:,None]);np.add.at(C,E[:,1],wb)
        d=S/C[:,None]-X;d[S_,0]=0;d[fix]=0;g=F.grad(X);g/=np.linalg.norm(g,axis=1)[:,None]+1e-9;d-=(d*g).sum(1)[:,None]*g;X=X+.5*d;Y=F.proj(X,2);Y[fix]=X[fix];X=Y;X[S_,0]=0;X[:,0]=np.maximum(X[:,0],0)
        for j in range(J0-1):X[I[j],1]=.7*X[I[j],1]+.3*ys[j]
        X[LRi[:9],1]=.7*X[LRi[:9],1]+.3*LEGY[:9,None]
    Y=F.proj(X,3);Y[fix]=X[fix];X=Y;X[S_,0]=0
    for j in range(J0+1):   # 겨드랑이 밑 옆구리: 팔과 이어지며 부푼 살을 빼고 몸통 겉면 그대로(팔을 들었을 때 혹으로 남지 않게)
        for i in range(nh+1):
            v=I[j,i];p=X[v];
            if v<0 or p[1]<.30 or p[0]<.05:continue
            t=np.arctan2(p[0],p[2]);r=Rf(np.array([p[1]]),np.array([t]))[0]-.0006;w=ss(.05,.09,p[0])*ss(.30,.34,p[1])*(1 if j<J0 else .75);l=np.hypot(p[0],p[2]);l2=l*(1-w)+min(l,r)*w;X[v]=[np.sin(t)*l2,p[1],np.cos(t)*l2]
    so=[mp[i] for r in cap[1:-1,1:-1] for i in r];X[so,1]=0
    return dict(X=X,Q=q,QT=QT,S=S_,I=I,rows=rows,L=L,cs=np.array(cs),JN=JN,HND=np.array(HND),E=E,F=F,tE=tE,LR=np.array(LR))
# ================= 뼈
BN=['hips','spine','chest','neck','head','shoulderL','upper_armL','forearmL','handL','shoulderR','upper_armR','forearmR','handR','thighL','shinL','footL','thighR','shinR','footR','pitL','pitR','delL','delR']
BP=[-1,0,1,2,3,2,5,6,7,2,9,10,11,0,13,14,0,16,17,2,2,2,2]
GJ=AX0+np.array([.004,-.007,0]);EL=AX0+AD*.118;WR=AX0+AD*TW
BOh={'hips':[0,.300,0],'spine':[0,.362,0],'chest':[0,.435,0],'neck':[0,.565,0],'head':[0,.612,0],'shoulderL':[.032,.515,0],'upper_armL':GJ,'forearmL':EL,'handL':WR,'thighL':[.0575,.283,.004],'shinL':[.0600,.172,.004],'footL':[.0620,.066,.002],'pitL':[O_[0]-.004,O_[1]+.014,0],'delL':[.135,.498,0]}
def bones():
    o=[]
    for n in BN:
        if n in BOh:o.append(np.array(BOh[n],float))
        else:o.append(np.array(BOh[n[:-1]+'L'],float)*[-1,1,1])
    return np.array(o)
BO=bones();IX={n:i for i,n in enumerate(BN)};NB=len(BN)
UPV=np.array([-AD[1],AD[0],0])
DELD=np.array([.15,.9887,0]);DELA=.115;PITD=np.array([-.60,.80,0]);PITA=.12;PK0=.18
ARMW=lambda u:.05+.95*ss(-.05,1.32,u)
import prev
prev.BO=BO;prev.BPa=BP;prev.BN=BN;prev.AD0=AD;prev.AUTO=True;prev.DELA=DELA
import hd;prev.HB=(GJ,EL,HC,np.array([0,hd.Y0+.44*hd.H,hd.ZO-.02]),np.array([.445*hd.H,.44*hd.H,.49*hd.H])+HR+.004)
prev.L.ras.argtypes=prev.L.ras.argtypes
def pack4(A):
    ix=np.argsort(-A,1)[:,:4];w=np.take_along_axis(A,ix,1);return ix,w/w.sum(1)[:,None]
def defo(X,A,pose):
    J,W=pack4(A);Q,Tt=prev.pose_mats(pose,0);return prev.skin(X,np.zeros_like(X)+[0,1,0],J,W,Q,Tt)[0]
from corr2 import herm
PM=1.35
def need(B,A,a,K1):
    X=B['X'];P=defo(X,A,dict(upper_armL=prev.Z(a)));R=[]
    for k in range(K1+1):r=np.array(B['rows'][k]);s=X[r]@UPV;R.append((r[np.argmax(s)],r[np.argmin(s)]))
    an=np.arctan2(AD[1],AD[0])+a;ad=np.array([np.cos(an),np.sin(an),0]);o=[]
    for e,m0 in enumerate((np.array([1.,.10+.42*a,0]),np.array([.12,1.,0]))):
        q=np.array([P[x[e]] for x in R]);m0=m0/np.linalg.norm(m0);d=np.linalg.norm(q[K1]-q[0]);H=herm(q[0],m0*d*(1.0 if e==0 else PM),q[K1],ad*d*(.55 if e==0 else 1),np.linspace(0,1,200));o.append(np.array([H[np.argmin(((H-x)**2).sum(1))]-x for x in q]))
    return o
def weights(B):
    X=B['X'];n=len(X);A=np.zeros((n,NB));y=X[:,1];E=B['E'];b=IX
    # 몸통 세로: 골반→척추→가슴→목→머리
    h1=ss(.308,.380,y);h2=ss(.375,.470,y);h3=ss(.555,.590,y);h4=ss(.615,.650,y);A[:,b['hips']]=1-h1;A[:,b['spine']]=h1*(1-h2);A[:,b['chest']]=h1*h2*(1-h3);A[:,b['neck']]=h3*(1-h4);A[:,b['head']]=h4
    # 다리: 골반 둥근 띠에서 허벅지로, 무릎·발목은 넓게
    lt=ss(.327,.230,y+.10*np.maximum(0,.045-X[:,0]));A*=(1-lt)[:,None];kn=ss(.204,.138,y);zf=.9*np.clip(X[:,2]-.045,0,.05);an=ss(.085+zf,.050+zf,y);A[:,b['thighL']]+=lt*(1-kn);A[:,b['shinL']]+=lt*kn*(1-an);A[:,b['footL']]+=lt*kn*an
    mid=np.clip(1-X[:,0]/.012,0,1)*(y>.20);hf=.5*mid*lt;A[:,b['thighR']]+=hf*(1-kn);A[:,b['thighL']]-=hf*(1-kn)
    sh=.7*ss(.072,.125,X[:,0])*ss(.45,.51,y)*(1-ss(.555,.580,y));A*=(1-sh)[:,None];A[:,b['shoulderL']]+=sh
    L=B['L'];wA=np.zeros(n);wF=np.zeros(n);wH=np.zeros(n);lt_=lambda t:L[NFAN]+(t-B['tE'])
    for k,r in enumerate(B['rows']):
        if k<len(L):l=L[k];wA[r]=ARMW(l/L[NFAN]);wF[r]=ss(lt_(.118)-.036,lt_(.118)+.032,l);wH[r]=ss(lt_(TW)-.010,lt_(TW)+.010,l)
        else:wA[r]=wF[r]=wH[r]=1
    wA[B['HND']]=wF[B['HND']]=wH[B['HND']]=1
    s=np.zeros(n);p=B['rows'][0];s[p]=ARMW(0);arm=np.zeros(n,bool)
    for r in B['rows'][1:]:arm[r]=1
    arm[B['HND']]=1
    for _ in range(6):
        S=s.copy();C=np.ones(n);np.add.at(S,E[:,0],s[E[:,1]]);np.add.at(S,E[:,1],s[E[:,0]]);np.add.at(C,E[:,0],1);np.add.at(C,E[:,1],1);t=S/C;t[p]=ARMW(0);t[arm]=0;s=t
    wA=np.maximum(wA,s);A*=(1-wA)[:,None];A[:,b['upper_armL']]+=wA*(1-wF);A[:,b['forearmL']]+=wA*wF*(1-wH);A[:,b['handL']]+=wA*wF*wH
    K1=min(12,len(L)-1);TP=[];BT=[]
    for a,k in((.5,.367),(.9,.674),(1.3,.926)):o=need(B,A,a,K1);TP.append(o[0]@DELD/k/DELA);BT.append(o[1]@PITD/k/PITA)
    TP=np.clip(np.mean(TP,0),0,1);BT=np.clip(np.mean(BT,0),0,1);sm3=lambda v:np.convolve(np.pad(v,1),[.25,.5,.25],'valid');TP=sm3(TP);BT=sm3(BT);TP+=.17*np.exp(-((np.arange(len(TP))-8.8)/2.)**2);TP[0]=0;BT[:5]=np.maximum(BT[:5],PK0);print('del',TP.round(2),'pit',BT.round(2))
    ar=[b['upper_armL'],b['forearmL'],b['handL']];pt,dl=b['pitL'],b['delL']
    for k,r in enumerate(B['rows'][:len(TP)]):
        r=np.array(r);q=X[r];v=q-q.mean(0);v/=np.linalg.norm(v,axis=1)[:,None];c_=v@UPV;wd=TP[k]*((1+c_)/2)**1.5;wp=BT[k]*((1-c_)/2)**1.5;w=wd+wp;K=A[r].copy();non=1-K[:,ar].sum(1);tk=np.minimum(w,non*.9);rest=w-tk;f=np.ones_like(K)*((non-tk)/np.maximum(non,1e-9))[:,None];f[:,ar]=(1-rest/np.maximum(1-non,1e-9))[:,None];A[r]=K*f;A[r,pt]+=wp;A[r,dl]+=wd
    p0=np.array(B['rows'][0]);c=X[p0][np.argmin(X[p0]@UPV)];d=np.linalg.norm((X-c)/[.026,.028,.032],axis=1);w=PK0*np.exp(-d**2);w[np.unique(np.concatenate(B['rows']))]=0;w[y>.48]=0;t_=A[:,1]+A[:,2]+1e-9;f=np.minimum(w,t_-1e-9);A1=A[:,1].copy();A[:,1]-=f*A1/t_;A[:,2]-=f*A[:,2]/t_;A[:,pt]+=f
    for r in B['rows'][:len(TP)]:A[r,2]+=A[r,0]+A[r,1]+A[r,3];A[r,0]=A[r,1]=A[r,3]=0
    return np.maximum(A,0)
SW=[(b,b[:-1]+'R') for b in BN if b[-1]=='L']
def mirror(X,Q,A,S):
    n=len(X);mir=np.arange(n);nx=n
    for i in range(n):
        if not S[i]:mir[i]=nx;nx+=1
    f=~S;XF=np.concatenate([X,X[f]*[-1,1,1]]);sw=list(range(NB))
    for a,c in SW:sw[IX[a]],sw[IX[c]]=IX[c],IX[a]
    AF=np.concatenate([A,A[f][:,sw]]);AF[:n][S]=(A[S]+A[S][:,sw])/2;Q=np.asarray(Q);return XF,np.concatenate([Q,mir[Q][:,::-1]]),AF,mir
if __name__=='__main__':
    import pickle,time;t=time.time();B=build();B['A']=weights(B);import solve;B['A']=solve.solve(B);print('half',len(B['X']),len(B['Q']),round(time.time()-t,1));B.pop('F');pickle.dump(B,open('B.pkl','wb'))
