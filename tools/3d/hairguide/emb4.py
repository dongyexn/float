"""자유 회전 뷰어 만들기: python3 emb4.py s01/hair.json s01/view.html"""
import json, base64, os, sys
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(H, '..', 'base15') + '/'
s = open(os.path.join(H, '..', 'hairhq', 'viewer2_tpl.html')).read()
d = json.load(open(B + 'hair02_lite.json')); g = json.load(open(B + 'facepng/geo.json'))
D = {'glb': base64.b64encode(open(B + 'base15.glb', 'rb').read()).decode(), 'orig': {'hair': d['hair'], 'cap': d['cap']},
     'hq': json.load(open(sys.argv[1])), 'fg': {k: g[k] for k in ('v', 'n', 'uv', 'f')},
     'face': base64.b64encode(open(B + 'facepng/w/M02.webp', 'rb').read()).decode()}
open(sys.argv[2], 'w').write(s.replace('/*DATA*/null', json.dumps(D, separators=(',', ':'))))
print(os.path.getsize(sys.argv[2]) // 1024, 'KB')
