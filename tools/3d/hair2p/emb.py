import json,base64
s=open('viewer_tpl.html').read()
import os;B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','base15')+'/'
d=json.load(open(B+'hair02_lite.json'));g=json.load(open(B+'facepng/geo.json'))
D={'glb':base64.b64encode(open(B+'base15.glb','rb').read()).decode(),'orig':{'hair':d['hair'],'cap':d['cap']},
 'A':json.load(open('hair02_2p_A.json'))['parts'],'B':json.load(open('hair02_2p_B.json'))['parts'],
 'fg':{k:g[k] for k in ('v','n','uv','f')},'face':base64.b64encode(open(B+'facepng/w/M02.webp','rb').read()).decode()}
for k in ('A','B'):
  for p in D[k].values():
    for x in ('quads','other'):p.pop(x,None)
    p['v']=[round(x,4) for x in p['v']]
open('hair2p.html','w').write(s.replace('/*DATA*/null',json.dumps(D,separators=(',',':'))))
