"""깃 식(cloth.py nkrings)만 바꿨을 때: 윗옷의 모양만 n1game.json에 바꿔 넣는다. 무게·몸은 그대로(몸은 retopo·목 이음이 따로라 pack.py를 통째로 돌리면 안 된다).
   python3 reneck.py [이름…]"""
import sys,json,base64,numpy as np,cloth as C,os
H=os.path.dirname(os.path.abspath(__file__));GJ=H+'/../n1game.json';raw=open(GJ,encoding='utf-8').read();T=json.loads(raw)['n2']['tops']
C.weights=lambda X,Q,*a,**k:(np.tile(np.eye(27)[2],(len(X),1)),np.zeros(len(X)))   # 무게는 안 쓴다
b64=lambda a,y:base64.b64encode(np.asarray(a).astype(y).tobytes()).decode();P=lambda a:b64(np.round(np.asarray(a).ravel()*16384),'<i2');de=lambda s,y:np.frombuffer(base64.b64decode(s),y)
f=C.BODY;X=np.random.default_rng(0).normal(size=(50,3));un=(X,X,np.tile(np.eye(27)[2],(50,1)))
for k in sys.argv[1:] or ['반팔티','긴팔티','니트','맨투맨','반팔니트','폴라']:
    o=T[k];t=C.top(k,un);assert len(t['p'])*3==len(de(o['p'],'<i2')),k;assert (de(o['i'],'<u2')==np.concatenate([t['q'][:,[0,1,2]],t['q'][:,[0,2,3]]],1).ravel()).all(),k
    d=dict(p=P(t['p']),n=b64(np.round(t['n'].ravel()*127),'i1'),rp=P(t['rp']),**{a:b64(np.round(np.clip(t[a],-3.9,3.9)*8192),'<i2') for a in('dnk','dcf','arms','armf')});dp=np.linalg.norm(de(o['p'],'<i2').reshape(-1,3)/16384-t['p'],axis=1);far=t['p'][:,1]<.57
    print(k,'움직임 최대 %.4f, 깃 아래(y<.57) %.5f'%(dp.max(),dp[far].max()))
    s=json.dumps(o,ensure_ascii=False,separators=(',',':'));assert raw.count(s)==1,k;raw=raw.replace(s,json.dumps({**o,**d},ensure_ascii=False,separators=(',',':')))
open(GJ,'w',encoding='utf-8').write(raw)
