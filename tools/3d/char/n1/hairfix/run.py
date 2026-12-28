"""헤어 결함 손질(v619): python3 run.py 손질전n1game.json 결과.json
사이드뱅·긴웨이브·가르마·가일컷 넷만 바꾼다. 이미 손질한 자료에 다시 돌리지 않는다."""
import sys,copy
from c5 import *
from spots import spots
import c8,c12
O={k:load(k) for k in('sideb','wave','garma','guile')}
O['garma']=orient2(O['garma'])                       # 뒤집힌 면
O=spots(O)                                           # 자리별 손질
m=O['sideb'];O['sideb']=own(tuck(m,ORD['sideb'],g=.008,g0=.0015,elmin=30),ORD['sideb'])   # 가려진 점은 정수리 쪽만 내린다
m=fair(O['guile'],ORD['guile'],only=[0,3,6,9,12,15,18,21,26,29]);m=own(tuck(lift(m,ORD['guile']),ORD['guile'],g=.008,g0=.002),ORD['guile'])
O['guile']=c12.pad37(m)                              # 앞머리 속 받침
O['wave']=c8.crown(O['wave'])                        # 정수리 가운데 가닥 잇기
for k,(K_,In,HL,az) in b5.CF.items():                # 앞머리 밑 안감
    if k!='guile':O[k]=add(O[k],b5.lin2(O[k],K_,In,HL,az,**(dict(ao=(.86,.68),na=121) if k=='sideb' else {})))
b=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode();D=copy.deepcopy(G)
for h in D['hairs']:
    k=next((k for k in O if h['id'].startswith(k)),None)
    if not k:continue
    m=O[k];print(h['name'],'점',len(m['P']),'면',len(h['i'])//4*3//6,'→',len(m['I']),'fl',h.get('fl'),m['fl'],'inn' in h,len(set(m['K'])));assert len(m['P'])<65536 and m['K'].max()<256
    # fl 뒤쪽(모자 쓸 때 빼는 가닥)은 맨 뒤 그대로
    h.update(p=b(np.round(m['P']*16384).clip(-32767,32767).astype('<i2')),n=b(np.round(un(m['N'])*127).astype('i1')),i=b(m['I'].astype('<u2')),uv=b(np.round(m['U'].clip(0,1)*65535).astype('<u2')),sw=b(np.round(m['S']).astype('u1')),k=b(m['K'].astype('u1')),ao=b(np.round(m['A']).clip(0,255).astype('u1')))
    if h.get('inn'):h['inn']=b(np.round(m['Q']).clip(0,255).astype('u1'))
    if m['fl']:h['fl']=int(m['fl'])
json.dump(D,open(sys.argv[2],'w'),separators=(',',':'),ensure_ascii=False)
