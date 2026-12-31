"""앞치마(2026-12-31): 상의·바지 위에 걸치는 천. 상의 두께마다(티·셔츠/오버/니트) 그 겉면에 맞춰 짓고, 치마 위의 아랫자락·주머니는 char.js가 치마 천 격자에서 만든다(apSk).
   조각: 가슴판, 아랫판(바지용), 목끈, 허리끈, 리본, 주머니. 결과: n1game.json의 tie['앞치마|종류/조각']. 실행: python3 apron.py (onep.py 뒤). 모두 사각형"""
import numpy as np,json,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import onep as O,beads as B
from onep import *
from pants import FIT
WY=.3720;HEM=.1750
# 게임이 실제로 그리는 옷(체형 보정·넣어 입기까지 거친 자리): 원본 티로 재면 가슴에서 1~2cm 뜬다. 보기 페이지에서 떠 둔 것(apron_tops.npz: 종류/조각/값)
Z_=np.load(os.path.dirname(os.path.abspath(__file__))+'/apron_tops.npz')
def worn(k,c='티'):
    q={x:Z_['%s/%s/%s'%(k,c,x)] for x in 'pnijwg' if '%s/%s/%s'%(k,c,x) in Z_};T=Tee({x:q[x].astype(float if x in 'pnw' else int).tolist() for x in 'pnijw'});T.g=q.get('g',np.zeros(len(T.P))).astype(float);return full(T)
def cover(k):T=worn(k);return T,body(T)
def body(T):   # 소매 표가 없는 옷: 팔 뼈 몫으로 가른다
    aw=np.zeros(len(T.P));np.add.at(aw,np.arange(len(T.P)).repeat(4),(T.W*np.isin(T.J,[5,6,7,8,9,10,11,12,23,24,25,26])).ravel());I=T.I[~((aw[T.I].mean(1)>.4)&(np.abs(T.P[T.I][:,:,0]).mean(1)>.10))];u,v=np.unique(I,return_inverse=True);S_=Tee(dict(p=T.P[u].ravel(),n=T.N[u].ravel(),i=v.reshape(-1),j=T.J[u].ravel(),w=T.W[u].ravel()));S_.g=T.g[u];return full(S_)
F=FIT['jeans'];gg=lambda a,u:a[0]+(a[1]-a[0])*u+a[2]*4*u*(1-u)
def legs(th,y):   # 바지 윤곽(두 다리를 한 통으로)
    u=(.36-min(y,.36))/.28;hx,f,b=[float(gg(F[q],u)) for q in('x','f','b')];zc,d=(f+b)/2,(f-b)/2;s,c=np.sin(th),np.cos(th);r=(np.abs(s/hx)**2.55+np.abs(c/d)**2.55)**(-1/2.55);return np.array([r*s,y,zc+r*c])
def make(k):
    WY,BH=(.3780,.0100) if k=='넣' else (.3720,.0070)   # 넣어 입으면 바지 벨트를 덮는다
    T,TB=cover(k);R={};OV=lambda y:0*np.asarray(y);n2=lambda G:un(np.stack([G[...,0],0*G[...,0],G[...,2]-.097],-1))
    lo_=TB.P[:,1].min() if k!='넣' else .3600;TK=lambda y:0.;W0=np.zeros(27)
    wf=lambda x:TB.wt(x)*(1-TK(x[1]))+W0*TK(x[1])
    def cs(th,y):   # 그 높이·방향의 몸통 겉면(밑단 아래는 밑단 두께를 이어 늘어뜨린다)
        for d in(0,.013,-.013,.03,-.03,.06,-.06):
            q=cast(TB,np.array([[0,max(y,lo_+.004),ZC]]),np.array([[np.sin(th+d),0,np.cos(th+d)]]))[0]
            if q[0]==q[0]:break
        if k=='넣' and y<.395:   # 바지 벨트와 고리 두께
            l=legs(th,.36);r=max(np.hypot(q[0],q[2]-ZC),np.hypot(l[0],l[2]-ZC)+.0042);q=np.array([np.sin(th)*r,q[1],ZC+np.cos(th)*r])
        return q
    # 가슴판: 줄마다 반폭(각)
    ys=np.linspace(.5500,WY-.004,26);xw=lambda y:float(np.interp(y,[.36,.395,.420,.450,.480,.520,.56],[.150,.143,.120,.088,.066,.057,.055]));G=[];N=[]
    for y in ys:
        th=np.linspace(-1,1,31);o=np.array([cs(t,y) for t in np.linspace(-1.75,1.75,71)]);q=[];g_=~np.isnan(o[:,0])
        for c in range(3):o[:,c]=np.interp(np.arange(71),np.nonzero(g_)[0],o[g_,c])   # 소매를 뗀 구멍
        for _ in range(3):o[1:-1]=(o[:-2]+2*o[1:-1]+o[2:])/4
        a=np.arctan2(o[:,0],o[:,2]-ZC)
        if y>=.450:e=float(np.interp(xw(y),np.maximum.accumulate(o[35:,0]),a[35:]));e45=e
        else:e=e45+(1.50-e45)*float(np.clip((.450-y)/.062,0,1))**1.25   # 허리로 내려가며 옆구리까지 둥글게 벌어진다
        G.append(np.stack([np.interp(th*e,a,o[:,c]) for c in range(3)],1))
    G=np.array(G)
    for _ in range(4):G[1:-1]=(G[:-2]+2*G[1:-1]+G[2:])/4
    for r in G:   # 고르게 편 뒤 겉면 밑으로 들어간 데를 도로 민다
        for i,x in enumerate(r):
            q,n=TB.near(x);n=n*np.sign(n@(x-[0,x[1],ZC])+1e-9);r[i]=x+n*max(0,.0004-(x-q)@n)
    N=np.array([[TB.near(x)[1] for x in r] for r in G])
    for _ in range(5):N[1:-1]=(N[:-2]+2*N[1:-1]+N[2:])/4;N[:,1:-1]=(N[:,:-2]+2*N[:,1:-1]+N[:,2:])/4
    N=un(N);wt=lambda P:[wf(x) for x in P.reshape(-1,3)];R['가슴판']=out(join([sheet(G+N*(.0022+OV(G[...,1]))[...,None],N,wt(G),.0026)]),TB)
    # 아랫판: 허리에서 곧게 늘어지며 조금 퍼진다. 밑 모서리는 둥글다
    RT,RB_,_,_=O.robeT();RB_=stitch(RB_);vs=np.linspace(0,1,24);L=[];W=[];th=np.linspace(-1,1,45)
    top=np.array([cs(t*1.62,WY) for t in th])
    for _ in range(4):top[1:-1]=(top[:-2]+2*top[1:-1]+top[2:])/4
    rt=np.hypot(top[:,0],top[:,2]-ZC);hem=np.array([cs(t*1.62,lo_+.006) for t in th]);rh=np.hypot(hem[:,0],hem[:,2]-ZC)
    for _ in range(4):rh[1:-1]=(rh[:-2]+2*rh[1:-1]+rh[2:])/4
    for v in vs:
        y=WY+.004-(WY+.004-HEM)*v;r=[]
        for i,t in enumerate(th):
            yy=y+(.022*max(0,(abs(t)-.80)/.20)**2.2)*v;a=t*(1.62-.10*v);p=legs(a,min(yy,.36));l=np.hypot(p[0],p[2]-ZC);e_=sm(.86,1.,abs(t));b=rt[i]+(max(rt[i],rh[i])-rt[i])*min(1,max(0,(WY-yy)/(WY-lo_-.006)))*e_ if yy>.30 else 0;q=max(l+.0060+.0150*v**.65,b+.0024);r.append([np.sin(a)*q,yy,ZC+np.cos(a)*q])
        L.append(r)
    G=np.array(L)
    for _ in range(5):G[1:-1]=(G[:-2]+2*G[1:-1]+G[2:])/4;G[:,1:-1]=(G[:,:-2]+2*G[:,1:-1]+G[:,2:])/4
    N=n2(G);w=[]
    for x in G.reshape(-1,3):
        s=sm(WY-.034,WY+.006,x[1]);w.append(wf(x)*s+RB_.wt(x)*(1-s))
    R['아랫판']=out(join([sheet(G,N,w,.0030)]),TB)
    # 주머니: 아랫판 겉면에 붙인 넓은 한 장
    S_=S['pack'];P=G.reshape(-1,3);m=G.shape[1];I=np.array([[a*m+i,(a+1)*m+i,(a+1)*m+i+1,a*m+i,(a+1)*m+i+1,a*m+i+1] for a in range(len(G)-1) for i in range(m-1)]);wj=np.array(w);jj=np.argsort(-wj,1)[:,:4];TP=Tee(dict(p=P.ravel(),n=N.ravel(),i=I.ravel(),j=jj.ravel(),w=np.take_along_axis(wj,jj,1).ravel()));TP.g=np.zeros(len(P));TP=full(TP)
    R['주머니']=out(join([patch(TP,0,.2780,.1360,.0660,th=.0066,rd=.16,band=.0110,nu=25),patch(TP,0,.2730,.0030,.0540,th=.0076,rd=0,nu=7)]),TP)
    # 목끈: 가슴판 위 모서리에서 깃 바깥을 돌아 목 뒤로
    LN=[((.0500,.5440,.19),(.02,.05,1)),((.0620,.5720,.18),(.06,.22,.97)),((.0760,.5930,.155),(.15,.60,.80)),((.0860,.6040,.125),(.22,.92,.32)),((.0870,.6070,.095),(.24,.97,-.05)),((.0790,.6070,.058),(.2,.80,-.55)),((.0580,.6050,.028),(.13,.55,-.82)),((.0300,.6020,.012),(.05,.40,-.92)),((0,.6010,.007),(0,.36,-.93))]
    L=[(T.P,T.N)]+([(lambda q:(q.P,q.N))(worn(k,'셔츠_깃'))] if k+'/셔츠_깃/p' in Z_ else []);C=[np.vstack([l[i] for l in L]) for i in(0,1)];m_=(C[1]*un((C[0]-[0,0,ZC])*[1,0,1]+[0,.02,0])).sum(1)>.05;C=[c[m_] for c in C];old=B.LN;rb=B.RB;B.LN=LN;B.RB=.0035;X=B.line(C[0],150);B.LN=old;B.RB=rb
    NN=un(np.array([C[1][cKDTree(C[0]).query(x,12)[1]].mean(0) for x in X]))
    for _ in range(10):NN[1:-1]=(NN[:-2]+2*NN[1:-1]+NN[2:])/4
    NN=un(NN);t=un(np.gradient(X,axis=0));b=un(np.cross(t,NN));g=np.array([X+b*.0075*q for q in(-1,-.9,-.4,.4,.9,1)]);R['목끈']=out(join([sheet(g,np.repeat(NN[None],6,0),[T.wt(x) for x in g.reshape(-1,3)],.0026)]),T)
    # 허리끈 한 바퀴와 등 뒤 리본
    th=np.arange(120)/120*2*np.pi;r0=[]
    for y in(WY-BH,WY-BH+.0006,WY-.003,WY+.003,WY+BH-.0006,WY+BH):r0.append(np.array([[*q_[:1],y,q_[2]] for q_ in(cs(t,y) for t in th)]))
    g=np.array(r0)
    for _ in range(4):g=(np.roll(g,1,1)+2*g+np.roll(g,-1,1))/4
    f=np.cos(th);h=.0012+.0042*sm(-.35,.05,f);n=n2(g);R['허리끈']=out(join([sheet(g+n*h[None,:,None],n,wt(g),.0026,1)]),TB)
    NT=k=='넣';q=[];zq=lambda x,y:(lambda a:np.array([x,y,np.interp(x,a[:,0],a[:,2])]))(np.array([cs(np.pi+t,y) if y>.362 else legs(np.pi+t,y) for t in np.linspace(.8,-.8,41)]));zb=(lambda x,y:zq(x,y)-[0,0,.0060]) if k=='넣' else (lambda x,y:TB.at(x,y,1)[0])
    for s in(1,-1):
        u=np.linspace(0,1,22);X=np.array([zb(s*(.0040+.0440*np.sin(k*np.pi)**.8*(1 if k<.5 else 1)),WY+.0150*np.sin(k*2*np.pi)*np.sin(k*np.pi)**.5) for k in u]);X[:,2]-=.0022+.0065*np.sin(u*np.pi);q.append(ribbon(TB,X,.0068,.0030,.0026,ns=np.tile([0,.05,-1.],(22,1))))
        X=np.array([zb(s*(.0030+.0240*k**.8),WY-.004-.0760*k) if NT or WY-.004-.0760*k>lo_+.003 else zb(s*(.0030+.0240*k**.8),lo_+.003)*[1,0,1]+[0,WY-.004-.0760*k,0] for k in np.linspace(0,1,16)]);X[:,2]-=.0022;N_=np.tile([0,.05,-1.],(16,1));t=un(np.gradient(X,axis=0));b=un(np.cross(t,N_));g=np.array([X+b*.0062*a for a in(-1,-.9,-.4,.4,.9,1)]);q.append(sheet(g,np.repeat(un(N_)[None],6,0),[wf(np.array([x[0],max(x[1],WY-.02),x[2]])) for x in g.reshape(-1,3)],.0026))
    c=zb(0,WY);nn=np.array([0,.02,-1.]);q.append(solid(TB,disc(c+nn*.0055,nn,[(.0062,-.006),(.0090,-.001),(.0086,.0035),(.0055,.0056)],16),[.7,1,1,1],wf(c)));R['리본']=out(join(q),TB)
    return R
if __name__=='__main__':
    A={}
    for k in('','넣','오버','니트'):
        for n,b in make(k).items():A['앞치마'+('|'+k if k else '')+'/'+n]=b;print(k or '티·셔츠',n,len(U(b['i'],'<u2'))//6)
    J_=json.load(open(GJ));J_['tie'].update(A);json.dump(J_,open(GJ,'w'),ensure_ascii=False,separators=(',',':'))
