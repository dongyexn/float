"""python3 slim.py nf g outnf outg [목 길이a 어깨b x1 목폭배율] : 목~어깨 옆선을 한 곡선으로. 높이마다 가로 폭만 맞춘다(둘레에 주름이 생기지 않는다)"""
import sys;from geo import *
from scipy.ndimage import gaussian_filter1d as gf
A_=sys.argv;a_,b_,x1,kn=(float(A_[i]) if len(A_)>i else d for i,d in((5,.72),(6,.70),(7,.105),(8,1.)))
NKL=.007;SMG=4;un=lambda n:n/(np.linalg.norm(n,axis=-1,keepdims=True)+1e-15)
nin=lambda n,p,*a:un(np.einsum('nji,nj->ni',jac(p,*a),n));nout=lambda n,p,*a:un(np.einsum('nji,nj->ni',np.linalg.inv(jac(p,*a)),n))
q,P,N,I,J,W=load(A_[1]);hw=((J==4)*W).sum(1)/255;zh=np.zeros(len(P));H=chain(P,zh,hw);H[:,1]-=NKL*hw;HN=nout(N,P,zh,hw)
G=json.load(open(A_[2]));b=G['n2']['body'];p=f(b['p'],'<i2').reshape(-1,3)/16384;bi=f(b['i'],'<u2').reshape(-1,3).astype(int);bn=f(b['n'],'i1').reshape(-1,3)/127;ga=f(b['g'],'u1')/255;zb=np.zeros(len(p));B=chain(p,ga,zb);BN=nout(bn,p,ga,zb)
c=comps(len(P),I);hI=I[c[I[:,0]]==c[0]];nb=len(B);V=np.concatenate([B,H]);F=np.concatenate([bi,hI+nb]);ys=np.arange(.590,.6605,.0005)
def wid(V):
    o=np.zeros(len(ys))
    for i,j in((0,1),(1,2),(2,0)):
        u,v=V[F[:,i]],V[F[:,j]]
        for k,y in enumerate(ys):
            m=(u[:,1]<y)!=(v[:,1]<y);t=((y-u[m,1])/(v[m,1]-u[m,1]))
            if m.any():o[k]=max(o[k],(u[m,0]+(v[m,0]-u[m,0])*t).max())
    return o
x0=wid(V);iw=int(np.argmin(x0[:130]));yw,xw=ys[iw],x0[iw]*kn;i1=int(np.argmin(abs(x0-x1)*(1+1e3*(ys>.625))));y1=ys[i1];sl=(x0[i1-4]-x0[i1+4])/(ys[i1+4]-ys[i1-4]);s=1/sl   # 어깨 기울기(내려가는 정도)
yc=y1+s*(x1-xw);print('목 가장 가는 곳',yw.round(4),xw.round(4),'어깨 점',y1.round(4),'기울기',np.degrees(np.arctan(s)).round(1),'모서리',yc.round(4))
t=np.linspace(0,1,600)[:,None];C=np.array([[xw,yw],[xw,yw-(yw-yc)*a_],[x1-(x1-xw)*b_,y1+s*(x1-xw)*b_],[x1,y1]]);bz=(1-t)**3*C[0]+3*(1-t)**2*t*C[1]+3*(1-t)*t*t*C[2]+t**3*C[3]
xt=x0.copy();m=(ys>=y1)&(ys<=yw);xt[m]=np.interp(ys[m],bz[::-1,1],bz[::-1,0]);yy=np.arange(.56,.70,.0005);k=np.interp(yy,ys,xt/x0,left=1,right=1);k[yy>yw]=1+(kn-1)*s_(yw+.018,yw,yy[yy>yw]);k=gf(k,5);dk=np.gradient(k,yy)
print('폭 배율 최소 %.3f 최대 %.3f'%(k.min(),k.max()));print([(round(a,3),round(b,4),round(c_,4)) for a,b,c_ in zip(ys[::8],x0[::8],xt[::8])])
def mp(V,N,w=1):
    K=np.interp(V[:,1],yy,k,left=1,right=1);D=np.interp(V[:,1],yy,dk,left=0,right=0);O=V.copy();O[:,0]*=K;n=N.copy();n[:,0]=N[:,0]/K;n[:,1]=N[:,1]-V[:,0]*D/K*N[:,0];return O,un(n),K!=1
B2,BN2,mb=mp(B,BN);H2,HN2,mh=mp(H,HN);mh&=(np.hypot(H[:,0],H[:,2]-.096)<.14)
MD=A_[9] if len(A_)>9 else 'geo'
if MD=='keep':BN2,HN2=BN.copy(),HN.copy()
if MD=='geo':
    import scipy.sparse as sp;from scipy.spatial import cKDTree
    l0=np.array(loops(bi)[0]);hmi=np.where(c==c[0])[0];hk=hmi[cKDTree(H[hmi]).query(B[l0])[1]];mpx=np.arange(nb+len(H));mpx[nb+hk]=l0;FF=mpx[F];VV=np.concatenate([B2,H2]);V1=np.concatenate([BN,HN]);nt=len(VV);g=np.zeros_like(VV)
    for i in range(3):
        u,v=VV[FF[:,(i+1)%3]]-VV[FF[:,i]],VV[FF[:,(i+2)%3]]-VV[FF[:,i]];cr=np.cross(u,v);ss=np.linalg.norm(cr,axis=1);np.add.at(g,FF[:,i],cr/(ss[:,None]+1e-15)*np.arctan2(ss,(u*v).sum(1))[:,None])
    us=np.unique(FF);g=un(g);g*=np.sign((g*V1).sum(1))[:,None];E_=np.concatenate([FF[:,[0,1]],FF[:,[1,2]],FF[:,[2,0]]]);E_=np.concatenate([E_,E_[:,::-1]]);Ad=sp.coo_matrix((np.ones(len(E_)),(E_[:,0],E_[:,1])),shape=(nt,nt)).tocsr();Ad.data[:]=1;ds=np.asarray(Ad.sum(1)).ravel();Am=sp.diags(1/np.maximum(ds,1))@Ad
    for _ in range(SMG):g=un(.5*g+.5*(Am@g))
    rr=np.hypot(VV[:,0],VV[:,2]-.096);yv=VV[:,1];w=np.where(np.arange(nt)<nb,s_(.575,.598,yv)*s_(.145,.115,abs(VV[:,0])),s_(.098,.062,rr)*(yv<.68))[:,None]
    
    w=w*np.where(np.arange(nt)<nb,s_(.641,.612,yv),0)[:,None];NN=un(g*w+V1*(1-w));zn=(s_(.585,.605,yv)*s_(.668,.650,yv)*(rr<.16))[:,None];NN[nb+hk]=NN[l0]
    for _ in range(12):NN=un(NN*(1-.5*zn)+.5*zn*(Am@NN))
    MR=np.array([-1,1,1.]);kk=cKDTree(VV[us]).query(VV[us]*MR)[1];NN[us]=un(NN[us]+NN[us][kk]*MR);NN[nb+hk]=NN[l0];BN2,HN2=NN[:nb],NN[nb:];mb=mb|(w[:nb,0]>0);mb=mb|(zn[:nb,0]>0);mh=mh|((zn[nb:,0]>0)&(c==c[0]))
pb=p.copy();pb[mb],er=inv(B2[mb],p[mb],ga[mb],zb[mb]);e1=er.max();T_=H2[mh].copy();T_[:,1]+=NKL*hw[mh];pq=P.copy();pq[mh],er=inv(T_,P[mh],zh[mh],hw[mh]);print('역산',e1,er.max())
bb=bn.copy();bb[mb]=nin(BN2[mb],pb[mb],ga[mb],zb[mb]);nh=N.copy();nh[mh]=nin(HN2[mh],pq[mh],zh[mh],hw[mh])
i16=lambda a:b64(np.round(a*16384).clip(-32767,32767).astype('<i2'));b['p']=i16(pb);b['n']=b64(np.round(bb*127).clip(-127,127).astype('i1'));q['head']['p']=i16(pq);q['head']['n']=i16(nh)
json.dump(q,open(A_[3],'w'),separators=(',',':'));json.dump(G,open(A_[4],'w'),separators=(',',':'),ensure_ascii=False)
