"""가볍게: 어느 방향에서도 안 보이는 면(겹친 속층)을 덜어 낸다. 보이는 면 둘레 한 줄은 남긴다(고개 흔들림·모자 눌림 여유)"""
import numpy as np,igl
from flow import hd
def cull(z,nd=420,ring=1,extra=None,keep=None,fine=False,must=None):
    V,Q=z['V'].astype(float),z['Q'];T=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]);Hh,hq,_=hd.head(8)
    VA=[V,Hh];FA=[T,np.concatenate([hq[:,[0,1,2]],hq[:,[0,2,3]]])+len(V)]
    if extra is not None:VA.append(extra[0]);FA.append(extra[1]+len(V)+len(Hh))
    Va=np.concatenate(VA);Fa=np.concatenate(FA).astype(np.int64)
    i=np.arange(nd)+.5;y=1-1.80*i/nd;p=np.pi*(1+5**.5)*i;s=np.sqrt(1-y*y);D=np.stack([s*np.cos(p),y,s*np.sin(p)],1)      # 아주 밑(턱 밑)에서 올려다보는 쪽만 뺀다
    # 표본은 실제 삼각형 위에서 뽑는다(휜 사각형의 이중선형 중심은 면 속에 묻혀, 보이는 면을 숨은 면으로 오판해 네모 구멍이 났다)
    c=V[Q];w=np.array([[1,1,1,0],[1,0,1,1],[4,1,1,0],[1,4,1,0],[1,1,4,0],[4,0,1,1],[1,0,4,1],[1,0,1,4]]+([[14,1,1,0],[1,14,1,0],[1,1,14,0],[1,0,1,14],[8,8,1,0],[1,8,8,0],[1,0,8,8],[8,0,1,8]] if fine else []),float);w/=w.sum(1)[:,None]
    S=np.einsum('sk,qkc->qsc',w,c);n=np.cross(c[:,2]-c[:,0],c[:,3]-c[:,1]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
    try:
        from embreex.mesh_construction import TriangleMesh
        from embreex import rtcore_scene as rs
        sc=rs.EmbreeScene();TriangleMesh(sc,Va[Fa].astype(np.float32));hit=lambda o,d:sc.run(o.astype(np.float32),d.astype(np.float32))>=0
    except ImportError:
        hit=lambda o,d:igl.ray_mesh_intersect
    vis=np.zeros(len(Q),bool)
    for d in D:
        I=np.nonzero(~vis)[0]
        if not len(I):break
        sg=np.sign((n[I]@d));o=(S[I]+(n[I]*sg[:,None])[:,None]*4e-4).reshape(-1,3);h=hit(o,np.broadcast_to(d,o.shape).copy()).reshape(len(I),-1);vis[I[~h.all(1)]]=True
    k=vis.copy()
    for _ in range(ring):
        m=np.zeros(len(V),bool);m[Q[k].ravel()]=True;k=m[Q].any(1)
    if keep:k|=(z['K'][Q[:,0]]==list(z['names']).index(keep[0]))&(V[Q][:,:,1].min(1)>keep[1])      # 골 사이로 실낱같이 비치는 받침 면은 남긴다
    if must is not None:k|=must
    Q2=Q[k];u=np.unique(Q2);mp=np.full(len(V),-1);mp[u]=np.arange(len(u));Q2=mp[Q2]
    o={a:(z[a][u] if hasattr(z[a],'shape') and z[a].shape[:1]==(len(V),) else z[a]) for a in z};o['Q']=Q2;o['F']=np.concatenate([Q2[:,[0,1,2]],Q2[:,[0,2,3]]]);o['kept']=k
    print('보이는 면',int(vis.sum()),'남긴 면',len(Q2),'/',len(Q),' 점',len(u),'/',len(V));return o
