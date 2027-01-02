"""바지(2026-12-26 새로 짬): 1.8등신 완성 자리(주민이 실제로 입는 자리)에 사각 격자로 바로 그린다. 예전 바지는 옛 몸의 메시에 보정을 여덟 겹 얹은 것이라 앞면이 가로로 울퉁불퉁하고 가랑이에 얼룩이 졌다.
 겉면 = 식 하나(pf): 허리~골반은 몸 가운데가 중심인 타원, 가랑이 아래는 다리마다 둥근 네모. 핏을 바꾸려면 FIT의 숫자만 고친다. 점은 겉면 위에서 이웃과 고르게 편다.
 python3 pants.py → ../n1game.json의 n2.pants (반쪽만 담고 게임에서 좌우로 편다)"""
import numpy as np,json,os,sys,base64
from body import sm,smin,edges
H=os.path.dirname(os.path.abspath(__file__));GJ=H+'/../n1game.json'
ZC=.097;Y1,Y0=.360,.080
# x 바깥 반폭, f 앞, b 뒤: [허리(.360), 밑단(.080), 가운데 볼록] · g 두 다리 사이 반틈 · n 다리 단면의 네모난 정도
FIT={'slacks':dict(x=[.1184,.1345,0],f=[.1845,.1652,.0008],b=[.0085,.0180,0],g=[.0030,.0050],n=2.35),
 'jeans':dict(x=[.1192,.1372,.0014],f=[.1852,.1690,.0016],b=[.0080,.0150,-.0008],g=[.0030,.0040],n=2.45),
 'shorts':dict(x=[.1194,.1450,.0008],f=[.1855,.1610,.0010],b=[.0080,.0225,-.0005],g=[.0030,.0050],n=2.40),
 'jogger':dict(x=[.1190,.1372,.0012],f=[.1862,.1680,.0012],b=[.0075,.0225,-.0010],g=[.0030,.0075],n=2.35)}
CUFF={'sn':(.0830,.0570,.0655,.0985),'sl':(.106,.0610,.0600,.0960),'sd':(.121,.0615,.0660,.0985),'no':(.106,.0615,.0665,.0985)}   # 시보리: 밑단 높이, 반폭, 반깊이, 앞뒤 가운데(가로 가운데 .0715)
BOOT={'bt':(.1220,.0535,.0635,.0985),'rb':(.1380,.0535,.0640,.0985)}   # 통 입구: 높이, 가운데 x·z, 반폭·반깊이
YC=.240
class _P:   # 동물 잠옷 바지(2027-01-01): 가슴 밑에서 발목까지 한 통. 아래로 갈수록 넓어지고 가랑이가 낮다(yc). 높이마다 [반폭, 앞, 뒤]
    Y=np.array([.100,.150,.180,.215,.255,.300,.345,.385,.412,.425])
    X=np.array([.1560,.1592,.1604,.1590,.1547,.1476,.1396,.1337,.1311,.1302]);F=np.array([.2030,.2070,.2090,.2103,.2100,.2080,.2047,.2018,.2006,.2004]);B=np.array([-.0060,-.0115,-.0140,-.0154,-.0156,-.0137,-.0104,-.0078,-.0067,-.0064])   # 위 끝은 윗옷 옆선의 기울기를 그대로 잇는다(꺾이면 허리에 줄이 보인다)
FIT['onesie']=dict(x=[.1432,.1560,0],f=[.2070,.2030,0],b=[-.0112,-.0060,0],g=[.0030,.0060],n=2.35,yc=.1930,prof=_P)
def sec(T,y,cuff=None,boot=None,puff=False):
    """높이 y의 단면: 다리(가운데 x·z, 반폭·반깊이), 골반(반폭, 앞, 뒤)"""
    YC=T.get('yc',globals()['YC']);u=(Y1-y)/(Y1-Y0);q=lambda a:a[0]+(a[1]-a[0])*u+a[2]*4*u*(1-u);hx,F,B=q(T['x']),q(T['f']),q(T['b']);g=T['g'][0]+(T['g'][1]-T['g'][0])*np.clip((YC-y)/(YC-Y0),0,1)
    if 'prof' in T:
        from scipy.interpolate import PchipInterpolator as PI;D=T['prof'];yy=np.clip(y,D.Y[0],D.Y[-1]);hx,F,B=(PI(D.Y,v)(yy) for v in(D.X,D.F,D.B))
    t=sm(.347,.361,y)*(0 if 'prof' in T else 1);hx=hx+(.1130-hx)*t;F=F+(.1820-F)*t;B=B+(.0135-B)*t   # 윗옷에 덮인 허리는 살에 붙인다
    if puff:d=sm(.178,.132,y);hx=hx+.0028*d;F=F+.0020*d;B=B-.0018*d
    a,cx,b,cz=(hx-g)/2,(hx+g)/2,(F-B)/2,(F+B)/2
    if cuff:
        hy,bx,bz,bc=cuff;bt=hy+(.030 if hy<.09 else .021);yR=bt+.030;k=1-np.sqrt(np.clip(1-np.clip((yR-y)/(yR-bt),0,1)**2.2,0,1));a=a+(bx-a)*k;cx=cx+(.0715-cx)*k;b=b+(bz-b)*k;cz=cz+(bc-cz)*k
    return a,cx,b,cz,hx,F,B
def mk(T,**kw):
    def f(p):
        YC=T.get('yc',globals()['YC']);x,y,z=np.abs(p[...,0]),p[...,1],p[...,2];a,cx,b,cz,hx,F,B=sec(T,y,**kw);n=T['n']
        e=lambda X,A,Z,C,n:(lambda s:(s-1)*np.minimum(A,C)*1.02)((np.abs(X/A)**n+np.abs(Z/C)**n+1e-12)**(1/n))
        L=smin(e(x-cx,a,z-cz,b,n),e(-x-cx,a,z-cz,b,n),.006);zc=(F+B)/2;P=e(x,hx,z-zc,(F-B)/2,2.55);q=sm(.008,.050,x);w=sm(YC+.002-.050*q,YC+.046+.070*q,y);return L*(1-w)+P*w
    return f
def grad(f,X,e=3e-4):
    g=np.zeros_like(X)
    for i in range(3):d=np.zeros(3);d[i]=e;g[:,i]=(f(X+d)-f(X-d))/(2*e)
    return g
def proj(f,X,n=3,lock=None):
    for _ in range(n):
        g=grad(f,X)
        if lock is not None:g[lock[0],0]=0;g[lock[1],1]=0
        m=(g*g).sum(1)[:,None]+1e-9;X=X-np.clip(f(X)[:,None]*g/m,-.008,.008)
    return X
FIT['pj']=dict(x=[.1200,.1445,0],f=[.1870,.1745,.0006],b=[.0072,.0110,-.0004],g=[.0030,.0045],n=2.35)   # 파자마: 밑단까지 곧게 넓은 통
FIT['board']=dict(x=[.1194,.1475,.0006],f=[.1856,.1640,.0010],b=[.0080,.0200,-.0005],g=[.0030,.0046],n=2.40)   # 래시가드와 입는 수영 반바지: 통이 넉넉하다
# 카고(2027-01-02): 밑단까지 넉넉한 통. 코듀로이: 허벅지는 넉넉하고 밑단은 살짝 모인다
FIT['cargo']=dict(x=[.1200,.1490,.0016],f=[.1868,.1740,.0014],b=[.0070,.0100,-.0006],g=[.0030,.0045],n=2.45)
FIT['cord']=dict(x=[.1194,.1392,.0026],f=[.1858,.1700,.0020],b=[.0078,.0140,-.0012],g=[.0030,.0042],n=2.38)
KO,KI=30,12   # 바깥 칸(앞 가운데→뒤 가운데), 가랑이 안쪽 칸
def build(kind,hem,cuff=None,boot=None,puff=False,top=.392):
    if boot:cuff=boot;hem=boot[0]   # 부츠·장화: 다리통은 그대로 내려와 입구 바로 위에서 말려 들어간다(좁히면 다리 모양이 무너졌다)
    T=FIT[kind];YC=T.get('yc',globals()['YC']);f=mk(T,cuff=cuff,boot=boot,puff=puff);V=[];add=lambda p:(V.append(np.array(p,float)),len(V)-1)[1]
    # 가랑이 곡선: x=0 면에서 앞 가운데 → 밑 → 뒤 가운데
    z=np.linspace(-.01,.20,1500);yy=np.linspace(YC-.040,YC+.10,900)
    def ylow(z0):   # 이 z에서 겉면이 시작되는 가장 낮은 높이
        v=f(np.stack([0*yy,yy,0*yy+z0],1));i=np.nonzero(v<0)[0];return yy[i[0]] if len(i) else np.nan
    zz=np.linspace(.004,.190,280);cy=np.array([ylow(q) for q in zz]);ok=~np.isnan(cy);zz,cy=zz[ok],cy[ok];ym=np.nanmin(cy);C=np.stack([0*zz,cy,zz],1)[::-1]   # 앞→뒤
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];lowf=np.nonzero(C[:,1]<ym+.016)[0];s0,s1=s[lowf[0]],s[lowf[-1]];at=lambda u:np.stack([np.interp(u,s,C[:,k]) for k in range(3)],-1)
    Fp,Bp=at(s0),at(s1);R0=[at(s0+(s1-s0)*k/KI) for k in range(KI+1)]
    ph=np.linspace(0,np.pi,KO+1);leg=(yL:=min(Fp[1],Bp[1]))
    # 다리 고리의 각도: 앞 가운데 줄은 안쪽 앞 모서리에서 내려간다
    a0,a1=np.radians(-46),np.radians(226);tho=a0+(a1-a0)*ph/np.pi;thi=a1+(2*np.pi+a0-a1)*np.arange(1,KI)/KI
    def legp(y,th):
        a,cx,b,cz,*_=sec(T,y,cuff=cuff,boot=boot,puff=puff);n=T['n'];S,c=np.sin(th),np.cos(th);r=(np.abs(S/a)**n+np.abs(c/b)**n)**(-1/n);return np.stack([np.maximum(cx+r*S,.0005),0*th+y,cz+r*c],1)
    def pelp(y,th):
        *_,hx,F,B=sec(T,y,cuff=cuff,boot=boot,puff=puff);zc=(F+B)/2;b=(F-B)/2;S,c=np.sin(th),np.cos(th);r=(np.abs(S/hx)**2.55+np.abs(c/b)**2.55)**(-1/2.55);return np.stack([r*S,0*th+y,zc+r*c],1)
    na=max(6,int(round((top-yL)/.0125)));nb=max(3,int(round((yL-hem)/.0115)));ya=np.linspace(top,yL,na+1);rows=[]
    for j,y in enumerate(ya):
        w=sm(.35,1,j/na);p=pelp(y,ph)*(1-w)+legp(y,tho)*w;p[0,0]=p[-1,0]=0;rows.append([add(q) for q in p])
    V[rows[-1][0]]=Fp;V[rows[-1][-1]]=Bp
    # 가운데 줄은 x=0 곡선 위에
    G=[r[:] for r in rows];inn=[rows[-1][-1]]+[add(R0[KI-k]) for k in range(1,KI)]+[rows[-1][0]]
    ring0=rows[-1]+inn[1:-1];rings=[ring0];yb=list(np.linspace(yL,hem,nb+1)[1:])
    if cuff:
        hy=cuff[0];bt=hy+(.030 if hy<.09 else .021);yR=bt+.030;p=np.linspace(0,1,6)[1:];yb=list(np.linspace(yL,yR+.002,max(3,int((yL-yR)/.0115))+1)[1:])+list(yR-.030*np.sin(p*np.pi/2)**1.0)+list(np.linspace(bt,hy,4)[1:])
    for y in yb:rings.append([add(q) for q in np.vstack([legp(y,tho),legp(y,thi)])])
    Q=[]
    for a,b in zip(rows[:-1],rows[1:]):
        for k in range(KO):Q.append([a[k],b[k],b[k+1],a[k+1]])
    for a,b in zip(rings[:-1],rings[1:]):
        m=len(a)
        for k in range(m):Q.append([a[k],b[k],b[(k+1)%m],a[(k+1)%m]])
    uc=np.zeros(len(V));   # 세로줄 번호(앞 가운데 0 → 뒤 가운데 1, 안쪽은 되돌아온다): 코듀로이 골이 이 줄을 따라 흐른다
    for r in rows:uc[r]=np.arange(KO+1)/KO
    for r in rings:uc[r]=np.r_[np.arange(KO+1)/KO,1-np.arange(1,KI)/KI]
    X=np.array(V);Qn=np.array(Q);x0=np.zeros(len(X),bool);x0[[r[0] for r in rows]+[r[-1] for r in rows]+inn]=1;fy=np.zeros(len(X),bool);fy[rows[0]]=1;fy[rings[-1]]=1
    if cuff:
        for r in rings[-9:]:fy[r]=1
    E=np.array(sorted(edges(Qn)));lock=(x0,fy)
    X=proj(f,X,6,lock)
    for it in range(220):
        S=np.zeros_like(X);c=np.zeros(len(X));np.add.at(S,E[:,0],X[E[:,1]]);np.add.at(S,E[:,1],X[E[:,0]]);np.add.at(c,E[:,0],1);np.add.at(c,E[:,1],1)
        i=np.nonzero(x0&~fy)[0];S2=S.copy();c2=c.copy();S2[i]=0;c2[i]=0   # 가운데 줄은 줄 안에서만 고르게
        for a,b in E:
            if x0[a] and x0[b]:
                if not fy[a]:S2[a]+=X[b];c2[a]+=1
                if not fy[b]:S2[b]+=X[a];c2[b]+=1
        m=S2/np.maximum(c2,1)[:,None];d=(m-X)*.5;d[fy,1]=0;d[c2==0]=0
        if cuff:d[fy]=0
        X=X+d;X[x0,0]=0;X=proj(f,X,1,lock)
    X=proj(f,X,4,lock)
    N=grad(f,X);N[x0,0]=0;N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    # 가랑이 바로 위의 골은 빛을 고르게 받게(면 방향을 골반 쪽으로 눕힌다) — 그대로 두면 얼룩처럼 어두웠다
    *_,hx,F_,B_=sec(T,X[:,1],cuff=cuff,boot=boot,puff=puff);zc_=(F_+B_)/2;M_=np.stack([np.sign(X[:,0])*np.abs(X[:,0]/hx)**1.55/hx,0*hx,np.sign(X[:,2]-zc_)*np.abs((X[:,2]-zc_)/((F_-B_)/2))**1.55/((F_-B_)/2)],1);M_/=np.linalg.norm(M_,axis=1)[:,None]+1e-9
    k_=(sm(.060,.014,X[:,0])*sm(YC-.014,YC+.012,X[:,1])*sm(.25,.62,np.abs(X[:,2]-zc_)/((F_-B_)/2)))[:,None]*.90;N=N*(1-k_)+M_*k_;N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    # 단 접힘
    last=rings[-1];P=X[last];n=N[last].copy();n[:,1]=0;n/=np.linalg.norm(n,axis=1)[:,None];th=.0042;prev=last;XX=list(X);NN=list(N);Q=[list(q) for q in Qn]
    for off,dy,nn in((.0010,-.0012,n*.5+[0,-.86,0]),(th-.001,-.0012,-n*.5+[0,-.86,0]),(th,.0010,-n),(th,.0150,-n)):
        r=[]
        for q,m,a in zip(P,n,nn):XX.append(q-m*off+[0,dy,0]);NN.append(a/np.linalg.norm(a));r.append(len(XX)-1)
        for k in range(len(r)):Q.append([prev[k],r[k],r[(k+1)%len(r)],prev[(k+1)%len(r)]])
        prev=r
    nh_=len(XX);m=len(last);src=list(range(len(V)))+[last[(k-len(V))%m] for k in range(len(V),nh_)]
    # 허리 위 끝도 안으로 접는다(넣어 입을 때 보인다)
    prev=rows[0];nt=N[prev].copy();nt[:,1]=0;nt/=np.linalg.norm(nt,axis=1)[:,None]
    for off,dy,nn in((.0010,.0012,nt*.5+[0,.86,0]),(.0036,.0012,-nt*.5+[0,.86,0]),(.0046,-.0010,-nt),(.0046,-.0140,-nt)):
        r=[]
        for q,v_,a,s0_ in zip(X[rows[0]],nt,nn,rows[0]):XX.append(q-v_*off+[0,dy,0]);NN.append(a/np.linalg.norm(a));src.append(s0_);r.append(len(XX)-1)
        for k in range(len(r)-1):Q.append([prev[k+1],r[k+1],r[k],prev[k]])
        prev=r
    X=np.array(XX);N=np.array(NN);Q=np.array(Q);X[:,0]=np.maximum(X[:,0],0);src=np.array(src);fold=np.arange(len(X))>=len(V)
    # 면 방향 확인
    fn=np.cross(X[Q[:,2]]-X[Q[:,0]],X[Q[:,3]]-X[Q[:,1]]);d=(fn*N[Q].sum(1)).sum(1);mainq=(~fold[Q]).all(1)
    if np.median(np.sign(d[mainq]))<0:Q=Q[:,::-1]
    # 무게(왼쪽 반): 0 골반·1 허리·13 허벅지·14 정강이·15 발·16 반대쪽 허벅지·17 반대쪽 정강이
    x,y,zv=X[:,0],X[:,1],X[:,2];W=np.zeros((len(X),19));sd=.5+.5*sm(0,.030,x)*1.   # 가운데 이음은 두 다리가 반씩
    cross=np.where(y>YC-.004,sd,1.);pel=np.interp(y,[.232,.25,.27,.29,.31,.33,.35,.37] if 'prof' not in T else [.190,.215,.240,.265,.29,.315,.345,.37],[0,.06,.20,.39,.56,.74,.92,1.])*1.;c_=sm(.05,.0,x);pel=np.clip(pel+c_*.14*sm(.235,.27,y)*(1-pel)*2*(0 if 'prof' in T else 1),0,1)
    kn=sm(.190,.120,y)*.9 if 'prof' in T and not boot else sm(.208,.130,y) if not boot else sm(boot[0]+.082,boot[0]+.030,y);wst=sm(.355,.40,y)*.28
    ft=0*y
    if cuff and not boot and cuff[0]<.09:   # 시보리: 앞은 발, 뒤는 정강이를 따른다
        ft=sm(.118,.086,y)*(.10+.50*sm(.06,.15,zv))
    elif hem<.1 and not boot:ft=sm(.115,.070,y)*(0 if kind=='pj' else .16)*sm(.10,.16,zv)   # 밑단은 정강이만 따른다(발을 따르면 뒤가 나팔처럼 들린다)
    leg_=1-pel;th_=leg_*(1-kn);sh=leg_*kn
    W[:,0]=pel*(1-wst);W[:,1]=pel*wst;W[:,13]=th_*cross;W[:,16]=th_*(1-cross);W[:,14]=sh*(1-ft)*cross;W[:,17]=sh*(1-ft)*(1-cross);W[:,15]=sh*ft*cross;W[:,18]=sh*ft*(1-cross)
    A=np.array(sorted(edges(Q)))
    A=A[(~fold[A]).all(1)]
    for _ in range(3):S=np.zeros_like(W);c=np.zeros(len(W));np.add.at(S,A[:,0],W[A[:,1]]);np.add.at(S,A[:,1],W[A[:,0]]);np.add.at(c,A[:,0],1);np.add.at(c,A[:,1],1);k=c>0;W[k]+=.5*(S[k]/c[k][:,None]-W[k])
    z0=X[:,0]<1e-6
    for a,b in((13,16),(14,17),(15,18)):m_=(W[z0,a]+W[z0,b])/2;W[z0,a]=W[z0,b]=m_
    W=W[src];J=np.argsort(-W,axis=1)[:,:4];w=np.take_along_axis(W,J,1);w/=w.sum(1)[:,None];wi=np.round(w*255).astype(int);wi[:,0]+=255-wi.sum(1)
    e=edges(Q);L=np.linalg.norm(X[A[:,0]]-X[A[:,1]],axis=1);q=X[Q];n1=np.cross(q[:,1]-q[:,0],q[:,3]-q[:,0]);n2=np.cross(q[:,3]-q[:,2],q[:,1]-q[:,2])
    print(kind,'cuff' if cuff else '','boot' if boot else '','반쪽 점',len(X),'면',len(Q),'변 mm',np.percentile(L*1000,[1,50,99]).round(1),'셋 이상',sum(v>2 for v in e.values()),'뒤집힘',int(((n1*n2).sum(1)<0).sum()),'가랑이',round(float(ym),4),'겉면 어긋남 mm',round(float(np.abs(f(X[~fold])).max()*1000),3))
    return dict(p=X,n=N,q=Q,j=J,w=wi,f=fold,u=uc[src])
b64=lambda a,t:base64.b64encode(np.asarray(a).astype(t).tobytes()).decode()
def main():
    O={}
    for k,h in(('slacks',.0763),('jeans',.0763)):
        O[k]=build(k,h)
        for b in BOOT:O[k+'|'+b]=build(k,0,boot=BOOT[b])
    O['pj']=build('pj',.0763)
    for b in BOOT:O['pj|'+b]=build('pj',0,boot=BOOT[b])
    for k in('cargo','cord'):
        O[k]=build(k,.0763)
        for b in BOOT:O[k+'|'+b]=build(k,0,boot=BOOT[b])
    O['shorts']=build('shorts',.2100)
    O['board']=build('board',.1900)
    for c in CUFF:O['jogger|'+c]=build('jogger',CUFF[c][0],cuff=CUFF[c],puff=True)
    for b in BOOT:O['jogger|'+b]=build('jogger',0,boot=BOOT[b])
    for c in CUFF:O['onesie|'+c]=build('onesie',CUFF[c][0],cuff=CUFF[c],top=.312)
    for b in BOOT:O['onesie|'+b]=build('onesie',0,boot=BOOT[b],top=.312)
    G=json.load(open(GJ));tri=lambda Q:np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]],1).reshape(-1)
    G['n2']['pants']={k:dict(T=[FIT[k.split('|')[0]][q] for q in 'xfb'],p=b64(np.round(d['p'].ravel()*65536).astype(int)&65535,'<u2'),n=b64(np.round(d['n'].ravel()*127),'i1'),i=b64(tri(d['q']),'<u2'),j=b64(d['j'],'u1'),w=b64(d['w'],'u1'),f=b64(d['f'],'u1'),**(dict(u=b64(np.round(d['u']*255),'u1')) if k.startswith('cord') else {})) for k,d in O.items()}
    json.dump(G,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print('바지',len(json.dumps(G['n2']['pants'])))
    return O
if __name__=='__main__':
    O=main()
