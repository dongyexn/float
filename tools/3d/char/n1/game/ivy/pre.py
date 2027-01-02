# 아이비리그컷(ivy) 부피 — 사용자 6면 시안(ref.png, 2027-01-02). HK=ivy python3 ../shadow/shadow.py 로 짓는다. 좌표 도구는 포마드와 같다
# 아래 점은 모두 시안 칸(240×221)을 900칸으로 키운 화소. fx·sx가 쉐도우펌 때 맞춘 좌표로 옮긴다(몸 그림이 같아 그대로 맞는다)
META=dict(id='ivy',name='아이비리그컷',f=0,ro=.85);INB=(-46,-22);SOFT=.55
def fx(P,mir=0):P=np.asarray(P,float).reshape(-1,2);return np.stack([491+((880-P[:,0] if mir else P[:,0])-440)*1.078,18+1.078*P[:,1]],1)
def sx(P):P=np.asarray(P,float).reshape(-1,2);return np.stack([np.interp(P[:,0],[0,88,320,415,808,900],[-10,97,379,464,908,1012]),18+1.078*P[:,1]],1)
# 겉선 네 줄(튕긴 끝은 뺀 몸통): 앞 그림의 오른쪽·왼쪽, 옆 그림의 앞·뒤 → 방위 90·-90·0·180도의 반지름
_R=fx([(440,70),(500,72),(560,88),(620,112),(680,152),(730,212),(765,280),(785,340),(790,400),(780,470),(758,540)]);_L=fx([(440,70),(370,74),(310,98),(270,122),(220,138),(165,180),(122,245),(98,310),(90,370),(95,430),(112,520)])
_F=sx([(370,72),(310,80),(270,92),(200,128),(162,165),(142,210),(128,270),(134,315)]);_B=sx([(370,72),(460,85),(520,82),(590,94),(670,140),(740,220),(785,310),(803,380),(790,450),(740,580),(645,690),(560,750)])
def _ln(P):d=P-HO;r=np.linalg.norm(d,axis=1);e=np.degrees(np.arcsin(d[:,1]/r));o=np.argsort(e);return e[o],r[o]
_ls=[_ln(X3(p[:,0],440,p[:,1])) for p in(_R,_L)]+[_ln(X3(491,p[:,0],p[:,1])) for p in(_F,_B)]
_g=[g1(np.interp(E_[:,0],*l),5,mode='nearest') for l in _ls];_tp=np.mean([g[-1] for g in _g[:1]+_g[2:]]);_g=[g+(_tp-g[-1])*ss(66,90,E_[:,0]) for g in _g]
_a=np.radians(A_);_s2=np.sin(_a)**2;_h=np.where(A_>0,_g[0][:,None],_g[1][:,None])*_s2+np.where(np.abs(A_)<90,_g[2][:,None],_g[3][:,None])*(1-_s2);_h=_h*(1+.035*np.sin(2*_a)**2*ss(75,40,E_))
_m=rmap(Pd,Id[Kd[Id[:,0]]<2]);HLN=g1(np.array([E_[:,0][_m[:,i]>.1].min() for i in range(361)]),3,mode='wrap')
_bk=ss(95,125,np.abs(A_))*ss(70,40,E_);_h=_h*(1-_bk)+(H0-.004)*_bk      # 뒤는 댄디컷 부피 그대로(뒷가닥을 옮겨 심는다)
_h=RS+np.maximum(_h-RS,.012)*(1-ss(80,50,np.abs(A_))*(1-ss(-1,9,E_-HLN[None])))+.0
_h=G2(_h,(4,4),mode=('nearest','wrap'))
_h=_h-.022*ss(28,66,E_)*(1-.9*np.exp(-(np.degrees(np.arccos(np.clip(DD@un(np.array([.0,1.,-.12])),-1,1)))/13.)**2))      # 가닥 두께만큼 낮춘다(정수리가 시안 높이가 되게)
_lo=RS+.010+.013*ss(50,85,np.abs(A_));H=Hl(np.maximum(_h,_lo));IN=Hl(np.maximum(RS+(_h-RS)*.50,_lo))      # IN: 앞머리 밑으로 들어간 속면(이마선에서 빗어 올린 가닥)
# 탑뷰(ref2.png 오른쪽 아래, 835·515에서 250칸을 5배)의 화소 → 방향. 카메라는 앞위에서 내려다본다(올려본 각 TH). 겉선 위아래·좌우를 부피의 겉선에 맞춘다
TH=np.radians(66.);_u=np.array([0,np.cos(TH),-np.sin(TH)]);_v=np.array([0,np.sin(TH),np.cos(TH)]);_Q=DD*H(DD)[...,None];_X=_Q[...,0];_Y=_Q@_u;_Z=_Q@_v;_on=E_>-5
def top(P):
    P=np.asarray(P,float);x=(P[:,0]-618)/512*np.abs(_X[_on]).max();y0,y1=_Y[_on].max(),_Y[_on&(E_>8)].min();y=y0+(P[:,1]-62)/(905-62)*(y1-y0);o=[]
    for a,b in zip(x,y):
        q=(_X-a)**2+(_Y-b)**2;k=np.argmin(np.where(_Z>0,q,9)+0*q);m=(q<max(q.flat[k]*1.5,1.2e-4))&(_Z>0);w=np.exp(-q[m]/6e-5);o.append(un((DD[m]*w[:,None]).sum(0)))
    return np.array(o)
WP=top([(590,290)])[0];GW=WP;GR=[*range(26,34),*range(36,46)]
# 반측면 두 장(ref2.png 위 가운데·오른쪽, 450·840에서 240×221칸을 3.75배): 앞 투영을 고개 돌린 만큼(YW) 돌려 쓴다. Q=가르마 쪽(사람 오른쪽) R=사람 왼쪽
import copy
YW=.43
for _k,_s in(('Q',1),('R',-1)):
    _c0,_s0=np.cos(YW*_s),np.sin(YW*_s);PJ[_k]=copy.copy(PJ['F']);PJ[_k].L=PJ['F'].L@np.array([[_c0,0,_s0],[0,1,0],[-_s0,0,_c0]])
def qx(P,k):P=np.asarray(P,float).reshape(-1,2);return np.stack([491+(P[:,0]-(470 if k=='Q' else 452))*1.078,18+1.078*P[:,1]],1)

