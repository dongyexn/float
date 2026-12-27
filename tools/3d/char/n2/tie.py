"""넥타이·나비넥타이(2026-12-27): 셔츠 위에 매는 액세서리. 셔츠 몸판(긴팔티) 앞면을 따라가고, 매듭·나비는 목 앞 한 무게로 통째로 움직인다.
   결과: n1game.json의 tie. 실행: python3 tie.py (pack.py·shirt2/build.py 뒤). 모두 사각형."""
import numpy as np,json
from scipy.interpolate import LinearNDInterpolator,PchipInterpolator as PI
from scipy.spatial import cKDTree
from knit import part,GJ,sm
from jacket import cloth
J=json.load(open(GJ));import weights as WT;from jacket import U;q_=J['n2']['body'];bx=U(q_['p'],'<i2').reshape(-1,3)/16384.;bm=bx[:,0]>=-1e-5;WT.GB.update(X=bx[bm],N=(U(q_['n'],'i1').reshape(-1,3)/127.)[bm],g=(U(q_['g'],'u1')/255.)[bm])
P0,N0,W0,_,_=cloth(J['n2']['tops']['긴팔티']);m=(N0[:,2]>.25)&(np.abs(P0[:,0])<.09)&(P0[:,1]>.35);ZF=LinearNDInterpolator(P0[m][:,:2],P0[m][:,2]);tc=cKDTree(P0[m]);WM=W0[m]
Zf=lambda x,y:np.asarray(ZF(np.abs(x)*0+x,np.clip(y,.358,.592)))
def wt(p,n=8):d,i=tc.query(p,n);w=1/(d+.003)**2;w/=w.sum(1)[:,None];return (WM[i]*w[...,None]).sum(1)
NK=wt(np.array([[0,.580,.195],[.012,.580,.19],[-.012,.580,.19]])).mean(0)
def loft(R,K,flip):
    """고리들(줄 × 둘레)을 잇고 양 끝을 사각형 줄로 막는다"""
    R=np.array(R);a,n=R.shape[:2];Q=[[j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i] for j in range(a-1) for i in range(n)]
    for o in(0,(a-1)*n):Q+=[[o+i,o+i+1,o+n-2-i,o+n-1-i] for i in range(n//2-1)]
    P=R.reshape(-1,3);c=np.repeat(R.mean(1),n,0);T=cKDTree(P);return P,Q,np.array(K).reshape(-1),(lambda q:q-c[T.query(q)[1]])
def se(n,e):t=(np.arange(n)+.5)/n*2*np.pi;c,s=np.cos(t),np.sin(t);r=(np.abs(c)**e+np.abs(s)**e)**(-1/e);return c*r,s*r
def join(L):
    out=dict()
    B=[part(P,Q,W,K,f) for P,Q,W,K,f in L];import base64
    U=lambda s,t:np.frombuffer(base64.b64decode(s),t);b=lambda a:base64.b64encode(a.tobytes()).decode();o=0;I=[]
    for d in B:I.append(U(d['i'],'<u2')+o);o+=len(U(d['p'],'<i2'))//3
    for k,t in(('p','<i2'),('n','i1'),('j','u1'),('w','u1'),('k','u1'),('g','u1')):out[k]=b(np.concatenate([U(d[k],t) for d in B]))
    out['i']=b(np.concatenate(I).astype('<u2'));return out,o,sum(len(q[1]) for q in L)
def knot():
    """매듭: 위가 넓고 아래가 좁은 도톰한 사다리꼴. 옆은 뒤로 돌아 깃 밑으로 들어간다"""
    n=24;cx,cz=se(n,2.15);R=[];K=[]
    for t in np.r_[0,.02,.06,.12,np.linspace(.22,.80,7),.90,.95,.985,1]:
        y=.6165-.0445*t;e=min(1,(min(t,1-t)/.14+.02))**.42 if min(t,1-t)<.14 else 1;e=max(e,.30);w=(.0212-.0085*t)*(.62+.38*e);d=.0118*(.50+.50*e)*(1-.12*t);z=float(Zf(0,min(y,.590)))+.0022-.72*max(0,y-.594)
        R.append(np.stack([cx*w,np.full(n,y)-.0016*(1-(cx)**2)*(t-.5)*2*-1,z+cz*d],1));K.append(np.full(n,.86+.14*e)*(1-.16*np.clip(np.abs(cx)-.6,0,1)))
    P,Q,K,f=loft(R,K,1);return P,Q,np.repeat(NK[None],len(P),0),K,f
def blade():
    """몸통: 매듭 밑에서 좁게 나와 아래로 넓어지다 뾰족하게 끝난다. 배에서는 살짝 떠서 곧게 드리운다"""
    y0,y1=.5790,.3790;ts=np.r_[np.linspace(0,.84,22),.875,.91,.945,.975,.995,1.];hw=PI([0,.12,.50,.86],[.0098,.0118,.0168,.0212]);us=np.r_[-1,-1,-.93,-.72,-.45,-.2,0,.2,.45,.72,.93,1,1];nu=len(us);P=[];K=[]
    yy=y0+(y1-y0)*ts;zc=np.array([float(Zf(0,y)) for y in yy])+.0038
    for i in range(1,len(zc)):zc[i]=max(zc[i],zc[i-1]-.0011)   # 배 밑으로는 천천히만 들어간다
    for _ in range(6):zc[1:-1]=zc[1:-1]*.5+(zc[:-2]+zc[2:])*.25
    for t,y,z in zip(ts,yy,zc):
        w=float(hw(min(t,.86)))
        for q,u in enumerate(us):
            v=1-.94*np.clip((t-.86)/.14,0,1);x=w*v*u;edge=1-abs(u);h=[-.0030,.0004][q not in(0,nu-1)]+(.0030*float(sm(0,.10,edge)) if 0<q<nu-1 else 0)+.0014*(1-u*u)-.0032*np.exp(-(t/.055)**2)*np.exp(-(u/.38)**2)
            P.append([x,y,z+h-(x/.05)**2*.012]);K.append((.80 if q in(0,nu-1) else 1)*(1-.30*np.exp(-(t/.035)**2))*(1-.16*np.exp(-(t/.10)**2)*np.exp(-(u/.30)**2)))
    o=len(P);P+=[[p[0],p[1]-.0004,p[2]-.0042] for p in P[-nu:]];K+=[.8]*nu
    Q=[[j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i] for j in range(len(ts)) for i in range(nu-1)];P=np.array(P);W=wt(P,10);k=sm(.545,.572,P[:,1])[:,None];return P,Q,W*(1-k)+NK*k,np.array(K),(lambda q:np.repeat([[0,0,1.]],len(q),0))
def bow():
    L=[];yc=.5900;z0=float(Zf(0,yc))+.0125;n=28;cy,cz=se(n,2.9)
    for s in(1,-1):
        R=[];K=[];hh=PI([0,.12,.40,.80,1],[.0074,.0092,.0165,.0250,.0258]);dd=PI([0,.15,.45,.85,1],[.0056,.0086,.0096,.0062,.0046])
        for u in np.r_[np.linspace(0,.93,17),.965,.985,1.]:
            e=1 if u<.93 else (1-((u-.93)/.07)**2*.62);x=.0040+.0575*u;h=float(hh(u))*(.86+.14*e);d=float(dd(u))*max(.30,e);f=np.exp(-(u/.30)**2)
            pl=1+.26*f*np.cos(cy*np.pi*2.2)*np.sign(cz)*np.abs(cz);R.append(np.stack([np.full(n,s*x)-s*.0030*u*(cy**2)*-1*(u>.5),yc+cy*h+.0012*u,z0-.0115*u**2+cz*d*pl],1));K.append((1-.34*np.exp(-(u/.10)**2))*(1-.20*f*np.clip(np.cos(cy*np.pi*2.2)*-1,0,1))*(.93+.07*cz))
        P,Q,K,f=loft(R,K,1);L.append((P,Q,np.repeat(NK[None],len(P),0),K,f))
    R=[];K=[];cx,cz=se(20,2.8)
    for t in np.r_[0,.06,.16,np.linspace(.3,.7,4),.84,.94,1]:e=min(1,min(t,1-t)/.16+.03)**.45;R.append(np.stack([cx*.0106*(.55+.45*e),np.full(20,yc+.0128*(1-2*t)),z0+.0014+cz*.0108*(.5+.5*e)],1));K.append(np.full(20,.88+.12*e))
    P,Q,K,f=loft(R,K,1);L.append((P,Q,np.repeat(NK[None],len(P),0),K,f));return L
T={};
for k,L in(('넥타이',[blade(),knot()]),('나비넥타이',bow())):T[k],n,q=join(L);print(k,'점',n,'사각형',q)
J=json.load(open(GJ));J['tie']=T;json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'))
