"""새 몸(1.8등신) 셔츠 덧파츠: 깃·앞단·단추·소매 단. 몸판은 반팔티·긴팔티를 그대로 쓴다.
   dump.py(시험 서버에서 완성된 티 좌표를 뽑음) → build.py → char/n1game.json의 shirt2.  모두 사각형 격자."""
import json,sys,os,base64
import numpy as np
from collections import Counter,defaultdict
from scipy.spatial import cKDTree
H=os.path.dirname(os.path.abspath(__file__));D=json.load(open(sys.argv[1] if len(sys.argv)>1 else '/tmp/tees.json'))
Sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
class Tee:
    def __init__(s,d):
        s.P=np.array(d['p'],float).reshape(-1,3);s.N=np.array(d['n'],float).reshape(-1,3);s.I=np.array(d['i']).reshape(-1,3);s.J=np.array(d['j']).reshape(-1,4);s.W=np.array(d['w'],float).reshape(-1,4)
        _,q=np.unique(np.round(s.P*8e3),axis=0,return_inverse=True);s.id=q.ravel();s.f=np.zeros(s.id.max()+1,int);s.f[s.id]=np.arange(len(s.P))
        E=Counter();nb=defaultdict(set)
        for t in s.id[s.I]:
            for k in range(3):
                a,b=t[k],t[(k+1)%3]
                if a!=b:E[(min(a,b),max(a,b))]+=1;nb[a].add(b);nb[b].add(a)
        s.nb=nb;A=defaultdict(list)
        for (a,b),c in E.items():
            if c==1:A[a].append(b);A[b].append(a)
        S=set();s.L=[]
        for a in list(A):
            if a in S:continue
            l=[];c=a
            while c is not None:
                S.add(c);l.append(c);c=next((b for b in A[c] if b not in S),None)
            s.L.append(l)
        s.neck=max(s.L,key=lambda l:s.P[s.f[l],1].mean());s.cuff=[max(s.L,key=lambda l:sg*s.P[s.f[l],0].mean()) for sg in(1,-1)]
        def lev(l,n):
            lv={x:0 for x in l};fr=set(l);R=[list(l)]
            for k in range(1,n+1):
                fr={b for a in fr for b in nb[a] if b not in lv}
                for b in fr:lv[b]=k
                R.append(list(fr))
            return lv,R
        s.lev=lev;lv,s.NR=lev(s.neck,8)
        cl=set();
        for l in s.cuff:cl|=set(lev(l,4)[0])
        # 겉면만(목 안쪽 접힘·소매 안단 뺌)
        inn={x for x in lv if lv[x]<8}|cl
        s.T=s.I[~np.isin(s.id[s.I],list(inn)).any(1)];s.A,s.B,s.C=(s.P[s.T[:,k]] for k in range(3));s.tc=cKDTree((s.A+s.B+s.C)/3);s.outv=np.unique(s.T);s.tv=cKDTree(s.P[s.outv])
    def near(s,p):
        """겉면에서 가장 가까운 점과 면 방향"""
        k=s.tc.query(p,40)[1];a,b,c=s.A[k],s.B[k],s.C[k];ab,ac,ap=b-a,c-a,p-a
        d00=(ab*ab).sum(1);d01=(ab*ac).sum(1);d11=(ac*ac).sum(1);d20=(ap*ab).sum(1);d21=(ap*ac).sum(1);de=d00*d11-d01**2+1e-18
        v=(d11*d20-d01*d21)/de;w=(d00*d21-d01*d20)/de;Q=[]
        ins=(v>=0)&(w>=0)&(v+w<=1);best=(9,None,None)
        for i in range(len(k)):
            if ins[i]:q=np.array([1-v[i]-w[i],v[i],w[i]])
            else:
                qs=[]
                for e0,e1 in((0,1),(1,2),(2,0)):
                    X=(a[i],b[i],c[i]);t=np.clip((p-X[e0])@(X[e1]-X[e0])/(((X[e1]-X[e0])**2).sum()+1e-18),0,1);q=np.zeros(3);q[e0]=1-t;q[e1]=t;qs.append(q)
                q=min(qs,key=lambda q:np.linalg.norm(q@np.array([a[i],b[i],c[i]])-p))
            x=q@np.array([a[i],b[i],c[i]]);dd=np.linalg.norm(x-p)
            if dd<best[0]-1e-9:n=q@s.N[s.T[k[i]]];best=(dd,x,n/np.linalg.norm(n))
        return best[1],best[2]
    def wt(s,p):
        d,k=s.tv.query(p,4);w=1/(d+1e-4);m=np.zeros(27)
        for i in range(4):
            for q in range(4):m[s.J[s.outv[k[i]],q]]+=w[i]*s.W[s.outv[k[i]],q]
        return m
def pack(P,Q,W,kk,sm=True):
    P=np.array(P,float);Q=np.array(Q,int);N=np.zeros_like(P)
    for q in Q:
        n=np.cross(P[q[2]]-P[q[0]],P[q[3]]-P[q[1]])
        for v in q:N[v]+=n
    N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    J=np.zeros((len(P),4),int);V=np.zeros((len(P),4))
    for v,m in enumerate(W):
        o=np.argsort(-m)[:4];J[v]=o;V[v]=m[o]/m[o].sum()
    I=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]],1).reshape(-1)
    return{'p':np.round(P,5).ravel().tolist(),'n':np.round(N,3).ravel().tolist(),'j':J.ravel().tolist(),'w':np.round(V,3).ravel().tolist(),'i':I.tolist(),'k':np.round(kk,3).tolist()}
def interp_ring(R,c,th,key):
    a=np.arctan2(R[:,0]-c[0],R[:,2]-c[1]);o=np.argsort(a);a=a[o];R=R[o];a=np.r_[a[-1]-2*np.pi,a,a[0]+2*np.pi];R=np.vstack([R[-1:],R,R[:1]]);return np.array([np.interp(th,a,R[:,k]) for k in range(3)])
def collar(T,par):
    c=(0,.105);ring=lambda k:T.P[T.f[T.NR[k]]]
    R4,R8,R1=ring(4),ring(8),ring(1);nu=par['nu'];P=[];Q=[];W=[];K=[];nv=0
    # 반쪽(앞 가운데 → 뒤 가운데)을 만들고 좌우를 잇는다: u = -1..1, 0 = 뒤
    U=np.linspace(-1,1,2*nu+1);cols=[]
    if par.get('tip') and '_end' not in par:   # 곧은 끝줄이 닿을 어깨 쪽 점: 예전 식으로 한 번 만들어 그 각도의 끝을 읽는다
        q=dict(par);q.pop('tip');A=[];q['_rec']=A;collar(T,q);par=dict(par);par['_end']={sg:min((x for x in A if np.sign(x[1][0])==sg),key=lambda x:abs(x[0]-par['ta']))[1] for sg in(1,-1)}
    for u in U:
        s=1-abs(u);sg=1 if u<0 else -1   # s: 0 앞 → 1 뒤
        s=s**par.get('pw',1.12);col=[];kk=[]
        th=lambda v:sg*((par['t0']+par['spread']*v)*(1-s)+np.pi*s);da=max(0,par['t0']-.045)   # 첫 단추를 풀면 깃 앞 끝이 벌어진 앞판을 따라 옆에서 시작한다
        def P0(v):return interp_ring(R8,c,(th(v)+np.pi)%(2*np.pi)-np.pi,0)
        a0=abs(th(0))-da*(1-s);fr=Sm(1.15,.25,a0);bk=Sm(1.9,2.8,a0)
        w=par['wb']+(par['ws']-par['wb'])*Sm(2.8,1.5,a0)+(par['wt']-par['ws'])*Sm(1.0,.10,a0)
        t4=(th(0)+np.pi)%(2*np.pi)-np.pi;b4=interp_ring(R4,c,t4,0);b1=interp_ring(R1,c,t4,0);out=np.array([np.sin(t4),0,np.cos(t4)])
        h=par['hf']*fr+par['hb']*bk+par['hs']*(1-fr)*(1-bk)
        F=b4+out*.002;yF=b4[1]+h
        # 안쪽: 목 따라 선 받침
        col+=[b1+out*.0005+np.array([0,-.002,0]),np.array([b4[0],b4[1]+h*.3,b4[2]])-out*.0012,np.array([b4[0],b4[1]+h*.8,b4[2]])-out*.0006];kk+=[.72,.80,.92]
        col.append(F+np.array([0,yF-b4[1]+.0004,0])+out*.0008);kk.append(1.)
        if da>.1:   # 풀린 깃: 앞 끝에서 안쪽 받침이 삐져나와 어두운 조각으로 보였다 → 끝으로 갈수록 접힌 선 뒤로 모은다
            q=1.   # 안쪽 면은 front()의 받침 한 장이 맡는다
            for i_,dy in((0,.0060),(1,.0040),(2,.0020)):col[i_]=col[i_]*(1-q)+(col[3]-np.array([0,dy*.5,0])+out*.0016)*q;kk[i_]=.96
        # 겉: 접힌 선에서 바깥으로 말려 옷 위로 눕는다
        nvv=par['nv'];pr=[]
        S=P0(0);x,n=T.near(S+out*.004);
        pts=[]
        # 옷 겉면을 따라 바깥·아래로 걸어간다(앞은 깃 끝 쪽으로 비스듬히)
        dv=.0035;L=w;m=int(np.ceil(L/dv));x=S.copy();
        d0=out*1.+np.array([0,-.9*fr,0]);
        side=np.array([np.cos(t4),0,-np.sin(t4)])*sg*par['tipx']*Sm(.85,.0,a0)   # 깃 끝을 바깥으로 벌림
        x,n=T.near(S);pts=[(x,n)]
        for k in range(m):
            g=d0+side;g=g-n*(g@n);g/=np.linalg.norm(g);y=x+g*(L/m);x,n=T.near(y);pts.append((x,n))
        X=np.array([a for a,_ in pts]);NN=np.array([b for _,b in pts])
        if par.get('tip') and a0<par['ta']:   # 뾰족한 깃: 끝줄을 깃 끝(tip)에서 어깨까지 곧게 긋고, 접힌 선에서 그 끝으로 곧장 내려온다. 걸어간 길이로만 정하면 끝이 꽃잎처럼 둥글다(2026-12-27 사용자: 블레이저와 안 어울린다)
            tx,ty=par['tip'];q_=max(0,(a0-abs(par['t0']))/(par['ta']-abs(par['t0'])));e0=T.near(np.array([tx*np.sign(t4),ty,.205]))[0]
            e1=par['_end'][int(np.sign(e0[0]))];E_=e0*(1-q_)+e1*q_+np.array([0,.0022,0])*np.sin(np.pi*q_)
            sl=np.linalg.norm(E_-e0);R_=par['tr']   # 깃 끝은 살짝 둥글게: 끝에서 R_ 안쪽 줄은 원처럼 짧아진다
            if sl<R_:u_=X[0]-E_;E_=E_+u_/np.linalg.norm(u_)*R_*.62*(1-np.sqrt(max(0,1-(1-sl/R_)**2)))
            m=len(X)-1;bw_=lambda t:np.array([np.sign(t4)*par.get('arc',0)*(t/.16)*np.exp(1-t/.16)*max(0,1-q_*2.5)**2,0,0]);pts=[T.near(X[0]*(1-i/m)+E_*(i/m)+bw_(i/m)) for i in range(m+1)];X=np.array([a for a,_ in pts]);NN=np.array([b for _,b in pts])
        if '_rec' in par:par['_rec'].append((a0,X[-1].copy()))
        for v in np.linspace(0,1,nvv):
            f=v*m;k=min(m-1,int(f));q=X[k]+(X[k+1]-X[k])*(f-k);nn=NN[k]+(NN[k+1]-NN[k])*(f-k);nn/=np.linalg.norm(nn)
            of=par['lift']*(1-v)**1.3+par['gap']+par['roll']*np.sin(np.pi*v)
            pr.append(q+nn*of)
        top=F+np.array([0,yF-b4[1],0])+out*.0045
        pr[0]=pr[0]*.35+(top+out*.004+np.array([0,-.0015,0]))*.65
        col.append(top);kk.append(1.);col+=pr;kk+=[1.]*nvv
        # 두께: 끝에서 아래로 접혀 안으로
        nn=NN[-1];e=X[-1]-X[-2];e/=np.linalg.norm(e)
        col[-1]=col[-1]-e*.0008
        col.append(X[-1]+nn*(par['gap']-.0016)+e*.0006);kk.append(.95);col.append(X[-1]+nn*.0010-e*.0012);kk.append(.62);col.append(X[-1]+nn*.0008-e*.012);kk.append(.5)
        cols.append((col,kk,F))
    M=len(cols[0][0]);C=np.array([a for a,_,_ in cols])
    # 둘레 방향으로 고르게(앞 끝은 고정)
    for it in range(par['smooth']):
        D_=C.copy();D_[1:-1]=C[1:-1]+.5*((C[:-2]+C[2:])/2-C[1:-1]);w_=np.ones(len(C));w_[:2]=w_[-2:]=0;w_[2]=w_[-3]=.4;C=C+(D_-C)*w_[:,None,None]
    FOLD[:]=[C[:,3].copy()]
    # 앞 모서리 두께: 양 끝 열을 한 번 더 접어 넣는다
    def endcap(c0,c1):
        e=c0-c1;e/=np.linalg.norm(e,axis=1)[:,None]+1e-9;o=c0.copy();o[4:-3]=c0[4:-3]+e[4:-3]*.0004
        dn=[];
        for k in range(M):
            x,n=T.near(c0[k]);dn.append((x,n))
        z=c0.copy()
        for k in range(4,M-1):
            x,n=dn[k];z[k]=x+n*(min(.0009,max(.0004,(c0[k]-x)@n)) if 'under' not in par else -.0008)-(np.array([-np.sign(c0[8,0]),0,0])*par['under'] if 'under' in par else e[k]*.001)
        if 'under' in par:   # 벽 아랫줄은 그 높이의 앞 모서리보다 늘 깃 안쪽: 만나는 자리에서 벽이 각진 그늘로 드러났다
            o_=np.argsort(c0[4:M-3,1]);E_=np.abs(c0[4:M-3][o_]);sg_=np.sign(c0[8,0])
            for k in range(4,M-1):z[k,0]=sg_*(max(abs(z[k,0])-par['under'],np.interp(z[k,1],E_[:,1],E_[:,0]))+par['under']*float(np.interp(k,[8,12],[1,.12])))
        return z
    if 'under' in par:   # 끝단 접힘은 앞 모서리에서 깃 안쪽으로 물린다: 그대로 두면 깃 끝 옆에 가는 선으로 비친다
        for i_ in range(3):C[i_][-2:]=C[3][-2:];C[-1-i_][-2:]=C[-4][-2:]
    zA,zB=endcap(C[0],C[1]),endcap(C[-1],C[-2]);G=np.vstack([zA[None],C,zB[None]]);nU=len(G);kA=np.array(cols[0][1])
    P=G.reshape(-1,3);K=np.tile(kA,nU).reshape(nU,M);kc=1. if par['t0']>.1 else .7;K[0]*=kc;K[-1]*=kc
    for a in range(nU-1):
        for b in range(M-1):Q.append([a*M+b,(a+1)*M+b,(a+1)*M+b+1,a*M+b+1])
    Q=np.array(Q)
    # 바깥을 보게
    v=nU//2*M+7;q=Q[(nU//2)*(M-1)+6];n=np.cross(P[q[2]]-P[q[0]],P[q[3]]-P[q[1]]);
    if n@np.array([0,.5,-1])<0:Q=Q[:,::-1]
    K=K.ravel()
    if par.get('tip'):   # 깃 받침 앞: 벌어진 두 깃 사이로 목살이 실처럼 비치지 않게 받침 띠를 한 장 댄다
        B=[];nb,nr_=13,5;o=len(P);tm=.24
        for r in range(nr_):
            for i in range(nb):
                th=-tm+2*tm*i/(nb-1);b4=interp_ring(R4,c,th,0);ot=np.array([np.sin(th),0,np.cos(th)]);v=r/(nr_-1);B.append(b4+ot*(.0016*min(1,v*2)-.0012*max(0,1-v*2)+(par['gap']-col_gap)*.9)+np.array([0,-.0150+(.0150+par['hf']+.0006)*v,0]))
        P=np.vstack([P,B]);K=np.r_[K,np.full(len(B),.95)];Qb=[[o+r*nb+i,o+r*nb+i+1,o+(r+1)*nb+i+1,o+(r+1)*nb+i] for r in range(nr_-1) for i in range(nb-1)];Q=np.vstack([Q,Qb])
    W=[T.wt(p) for p in P];return pack(P,Q,W,K)
col_gap=.0042
def front(T,par):
    """앞단: 옷 앞면을 따라가는 납작한 띠 + 단추"""
    hw=par['hw'];y0=T.P[T.f[T.NR[6]]];y0=y0[np.argmax(y0[:,2])][1]+.001;y0+=0 if par.get('one') or par.get('y1') else .0085;y1=par.get('y1') or T.P[:,1].min()+.0022;ny=par['ny'];xs=[-hw-.0024,-hw,-hw+.0016,-hw*.40,-.0004,.0004,hw*.40,hw-.0016,hw,hw+.0024];of=[-.0016,par['th']*.62,par['th'],par['th'],par['th'],par['th'],par['th'],par['th'],par['th']*.62,-.0016];kk=[.60,.88,1,1,.96,.96,1,1,.88,.60];sy,sh_,sw=par.get('slit',(.3905,.0360,.0300));one=par.get('one');
    if not one:of[0]=of[-1]=-.0038;kk[0]=kk[-1]=.80
    if one:of[0]=of[-1]=-.0045;kk[0]=kk[1]=.96   # 옆선이 천과 거의 같은 높이라 점선처럼 끊겼다: 더 깊이 묻고 가장자리 그늘을 뺀다
    slit=lambda y:sw*max(0,(sy-y)/sh_)**(1. if one else 2.1)   # 밑단 가운데가 갈라져 벌어진다(char.js uNt와 같은 식)
    vy,vh,va=par.get('open',(0,1,0));opn=lambda y:va*max(0,(y-vy)/vh) if va else 0   # 첫 단추를 푼 앞판: 두 판이 앞단째 좌우로 벌어진다(char.js 와 같은 식)
    P=[];K=[];Q=[]
    for j,y in enumerate(np.linspace(y0,y1,ny)):
        for x,o,k in zip(xs,of,kk):
            wv=slit(y);x=x+opn(y)+(wv if one else np.sign(x)*wv*(1-.35*abs(x)/hw));q,n=T.near(np.array([x,y,.21]));q=np.array([x,y,q[2]]) if abs(q[1]-y)<.004 else q;e=1 if 0<j<ny-1 else .15;P.append(q+np.array([0,.1,1])/1.005*(o*e if o>0 else o));K.append(k)
    m=len(xs)
    P=np.array(P).reshape(ny,m,3)
    for it in range(6):P[1:-1]+=.5*((P[:-2]+P[2:])/2-P[1:-1])
    P=P.reshape(-1,3)
    for j in range(ny-1):
        for i in range(m-1):
            if i==4 and not one and np.linspace(y0,y1,ny)[j+1]<sy:continue   # 갈라진 틈
            Q.append([j*m+i,(j+1)*m+i,(j+1)*m+i+1,j*m+i+1])
    if va:   # 밑에 깔린 오른쪽 판의 앞단: 왼쪽 앞단 밑에서 나와 반대로 벌어진다
        P=list(P);o=len(P);n2=18;xr=[-hw-.0024,-hw,-hw+.0016,-hw*.4,hw*.4,hw-.0016,hw,hw+.0010];ofr=[-.0030,.0010,.0018,.0018,.0018,.0018,.0010,-.0050]
        G2=[]
        for y in np.linspace(y0,vy+.008,n2):
            for x,of_ in zip(xr,ofr):
                x=x-opn(y);q,n=T.near(np.array([x,y,.21]));q=np.array([x,y,q[2]]) if abs(q[1]-y)<.004 else q;G2.append(q+np.array([0,.1,1])/1.005*of_)
        m2=len(xr);G2=np.array(G2).reshape(n2,m2,3)
        for it in range(6):G2[1:-1]+=.5*((G2[:-2]+G2[2:])/2-G2[1:-1])
        P+=list(G2.reshape(-1,3));K+=[.96,.96,1,1,1,1,.88,.60]*n2
        Q+=[[o+j*m2+i,o+(j+1)*m2+i,o+(j+1)*m2+i+1,o+j*m2+i+1] for j in range(n2-1) for i in range(m2-1)]
    if va:   # 두 앞단 윗끝을 깃 밑까지 잇는다(깃과 앞단 사이로 살이 비쳤다)
        P=list(P);K=list(K)
        FT={};LN=[];FQ=[]
        for o0,m3,sg in((0,m,1),(o,m2,-1)):
            # 앞단 가장자리가 그대로 깃 받침이 되어 깃의 접힌 선까지 이어진다(따로 끊으면 그 사이로 살이 비친다)
            F_=FOLD[0] if sg>0 else FOLD[0][::-1];ar=np.r_[0,np.cumsum(np.linalg.norm(np.diff(F_[:20],axis=0),axis=1))];pr=o0;sl=va/vh
            B0=np.array([P[o0+i] for i in range(m3)]);e_=0 if sg>0 else m3-1;xi=B0[1 if sg>0 else m3-2]
            GR=[];ofs=of if sg>0 else ofr;wall=-ofs[e_]
            for r in range(1,8):
                t=r/7;o1=len(P);hs=[]
                for i in range(m3):
                    b=B0[i];d=np.linalg.norm(b-xi)*np.sign((b[0]-xi[0])*sg);sk=(of if sg>0 else ofr)[i];d=max(0,d)
                    g=np.array([np.interp(d,ar,F_[:20,k]) for k in range(3)]);h_=np.array([g[0],0,g[2]-.105]);h_/=np.linalg.norm(h_);g=g-h_*((.0010+max(0,-sk)*.5) if i==e_ else (.0004 if d<.012 else -.0012))-np.array([0,.0012,0])
                    L=np.linalg.norm(g-b);dr=np.array([sg*sl,1,-.45]);dr/=np.linalg.norm(dr);c=b+dr*L*.5
                    P.append(b*(1-t)**2+c*2*t*(1-t)+g*t*t);K.append(K[o0+i]);nn=np.array([0,.1,1])*(1-t)+h_*t;hs.append(nn/np.linalg.norm(nn))
                GR.append((o1,hs,t))
                Q+=[[o1+i,pr+i,pr+i+1,o1+i+1] for i in range(m3-1)];pr=o1
            # 안단: 앞단 안쪽 면. 가장자리에서 안으로 접혀 깃 받침까지 올라간다(없으면 벌어진 목 안이 비어 어둡게 보인다)
            rows=[(o0+j*m3,[np.array([0,.0995,.995])]*m3,0.) for j in range((ny if sg>0 else n2)) if P[o0+j*m3+e_][1]>vy+.004][::-1];pf=None
            ci=list(range(m3-1)) if sg>0 else list(range(m3-1,0,-1))
            for o1,hs,t in rows:
                of1=len(P);LN+=[(of1+q,sg) for q in range(len(ci))];FQ.append((len(Q),len(Q)+(len(ci)-1 if pf is not None else 0)))
                for i in ci:
                    dp=(wall+max(ofs[i],-wall))*(1-.55*t) if i!=e_ else 0
                    P.append(P[o1+i]-hs[i]*dp-np.array([0,.0030*t**4,0]));K.append(.93)
                if pf is not None:Q+=[[of1+q,of1+q+1,pf+q+1,pf+q] if sg>0 else [of1+q+1,of1+q,pf+q,pf+q+1] for q in range(len(ci)-1)]
                pf=of1
            FT[sg]=(o0,ci,pf,B0,xi,GR,e_)
        # 깃 받침 안쪽 면: 왼 앞단 가장자리에서 목 뒤를 돌아 오른 앞단 가장자리까지 한 장
        Fc=FOLD[0];R1=T.P[T.f[T.NR[1]]];nc=len(Fc);al=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Fc,axis=0),axis=1))];NRW=7;oL=len(P)
        for c_ in range(nc):
            f=Fc[c_];d,sg=(al[c_],1) if al[c_]<al[-1]/2 else (al[-1]-al[c_],-1);a=np.arctan2(f[0],f[2]-.105);h_=np.array([np.sin(a),0,np.cos(a)])
            b1=interp_ring(R1,(0,.105),a,0)+np.array([0,-.009,0])+h_*.0030
            o0,ci,pf,B0,xi,GR,e_=FT[sg];fr_=np.array([P[pf+q] for q in range(len(ci))]);df=np.r_[0,np.cumsum(np.linalg.norm(np.diff(fr_[:,[0,2]],axis=0),axis=1))]
            bf=np.array([np.interp(d,df,fr_[:,k]) for k in range(3)]);w=Sm(.012,.040,d);bot=bf*(1-w)+b1*w;top=f-h_*.0001;bot=bot-np.array([0,.0022,0])*Sm(.008,.022,d)   # 위는 접힌 선과 같은 점, 아래는 안단과 겹치게
            for r in range(NRW+1):
                t=r/NRW;L=np.linalg.norm(top-bot);dr=np.array([sg*sl,1,-.45]);dr/=np.linalg.norm(dr);cc=(bot+dr*L*.5)*(1-w)+((top+bot)/2-h_*.0030)*w
                p=bot*(1-t)**2+cc*2*t*(1-t)+top*t*t
                if c_ in(0,nc-1):   # 앞 끝은 앞단 가장자리(안쪽 벽)와 같은 곡선
                    e0=[P[pf]]+[P[g_[0]+e_] for g_ in GR];x_=t*(len(e0)-1);k_=min(int(x_),len(e0)-2);p=np.array(e0[k_])+(np.array(e0[k_+1])-np.array(e0[k_]))*(x_-k_)
                P.append(p);K.append(.90+.07*t)
                if d<.040 and r<NRW-1:LN.append((len(P)-1,sg))
        for c_ in range(nc-1):
            for r in range(NRW):a_=oL+c_*(NRW+1)+r;Q.append([a_,a_+1,a_+NRW+2,a_+NRW+1])
        q=Q[-NRW*(nc//2)];n_=np.cross(np.array(P[q[2]])-P[q[0]],np.array(P[q[3]])-P[q[1]]);ce=np.array(P[q[0]])
        if n_@np.array([-ce[0],0,.105-ce[2]])<0:
            k0=len(Q)-NRW*(nc-1);Q[k0:]=[x[::-1] for x in Q[k0:]]
    if va:   # 안단은 몸 쪽을 보게
        for a_,b_ in FQ:
            for k in range(a_,b_):
                q=Q[k];n_=np.cross(np.array(P[q[2]])-P[q[0]],np.array(P[q[3]])-P[q[1]])
                if n_[2]>0:Q[k]=q[::-1]
    pl=pack(P,Q,[T.wt(p) for p in P],np.array(K))
    if va:   # 안쪽 면은 빛을 등져 검게 칠해진다: 옆 천과 같은 밝기가 되게 법선을 앞으로 기울인다
        nn=np.array(pl['n']).reshape(-1,3)
        for v_,sg in LN:n_=nn[v_]*.25+np.array([-sg*.45,.25,.75]);nn[v_]=n_/np.linalg.norm(n_)
        pl['n']=np.round(nn,3).ravel().tolist()
    B=[];BQ=[];BW=[];BK=[]
    for y in par['by']:
        q,n=T.near(np.array([0,y,.21]));q=q+n*(par['th']-.0002);u=np.array([1.,0,0]);v=np.cross(n,u);v/=np.linalg.norm(v);w=T.wt(q);r=par['br'];o=len(B);NA=16
        prof=[(1.02,0,.55),(1.02,.22,.82),(.95,.40,.96),(.78,.54,1.),(.50,.63,1.),(.22,.67,1.)]
        for a,h,k in prof:
            for i in range(NA):t=i/NA*2*np.pi;B.append(q+(u*np.cos(t)+v*np.sin(t))*r*a+n*r*h);BW.append(w);BK.append(k)
        for j in range(len(prof)-1):
            for i in range(NA):a,b=o+j*NA+i,o+j*NA+(i+1)%NA;BQ.append([a,b,b+NA,a+NA])
        l=o+(len(prof)-1)*NA
        for i in range(NA//2-1):BQ.append([l+i,l+i+1,l+NA-2-i,l+NA-1-i])   # 가운데도 사각형 줄로
    return pl,pack(B,BQ,BW,np.array(BK))
def cuffs(T,par):
    """소매는 새 격자(n2)에서 팔 축을 두른 곧은 통이라 단도 같은 축·같은 반지름으로 두른다. 무게는 밑의 소매 천에서 그 자리 것을 받는다"""
    sys.path.insert(0,H+'/../../n2');from body import AX;P=[];Q=[];W=[];K=[];te,r0,r1=par['tube'];NT=par['nt'];wd=par['w'];O=par['out']
    for sg in(1,-1):
        m=np.array([sg,1,1]);o=len(P);tip=te+.0016;R=lambda d:r1+(r0-r1)*max(d,0)/te
        # (끝에서의 거리 = 소매 위쪽 +, 반지름 더하기, 밝기)
        prof=[(.016,-.0095,.45),(.004,-.0085,.6),(-.0012,-.0060,.85),(-.0026,O*.35,.97),(-.0010,O*.92,1.),(.0035,O*1.05,1.),(wd*.5,O*1.0,1.),(wd-.0035,O*1.10,1.),(wd-.0002,O*.95,.98),(wd+.0012,O*.45,.85),(wd-.0004,-.0006,.55)]
        if par.get('rigid'):   # 짧은 소매: 단이 겨드랑이에 닿아 점마다 다른 무게를 받으면 찢긴 듯 접힌다. 같은 각도는 한 무게로, 둘레로도 고르게
            RW=np.array([np.mean([T.wt(AX.ring(tip-d_,np.array([i/NT*2*np.pi]),R(d_))[0]*m) for d_ in(.003,.008,.014)],0) for i in range(NT)]);RW/=RW.sum(1)[:,None]
            for it in range(14):RW=(np.roll(RW,1,0)+2*RW+np.roll(RW,-1,0))/4
            RW=RW*(1-par['rigid'])+RW.mean(0)*par['rigid']
            CW.append((np.array([[AX.ring(tip-d_,np.array([i/NT*2*np.pi]),R(d_))[0]*m for i in range(NT)] for d_ in np.arange(0,.0361,.003)]).reshape(-1,3),np.repeat(np.arange(0,.0361,.003),NT),np.tile(np.arange(NT),13),RW))
        for d,a,k in prof:
            for i in range(NT):
                t=i/NT*2*np.pi;u_=np.array([t]);P.append(AX.ring(tip-d,u_,R(d)+a)[0]*m);W.append(RW[i] if par.get('rigid') else T.wt(AX.ring(tip-min(max(d,.003),.009),u_,R(d))[0]*m));K.append(k)
        for j in range(len(prof)-1):
            for i in range(NT):a,b=o+j*NT+i,o+j*NT+(i+1)%NT;Q.append([a,b,b+NT,a+NT])
        q=Q[-NT*5];nn=np.cross(P[q[2]]-P[q[0]],P[q[3]]-P[q[1]]);c=AX.at(te)*m
        if nn@(P[q[0]]-c)<0:
            k0=len(Q)-NT*(len(prof)-1);Q[k0:]=[x[::-1] for x in Q[k0:]]
    return pack(P,Q,W,np.array(K))
col=dict(nu=26,nv=8,t0=.012,spread=.0,wb=.024,ws=.026,wt=.043,hf=.0035,hs=.0060,hb=.0085,lift=.0085,gap=.0042,roll=.0022,tipx=.55,smooth=2,tip=(.0475,.5665),ta=1.30,tr=.0105,pw=1.5,arc=.0042,under=.0045)   # 두 깃은 목 앞 가운데 한 점에서 만나 ∧로 벌어진다(실제 셔츠처럼). arc는 만나는 자리의 둥글기, under는 앞 모서리 벽을 깃 밑으로 물리는 길이
fr=dict(hw=.0135,th=.0030,ny=40,by=[.553,.492,.431],br=.0088)
OUT={};CW=[];FOLD=[]
OPEN=(0.5420,0.0580,0.0435);colo=dict({k:v for k,v in col.items() if k not in('tip','ta','tr','pw','arc','under')},lift=.0065,smooth=3,t0=0.540,tipx=1.10,wt=0.0470,gap=0.0042)   # 빼 입는 오버핏은 깃 자리 단추만 푼다(앞단 단추는 다 채운다)
fro=dict(fr,ny=52,by=[.541,.481,.421,.360],open=OPEN,slit=(.3420,.0570,.0090),one=1)   # 오버핏: 앞단이 달린 왼쪽 판이 통째로 위에 겹치고, 오른쪽 판이 그 밑에서 비스듬히 벌어진다(각진 모서리). char.js uNt 2와 같은 식
for k,t,cu in(('반팔셔츠','반팔티',dict(nt=40,w=.0215,out=.0042,tube=(.0970,.0386,.0414))),('셔츠','긴팔티',dict(nt=40,w=.0230,out=.0036,tube=(.1790,.0386,.0374))),('반팔셔츠|o','오버반',dict(nt=44,w=.0215,out=.0036,tube=(.1190,.0408,.0428),rigid=.45)),('셔츠|o','오버긴',dict(nt=44,w=.0290,out=.0052,tube=(.1700,.0412,.0420)))):
    T=Tee(D[t]);cg=collar(T,colo if t[:2]=='오버' else col);pl,bt=front(T,fro if t[:2]=='오버' else fr);OUT[k]={'깃':cg,'깃조끼':collar(T,dict(col,gap=.0265,lift=.0,roll=.001,wt=.040)),'깃자켓':collar(T,dict(col,gap=.0168,lift=.0060,roll=.0026,wt=.036,ws=.024,tipx=.40)),'앞단':pl,'단추':bt,'소매단':cuffs(T,cu)}
    print(k,{a:len(b['i'])//6 for a,b in OUT[k].items()})
# 카라티(2026-12-27): 반팔티 몸판 + 부드러운 작은 깃 + 짧은 앞단(단추 둘). 소맷단 골은 char.js KNG가 그린다
T=Tee(D['반팔티']);cp=dict({k:v for k,v in col.items() if k not in('tip','ta','tr','arc','pw','under')},t0=.045,smooth=3,wb=.021,ws=.023,wt=.036,hf=.0020,hs=.0040,hb=.0060,lift=.0052,gap=.0036,roll=.0026,tipx=.75);pl,bt=front(T,dict(hw=.0125,th=.0026,ny=14,by=[.561,.531],br=.0072,y1=.5090,slit=(0,1,0)));OUT['카라티']={'깃':collar(T,cp),'깃조끼':collar(T,dict(cp,gap=.0265,lift=.0,roll=.001,wt=.034)),'앞단':pl,'단추':bt};print('카라티',{a:len(b['i'])//6 for a,b in OUT['카라티'].items()})
TT={'카라티':'반팔티','반팔셔츠|o':'오버반','셔츠|o':'오버긴','반팔셔츠':'반팔티','셔츠':'긴팔티'}
def ga(b,k):   # 여자 체형으로 옮길 때의 팔 몫: 밑에 있는 티에서 받는다
    d=D[TT[k]];D_,j=cKDTree(np.array(d['p'],float).reshape(-1,3)).query(np.array(b['p'],float).reshape(-1,3),4);w=1/(D_+.004)**2;return (np.array(d['g'],float)[j]*w).sum(1)/w.sum(1)
def b64(a,ty):return base64.b64encode(np.array(a,ty).tobytes()).decode()
R={k:{a:{'p':b64(np.round(np.array(b['p'])*16384),'<i2'),'n':b64(np.round(np.array(b['n'])*127),'i1'),'j':b64(b['j'],'u1'),'w':b64(np.round(np.array(b['w'])*255),'u1'),'i':b64(b['i'],'<u2'),'k':b64(np.round(np.array(b['k'])*255),'u1'),'g':b64(np.round(np.clip(ga(b,k),0,1)*255),'u1')} for a,b in v.items()} for k,v in OUT.items()}
f=os.path.join(H,'../../n1game.json');G=json.load(open(f));G['shirt2']=R
# 짧은 오버핏 소매의 끝 천은 단과 같은 무게로(다르면 팔을 앞으로 들 때 단과 천 사이가 벌어진다)
tp=G['n2']['tops']['오버반'];d_=D['오버반'];Pq=np.array(d_['p'],float).reshape(-1,3);Jq=np.array(d_['j']).reshape(-1,4);Wq=np.array(d_['w'],float).reshape(-1,4);ar=np.frombuffer(base64.b64decode(tp['arms']),'<i2')/8192;M=np.zeros((len(Pq),27));np.add.at(M,(np.arange(len(Pq))[:,None],Jq),Wq);M/=M.sum(1)[:,None]
for X,dd,ii,RW in CW:
    e,k=cKDTree(X).query(Pq);u=(e<.016)*Sm(1.998,2.030,ar);fw=Sm(.030,.016,dd[k])*u;M+=(RW[ii[k]]-M)*fw[:,None]
o=np.argsort(-M,1)[:,:4];Wn=np.take_along_axis(M,o,1);Wn/=Wn.sum(1)[:,None];Wi=np.round(Wn*255).astype(int);Wi[:,0]+=255-Wi.sum(1);tp['j']=b64(o.ravel(),'u1');tp['w']=b64(Wi.ravel(),'u1')
json.dump(G,open(f,'w'),ensure_ascii=False,separators=(',',':'));print('n1game.json 셔츠',len(json.dumps(R)))
