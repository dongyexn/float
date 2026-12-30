"""긴웨이브 하나만 손질(run.py의 긴웨이브 몫과 같다: 정수리 잇기·안감): python3 wavefix.py wave.py결과.json 나갈.json"""
import sys,copy
from c5 import *
import c8
m=c8.crown(load('wave'));K_,In,HL,az=b5.CF['wave'];m=add(m,b5.lin2(m,K_,In,HL,az))
b=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode();D=copy.deepcopy(G);h=next(h for h in D['hairs'] if h['id'].startswith('wave'))
h.update(p=b(np.round(m['P']*16384).clip(-32767,32767).astype('<i2')),n=b(np.round(un(m['N'])*127).astype('i1')),i=b(m['I'].astype('<u2')),uv=b(np.round(m['U'].clip(0,1)*65535).astype('<u2')),sw=b(np.round(m['S']).astype('u1')),k=b(m['K'].astype('u1')),ao=b(np.round(m['A']).clip(0,255).astype('u1')))
if h.get('inn'):h['inn']=b(np.round(m['Q']).clip(0,255).astype('u1'))
json.dump(D,open(sys.argv[2],'w'),separators=(',',':'),ensure_ascii=False);print('점',len(m['P']),'면',len(m['I']))
