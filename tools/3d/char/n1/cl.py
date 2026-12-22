"""새 몸의 옷: 몸과 같은 칸·같은 가중치를 바깥으로 띄운다"""
import pickle,types,sys,numpy as np
import nb
from nb import ss,LX
src=open('/home/claude/work/cloth2.py').read()
for a,b in(("import body2 as b2","import nb as b2"),("from body2 import O_,Rf,ZC,","ZC=0.\nfrom nb import O_,Rf,"),
  ("[.40,.455,.485]","[.475,.525,.560]"),("ss(.42,.345,y)","ss(.500,.425,y)"),("ss(.40,.33,y)*.6","ss(.475,.405,y)*.6"),("y>.32:w","y>.395:w"),("yt=.40,fl=.004","yt=.455,fl=.006"),("ss(.33,.254,y)","ss(.405,.313,y)"),("yh=.254","yh=.311"),(".083-v[2]",".0-v[2]")):
    assert src.count(a)>=1,a;src=src.replace(a,b)
i=src.index("def shirt(") if "def shirt(" in src else src.index("if __name__")
j=src.index("if __name__");src=src[:min(i,j)]
c2=types.ModuleType('c2');exec(compile(src,'c2','exec'),c2.__dict__)
def vnorm(X,Q):
    n=np.zeros_like(X);t=np.cross(X[Q[:,2]]-X[Q[:,0]],X[Q[:,3]]-X[Q[:,1]])
    for k in range(4):np.add.at(n,Q[:,k],t)
    return n/(np.linalg.norm(n,axis=1)[:,None]+1e-12)
def low(B,jw,yh,ew,eh,roll=.004,flare=0.):
    """허리(몸통 줄 jw) → 골반 → 다리(yh까지) 하의"""
    X,A,I,LR,S=B['X'],B['A'],B['I'],B['LR'],B['S'];Nn=vnorm(X,B['Q']);V=[];W=[];SS=[];id={};col=[]
    def put(v,p):id[v]=len(V);V.append(np.array(p,float));W.append(A[v]);SS.append(S[v]);return id[v]
    for j in range(jw,-1,-1):
        for v in I[j]:
            if v in id:continue
            f=1-j/jw;p=X[v]+Nn[v]*(ew+(.5*(ew+eh)-ew)*f)
            if S[v]:p[0]=0
            put(v,p)
    rows=[]
    ks=[k for k in range(len(LR)) if k==0 or X[LR[k]][:,1].mean()>yh-.002]
    prev=None
    for n,k in enumerate(ks):
        y=X[LR[k]][:,1].mean();f=ss(.25,yh,y);e=.5*(ew+eh)+(.5*(eh-ew))*f+flare*f;r=[]
        for m,v in enumerate(LR[k]):
            if v in id and k==0:r.append(id[v]);continue
            d=X[v]-[LX,X[v][1],.004];d[1]=0;l=np.linalg.norm(d);d/=l;l=l+e
            if prev is not None:l=max(l,prev[m]*(1-.004))
            p=np.array([LX,X[v][1],.004])+d*l
            if S[v]:p=X[v]+Nn[v]*e;p[0]=0
            else:p[0]=max(p[0],.0035)
            r.append(put(v,p))
        P=np.array([V[i] for i in r]);prev=np.hypot(P[:,0]-LX,P[:,2]-.004);rows.append(r)
    F=[]
    for q,t in zip(B['Q'],B['QT']):
        if t[0]=='t' and t[1]<jw:F.append([id[v] for v in q])
        if t[0]=='l' and t[1]<len(ks)-1:F.append([id[v] for v in q])
    hem=rows[-1];yb=V[hem[0]][1]
    def fold(ring,dirf,up,closed):
        L=[ring]
        for a,b in((.0022,.0012*up),(.0050,.0004*up),(.0062,-.012*up)):
            r=[]
            for i in ring:r.append(len(V));V.append(V[i]+dirf(V[i])*a-np.array([0,1.,0])*b);W.append(W[i]);SS.append(SS[i])
            L.append(r)
        for a,b in zip(L,L[1:]):
            n=len(ring)
            for m in range(n if closed else n-1):F.append([a[m],b[m],b[(m+1)%n],a[(m+1)%n]][::(1 if up>0 else -1)])
    fold(hem,lambda p:-np.array([p[0]-LX,0,p[2]])/np.hypot(p[0]-LX,p[2]),1,True)
    fold([id[v] for v in I[jw]],lambda p:-np.array([p[0],0,p[2]])/np.hypot(p[0],p[2]),-1,False)
    V=np.array(V);SS=np.array(SS);V[SS,0]=0;W=np.array(W)
    # 허리·앞 윗부분은 골반을 따른다(앉거나 뛸 때 앞단이 뿔처럼 서서 윗옷을 뚫지 않게)
    k=np.maximum(ss(.205,.310,V[:,1])*.92,.34*ss(-.03,.04,V[:,2])*(.55+.45*ss(.185,.265,V[:,1])))
    for sd in'LR':
        t=nb.IX['thigh'+sd];m=W[:,t]*k;W[:,t]-=m;W[:,0]+=m
    return dict(P=V,Q=np.array(F),A=np.array(W),S=SS)
def shoe(B,top=.088):
    X,A,I,LR=B['X'],B['A'],B['I'],B['LR'];Nn=vnorm(X,B['Q']);ks=[k for k in range(len(LR)) if k>0 and X[LR[k]][:,1].mean()<top];V=[];W=[];F=[];C=[];id={}
    white=(.93,.92,.89);sock=(.95,.95,.95)
    def add(p,w):V.append(np.array(p,float));W.append(w);return len(V)-1
    c0=np.array([.0720,0,.034]);prof=[]
    # 갑피: 발을 6~8mm 부풀린 둥근 신, 밑창은 곧은 옆면으로 1cm
    rows=[]
    for k in ks:
        y=X[LR[k]][:,1].mean()
        if y<.012:continue
        r=[]
        for v in LR[k]:
            e=.0045+.0035*ss(.075,.045,y);n=Nn[v].copy();n[1]=max(n[1],0)*.9;p=X[v]+n*e;p[0]=max(p[0],.0035);r.append(add(p,A[v]))
        rows.append(r)
    last=np.array([V[i] for i in rows[-1]]);cc=np.array([.0720,0,.032])
    def exp(P,e):d=P-cc;d[:,1]=0;l=np.linalg.norm(d,axis=1);q=P+d/l[:,None]*e;q[:,0]=np.maximum(q[:,0],.0030);return q
    # 발바닥 외곽(가장 넓은 줄)
    wid=max(rows,key=lambda r:np.ptp([V[i][2] for i in r]));W0=np.array([V[i] for i in wid]);fw=A[LR[-1]]
    n0=len(rows)
    for y,e in((.0150,.0010),(.0150,.0045),(.0125,.0058),(.0020,.0058),(-.0070,.0050),(-.0100,.0020)):
        P=exp(W0,e);P[:,1]=y;rows.append([add(p,w) for p,w in zip(P,fw)])
    for a in range(len(rows)-1):
        for m in range(36):F.append([rows[a+1][m],rows[a+1][(m+1)%36],rows[a][(m+1)%36],rows[a][m]]);C.append(white if a>=n0 else None)
    # 바닥
    base=rows[-1];P=np.array([V[i] for i in base]);ce=P.mean(0);pr=base
    for f in(.66,.33):
        r=[add(ce+(p-ce)*f,fw[0]) for p in P]
        for m in range(36):F.append([r[m],r[(m+1)%36],pr[(m+1)%36],pr[m]]);C.append(white)
        pr=r
    o=add(ce,fw[0])
    for m in range(0,36,2):F.append([o,pr[(m+2)%36],pr[(m+1)%36],pr[m]]);C.append(white)
    # 입구 안쪽 접기 + 양말
    r0=rows[0];P=np.array([V[i] for i in r0]);cx=P.mean(0)
    def inn(P,e,dy):d=P-cx;d[:,1]=0;l=np.linalg.norm(d,axis=1)[:,None];q=P-d/l*e;q[:,1]+=dy;return q
    L=[r0]
    for e,dy in((-.0005,.0030),(.0018,.0042),(.0036,.0025),(.0040,-.010)):L.append([add(p,W[i]) for p,i in zip(inn(P,e,dy),r0)])
    for a,b in zip(L,L[1:]):
        for m in range(36):F.append([a[m],a[(m+1)%36],b[(m+1)%36],b[m]]);C.append(None)
    sk=[]
    for e,dy in((.0038,-.004),(.0028,.012),(.0026,.0150),(.0045,.0155),(.0055,.006)):sk.append([add(p,W[i]) for p,i in zip(inn(P,e,dy),r0)])
    for a,b in zip(sk,sk[1:]):
        for m in range(36):F.append([a[m],a[(m+1)%36],b[(m+1)%36],b[m]]);C.append(sock)
    # 끈 세 줄: 발등 겉면에 얹은 둥근 띠
    f0=nb.F0
    for z0,hw in((.0770,.0225),(.0910,.0240),(.1050,.0225)):
        g=[]
        for i in range(9):
            t=i/8*2-1;x=.0720+hw*t;r=[]
            for j in range(5):
                a=j/4*np.pi;z=z0-.0042*np.cos(a);ys=np.linspace(.092,.02,281);v=f0(np.stack([np.full(281,x),ys,np.full(281,z)],1));k=np.nonzero(v>=0)[0][0];r.append(add([x,ys[k]+.0048+.0042*np.sin(a)*(1-.75*t**6)-.004*t**8,z],fw[0]))
            g.append(r)
        for i in range(8):
            for j in range(4):F.append([g[i][j],g[i][j+1],g[i+1][j+1],g[i+1][j]]);C.append(white)
    return dict(P=np.array(V),Q=np.array(F),A=np.array(W),S=np.zeros(len(V),bool),C=C)
def mk():
    B=pickle.load(open('B.pkl','rb'));o={}
    t=c2.top(B,11,e=.0085,eT=(.0090,.0100));o['tee']=dict(P=t['P'],Q=t['Q'],A=t['A'],S=t['S'],K=t['K'],JN=t['JN'])
    o['shorts']=low(B,4,.176,.0055,.0115,flare=.0015);o['under']=low(B,3,.240,.0030,.0045);o['shoe']=shoe(B)
    pickle.dump(o,open('C.pkl','wb'));return o
if __name__=='__main__':
    o=mk();print({k:len(v['Q'])*2 for k,v in o.items()})
    from pv import *
    ms=[body(),rigid(*hd.head()[:2]),rigid(*hd.ear())];col=dict(tee=(.35,.52,.82),shorts=(.86,.74,.56),under=(.95,.95,.95),shoe=(.35,.5,.8))
    def cm(k):x=o[k];return skinM(*nb.mirror(x['P'],x['Q'],x['A'],x['S'])[:3],col[k],True)
    A=ms+[cm('tee'),cm('shorts'),cm('shoe')];U=ms+[cm('under')];c=(0,.31,0)
    L=[(A,r,c,.33,{}) for r in(0,-45,-90,140)]+[(A,-40,(0,.33,0),.36,p) for p in(walk(1.57),walk(1.57,1,True),wave(.12),sit())]+[(A,0,(0,.35,0),.36,dict(upper_armL=Z(.9),upper_armR=Z(-.9))),(U,-45,c,.33,{}),(U,150,c,.33,{}),(A,-45,(0,.67,0),.71,{})]
    shot(None,L,4,'q.png')
