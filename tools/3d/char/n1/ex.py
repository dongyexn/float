import json,base64,pickle,sys,numpy as np
sys.path.insert(0,'/home/claude/work')
import nb,hd,cl
from body2 import ss
D=json.load(open('/tmp/d398.json'))
b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
pos=lambda P:b64(np.round(np.asarray(P)*20000).clip(-32767,32767).astype('<i2'))
THI=.015;NEW=False   # 허벅지(y .150~.265)를 이만큼 눌러 짧게. 몸·옷·뼈·머리에 똑같이 쓴다. 손은 모양 그대로 내려온다
def low(P):
    P=np.array(P,float);t=np.clip((P[...,1]-.150)/.115,0,1);P[...,1]-=THI*np.maximum(t,ss(.150,.168,np.abs(P[...,0]))*(P[...,1]>.15));return P
def mesh(P,I,J=None,W=None,N=None,C=None,UV=None,E=None,col=None,**k):
    P=low(P) if NEW else np.asarray(P);d=dict(n=len(P),p=pos(P),i=b64(np.asarray(I).astype('<u2' if len(P)<65536 else '<u4')),**k)
    if J is not None:
        w=np.round(W*255).astype(int);w[:,0]+=255-w.sum(1);d['j']=b64(J.astype('u1'));d['w']=b64(w.astype('u1'))
    if N is not None:d['no']=b64(np.round(np.asarray(N)*127).astype('i1'))
    if C is not None:d['c']=b64(np.round(np.asarray(C).clip(0,1)*65535).astype('<u2'))
    if UV is not None:d['uv']=b64(np.round(np.asarray(UV)*65535).clip(0,65535).astype('<u2'))
    if E is not None:d['e']=b64(np.asarray(E).astype('<u2'))
    if col is not None:d['col']=[round(float(x),4) for x in col]
    return d
def edges(F):
    F=np.asarray(F);k=F.shape[1];e=np.concatenate([F[:,[i,(i+1)%k]] for i in range(k)]);e=np.unique(np.sort(e,1),axis=0);return e[e[:,0]!=e[:,1]]
def weld(P,F):
    q=np.round(P*1e4).astype(int);_,ix,iv=np.unique(q,axis=0,return_index=True,return_inverse=True);return ix[iv.ravel()][F]
tri=lambda Q:np.concatenate([np.asarray(Q)[:,[0,1,2]],np.asarray(Q)[:,[0,2,3]]])
def vn(P,F):
    n=np.zeros_like(P);t=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])
    for k in range(3):np.add.at(n,F[:,k],t)
    return n/(np.linalg.norm(n,axis=1)[:,None]+1e-12)
# ===== 옛 본편
OFF=np.array([0,0,-.094]);old=dict(bones=[],m={})
for b in D['dress']['bones']:old['bones'].append(dict(n=b['n'],p=b['p'],o=[round(float(x),5) for x in np.array(b['o'])+OFF]))
def oget(k,nm,nth=0):return [x for x in D[k]['R'] if x['n']==nm][nth]
def ocv(x,col=None,**k):
    A=x['A'];P=np.array(A['position']).reshape(-1,3);N=np.array(A['normal']).reshape(-1,3);J=W=None
    if x['skin']:J=np.array(A['skinIndex']).reshape(-1,4);W=np.array(A['skinWeight']).reshape(-1,4)
    else:M=np.array(x['mw']).reshape(4,4).T;P=P@M[:3,:3].T+M[:3,3];R=M[:3,:3]/np.linalg.norm(M[:3,:3],axis=0);N=N@R.T;J=np.zeros((len(P),4),int);J[:,0]=4;W=np.zeros((len(P),4));W[:,0]=1
    P=P+OFF;I=np.array(x['I']) if x['I'] else np.arange(len(P));F=I.reshape(-1,3);C=np.array(A['color']).reshape(-1,3) if 'color' in A else None;UV=np.array(A['uv']).reshape(-1,2) if 'uv' in A else None
    return dict(P=P,F=F,J=J,W=W,N=N,C=C,UV=UV)
HC_=[c*2. for c in D['dress']['R'][0]['col']]
SKIN=oget('nude','chrBody')['col']
def oput(name,x,col=None,wire=True,C=None):
    o=ocv(x);old['m'][name]=mesh(o['P'],o['F'].ravel(),o['J'],o['W'],o['N'],C if C is not None else o['C'],o['UV'],edges(weld(o['P'],o['F'])) if wire else None,col,nf=len(o['F']))
    return o
CL=[.0467,.1022,.2541];KH=[.56,.44,.29]
bn=oput('body',oget('nude','chrBody'),SKIN);bd=oput('bodyD',oget('dress','chrBody'),SKIN);oput('under',oget('nude','chrCloth'),[.85,.85,.85]);oput('tee',oget('dress','chrCloth',0),CL);oput('shorts',oget('dress','chrCloth',1),KH)
x=oget('dress','chrShoe');pt=np.array(x['A']['part']);y=np.array(x['A']['position']).reshape(-1,3)[:,1]
C=np.where((y<.022)[:,None],[.86,.85,.82],CL);C=np.where((y>.0885)[:,None],[.88,.88,.88],C);oput('shoe',x,[1,1,1],C=C)
hr=oput('hair',oget('dress','head01'),HC_,False);bald=oput('bald',oget('nude','head01'),oget('nude','head01')['col'],False);fc=oput('face',oget('dress','face01'),[1,1,1],False)
# ===== 새 설계
NEW=True
B=pickle.load(open('B.pkl','rb'));Cc=cl.mk();new=dict(bones=[dict(n=n,p=p,o=[round(float(v),5) for v in o]) for n,p,o in zip(nb.BN,nb.BP,low(nb.BO))],m={})
def nput(name,x,col,C=None,keep=None):
    P,Q,A,_=nb.mirror(x['P'],x['Q'],x['A'],x['S']);J,W=nb.pack4(A);F=tri(Q);N=vn(P,F)
    if 'N' in x:   # 겨드랑이는 든 자세에서 구한 면 방향
        f=~x['S'];n1=np.concatenate([x['N'],x['N'][f]*[-1,1,1]]);m1=np.concatenate([x['m'],x['m'][f]])[:,None];N=N*(1-m1)+n1*m1;N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
    if keep is not None:Q=Q[np.r_[keep,keep]]
    if C is not None:   # 색이 갈리는 면은 꼭짓점을 나눈다
        q0=np.array([c if c is not None else CL for c in C]);q0=np.concatenate([q0,q0]);key={};mp=[];nQ=np.zeros_like(Q);cs=[]
        for f in range(len(Q)):
            for k in range(4):
                t=(Q[f,k],tuple(q0[f]))
                if t not in key:key[t]=len(mp);mp.append(Q[f,k]);cs.append(q0[f])
                nQ[f,k]=key[t]
        P,J,W,N=P[mp],J[mp],W[mp],N[mp];Q=nQ;cs=np.array(cs)
    else:cs=None
    new['m'][name]=mesh(P,tri(Q).ravel(),J,W,N,cs,None,edges(Q),col,nf=len(Q)*2,nq=len(Q))
import pit
T_=Cc['tee'];n_=len(T_['P']);h0=n_-72-29*6-24;print('hem chk',np.linalg.norm(T_['P'][h0:h0+24]-T_['P'][n_-72:n_-48],axis=1).max().round(4))
T_['P'],T_['N'],T_['m']=pit.fix(T_['P'],T_['Q'],T_['A'],T_['S'],e=.0088,nl=72,hem=list(range(h0,h0+24)))
bx=dict(P=B['X'],Q=B['Q'],A=B['A'],S=B['S']);bx['P'],bx['N'],bx['m']=pit.fix(B['X'],B['Q'],B['A'],B['S'])
K=Cc['tee']['K'];JN=B['JN'];yq=B['X'][B['Q']].mean(1)[:,1];kd=[]
for t,yy in zip(B['QT'],yq):
    h=(t[0]=='t' and t[1]<JN-1) or (t[0]=='a' and t[1]<K-1) or (t[0]=='l' and (yy>.190 or yy<.072)) or t[0]=='s';kd.append(not h)
nput('body',bx,SKIN);nput('bodyD',bx,SKIN,keep=np.array(kd))
nput('under',Cc['under'],[.85,.85,.85]);nput('tee',Cc['tee'],CL);sq=Cc['shorts'];nput('shorts',sq,KH,keep=sq['P'][sq['Q']].mean(1)[:,1]<.343)
lin=lambda c:None if c is None else tuple(np.array(c)**2.2)
nput('shoe',Cc['shoe'],[1,1,1],[lin(c) for c in Cc['shoe']['C']])
def rput(name,P,F,col,Q=None,**k):
    J=np.zeros((len(P),4),int);J[:,0]=4;W=np.zeros((len(P),4));W[:,0]=1;new['m'][name]=mesh(P,np.asarray(F).ravel(),J,W,k.pop('N',None) if 'N' in k else vn(P,F),k.get('C'),k.get('UV'),edges(Q) if Q is not None else None,col,nf=len(F))
hp,hq,hn=hd.head();ep,eq=hd.ear();rput('head',np.concatenate([hp,ep]),np.concatenate([tri(hq),tri(eq)+len(hp)]),SKIN,np.concatenate([hq,eq+len(hp)]))
new['m']['head']['no']=b64(np.round(np.concatenate([hn,vn(ep,tri(eq))])*127).astype('i1'))
# --- 옛 머리 겉면(광선 첫 만남) → 새 머리: 같은 방향의 겉면 비율로 헤어·얼굴을 옮긴다
T=bn['P'][bn['F']];T=T[T[:,:,1].min(1)>.51]
def carry(P):   # 새 두상은 원형을 편 것이라 같은 방향·같은 배율로 옮긴다
    v=P-hd.C0;l=np.linalg.norm(v,axis=1);d=v/l[:,None];return hd.surf(d)+d*((l-hd.r0(d))*hd.S)[:,None],d
P,_=carry(hr['P']);F=hr['F'];rput('hair',P,F,HC_,C=hr['C'],N=vn(P,weld(P,F)) if False else None)
def smoothN(P,F,N0,P0):   # 옛 음영 법선을 옮긴 면 방향 변화만큼 돌린다
    wf=weld(P0,F);n0=vn(P0,wf);n1=vn(P,wf);ix=np.zeros(len(P0),int);ix[F.ravel()]=wf.ravel();n0,n1=n0[ix],n1[ix];v=N0+(n1-n0);return v/(np.linalg.norm(v,axis=1)[:,None]+1e-9)
new['m']['hair']['no']=b64(np.round(smoothN(P,F,hr['N'],hr['P'])*127).astype('i1'))
Pb,_=carry(bald['P']);rput('bald',Pb,bald['F'],oget('nude','head01')['col'],C=bald['C']);new['m']['bald']['no']=b64(np.round(smoothN(Pb,bald['F'],bald['N'],bald['P'])*127).astype('i1'))
a_=fc['P']-hd.C0;az=np.arctan2(a_[:,0],a_[:,2]);el=np.arctan2(a_[:,1],np.hypot(a_[:,0],a_[:,2]));uv=fc['UV']-.5   # 그림 좌표 → 방향(매끈한 식)
bs=np.stack([uv[:,0]**i*uv[:,1]**j for i in range(6) for j in range(6-i)],1);az=bs@np.linalg.lstsq(bs,az,rcond=None)[0];el=bs@np.linalg.lstsq(bs,el,rcond=None)[0]
w=np.stack([np.sin(az)*np.cos(el),np.sin(el),np.cos(az)*np.cos(el)],1);Pf=hd.surf(w,.0016)
if hd.LOW or hd.WD:   # 입은 눌리지 않고 통째로 올라간다: 같은 키 간격이 되도록 방향을 다시 찾는다
    lo,hd.LOW=hd.LOW,0;y0=hd.surf(w,.0016)[:,1];hd.LOW=lo;mo=np.exp(-(uv[:,0]/.24)**6)*ss(-.02,-.10,uv[:,1]);up=(hd.lowf(.165)+.08*hd.LOW)*hd.H;ty=np.where(mo>0,(y0+up)*mo+Pf[:,1]*(1-mo),Pf[:,1]);e2=el.copy()
    for _ in range(14):w2=np.stack([np.sin(az)*np.cos(e2),np.sin(e2),np.cos(az)*np.cos(e2)],1);Pf=hd.surf(w2,.0016);e2+=np.clip((ty-Pf[:,1])/.42,-.05,.05)*.8
rput('face',Pf,fc['F'],[1,1,1],UV=fc['UV'])
tex={k:D['tex'][k]['u'] for k in('M01','F12','F20')}
def H(d,k):
    P=np.frombuffer(base64.b64decode(d['m'][k]['p']),'<i2').reshape(-1,3)/20000;return P
hh=dict(oldTop=float(H(old,'body')[:,1].max()),oldChin=float(T[:,:,1].min()),newTop=float(hp[:,1].max())-THI,newChin=float(hp[:,1].min())-THI)
new['sc']=round(hh['oldTop']/hh['newTop'],4);print(hh,'등신 old',hh['oldTop']/(hh['oldTop']-hh['oldChin']),'new',hh['newTop']/(hh['newTop']-hh['newChin']))
print('faces old nude',old['m']['body']['nf'],'new nude',new['m']['body']['nf']+new['m']['head']['nf'])
json.dump(dict(old=old,new=new,tex=tex,hh=hh,ad=nb.AD.tolist(),rig=dict(cap=nb.prev.CAP,shr=nb.prev.SHR,hr=nb.HR,**{'del':nb.DELA},dy=THI,hb=[(np.asarray(x)-([0,THI,0] if i<4 else 0)).tolist() for i,x in enumerate(nb.prev.HB)])),open('data.json','w'));import os;print(os.path.getsize('data.json'))
