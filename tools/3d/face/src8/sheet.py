import asyncio,sys
sys.path.insert(0,'/tmp')
from t8 import main
K='M09 M10 M12 M23 M25 M31 M40 M43 M44 M45 M48 F06 F07 F08 F12 F14 F18 F25 F33 F34 F41 F42 F43 U13'.split()
FX=[x for x in '기본|미소|웃음|활짝|윙크|말하기|뿌듯|화남|버럭|삐짐|질색|슬픔|울음|훌쩍|놀람|깜짝|부끄러움|졸림|하품|잠|쿨쿨|시큰둥|능청|꺅|메롱|반짝|반함|땀 삐질|덜덜|멍|군침|어질'.split('|')]
a=sys.argv[1]
if a=='all':asyncio.run(main([(k,"FACE.F.%s"%k) for k in K],'/tmp/v_all.png',C=4,vb='150 170 1748 1080',w=500))
elif a=='fx':
  for k in sys.argv[2:]:asyncio.run(main([(k+' '+x,"{...FACE.F.%s,...FACE.FX['%s']}"%(k,x)) for x in FX],'/tmp/v_fx_%s.png'%k,C=8,w=250))
elif a=='one':  # 표정 × 여러 얼굴
  X=sys.argv[2].split('|');Q=sys.argv[3].split();asyncio.run(main([(k+' '+x,"{...FACE.F.%s,...FACE.FX['%s']}"%(k,x)) for k in Q for x in X],'/tmp/v_one.png',C=len(X),w=int(2000/len(X))))
