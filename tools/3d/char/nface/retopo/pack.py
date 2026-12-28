"""시안(몸·머리·보정) → 본편 자료. 게임이 실행 중에 얹는 변형(목 좁히기 nkG → 다리 lgG → 체형 btG)을 거꾸로 풀어 담는다."""
import sys;src=open('page4.py').read();exec(src[:src.index("F1=load.q['face']")])
R='/home/claude/float/tools/3d/char/';sm_=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
W_=[[.215,0],[.26,.0032],[.30,.0080],[.34,.0136],[.36,.0161],[.38,.0183],[.44,.0232],[.50,.0262],[.57,.0266],[.61,.0195],[.645,.004]];D_=[[.29,0],[.35,.0028],[.42,.0082],[.48,.0116],[.53,.0122],[.58,.0095],[.63,.0040],[.67,0]]
def btV(T,y):
    T=np.array(T);X,Y_=T.T;s=np.diff(Y_)/np.diff(X);m=np.zeros(len(T))
    for i in range(1,len(T)-1):m[i]=0 if s[i-1]*s[i]<=0 else 2*s[i-1]*s[i]/(s[i-1]+s[i])
    yc=np.clip(y,X[0],X[-1]);i=np.clip(np.searchsorted(X,yc,side='right'),1,len(X)-1);h=X[i]-X[i-1];t=(yc-X[i-1])/h
    return (2*t**3-3*t**2+1)*Y_[i-1]+(t**3-2*t**2+t)*m[i-1]*h+(3*t**2-2*t**3)*Y_[i]+(t**3-t**2)*m[i]*h
def btK(e,x):t=np.minimum(1,x/e);return t*(1.5-.5*t*t)
def chain(p,aw,hd):
    x,y,z=p.T.copy()
    z0=z-.096;l=np.hypot(x,z0);m=(y>=.58)&(y<=.70)&(l<=.15)&(l>=1e-6);k=np.where(m,1-.17*sm_(.580,.622,y)*sm_(.700,.655,y)*sm_(.150,.068,l),1);x=x*k;z=.096+z0*k
    s=np.where(x<0,-1,1);a=abs(x);x=s*np.where(y>.292,a,a+.0075*sm_(.292,.235,y)*(lambda b:(lambda t:t*t*(3-2*t))(np.clip(a/b,0,1)))(.0012+.0150*sm_(.200,.255,y))*np.maximum(0,1-a/.128))
    z0=z-.097;a=abs(x);bx=btV(W_,y)*btK(.125,a);dz=btV(D_,y)*btK(.105,abs(z0));q=1-hd;return np.stack([s*(a-(bx+(.0240-bx)*aw)*q),y,.097+z0-np.where(z0<0,-1,1)*dz*q*(1-aw)],1)
def jac(p,*a,e=2e-5):return np.stack([(chain(p+np.eye(3)[c]*e,*a)-chain(p-np.eye(3)[c]*e,*a))/(2*e) for c in range(3)],2)  # d out / d in
def inv(t,g,*a):
    p=g.copy()
    for _ in range(12):
        r=t-chain(p,*a);p=p+np.clip(np.linalg.solve(jac(p,*a)+np.eye(3)*1e-9,r[...,None])[...,0],-.01,.01)
    return p,np.linalg.norm(t-chain(p,*a),axis=1)
nin=lambda n,p,*a:(lambda v:v/np.linalg.norm(v,axis=1)[:,None])(np.einsum('nji,nj->ni',jac(p,*a),n))
G_=json.load(open('/tmp/w/n1game_v610.json'));qb=G_['n2']['body'];p0=load.f(qb['p'],'<i2').reshape(-1,3)/16384;n0=load.f(qb['n'],'i1').reshape(-1,3)/127;ga=load.f(qb['g'],'u1')/255;i0=load.f(qb['i'],'<u2').reshape(-1,3).astype(int);zb=np.zeros(len(p0))
old=b0['p'];c0=chain(p0,ga,zb);m=p0[:,1]>.125;e=np.linalg.norm(c0-bare['P'][:nb],axis=1);print('변형 대조(발 위) 최대 %.6f'%e[m].max(),'발',e[~m].max())
pm_d,pm=cKDTree(old).query(bare['P'][:nb]);print('번호 짝',pm_d.max(),len(set(pm.tolist())));ip=np.argsort(pm);BX=BX[pm];_bx=_bx[pm];old=old[pm];BT=ip[BT]
# 몸: 발은 그대로
k=sm_(.125,.175,old[:,1]);sm3=c0+(BX-c0)*k[:,None];pb,er=inv(sm3,p0,ga,zb);pb=p0+(pb-p0)*(k>0)[:,None];print('몸 역산 오차',er[k>0].max(),'움직임 최대',np.linalg.norm(pb-p0,axis=1).max())
nt=nin(_bx,pb,ga,zb);nb_n=n0*(1-k[:,None])+nt*k[:,None];nb_n/=np.linalg.norm(nb_n,axis=1)[:,None]
assert sorted(map(tuple,np.sort(i0,1)))!=0 and len(BT)==len(i0)
b16=lambda a:b64(np.round(a*16384).clip(-32767,32767).astype('<i2'));b8=lambda a:b64(np.round(a*127).clip(-127,127).astype('i1'))
qb['p']=b16(pb);qb['n']=b8(nb_n);qb['i']=b64(BT.astype('<u2'))
# 머리+목+귀: 배율 뒤 자리(rz)
kk=cKDTree(HB[u]).query(nkp)[1];nj,nw=load.J[:NBH][u][kk],load.W[:NBH][u][kk]
o1=0;HP=np.concatenate([Yg,NP,ep]);HNn=np.concatenate([Yx,blx(_n0),_ex]);H4=np.tile([4,0,2,1],(1,1)).astype('u1');Hw=np.array([[255,0,0,0]],'u1')
hj=np.concatenate([np.repeat(H4,len(Yg),0),nj,np.repeat(H4,len(ep),0)]).astype('u1');hw=np.concatenate([np.repeat(Hw,len(Yg),0),nw,np.repeat(Hw,len(ep),0)]).astype('u1');hi=np.concatenate([hd['T'],nkf+len(Yg),ef+len(Yg)+len(NP)])
hh=((hj==4)*hw).sum(1)/hw.sum(1);zz=np.zeros(len(HP));ph,er=inv(HP,HP,zz,hh);print('머리 역산 오차',er.max(),len(HP),len(hi));nh=nin(HNn,ph,zz,hh)
NF=json.load(open('/tmp/w/n1.json'));NF['head']=dict(rz=1,p=b16(ph),n=b16(nh),j=b64(hj),w=b64(hw),i=b64(hi.astype('<u2')))
# 얼굴 판
F1=NF['face'];fp=load.f(F1['p'],'<i2').reshape(-1,3)/16384;S2=C.Surf(Y,hd['T']);fa=fp+S2.proj(fp)-S.proj(fp);print('얼굴 판',len(fp),'움직임 최대',np.linalg.norm(fa-fp,axis=1).max(),'좌우',cKDTree(fa).query(fa*MR)[0].max())
d0=cKDTree(fp).query(fp*MR)[0].max();mv=np.linalg.norm(fa-fp,axis=1);i=mv.argsort()[::-1][:6];print('원래 좌우',d0,'많이 움직인 곳',fp[i].round(3).tolist(),mv[i].round(4),np.percentile(mv,[50,90,99]).round(4));print('쓰는 칸',np.unique(load.f(F1['i'],'<u2')).size)
F1['p']=b16(fa)   # 그림 판의 면 방향은 그대로 둔다: 눈·볼터치가 어두워지지 않게 앞을 보도록 맞춘 값이다
json.dump(NF,open(R+'nface/nface.json','w'),separators=(',',':'))
json.dump(G_,open('/tmp/w/n1game_new.json','w'),separators=(',',':'),ensure_ascii=False)
