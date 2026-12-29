"""한 겉면 + 층: 가닥을 판으로 겹쳐 쌓지 않는다. 머리 겉을 한 장으로 펴고(정수리 중심 각도 지도), 위 가닥부터 자리를 차지하게 한 뒤
 가닥끼리 만나는 선에서만 단을 낸다. 뿌리(가르마)에서는 모든 가닥이 같은 면이고 층은 내려오며 벌어진다 → 서로 뚫거나 비는 곳이 생기지 않는다."""
from locks import *
import shapely,triangle
from shapely.geometry import Polygon,MultiPolygon,LineString
from shapely.ops import unary_union
from scipy.interpolate import LinearNDInterpolator as LN,NearestNDInterpolator as NN_
from scipy.spatial import cKDTree as KD
def ch(d):
    d=np.asarray(d,float);t=np.arccos(np.clip(d[...,1],-1,1));p=np.arctan2(d[...,0],d[...,2]);return np.stack([t*np.sin(p),t*np.cos(p)],-1)
def ci(c):
    c=np.asarray(c,float);t=np.linalg.norm(c,axis=-1);k=np.sinc(t/np.pi);return np.stack([c[...,0]*k,np.cos(t),c[...,1]*k],-1)
STEP=.0032      # 높이 그림 한 칸(라디안)
class Lock:
    def __init__(s,name,F,B,tip,dep=0.,rt=(.05,.4),h=.016,up=(.05,.45),h0=0.,sm=5.,sw=1.,flick=None,fk=(.62,1.6),tk=.034,tipd=.0,tpw=.30,wf0=.16,sh=1.,mn=.010,rnd=.007,belly=.0,hs=1.,lift=0.,gx=None,half=True,lv=0):
        s.__dict__.update({k:v for k,v in locals().items() if k!='s'})
        a=res(smooth(list(F)+[tip],m=120,s=sm),np.linspace(0,1,120));b=res(smooth(list(B)+[tip],m=120,s=sm),np.linspace(0,1,120));s.a,s.b=a,b
        A,B_=ch(a),ch(b);p=Polygon(np.r_[A,B_[::-1]]).buffer(0);p=max(p.geoms,key=lambda q:q.area) if p.geom_type!='Polygon' else p
        sd=np.sign(np.mean(A[:,0]+B_[:,0])) if half else 0;s.half_=half;s.sd=sd;big=Polygon([(-4,-4),(4,-4),(4,4),(-4,4)]);s.half=big if not sd else Polygon([(0,-4),(4*sd,-4),(4*sd,4),(0,4)])      # 가르마를 넘지 않는다
        p=unary_union([p,p.buffer(.012).intersection(Polygon([(-.03,-4),(.03,-4),(.03,4),(-.03,4)]))]) if half else p;s.poly=unary_union([p.buffer(-rnd*.5).buffer(rnd*.5).buffer(.0008),p.intersection(Polygon([(-.06,-4),(.06,-4),(.06,4),(-.06,4)]))]).intersection(s.half).buffer(0)
        # 가닥 안 좌표(u: 앞 가장자리 0 → 뒤 1, t: 뿌리 0 → 끝 1)를 그림으로
        u=np.linspace(-.4,1.4,28);T=np.linspace(0,1,120);G=A[:,None]*(1-u)[None,:,None]+B_[:,None]*u[None,:,None];w=np.linalg.norm(A-B_,axis=1);wd=(B_-A)/(w[:,None]+1e-9);wd[-3:]=wd[-4]
        G=np.where((u<0)[None,:,None],A[:,None]+wd[:,None]*(u*np.maximum(w,.12)[:,None])[...,None],np.where((u>1)[None,:,None],B_[:,None]+wd[:,None]*((u-1)*np.maximum(w,.12)[:,None])[...,None],G))
        U=np.broadcast_to(u,G.shape[:2]);TT=np.broadcast_to(T[:,None],G.shape[:2]);WW=np.broadcast_to(w[:,None],G.shape[:2])
        x0,y0,x1,y1=s.poly.buffer(.07).bounds;s.o=np.array([x0,y0]);nx,ny=int((x1-x0)/STEP)+2,int((y1-y0)/STEP)+2;X,Y=np.meshgrid(x0+np.arange(nx)*STEP,y0+np.arange(ny)*STEP);q=np.stack([X.ravel(),Y.ravel()],1);g=G.reshape(-1,2);val=np.stack([U.ravel(),TT.ravel(),WW.ravel()],1);k=KD(g).query(q,k=4);wt=1/(k[0]+.002)**2;wt/=wt.sum(1)[:,None]
        L=LN(g,val)(q);n=np.isnan(L[:,0]);L[n]=(val[k[1]]*wt[...,None]).sum(1)[n];L=L.reshape(ny,nx,3);s.Lu,s.Lt,s.Lw=[G2(L[...,i],sg,mode='nearest') for i,sg in((0,2.2),(1,3.),(2,4.))]
        s.Hh=G2(s._prof(np.clip(s.Lu,0,1),np.clip(s.Lt,0,1),s.Lw)-(0 if gx is None else gx[0]*ss(gx[1],gx[2],np.abs(ci(np.stack([X,Y],-1))[...,0]))),2.,mode='nearest')
    def _prof(s,u,t,w):      # 겉부피에서의 높이: 앞 가장자리가 솟고 뒤로 낮아지는 기와, 끝은 가운데가 도톰한 잎
        A=s.h*(s.h0*ss(.0,.09,t)+(1-s.h0)*ss(s.up[0],s.up[1],t))*np.clip(w/s.wf0,0,1)**.7;m=ss(1-s.tpw,1,t)
        saw=(1-u)**1.15-.45;leaf=(1-np.abs(2*u-1)**2.2)*.55-.10;v=A*(saw*(1-m)+leaf*m)+s.belly*np.sin(np.pi*u)*ss(.1,.5,t)*(1-m)
        return v-s.dep*ss(s.rt[0],s.rt[1],t)-s.tipd*ss(.72,1,t)**1.6+s.lift*ss(.55,1,t)
    def smp(s,I,c):f=(np.asarray(c)-s.o)/STEP;return mc(I,[f[...,1].ravel(),f[...,0].ravel()],order=1,mode='nearest').reshape(f.shape[:-1])
    def rt_(s,c):return ss(0,.07,np.abs(np.asarray(c)[...,0])) if s.half_ else 1.      # 가르마에서는 좌우가 같은 높이
    def raw(s,c):d=ci(c);return np.maximum(H(d)+s.smp(s.Hh,c)*s.rt_(c),R(d)+s.mn)
STRIP=Polygon([(-.045,-4),(.045,-4),(.045,4),(-.045,4)])
def opn(v,r):
    u=unary_union([v.buffer(-r).buffer(r+.0004).intersection(v),v.intersection(STRIP).buffer(-.0025).buffer(.0027).intersection(v)]);p=[q for q in getattr(u,'geoms',[u]) if q.geom_type=='Polygon' and q.area>(.0025 if r>.004 else 2e-4)];return unary_union(p) if p else Polygon()      # 실처럼 가는 자투리를 덜어 낸다(가르마 둘레는 그대로)
class Shell:
    def __init__(s,keep=lambda d:False):s.L=[];s.keep=keep
    def add(s,*a,**k):s.L.append(Lock(*a,**k));return s.L[-1]
    def build(s,M,dl=.032,area=.012,ds=.041,ed=.042,drop=.0095):
        L=s.L;n=len(L);up=[None]*n;big=lambda g:g if g.geom_type=='Polygon' else max([q for q in g.geoms if q.geom_type=='Polygon'],key=lambda q:q.area,default=Polygon())
        # 같은 단(또는 바로 윗단)의 이웃 사이가 벌어진 자리는 아래쪽 가닥이 이어받는다: 위 가닥의 선은 건드리지 않는다
        for i,a in enumerate(L):
            add=[]
            for b in L[i+1:]:
                if b.lv-a.lv not in(0,1) or b.flick is not None or a.sd*b.sd<0 or a.poly.distance(b.poly)>.03:continue
                rr=.007 if a.lv==1 and b.lv==1 else .016 if b.lv==a.lv else .010;u=unary_union([a.poly,b.poly]);add.append(u.buffer(rr).buffer(-rr).difference(u).buffer(.001));add.append(a.poly.buffer(.02).intersection(b.poly))
            if add:a.poly=big(unary_union([a.poly]+add).buffer(.0005).intersection(a.half))
        acc=Polygon()
        for i in range(n-1,-1,-1):      # 위 가닥 옆으로 실처럼 비어져 나오는 자투리는 버린다
            v=L[i].poly.difference(acc);v=opn(v,.006 if L[i].flick is None else .001);k=L[i].poly.intersection(acc).buffer(.001);L[i].poly=big(unary_union([v,k]).buffer(.0005));acc=unary_union([acc,L[i].poly])
        # 이웃 사이 실틈은 가장 아래 가닥을 늘려 막는다(앞머리 끝의 갈라짐은 남긴다)
        gp=acc.buffer(.05).buffer(-.05).difference(acc);gp=[gp] if gp.geom_type=='Polygon' else list(gp.geoms)
        up_=[None]*n;a2=Polygon()
        for i in range(n-1,-1,-1):up_[i]=L[i].poly.difference(a2).buffer(-.006).buffer(.0062);a2=unary_union([a2,L[i].poly])
        for g in gp:
            if g.area<1e-6:continue
            d=ci(np.array(g.representative_point().coords[0]))
            if s.keep(d):continue
            w_=[v.intersection(g.buffer(.006)).area for v in up_]
            for l in [L[next((i for i,w in enumerate(w_) if w>.35*max(w_) and w>0),0)]]:
                if max(w_)>0:l.poly=unary_union([l.poly,g.buffer(.0015).intersection(l.half)]).buffer(0);l.poly=max(l.poly.geoms,key=lambda q:q.area) if l.poly.geom_type!='Polygon' else l.poly;break
        acc=Polygon()
        for i in range(n-1,-1,-1):up[i]=acc;acc=unary_union([acc,L[i].poly])
        s.cover=acc;vis=[]
        for i,l in enumerate(L):v=opn(l.poly.difference(up[i]),.0025);vis.append(v)
        gs=lambda g:[g] if g.geom_type in('Polygon','LineString') else [q for q in getattr(g,'geoms',[]) if q.geom_type in('Polygon','LineString')]
        # 드러난 가장자리(아래 가닥 위로 덮거나 허공인 곳). 가르마의 맞닿는 선은 뺀다
        def inw(g,q,cl=False):
            tg=np.roll(q,-1,0)-np.roll(q,1,0) if cl else np.gradient(q,axis=0);nr=np.stack([-tg[:,1],tg[:,0]],1);nr/=np.linalg.norm(nr,axis=1)[:,None]+1e-12;k=shapely.contains_xy(g,*(q+nr*.003).T);return np.where(k[:,None],nr,-nr)
        def below(i,q,nr):      # 바로 아래 가닥의 높이(가장자리 밑과, 바로 바깥에 드러난 것 중 낮은 쪽), 허공인지, 단차
            l=L[i];lo=np.full(len(q),np.nan);l2=lo.copy();q2=q-nr*.008
            for j in range(i):
                r_=L[j].raw(q);c=shapely.contains_xy(L[j].poly.buffer(.003),*q.T);lo=np.where(c,r_,lo);c=shapely.contains_xy(L[j].poly,*q2.T);l2=np.where(c,r_,l2)
            lo=np.fmin(lo,l2)
            hem=np.isnan(lo);ok=~((np.abs(q[:,0])<.012)&(l.half_)&~hem);return lo,hem,np.where(hem,.03,np.maximum(l.raw(q)-np.nan_to_num(lo),0 if l.flick is None else .012*ss(.25,.5,l.smp(l.Lt,q))))*ok
        E=[]
        for i,l in enumerate(L):
            e=l.poly.exterior.difference(up[i].buffer(.0015));P=[]
            for g in gs(shapely.line_merge(e) if e.geom_type!='LineString' else e):
                if g.length<.02:continue
                m=max(int(g.length/.012),3);q=np.array([g.interpolate(t,normalized=True).coords[0] for t in np.linspace(0,1,m)]);lo,hem,st=below(i,q,inw(l.poly,q));st=g1(st,1.5,mode='nearest') if m>5 else st;P.append((g,q,st,hem))
            E.append(P)
        KE=[(shapely.MultiLineString([p[0] for p in P]),KD(np.concatenate([p[1] for p in P])),np.concatenate([p[2] for p in P]),np.concatenate([p[3] for p in P])) if P else None for P in E]
        for k_ in KE:
            if k_:shapely.prepare(k_[0])
        def edge(j,c):
            g,kd,st,hm=KE[j];c=np.asarray(c).reshape(-1,2);d,k=kd.query(c,k=3);w=1/(d+.004)**2;w/=w.sum(1)[:,None];return shapely.distance(g,shapely.points(c)),(st[k]*w).sum(1),hm[k[:,0]]
        def height(i,c):      # 가닥 i의 최종 높이. 드러난 가장자리는 둥글게 떨어진다
            c=np.asarray(c,float)
            if L[i].half_:c=np.stack([np.abs(c[...,0])*L[i].sd,c[...,1]],-1)      # 가르마 건너편은 거울로 읽는다
            r=L[i].raw(c)
            if KE[i] is not None:
                d,sv,_=edge(i,c);d=np.where(shapely.contains_xy(L[i].poly,*np.asarray(c).reshape(-1,2).T),d,0);x=np.clip(d/ed,0,1);r=r-(np.minimum(drop,.62*sv)*(1-np.sqrt(np.clip(1-(1-x)**2.2,0,1)))).reshape(r.shape)
            return r
        s.height=height
        def pos(i,c):
            l=L[i];d=ci(c);P=HO+d*height(i,c)[...,None]
            if l.flick is not None:P=P+np.asarray(l.flick,float)*(ss(l.fk[0],1,l.smp(l.Lt,c))**l.fk[1])[...,None]
            return P
        inside=[shapely.prepare(l.poly) for l in L]
        for i,l in enumerate(L):
            if vis[i].is_empty:continue
            reg=unary_union([vis[i],vis[i].buffer(dl).intersection(unary_union([l.poly,up[i].buffer(-.004)])).intersection(l.half)]).buffer(.0004).simplify(.0006)
            for g in gs(reg):
                if g.area<3e-4 or not vis[i].intersects(g):continue
                # 삼각 나누기: 가장자리 + 둥근 모서리를 받칠 안쪽 줄
                pts=[];seg=[];RG=[]
                def ring(co,closed=True):
                    ls=LineString(co);m=max(int(ls.length/ds),6);q=np.array([ls.interpolate(t,normalized=True).coords[0] for t in np.linspace(0,1,m,endpoint=False)])
                    if l.half_:      # 가르마 위의 점은 좌우가 같은 자리를 쓴다
                        k=np.abs(q[:,0])<.002;y=np.round(q[:,1]/.03)*.03;ys_=q[k,1];q[k,0]=0
                        if k.sum()>3:y=np.clip(y,ys_.min(),ys_.max());q[k,1]=y[k];d_=np.linalg.norm(q-np.roll(q,1,0),axis=1);q=q[d_>1e-6]
                        m=len(q)
                    b=sum(len(p) for p in pts);pts.append(q);RG.append(q);seg.append(np.stack([b+np.arange(m),b+(np.arange(m)+1)%m],1))
                ring(g.exterior.coords);holes=[]
                for h in g.interiors:
                    if Polygon(h).area>2e-4:ring(h.coords);holes.append(np.array(Polygon(h).representative_point().coords[0]))
                if l.half_:
                    for q in RG:      # 가르마 골이 고르게 휘도록 나란한 줄
                        k=np.abs(q[:,0])<.012
                        for off in(.016,.036,.064,.105):o=q[k]*[0,1]+[l.sd*off,0];o=o[shapely.contains_xy(g,*o.T)] if len(o) else o;pts.append(o[shapely.distance(g.boundary,shapely.points(o))>.005] if len(o) else np.zeros((0,2)))
                for q in RG:      # 가장자리와 나란한 안쪽 두 줄(둥근 모서리가 고르게 휘도록)
                    tg=np.roll(q,-1,0)-np.roll(q,1,0);nr=np.stack([-tg[:,1],tg[:,0]],1);nr/=np.linalg.norm(nr,axis=1)[:,None]+1e-12;kk=shapely.contains_xy(g,*(q+nr*.003).T);nr=np.where(kk[:,None],nr,-nr)
                    for off in((.008,.024) if KE[i] is not None else ()):
                        o=q+nr*off;fr=shapely.distance(KE[i][0],shapely.points(q))<.0025;ok=fr&shapely.contains_xy(g,*o.T);ok&=shapely.distance(g.boundary,shapely.points(o))>off*.8;pts.append(o[ok])
                ub=up[i].boundary.intersection(g) if not up[i].is_empty else None      # 덮는 선 둘레: 그늘이 매끈하게 번지도록 나란한 점
                if ub is not None and not ub.is_empty:
                    for off in(.004,.026):
                        z=up[i].buffer(off).boundary.intersection(g)
                        for ls in ([z] if z.geom_type=='LineString' else [w for w in getattr(z,'geoms',[]) if w.geom_type=='LineString']):
                            if ls.length<.02:continue
                            o=np.array([ls.interpolate(t,normalized=True).coords[0] for t in np.linspace(0,1,max(int(ls.length/(ds*(1 if off<.05 else 1.5))),2))]);pts.append(o[shapely.distance(g.boundary,shapely.points(o))>.006])
                q=np.concatenate(pts);_,uq=np.unique(np.round(q/.004),axis=0,return_index=True);nb=sum(len(w) for w in RG);q=np.concatenate([q[:nb],q[np.sort(uq[uq>=nb])]]);A_=dict(vertices=q,segments=np.concatenate(seg))
                if holes:A_['holes']=np.array(holes)
                T=triangle.triangulate(A_,'pqYYa%.6f'%area);c=T['vertices'];f=T['triangles'];x=pos(i,c)
                e=.005;px,mx_=pos(i,c+[e,0]),pos(i,c-[e,0]);py,my=pos(i,c+[0,e]),pos(i,c-[0,e]);N=un(np.cross(py-my,px-mx_));N*=np.sign((N*ci(c)).sum(1))[:,None]
                # 위 가닥에 덮인 띠는 그 밑으로 내려간다. 덮는 선 바로 밖에는 그늘
                sh=np.ones(len(c));cov=np.zeros(len(c))
                r=np.linalg.norm(x-HO,axis=1)
                for j in range(i+1,n):
                    if not L[j].poly.intersects(g) or L[j].sd*l.sd<0:continue
                    k=shapely.contains_xy(L[j].poly,*c.T);dd=shapely.distance(L[j].poly.exterior,shapely.points(c))
                    if k.any():
                        hj=height(j,c[k]);dr=np.maximum(r[k]-(hj-.0012-.010*ss(0,dl*.8,dd[k])*np.minimum(l.rt_(c[k]),L[j].rt_(c[k]))),0);x[k]-=ci(c[k])*dr[:,None];cov[k]=1
                    if KE[j] is not None:
                        d,sv,hm=edge(j,c);sv=sv*~hm;sh=np.minimum(sh,1-.54*np.clip(sv/.016,0,1)**.8*np.where(k,1.,.62*np.exp(-d/.020)+.38*np.exp(-d/.075)))
                deep=(cov>0)&(shapely.distance(vis[i],shapely.points(c))>.016);f=f[~deep[f].all(1)]
                sh=1-(1-sh)*l.rt_(c)
                Lt=l.smp(l.Lt,c);Lu=l.smp(l.Lu,c)
                rim=0.
                M.add_tri(x,f,N,np.stack([np.clip(Lu,.0,1)*.5+.25,np.clip(Lt,0,1)*.8+.1],1),l.name,l.sw*ss(.45,1,np.clip(Lt,0,1))**1.4,sh*l.sh,c)
                # 옆벽: 드러난 가장자리에서 아래 가닥 밑까지. 허공이면 두께를 주고 안으로 말아 넣는다. 윗줄은 겉면의 가장자리 점을 그대로 쓴다
                if KE[i] is None:continue
                for q in RG:
                    m=len(q);fr=shapely.distance(KE[i][0],shapely.points(q))<.0025;nr=inw(g,q,True);lo,hem,st=below(i,q,nr);k=fr&(st>.0012)&~((np.abs(q[:,0])<.035)&(q[:,1]<0)&(q[:,1]>-.62))
                    if k.sum()<2:continue
                    P0=pos(i,q);d=ci(q);t=np.clip(l.smp(l.Lt,q),0,1);r0=height(i,q);rows=[P0];nn=un(-(ci(q+nr*.02)-d));aa=[np.ones(m)];fl=0 if l.flick is None else np.asarray(l.flick,float)*(ss(l.fk[0],1,t)**l.fk[1])[:,None];th=l.tk*(1-.45*ss(.8,1,t))
                    for a_,b_,sd in((.0035,.35,.93),(.014,1.,.66)):
                        c_=q+nr*np.where(hem,a_*2.2,a_*.6)[:,None];dc=ci(c_);rr=np.where(hem,np.maximum(r0-th*b_,R(dc)+.003),np.minimum(r0,np.nan_to_num(lo)-.005*b_+(1-b_)*.6*np.minimum(st,.02)));X_=HO+dc*rr[:,None]
                        if l.flick is not None:      # 뻗친 끝은 뿌리 쪽만 바닥에 붙고, 끝으로 갈수록 얇아져 한 점으로 모인다
                            w_=ss(.80,1,t)[:,None];X_=(X_+fl*(1-b_))*(1-w_)+(P0-d*((.060*(1-ss(.70,1,t))+.002)*b_)[:,None])*w_
                        rows.append(X_);aa.append(np.full(m,sd))
                    W=np.stack(rows,1);N=[un(nn*.45+d*.8),un(nn*.8+d*.4),un(nn*.9+d*.1)];I=np.arange(m*3).reshape(m,3);Fq=[]
                    for a in range(m):
                        a2=(a+1)%m
                        if k[a] and k[a2] or (fr[a] and fr[a2] and (k[a] or k[a2])):
                            for b,b2 in (((0,1),(1,2)) if hem[a] or hem[a2] else ((0,2),)):Fq+=[[I[a,b],I[a2,b],I[a2,b2]],[I[a,b],I[a2,b2],I[a,b2]]]
                    if not Fq:continue
                    Fq=np.array(Fq);X=W.reshape(-1,3);fn=np.cross(X[Fq[:,1]]-X[Fq[:,0]],X[Fq[:,2]]-X[Fq[:,0]])
                    Fq=np.where((fn*np.stack(N,1).reshape(-1,3)[Fq].sum(1)).sum(1)[:,None]<0,Fq[:,::-1],Fq)
                    us=np.unique(Fq);mp=np.full(len(X),-1);mp[us]=np.arange(len(us));e3=lambda v:np.repeat(v,3)[us]
                    M.add_tri(X[us],mp[Fq],np.stack(N,1).reshape(-1,3)[us],np.stack([np.full(len(us),.25),e3(t*.8+.1)],1),l.name,e3(l.sw*ss(.45,1,t)**1.4),(np.stack(aa,1).ravel()*l.sh)[us],wall=True)
class TMesh:
    def __init__(s):s.V=[];s.F=[];s.N=[];s.UV=[];s.K=[];s.SW=[];s.A=[];s.W=[];s.names=[];s.n=0
    def add_tri(s,V,F,N,uv,name,sw,a,c=None,wall=False,flip=True):
        if name not in s.names:s.names.append(name)
        fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
        if not wall and flip:F=np.where((fn*(V[F].mean(1)-HO)).sum(1)[:,None]<0,F[:,::-1],F)
        s.V.append(V);s.F.append(F+s.n);s.N.append(N);s.UV.append(uv);s.K.append(np.full(len(V),s.names.index(name)));s.SW.append(np.broadcast_to(sw,len(V)));s.A.append(np.broadcast_to(a,len(V)));s.W.append(np.full(len(V),wall));s.n+=len(V)
    def cat(s):return {k:np.concatenate(getattr(s,k)) for k in('V','F','N','UV','K','SW','A','W')}
