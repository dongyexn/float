# 포마드(pomade) 부피 — 사용자 4면 시안(ref.png 첫 장, 2027-01-01). HK=pomade python3 ../shadow/shadow.py 로 짓는다
# 아래 점은 모두 시안 칸(240×221)을 900칸으로 키운 화소. fx·sx가 쉐도우펌 때 맞춘 좌표로 옮긴다(몸 그림이 같아 그대로 맞는다)
META=dict(id='pomade',name='포마드',f=0,ro=.85);INB=(-46,-22);SOFT=.30
def fx(P,mir=0):P=np.asarray(P,float).reshape(-1,2);return np.stack([491+((880-P[:,0] if mir else P[:,0])-440)*1.078,18+1.078*P[:,1]],1)
def sx(P):P=np.asarray(P,float).reshape(-1,2);return np.stack([np.interp(P[:,0],[0,88,320,415,808,900],[-10,97,379,464,908,1012]),18+1.078*P[:,1]],1)
# 겉선 네 줄(튕긴 끝은 뺀 몸통): 앞 그림의 오른쪽·왼쪽, 옆 그림의 앞·뒤 → 방위 90·-90·0·180도의 반지름
_R=fx([(440,40),(500,48),(560,66),(660,116),(722,178),(762,250),(786,330),(792,400),(784,460),(758,540)]);_L=fx([(440,40),(380,52),(320,92),(290,124),(240,124),(172,152),(118,215),(90,300),(85,370),(92,430),(112,520)])
_F=sx([(335,52),(260,62),(190,88),(125,138),(90,172),(86,205),(102,270),(122,318)]);_B=sx([(335,52),(450,66),(560,78),(680,140),(758,230),(798,330),(806,390),(794,450),(745,575),(645,690),(560,750)])
def _ln(P):d=P-HO;r=np.linalg.norm(d,axis=1);e=np.degrees(np.arcsin(d[:,1]/r));o=np.argsort(e);return e[o],r[o]
_ls=[_ln(X3(p[:,0],440,p[:,1])) for p in(_R,_L)]+[_ln(X3(491,p[:,0],p[:,1])) for p in(_F,_B)]
_g=[g1(np.interp(E_[:,0],*l),5,mode='nearest') for l in _ls];_tp=np.mean([g[-1] for g in _g[:1]+_g[2:]]);_g=[g+(_tp-g[-1])*ss(66,90,E_[:,0]) for g in _g]
_a=np.radians(A_);_s2=np.sin(_a)**2;_h=np.where(A_>0,_g[0][:,None],_g[1][:,None])*_s2+np.where(np.abs(A_)<90,_g[2][:,None],_g[3][:,None])*(1-_s2);_h=_h*(1+.035*np.sin(2*_a)**2*ss(75,40,E_))
_m=rmap(Pd,Id[Kd[Id[:,0]]<2]);HLN=g1(np.array([E_[:,0][_m[:,i]>.1].min() for i in range(361)]),3,mode='wrap')
_bk=ss(95,125,np.abs(A_))*ss(70,40,E_);_h=_h*(1-_bk)+(H0-.004)*_bk      # 뒤는 댄디컷 부피 그대로(뒷가닥을 옮겨 심는다)
_h=RS+np.maximum(_h-RS,.012)*(1-ss(80,50,np.abs(A_))*(1-ss(-1,9,E_-HLN[None])))+.0
_pl=un(np.vstack([pick('F',fx([(316,292),(300,250),(288,200),(284,150)]),Hl(_h)),pick('F',fx([(286,128)]),Hl(_h)),pick('B',fx([(310,122)],1),Hl(_h))]));_pl=un(np.concatenate([np.linspace(a,b,40) for a,b in zip(_pl[:-1],_pl[1:])]))
_ga=np.degrees(np.arccos(np.clip((DD.reshape(-1,3)@_pl.T).max(1),-1,1))).reshape(A_.shape)
_h=G2(_h,(4,4),mode=('nearest','wrap'))-.022*np.exp(-(_ga/4.)**2)
_lo=RS+.010+.013*ss(50,85,np.abs(A_));H=Hl(np.maximum(_h,_lo));IN=Hl(np.maximum(RS+(_h-RS)*.50,_lo))      # IN: 앞머리 밑으로 들어간 속면(이마선에서 빗어 올린 가닥)
# 탑뷰(ref2.png 오른쪽 아래, 835·515에서 250칸을 5배)의 화소 → 방향. 카메라는 앞위에서 내려다본다(올려본 각 TH). 겉선 위아래·좌우를 부피의 겉선에 맞춘다
TH=np.radians(66.);_u=np.array([0,np.cos(TH),-np.sin(TH)]);_v=np.array([0,np.sin(TH),np.cos(TH)]);_Q=DD*H(DD)[...,None];_X=_Q[...,0];_Y=_Q@_u;_Z=_Q@_v;_on=E_>-5
def top(P):
    P=np.asarray(P,float);x=(P[:,0]-618)/512*np.abs(_X[_on]).max();y0,y1=_Y[_on].max(),_Y[_on&(E_>8)].min();y=y0+(P[:,1]-62)/(905-62)*(y1-y0);o=[]
    for a,b in zip(x,y):
        q=(_X-a)**2+(_Y-b)**2;k=np.argmin(np.where(_Z>0,q,9)+0*q);m=(q<max(q.flat[k]*1.5,1.2e-4))&(_Z>0);w=np.exp(-q[m]/6e-5);o.append(un((DD[m]*w[:,None]).sum(0)))
    return np.array(o)
WP=top([(488,372)])[0];GW=WP;GR=[*range(26,34),*range(36,46)]
# 반측면 두 장(ref2.png 위 가운데·오른쪽, 450·840에서 240×221칸을 3.75배): 앞 투영을 고개 돌린 만큼(YW) 돌려 쓴다. Q=가르마 쪽(사람 오른쪽) R=사람 왼쪽
import copy
YW=.43
for _k,_s in(('Q',1),('R',-1)):
    _c0,_s0=np.cos(YW*_s),np.sin(YW*_s);PJ[_k]=copy.copy(PJ['F']);PJ[_k].L=PJ['F'].L@np.array([[_c0,0,_s0],[0,1,0],[-_s0,0,_c0]])
def qx(P,k):P=np.asarray(P,float).reshape(-1,2);return np.stack([491+(P[:,0]-(470 if k=='Q' else 452))*1.078,18+1.078*P[:,1]],1)
