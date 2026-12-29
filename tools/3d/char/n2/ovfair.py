"""빼 입은 셔츠 가슴 옆~소매를 한 면으로 편다(char.js OVF). python3 ovfair.py <게임에서 뽑은 json>
입력 {"셔츠0":[["티",좌표,면번호]],"반팔셔츠0":…} = OVF를 비우고 셔츠를 입힌 주민의 chrCloth(cn 티) geometry. 몸판(cloth.py OVER)이나 OVC를 바꾸면 다시 뽑는다."""
import sys,base64
import json,numpy as np,scipy.sparse as sp,scipy.sparse.linalg as sl
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def weld(P):
    _,f,i=np.unique(np.round(P*2e4).astype(int),axis=0,return_index=True,return_inverse=True);return f,i.ravel()
def nrm(X,F):
    n=np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]]);N=np.zeros_like(X)
    for k in range(3):np.add.at(N,F[:,k],n)
    return N/(np.linalg.norm(N,axis=1)[:,None]+1e-12)
def region(X,p):
    """앞뒤 어깨~겨드랑이 위. 가운데 단·깃 속·소매 아래쪽·겨드랑이 밑점은 붙잡는다"""
    x=np.abs(X[:,0]);y=X[:,1];z=np.abs(X[:,2]-.097)
    a=p.get('x1',.168);return sm(.030,.060,x)*sm(a,a-.028,x)*sm(p['y0'],p['y0']+.035,y)*sm(.628,.596,y)*sm(p.get('z0',.004),p.get('z0',.004)+.018,z)
def fair(P,I,p):
    f,i=weld(P);X=P[f];F=i[I];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])];n=len(X)
    R=[];C=[];V=[]
    for a,b,c in((0,1,2),(1,2,0),(2,0,1)):
        u=X[F[:,a]]-X[F[:,c]];v=X[F[:,b]]-X[F[:,c]];ct=np.clip((u*v).sum(1)/(np.linalg.norm(np.cross(u,v),axis=1)+1e-12),.05,3)*.5
        R+=[F[:,a],F[:,b]];C+=[F[:,b],F[:,a]];V+=[ct,ct]
    W=sp.csr_matrix((np.concatenate(V),(np.concatenate(R),np.concatenate(C))),(n,n));L=sp.diags(np.asarray(W.sum(1)).ravel())-W
    ar=np.zeros(n);A=np.linalg.norm(np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]]),axis=1)/6
    for k in range(3):np.add.at(ar,F[:,k],A)
    ar=np.maximum(ar,np.median(ar)*.05);Mi=sp.diags(1/ar);g=region(X,p);B=L@Mi@L;w=ar*(p['k']**-4)*(10**(5*(1-g))) # k: 이 길이보다 잔 굴곡을 편다
    Y=np.stack([sl.spsolve((B+sp.diags(w)).tocsc(),w*X[:,k]) for k in range(3)],1)
    if p.get('full'):
        D=(Y-X)*sm(0,.15,g)[:,None];l=np.linalg.norm(D,axis=1);D*=(np.minimum(l,p['full'])/(l+1e-12))[:,None];D[np.abs(X[:,0])<1e-6,0]=0;return X,X+D,F,i,l,g
    N=nrm(X,F);h=((Y-X)*N).sum(1)*sm(0,.15,g);h=np.clip(h,-p.get('in',.006),p.get('out',.006));Z=X+N*h[:,None]
    Z[:,0]=np.where(np.abs(X[:,0])<1e-6,0,Z[:,0]);return X,Z,F,i,h,g
r=json.load(open(sys.argv[1]));out=[]
for k in('셔츠0','반팔셔츠0'):
    P=np.array(r[k][0][1]).reshape(-1,3);I=np.array(r[k][0][2]).reshape(-1,3);X,Z,F,i,h,g=fair(P,I,{'k':.05,'y0':.42,'x1':.20,'full':.012})
    # 좌우 같게
    from scipy.spatial import cKDTree
    j=cKDTree(X).query(X*[-1,1,1])[1];D=Z-X;ok=np.linalg.norm(X-X[j]*[-1,1,1],axis=1)<.0008;D=np.where(ok[:,None],(D+D[j]*[-1,1,1])/2,D);print('대칭 짝',ok.mean());H=np.round(D[i]*1e5).astype(int);nz=H.any(1)
    # 이어진 구간만: [건너뛸 수, 길이, 값...]
    s=[];a=0;n=len(H);idx=np.nonzero(nz)[0];p0=0
    while a<len(idx):
        b=a
        while b+1<len(idx) and idx[b+1]-idx[b]<4:b+=1
        s+=[idx[a]-p0,idx[b]-idx[a]+1]+H[idx[a]:idx[b]+1].ravel().tolist();p0=idx[b]+1;a=b+1
    b64=base64.b64encode(np.array(s,'<i2').tobytes()).decode();out.append((n,b64));print(k,n,nz.sum(),len(b64),np.linalg.norm(D,axis=1).max())
print(','.join("%d:'%s'"%o for o in out))   # char.js OVF에 옮긴다
