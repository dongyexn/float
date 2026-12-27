"""바시티 자켓(아우터, 2026-12-27). 티 위에 덧입는 앞 열린 겉옷: 몸판(오버핏·짧은 기장) + 시보리(목·소매·밑단) + 어깨 흰 띠.
   겉면은 옷과 같은 식(body.field)·같은 격자(body.grid). 앞 가운데 줄을 좌우로 벌려 연 뒤, 바깥 겹과 안 겹을 둘레 한 줄(밑단→앞단→목)로 잇는다.
   무게는 티와 같은 식(weights.py)을 자켓 모양에서 다시 풀고, 보조 뼈 움직임은 몸의 것(n2.arm)을 그대로 쓴다. 결과: char/n1game.json의 outer. 실행: python3 jacket.py (무게 다듬기에 torch 필요, 모양이 같으면 smooth_cache.npz에서 읽는다)"""
import numpy as np,json,os,base64,sys
from scipy.spatial import cKDTree
from body import *
from weights import FL,midsym,pack4
H=os.path.dirname(os.path.abspath(__file__));GJ=H+'/../n1game.json'
P_=dict(hem=.3330,rib=.3560,open=[(.33,.0400),(.38,.0370),(.50,.0310),(.60,.0270),(.66,.0250)],th=.0052,sl=.0462,cuff=.0405,te=.1815,cl=.0225)
import cloth as C
T0=C.TEE;_y=np.array([.300,.330,.350,.3565,.3610,.3680,.3800,.4000,.4300,.4600,.4900,.5200,.5500,.5750,.5980,.6170,.6320,.6470])
_b=np.interp(_y,[.33,.3565,.3610,.3680,.380,.40,.46,.55,.60,.65],[.0120,.0120,.0165,.0215,.0235,.0235,.0205,.0150,.0110,.0090])
_t=np.clip(_y,.345,.70)
JK=Torso(_y,T0.A(_t)+_b*.92,T0.F(_t)+_b*.80,T0.B(_t)-_b*.72,np.full(len(_y),2.45))
def geoN(X,Q):
    N=np.zeros_like(X);fn=np.cross(X[Q[:,2]]-X[Q[:,0]],X[Q[:,3]]-X[Q[:,1]])
    for k in range(4):np.add.at(N,Q[:,k],fn)
    return N/(np.linalg.norm(N,axis=1)[:,None]+1e-12)
def build():
    p=P_;nh=36;hs=10;ht=10;te=p['te'];ra=lambda t:0*t+p['sl'];kf=lambda q:.026+.014*sm(-.036,.036,AX.side(q))
    f=field(JK,p['sl'],p['sl'],0.,False,False,yoke=(.0500,.0580),kb=kf)
    ya,yb=.472,.590;low=np.array([p['hem'],.3388,.3446,.3504,p['rib'],.3600,.3655,.3725]);j1=7
    ys=np.r_[low,np.linspace(.3725,ya,j1+1)[1:-1],np.linspace(ya,yb,ht+1)];j0=len(low)+j1-1
    # 목: 솔기 고리 O(옷 겉면) → 시보리 윗선 T(티 목 시보리 바깥)
    O=C.ncurve(f,.5895,.6300,.6180);sk=C._SK;T=C.ncurve(sk,.6085,.6480,.6360,gap=.0126)
    def ev(L):s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))];u=np.linspace(0,s[-1],nh+1);q=np.stack([np.interp(u,s,L[:,k]) for k in range(3)],1);q[[0,-1],0]=0;return q
    O,T=ev(O),ev(T)
    ts=np.r_[np.linspace(.048,.148,9),.1560,.1592,.1625,.1690,.1755,te]
    M,G,rows,dr=grid(f,JK,nh,hs,ys,None,ts,ra,[O],j0=j0,upn=6,ht=ht);nlow=6
    fix=set(G[-1])|set(rows[-1])|{i for r in rows[-7:] for i in r}
    for r in range(nlow):
        fix|=set(G[r])
    PH=np.deg2rad(-45)-np.arange(len(dr))*2*np.pi/len(dr)
    relax(M,f,fix)
    # 소매: 시보리 위로 살짝 부푼다
    def rs(t):return p['sl']+np.interp(t,[.06,.10,.135,.150,.1560,.1592,.1625,.20],[0,-.0010,.0012,.0008,-.0030,p['cuff']-p['sl']+.0004,p['cuff']-p['sl'],p['cuff']-p['sl']])
    for a,r in enumerate(rows[1:]):
        P=np.array([M.V[i] for i in r]);t,_=AX.q(P);k=sm(.055,.090,t)*sm(.010,.034,JK.d(P))
        for q,i in enumerate(r):
            v=M.V[i];c=AX.at(t[q]);d=v-c;l=np.linalg.norm(d);M.V[i]=c+d/l*(l*(1-k[q])+rs(t[q])*k[q])
    for r,t in zip(rows[-7:],ts[-7:]):
        q=AX.ring(t,PH,rs(t)+0*PH)
        for k,i in enumerate(r):M.V[i]=q[k]
    # 목 시보리 줄
    d=T-O;tg=np.gradient(O,axis=0);tg[[0,-1],1:]=0;n=np.cross(d,tg);n/=np.linalg.norm(n,axis=1)[:,None];ph=np.linspace(0,np.pi,nh+1);out=np.stack([np.sin(ph),0*ph+.4,np.cos(ph)],1);n*=np.sign((n*out).sum(1))[:,None];CR=[]
    for s,h in((.03,.0030),(.12,.0042),(.34,.0046),(.58,.0040),(.80,.0024),(1.,0.)):
        CR.append([M.add(q,'k') for q in O+d*s+n*h])
    rw=[list(r) for r in G]+CR
    for A,B in zip(rw[len(G)-1:],rw[len(G):]):
        for i in range(nh):M.Q.append([A[i],A[i+1],B[i+1],B[i]])
    NR=len(rw);hol=lambda j,i:j0<j<j0+ht and i0<i<i0+hs;i0=nh//2-hs//2
    # 앞을 연다: 앞쪽 줄을 겉면을 따라 옆으로 모은다
    kc=i0-1;py,po=np.array(p['open']).T
    for j in range(NR):
        L=np.array([M.V[rw[j][i]] for i in range(kc+1)]);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))];x0=np.interp(L[0,1],py,po);so=np.interp(x0,L[:,0],s);u=s/s[-1];u=so+(s[-1]-so)*u
        for i in range(kc+1):M.V[rw[j][i]]=np.array([np.interp(u[i],s,L[:,k]) for k in range(3)])
    used=sorted({i for q in M.Q for i in q});mp={k:i for i,k in enumerate(used)};X=np.array([M.V[i] for i in used]);Q=np.array([[mp[i] for i in q] for q in M.Q]);tag=[M.tag[i] for i in used];rw=[[mp.get(i,-1) for i in r] for r in rw];rows=[[mp[i] for i in r] for r in rows]
    # 방향: 겉이 밖
    N=grad(f,X);Q=C.orientfix(X,N,Q,np.array([t[:1] in('t','a','h') for t in tag]));mid=np.zeros(len(X),bool);mid[[r[-1] for r in rw]]=1
    def nrm(X,Q):
        g=np.zeros_like(X);fn=np.cross(X[Q[:,2]]-X[Q[:,0]],X[Q[:,3]]-X[Q[:,1]])
        for k in range(4):np.add.at(g,Q[:,k],fn)
        g[np.abs(X[:,0])<1e-6,0]=0;return g/(np.linalg.norm(g,axis=1)[:,None]+1e-12)
    No=nrm(X,Q);Qo=Q.copy();X=list(X);Q=Q.tolist();n0=len(X)
    # 접힌 단: 둘레 한 줄(뒤 가운데 밑단 → 앞 → 뒤 가운데 목) 바깥 → 안
    path=[rw[0][i] for i in range(nh,-1,-1)]+[rw[j][0] for j in range(1,NR)]+[rw[NR-1][i] for i in range(1,nh+1)]
    PX=np.array([X[i] for i in path]);tg=np.gradient(PX,axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None];PN=No[path];e=np.cross(tg,PN);e/=np.linalg.norm(e,axis=1)[:,None]
    c=np.array([.10,.46,ZC]);e*=np.sign((e*(PX-np.array([[.07,.46,ZC]]))).sum(1))[:,None]
    for a in(0,-1):PN[a,0]=0;e[a,0]=0
    src=list(range(n0));inner=[0.]*n0;th=p['th'];S=[path]
    for de,dn,nn_ in((.0014,.0010,0),(.0014,th-.0014,0),(0.,th,1.)):
        r=[]
        for k,i in enumerate(path):X.append(PX[k]+e[k]*de-PN[k]*dn);src.append(i);inner.append(nn_);r.append(len(X)-1)
        S.append(r)
    for A,B in zip(S,S[1:]):
        for k in range(len(path)-1):Q.append([A[k],A[k+1],B[k+1],B[k]])
    # 안 겹: 앞단 안쪽 여섯 줄, 밑단·목 안쪽
    inn={i:S[-1][k] for k,i in enumerate(path)}
    def iv(j,i):
        v=rw[j][i]
        if v not in inn:X.append(np.array(X[v])-No[v]*th);src.append(v);inner.append(1.);inn[v]=len(X)-1
        return inn[v]
    for j in range(NR-1):
        for i in range(nh):
            if (i<6 or j<7 or j>=NR-4) and not any(rw[a][b]<0 for a,b in((j,i),(j,i+1),(j+1,i),(j+1,i+1))) and not(j0<=j<j0+ht and i0<=i<i0+hs):Q.append([iv(j,i),iv(j,i+1),iv(j+1,i+1),iv(j+1,i)])
    # 소매 끝
    pr=rows[-1]
    for t,rr in((te+.0014,-.0012),(te+.0014,-.0044),(te-.0008,-.0056),(te-.022,-.0050)):
        q=AX.ring(t,PH,p['cuff']+rr+0*PH);r=[]
        for k in range(len(pr)):X.append(q[k]);src.append(rows[-1][k]);inner.append(.0 if t>te else 1.);r.append(len(X)-1)
        for k in range(len(pr)):Q.append([pr[k],pr[(k+1)%len(pr)],r[(k+1)%len(pr)],r[k]])
        pr=r
    X=np.array(X);Q=np.array(Q);src=np.array(src);inner=np.array(inner);NN=np.vstack([No,np.zeros((len(X)-n0,3))]);Q=C.orientfix(X,NN,Q,np.arange(len(X))<n0);N=nrm(X,Q)
    # 칠할 자리
    t,rr=AX.q(X);arm=np.zeros(len(X),bool);arm[[i for r in rows[1:] for i in r]]=1;arm=arm[src]
    dc=np.where(arm,te-t,.2);dc[n0:]=np.where(arm[n0:],np.minimum(dc[n0:],np.maximum(te-t[n0:],0)),.2)
    hv=X[rows[0]];D=np.min(np.linalg.norm(X[:,None]-hv[None],axis=2),axis=1);Ds=np.where(arm,D,-D)   # 진동선에서 잰 거리(+ 소매)
    cv=np.full(len(X),-.05);zz=len(G)-1
    for j in range(NR):
        for i in range(nh+1):
            v=rw[j][i]
            if v>=0:
                b=rw[zz][i];cv[v]=(1 if j>zz else -1)*np.linalg.norm(X[v]-X[b]) if abs(j-zz)<5 else -.05
    cv=cv[src]
    cs=(X-AX.at(t));up=AX.up(t);ang=np.stack([cs[:,2],(cs*up).sum(1)],1);ang/=np.linalg.norm(ang,axis=1)[:,None]+1e-9
    return dict(Qo=Qo,X=X,N=N,Q=Q,src=src,inner=inner,arm=arm,dc=dc,Ds=Ds,cv=cv,ang=ang,rw=rw,rows=rows,n0=n0,G=len(G),f=f,j0=j0)

b64=lambda a,t:base64.b64encode(np.asarray(a).astype(t).tobytes()).decode();P16=lambda a:b64(np.round(np.asarray(a).ravel()*16384),'<i2');N8=lambda a:b64(np.round(np.asarray(a).ravel()*127),'i1');W8=lambda a:b64(np.round(np.asarray(a).ravel()*255),'u1');tri=lambda Q:np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]],1).reshape(-1)
U=lambda s,t:np.frombuffer(base64.b64decode(s),t)
def cloth(t):   # n1game.json에 담긴 옷·몸 읽기
    n=len(U(t['p'],'<i2'))//3;W=np.zeros((n,27));np.add.at(W,(np.arange(n)[:,None],U(t['j'],'u1').reshape(-1,4)),U(t['w'],'u1').reshape(-1,4)/255.);return U(t['p'],'<i2').reshape(-1,3)/16384.,U(t['n'],'i1').reshape(-1,3)/127.,W/W.sum(1)[:,None],U(t['g'],'u1')/255.,(U(t['arms'],'<i2')/8192. if 'arms' in t else None)
def weightsOf(b,J):
    """티와 같은 무게 식을 자켓 모양에서 다시 푼다. 가까운 티 점에서 받아 쓰면 겨드랑이에서 팔 쪽과 옆구리 쪽 무게가 섞여 팔을 들 때 찢긴다"""
    import weights as WT
    q=J['n2']['body'];bx=U(q['p'],'<i2').reshape(-1,3)/16384.;m=bx[:,0]>=-1e-5;WT.GB.update(X=bx[m],N=(U(q['n'],'i1').reshape(-1,3)/127.)[m],g=(U(q['g'],'u1')/255.)[m]);WT.ARMC['C']=np.array(J['n2']['arm'])
    X,N=b['X'],b['N'];n0=b['n0'];arm={i for r in b['rows'][1:] for i in r};W,_=WT.weights(X[:n0],b['Qo'],WT.crease(b['f']),b['rows'][0],arm,tend=P_['te']-.0095,pit=.050,al=.036,name='jacket');g=WT.GA['jacket']
    # 소매 시보리는 한 고리가 한 무게로 움직인다
    for r in b['rows'][-6:]:W[r]=W[r]*.3+W[r].mean(0)*.7
    # 엉덩이에 걸친 밑단: 허벅지를 조금 따라간다
    y,x=X[:n0,1],X[:n0,0];k_=sm(.392,.350,y)[:,None];pel=np.interp(y,[.33,.36,.39],[.86,.96,1.]);cr=.5+.5*sm(0,.030,x);B=np.zeros_like(W);B[:,0]=pel;B[:,13]=(1-pel)*cr;B[:,16]=(1-pel)*(1-cr);am=W[:,[6,7,8,23,25]].sum(1)[:,None];k_=k_*(1-np.clip(am*3,0,1));W=W*(1-k_)+B*k_
    W/=W.sum(1)[:,None];return midsym(X[:n0],W)[b['src']],g[b['src']]
def snaps(b,W,g,ys,r=.0072):
    """앞단 똑딱단추(입은 사람 왼쪽)"""
    X,N=b['X'],b['N'];n0=b['n0'];t=cKDTree(X[:n0]);py,po=np.array(P_['open']).T;V=[];Q=[];WW=[];G=[];K=[];NA=14
    for y in ys:
        x=np.interp(y,py,po)+.0100;d,k=t.query(np.array([[x,y,.22]])*[1,1,1],1);f=b['near'];q,n=f(np.array([x,y]))
        u=np.cross([0,1.,0],n);u/=np.linalg.norm(u);v=np.cross(n,u);w=t.query(q)[1];o=len(V)
        pr=[(1.05,-.05,.60),(1.05,.16,.86),(.90,.34,1.),(.62,.47,1.),(.25,.52,1.)]
        for a,h,kk in pr:
            for i in range(NA):s=i/NA*2*np.pi;V.append(q+(u*np.cos(s)+v*np.sin(s))*r*a+n*r*h);WW.append(W[w]);G.append(g[w]);K.append(kk)
        for j in range(len(pr)-1):
            for i in range(NA):a,c=o+j*NA+i,o+j*NA+(i+1)%NA;Q.append([a,c,c+NA,a+NA])
        l=o+(len(pr)-1)*NA
        for i in range(NA//2-1):Q.append([l+i,l+i+1,l+NA-2-i,l+NA-1-i])
    return np.array(V),np.array(Q),np.array(WW),np.array(G),np.array(K)
def p4(W):i=np.argsort(-W,1)[:,:4];v=np.take_along_axis(W,i,1);return i,v/v.sum(1)[:,None]
def main():
    b=build();X,N,Q=b['X'],b['N'],b['Q'];q=X[Q];n1=np.cross(q[:,1]-q[:,0],q[:,3]-q[:,0]);n2=np.cross(q[:,3]-q[:,2],q[:,1]-q[:,2]);print('반쪽',len(X),len(Q),'뒤집힘',int(((n1*n2).sum(1)<0).sum()),X[Q[(n1*n2).sum(1)<0]].mean(1).round(3).tolist())
    J=json.load(open(GJ));TP=J['n2']['tops'];W,g=weightsOf(b,J)
    # 어깨 띠: 겨드랑이 점에서 목으로 가는 선(a1)과 어깨 끝으로 가는 선(a2) 사이가 흰 판, 폭을 줄이면 띠
    ra=lambda t:0*t+P_['sl'];x_,y_,_=pitpt(JK,ra);pit=np.array([x_+.004,y_+.004]);A1=np.array([.0560,.6270]);A2=np.array([.1560,.6000])
    def ln(A):d=(A-pit)/np.linalg.norm(A-pit);r=X[:,:2]-pit;s=np.linalg.norm(A-pit);u=np.clip((r@d)/s,0,1);return r@np.array([d[1],-d[0]]),u
    a1,u1=ln(A1);a2,u2=ln(A2);a1=a1+.0050*np.sin(np.pi*u1);print('겨드랑이',pit)
    lv=np.full(len(X),-.05);rows=b['rw'];zz=b['G']-1;cf=np.full(b['n0'],-1.)
    for j,s in zip(range(zz-4,len(rows)),[-1,-.8,-.5,-.25,0,.03,.12,.34,.58,.80,1.]):
        for v in rows[j]:
            if v>=0:cf[v]=s
    cf=cf[b['src']];py,po=np.array(P_['open']).T;fe=X[:,0]-np.interp(X[:,1],py,po);fe=np.where((X[:,2]>ZC)&~b['arm'],np.clip(fe,-.01,.3),.3)
    XX,(NN,),QQ,o,sg=mirror(X,[N],Q);J4,V4=pack4(W,o,sg);ja=np.stack([a1,a2,cf*.05,np.minimum(b['dc'],.2)],1)[o];jb=np.stack([b['ang'][:,0]*.5,b['ang'][:,1]*.5,fe,b['inner']],1)[o]
    # 단추 자리: 겉면(바깥 겹) 앞쪽에서 x,y로 찾는다
    fr=np.nonzero((X[:b['n0'],2]>ZC+.02))[0];ft=cKDTree(X[fr][:,:2])
    def near(xy):d,k=ft.query(xy,8);w=1/(d+1e-4)**2;w/=w.sum();z=(X[fr[k],2]*w).sum();n=(N[fr[k]]*w[:,None]).sum(0);return np.array([*xy,z+.0002]),n/np.linalg.norm(n)
    b['near']=near;SV,SQ,SW,SG,SK=snaps(b,W,g,[.5700,.5120,.4540,.3960,.3440]);from weights import vnorm;SN=vnorm(SV,SQ);sj,sw=p4(SW)
    # 가릴 살·티: 자켓 안쪽에 충분히 들어간 곳
    n0=b['n0'];half=np.r_[X[:n0],X[:n0]*[-1,1,1]];hn=np.r_[N[:n0],N[:n0]*[-1,1,1]];ct=cKDTree(half);R=b['rw'];ed=X[[r[0] for r in R]+list(R[-1])+list(R[0])];et=cKDTree(np.r_[ed,ed*[-1,1,1]])
    def hide(P,mg):
        d,k=ct.query(P,6);inn=((half[k]-P[:,None])*hn[k]).sum(2).mean(1)>0;A=np.abs(P);t,_r=AX.q(A);arm=(_r<.052)&(t>.045);return inn&(((d[:,0]<.055)&(et.query(P)[0]>mg)&(P[:,1]>P_['hem']+.030))&(~arm|(t<P_['te']-.012)))
    pk=lambda h:base64.b64encode(np.packbits(h.astype('u1'),bitorder='little').tobytes()).decode();hd={}
    BP=U(J['n2']['body']['p'],'<i2').reshape(-1,3)/16384.;h=hide(BP,.030);hd['body']=pk(h);print('가린 살',h.sum(),'/',len(BP))
    for k in('반팔티','긴팔티','민소매'):P=U(TP[k]['p'],'<i2').reshape(-1,3)/16384.;h=hide(P,.036);hd[k]=pk(h);print('가린',k,h.sum(),'/',len(P))
    J['outer']={'바시티':dict(p=P16(XX),n=N8(NN),i=b64(tri(QQ),'<u2'),j=b64(J4,'u1'),w=W8(V4),g=b64(np.round(np.clip(g[o],0,1)*255),'u1'),ja=P16(ja),jb=P16(jb),snap=dict(p=P16(SV),n=N8(SN),i=b64(tri(SQ),'<u2'),j=b64(sj,'u1'),w=W8(sw),g=b64(np.round(np.clip(SG,0,1)*255),'u1'),k=b64(np.round(SK*255),'u1')),hide=hd)}
    json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print('점',len(XX),'사각형',len(QQ)+len(SQ),'크기',len(json.dumps(J['outer'])))
if __name__=='__main__':main()
