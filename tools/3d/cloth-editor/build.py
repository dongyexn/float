# 옷 꾸미기 시안 빌드: src.html + data/*.json → index.html(한 파일)
import base64,os
d=os.path.dirname(os.path.abspath(__file__));r=lambda f:open(os.path.join(d,'data',f)).read()
s=open(os.path.join(d,'src.html')).read()
for k,f in [('HEAD','head'),('ARM','arm'),('FACE','face'),('HAIR','hair'),('GBODY','gbody'),('GAME2','game2'),('GAME3','game3'),('GAME4','game4'),('GAME5','game5'),('GAME6H','game6_prevhead'),('GAME6N','game6_nouv'),('GAME6R','game6_raw'),('GAME6','game6'),('GAME','game'),('SHIRT','shirt')]:
    s=s.replace('/*%s*/'%k,r(f+'.json'))
s=s.replace('/*TEE01*/','data:image/webp;base64,'+base64.b64encode(open(os.path.join(d,'data','tee01.webp'),'rb').read()).decode())
open(os.path.join(d,'index.html'),'w').write(s)
