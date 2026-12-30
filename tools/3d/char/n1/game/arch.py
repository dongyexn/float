"""긴웨이브 앞머리 아치: 사용자가 정면 그림 위에 그린 선(2026-12-30)을 가닥 가장자리 좌표로 바꾼다. python3 arch.py 스케치선.json 투영.json n1game.json 나갈.json
 스케치 화소 → (정면 투영의 역) → 게임 변형·낮추기의 역 → wave.py의 (방위, u). 역은 격자를 앞으로 보낸 뒤 보간으로 푼다."""
import sys,os,json,numpy as np
D0=os.path.dirname(os.path.abspath(__file__));A_=sys.argv[:];SK,VW=json.load(open(A_[1])),json.load(open(A_[2]))
sys.argv=['x',A_[3]];os.environ['HSRC']=A_[3];sys.path[:0]=[D0+'/seethru',D0+'/../hairfix',D0];src=open(D0+'/wave.py').read().split('# ---- 뒤 그림에서 읽은 다발')[0].replace('__file__',repr(D0+'/wave.py'));W={};exec(compile(src,'wave','exec'),W)
import warp;from wavelow import slide;from pj import Pj
from scipy.interpolate import LinearNDInterpolator as LI
v=VW['view'];J=Pj(VW['m'],v,VW['px'],hh=v['hh'],f=v['f']);a,u=np.meshgrid(np.r_[np.linspace(-100,-6,95),np.linspace(-5.5,5.5,45),np.linspace(6,100,95)],np.linspace(W['E'](86),1.03,90));P=W['pos'](a.ravel(),u.ravel(),0*a.ravel());q=J(warp.fwd(slide(P)))
f=LI(q[:,:2],np.c_[a.ravel(),u.ravel()]);O={k:[[float(x) for x in f(*p)[0]] if np.ndim(f(*p))>1 else [float(x) for x in f(*p)] for p in L] for k,L in SK.items()}
# 이마 선: 살 위의 (방위, 올려본각) — wavelow.line이 쓴다
from util import skin,C as CC
az,el=np.meshgrid(np.linspace(-50,50,101),np.linspace(-14,22,73));A,E=np.radians(az.ravel()),np.radians(el.ravel());d=np.stack([np.sin(A)*np.cos(E),np.sin(E),np.cos(A)*np.cos(E)],-1);q2=J(warp.fwd(CC+d*(skin(d)+.002)[:,None]));f2=LI(q2[:,:2],np.c_[az.ravel(),el.ravel()]);O['hair']=[[float(x) for x in np.ravel(f2(*p))] for p in SK['hair']]
json.dump(O,open(A_[4],'w'))
for k,L in O.items():print(k,[(round(x,1),round(y,3)) for x,y in L])
print('지금 선 (방위,u):');print({k:round(float(W['E'](x)),3) for k,x in(('P38',38),('P56',56),('P52',52))},'hl',W['Fp'](512,240))
