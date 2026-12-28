from util import *
ORD={'sideb':[[k,k+1] for k in range(0,26,2)]+[[29,30],[31,32],[33,34],[35,36],[37,38],[39,40],[26],[27,28],[41],[44,45]],
'guile':[[0,1,2],[3,4,5],[6,7,8],[9,10,11],[12,13,14],[15,16,17],[18,19,20],[21,22,23],[26,27,28],[29,30,31],[24,25]]+[[k,k+1] for k in(76,66,78,68,80,70,82,72,84)]+[[37],[56,57,58,59],[40,41]],
'garma':[[k,k+1] for k in(60,62,64,66,48,68,70,38,72,74,54,76,78,50,80,82,84,86,40,36,46,52,42)]+[[1],[0]],
'wave':[[9],[11],[10],[12],[3],[1],[5],[2],[4],[0],[6],[17,18],[13],[19,20]]}
def tuck(m,order,g=.012,mx=.006,near=1.0,elmin=-30,nob=(),g0=None,wd=3.):
    m=dict(m,P=m['P'].copy());tot=0
    for i,L in enumerate(order[1:],1):
        v=np.nonzero(np.isin(m['K'],L))[0]
        if not len(v):continue
        P=m['P'][v]-C;r=np.linalg.norm(P,axis=1);d=P/r[:,None];el=azel(d)[1];s=skin(d);n=r.copy()
        for U in order[:i]:
            if (L[0],U[0]) in nob:continue
            x=rad(m,U[:1],d,0.);h=(x>0)&(r-x<mx)&(el>elmin)
            if h.any():
                G=np.full(len(v),g)
                if g0 is not None:
                    b_=rim(m,U[:1])
                    if len(b_):G=g0+(g-g0)*ss(.3,wd,np.degrees(cKDTree(un(m['P'][b_]-C)).query(d)[0]))
                n[h]=np.minimum(n[h],(x-G)[h])
            b=rim(m,U[:1])
            if len(b):
                Q=m['P'][b]-C;rq=np.linalg.norm(Q,axis=1);ds,ix=cKDTree(un(Q)).query(d);a=np.degrees(ds);q=(x<0)&(a<near)&(r-rq[ix]<mx)&(el>elmin);n[q]=np.minimum(n[q],rq[ix][q]-.0025*ss(near,near*.4,a[q]))
        n=np.maximum(n,np.minimum(r,s+.0004));tot+=(r-n>1e-4).sum();m['P'][v]=C+d*n[:,None]
    print('내린 점',tot);return m
