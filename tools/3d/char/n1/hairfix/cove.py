"""앞머리 속 채우기(사이드뱅·긴웨이브·가일컷): python3 cove.py 지금n1game.json 나갈.json
겉 가닥은 한 점도 옮기지 않는다. 앞머리는 뿌리에서 접혀 넘어온 덩어리이므로 겉면 밑을 이마·두피까지 살로 채운다(solid). 사이드뱅은 관자놀이 위에 얇은 덮개(cap)도 둔다. 두 번 돌리지 않는다."""
import sys,copy
from c5 import *
from b5 import HLg,HLw,hits,fill,PC
from scipy.ndimage import distance_transform_edt,maximum_filter,minimum_filter,map_coordinates
def grid(P,ne,na,ok,out=1):
    I=np.arange(ne*na).reshape(ne,na);T=np.concatenate([np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:]],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[1:,1:],I[1:,:-1]],-1).reshape(-1,3)]);T=T[ok.ravel()[T].all(1)]
    if (fn(P,T)*(P[T[:,0]]-C)).sum()*out<0:T=T[:,::-1]
    f=fn(P,T);N=np.zeros_like(P)
    for k in range(3):np.add.at(N,T[:,k],f)
    return T,un(N+1e-9)
def cap(m,az,top=50,h=.0035,HL=HLg):   # 관자놀이 위 살이 실처럼 비치는 자리
    A=np.arange(az[0],az[1]+.1,1.5);na=len(A);b=np.maximum(PC(HL[:,0],HL[:,1])(np.abs(A)),-12)+1.2;ne=20;V=np.linspace(0,1,ne)[:,None];E=b[None]+(top-b[None])*V;dd=dirv(np.broadcast_to(A,(ne,na)),E).reshape(-1,3)
    P=C+dd*(skin(dd)+(h*np.minimum(1,V*8+.3)*np.ones((1,na))).ravel())[:,None];T,N=grid(P,ne,na,np.ones(ne*na,bool))
    return dict(P=P,N=un(N*.5+dd*.5),I=T,U=np.tile([.5,.5],(len(P),1)),S=np.zeros(len(P)),A=np.full(len(P),250*.8))
SL={'sideb':dict(up=list(range(0,26))+[27,28],lo=[26,44,45],az=(-112,118),HL=HLg,ed=6.,mg=lambda A:1.3+1.2*ss(-22,-6,A),dn=18.,hf=30,kd=1.4,up_=8.,cut=(-4,50)),
    'wave':dict(up=[0,1,5,6,7,8,9,10,11,12,13,15],lo=[23,24],az=(-100,100),HL=HLw,ed=6.,mg=lambda A:1.2+0*A,dn=20.,hf=44,kd=0.,up_=7.,cut=(100,100),over=5),
    'guile':dict(up=[0,3,6,7,8,9,12,13,14,15,18,19,20,21,22,26,27,28,29,30,31],lo=[24,25,40,41],az=(-3,106),HL=HLg,ed=6.,mg=lambda A:1.2+0*A,dn=20.,hf=44,kd=0.,up_=7.,cut=(66,66))}
def clip(P,T,F):   # F>0인 쪽만 남기고 경계 삼각형을 F=0에서 매끈하게 자른다. 새 점은 (a,b,t)로 돌려준다
    out=[];new={};V=[];n=len(P)
    def cut(a,b):
        k=(min(a,b),max(a,b))
        if k not in new:t=F[k[0]]/(F[k[0]]-F[k[1]]);new[k]=n+len(V);V.append((k[0],k[1],t))
        return new[k]
    p=F[T]>0;c=p.sum(1);out=[tuple(t) for t in T[c==3]]
    for t,q in zip(T[(c>0)&(c<3)],p[(c>0)&(c<3)]):
        i=int(np.argmax(q)) if q.sum()==1 else int(np.argmin(q));a,b,d=t[i],t[(i+1)%3],t[(i+2)%3];x,y=cut(a,b),cut(a,d)
        if q.sum()==1:out.append((a,x,y))
        else:out+=[(x,b,d),(x,d,y)]
    return np.array(out),V
_fill=fill
def fill(r):      # 빈 곳이 넓으면(가일컷 이마) b5의 fill이 다 못 메운다 — 남은 곳은 가장 가까운 값
    r=_fill(np.array(r,float));z=np.isnan(r)
    if z.any() and not z.all():j=distance_transform_edt(z,return_distances=False,return_indices=True);r=r[tuple(j)]
    return r
UM=[.5,.5]
def lum(m):
    im=cv2.cvtColor(cv2.imdecode(np.frombuffer(base64.b64decode(m['h']['tex'].split(',')[1]),np.uint8),1),cv2.COLOR_BGR2GRAY).astype(float);H_,W_=im.shape;fy=m['h'].get('fy');return lambda uv:im[((1-uv[:,1] if fy else uv[:,1])*(H_-1)).astype(int).clip(0,H_-1),(uv[:,0]*(W_-1)).astype(int).clip(0,W_-1)]
# 안쪽 면은 맞은편에서 보인다. 바깥 면 방향의 좌우를 뒤집으면 맞은편 바깥머리와 똑같이 빛을 받는다
def skinof(m,up,dd,ne,na,kd,sm=1,gx=None):
    t=trimesh.Trimesh(m['P'],m['I'][np.isin(m['K'][m['I'][:,0]],up)],process=False);loc,ir,it=t.ray.intersects_location(np.repeat(C[None],len(dd),0),dd,multiple_hits=True);r=np.linalg.norm(loc-C,axis=1);o=np.lexsort((r,ir));last=np.r_[ir[o][1:]!=ir[o][:-1],True];o=o[last]
    F=t.faces[it[o]];w=trimesh.triangles.points_to_barycentric(m['P'][F],loc[o]).clip(0,1);w/=w.sum(1,keepdims=True);mix=lambda X:(X[F]*(w[...,None] if X.ndim>1 else w)).sum(1)
    lu=lum(m)
    base=lu(np.array([UM]))[0];N=np.full((len(dd),3),np.nan);A_=np.full(len(dd),np.nan);N[ir[o]]=un(mix(m['N']));A_[ir[o]]=mix(m['A'])*(lu(mix(m['U']))/base)
    G_=(lambda x:gaussian_filter(fill(x.reshape(ne,na)),.9,mode='nearest').ravel()) if sm else (lambda x:x);N=un(np.stack([G_(N[:,k]) for k in range(3)],-1));N=un(N*.85+dd*.15);N[:,0]=np.abs(N[:,0])*np.tanh(gx/.25);N=un(N);return N,(G_(A_)*.94).clip(0,255)
def same(m,up,kd,sp=0,am=9):      # 가닥에 원래 있던 안쪽 면도 바깥과 같은 빛·밝기로(채운 면이 끝나는 자리에서 색이 끊기지 않게)
    I=m['I'][np.isin(m['K'][m['I'][:,0]],up)];f=fn(m['P'],I);g=np.zeros_like(m['P'])
    for k in range(3):np.add.at(g,I[:,k],f)
    v=np.unique(I);d=un(m['P'][v]-C);a,e=azel(d);dt=(un(g[v]+1e-12)*d).sum(1);w=(ss(.30,-.15,dt)*np.where(np.isin(m['K'][v],[22,23]),1,ss(-52,-30,e)) if kd else ss(-.10,-.55,dt)*(1-ss(*LOW,e))*ss(38,28,e))      # 모자에 눌려 비치는 높은 곳은 원래 빛 그대로
    w=w*ss(112,90,np.abs(a))
    if am>9:w=w*ss(am-8,am+2,np.abs(a))      # 가르마 뿌리의 얇은 옆벽은 원래 그늘 그대로
    if kd:w=np.where((m['K'][v]%2==1)&(m['K'][v]<26),np.maximum(w,ss(-30,-12,e)*ss(112,90,np.abs(a))),w)      # 사이드뱅은 가닥마다 안쪽 판이 따로라 옆벽까지 통째로 맞춘다(뿌리의 검은 점선)
          # 목 뒤로 넘어간 뒷머리 안쪽은 그늘이 자연스러워 그대로 둔다
    v,d,w=v[w>.01],d[w>.01],w[w>.01][:,None]
    _,q_=cKDTree(m['P'][v]).query(m['P'][v],k=min(8,len(v)));N_,A_=skinof(m,up,d,1,len(d),kd,0,un(g[v]+1e-12)[q_].mean(1)[:,0]);ok=~np.isnan(A_);v,w,N_,A_=v[ok],w[ok],N_[ok],A_[ok];lu=lum(m);b=lu(np.array([UM]))[0]/np.maximum(lu(m['U'][v]),60)
    N=m['N'].copy();A=m['A'].copy();N[v]=un(N[v]*(1-w)+N_*w);A[v]=A[v]*(1-w[:,0])+(A_*b).clip(0,250)*w[:,0];print('안쪽 면 맞춘 점',len(v));o=dict(m,N=N,A=A)
    if kd or sp:      # 안쪽만 보는 면은 떼어 내 민무늬로: 가닥 가장자리 그림이 어두워 밝기를 올려도 이빨 자국이 남았다
        n=len(m['P']);T=m['I'];mid=un(m['P'][T].mean(1)-C);a_,e_=azel(mid);kk=m['K'][T[:,0]];F_=fn(m['P'],T);F_=un(F_+1e-15);hz=un(mid*[1,0,1]+1e-9);h=np.where((e_>-32)|(kd>0),(F_*mid).sum(1)<.35,((F_*hz).sum(1)<-.12)&(e_>np.where(np.isin(kk,[10,12]),-99,-58))&np.isin(kk,[1,6,7,8,10,12]))&np.isin(kk,up)&(np.abs(a_)<108)&((e_>(-32 if kd else -99))|np.isin(kk,[22,23]))&((np.abs(a_)>am)|(kd>0))      # 점이 아니라 면 방향으로 골라야 경계가 모서리를 따라간다
        g=np.unique(T[h]);_,q=cKDTree(m['P'][g]).query(m['P'][g],k=8);mp=np.arange(n);mp[g]=n+np.arange(len(g))
        dg=un(m['P'][g]-C);gg=np.zeros_like(m['P'])
        for k_ in range(3):np.add.at(gg,T[h][:,k_],F_[h])
        G1=un(gg[g]+1e-12);ww=np.maximum((G1[q]*G1[:,None]).sum(-1),0)**3*(m['K'][g][q]==m['K'][g][:,None])+1e-6;ww/=ww.sum(1,keepdims=True);G1=un((G1[q]*ww[...,None]).sum(1));NN,L_=skinof(m,up,dg,1,len(g),kd,0,G1[:,0]);L_=np.where(np.isnan(L_),np.nanmedian(L_),L_);NN=np.where(np.isnan(NN),un(dg),NN);X=dict(P=m['P'][g],N=lit(dg,un(G1*[1,.2,1]+1e-9),.5),U=np.tile(UM,(len(g),1)),S=m['S'][g],A=(L_[q]*ww).sum(1).clip(0,250),K=m['K'][g],Q=None if m['Q'] is None else m['Q'][g])
        # 뒤를 향한 옆벽은 원래 어둡기 그대로 — 뒤·옆에서 보면 가닥 테두리에 밝은 실선이 섰다
        GG=un(gg[g]+1e-12);wb=ss(-.75,-.3,(GG*dg).sum(1))*ss(-.05,-.35,GG[:,2])*ss(20,34,np.abs(azel(dg)[0]))*(kd>0)
        if not kd:wb=np.maximum(wb,ss(*LOW,azel(dg)[1]))      # 아래 끝은 원래 안쪽 그늘로 서서히 돌아간다(높이로 뚝 자르면 눈높이에 이빨 난 경계가 선다)
        lu=lum(m);X['N']=un(X['N']*(1-wb[:,None])+m['N'][g]*wb[:,None]);X['A']=X['A']*(1-wb)+(m['A'][g]*lu(m['U'][g])/lu(np.array([UM]))[0]).clip(0,250)*wb
        T=T.copy();T[h]=mp[T[h]];o['I']=T
        for c in 'PNUSAKQ':
            if o[c] is not None:o[c]=np.concatenate([o[c],X[c]])
        u=np.unique(T);mp=np.full(len(o['P']),-1);mp[u]=np.arange(len(u));o['I']=mp[T]
        for c in 'PNUSAKQ':
            if o[c] is not None:o[c]=o[c][u]
    return o
def lit(d,g,k=.62):return un(un(g*[1,.45,1]+1e-9)*k+d*.28+np.array([0,.22,.06]))
def join(m,L,Ks,a0=11,bake=1):
    # 헤어라인 다발이 위로 가며 속머리로 녹아든다(2026-12-31 사용자: 헤어라인과 내부 머리를 자연스럽게): 속머리와 만나는 선에 가까울수록 다발의 색·결·면 방향을 속머리에 맞춘다
    v=np.nonzero(np.isin(m['K'],Ks))[0];k=cKDTree(L['P']);ds,j=k.query(m['P'][v]);d=un(m['P'][v]-C);r=np.linalg.norm(m['P'][v]-C,axis=1);t=trimesh.Trimesh(L['P'],L['I'],process=False)
    loc,ir,_=t.ray.intersects_location(np.repeat(C[None],len(v),0),d,multiple_hits=True);rs=np.full(len(v),9.);np.minimum.at(rs,ir,np.linalg.norm(loc-C,axis=1));w=np.where(rs<r,1.,ss(.075,.012,ds))*ss(a0,a0+9,np.abs(azel(d)[0]) if bake else -azel(d)[0]);_,q=cKDTree(m['P'][v]).query(m['P'][v],k=60);w=w[q].mean(1);NL=un(L['N'][j][q].mean(1));AL=L['A'][j][q].mean(1)
    # 그림의 결은 점 밝기로 옮겨 적고 그림은 민무늬로 — 그림 결과 녹이는 비율이 어긋나 톱니 얼룩이 졌다
    lu=lum(m);A0=m['A'][v]*lu(m['U'][v])/lu(np.array([UM]))[0];_,q=cKDTree(m['P'][v]).query(m['P'][v],k=16);A0=A0*(1-w)+A0[q].mean(1)*w;N=m['N'].copy();A=m['A'].copy();U=m['U'].copy()
    if bake:U[v]=UM
    else:cb=np.minimum(lu(np.array([UM]))[0]/np.maximum(lu(m['U'][v]),60),1.5);A0=m['A'][v]*1.;AL=AL*cb
    N[v]=un(N[v]*(1-w[:,None])+NL*w[:,None]);A[v]=np.clip(A0*(1-w)+AL*w,0,250);print('헤어라인 이은 점',(w>.02).sum());return dict(m,N=N,A=A,U=U)
def bury(m,Ks,a0=80,a1=92):      # 안감의 뒤쪽 끝을 속머리 밑으로 넣는다(가닥 사이로 네모난 턱이 보였다)
    v=np.nonzero(np.isin(m['K'],Ks))[0];P=m['P'].copy();q=P[v]-C;r=np.linalg.norm(q,axis=1);d=q/r[:,None];S=skin(d);h=r-S;w=ss(a0,a1,azel(d)[0]);P[v]=C+d*(S+h*(1-w)-.006*w)[:,None];return dict(m,P=P)
LOW=(-6,-26)
def melt(L,m,HL,lo=(-5,-16)):      # 채운 면의 아래 끝도 그 자리 원래 안쪽 면의 색·면 방향으로 녹아든다
    I=m['I'];f=fn(m['P'],I);d=un(m['P'][I].mean(1)-C);g=np.unique(I[(un(f+1e-15)*d).sum(1)<-.2]);a,e=azel(un(L['P']-C));w=np.maximum(ss(*LOW,e),ss(*lo,e-PC(HL[:,0],HL[:,1])(np.abs(a))))
    ds,q=cKDTree(m['P'][g]).query(L['P'],k=24);k=1/(ds+.004);k/=k.sum(1,keepdims=True);q=g[q];lu=lum(m);A0=(m['A'][q]*lu(m['U'][q].reshape(-1,2)).reshape(q.shape)/lu(np.array([UM]))[0]*k).sum(1)
    return dict(L,A=(L['A']*(1-w)+A0*w).clip(0,250),N=un(L['N']*(1-w[:,None])+un((m['N'][q]*k[...,None]).sum(1))*w[:,None]))
def hush(m,Ks,Rs,am=16,top=42):      # 가르마 뿌리에 삐져나온 안쪽 판 끝을 헤어라인 다발과 같은 빛·색으로 묻는다
    v=np.nonzero(np.isin(m['K'],Ks))[0];a,e=azel(un(m['P'][v]-C));w=ss(am+6,am,np.abs(a))*ss(top+8,top,e);v,w=v[w>.01],w[w>.01];g=np.nonzero(np.isin(m['K'],Rs))[0];_,q=cKDTree(m['P'][g]).query(m['P'][v],k=60);q=g[q]
    lu=lum(m);A0=(m['A'][q]*lu(m['U'][q].reshape(-1,2)).reshape(q.shape)/lu(np.array([UM]))[0]).mean(1);N=m['N'].copy();A=m['A'].copy();U=m['U'].copy();A1=A[v]*lu(U[v])/lu(np.array([UM]))[0]
    N[v]=un(N[v]*(1-w[:,None])+un(m['N'][q].mean(1))*w[:,None]);A[v]=(A1*(1-w)+A0*.9*w).clip(0,250);U[v]=UM;return dict(m,N=N,A=A,U=U)
def flat(m,k,az=8,hi=.010):      # 헤어라인 안감이 앞머리 밑까지 솟던 것을 두피에 붙인다(캡 노릇만 한다)
    v=np.nonzero(m['K']==k)[0];P=m['P'].copy();q=P[v]-C;r=np.linalg.norm(q,axis=1);d=q/r[:,None];S=skin(d);h=r-S;g=ss(az+8,az,azel(d)[0]);P[v]=C+d*(S+h-np.maximum(h-hi,0)*g)[:,None];N=m['N'].copy();A_=m['A'].copy();t=(np.maximum(h-hi,0)*g>.002)[:,None];N[v]=np.where(t,un(d+[0,.2,.2]),N[v]);A_[v]=np.where(t[:,0],np.maximum(A_[v],215),A_[v]);return dict(m,P=P,N=N,A=A_)
def edges(T):
    e=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1);u,k=np.unique(e,axis=0,return_counts=True);return u[k==1]
def sew(m,up,P,T,el,mx=.034,n=8):
    # 채운 면의 가장자리를 가장 가까운 가닥 테두리에 꿰맨다(사이로 속이 보이던 검은 실틈). 이웃 두 줄도 조금씩 따라 옮긴다
    key=np.unique(np.round(m['P']*2e4).astype(int),axis=0,return_inverse=True)[1].ravel();I=m['I'][np.isin(m['K'][m['I'][:,0]],up)];first=np.full(key.max()+1,-1);first[key[::-1]]=np.arange(len(key))[::-1]
    E=edges(first[key[I]]);t=np.linspace(0,1,n)[None,:,None];R_=(m['P'][E[:,0]][:,None]*(1-t)+m['P'][E[:,1]][:,None]*t).reshape(-1,3);k=cKDTree(R_);b=np.unique(edges(T));ds,j=k.query(P[b]);a,e=el(P[b]);w=ss(mx,mx*.75,ds)*ss(4,12,e)
    D=np.zeros_like(P);W=np.zeros(len(P));D[b]=(R_[j]-P[b])*w[:,None];Q=P.copy();Q[b]+=D[b];q=cKDTree(P[b]);r,i=q.query(P,k=6);g=np.exp(-(r/.012)**2);oth=np.ones(len(P),bool);oth[b]=False;f=(D[b][i]*g[...,None]).sum(1)/(g.sum(1)[:,None]+1e-6)*(np.exp(-(r[:,0]/.018)**2)*.8)[:,None];Q[oth]+=f[oth];print('꿰맨 점',(w>.5).sum(),'최대 %.3f'%np.linalg.norm(D,axis=1).max());return Q
def tip(m,Ks=(9,11),up=-4.6):
    # 가르마 끝이 헤어라인 밑으로 침처럼 나오던 것을 헤어라인 위로 올린다
    v=np.nonzero(np.isin(m['K'],Ks))[0];q=m['P'][v]-C;r=np.linalg.norm(q,axis=1);a,e=azel(q/r[:,None]);hb=PC(HLw[:,0],HLw[:,1])(np.abs(a));n=np.abs(a)<3;lo=(e-hb)[n].min();print('가르마 끝 %.1f도'%lo);P=m['P'].copy();e2=e+max(up-lo,0)*ss(8,3,np.abs(a))*ss(11,lo,e-hb);P[v]=C+dirv(a,e2)*r[:,None];return dict(m,P=P)
def calm(m,L,Ks,az=20):
    # 말린 롤 안쪽에 겹겹이 보이던 테두리: 안쪽을 보는 면은 채운 면과 같은 빛 하나로. 아래로는 원래 그늘로 돌아간다
    v=np.nonzero(np.isin(m['K'],Ks))[0];I=m['I'];f=fn(m['P'],I);g=np.zeros_like(m['P'])
    for k in range(3):np.add.at(g,I[:,k],f)
    d=un(m['P'][v]-C);a,e=azel(d);hb=PC(HLw[:,0],HLw[:,1])(np.abs(a));w=ss(.42,.02,(un(g[v]+1e-12)*d).sum(1))*ss(az+8,az,np.abs(a))*(1-ss(4,-20,e));t=cKDTree(L['P']);_,j=t.query(m['P'][v],k=24);lu=lum(m);b=np.minimum(lu(np.array([UM]))[0]/np.maximum(lu(m['U'][v]),60),1.7)
    N=m['N'].copy();A=m['A'].copy();N[v]=un(N[v]*(1-w[:,None])+un(L['N'][j].mean(1))*w[:,None]);A[v]=(A[v]*(1-w)+L['A'][j].mean(1)*b*w).clip(0,250);print('잠재운 점',(w>.02).sum());return dict(m,N=N,A=A)
def sweep(m,up,HL,keel=None,az=(-75,75),el=(-16,46),st=.6,g=1.6,p=1.25,di=(9,4),fa=None,dq=.0025):
    # 헤어라인이 위로 쓸려 올라가 앞머리 테두리에 닿는다(가일컷 앞쪽이 원래 이 꼴이다). 2026-12-31 사용자가 그린 선: 다발마다 아치, 다발 사이는 V
    # 높이 = 테두리 틈 × (헤어라인에서 떨어진 정도 ÷ (그것 + 테두리까지 거리)) → 등고선이 테두리와 나란한 아치가 된다
    A=np.arange(az[0],az[1]+.1,st);B=np.arange(el[0],el[1]+.1,st);ne,na=len(B),len(A);d=dirv(np.broadcast_to(A,(ne,na)),B[:,None]*np.ones((1,na))).reshape(-1,3);c,o,sk=(x.reshape(ne,na) for x in hits(m,up,d));no=np.isnan(c);E=B[:,None]
    b=gaussian_filter(PC(HL[:,0],HL[:,1])(np.abs(A)),1.,mode='nearest')[None]
    mf=lambda k:minimum_filter(np.where(no,9.,c),(k,k),mode='nearest');q=mf(3) if keel else np.where(np.abs(A)[None]<9,mf(9),mf(3));q=np.where(q>8,np.nan,q)
    r0=np.maximum(distance_transform_edt(no)*st-.4,0);kz=np.zeros_like(E*A[None])
    if keel:      # 다발 사이의 뿌리: 위는 벌어지고 헤어라인에서 한 점으로 모인다
        a0,e1,w0=keel;t=np.clip((E-b-.6)/(e1-b-.6),0,1);W=.35+w0*t**2.2;z=no&(np.abs(A[None]-a0)<W)&(E>b+.6)&(E<e1+1);G0=fill(q);q=np.where(z,G0*(.1+.9*t**.7),q);no=no&~z;kz=np.exp(-((A[None]-a0)/(W+.9))**2)*(E<e1+1)*(E>b)
    cv=~no;rho,j=distance_transform_edt(no,return_indices=True);rho=np.maximum(rho*st-.4,0);G=gaussian_filter(np.where(np.isnan(q),np.nan,q)[tuple(j)] if not np.isnan(q[tuple(j)]).any() else fill(q)[tuple(j)],1./st,mode='nearest');G=np.minimum(G,np.where(np.isnan(q)|no,9.,q))-np.where(cv,-.0012+(dq+.0012)*ss(.7,2.4,distance_transform_edt(cv)*st),-.0012)
    be=np.maximum(E-b,0);inn=distance_transform_edt(cv)*st;bf=be+3*inn;w=(bf/(bf+g*rho+.35))**p*ss(0,.8,be);H=np.maximum(G,0)*w*ss(di[0],di[1],inn)*(1 if fa is None else ss(fa[1],fa[0],A)[None]);H=gaussian_filter(H,.7);H=np.where(np.isnan(q)|no,H,np.minimum(H,np.nan_to_num(q)-np.where(inn<1.3,-.0012,.0012)))
    return dict(di=di,A=A,B=B,H=H,sk=sk,d=d,st=st,inn=inn,be=be,rho=rho,r0=r0,kz=kz,cen=fill(np.array([[A[(~np.isnan(r))&(A>22)&(A<54)].mean() if ((~np.isnan(r))&(A>22)&(A<54)).any() else np.nan for r in c]]).T*np.ones((1,3)))[:,0])
def lift(m,W,Ks,flat_=0):      # 원래 있던 헤어라인 다발을 그 높이로 들어 올린다
    v=np.nonzero(np.isin(m['K'],Ks))[0];q=m['P'][v]-C;r=np.linalg.norm(q,axis=1);d=q/r[:,None];a,e=azel(d);x=np.stack([(e-W['B'][0])/W['st'],(a-W['A'][0])/W['st']]);H=map_coordinates(W['H'],x,order=1,mode='constant');h=r-skin(d);I=m['I'][np.isin(m['K'][m['I'][:,0]],Ks)];h0=h;h=h*(1-ss(2.2,4.6,map_coordinates(np.broadcast_to(W['be'],W['H'].shape),x,order=1,mode='nearest'))*ss(9,15,np.abs(a))*(flat_==1)*.95)
    P=m['P'].copy();up_=np.maximum(h,H+h*ss(.05,0,H));fl_=h*ss(.016,0,H)+H-(.006+.03*ss(12,17,np.abs(a)))*ss(.001,.012,H)*ss(9,15,np.abs(a));fl_=np.maximum(fl_,np.minimum(h0,.0055));t_=0. if not flat_ else 1. if flat_==1 else ss(30,42,np.abs(a));P[v]=C+d*(skin(d)+up_*(1-t_)+fl_*t_)[:,None];key=np.unique(np.round(m['P']*2e4).astype(int),axis=0,return_inverse=True)[1].ravel()
    def gn(P):
        f=fn(P,I);n=np.zeros((key.max()+1,3))
        for k in range(3):np.add.at(n,key[I[:,k]],f)
        return un(n[key]+1e-12)
    a_,b_=gn(m['P']),gn(P);N=m['N'].copy();t=ss(.001,.012,H)[:,None];A_=m['A'].copy();N[v]=un(N[v]+(b_[v]-a_[v])*.22*t);sh=map_coordinates(ss(3.5,0,W['rho'])*ss(0,4,W['be']),x,order=1,mode='nearest');A_[v]=A_[v]*(1-.22*sh*t[:,0])      # 면이 아래를 향해도 빛은 원래 결대로 받고 테두리 쪽만 은은히 그늘진다
    print('쓸어 올린 점',(H>.004).sum(),'최대 %.3f'%H.max());return dict(m,P=P,N=N,A=A_)
def under(m,V,Ks,Es,r0=.02,r1=.045):      # 이어진 면과 앞머리 테두리 사이 실틈으로 뒤 가닥이 밝은 선으로 비친다 — 면 가까이의 안쪽은 면과 같은 빛으로
    v=np.nonzero(np.isin(m['K'],list(Ks)+list(Es)))[0];I=m['I'];f=fn(m['P'],I);g=np.zeros_like(m['P'])
    for k in range(3):np.add.at(g,I[:,k],f)
    d=un(m['P'][v]-C);ds,q=cKDTree(V['P']).query(m['P'][v],k=8);w=ss(r1,r0,ds[:,0])*np.where(np.isin(m['K'][v],Ks),ss(.66,.42,(un(g[v]+1e-12)*d).sum(1)),ss(.5,.1,(un(g[v]+1e-12)*d).sum(1)));lu=lum(m);b=np.minimum(lu(np.array([UM]))[0]/np.maximum(lu(m['U'][v]),60),1.7);N=m['N'].copy();A=m['A'].copy()
    N[v]=un(N[v]*(1-w[:,None])+un(V['N'][q].mean(1))*w[:,None]);A[v]=(A[v]*(1-w)+V['A'][q].mean(1)*b*w).clip(0,250);return dict(m,N=N,A=A)
def feather(V,m,Ks,az=50,r0=.007,r1=.03):      # 이어진 면이 다발에서 솟아 나오는 가장자리는 다발의 빛·결을 그대로 받는다(밝은 조각이 톱니로 비쳤다)
    g=np.nonzero(np.isin(m['K'],Ks))[0];ds,q=cKDTree(m['P'][g]).query(V['P'],k=10);a,_=azel(un(V['P']-C));w=ss(r1,r0,ds[:,:3].mean(1))*ss(az,az-12,np.abs(a));k=1/(ds+.003)**2;k/=k.sum(1,keepdims=True);q=g[q];lu=lum(m);A0=(m['A'][q]*lu(m['U'][q].reshape(-1,2)).reshape(q.shape)/lu(np.array([UM]))[0]*k).sum(1)
    return dict(V,N=un(V['N']*(1-w[:,None])+un((m['N'][q]*k[...,None]).sum(1))*w[:,None]),A=(V['A']*(1-w)+A0*w).clip(0,250))
def root(m,Ts=(9,11),Bs=(23,24),sg=4.6,wide=1.7,top=17.):
    # 가르마는 헤어라인 끝선에서 바로 시작한다(2027-01-01 사용자: 가르마 시작점을 헤어라인 시작점으로). 두 가닥의 뿌리를 넓혀 끝선에 내려앉히고, 헤어라인 다발은 그 밑을 받쳐 양옆 아치로 이어진다
    P=m['P'].copy();N=m['N'].copy();A=m['A'].copy();I=m['I'];key=np.unique(np.round(m['P']*2e4).astype(int),axis=0,return_inverse=True)[1].ravel()
    def gn(P):
        f=fn(P,I);n=np.zeros((key.max()+1,3))
        for k in range(3):np.add.at(n,key[I[:,k]],f)
        return un(n[key]+1e-12)
    def pol(v):
        q=P[v]-C;r=np.linalg.norm(q,axis=1);d=q/r[:,None];return (d,)+azel(d)+(r-skin(d),)
    def prof(Ks,es,k):
        y=np.array([np.nanmean(x) if np.isfinite(x).any() else np.nan for x in(hits(m,list(Ks),dirv(np.array([-.8,-.4,.4,.8]),np.full(4,e)))[k] for e in es)]);g=np.isfinite(y);return np.interp(es,es[g],y[g])
    v=np.nonzero(np.isin(m['K'],Bs))[0];d,a,e,h=pol(v);edge=e[(np.abs(a)<2)&(h>.006)].min();es=np.arange(edge,24,.4);lo=prof(Ts,es,0);hb=prof(Bs,es,1)
    u=np.nonzero(np.isin(m['K'],Ts))[0];du,au,eu,hu=pol(u);g=(np.abs(au)<15)&(eu<24);u,du,au,eu,hu=(x[g] for x in(u,du,au,eu,hu));e1=eu.min();eu2=eu+(edge+.5-e1)*ss(edge+9,e1,eu)      # 끝은 끝선 바로 위
    low=ss(edge+9,edge+.5,eu2);l0=np.interp(eu,es,lo);drop=(lo-hb-.001)*ss(edge+9,edge+.5,es);h2=l0-np.interp(eu2,es,drop)+(hu-l0)*(1-.45*low)
    a2=au*(1+wide*ss(top,edge+3,eu2)*ss(14,5,np.abs(au)));dn=dirv(a2,eu2);P[u]=C+dn*(skin(dn)+h2)[:,None]
    # 가닥 옆벽은 다발이 바깥 테두리 높이까지 차올라 묻는다. 가운데 골은 그대로 드러난다
    m2=dict(m,P=P.copy());eg=np.arange(edge,22,.5);ag=np.arange(0,16.1,.25);b_=np.abs(a);sd=np.where(a<0,-1,1);WD={};wg=np.exp(-(a/(sg*(1+.6*ss(edge+8,edge,e))))**2)*ss(edge,edge+2.5,e)*ss(24,17,e);h1=h+np.maximum(np.interp(e,es,lo-drop)-.002-h,0)*wg;w=wg*.5;low_=ss(edge+7,edge+4,e)
    for sg_ in(-1,1):      # 좌우 가닥의 테두리가 달라 따로 잰다
        cc,oo,_=(x.reshape(len(eg),len(ag)) for x in hits(m2,list(Ts),dirv(np.broadcast_to((ag+.02)*sg_,(len(eg),len(ag))),eg[:,None]*np.ones((1,len(ag)))).reshape(-1,3)));ok=np.isfinite(oo)
        Wd=np.array([ag[np.nonzero(r)[0][0]:][:np.argmin(np.r_[r[np.nonzero(r)[0][0]:],False])].max() if r.any() else 0. for r in ok]);Wd=gaussian_filter(np.maximum.accumulate(Wd),1.2,mode='nearest');WD[sg_]=Wd
        for X in(cc,oo):
            for r in X:
                g=np.isfinite(r);r[:]=np.interp(ag,ag[g],r[g]) if g.any() else .012
        cc,oo=gaussian_filter(cc,1.),gaussian_filter(oo,1.);q=(sd==sg_);W_=np.interp(e,eg,Wd);at=lambda X,a:map_coordinates(X,np.stack([(e-edge)/.5,a/.25]),order=1,mode='nearest')
        T=at(cc,np.minimum(b_,np.maximum(W_-.3,0)))-.007;To=at(oo,np.maximum(W_-.5,0))+.001;t=ss(W_-1.2,W_,b_)*ss(1.5,3.,b_);w_=np.exp(-(np.maximum(b_-W_-.2,0)/(2.2+2.2*ss(edge+2,edge+9,e)))**2)*ss(edge+10.5,edge+5.5,e)*ss(edge,edge+1.5,e);tt=t;T=T*(1-t)+np.maximum(To,T)*t
        hn=h1+np.maximum(T-h1,0)*w_*tt-np.maximum(h1-T,0)*(1-tt)*ss(edge+8,edge+4,e)*w_;q&=(h>.004);P[v[q]]=C+d[q]*(skin(d[q])+hn[q])[:,None];w[q]=np.maximum(w[q],w_[q])
    n0,n1=gn(m['P']),gn(P);N[v]=un(N[v]+(n1[v]-n0[v])*.45*ss(0,.3,w)[:,None]);N[u]=un(N[u]+(n1[u]-n0[u])*.35)
    Wu=np.where(a2<0,np.interp(eu2,eg,WD[-1]),np.interp(eu2,eg,WD[1]));print('뿌리 폭',np.round(WD[-1][::5],1),np.round(WD[1][::5],1));co=(np.abs(a2)<np.maximum(Wu-1.6,.6))&((m['N'][u]*du).sum(1)>.35)&(eu2>edge+5.5)&(np.abs(a2)>1.2);src=u[co];tr=cKDTree(P[src]);lu=lum(m)
    def take(x,wx):
        k_=tr.query(P[x],k=10)[1];k_=src[k_];A1=(A[k_]*lu(m['U'][k_].reshape(-1,2)).reshape(k_.shape)).mean(1)/np.maximum(lu(m['U'][x]),60);N[x]=un(N[x]*(1-wx[:,None])+un(N[k_].mean(1))*wx[:,None]);A[x]=(A[x]*(1-wx)+A1*wx).clip(0,250)
    fu=ss(edge+14,edge+7,eu2);N0,A0=N.copy(),A.copy();lu2=ss(edge+7.5,edge+5,eu2);take(u,np.maximum(ss(Wu-1.8,Wu-.5,np.abs(a2))*fu,lu2));A[u]*=1-.3*np.exp(-(a2/.9)**2)*lu2;NA=(N[u].copy(),A[u].copy());N,A=N0,A0;take(v,w**1.5*.9*ss(edge+.5,edge+3,e));A[v]*=1-.3*np.exp(-(a/.9)**2)*low_;N[u],A[u]=NA
    print('가르마 뿌리 끝선 %.1f도'%edge,np.round(np.c_[es,lo,hb,drop][::5],3).tolist());return dict(m,P=P,N=N,A=A)
def comb(m,V,L,W,up,Bs=(23,24),c0=5.,c1=17.,o0=18.,o1=43.,q0=32.,q1=41.,lip=.0105,kv=.05,dep=.006,A0=212):
    # 앞 헤어라인 전체가 끝선에서 둥글게 시작해 곡선으로 휘어 오른다(2027-01-01 사용자: 나머지 앞 헤어라인도 비슷하게 곡선으로 위로). 네모난 토막으로 서 있던 다발은 그 밑에 묻는다
    # 높이 = 끝선의 둥근 도톰함과 아치까지 쓸어 올린 높이를 한 곡선으로. 결은 다발 사이 홈에서 시작해 바깥쪽으로 휘어 오른다
    A,B,st=W['A'],W['B'],W['st'];ne,na=W['H'].shape;E=B[:,None];aa=np.abs(A);c,_,_=(x.reshape(ne,na) for x in hits(m,up,W['d']));_,hr,_=(x.reshape(ne,na) for x in hits(m,list(Bs),W['d']));ok=np.isfinite(hr)&(hr>.006)
    er=np.array([B[np.nonzero(ok[:,i])[0][0]] if ok[:,i].any() and aa[i]<58 else np.nan for i in range(na)]);g=np.isfinite(er);er=np.interp(A,A[g],er[g]);base=gaussian_filter(er,5./st,mode='nearest')
    ph=np.zeros(na);eg=np.zeros(na);nt={}
    for sgn in(-1,1):
        q=np.nonzero((A*sgn>=0)&(aa<64))[0];q=q[np.argsort(aa[q])];x=gaussian_filter(er-base,.7/st)[q];pk=[i for i in range(2,len(q)-2) if x[i]==x[max(0,i-5):i+6].max() and x[i]>.15 and aa[q[i]]>5];n=[0.]
        for i in pk:
            if aa[q[i]]-n[-1]>4.5:n.append(aa[q[i]])
        while n[-1]<78:n.append(n[-1]+8.5)
        out=[n[0]]
        for y in n[1:]:
            k=max(1,int(round((y-out[-1])/9.)));z=out[-1];out+=[z+(y-z)*(j+1)/k for j in range(k)]
        nt[sgn]=np.array(out)
    def arc(a,s):      # 0 = 홈, 1 = 다발 한가운데
        r=np.zeros_like(a)
        for sgn in(-1,1):
            n=nt[sgn];i=np.clip(np.searchsorted(n,s,side='right')-1,0,len(n)-2);p=(s-n[i])/(n[i+1]-n[i]);r=np.where((a>=0)==(sgn>0),1-np.clip(np.abs(2*p-1),0,1)**2.2,r)
        return r
    eN=base+.5-1.25*arc(A,aa);mix=ss(c0,c1,aa);m2_=ss(4,9,aa);eN=gaussian_filter(er,1.4/st,mode='nearest')*(1-m2_)+eN*m2_;sd_=ss(q0,q1,aa);eN=eN*(1-sd_)+(PC(HLw[:,0],HLw[:,1])(aa)+.6)*sd_;      # 옆은 뿌리 선이 더 위에 있다(거기서 위는 아치, 아래는 옆머리 속면)
    x=E-eN[None];xx=np.maximum(x,0)
    b0=PC(HLw[:,0],HLw[:,1])(aa);X=14.;Ey=np.where(x<X,b0[None]-.6+x*(X+eN-b0+.6)[None]/X,E*np.ones((1,na)));Ey=Ey+(E-Ey)*ss(o0,o1,aa)[None];H=map_coordinates(W['H'],np.stack([(Ey-B[0])/st,np.broadcast_to(np.arange(na)[None],Ey.shape)]),order=1,mode='nearest')+.002      # 끝선에서부터 바로 오르기 시작한다
    rl=lip*(1-.75*ss(o0,32,aa))[None]*np.sqrt(np.clip(xx/2.2,0,1)*(2-np.clip(xx/2.2,0,1)))-.003*(x<=.3);H=np.sqrt(H**2+np.maximum(rl,0)**2)+np.minimum(rl,0)
    sl=aa[None]-kv*np.minimum(xx,16)**2;ar=arc(np.broadcast_to(A[None],H.shape),np.maximum(sl,0));fine=np.cos(2*np.pi*sl/2.9)*.5+np.cos(2*np.pi*sl/1.7+1)*.3;fd=ss(0,1.5,xx)*ss(20,8,xx)*m2_[None]*ss(o1,o0,aa)[None]
    H=H+(-dep*(1-ar)**2+.0011*fine)*fd
    hc=fill(np.where(np.isfinite(hr),hr,np.nan)) if np.isfinite(hr).any() else H;hs=np.maximum(gaussian_filter(hc,(1.2/st,3.5/st),mode='nearest'),gaussian_filter(hc,1.,mode='nearest')*(1-ss(5,8,aa))[None]);hs=np.where(x<2.5,np.minimum(hs,H+.004),hs);H=hs*(1-mix[None])+H*mix[None]+.002*(1-mix[None]);H=gaussian_filter(H,.8);cn=minimum_filter(np.where(np.isfinite(c),c,9.),5,mode='nearest');H=np.where(np.isfinite(c),np.minimum(H,np.where(W['inn']<1.3,np.nan_to_num(c)+.0012,cn-.002)),H);side=ss(q0-3,q1,aa)[None]
    old=add(add(m,L,q=8),V,q=8);kb=[int(k) for k in np.unique(old['K']) if k in Bs or k>m['K'].max()];H=H*(1-side)+(W['H']+.002)*side      # 옆으로 가며 이미 매끈한 기존 면의 높이로 바뀐다
    P=C+W['d']*(W['sk']+H).ravel()[:,None];T,N=grid(P,ne,na,np.ones((ne,na),bool),1)
    F=np.minimum(x*.01,(o1-aa)[None]*.004);F=np.minimum(np.minimum(F,(W['di'][0]-2-W['inn'])*.01),(102-aa)[None]*.004).ravel();T,Vv=clip(P,T,F)
    sm=lambda k:un(np.stack([gaussian_filter(N[:,j].reshape(ne,na),k,mode='nearest').ravel() for j in range(3)],-1));gs=un(sm(3.)*.4+sm(.8)*.6);N=lit(W['d'],gs)
    Ao=(A0*(1-(.12+.3*ss(40,31,A))[None]*ss(4.2,0,W['r0'])*ss(0,3.5,W['be'])*(1-.9*W['kz']))*(1-(.34*(1-ar)**2.5-.06*fine)*fd)*(1-.7*ss(1.7,0,x)*(1-ss(o0,30,aa))[None])).ravel()
    i0,i1,t=(np.array(v) for v in zip(*Vv));mx=lambda X:np.concatenate([X,X[i0]*(1-(t[:,None] if X.ndim>1 else t))+X[i1]*(t[:,None] if X.ndim>1 else t)]);Pv,Nv,Av=mx(P),mx(N),mx(Ao)
    # 가운데(가르마) 쪽 가장자리는 다발의 빛을 받아 이어진다
    bv=np.nonzero(np.isin(m['K'],Bs))[0];av=np.abs(azel(un(Pv-C))[0]);w=ss(11,5,av);_,q=cKDTree(m['P'][bv]).query(Pv,k=12);q=bv[q];lu=lum(m);A1=(m['A'][q]*lu(m['U'][q].reshape(-1,2)).reshape(q.shape)).mean(1)/lu(np.array([UM]))[0];Nv=un(Nv*(1-w[:,None])+un(m['N'][q].mean(1))*w[:,None]);Av=(Av*(1-w)+A1*w).clip(0,250)
    ov=np.nonzero(np.isin(old['K'],kb))[0];w=ss(q0-4,q1-3,av);_,q=cKDTree(old['P'][ov]).query(Pv,k=10);q=ov[q];lu=lum(old);A1=(old['A'][q]*lu(old['U'][q].reshape(-1,2)).reshape(q.shape)).mean(1)/lu(np.array([UM]))[0];Nv=un(Nv*(1-w[:,None])+un(old['N'][q].mean(1))*w[:,None]);Av=(Av*(1-w)+A1*w).clip(0,250)
    # 옆머리 속면과 만나는 선: 두 면이 서로의 빛을 나눠 가져 꺾인 선이 안 보인다
    Lp=dict(L);tg=np.unique(T);tv_=tg[np.abs(azel(un(Pv[tg]-C))[0])>11];la=np.abs(azel(un(L['P']-C))[0]);li=np.nonzero(la<62)[0]
    if len(li) and len(tv_):
        d1,q1_=cKDTree(L['P'][li]).query(Pv[tv_],k=12);d2,q2_=cKDTree(Pv[tv_]).query(L['P'][li],k=12);f1=ss(.06,.012,d1[:,0])*ss(12,19,av[tv_]);f2=ss(.06,.012,d2[:,0]);n1_,a1_=un(L['N'][li][q1_].mean(1)),L['A'][li][q1_].mean(1);n2_,a2_=un(Nv[tv_][q2_].mean(1)),Av[tv_][q2_].mean(1);LN,LA=L['N'].copy(),L['A'].copy()
        LN[li]=un(LN[li]*(1-.5*f2[:,None])+n2_*.5*f2[:,None]);LA[li]=LA[li]*(1-.5*f2)+a2_*.5*f2;Nv[tv_]=un(Nv[tv_]*(1-.5*f1[:,None])+n1_*.5*f1[:,None]);Av[tv_]=Av[tv_]*(1-.5*f1)+a1_*.5*f1;L=dict(L,N=LN,A=LA)
    # 원래 토막은 새 면 밑으로
    q=m['P'][bv]-C;r=np.linalg.norm(q,axis=1);d=q/r[:,None];a,e=azel(d);Hh=map_coordinates(H,np.stack([(e-B[0])/st,(a-A[0])/st]),order=1,mode='nearest');ee=np.interp(a,A,eN);h=r-skin(d);mm=np.maximum(ss(2.5,5,np.abs(a)),ss(ee+5,ee+3,e))*ss(o1-2,q0+2,np.abs(a));h2=np.where((np.abs(a)>q0)&(e<ee+1.5),h,np.minimum(h,np.where(e<ee+2.,-.008,Hh-.012)));P2=m['P'].copy();tv=np.nonzero(np.isin(m['K'],[9,11]))[0];dt=un(P2[tv]-C);at_,et=azel(dt);wt=ss(3.2,1.6,et-np.interp(at_,A,eN))*ss(8,6,np.abs(at_));P2[tv]=P2[tv]*(1-wt[:,None])+(C+dt*(skin(dt)-.006)[:,None])*wt[:,None];P2[bv]=C+d*(skin(d)+h*(1-mm)+h2*mm)[:,None]
    g=np.unique(T);mp=np.full(len(Pv),-1);mp[g]=np.arange(len(g));print('헤어라인 홈',{k:np.round(v[v<50],1).tolist() for k,v in nt.items()},'끝선',np.round(eN[(aa<40)][::6],1).tolist())
    def cutm(M,a0):
        al=np.abs(azel(un(M['P']-C))[0]);Tl,Vl=clip(M['P'],M['I'],(al-a0)*.01)
        if not len(Vl):return M
        i0,i1,t=(np.array(v) for v in zip(*Vl));R_={k:np.concatenate([M[k],M[k][i0]*(1-(t[:,None] if M[k].ndim>1 else t))+M[k][i1]*(t[:,None] if M[k].ndim>1 else t)]) for k in('P','N','U','S','A')};gl=np.unique(Tl);ml=np.full(len(R_['P']),-1);ml[gl]=np.arange(len(gl));R_={k:v[gl] for k,v in R_.items()};R_['I']=ml[Tl];return R_
    L2,V0=cutm(L,16.),cutm(V,o1-2.)      # 앞쪽은 이 면 하나로 — 겹치면 조각이 비친다
    V1=dict(P=Pv[g],N=un(Nv[g]),I=mp[T],U=np.tile(UM,(len(g),1)),S=np.zeros(len(g)),A=Av[g]);n1=len(g)
    return dict(m,P=P2),L2,{k:np.concatenate([V1[k],V0[k]+(n1 if k=='I' else 0)]) for k in('P','N','I','U','S','A')}
def soften(m,up,kd,Bs=(24,25)):      # 앞머리 안쪽 벽: 새까만 틈도 밝은 조각도 아니게, 바로 옆 헤어라인 다발의 빛을 그대로 이어받는다
    o=same(m,up,kd,1,26);p=np.nonzero((np.abs(o['U']-UM).max(1)<1e-6)&np.isin(o['K'],up))[0];g=np.nonzero(np.isin(m['K'],Bs))[0];d=un(m['P'][g]-C);g=g[((m['N'][g]*d).sum(1)>.1)&(np.abs(azel(d)[0])>18)]
    ds,q=cKDTree(m['P'][g]).query(o['P'][p],k=60);k=1/(ds+.03)**2;k/=k.sum(1,keepdims=True);q=g[q];lu=lum(m);A0=((m['A'][q]*lu(m['U'][q].reshape(-1,2)).reshape(q.shape)/lu(np.array([UM]))[0])*k).sum(1);N=m['N'];A=m['A'];n0=len(N);N2=o['N'].copy();A2=o['A'].copy()
    ky=lambda M:np.c_[M['P'],M['U']*.5,M['K']*9.];nn=cKDTree(ky(m)).query(ky(o),k=4)[1];db=np.linalg.norm(ky(m)[nn]-ky(o)[:,None],axis=2)*1e4+np.linalg.norm(m['N'][nn]-o['N'][:,None],axis=2);b_=nn[np.arange(len(nn)),db.argmin(1)];N2[:]=N[b_];A2[:]=A[b_]      # 겉은 원본 그대로(점 순서가 바뀌므로 자리로 짝짓는다)
    N2[p]=un((m['N'][q]*k[...,None]).sum(1)+.25*un(o['P'][p]-C));A2[p]=(A0*(.95-.3*ss(.03,.16,ds[:,0]))).clip(0,250);return dict(o,N=N2,A=A2)
def line(m,Ks=(12,18,26),Bs=(24,25),a0=20,off=.003):      # 한 겹뿐인 앞머리의 밑면: 뒷면이 겉처럼 밝게 보이니 바로 밑에 그늘진 안감을 붙인다(모양은 그대로)
    I=m['I'][np.isin(m['K'][m['I'][:,0]],Ks)];I=I[(np.abs(azel(un(m['P'][I].mean(1)-C))[0])>a0)];g=np.unique(I);mp=np.full(len(m['P']),-1);mp[g]=np.arange(len(g));P=m['P'][g]-un(m['N'][g])*off*.6-un(m['P'][g]-C)*off*.6
    b=np.nonzero(np.isin(m['K'],Bs))[0];d=un(m['P'][b]-C);b=b[((m['N'][b]*d).sum(1)>.1)&(np.abs(azel(d)[0])>18)];ds,q=cKDTree(m['P'][b]).query(P,k=60);k=1/(ds+.03)**2;k/=k.sum(1,keepdims=True);q=b[q];lu=lum(m);A0=((m['A'][q]*lu(m['U'][q].reshape(-1,2)).reshape(q.shape)/lu(np.array([UM]))[0])*k).sum(1)*(.9-.3*ss(.03,.16,ds[:,0]))
    return dict(P=P,N=un((m['N'][q]*k[...,None]).sum(1)+.25*un(P-C)),I=mp[I][:,::-1],U=np.tile(UM,(len(g),1)),S=m['S'][g],A=A0.clip(0,250))
def back(m,W,up,Bs=(24,25),a0=34.,lo=-.003,gap=.005):
    # 가일컷: 원래 정면을 그대로 두고(2027-01-01 사용자: 정면은 수정 전이 낫다, 왼쪽 안쪽에 덧댄 것은 빼고 오른쪽처럼) 헤어라인 다발이 끝나 비는 곳만 뒤에서 잇는다
    # 다발이 있는 곳에서는 그 밑에 숨고, 없는 곳에서는 다발 끝의 높이·빛을 이어받아 옆머리 속으로 들어간다
    A,B,st=W['A'],W['B'],W['st'];ne,na=W['H'].shape;E=B[:,None];aa=np.abs(A);c,_,_=(x.reshape(ne,na) for x in hits(m,up,W['d']));_,hr,_=(x.reshape(ne,na) for x in hits(m,list(Bs),W['d']));ok=np.isfinite(hr)
    ds,j=distance_transform_edt(~ok,return_indices=True);h0=gaussian_filter(hr[tuple(j)],1.);h1=W['H'];t=ss(0,14,ds*st);H=np.where(ok,hr-gap*ss(0,2.,distance_transform_edt(ok)*st),h0*(1-t)+np.maximum(h1,.006)*t);H=gaussian_filter(H,1.);H=np.where(ok,np.minimum(H,hr-.0015),H)
    cn=minimum_filter(np.where(np.isfinite(c),c,9.),3,mode='nearest');H=np.where(np.isfinite(c),np.minimum(H,cn-.002),H)
    b=PC(HLg[:,0],HLg[:,1])(aa)[None];dok=distance_transform_edt(ok)*st;F=np.minimum(np.minimum(np.minimum((E-b-1.5)*.01,(3.5-dok)*.004),(aa[None]-a0)*.004),(76-aa)[None]*.004);P=C+W['d']*(W['sk']+H).ravel()[:,None];T,N=grid(P,ne,na,np.ones((ne,na),bool),1);T,V=clip(P,T,F.ravel());i0,i1,x=(np.array(v) for v in zip(*V));P=np.concatenate([P,P[i0]*(1-x[:,None])+P[i1]*x[:,None]])
    g=np.nonzero(np.isin(m['K'],Bs))[0];ou=((m['N'][g]*un(m['P'][g]-C)).sum(1)>.1)&(np.abs(azel(un(m['P'][g]-C))[0])>a0);g=g[ou];dk,q=cKDTree(m['P'][g]).query(P,k=14);k=1/(dk+.004)**2;k/=k.sum(1,keepdims=True);q=g[q];lu=lum(m);Ao=((m['A'][q]*lu(m['U'][q].reshape(-1,2)).reshape(q.shape)/lu(np.array([UM]))[0])*k).sum(1)*(1-.45*ss(.01,.09,dk[:,0]));Nv=un((m['N'][q]*k[...,None]).sum(1))
    g=np.unique(T);mp=np.full(len(P),-1);mp[g]=np.arange(len(g));print('뒤받침',len(T));return dict(P=P[g],N=Nv[g],I=mp[T],U=np.tile(UM,(len(g),1)),S=np.zeros(len(g)),A=Ao[g].clip(0,250))
def vault(m,W,A0=212,lo=None,hi=54,wd=13):
    if lo is not None:W=dict(W,H=W['H']*ss(lo,lo+wd,np.abs(W['A']))[None]*ss(hi,hi-10,np.abs(W['A']))[None])      # 원래 다발이 좋은 가운데에서는 그 밑에서 서서히 솟아 나온다
    # 헤어라인 안감이 성긴 머리(사이드뱅)는 같은 높이의 면을 새로 댄다
    ne,na=W['H'].shape;P=C+W['d']*(W['sk']+W['H']+.002).ravel()[:,None];T,N=grid(P,ne,na,np.ones((ne,na),bool),1);F=np.minimum(np.minimum(W['H']-.0035,(W['di'][0]-2-W['inn'])*.01),np.minimum(hi-np.abs(W['A']),99 if lo is None else np.abs(W['A'])-lo)[None]*.004).ravel();T,V=clip(P,T,F);N=un(np.stack([gaussian_filter(N[:,k].reshape(ne,na),1.2,mode='nearest').ravel() for k in range(3)],-1));gs=un(np.stack([gaussian_filter(N[:,k].reshape(ne,na),3.,mode='nearest').ravel() for k in range(3)],-1));N=lit(W['d'],gs)
    Ao=(A0*(1-(.12+.3*ss(40,31,W['A']))[None]*ss(4.2,0,W['r0'])*ss(0,3.5,W['be'])*(1-.9*W['kz']))*(1-.05*ss(0,3,W['be'])*(np.sin(W['A']*1.9)+.7*np.sin(W['A']*3.7+1)+.5*np.sin(W['A']*.8+2))[None]/1.6)).ravel();i0,i1,t=(np.array(v) for v in zip(*V));mx=lambda X:np.concatenate([X,X[i0]*(1-(t[:,None] if X.ndim>1 else t))+X[i1]*(t[:,None] if X.ndim>1 else t)]);P,N,Ao=mx(P),mx(N),mx(Ao)
    g=np.unique(T);mp=np.full(len(P),-1);mp[g]=np.arange(len(g))
    return dict(P=P[g],N=un(N[g]),I=mp[T],U=np.tile(UM,(len(g),1)),S=np.zeros(len(g)),A=Ao[g])
def sink(m,V,Ks,HL,aw,gz=.97,cw=None):
    # 헤어라인 다발은 밑동의 결과 톱니만 남기고 위로 갈수록 이어진 면(vault) 속으로 잠긴다. 색·면 방향도 거기서 그 면과 같아져 어떤 빛에서도 경계가 없다
    v=np.nonzero(np.isin(m['K'],Ks))[0];q=m['P'][v]-C;r=np.linalg.norm(q,axis=1);d=q/r[:,None];a,e=azel(d);x=e-PC(HL[:,0],HL[:,1])(np.abs(a));k=aw(np.abs(a));h=r-skin(d);P=m['P'].copy();P[v]=C+d*(skin(d)+h*(1-ss(4.,11.,x)*k*gz))[:,None]
    w=ss(.3,3.,x)*(k if cw is None else cw(np.abs(a)));_,j=cKDTree(V['P']).query(P[v],k=5);N=m['N'].copy();A=m['A'].copy();lu=lum(m);b=np.minimum(lu(np.array([UM]))[0]/np.maximum(lu(m['U'][v]),60),1.6);U=m['U'].copy()
    if gz==0:A[v]=(A[v]/b).clip(0,250);b=1.;U[v]=UM      # 결 그림은 점 밝기로 옮겨야 색이 정확히 맞는다
    N[v]=un(N[v]*(1-w[:,None])+un(V['N'][j].mean(1))*w[:,None]);A[v]=(A[v]*(1-w)+V['A'][j].mean(1)*b*w).clip(0,250);return dict(m,P=P,N=N,A=A,U=U)
def solid(m,up,lo,az,HL,ed,mg,dn,hf,kd,up_,el=(-34,66),st=.7,cut=(54,54),over=0):
    # 앞머리는 뿌리에서 접혀 넘어온 덩어리다(2026-12-31 사용자): 겉면 밑을 이마·두피까지 살로 채우고, 가장자리는 사분원으로 둥글게 접는다. 헤어라인 아래로는 dn도에 걸쳐 얇아져 끝에서 사라진다
    A=np.arange(az[0],az[1]+.1,st);B=np.arange(el[0],el[1]+.1,st);ne,na=len(B),len(A);d=dirv(np.broadcast_to(A,(ne,na)),B[:,None]*np.ones((1,na)));dd=d.reshape(-1,3);E=B[:,None]
    c,o,s=hits(m,up,dd);_,i_,_=hits(m,lo,dd);c,o,i_=(x.reshape(ne,na) for x in(c,o,i_));no=np.isnan(c);nr=no&(E<hf)
    ds=gaussian_filter((distance_transform_edt(~nr)-distance_transform_edt(nr))*st,1.6/st)
    q=minimum_filter(np.where(no,9.,c),(5,5),mode='nearest');q=gaussian_filter(fill(np.where(q>8,np.nan,q)),2./st,mode='nearest');q=np.minimum(q,np.where(no,9.,c))-.003;zs=gaussian_filter(fill(c.copy()),1./st,mode='nearest')+.0025
    b=gaussian_filter(np.maximum(PC(HL[:,0],HL[:,1])(np.abs(A)),-16),2.,mode='nearest')[None]
    # 두께는 다발 테두리를 따라 돈다(2026-12-31 사용자가 그린 선): 테두리에서 ed도 들어가면 두피까지 꽉 찬다. 다발 폭이 좁으면(가르마 끝·앞가닥 뿌리) 그 가운데에서 꽉 차 V로 모인다. 높이로 줄이면 중간에 선반이 생긴다
    k=(mg(A)[None]-.4)*(1-.75*ss(16,24,E)*(kd>0))+.4+kd*ss(1,-5,E-b)
    wd=gaussian_filter(maximum_filter(ds,int(2*ed/st)|1,mode='nearest'),2./st,mode='nearest');el_=np.clip((wd-k)*.8,1.2,ed);el_=1.+(el_-1.)*ss(.5,-11,E-b);      # 헤어라인에서는 벽처럼 서서 위쪽 면과 이어지고, 내려가며 둥글어진다
    x=np.clip((ds-k)/el_,0,1);rd=np.sqrt(np.clip(1-(1-x)**2,0,1))
    rt=np.where((A[None]>9)&(A[None]<62)&(kd>0),np.maximum(b,13*ss(62,46,A)[None]*ss(9,14,A)[None]),b)*np.ones(ds.shape);f=1-np.sqrt(1-np.clip(1+(E-rt)/dn,0,1)**2);f=np.where(E>=rt,1.,f)      # 헤어라인 아래로는 가닥을 따라 아치로 얇아진다
    l0=np.where(np.isnan(i_),0,i_)-.002;l0=gaussian_filter(np.where(E<b+1,-.002,l0),2./st);T=np.maximum(q-l0,0)*f*rd
    w=ss(0,1.2,ds-k);r=(q-T)*w+zs*(1-w);r=gaussian_filter(r,.8);r=np.where(ds>k+2,np.minimum(r,q),r)
    r=np.where(E<np.where((A[None]>10)&(kd>0),np.maximum(b-4,12),b-4),np.minimum(r,np.where(no,r,c)+np.where(A[None]>10,-.0015,.0006)),r)      # 얇은 가닥 끝을 뚫고 나오지 않게
    r=np.where((np.abs(A)[None]<4)&(E<b+12)&(kd==0)&~no,np.minimum(r,np.where(no,r,c)-.003),r)      # 가르마 골의 얇은 혀를 뚫지 않게
    if not kd:
        ou=gaussian_filter(minimum_filter(np.where(no,r+.03,np.nan_to_num(o)),13,mode='nearest'),3.,mode='nearest')-.009;r=r+np.clip(ou-r,0,.05)*ss(el[0]+13,el[0]+2,E)      # 아래 끝은 가닥 안쪽 면 뒤로 휘어 들어가 숨는다
    dp=np.maximum(q-r,0);dp=gaussian_filter(dp,1.5)      # 가장자리와 나란히 흐르는 결은 깊이로 매긴다
    lim=gaussian_filter(np.where(no,9.,np.nan_to_num(o)),0)-.0018;r=np.minimum(r,np.where(no,9.,lim))      # 겉면이 한 겹뿐인 뿌리에서 밖으로 뚫고 나오지 않게(검은 점선)
    ov=over*ss(15,21,np.abs(A))[None]
    if over:r=r+.007*ss(-.5,over,E-b)*(ov>0)      # 이어진 면(vault) 뒤로 조금 더 올라가 겹친다 — 딱 맞대면 앞머리 테두리 쪽에 턱이 남는다
    P=C+dd*(s+r.ravel())[:,None];T_,N=grid(P,ne,na,np.ones((ne,na),bool),-1)
    F=np.minimum(ds-k+.5,np.maximum(E-b+dn+5,(ds-k-1.5)*2))
    if kd:F=np.where((A[None]>9)&(A[None]<60),np.minimum(ds-k+.5,E-rt+dn-1),F)
    if kd:F=np.where((A[None]<-46)&(E<-14),-99,F)      # 얇은 가닥 끝·가는 앞가닥 뒤는 뺀다
    F=np.minimum(F,np.where((A[None]>-cut[0])&(A[None]<cut[1]),b+.5+ov-E,99))      # 헤어라인 위는 쓸어 올린 머리(sweep)가 막는다 — 겹치면 톱니 경계가 보인다
    if not kd:F=np.minimum(F,(gaussian_filter((~no).astype(float),2.5)-.85)*20+99*ss(-20,-12,E))      # 가닥 틈에 매달린 끝 조각은 잘라 낸다
    F=F.ravel();T_,V=clip(P,T_,F)
    u=np.isin(m['K'],up);_,j=cKDTree(m['P'][u]).query(P);S=m['S'][u][j]*(1-.7*(f*rd).ravel())
    # 안쪽 면은 바깥 면과 똑같이 보이게 한다(2026-12-31 사용자: 이상한 주름이 있다): 면 방향·밝기·결을 같은 방향의 바깥 가닥에서 그대로 옮긴다. 새 결을 지어 넣지 않는다
    gs=un(np.stack([gaussian_filter(N[:,k].reshape(ne,na),3.,mode='nearest').ravel() for k in range(3)],-1));N,Ao=skinof(m,up,dd,ne,na,kd,1,gs[:,0]);N=lit(dd,gs)
    U=np.tile(UM,(len(P),1))
    i0,i1,t=(np.array(v) for v in zip(*V));t=t[:,None];mx=lambda X:np.concatenate([X,X[i0]*(1-t[:,0] if X.ndim==1 else 1-t)+X[i1]*(t[:,0] if X.ndim==1 else t)])
    P,N,U,S,Ao=(mx(X) for X in(P,N,U,S,Ao));cc=trimesh.graph.connected_component_labels(trimesh.graph.face_adjacency(T_),node_count=len(T_));T_=T_[np.bincount(cc)[cc]>150];P=sew(m,up,P,T_,el=lambda p:azel(un(p-C)));g=np.unique(T_);mp=np.full(len(P),-1);mp[g]=np.arange(len(g))
    print('채운 두께 최대 %.3f'%T.max());return dict(P=P[g],N=un(N[g]),I=mp[T_],U=U[g],S=S[g],A=Ao[g])
if __name__=='__main__':
    b=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode();D=copy.deepcopy(G)
    for k in('sideb','wave','guile'):
        m=load(k);n0=len(m['I'])
        if k=='sideb':m=bury(flat(m,46,az=170),[26,46]);m=add(m,cap(m,(-74,-10)),vis=False)
        if k=='wave':m=tip(m)
        if k=='guile':m=dict(m,I=m['I'][m['K'][m['I'][:,0]]!=14])      # 왼쪽 옆머리 안쪽에만 보이던 덧가닥. 겉에서는 안 보인다(2027-01-01 사용자: 붙어 있는 것 빼라)
        W=sweep(m,SL[k]['up'],SL[k]['HL'],(18,24.5,3.2) if k=='sideb' else None,di=(999,998),az=(-104,75 if k=='sideb' else 104),el=(-34,46),fa=(40,55) if k=='sideb' else None,dq=.004 if k=='wave' else .005)
        if k=='guile':m=add(add(soften(m,SL[k]['up'],SL[k]['kd']),line(m),q=8),back(m,W,SL[k]['up']),q=8)
        else:
            L=solid(m,**SL[k]);V=vault(m,W,lo=25 if k=='guile' else 11 if k=='wave' else None,hi=68 if k=='guile' else 102,wd=6 if k=='wave' else 13)
            ds,j=cKDTree(V['P']).query(L['P'],k=6);w=ss(.075,.008,ds[:,0]);L['N']=un(L['N']*(1-w[:,None])+un(V['N'][j].mean(1))*w[:,None]);L['A']=L['A']*(1-w)+V['A'][j].mean(1)*w      # 헤어라인에서 맞닿는 두 면의 빛을 잇는다
            if k!='sideb':L=melt(L,m,SL[k]['HL'])
            if k=='sideb':      # 오른쪽은 안감(26·46)이 이미 이어져 있다 — 채움면 끝이 톱니로 삐져나왔다
                V=feather(V,m,[24,25,26,27,46],95)
                T_=L['I'][(azel(un(L['P']-C))[0][L['I']]<20).all(1)];g_=np.unique(T_);mp_=np.full(len(L['P']),-1);mp_[g_]=np.arange(len(g_));L={q:mp_[T_] if q=='I' else L[q][g_] for q in L}
            m=same(m,SL[k]['up'],SL[k]['kd'],1,18 if k=='guile' else 9)
            if k=='guile':m=hush(m,[13,19,20,36],[24,25])
            if k=='wave':m=lift(m,W,[23,24],1)
            if k!='sideb':m=sink(m,V,[23,24] if k=='wave' else [24,25],SL[k]['HL'],(lambda a:ss(5,14,a)) if k=='wave' else lambda a:ss(30,41,a),0. if k=='wave' else .97,None if k=='wave' else lambda a:ss(24,35,a))      # 색은 면보다 먼저 녹인다 — 만나는 선이 물결로 보였다
            if k=='wave':m=root(calm(m,L,SL[k]['up']));m,L,V=comb(m,V,L,W,SL[k]['up']);m=under(m,V,[10,12],[0,1,5,6,7,8,9,11]);m=under(m,{q:L[q][azel(un(L['P']-C))[1]>-27] for q in('P','N','A')},[9,11],[10,12],.012,.03)
            m=add(add(m,L,q=8),V,q=8)
        h=next(h for h in D['hairs'] if h['id']==k)
        h.update(p=b(np.round(m['P']*16384).clip(-32767,32767).astype('<i2')),n=b(np.round(un(m['N'])*127).astype('i1')),i=b(m['I'].astype('<u2')),uv=b(np.round(m['U'].clip(0,1)*65535).astype('<u2')),sw=b(np.round(m['S']).astype('u1')),k=b(m['K'].astype('u1')),ao=b(np.round(m['A']).clip(0,255).astype('u1')))
        h['bb']=1      # 뒷면도 겉과 같은 빛(play/35 hairBk)
        if h.get('inn'):h['inn']=b(np.round(m['Q']).clip(0,255).astype('u1'))
        if m['fl']:h['fl']=int(m['fl'])
        print(k,'삼각형',n0,'→',len(m['I']),'점',len(m['P']))
    json.dump(D,open(sys.argv[2],'w'),separators=(',',':'),ensure_ascii=False)
