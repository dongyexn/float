"""3면 비교: 같은 정사영 카메라로 머리를 렌더해 시트와 나란히(위: 시트, 아래: 3D)"""
import json, sys, subprocess, os, re
from PIL import Image
HJ, OUTP = sys.argv[1], sys.argv[2]; COL = sys.argv[3] if len(sys.argv) > 3 else '#b47c64'
S = '/tmp/claude-0/-home-claude/c78d214b-9fc3-57fb-8e8b-2188ac764626/scratchpad'
src = open('tpl_r.html').read(); i = src.index('const D=') + 8; j = src.index(';\nconst r=')
D = json.loads(src[i:j]); h = json.load(open(HJ))['hi']; D['hair'] = dict(v=h['v'], n=h[os.environ.get('NK', 'n')], f=h['f'], ao=h['ao']); D['col'] = COL
t = open('tpl.html').read().replace('/*DATA*/null', json.dumps(D, separators=(',', ':')))
t = t.replace("function draw(){", """{const G=new THREE.BufferGeometry();G.setAttribute('position',new THREE.Float32BufferAttribute(D.hair.v,3));G.setAttribute('normal',new THREE.Float32BufferAttribute(D.hair.n,3));
const c=new THREE.Color(D.col),ca=[];for(const a of D.hair.ao){ca.push(c.r*a,c.g*a,c.b*a);}G.setAttribute('color',new THREE.Float32BufferAttribute(ca,3));G.setIndex(D.hair.f);
grp.add(new THREE.Mesh(G,new THREE.MeshStandardMaterial({vertexColors:true,roughness:.55,side:THREE.DoubleSide})));}
function draw(){""")
open('cmp_r.html', 'w').write(t)
print(subprocess.run(['node', S + '/shot2.js', S + '/t3/node_modules/three', 'cmp_r.html', OUTP + '.r.png'], capture_output=True, text=True, cwd=os.getcwd()).stdout.strip())
a = Image.open(sys.argv[4] if len(sys.argv) > 4 else 's01/sheet.png').convert('RGB').resize((2700, 1100)); b = Image.open(OUTP + '.r.png').convert('RGB')
o = Image.new('RGB', (2700, 2200)); o.paste(a, (0, 0)); o.paste(b, (0, 1100)); o.resize((1350, 1100)).save(OUTP)
