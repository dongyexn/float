"""이음매 재기: 손목 고리 둘레의 면 꺾임(이웃 두 면 사이 각)과 점 법선-면 법선 차이. 팔 가운데(비교용)와 나란히"""
import json,sys,base64,numpy as np
def dec(J):
    D=lambda k,t:np.frombuffer(base64.b64decode(J[k]),t);return D('p',np.int16).reshape(-1,3)/16384.,D('n',np.int8).reshape(-1,3)/127.,D('i',np.uint16).reshape(-1,3)
def seam(J,lab):
    P,N,I=dec(J);HC=np.array([.264,.360,.0945]);d1=np.load('/tmp/hb.npz')['d1'];d1=np.r_[d1,0]
    for sg in (1,-1):
        L=(P*[sg,1,1]-HC)@d1;s=P[:,0]*sg>.15;T=I[s[I].all(1)];fn=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);A=np.linalg.norm(fn,axis=1);fn/=np.maximum(A,1e-12)[:,None]
        E={}
        for t,q in enumerate(T):
            for a,b in ((0,1),(1,2),(2,0)):E.setdefault(tuple(sorted((q[a],q[b]))),[]).append(t)
        op=[e for e,v in E.items() if len(v)!=2 and L[list(e)].mean()>-.12];r=[]
        for lo,hi in ((-.110,-.085),(-.074,-.054),(-.054,-.035)):
            k=[(np.degrees(np.arccos(np.clip(fn[v[0]]@fn[v[1]],-1,1)))) for e,v in E.items() if len(v)==2 and lo<L[list(e)].mean()<hi];c=L[T].mean(1);m=(c>lo)&(c<hi);dv=np.degrees(np.arccos(np.clip((N[T[m]]*fn[m][:,None]).sum(-1)/np.linalg.norm(N[T[m]],axis=-1),-1,1)));r.append((round(np.percentile(k,95),1),round(max(k),1),round(dv.max(),1)))
        print(lab,'왼' if sg>0 else '오','열린 변',len(op),'뒤집힘',int((A[ (L[T].mean(1)>-.12)]<1e-10).sum()),'[꺾임95%,최대,법선차] 팔',r[0],'이음',r[1],'손목',r[2])
if __name__=='__main__':
    import os;J=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','n1game.json')))['n2']['body'];seam(J,'지금')
