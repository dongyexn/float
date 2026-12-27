"""가르마·긴생머리 볼륨 + 가르마 뒷머리(2026-12-27). pack.py 다음에 한 번 돌린다: python3 vol.py [n1game.json] [out]
 · 볼륨: 머리 전체를 방향마다 부드러운 배율로 키운다(가닥·결은 그대로). 잣대는 가르마=댄디컷, 긴생머리=보브컷의 겉선.
 · 가르마 뒷머리: 댄디컷 뒷가닥(26~33·36~45)을 형태 그대로 심고 원래 겉면은 그 밑으로 내린다. 무늬는 가르마 그림의 빈 띠에 넣어 재질 하나로 그린다."""
import json,base64,io,sys,os,numpy as np
from scipy.ndimage import gaussian_filter,distance_transform_edt
from PIL import Image
D0=os.path.dirname(os.path.abspath(__file__));SRC=sys.argv[1] if len(sys.argv)>1 else D0+'/../../n1game.json';OUT=sys.argv[2] if len(sys.argv)>2 else SRC
D=json.load(open(SRC));u=lambda s,t:np.frombuffer(base64.b64decode(s),t).copy();b=lambda a:base64.b64encode(a.tobytes()).decode()
H={h['id'].split('_')[0]:h for h in D['hairs']}
if H['garma'].get('vol'):sys.exit('이미 돌린 파일 — pack.py부터 다시')
C=np.array([0,1.10,.05]);NA,NE=240,121    # 1.5도 칸
ss=lambda a,b_,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b_-a),0,1))
def ld(h):return dict(P=u(h['p'],'<i2').reshape(-1,3)/16384,N=u(h['n'],'i1').reshape(-1,3)/127.,I=u(h['i'],'<u2').reshape(-1,3).astype(int),U=u(h['uv'],'<u2').reshape(-1,2)/65535,S=u(h['sw'],'u1'),K=u(h['k'],'u1'),A=u(h['ao'],'u1'))
def sph(P):
    q=P-C;r=np.linalg.norm(q,axis=1);return np.degrees(np.arctan2(q[:,0],q[:,2])),np.degrees(np.arcsin(np.clip(q[:,1]/r,-1,1))),r
def rmap(m,F=None):     # 방향마다 가장 바깥 반지름(없으면 nan)
    T=m['P'][m['I'] if F is None else m['I'][F]];w=[(i,j,12-i-j) for i in range(13) for j in range(13-i)];w=np.array(w)/12.;Q=np.einsum('sk,tkc->tsc',w,T).reshape(-1,3);a,e,r=sph(Q)
    g=np.full((NE,NA),-1.);np.maximum.at(g,(np.round((e+90)/1.5).astype(int),np.round(a/1.5).astype(int)%NA),r);return np.where(g<0,np.nan,g)
def fill(g):
    m=np.isnan(g);G=np.concatenate([g]*3,1);M=np.isnan(G);ix=distance_transform_edt(M,return_distances=False,return_indices=True);return G[tuple(ix)][:,NA:2*NA]
def blur(g,s):
    # 위로 갈수록 가로 칸이 좁아지므로 가로를 더 넓게
    o=np.empty_like(g);E=np.radians(np.arange(NE)*1.5-90)
    G=gaussian_filter(g,(s,0),mode='nearest')
    for i in range(NE):o[i]=gaussian_filter(G[i],min(NA/3,s/max(.03,np.cos(E[i]))),mode='wrap')
    return gaussian_filter(o,(s*.5,0),mode='nearest')
def smp(g,a,e):
    x=(a/1.5)%NA;y=np.clip((e+90)/1.5,0,NE-1.001);i=np.floor(x).astype(int);j=np.floor(y).astype(int);f=x-i;h=y-j;i1=(i+1)%NA;i=i%NA
    return (g[j,i]*(1-f)+g[j,i1]*f)*(1-h)+(g[j+1,i]*(1-f)+g[j+1,i1]*f)*h
def nrm(v):return v/(np.linalg.norm(v,axis=1)[:,None]+1e-9)
def fixN(P0,P1,N,I):        # 움직인 만큼만 면 방향을 돌린다(원래의 다듬은 면 방향은 지킨다)
    def vn(P):
        n=np.zeros_like(P);f=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]])
        for k in range(3):np.add.at(n,I[:,k],f)
        return nrm(n)
    return nrm(N+(vn(P1)-vn(P0)))
def grow(m,ref,wf,cap,s=5):
    a,e,r=sph(m['P']);g=np.clip(blur(fill(rmap(ref)),s)/blur(fill(rmap(m)),s),1,cap);f=1+(smp(g,a,e)-1)*wf(m['P'],a,e);P=C+(m['P']-C)*f[:,None];m['N']=fixN(m['P'],P,m['N'],m['I']);print('배율',f.min().round(3),f.max().round(3));m['P']=P
    return m
E_=json.loads(os.environ.get('VL','{}'));DD=ld(H['dandy']);BB=ld(H['bob']);GG=ld(H['garma']);LL=ld(H['long'])
for n,m in(('garma',GG),('dandy',DD),('bob',BB),('long',LL)):
    g=fill(rmap(m));print(n,'정수리·앞위·옆위·뒤위·뒤',[round(float(blur(g,3)[int((e+90)/1.5),int(a/1.5)%NA]),3) for a,e in((0,88),(20,60),(90,45),(180,45),(180,10))])

K1=E_.get('g',.88);K2=E_.get('l',.92)
# 긴생머리: 정수리·뒤통수·옆 위쪽만. 귀 아래로는 0 — 옆머리·등 쪽 선은 승인한 모양 그대로
grow(LL,BB,lambda P,a,e:K2*ss(.66,1.20,P[:,1]),1.12)
# 가르마: 이마에 붙은 뿌리(가르마 앞)와 앞머리 끝은 덜, 위·옆·뒤는 고르게
def wg(P,a,e):
    fr=ss(75,25,np.abs(a));return K1*(1-fr*(1-ss(1.14,1.34,P[:,1])))*ss(.70,.92,P[:,1])*(1-.55*ss(.30,.42,P[:,2])*ss(24,8,np.abs(a)))
grow(GG,DD,wg,1.17)
# 뒷가닥
BK=[k for k in range(26,46) if k not in(34,35)]
Fk=np.isin(DD['K'][DD['I'][:,0]],BK);cov=rmap(DD,Fk);cm=~np.isnan(cov)
rs=fill(cov);dist=distance_transform_edt(np.concatenate([~cm]*3,1))[:,NA:2*NA]*1.5
base=fill(rmap(DD,np.isin(DD['K'][DD['I'][:,0]],[0,1])))
a,e,r=sph(GG['P']);dd=smp(dist,a,e);din=distance_transform_edt(np.concatenate([cm]*3,1))[:,NA:2*NA]*1.5;dn=smp(din,a,e);top=GG['K']<2
# 가닥 밑: 가장자리에선 거의 같은 높이로 만나고(검은 틈이 안 생긴다) 안으로 갈수록 내려간다. 밖에서는 가닥 높이에 맞춰 부드럽게 오르내린다. 밑머리보다 깊이 들어가지 않는다(살이 비친다)
R_=smp(blur(rs,1.5),a,e);up=ss(40,58,e);g_=.004+(E_.get('gap',.016)-.004)*ss(1.5,8,dn);ins=dn>0;tg=np.maximum(R_-g_,smp(blur(base,1.2),a,e)-.002)
fo=E_.get('fo',14)+36*up;k=ss(fo,0,dd);tr=np.where(ins,np.where(up>0,np.minimum(r,tg)*(1-up)+tg*up,np.minimum(r,tg)),np.where(r>tg,r+(tg-r)*k,r+(tg-r)*k*up));tr=np.where(top,tr,r)
# 가마 둘레(극점이라 칸이 일그러진다)는 이웃 높이로 고른다 — 옆에서 뾰족 솟던 것
from scipy.spatial import cKDTree
CR=DD['P'][np.isin(DD['K'],BK)&(DD['U'][:,1]<.02)].mean(0);P=C+(GG['P']-C)*(tr/r)[:,None];it=np.nonzero(top)[0];wc=ss(.20,.05,np.linalg.norm((P[it]-CR)[:,[0,2]],axis=1))
nb=cKDTree(P[it][:,[0,2]]+0).query(P[it][:,[0,2]],k=28)[1];ok=np.abs(P[it][nb][:,:,1]-P[it][:,None,1])<.08
for _ in range(8):
    y=P[it,1];ya=(y[nb]*ok).sum(1)/ok.sum(1);P[it,1]=y+(ya-y)*wc
GG['N']=fixN(GG['P'],P,GG['N'],GG['I']);GG['P']=P
# 정수리 이음: 앞쪽 가장자리 가닥과 원래 겉면의 면 방향을 서로 섞는다
from scipy.spatial import cKDTree
def fade(m,sel,o,osel,w):
    d,q=cKDTree(o['P'][osel]).query(m['P'][sel],k=6);wt=1/(d+.004);n=(o['N'][osel][q]*wt[:,:,None]).sum(1);m['N'][sel]=nrm(m['N'][sel]*(1-w[:,None])+nrm(n)*w[:,None])
# 맨 앞 두 가닥(26·36)의 앞 가장자리는 겉면 속으로 묻어 머리띠 같은 턱을 없앤다. 끝(v .8~)은 갈라진 채 둔다
sv=np.unique(DD['I'][Fk]);a2,e2,r2=sph(DD['P'][sv]);us,vs_,ks=DD['U'][sv,0],DD['U'][sv,1],DD['K'][sv];ed=np.isin(ks,[26,27,36,37]);eu=.42+.55*ss(.50,.14,vs_);ww=ed*ss(0,1,(eu-us)/(eu-.04))*ss(.84,.58,vs_)
Rs=smp(blur(fill(rmap(GG,np.isin(GG['K'][GG['I'][:,0]],[0,1]))),1),a2,e2);t2=np.minimum(r2,Rs-.012);r3=r2*(1-ww)+t2*ww;DD['P'][sv]=C+(DD['P'][sv]-C)*(r3/r2)[:,None]
DD['U'][sv,0]=np.where(ed,us*(1-ww)+np.maximum(us,.22)*ww,us);DD['A'][sv]=np.round(DD['A'][sv]*(1-ww)+255*.93*ww*1.0).clip(0,255).astype('u1')
# 가마 둘레 앞쪽은 가닥 무늬 윗부분이 어두워 겉면과 색 띠가 졌다 — 무늬를 밝은 쪽으로 늦추고 그늘을 푼다. 뾰족 솟은 뿌리도 겉면 높이로 누른다
cw=ss(.55,.05,vs_)*ss(165,85,np.abs(a2));DD['U'][sv,1]=vs_*(1-cw)+np.maximum(vs_,.42)*cw;DD['U'][sv,0]=DD['U'][sv,0]*(1-cw*.8)+.45*cw*.8;DD['A'][sv]=np.round(DD['A'][sv]*(1-cw)+248*cw).clip(0,255).astype('u1')
rt=np.linalg.norm(DD['P'][sv]-C,axis=1);wr=ss(.14,.02,vs_);DD['P'][sv]=C+(DD['P'][sv]-C)*((rt*(1-wr)+np.minimum(rt,Rs+.001)*wr)/rt)[:,None]
N0=GG['N'].copy();fade(DD,sv,dict(P=GG['P'],N=N0),np.nonzero(top)[0],np.maximum(ww,ss(112,84,np.abs(a2))*ss(38,60,e2)*.8))

use=np.unique(DD['I'][Fk]);mp=np.full(len(DD['P']),-1);mp[use]=np.arange(len(use));I2=mp[DD['I'][Fk]]
# 원래 겉면에서 심은 가닥에 깊이 덮인 면은 뺀다
hid=(dn>E_.get('hid',11))&(e<54)&top&(tr<smp(rs,a,e)-.008)
F0=~hid[GG['I']].all(1);I1=GG['I'][F0]
# 무늬: 가르마 그림 위쪽 빈 띠(가로 512·세로 236)에 댄디 가닥 무늬를 넣는다. 밝기는 두 재질의 배율 차만큼
hg,hd_=H['garma'],H['dandy'];im=Image.open(io.BytesIO(base64.b64decode(hg['tex'].split(',')[-1]))).convert('RGB');dt=Image.open(io.BytesIO(base64.b64decode(hd_['tex'].split(',')[-1]))).convert('RGB')
W=im.size[0];lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4);inv=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-9)**(1/2.4)-.055)
q=hd_['ts']*hd_['kc']/(hg['ts']*hg['kc'])*E_.get('br',1.0);TW,TH,X0,Y0,PD=560,212,488,10,10
t=np.asarray(dt.resize((TW,TH),Image.LANCZOS)).astype(float)/255;t=inv(np.clip(lin(t)*q,0,1));t=np.pad(t,((PD,PD),(PD,PD),(0,0)),mode='edge');arr=np.asarray(im).copy();vmax=u(hg['uv'],'<u2').reshape(-1,2)[:,1].max()/65535
print('빈 띠 아래 끝',round((1-vmax)*W),'쓴 줄',Y0+TH+2*PD);arr[Y0:Y0+TH+2*PD,X0:X0+TW+2*PD]=np.round(t*255).astype('u1');bf=io.BytesIO();Image.fromarray(arr).save(bf,'WEBP',quality=88) if 'webp' in hg['tex'][:30] else Image.fromarray(arr).save(bf,'JPEG',quality=90) if 'jpeg' in hg['tex'][:30] else Image.fromarray(arr).save(bf,'PNG',optimize=True)
hg['tex']=hg['tex'].split(',')[0]+','+base64.b64encode(bf.getvalue()).decode()
ud=DD['U'][use];U2=np.stack([(X0+PD+.5+ud[:,0]*(TW-1))/W,1-(Y0+PD+.5+ud[:,1]*(TH-1))/W],1)
n0=len(GG['P']);# 겹치는 순서(모자에 눌릴 때 n1Fix가 쓴다): 밑머리 5 · 가닥 밑에 깔린 겉면 30 · 앞쪽 겉면 150 · 삐친 끝 235 · 뒷가닥은 평균 높이 순, 옆면 20
gi=np.where(GG['K']==0,5,np.where(GG['K']==1,np.where(ins&(dn>3)&(e<60),30,150),235));Kd=DD['K'][use];rd=np.linalg.norm(DD['P'][use]-C,axis=1)-smp(blur(base,2),*sph(DD['P'][use])[:2]);ev=[k for k in BK if k%2==0]
hh=sorted(ev,key=lambda k:rd[(Kd==k)&(DD['U'][use][:,1]>.4)&(DD['U'][use][:,1]<.8)].mean());di=np.full(len(Kd),20)
for n_,k in enumerate(hh):di[Kd==k]=110+n_*12
J=dict(Q=np.concatenate([gi,di]).astype('u1'),P=np.concatenate([GG['P'],DD['P'][use]]),N=np.concatenate([GG['N'],DD['N'][use]]),U=np.concatenate([GG['U'],U2]),S=np.concatenate([GG['S'],DD['S'][use]]),K=np.concatenate([GG['K'],DD['K'][use]+10]),A=np.concatenate([GG['A'],DD['A'][use]]),I=np.concatenate([I1,I2+n0]))
v=np.unique(J['I']);mp=np.full(len(J['P']),-1);mp[v]=np.arange(len(v));J={k_:(mp[J[k_]] if k_=='I' else J[k_][v]) for k_ in J};print('가르마 점',len(v),'삼각형',len(J['I']),'(전 9820)')
def put(h,m):
    h['p']=b(np.round(m['P']*16384).astype('<i2'));h['n']=b(np.round(nrm(m['N'])*127).astype('i1'));h['i']=b(m['I'].astype('<u2'));h['uv']=b(np.round(m['U'].clip(0,1)*65535).astype('<u2'));h['sw']=b(m['S']);h['k']=b(m['K']);h['ao']=b(m['A']);h['vol']=1
    if 'Q' in m:h['inn']=b(m['Q'])
put(hg,J);put(H['long'],LL)
s=json.dumps(D,separators=(',',':'),ensure_ascii=False);open(OUT,'w').write(s);print(OUT,len(s))
