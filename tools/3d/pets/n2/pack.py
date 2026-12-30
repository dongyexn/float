"""본편용 자료 묶기: pets2.json(품종마다 base64 배열) → pets2.pk.json(품종마다 차이값으로 바꿔 압축한 한 덩이). 읽는 쪽은 petkit.js의 PETUNZ. python3 pack.py"""
import json,base64,zlib,os,sys
import numpy as np
D=os.path.dirname(os.path.abspath(__file__));K=(('p','<u2',3),('q','i1',3),('f','i1',4),('g','i1',4),('i','u1',4),('w','u1',4),('t','<u2',3))
def one(d):
    o={k:v for k,v in d.items() if k not in dict((a,1) for a,_,_ in K)};R=[];d=dict(d)
    A={k:np.frombuffer(base64.b64decode(d[k]),t).reshape(-1,n) for k,t,n in K}
    # 점을 삼각형이 쓰는 차례로 다시 늘어놓는다 → 이웃 점의 값이 비슷해 차이가 작다
    t=A['t'].ravel();_,f=np.unique(t,return_index=True);od=t[np.sort(f)];rest=np.setdiff1d(np.arange(len(A['p'])),od);od=np.r_[od,rest].astype(int);iv=np.empty(len(od),int);iv[od]=np.arange(len(od))
    for k in 'pqfgiw':A[k]=A[k][od]
    A['t']=iv[A['t']].astype('<u2')
    for k,t,n in K:
        x=A[k];w=x.dtype.itemsize;u=x.astype('<u%d'%w,casting='unsafe') if w>1 else x.view('u1')
        y=(u.T.ravel() if k!='t' else u.ravel());y=np.diff(y,prepend=y[:1]*0).astype(y.dtype)
        b=y.view('u1').reshape(-1,w).T.tobytes();R.append(b)
    c=zlib.compressobj(9,zlib.DEFLATED,-15,9);z=c.compress(b''.join(R))+c.flush();o['z']=base64.b64encode(z).decode();o['nt']=len(A['t']);return o,len(z)
if __name__=='__main__':
    O=json.load(open(D+'/pets2.json'));P={};s=0
    for n,d in O.items():P[n],l=one(d);s+=l
    json.dump(P,open(D+'/pets2.pk.json','w'),separators=(',',':'));print(len(P),'품종 묶음 %.2fMB (품종마다 %dKB)'%(s/1e6,s/len(P)/1e3))
