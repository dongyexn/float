# 비율·목 이음 보기 페이지: python3 char/n2/view/ratio.py <나올 파일> [옛 nface.json 옛 n1game.json](먼저 mkplay.py). 동작 보기(act.py)에 등신 단추와 목 전·후 단추를 단다. 게임에는 안 들어간다
import sys,os,subprocess,json
H=os.path.dirname(os.path.abspath(__file__));f=sys.argv[1];subprocess.run([sys.executable,H+'/act.py',f],check=True,stdout=subprocess.DEVNULL);s=open(f,encoding='utf-8').read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:70]);s=s.replace(a,b)
R('<title>FLOAT 동작 보기</title>','<title>FLOAT 목 이음과 등신 비교</title>')
R('content="FLOAT 주민의 걷기·달리기·앉기·운전과 인사·꾸벅·박수·만세·춤 같은 동작을 돌려 보는 3D 보기 페이지. 옷·신발·머리를 바꾸고, 느리게 재생하거나 멈춰 한 장면씩 넘기고, 끌어서 돌리고 확대해 본다."','content="FLOAT 주민의 머리와 목 이음부 수정 전후, 머리 비율 1.8 · 2.0 · 2.2 · 2.5등신을 같은 키로 비교하는 3D 보기 페이지. 옷·머리·동작을 바꾸고 돌려 본다."')
if len(sys.argv)>3:
    b=json.load(open(sys.argv[3]))['n2']['body'];O=dict(head=json.load(open(sys.argv[2]))['head'],p=b['p'],n=b['n']);R('<script type="application/json" id="veh">','<script type="application/json" id="nk0">'+json.dumps(O,separators=(',',':'))+'</script><script type="application/json" id="veh">')
# 등신: 키는 그대로, 머리를 k배(목 축점 기준), 몸은 세로 my·가로 mx배. 발과 손은 세로로 늘어나지 않게 되돌린다
JS='''const RTO={R:1.8,YP:0,C:new Map(),set(r){this.R=r;},K(){const Y=this.YP,t=1.473,h=.818,r=this.R;if(r<=1.8)return{k:1,mx:1,my:1};/* 정수리 t, 목 축점 Y, 머리 h: (my*Y+k*(t-Y))=t, t/(k*h)=r */const k=t/(r*h),my=(t-k*(t-Y))/Y;return{k,my,mx:1+(my-1)*.38};},
fit(o){const hb=o.g.getObjectByName('head');o.g.updateMatrixWorld(true);if(!this.YP){const v=new THREE.Vector3();hb.getWorldPosition(v);o.g.worldToLocal(v);this.YP=v.y;this.ZP=v.z;}const{k,mx,my}=this.K(),r=mx/my;o.sc=[mx,my,mx];if(k===1)return;const Y=this.YP,Z=this.ZP,sx=k/mx,sy=k/my,sm=(a,b,x)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t);};
 for(const c of hb.children)if(!c.isBone){if(c.matrixAutoUpdate)c.updateMatrix();c.matrixAutoUpdate=false;c.matrix.premultiply(new THREE.Matrix4().makeScale(sx,sy,sx));c.matrixWorldNeedsUpdate=true;}
 o.g.traverse(m=>{if(!m.isSkinnedMesh||!m.geometry)return;const key=m.geometry.uuid+this.R;let g=this.C.get(key);if(!g){const A=m.geometry.attributes,P=Float32Array.from(A.position.array),J=A.skinIndex.array,W=A.skinWeight.array;g=m.geometry.clone();g.userData=m.geometry.userData;const F0=.075,F1=.30,ft=y=>y<F0?y*r:y<F1?(t=>F0*r+(F1-F0*r)*(t+(t*t*(3-2*t)-t)*.0))((y-F0)/(F1-F0)):y;/* 발은 원래 두께, 늘어난 몫은 정강이로 */
  for(let v=0;v<P.length/3;v++){let wh=0,wd=[0,0];for(let q=0;q<4;q++){const b=J[v*4+q],w=W[v*4+q];if(b===4)wh+=w;if(b===8)wd[0]+=w;if(b===12)wd[1]+=w;}let x=P[v*3],y=P[v*3+1],z=P[v*3+2];if(wh>0){x+=(x*sx-x)*wh;y+=((y-Y)*sy+Y-y)*wh;z+=((z-Z)*sx+Z-z)*wh;}if(Math.abs(x)<.18)y=ft(y);
   if(Math.abs(x)>.18&&y<.45){const t=sm(.43,.40,y)*sm(.20,.235,Math.abs(x));y=y+((y-.360)*r+.360-y)*t;}P[v*3]=x;P[v*3+1]=y;P[v*3+2]=z;}
  g.setAttribute('position',new THREE.BufferAttribute(P,3));this.C.set(key,g);}m.geometry=g;});}};
'''
R("const start=async()=>{B15TT=",JS+"const start=async()=>{B15TT=")
R("m.receiveShadow=false;if(S.solo&&!/^아우터/.test(m.userData.cn||''))m.visible=false;/* 머리 그림자가 옷 주름을 가린다 */}});place();","m.receiveShadow=false;}});RTO.fit(o);place();")
R("sc.add(o.g);o.g.scale.setScalar(B15S);o.g.rotation.set(0,0,0);o.base=[0,q.bench","sc.add(o.g);o.g.scale.set(...o.sc.map(v=>v*B15S));o.g.rotation.set(0,0,0);o.base=[0,q.bench")
UI='''pn.append(el('h1','','목 이음 · 등신'));{pn.appendChild(el('h2','','머리 비율 (키는 모두 같다)'));seg([['1.8 지금',1.8],['2.0',2],['2.2',2.2],['2.5',2.5]],0,q=>{RTO.set(q[1]);dress();},pn,'c');
const O=document.getElementById('nk0');if(O){const D=JSON.parse(O.textContent),B=CHR.PK.n1.n2.body,N={head:CHR.PK.nf.head,p:B.p,n:B.n};pn.appendChild(el('h2','','목 이음'));seg([['수정 후',N],['수정 전',D]],0,q=>{const d=q[1];CHR.PK.nf.head=d.head;B.p=d.p;B.n=d.n;CHR.reNose();RTO.C.clear();dress();},pn,'c');}}
'''
R("pn.textContent='';const nt=",'pn.textContent=\'\';'+UI+'const nt=')
R("el('h1','','동작 보기')","el('h2','','')")
R("const N0=L.length,HL=[","{const KP=['가만히','걷기','달리기','인사','꾸벅','만세','생각','춤','앉기'],M=KP.map(k=>L.find(q=>q[0]===k)).filter(Boolean);L.length=0;L.push(...M);}const N0=L.length,HL=window.__RT?[]:[")
R("['물놀이',N0,N0+7],['마이홈',N0+7,L.length]];","];")
s=s.replace("['전신',1,.5]","['전신',1.16,.54]")
R('window.__CV="act"','window.__CV="act";window.__RT=1')
R("['윗몸',.55,.56]","['목',.24,.47],['윗몸',.55,.56]")
import re;D=os.path.dirname(os.path.abspath(f));m=re.search(r'(<script type="application/json" id="chr">)(.*?)(</script>)',s,re.S);h=len(m[2])//2
for i,t in enumerate((m[2][:h],m[2][h:])):open(D+f'/chr{i+1}.txt','w',encoding='utf-8').write(t)
s=s[:m.start(2)]+s[m.end(2):];R('<script type="module">','''<script type="module">document.getElementById('chr').textContent=(await Promise.all(['chr1.txt','chr2.txt'].map(u=>fetch(u).then(r=>r.text())))).join('');\n''')
open(f,'w',encoding='utf-8').write(s);print({k:os.path.getsize(D+'/'+k)//1000 for k in(os.path.basename(f),'chr1.txt','chr2.txt')},'KB')
