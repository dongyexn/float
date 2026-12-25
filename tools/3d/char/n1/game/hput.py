# 머리만 갈아 끼운다: pack.py 결과(/tmp/pk.json)에서 hairs만 꺼내 지금 n1game.json(몸은 n2/pack.py가 만든 것)에 넣는다
import json
G='/home/claude/float/tools/3d/char/n1game.json';a=json.load(open('/tmp/pk.json'));b=json.load(open(G));ks={x['id']:x for x in b['hairs']}
for x in a['hairs']:
    if x['id'] in('long',):ks[x['id']]=x
b['hairs']=[ks[k] for k in('garma','dandy','bob','long')];json.dump(b,open(G,'w'),separators=(',',':'),ensure_ascii=False)
