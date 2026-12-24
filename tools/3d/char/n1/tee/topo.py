import numpy as np,collections
d=np.load('/home/claude/new/tee/dg.npz')
def load(k):
    P=d[k+'|position'].reshape(-1,3).astype(float);O=d[k+'|op'].reshape(-1,3).astype(float);T=d[k+'|i'].reshape(-1,3).astype(int);Q=np.concatenate([T[0::2],T[1::2,2:]],1);assert (T[0::2,0]==T[1::2,0]).all() and (T[0::2,2]==T[1::2,1]).all()
    E=np.unique(np.sort(np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)]),1),axis=0,return_counts=True);B=E[0][E[1]==1];E=E[0]
    A=collections.defaultdict(list)
    for a,b in E:A[a].append(b);A[b].append(a)
    adj=collections.defaultdict(list)
    for a,b in B:adj[a].append(b);adj[b].append(a)
    L=[];seen=set()
    for s in adj:
        if s in seen:continue
        l=[s];seen.add(s)
        while 1:
            n=[x for x in adj[l[-1]] if x not in seen]
            if not n:break
            l.append(n[0]);seen.add(n[0])
        L.append(np.array(l))
    o={}
    for l in L:
        c=P[l].mean(0);o['slL' if c[0]>.05 else 'slR' if c[0]<-.05 else 'neck' if c[1]>.45 else 'hem']=l
    # 고리: 안쪽 끝에서 사각형을 따라 한 줄씩
    def rings(l,n):
        R=[l];used=set(l.tolist())
        for _ in range(n):
            r=[]
            for v in R[-1]:
                m=[x for x in A[v] if x not in used]
                if len(m)!=1:return R
                r.append(m[0])
            if len(set(r))!=len(r):return R
            R.append(np.array(r));used|=set(r)
        return R
    return P,O,Q,E,A,{k:rings(v,40) for k,v in o.items()}
if __name__=='__main__':
    for k in('반팔티/1806','긴팔티/2094','민소매/1326'):
        P,O,Q,E,A,R=load(k);print(k,len(P),len(Q))
        for n,r in R.items():print(n,len(r),'고리',[tuple(P[x].mean(0).round(3)) for x in r][:18])
