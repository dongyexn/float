"""원본 레퍼런스(흰 점토+와이어 렌더)와 같은 느낌·각도로 렌더해 나란히 놓는다: 위 = 레퍼런스, 아래 = 우리 모델
사용: python3 cmpref.py s02/hair.json s02/ref.png  (레퍼런스: s02/ref_front.png, s02/ref_back.png)"""
import json, sys, subprocess, os
from PIL import Image
HJ, OUTP = sys.argv[1], sys.argv[2]; RD = os.path.dirname(HJ)
S = '/tmp/claude-0/-home-claude/c78d214b-9fc3-57fb-8e8b-2188ac764626/scratchpad'
src = open('tpl_r.html').read(); i = src.index('const D=') + 8; j = src.index(';\nconst r=')
D = json.loads(src[i:j]); h = json.load(open(HJ))['hi']
D['hair'] = dict(v=h['v'], n=h['ng'], f=h['f'], q=h.get('q') if os.environ.get('WIRE') else None)
t = open('tpl.html').read().replace('/*DATA*/null', json.dumps(D, separators=(',', ':')))
t = t.replace('width="2700" height="1100"', 'width="1200" height="600"')
# 점토 재질 + 사각 와이어, 원근 카메라 두 대(정면 약간 위 / 뒤 약간 위)
t = t.replace("const T=D.top", """{const G=new THREE.BufferGeometry();G.setAttribute('position',new THREE.Float32BufferAttribute(D.hair.v,3));G.setAttribute('normal',new THREE.Float32BufferAttribute(D.hair.n,3));G.setIndex(D.hair.f);
grp.add(new THREE.Mesh(G,new THREE.MeshStandardMaterial({color:'#ececec',roughness:.45,side:THREE.DoubleSide,polygonOffset:true,polygonOffsetFactor:1,polygonOffsetUnits:1})));
if(D.hair.q){const P=D.hair.v,Q=D.hair.q,seg=[];for(let k=0;k<Q.length;k+=4)for(let e=0;e<4;e++){const a=Q[k+e],b=Q[k+(e+1)%4];if((k/4)%2)continue;seg.push(P[a*3],P[a*3+1],P[a*3+2],P[b*3],P[b*3+1],P[b*3+2]);}
const W=new THREE.BufferGeometry();W.setAttribute('position',new THREE.Float32BufferAttribute(seg,3));grp.add(new THREE.LineSegments(W,new THREE.LineBasicMaterial({color:'#9a9a9a',transparent:true,opacity:.55})));}}
g.scene.traverse(m=>{if(m.isSkinnedMesh)m.material.color.set('#f4f4f4');});
sc.children.filter(o=>o.isLight).forEach(o=>o.intensity*=.55);for(const p of [[2.5,4,3],[-2.5,4,-3],[-3,1,2]]){const l=new THREE.DirectionalLight('#ffffff',.9);l.position.set(...p);sc.add(l);}
const T=D.top""")
t = t.replace("const cams=[[0,0,5],[5,0,0],[0,0,-5]].map((p,i)=>{const c=new THREE.OrthographicCamera(-Wd/2,Wd/2,T-D.cy,B-D.cy,.1,20);c.position.set(p[0],D.cy,p[2]);c.lookAt(0,D.cy,0);return c;});",
 "const cams=[[0,2.0,3.9],[0,2.15,-3.8]].map(p=>{const c=new THREE.PerspectiveCamera(22,1,.1,20);c.position.set(...p);c.lookAt(0,1.08,0);return c;});")
t = t.replace("cams.forEach((c,i)=>{r.setViewport(i*900,0,900,1100);r.render(sc,c);});", "cams.forEach((c,i)=>{r.setViewport(i*600,0,600,600);r.render(sc,c);});")
open('cmpref_r.html', 'w').write(t)
sh = open(S + '/shot2.js').read().replace('width:2700,height:1100', 'width:1200,height:600'); open(S + '/shot3.js', 'w').write(sh)
print(subprocess.run(['node', S + '/shot3.js', S + '/t3/node_modules/three', 'cmpref_r.html', OUTP + '.r.png'], capture_output=True, text=True).stdout.strip())
b = Image.open(OUTP + '.r.png').convert('RGB'); o = Image.new('RGB', (1200, 1200), 'white')
for k, f in enumerate(('ref_front.png', 'ref_back.png')):
    a = Image.open(os.path.join(RD, f)).convert('RGB'); a.thumbnail((600, 600)); o.paste(a, (k * 600 + (600 - a.width) // 2, (600 - a.height) // 2))
o.paste(b, (0, 600)); o.save(OUTP)
