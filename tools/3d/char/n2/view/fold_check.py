from pose_ev import *
import sys
def rep(gj,bz,show=12):
    G=json.load(open(gj));o=G['outer']['바시티'];P,Q,J,W=load(o);jb=U(o['jb'],'<i2').reshape(-1,4)/16384.;b=np.load(bz);O=b['o'];sg=b['sg'];n0=fn(P,Q);out=jb[Q,3].max(1)<.5
    # 띠 고리(오른·왼)
    inv={}
    for i,(a,c) in enumerate(zip(O,sg)):inv[(int(a),-1 if c<0 else 1)]=i
    LP=[[inv.get((int(v),s),inv.get((int(v),1))) for v in r] for s in(1,-1) for r in b['rows']]
    F={};B={}
    for k,nm in enumerate(NM):
        Y,_=skin(k,P,J,W);n=fn(Y,Q);_,rn=skin(k,P[Q[:,0]],J[Q[:,0]],W[Q[:,0]],n0);f=((n*rn).sum(1)<0)&out;v=1e4*np.linalg.norm(n0,axis=1)[f].sum()/2
        if v>F.get(nm[0],(-1,))[0]:F[nm[0]]=(v,nm[1],int(f.sum()))
        for q,l in enumerate(LP):
            y=Y[l];e=np.roll(y,-1,0)-y;ln=np.linalg.norm(e,axis=1);h=e/ln[:,None];ang=np.degrees(np.arccos(np.clip((h*np.roll(h,1,0)).sum(1),-1,1)));x=np.abs(ang-(np.roll(ang,1)+np.roll(ang,-1))/2)
            i=int(x.argmax())
            if x[i]>B.get(nm[0],(-1,))[0]:B[nm[0]]=(x[i],nm[1],q,i,round(ln.min()/np.median(ln),2),ang.max())
    print('뒤집힌 넓이 합',round(sum(v[0] for v in F.values()),0),[(a,round(v[0],1),v[1],v[2]) for a,v in sorted(F.items(),key=lambda q:-q[1][0])[:show]])
    print('띠 꺾임 합',round(sum(v[0] for v in B.values()),0));[print('  ',a,[round(float(z),2) for z in v]) for a,v in sorted(B.items(),key=lambda q:-q[1][0])[:show]]
if __name__=='__main__':rep(*sys.argv[1:3])
