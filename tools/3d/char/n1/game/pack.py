import base64
"""새 몸(N1)을 게임 팩으로: 뼈·몸·머리·얼굴 판 + 옛 옷을 옮기는 마디(node) + 머리 방향표 + 가르마 헤어"""
import json,base64,pickle,sys,numpy as np
sys.path[:0]=['/home/claude/work','/home/claude/new','/home/claude/new/game']
from scipy.spatial import cKDTree
import reg
D=reg.D;PK=reg.PK;N=D['new'];SC=N['sc'];LY=.008;ZC=.094
gs=lambda P:np.asarray(P)*SC+[0,LY,ZC]              # N1 좌표 → 게임 몸 좌표
b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
p16=lambda P:b64(np.round(np.asarray(P)*16384).clip(-32767,32767).astype('<i2'));n8=lambda P:b64(np.round(np.asarray(P)*127).astype('i1'));u16=lambda a:b64(np.asarray(a).astype('<u2'))
def pk4(A):
    J=np.argsort(-A,1)[:,:4];W=np.take_along_axis(A,J,1);W/=W.sum(1)[:,None];w=np.round(W*255).astype(int);w[:,0]+=255-w.sum(1);return b64(J.astype('u1')),b64(w.astype('u1'))
mp=list(range(19))+[23,24,25,26];up=lambda A:(lambda B:(B.__setitem__((slice(None),mp),A),B)[1])(np.zeros((len(A),27)))
out={}
# 목(2026-12-23 사용자: 목이 없어 목선이 안 산다): 머리를 NK만큼 들어 올리고 그 사이 목을 늘린다
import shape;NK=shape.NK;nk=shape.body
# 팔 살짝 얇고 짧게(2026-12-23 사용자): 길이 -10%, 굵기 -11%. 손은 4%만 줄여 통째로 당긴다
import copy
_A0=np.array([.1130,.4870,0.]);_AD=np.array([.625,-.781,0.]);_AD/=np.linalg.norm(_AD);_TW=.234-np.sqrt(.0745**2-.0425**2);_ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));KL,KR,KH=.90,.89,.96
def arm(P,w=None):
    P=np.asarray(P,float).copy();s=np.where(P[:,0]<0,-1.,1.);Q=P*np.stack([s,s*0+1,s*0+1],1);v=Q-_A0;t=v@_AD;r=v-t[:,None]*_AD
    t2=np.where(t<.02,t,.02+(t-.02)*KL);wt=.02+(_TW-.02)*KL;hc=.234;t2=np.where(t>_TW,wt+(t-_TW)*KH,t2);k=1-(1-KR)*_ss(.0,.06,t);k=k+(KH-k)*_ss(_TW-.004,_TW+.012,t)
    R=(_A0+t2[:,None]*_AD+r*k[:,None])*np.stack([s,s*0+1,s*0+1],1);return R if w is None else P+(R-P)*w[:,None]
AC=[6,7,8,10,11,12]
reg.X=arm(reg.X,reg.XA[:,AC].sum(1));N=copy.deepcopy(N)
for _b in N['bones']:
    if any(q in _b['n'] for q in('forearm','hand')):_b['o']=arm(np.array([_b['o']]))[0].tolist()
_h=D['rig']['hb'];_h[1]=arm(np.array([_h[1]]))[0].tolist();_h[2]=arm(np.array([_h[2]]))[0].tolist()
nb={b['n']:b for b in N['bones']};bn=[]
for b in PK['bones']:
    n=b['n'].replace('.','').replace('thighH','thigh');o=gs(nb[n]['o'])+[0,NK if n=='head' else NK*.4 if n=='neck' else 0,0];bn.append(dict(n=b['n'],p=b['p'],o=[round(float(x),5) for x in o]))
_h[3]=[_h[3][0],_h[3][1]+NK/SC,_h[3][2]];out['bones']=bn;out['rig']=D['rig'];out['ad']=D['ad']
# 몸 + 머리
d=reg.d;m=N['m'];X,XF,XA=reg.X,reg.XF,reg.XA;XNn=d(m['body'],'no','i1').reshape(-1,3)/127
h=m['head'];HP=d(h,'p','<i2').reshape(-1,3)/20000;HF=d(h,'i','<u2').reshape(-1,3).astype(int);HN=d(h,'no','i1').reshape(-1,3)/127;HA=np.zeros((len(HP),27));HA[:,4]=1
P=np.concatenate([gs(X),gs(HP)]);F=np.concatenate([XF,HF+len(X)]);A=np.concatenate([up(XA),HA])
R=pickle.load(open(sys.path[2]+'/reg.pkl' if 0 else '/home/claude/new/game/reg.pkl','rb'));R['V']=arm(R['V'],R['A'][:,AC].sum(1))
# 가림: N1 몸 꼭짓점 → 옮긴 옛 몸(보이는 사각 몸 8,853점)의 가까운 셋
q=np.round(reg.O*2e4).astype(int);kd=cKDTree(R['P']);dd,ow=kd.query(reg.O);use=np.where(dd<1e-3)[0]      # 옛 원래 번호 중 등록된 것
VO=R['V'][ow[use]];OGA=reg.OA[use];g5=lambda A:np.stack([A[:,[0,1,2,3,4,5,9]].sum(1),A[:,[6,7,8,23,25]].sum(1),A[:,[10,11,12,24,26]].sum(1),A[:,[13,14,15,19,21]].sum(1),A[:,[16,17,18,20,22]].sum(1)],1)
dd,ii=cKDTree(VO).query(X,k=24);af=np.abs(g5(OGA)[ii]-g5(up(XA))[:,None]).sum(2);c=dd+af*.01;j=np.argsort(c,1)[:,:3];mapv=use[np.take_along_axis(ii,j,1)]
def bnm(P0,P1,F,N):      # 모양을 바꾼 자리만 면 방향을 다시 구한다
    k=np.round(P0*1e5).astype(int);_,iv=np.unique(k,axis=0,return_inverse=True);iv=iv.ravel();fn=np.cross(P1[F[:,1]]-P1[F[:,0]],P1[F[:,2]]-P1[F[:,0]]);S=np.zeros((iv.max()+1,3))
    for j in range(3):np.add.at(S,iv[F[:,j]],fn)
    M=S[iv];M/=np.linalg.norm(M,axis=1)[:,None]+1e-12;M*=np.sign((M*N).sum())
    w=np.clip(np.linalg.norm(P1-P0,axis=1)/.002,0,1)[:,None];o=N*(1-w)+M*w;return o/(np.linalg.norm(o,axis=1)[:,None]+1e-12)
Xg,_xa=shape.pit(nk(gs(X)),XF,A[:len(X)]);A[:len(X)]=_xa
Hg0=gs(HP);Hg=Hg0;HNg=HN
if shape.FA or shape.FB:Hg=shape.face(Hg0);Hg[4058:]=Hg0[4058:];HNg=shape.facenrm(Hg0,Hg,HF,HN);HNg[4058:]=HN[4058:]
if shape.LW is not None:
    LOW=shape.Low(Hg0[:4058],{int(k):v for k,v in shape.LW['T'].items()} if 'T' in shape.LW else None);LOFF=NK-.012;h1=LOW(Hg0[:4058]);HNg=shape.facenrm(Hg0,np.concatenate([h1,Hg0[4058:]]),HF,HN);HNg[4058:]=HN[4058:]
    HS=h1.copy();_r=np.hypot(h1[:,0],h1[:,2]-.098);h1=h1-HNg[:4058]*(.006*shape.ss(.215,.175,_r)*(h1[:,1]<.70))[:,None];Hg=np.concatenate([h1,Hg0[4058:]])-[0,.012,0]
    shape.low=lambda P,ear=False:LOW(P,ear)-[0,.012,0]
if shape.JV:Hg=np.concatenate([(shape.under_smooth(shape.low(Hg0[:4058]),HF[(HF<4058).all(1)]) if shape.JV.get('U') else shape.low(Hg0[:4058])),shape.low(Hg0[4058:],True)]);HNg=shape.facenrm(Hg0,Hg,HF,HN);HNg[4058:]=HN[4058:]
     # 얼굴·머리는 모양도 면 방향도 원래 설계 그대로(음영을 속이지 않는다)
BP=np.concatenate([Xg,Hg+[0,NK,0]]);BN=np.concatenate([bnm(gs(X),Xg,XF,XNn),HNg])
if shape.JV or shape.LW is not None:      # 목과 머리 밑면을 잇는 살
    _p,_f,_n,_w=shape.skirt(LOW,HS,HNg[:4058],NK-.012) if shape.LW is not None else shape.flare(Hg[:4058]+[0,NK,0],None,HNg[:4058]);_i=len(BN)-len(HNg);BN[_i:_i+4058]=shape.nsoft(BN[_i:_i+4058],BP[_i:_i+4058]);_n=shape.nsoft(_n,_p);F=np.concatenate([F,_f+len(BP)]);BP=np.concatenate([BP,_p]);BN=np.concatenate([BN,_n]);_a=np.zeros((len(_p),A.shape[1]));_a[:,4]=_w;_a[:,3]=1-_w;A=np.concatenate([A,_a]);print('목 살',len(_p),_p.min(0).round(3),_p.max(0).round(3),np.isnan(_p).sum())
JJ,WW=pk4(A);out['body']=dict(p=p16(BP),n=n8(BN),i=u16(F.ravel()),j=JJ,w=WW,nb=len(X),mv=u16(mapv.ravel()),ft=b64(((X[:,1]<.13)&(XA[:,13:19].sum(1)>.5)).astype('u1')))
# 얼굴 판
f=m['face'];out['face']=dict(p=p16((shape.low if shape.JV or shape.LW is not None else shape.face if shape.FA or shape.FB else np.asarray)(gs(d(f,'p','<i2').reshape(-1,3)/20000))+[0,NK,0]),n=None)
fp=gs(d(f,'p','<i2').reshape(-1,3)/20000);import hd
v=(fp-[0,LY,ZC])/SC;v=v+[0,.015,0];dr=v-hd.C0
FF=np.frombuffer(base64.b64decode(PK['face']['f']),'<u2').reshape(-1,3).astype(int);assert FF.max()<len(fp)
w=np.round(fp*1e5).astype(int);_,a,bb=np.unique(w,axis=0,return_index=True,return_inverse=True);bb=bb.ravel();n0=reg.nrm(fp[a],bb[FF])[bb];s=np.sign((n0*[0,0,1]).sum(1).mean());n1=n0*s
if shape.JV or shape.LW is not None or shape.FA or shape.FB:n1=reg.nrm((shape.low if shape.JV or shape.LW is not None else shape.face)(fp)[a],bb[FF])[bb];n1=n1*np.sign((n1*n0*s).sum())
out['face']['n']=n8(n1)
# 옷 마디: 옛 보이는 몸(마지막 모습) → N1. 마디마다 국소 변형(3×3)
P0,V0,A0,F0,NA=R['P'],R['V'],R['A'],R['F'],R['NA'];N0=reg.nrm(P0,F0);N1=reg.nrm(V0,F0)
def nodes(P,sp):
    o=[];t=cKDTree(P);live=np.ones(len(P),bool)
    for i in range(len(P)):
        if live[i]:o.append(i);live[t.query_ball_point(P[i],sp)]=False
    return np.array(o)
nd=nodes(P0,.0125);t=cKDTree(P0);G5=g5(A0);T=np.zeros((len(nd),3,3));Q=np.zeros((len(nd),3));NW=np.zeros((len(nd),23))
for a,i in enumerate(nd):
    I=np.array(t.query_ball_point(P0[i],.032));w=np.exp(-((P0[I]-P0[i])**2).sum(1)/(2*.014**2))*np.maximum(1-.5*np.abs(G5[I]-G5[i]).sum(1),.02)*np.maximum((N0[I]@N0[i]),.0)+1e-9
    pc=(w[:,None]*P0[I]).sum(0)/w.sum();qc=(w[:,None]*V0[I]).sum(0)/w.sum();x=P0[I]-pc;y=V0[I]-qc
    L=.02;xx=np.concatenate([x*w[:,None]**.5,(N0[I]*L)*w[:,None]**.5]);yy=np.concatenate([y*w[:,None]**.5,(N1[I]*L)*w[:,None]**.5])
    M=np.linalg.solve(xx.T@xx+np.eye(3)*1e-7*w.sum(),xx.T@yy+np.eye(3)*1e-7*w.sum()).T;T[a]=M;Q[a]=qc+M@(P0[i]-pc);NW[a]=(w[:,None]*NA[I]).sum(0)/w.sum()
print('마디',len(nd),'변형 특이값',np.quantile(np.linalg.svd(T,compute_uv=False),[0,.02,.5,.98,1]).round(2))
# 신발 배율: 옛 스니커즈 겉 상자 → N1 캔버스 겉 상자
so,_,_=reg.old(reg.G['S:sn']);sn=d(m['shoe'],'p','<i2').reshape(-1,3)/20000;so=so[so[:,0]>0];sn=sn[sn[:,0]>0]
kx=(sn[:,0].max()-sn[:,0].min())/(so[:,0].max()-so[:,0].min());kz=np.ptp(sn[:,2])/np.ptp(so[:,2]);ky=1.08
SH=[kx,sn[:,0].min()-so[:,0].min()*kx-.004,ky,-.010-so[:,1].min()*ky,kz,sn[:,2].min()-so[:,2].min()*kz-.004];print('신발',np.round(SH,4))
out['node']=dict(m=n8(N0[nd]),p=p16(P0[nd]+[0,0,ZC]),q=p16(nk(gs(Q))),t=b64((T*SC*8192).round().clip(-32767,32767).astype('<i2')),g=b64((g5(A0[nd])*255).round().astype('u1')));out['node']['j'],out['node']['w']=pk4(up(NW));out['shoe']=[round(float(x),5) for x in(SH[0]*SC,SH[1]*SC,SH[2]*SC,SH[3]*SC+LY,SH[4]*SC,SH[5]*SC+ZC-SH[4]*SC*ZC)]
# 머리 방향표: 옛 머리(가운데 C0) 방향 → 옛 반지름, 새 겉면 자리
NU,NV=96,49;u=np.arange(NU)/NU*2*np.pi;vv=np.arange(NV)/(NV-1)*np.pi;U,Vv=np.meshgrid(u,vv);dr=np.stack([np.sin(U)*np.sin(Vv),np.cos(Vv),np.cos(U)*np.sin(Vv)],-1).reshape(-1,3)
r0=hd.r0(dr);S1=hd.surf(dr)-[0,.015,0];out['head']=dict(nu=NU,nv=NV,c=[0,float(hd.C0[1]),float(hd.C0[2]+ZC)],s=float(hd.S*SC),r=b64(np.round(r0*32768).astype('<i2')),q=p16(shape.low(gs(S1))+[0,NK,0]),dy=NK)
# 가르마: 옛 머리 자리로 되돌려 담는다(모자·저폴리·축소 과정을 그대로 타게)
# 새 몸에 맞춰 새로 짠 윗옷(new/tee/tee.py): 옮기지 않고 그대로 쓴다
TE=np.load('/tmp/tee.npy',allow_pickle=True).item() if __import__('os').path.exists('/tmp/tee.npy') else json.load(open('/home/claude/new/tee/tee.json'))
out['tee']={k:dict(p=p16(t['X']),n=n8(t['N']),j=b64(t['J'].astype('u1')),w=b64(np.round(t['W']*255).astype('u1')),top=t['top'],h=b64(np.packbits(t['hide'][:len(X)],bitorder='little'))) for k,t in TE.items()}
out['hairs']=[]
for hid in('garma','dandy','bob','long'):
    g=json.load(open('/home/claude/float/tools/3d/char/n1/hairs/%s.json'%hid));gm=g['mesh'];GP=reg.d(gm,'p','<i2').reshape(-1,3)/20000+[0,.015,0]
    # 풀기: surf(d)+d*(l-r0)*S = GP
    dn=GP-hd.C0;dn/=np.linalg.norm(dn,axis=1)[:,None]
    for _ in range(30):
        s_=hd.surf(dn);l=((GP-s_)*dn).sum(1);e=GP-(s_+dn*l[:,None]);dn=dn+e/.45;dn/=np.linalg.norm(dn,axis=1)[:,None]
    print('되돌림 오차',np.abs(e).max());po=hd.C0+dn*(hd.r0(dn)+l/hd.S)[:,None]+[0,0,ZC]
    c=np.array([0,.80,.10]);
    def hw(P):v=P-c;L=np.linalg.norm(v,axis=1)+1e-9;w=(1-(v[:,2]*.893-v[:,1]*.45)/L)/2;k=1-.065*w*np.minimum(1,L/.25);return c+v*k[:,None]
    z=po.copy()
    for _ in range(20):z+=po-hw(z)
    print('축소 되돌림',np.abs(hw(z)-po).max())
    no_=gm['no']
    if hid=='dandy' and __import__('os').environ.get('COMB','1')!='0':
        import comb;_e=json.loads(__import__('os').environ.get('CB','{}'));_u=reg.d(gm,'uv','<u2').reshape(-1,2)/65535;_q=reg.d(gm,'k','u1');z,_n=comb.short(z,reg.d(gm,'no','i1').reshape(-1,3)/127,_u,_q,(32,42),float(__import__('os').environ.get('SH','.74')));z,_n=comb.comb(z,_n,_u,_q,**_e);z=comb.crown(z,_u,_q);_k=reg.d(gm,'k','u1');_m=_k<2;_n[_m]=comb.low(z[_m],_n[_m],reg.d(gm,'uv','<u2').reshape(-1,2)[_m]/65535,vmax=.972)
        _fe=json.loads(__import__('os').environ.get('FU','{}'))
        if _fe is not None:_n,_u2,_a2=comb.fuse2(z,_n,_u,_q,np.frombuffer(base64.b64decode(gm['ao']),'u1'),**_fe);gm['uv']=b64(np.round(_u2*65535).clip(0,65535).astype('<u2'));gm['ao']=b64(_a2)
        no_=n8(_n)
    if hid=='garma' and __import__('os').environ.get('COMB','1')!='0':
        import comb;no_=n8(comb.low(z,reg.d(gm,'no','i1').reshape(-1,3)/127,None,y0=.86,y1=.76))
    out['hairs'].append(dict(p=p16(z),n=no_,i=gm['i'],uv=gm['uv'],sw=gm['sw'],k=gm['k'],lk=gm['lk'],col=gm['col'],tex=g['texture'],id=g['id'],name={'garma':'가르마펌','dandy':'댄디컷','bob':'단발머리','long':'긴생머리'}[hid],fy=1 if hid=='garma' else 0,f=int(hid in('bob','long')),inn=gm.get('inn',''),lg=int(hid=='long'),ro=g.get('ro',.82),kc=g.get('kc',.80),ts=g.get('ts',1.7),ao=gm['ao'] if 'ao' in gm else b64((np.clip(reg.d(gm,'c','<u2').reshape(-1,3)[:,0]/65535,0,1)**.6*255).astype('u1'))))
s=json.dumps(out,separators=(',',':'));open(__import__('os').environ.get('OUT','/home/claude/float/tools/3d/char/n1game.json'),'w').write(s);print({k:len(json.dumps(v)) for k,v in out.items()},len(s))
