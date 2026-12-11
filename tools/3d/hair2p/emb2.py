"""python3 emb2.py 01|02 → hair{id}_2p.html (지금 · C안 · D안 비교, 자유 회전)"""
import json, base64, os, sys
H = sys.argv[1]; D0 = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(D0, '..', 'base15') + '/'
s = open(os.path.join(D0, 'viewer_tpl.html')).read()
s = s.replace('<title>헤어 2파츠 시안</title>', '<title>헤어 %s 2파츠 시안</title>' % H)
s = s.replace('<b>지금 (헤어 02)</b><span>가닥 28개 · 4층</span>', '<b>지금 (헤어 %s)</b><span>가닥 따로따로</span>' % H)
s = s.replace('<b>A안 · 가닥 느낌 유지</b><span>앞·뒤 2파츠 · 홈 깊게</span>', '<b>C안 · 정수리 덩어리</b><span>앞·뒤 2파츠 · 끝 갈라짐 길게</span>')
s = s.replace('<b>B안 · 둥근 덩어리</b><span>앞·뒤 2파츠 · 홈 얕게</span>', '<b>D안 · 덩어리 크게</b><span>앞·뒤 2파츠 · 끝만 갈라짐</span>')
s = s.replace('>A안</button>', '>C안</button>').replace('>B안</button>', '>D안</button>')
d = json.load(open(B + 'hair%s_lite.json' % H)); g = json.load(open(B + 'facepng/geo.json'))
X = {'glb': base64.b64encode(open(B + 'base15.glb', 'rb').read()).decode(), 'orig': {'hair': d['hair'], 'cap': d['cap']},
     'A': json.load(open(os.path.join(D0, 'hair%s_2p_C.json' % H)))['parts'], 'B': json.load(open(os.path.join(D0, 'hair%s_2p_D.json' % H)))['parts'],
     'fg': {k: g[k] for k in ('v', 'n', 'uv', 'f')}, 'face': base64.b64encode(open(B + 'facepng/w/M02.webp', 'rb').read()).decode()}
o = os.path.join(D0, 'hair%s_2p.html' % H); open(o, 'w').write(s.replace('/*DATA*/null', json.dumps(X, separators=(',', ':')))); print(o, os.path.getsize(o) // 1024, 'KB')
