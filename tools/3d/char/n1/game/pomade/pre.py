# 포마드(pomade) 부피 — 2대8 사이드파트. HK=pomade python3 ../shadow/shadow.py 로 짓는다
# 이마선(댄디컷 속머리 아래끝, 가운데 높이각 8도)에서 살에 붙어 시작해 둥글게 솟는다. 전부 뒤로 넘기지 않는다(2026-12-27 리젠트 첫 시안: "스모선수")
META=dict(id='pomade',name='포마드',f=0,ro=.82)
_m=rmap(Pd,Id[Kd[Id[:,0]]<2]);HLN=np.array([E_[:,0][_m[:,i]>.1].min() for i in range(361)]);HLN=g1(HLN,3,mode='wrap')      # 방위마다 이마선·옆선·목덜미선
INB=(-46,-22)
PART=33.                                   # 가르마 방위(사람 왼쪽)
_t=H0-RS;_d=E_-HLN[None];_fr=ss(78,55,np.abs(A_))      # 앞(이마선이 있는 쪽)
_rise=1-(1-np.clip(_d/30,0,1))**2.3
_t=_t-.014-.016*ss(20,-5,E_)*ss(50,80,np.abs(A_))      # 옆·뒤는 붙인다
_t=_t+.020*np.exp(-((A_+10)/34)**2-((E_-38)/20)**2)      # 앞머리를 세운 볼륨(가르마 반대쪽)
_t=_t-.012*np.exp(-((A_-62)/26)**2-((E_-35)/26)**2)      # 가르마 쪽은 낮게
_h=RS+.010+np.maximum(_t-.010,.004)*(1-_fr*(1-_rise))
_p=dirv(np.array([PART,PART+2,PART+6,PART+14]),np.array([6.,30.,52.,70.]));_pl=np.concatenate([np.linspace(a,b,30) for a,b in zip(_p[:-1],_p[1:])]);_pl=un(_pl)
_a=np.degrees(np.arccos(np.clip((DD.reshape(-1,3)@_pl.T).max(1),-1,1))).reshape(A_.shape)
_h=G2(_h,(3,3),mode=('nearest','wrap'))-.020*np.exp(-(_a/3.2)**2)      # 가르마 골
H=Hl(np.maximum(_h,RS+.010+.013*ss(50,85,np.abs(A_))));SOFT=.30
