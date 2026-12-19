import json,base64,numpy as np
A=json.load(open('/tmp/chars.json'))+json.load(open('/tmp/chars2.json'))
seen=set();B=[]
for c in A:
    if c['label'] in seen: continue
    seen.add(c['label']);B.append(c)
A=B
for ch in A:
    for e in ch['M']:
        p=np.frombuffer(base64.b64decode(e['p']),dtype='<f4');e['p']=base64.b64encode(np.clip(np.round(p*8000),-32767,32767).astype('<i2').tobytes()).decode()
        if 'i' in e:
            i=np.frombuffer(base64.b64decode(e['i']),dtype='<u4');e['i']=base64.b64encode(i.astype('<u2').tobytes()).decode()
        if 'col' in e:
            c=np.frombuffer(base64.b64decode(e['col']),dtype='<f4');e['col']=base64.b64encode(np.clip(np.round(c*255),0,255).astype('u1').tobytes()).decode()
        if 'vr' in e:
            c=np.frombuffer(base64.b64decode(e['vr']),dtype='<f4');e['vr']=base64.b64encode(np.clip(np.round(c*8000),-32767,32767).astype('<i2').tobytes()).decode()
order=['경찰관','역무원','집배원','환경미화원','농부','정원사','어부','화가','버스커','상인']
A.sort(key=lambda c:order.index(c['label']))
note={'경찰관':'제모·표지 · 안전조끼 · 경광봉','역무원':'제모·표지 · 수신호 깃발','집배원':'볼캡 · 우편 가방 · 편지','환경미화원':'볼캡 · 안전조끼 · 빗자루','농부':'밀짚모자 · 괭이 · 이랑','정원사':'버킷 · 물뿌리개 · 화분','어부':'버킷 · 낚싯대 · 양동이','화가':'베레모 · 이젤 · 팔레트','버스커':'기타 · 기타 케이스','상인':'좌판 · 상자'}
for c in A:c['note']=note[c['label']];c.pop('nm',None);c.pop('job',None)
open('/home/claude/jobview/chars.json','w').write('[\n'+',\n'.join(json.dumps(c,ensure_ascii=False,separators=(',',':')) for c in A)+'\n]\n')
print([c['label'] for c in A])
