import sys,types;sys.path.insert(0,'/home/claude/float/tools/3d/char/n2');sys.path.insert(0,'/home/claude/float/tools/3d/char')
import os,json,base64,numpy as np;os.chdir('/home/claude/float/tools/3d/char/n2');import cloth as C,time
SIDE=float(sys.argv[1]) if len(sys.argv)>1 else .6345;OUT=sys.argv[2] if len(sys.argv)>2 else '/home/claude/w/g_tee.json'
def band(f,T,wd):   # T에서 옷 겉면을 따라 wd만큼 내려간 고리: 어디서나 폭이 같다
    ys=np.linspace(.57,.66,361);out=[]
    for k,ph in enumerate(C.PHN):
        r=C.rad(f,ys,np.full(len(ys),ph));P=np.stack([r*np.sin(ph),ys,C.ZC+r*np.cos(ph)],1);d=np.linalg.norm(P-T[k],axis=1)-wd;m=np.nonzero((d[:-1]>0)&(d[1:]<=0)&(ys[1:]<T[k,1]))[0];i=m[-1];t=d[i]/(d[i]-d[i+1]);out.append(P[i]+(P[i+1]-P[i])*t)
    O=np.array(out)
    for _ in range(40):O[1:-1]=(O[:-2]+2*O[1:-1]+O[2:])/4
    O[[0,-1],0]=0;return O
CC=.93
def ucurve(f,yF,yS,yB,gap):   # 앞은 둥근 U, 옆에서는 기울기가 끝까지 서지 않게 잘라 둥글게 넘긴다
    P=C.PHN;y=np.where(P<np.pi/2,yF+(yS-yF)*np.sin(P)**2,yB+(yS-yB)*np.sin(P)**2)
    for _ in range(14):
        r=C.rad(f,y,P)+gap;x=r*np.sin(P);u=np.clip(x/x[100],0,1);w=(1-np.sqrt(1-(CC*u)**2))/(1-np.sqrt(1-CC**2));y1=np.where(P<=np.pi/2,yF+(yS-yF)*w,yB+(yS-yB)*w)
        for _ in range(60):y1[1:-1]=(y1[:-2]+2*y1[1:-1]+y1[2:])/4;y1[0]=y1[1];y1[-1]=y1[-2]
        y=y*.5+y1*.5
    r=C.rad(f,y,P)+gap
    for _ in range(3):r[1:-1]=(r[:-2]+2*r[1:-1]+r[2:])/4
    return np.stack([r*np.sin(P),y,C.ZC+r*np.cos(P)],1)
def nkrings(kind,f,_c={}):
    if kind in _c:return _c[kind]
    a,b,h=C.NKP[kind];T=ucurve(C._SK,b[0]-.001,SIDE,b[2],.0030);O=band(f,T,.0165);d=T-O;print('띠 폭',np.linalg.norm(d,axis=1)[::25].round(4),'윗선',T[::25,1].round(4),'아랫선',O[::25,1].round(4))
    tg=np.gradient(O,axis=0);tg[0,1:]=0;tg[-1,1:]=0;n=np.cross(d,tg);n/=np.linalg.norm(n,axis=1)[:,None];n*=np.sign((n*np.stack([np.sin(C.PHN),0*C.PHN+.5,np.cos(C.PHN)],1)).sum(1))[:,None]
    L=[O]+[O+d*s_+n*h*q for s_,q in((.04,.62),(.16,1.),(.50,1.15),(.84,1.),(.98,.35))];e=np.stack([np.sin(C.PHN),0*C.PHN,np.cos(C.PHN)],1);L+=[T-e*.0030-[0,.0004,0],T-e*.0065-[0,.0045,0],T-e*.0080-[0,.0110,0]];L=np.array(L);L[:,[0,-1],0]=0;_c[kind]=L;return L
if SIDE>0:C.nkrings=nkrings
C.weights=lambda X,Q,*a,**k:(np.tile(np.eye(27)[1],(len(X),1)),np.zeros(len(X)))
t0=time.time();G=json.load(open('/home/claude/float/tools/3d/char/n1game.json'));T=G['n2']['tops']['반팔티'];t=C.top('반팔티');print(len(t['p']),len(base64.b64decode(T['p']))//6,round(time.time()-t0))
b64=lambda a,y:base64.b64encode(np.asarray(a).astype(y).tobytes()).decode();op=np.frombuffer(base64.b64decode(T['p']),'<i2').reshape(-1,3)/16384
print('지금과 차이 최대',abs(op-t['p']).max() if len(op)==len(t['p']) else '점 수 다름');oi=np.frombuffer(base64.b64decode(T['i']),'<u2')
raw=open('/home/claude/float/tools/3d/char/n1game.json',encoding='utf-8').read();np_=b64(np.round(t['p'].ravel()*16384),'<i2');nn=b64(np.round(t['n'].ravel()*127),'i1');print('자리',raw.count(T['p']),raw.count(T['n']));raw=raw.replace(T['p'],np_,1).replace(T['n'],nn,1);open(OUT,'w',encoding='utf-8').write(raw)
