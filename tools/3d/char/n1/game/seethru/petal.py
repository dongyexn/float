"""꽃잎 다발 헤어: 시안에서 다발마다 왼·오른 가장자리와 끝을 따서, 매끈한 부피 위에 겹겹이 얹는다(전부 사각형).
결은 다발 하나짜리 그림(가장자리 어둡고 가운데 은은한 빛)을 모든 다발이 같이 쓴다."""
import sys,numpy as np
sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.abspath(__file__))]
from flow import dirv,R,hd,ss
from scipy.interpolate import PchipInterpolator as PC
from scipy.ndimage import gaussian_filter1d as g1

HO=hd.HO;un=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
azel=lambda d:(np.degrees(np.arctan2(d[...,0],d[...,2])),np.degrees(np.arcsin(np.clip(d[...,1],-1,1))))
class Hull:
    """높이마다 앞·뒤·옆 폭(시안 윤곽)으로 만든 둥근 부피"""
    def __init__(s,y,zf,zb,xs,n=2.15):
        o=np.argsort(y);s.y=np.asarray(y)[o];s.t=[PC(s.y,np.asarray(a)[o]) for a in(zf,zb,xs)];s.n=n;s.top=s.y[-1]
        A,E=np.meshgrid(np.linspace(-180,180,361),np.linspace(-85,90,351));d=dirv(A.ravel(),E.ravel());lo=np.zeros(len(d))+.2;hi=np.zeros(len(d))+.75
        for _ in range(26):
            m=(lo+hi)/2;i=s.inside(HO+d*m[:,None]);lo=np.where(i,m,lo);hi=np.where(i,hi,m)
        from scipy.ndimage import gaussian_filter
        s.T=gaussian_filter(lo.reshape(A.shape),(3,3),mode=('nearest','wrap'));s.T[-6:]=s.T[-6:].mean(1)[:,None]
    def inside(s,p):
        y=np.clip(p[:,1],s.y[0],s.top);zf,zb,xs=[np.maximum(t(y),1e-4) for t in s.t];z=p[:,2];b=np.where(z>0,zf,zb);return (np.abs(p[:,0]/xs)**s.n+np.abs(z/b)**s.n<1)&(p[:,1]<s.top)
    def __call__(s,d):
        from scipy.ndimage import map_coordinates as mc
        a,e=azel(d);return np.maximum(mc(s.T,[((e+85)*2).ravel(),(a+180).ravel()],order=1,mode='nearest').reshape(a.shape),R(d)+.012)
def curve(P,n):
    P=np.asarray(P,float);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];t=np.linspace(0,l[-1],n);return un(PC(l,P,axis=0)(t))
class Mesh:
    def __init__(s):s.V=[];s.Q=[];s.UV=[];s.K=[];s.A=[];s.names=[];s.n=0;s.SW=[];s.LY=[]
    def grid(s,P,uv,ao,name,sw,layer,flip=False):
        a,b=P.shape[:2];I=s.n+np.arange(a*b).reshape(a,b);q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4);s.Q.append(q);s.V.append(P.reshape(-1,3));s.UV.append(uv.reshape(-1,2));s.A.append(ao.ravel());s.SW.append(sw.ravel());s.K.append(np.full(a*b,len(s.names)));s.names.append(name);s.LY.append(layer);s.n+=a*b
def petal(M,H,name,L,Rr,tip,off=0.,bulge=.012,edge=.018,tilt=0.,nr=18,nc=7,low=0.,tipr=None,layer=1,root=.0,seed=0,sw=1.,wrap=.028,uvw=1.,grow=.022,flare=0.,et=None,wr=.35,sk=.013,el=None,tk=.6,curl=0.,zs=.0002,z0=.0002,cv=0.,px=None,mt=0,rib=(),cut=None,top=.0,tr=(87,70),oel=None,g0=0.,rd=1.):
    """L·Rr: 방향 점 목록(뿌리→끝 직전), tip: 끝 방향. tilt>0이면 오른쪽 가장자리가 위로(이웃 위에 얹힌다). low: 끝으로 갈수록 두피 쪽으로"""
    if cv:      # 끝으로 갈수록 볼록한 잎 모양
        l_,r_=np.asarray(L[-1]),np.asarray(Rr[-1]);L=list(L)+[un(l_*.42+tip*.58+(l_-r_)*cv)];Rr=list(Rr)+[un(r_*.42+tip*.58-(l_-r_)*cv)]
    if cut is not None:nx=[];      # 끝을 한 점으로 모으지 않고 자른다: L·Rr의 마지막 점이 끝단 양 모서리, cut은 (가로 자리, 더 길게 나오는 각도)
    if cut is not None:tip=None
    TP=[] if tip is None else [tip]
    if mt:      # 두 가장자리를 같은 번호끼리 짝지어 나눈다(끝단이 비스듬할 때 격자가 뒤틀리지 않게)
        A_,B_=np.asarray(list(L)+TP,float),np.asarray(list(Rr)+TP,float);l_=np.r_[0,np.cumsum((np.linalg.norm(np.diff(A_,axis=0),axis=1)+np.linalg.norm(np.diff(B_,axis=0),axis=1))/2)];q_=np.linspace(0,l_[-1],nr);a=un(PC(l_,A_,axis=0)(q_));b=un(PC(l_,B_,axis=0)(q_))
    else:a=curve(list(L)+TP,nr);b=curve(list(Rr)+TP,nr)
    t=np.linspace(0,1,nr)**rd;t=np.where(t>.6,.6+.4*(1-(1-(t-.6)/.4)**1.25),t);f=np.linspace(0,1,nr)
    a=un(np.stack([np.interp(t,f,a[:,i]) for i in range(3)],1));b=un(np.stack([np.interp(t,f,b[:,i]) for i in range(3)],1))
    gw=grow*(g0+(1-g0)*ss(0,.10,t))*ss(1,.55,t);x_=a-b;x_=un(np.where(np.linalg.norm(x_,axis=1)[:,None]<1e-6,x_[[2]],x_)) if g0 else un(x_);a=un(a+x_*gw[:,None]);b=un(b-x_*gw[:,None])      # 이웃 밑으로 조금씩 겹치게 넓힌다
    s=(1-np.cos(np.linspace(0,np.pi,nc)))/2*.5+np.linspace(0,1,nc)*.5
    if cut is not None:cx,cy=np.array(cut,float).T;s=np.unique(np.round(np.r_[s[np.abs(s[:,None]-cx[None]).min(1)>.022],cx,0,1],4));nc=len(s)
    d=un(a[:,None]*(1-s)[None,:,None]+b[:,None]*s[None,:,None])
    if cut is not None:tg_=un(d[-1]-d[-4]);d=un(d+tg_[None]*(np.interp(s,cx,cy)[None]*ss(.80,1,t)[:,None])[...,None])
    w=np.linalg.norm(a-b,axis=1);wf=np.clip(w/.16,0,1)[:,None]
    c=1-np.abs(2*s-1)**2.1;up=ss(0,.12,t)[:,None];ub=ss(0,.42,t)[:,None];h=H(d);rs=R(d);T=t[:,None]
    thick=h-rs+off;ev=None if el is None else top*ss(*tr,azel(d)[1])+(1-top)*ss(el[0],el[1],azel(d)[1])      # 앞머리 위쪽은 모두 같은 면 위에(골이 이마 중간부터 생긴다)
    if el is not None:thick=h-rs+(z0+zs*sum(n[0]==name[0] and n.endswith('_턱') for n in M.names))*(ss(-.04,.16,T) if name[0]=='앞' and not g0 else 1.)*(1-ev)+off*(ev if oel is None else ss(*oel,azel(d)[1]))
    if et is not None:thick=h-rs+.001+(off-.001)*ss(0,et[1],T)
    low_=low*ss(.35,1,T);thick=thick*(1-low_)+(.020+off*.4)*low_
    r=rs+thick+bulge*c[None]*wf*ub*(ev if el is not None else 1 if et is None else ss(et[0],et[1],t)[:,None])+tilt*(s-.5)[None]*wf*up*(1 if ev is None else ev if oel is None else ss(*oel,azel(d)[1]))-root*(1-up)+flare*ss(.55,1,T)
    for c_,g_,w_ in rib:r=r-g_*np.exp(-((s-c_)/w_)**2)[None]*wf*(ev if ev is not None else ub)*ss(1,.80,T)      # 가닥 안의 얕은 결
    if cut is not None:
        for c_ in [cx[i] for i in range(1,len(cx)-1) if cy[i]<cy[i-1]-.001 and cy[i]<cy[i+1]]:r=r-.0022*np.exp(-((s-c_)/.03)**2)[None]*ss(.55,.95,T)      # 끝단 갈래에서 위로 이어지는 골
    r=r-curl*ss(.68,1,T)**1.6;e=np.zeros(nc);e[0]=e[-1]=1;ek=(ev if el is not None else 1 if et is None else ss(et[0],et[1],t)[:,None]);r=r-edge*.35*e[None]*np.maximum(wf,.35)*ek;r=r-(0 if et is None and el is None else sk)*(1-ek)*np.abs(2*s-1)[None]**3;r[-1]-=edge*(.3 if el is None else 0.)
    P=HO+d*r[...,None]
    if px is not None:P=px(P,np.broadcast_to(s[None],r.shape));v_=P-HO;r=np.linalg.norm(v_,axis=-1);d=v_/r[...,None]
    # 둘레를 안으로 말아 넣는 턱: 왼 가장자리 → 끝 → 오른 가장자리
    RG=(lambda X:np.concatenate([X[:,0],X[-1,1:-1],X[::-1,-1]])) if cut is not None else (lambda X:np.concatenate([X[:,0],X[::-1,-1][1:]]))
    ring=RG(P);rd=RG(d);md_=np.repeat(d[:,[nc//2]],nc,1);lw_=un(d[-1]*.45+d[-4]*.55);md_[-1]=un(lw_*.8+md_[-1]*.2) if cut is not None else md_[-1];mid=RG(md_);rr=RG(r);rm_=r.copy();rm_[-1]=r[-1]*.45+r[-4]*.55;rm=RG(rm_);ra=R(rd);tR=RG(np.repeat(T,nc,1));sR=RG(np.repeat(s[None],nr,0))
    rw=ss(0,.22,tR);rows=[ring];tw=1-tk*ss(.72,1,tR);
    for g,dp in(((.012,.07),(.03,.16),(.06,.24)) if cut is not None else ((.03,.4),(.16,.85),(.42,1.))):
        dd=un(rd*(1-g)+mid*g);rows.append(HO+dd*np.maximum(rr*(1-g)+rm*g-wrap*dp*np.maximum(rw,wr)*tw,R(dd)+.004)[:,None])
    S=np.stack(rows,1)
    uv=np.stack([np.broadcast_to(.5+(s-.5)[None]*uvw,d.shape[:2]),np.broadcast_to(T,d.shape[:2])],-1)
    if name.startswith('밑'):uv=uv*0+[.5,.86]
    if el is not None and name[0]=='옆':uv[...,0]=.5+(uv[...,0]-.5)*(.10+.90*np.clip(ev*1.8,0,1))      # 가르마 가까이는 그림의 가장자리 그늘도 지워 결이 중간부터 나뉜다
    tt=tR;us=np.stack([np.stack([(.30+.40*sR) if cut is not None and name[0]=='앞' else .015+.97*sR,tt],-1)]*4,1)
    if el is not None and name[0]=='옆':us[...,0]=.5+(us[...,0]-.5)*(.10+.90*np.clip(RG(np.broadcast_to(ev,d.shape[:2]))*1.8,0,1))[:,None]
    q_=el is None and not name.startswith('옆');n0=M.n;ao=np.ones(d.shape[:2]);sway=sw*ss(.45,1,T)**1.4*np.ones((1,nc));M.grid(P,uv,ao,name,sway,layer);sr=RG(sway);M.grid(S[:,::-1] if False else S,us,np.stack([np.ones(len(tt)),np.full(len(tt),.75 if q_ else .9),np.full(len(tt),.5 if q_ else .8),np.full(len(tt),.4 if q_ else .74)],1),name+'_턱',np.stack([sr]*4,1),layer)
    if cut is not None:      # 안쪽 면
        md2=np.repeat(d[:,[nc//2]],nc,1);md2[-1]=md_[-1];di=un(d*.94+md2*.06);sh_=np.sqrt(np.clip(1-np.abs(2*s-1)**2.6,0,1))[None]*np.sqrt(np.clip(1-np.clip((T-.88)/.12,0,1)**2.4,0,1));ri=np.maximum(r*.94+rm_*.06-wrap*(.24+.76*sh_)*(np.maximum(ss(0,.22,T),wr)*(1-tk*ss(.72,1,T))),R(di)+.004)      # 단면은 납작한 판이 아니라 타원;cs=np.arange(nc);M.grid((HO+di*ri[...,None])[:,cs],np.stack([np.broadcast_to(.5+(s-.5)[None]*.8,d.shape[:2]),np.broadcast_to(T,d.shape[:2])],-1)[:,cs],np.full((nr,len(cs)),.76),name+'속_턱',sway[:,cs],layer)
    return P
def tube(M,name,C,rx,rz,nr=12,na=10,layer=1,end=.115):
    """도톰한 다발: 중심선 C(게임 좌표)를 따라 타원 단면, 끝은 둥글게 오므린다"""
    C=np.asarray(C,float);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];L_=l[-1];q=np.r_[np.linspace(0,L_-end,nr-6),L_-end+end*np.array([.35,.62,.80,.92,.98,1.])];p=PC(l,C,axis=0)(q);t=un(np.gradient(p,axis=0))
    x=un(np.array([1.,0,0])-t*t[:,[0]]);z=np.cross(t,x);k=np.clip(1-np.clip((q-(L_-end))/end,0,1)**1.9,.0009,1)**.62;a=np.linspace(0,2*np.pi,na+1)
    P=p[:,None]+(x[:,None]*np.cos(a)[None,:,None]*rx+z[:,None]*np.sin(a)[None,:,None]*rz)*(k*(.75+.25*ss(0,.4,q/L_)))[:,None,None];T=(q/L_)[:,None]*np.ones((1,na+1));u=.5+.36*np.cos(a)
    M.grid(P,np.stack([np.broadcast_to(u,T.shape),.45+.5*T],-1),np.ones(T.shape),name,ss(.3,1,T)**1.4,layer)
def lock(M,name,C,N,w,h,cap=.10,na=14,layer=4):
    """따로 떨어지는 한 가닥: 매끈한 중심선 C, 바깥 방향 N, 줄마다 반폭 w·반두께 h. 단면은 바깥이 둥근 타원이고 끝은 비스듬히 오므린다"""
    t=un(np.gradient(C,axis=0));n=un(N-t*(N*t).sum(1)[:,None]);b=np.cross(t,n);a=np.linspace(0,2*np.pi,na+1);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];T=l/l[-1]
    c_,s_=np.cos(a),np.sin(a);P=C[:,None]+b[:,None]*c_[None,:,None]*w[:,None,None]+n[:,None]*(np.sign(s_)*np.abs(s_)**.9)[None,:,None]*h[:,None,None]
    TT=T[:,None]*np.ones((1,na+1));u=.5+.40*c_;M.grid(P,np.stack([np.broadcast_to(u,TT.shape),.06+.88*TT],-1),np.ones(TT.shape),name,ss(.45,1,TT)**1.4,layer);return P
def bez(P,n=4,m=10):
    """방향 점들을 차수 n 한 줄 곡선으로 고른다(양 끝은 그대로). 손으로 딴 점의 흔들림이 결의 물결로 남지 않게"""
    from math import comb
    P=np.asarray(P,float);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];t=l/l[-1];B=lambda t:np.stack([comb(n,i)*t**i*(1-t)**(n-i) for i in range(n+1)],1);b=B(t);X=np.linalg.lstsq(b[:,1:-1],P-b[:,[0]]*P[0]-b[:,[-1]]*P[-1],rcond=None)[0];return list(un(B(np.linspace(0,1,m))@np.vstack([P[0],X,P[-1]])))
def finish(M,H,soft=.74,crown=None,H2=None,gn=None):
    V=np.concatenate(M.V);Q=np.concatenate(M.Q);K=np.concatenate(M.K);UV=np.concatenate(M.UV);A=np.concatenate(M.A);SW=np.concatenate(M.SW)
    # 바깥을 보게(다발마다)
    for k in range(len(M.names)):
        I=np.nonzero(K[Q[:,0]]==k)[0];q=Q[I];n=np.cross(V[q[:,2]]-V[q[:,0]],V[q[:,3]]-V[q[:,1]]);o=V[q].mean(1)-(V[K==k].mean(0) if M.names[k].startswith(('뒤관','앞옆')) else HO)
        if not M.names[k].endswith('_턱'):
            if (n*o).sum()<0:Q[I]=q[:,::-1]
        else:
            c=V[K==(M.names.index('뒷머리') if M.names[k].startswith('뒷머리끝') else k-1)].mean(0);oo=V[q].mean(1)-c
            if M.names[k].startswith('뒷머리끝'):oo=oo*0+[0,0,1.]      # 앞 가장자리는 앞을 본다
            if (n*oo).sum()<0:Q[I]=q[:,::-1]
    # 겹친 자리 용접 없이 법선: 제 면 법선 + 매끈한 부피 법선
    key=np.round(V*2e5).astype(np.int64);_,ix,iv=np.unique(np.c_[key,K//1],axis=0,return_index=True,return_inverse=True)
    fn=np.cross(V[Q[:,2]]-V[Q[:,0]],V[Q[:,3]]-V[Q[:,1]]);N=np.zeros_like(V)
    for j in range(4):np.add.at(N,Q[:,j],fn)
    N=un(N);d=un(V-HO);e=.03;a=un(np.cross(d,[0,1.,.013]));b=np.cross(d,a);f=lambda x,h:un(x)*h(un(x))[:,None];nh=lambda h:un(np.cross(f(d+a*e,h)-f(d-a*e,h),f(d+b*e,h)-f(d-b*e,h)));HN=nh(H);fs_=np.array([n.startswith(('앞','옆')) for n in M.names])[K][:,None];HN=HN if H2 is None else np.where(fs_,nh(H2),HN);HN*=np.sign((HN*d).sum(1))[:,None];HN=HN if gn is None else np.where(np.isnan(gn),HN,gn)
    sf=np.array([.12 if n.startswith(('뒤관','앞옆')) else .38 if n.startswith(('뒤','옆2','옆3')) else soft for n in M.names])[K];k=(sf*ss(.0,.7,(N*HN).sum(1)))[:,None];lid=np.array([n=='뒷머리' for n in M.names])[K];inn=lid*(A<.9)*(UV[:,1]>.96)*(UV[:,1]<.98);k=k*(1-inn[:,None]);cu=lid*(1-inn)*ss(.57,.84,UV[:,1])*ss(-.2,.5,(N*HN).sum(1));k=np.maximum(k,(cu*.8)[:,None])
    if crown is not None:      # 가마 둘레는 모든 가닥이 자리만의 함수인 면 방향을 쓴다(이음이 안 보이게)
        an=np.arccos(np.clip((d*crown[0]).sum(1),-1,1));wc=ss(crown[1],crown[2],an);fr_=np.array([n.startswith('앞') for n in M.names])[K];rm=np.array([n.endswith('_턱') for n in M.names])[K];fs2=np.array([n[0] in '앞옆' for n in M.names])[K];wc=np.where(rm,np.where(fs2,ss(1.36,1.06,an),ss(.80,.40,an)),wc);wc=np.where(fr_&~rm,ss(.24,.05,an),wc);bk_=np.array([n.startswith('뒤') for n in M.names])[K];wc=np.where(bk_&~rm,ss(.24,.05,an),np.where(bk_,ss(1.0,.60,an),wc));sd_=np.array([n.startswith('옆') for n in M.names])[K];wc=np.where(sd_&~rm,ss(.24,.05,an),wc);k=np.maximum(k,wc[:,None]);wu=np.where(bk_,ss(1.35,.65,an),0)+sd_*ss(1.10,.50,an)+~(bk_|sd_)*np.where(fr_,ss(1.22,.72,an),ss(crown[1]*1.5,.20,an));UV=UV.copy();UV[:,0]=.5+(UV[:,0]-.5)*(1-.8*wu);bs=np.array([n.startswith('밑머리') for n in M.names])[K];UV[:,1]=UV[:,1]+np.where(bs,.32-UV[:,1],np.clip(.32-UV[:,1],0,1))*wu
    NN=un(HN*k+N*(1-k));y=NN[:,1];NN=un(np.stack([NN[:,0],np.where((y<-.05)&((A>.72)|(UV[:,1]<.86)),-.05+(y+.05)*.30,y),NN[:,2]],1))      # 말려 들어간 끝이 새까매지지 않게
    if gn is not None:
        o_=un(HN*k+N*(1-k));y=o_[:,1];y=.35*y+.65*.16*(np.logaddexp(0,y/.16)-np.log(2));NN=un(np.stack([o_[:,0],y,o_[:,2]],1))      # 긴 머리: 아래를 보는 면이 가로 띠처럼 갑자기 어두워지지 않게 완만히
    if crown is not None:
        for th in(0,.03,.06,.1,.15,.2,.3):
            J=(np.abs(an-th)<.015);print('가마',th,'법선y',HN[J][:,1].min().round(2),HN[J][:,1].max().round(2),'z',HN[J][:,2].min().round(2),HN[J][:,2].max().round(2)) if J.any() else 0
    if crown is not None:      # 겹쳐서 안 보이는 위쪽 옆면은 뺀다(틈으로 검게 비치지 않게)
        Kq=K[Q[:,0]];kp_=np.array([H2 is not None and gn is not None and (n.startswith('옆') or n.startswith('앞') and n.endswith('_턱')) for n in M.names])[K];hide=(rm&(wc>.35)&~(kp_&(an>.62)))[Q].all(1);print('뺀 옆면',int(hide.sum()));Q=Q[~hide]
    import igl
    qn=un(np.cross(V[Q[:,2]]-V[Q[:,0]],V[Q[:,3]]-V[Q[:,1]]));dt=(qn*NN[Q].mean(1)).sum(1)
    for kk,nm in enumerate(M.names):
        I=K[Q[:,0]]==kk;print(nm,int(I.sum()),'뒤집힘',int((dt[I]<-.05).sum()),end=' / ')
    print()
    T=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]);Hh,hq,_=hd.head(12);Va=np.concatenate([V,Hh]);Fa=np.concatenate([T,hq[:,[0,1,2]]+len(V),hq[:,[0,2,3]]+len(V)])
    AO=np.asarray(igl.ambient_occlusion(Va,Fa.astype(np.int64),V+N*.005,N,300)).ravel()
    E=np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)])
    for _ in range(2):
        y=np.zeros(len(V));c=np.zeros(len(V));np.add.at(y,E[:,0],AO[E[:,1]]);np.add.at(y,E[:,1],AO[E[:,0]]);np.add.at(c,E[:,0],1);np.add.at(c,E[:,1],1);AO=.6*AO+.4*y/np.maximum(c,1)
    if crown is not None:AO=AO*(1-wc)+.33*wc
    return dict(V=V,Q=Q,F=T,N=NN,N0=N,UV=UV,AO=AO,A=A,SW=SW,K=K,names=np.array(M.names),layer=np.array(M.LY))
