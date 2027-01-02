# 2.0등신 몸 비율 보기 페이지: python3 char/n2/view/ratio.py <나올 파일>(먼저 mkplay.py). 동작 보기(act.py)에 비율 단추를 단다. 게임에는 안 들어간다
import sys,os,subprocess,json
H=os.path.dirname(os.path.abspath(__file__));f=sys.argv[1];subprocess.run([sys.executable,H+'/act.py',f],check=True,stdout=subprocess.DEVNULL);s=open(f,encoding='utf-8').read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:70]);s=s.replace(a,b)
R('<title>FLOAT 동작 보기</title>','<title>FLOAT 2.0등신 몸 비율</title>')
R('content="FLOAT 주민의 걷기·달리기·앉기·운전과 인사·꾸벅·박수·만세·춤 같은 동작을 돌려 보는 3D 보기 페이지. 옷·신발·머리를 바꾸고, 느리게 재생하거나 멈춰 한 장면씩 넘기고, 끌어서 돌리고 확대해 본다."','content="FLOAT 주민의 지금 비율(1.8등신)과 2.0등신 몸 비율 시안 셋을 같은 키로 비교하는 3D 보기 페이지. 옷·머리·신발·동작을 바꾸고 돌려 본다."')
# 2.0등신 몸 비율: 쉬는 자세의 점과 뼈를 같은 식으로 옮긴다(char.js RZ와 같은 세 갈래 — 몸·팔·머리). b15New가 뼈 자리를 적기 전에 부른다. 뼈 길이가 진짜로 바뀌므로 걸음·동작이 새 다리·팔로 돈다
# ky 높이 매듭 [지금, 새], wx 높이별 가로 배율, wz 앞뒤, al 팔 길이, at 팔 굵기, hs 손 크기
JS='''window.__RTO=(()=>{const T=1.473,ZC=.094,k=.9004,S1=[.11892,.5507],H1=[.264,.360],L1=Math.hypot(H1[0]-S1[0],H1[1]-S1[1]),u=[(H1[0]-S1[0])/L1,(H1[1]-S1[1])/L1],LG0=Object.assign({},CHR.LEG);
const PL={a:{ky:[[0,0],[.11,.11],[.262,.285],[.5507,.618],[.61,.687],[.6455,.727],[.72,.80]],wx:[[0,1.04],[.7,1.04]],wz:[[0,1.02],[.7,1.02]],al:1.12,at:1.04,hs:1},
b:{ky:[[0,0],[.11,.11],[.262,.336],[.5507,.632],[.61,.692],[.6455,.727],[.72,.80]],wx:[[0,1],[.30,1],[.42,1.01],[.55,1.07],[.60,1.05],[.64,1]],wz:[[0,1],[.7,1]],al:1.16,at:1,hs:.97},
c:{ky:[[0,0],[.11,.11],[.262,.362],[.5507,.636],[.61,.693],[.6455,.727],[.72,.80]],wx:[[0,1],[.20,.98],[.30,.95],[.42,.95],[.55,1],[.60,1],[.64,.98]],wz:[[0,1],[.20,1],[.34,.94],[.50,.94],[.62,1]],al:1.20,at:.95,hs:.91}};
const mono=K=>{const n=K.length,h=[],d=[],m=[];for(let i=0;i<n-1;i++){h[i]=K[i+1][0]-K[i][0];d[i]=(K[i+1][1]-K[i][1])/h[i];}m[0]=d[0];m[n-1]=d[n-2];for(let i=1;i<n-1;i++)m[i]=d[i-1]*d[i]<=0?0:2*d[i-1]*d[i]/(d[i-1]+d[i]);return(x,fl)=>{if(x<=K[0][0])return K[0][1]+(fl?0:(x-K[0][0])*m[0]);if(x>=K[n-1][0])return K[n-1][1]+(fl?0:(x-K[n-1][0])*m[n-1]);let i=0;while(x>K[i+1][0])i++;const t=(x-K[i][0])/h[i],a=t*t,b=a*t;return(2*b-3*a+1)*K[i][1]+(b-2*a+t)*h[i]*m[i]+(3*a-2*b)*K[i+1][1]+(b-a)*h[i]*m[i+1];};};
const sm=(a,b,x)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t);},mk=P=>{const G=mono(P.ky),X=mono(P.wx),Z=mono(P.wz),S=[S1[0]*X(S1[1],1),G(S1[1])],E=L1-.055,L=L1*P.al,E2=L-.055*P.hs;
 const body=(p,o)=>{o[0]=p[0]*X(p[1],1);o[1]=G(p[1]);o[2]=ZC+(p[2]-ZC)*Z(p[1],1);},head=(p,o)=>{o[0]=p[0]*k;o[1]=T-(T-p[1])*k;o[2]=ZC+(p[2]-ZC)*k;},
 arm=(p,o)=>{const s=p[0]<0?-1:1,a=p[0]*s-S1[0],b=p[1]-S1[1],t=a*u[0]+b*u[1],r=b*u[0]-a*u[1],q=t<0?t:t<=E?t*E2/E:L+(t-L1)*P.hs,w=P.at+(P.hs-P.at)*sm(E-.03,E+.01,t);o[0]=s*(S[0]+u[0]*q-u[1]*r*w);o[1]=S[1]+u[1]*q+u[0]*r*w;o[2]=ZC+(p[2]-ZC)*w;};return[body,arm,head];};
const kd=n=>n==='head'?2:/^(upper_arm|forearm|hand)/.test(n)?1:0,C=new Map(),R={m:'',k,PL,F:{},C};for(const q in PL)R.F[q]=mk(PL[q]);
R.fit=g=>{const q=R.m,F=R.F[q];if(!F){Object.assign(CHR.LEG,LG0);return;}g.updateMatrixWorld(true);const V=new THREE.Vector3(),Gi=new THREE.Matrix4().copy(g.matrixWorld).invert(),SK=new Set(),BS=[],seen=new Map();g.traverse(m=>{if(m.isSkinnedMesh)SK.add(m.skeleton);});
 for(const sk of SK)sk.bones.forEach((b,i)=>{if(!seen.has(b)){const W=new THREE.Matrix4().multiplyMatrices(Gi,b.matrixWorld),M=new THREE.Matrix4().multiplyMatrices(W,sk.boneInverses[i]);seen.set(b,{W,M});}});
 for(const[b,r]of seen){const p=[r.W.elements[12],r.W.elements[13],r.W.elements[14]],o=[0,0,0],hd=b.name==='head';if(hd)p[1]-=r.M.elements[13];F[kd(b.name.replace('.',''))](p,o);if(hd)o[1]+=r.M.elements[13]*k;r.N=r.W.clone().setPosition(...o);if(hd){r.M=r.M.clone();r.M.elements[13]*=k;}}
 g.traverse(b=>{const r=seen.get(b);if(!r)return;V.setFromMatrixPosition(r.N).applyMatrix4(g.matrixWorld);b.parent.updateWorldMatrix(true,false);b.position.copy(b.parent.worldToLocal(V));b.updateMatrixWorld(true);});
 for(const sk of SK)sk.boneInverses=sk.bones.map(b=>{const r=seen.get(b);return r.N.clone().invert().multiply(r.M);});
 const hb=g.getObjectByName('head');for(const c of hb.children)if(!c.isBone){if(c.matrixAutoUpdate)c.updateMatrix();c.matrixAutoUpdate=false;c.matrix.premultiply(new THREE.Matrix4().makeScale(k,k,k));c.matrixWorldNeedsUpdate=true;}
 g.traverse(m=>{if(!m.isSkinnedMesh||!m.geometry||m.userData.r2)return;const key=m.geometry.uuid+q;let G=C.get(key);if(!G){const A=m.geometry.attributes,X=A.position.array,N=A.normal&&A.normal.array,J=A.skinIndex.array,W=A.skinWeight.array,n=X.length/3,Y=new Float32Array(n*3),Q=N&&new Float32Array(n*3),KD=m.skeleton.bones.map(b=>kd(b.name.replace('.',''))),a=[0,0,0],o=[0,0,0],D=new Float64Array(12),e=1e-3;
  for(let v=0;v<n;v++){const w=[0,0,0];for(let j=0;j<4;j++)w[KD[J[v*4+j]]]+=W[v*4+j];const s=w[0]+w[1]+w[2]||1;D.fill(0);for(let c=0;c<4;c++){for(let i=0;i<3;i++)a[i]=X[v*3+i]+(c===i+1?e:0);for(let f=0;f<3;f++)if(w[f]>1e-4){F[f](a,o);for(let i=0;i<3;i++)D[c*3+i]+=o[i]*w[f]/s;}}
   for(let i=0;i<3;i++){Y[v*3+i]=D[i];for(let c=1;c<4;c++)D[c*3+i]-=D[i];}if(!N)continue;const cf=(p,c,i)=>D[p*3+(i+1)%3]*D[c*3+(i+2)%3]-D[p*3+(i+2)%3]*D[c*3+(i+1)%3];let l=0;for(let i=0;i<3;i++){const b=cf(2,3,i)*N[v*3]+cf(3,1,i)*N[v*3+1]+cf(1,2,i)*N[v*3+2];Q[v*3+i]=b;l+=b*b;}l=Math.sqrt(l)||1;for(let i=0;i<3;i++)Q[v*3+i]/=l;}
  G=new THREE.BufferGeometry();for(const x in A)G.setAttribute(x,A[x]);G.setAttribute('position',new THREE.BufferAttribute(Y,3));if(Q)G.setAttribute('normal',new THREE.BufferAttribute(Q,3));G.setIndex(m.geometry.index);for(const r of m.geometry.groups)G.addGroup(r.start,r.count,r.materialIndex);G.userData=m.geometry.userData;C.set(key,G);}m.geometry=G;});
 const y=n=>seen.get(g.getObjectByName(n)).N.elements[13],t=y('thighL'),s=y('shinL'),f=y('footL');Object.assign(CHR.LEG,{t,a:t-s,b:s-f});};return R;})();
'''
R("const start=async()=>{B15TT=",JS+"const start=async()=>{B15TT=")
R("g.scale.setScalar(B15S);g.updateMatrixWorld(true);{/* 2026-12-21 다리를","if(window.__RTO)window.__RTO.fit(g);g.scale.setScalar(B15S);g.updateMatrixWorld(true);{/* 2026-12-21 다리를")
UI='''pn.append(el('h1','','2.0등신 몸 비율'));{pn.appendChild(el('h2','','비율 (키는 모두 같다)'));seg([['1.8 지금',''],['가 늘리기만','a'],['나 다리 길게','b'],['다 더 길고 가늘게','c']],0,q=>{window.__RTO.m=q[1];dress();},pn,'c');}
'''
R("pn.textContent='';const nt=",'pn.textContent=\'\';'+UI+'const nt=')
R("el('h1','','동작 보기')","el('h2','','')")
R("const N0=L.length,HL=[","{const KP=['가만히','걷기','달리기','인사','꾸벅','만세','춤','박수','으쓱'],M=KP.map(k=>L.find(q=>q[0]===k)).filter(Boolean);L.length=0;L.push(...M);}const N0=L.length,HL=window.__RT?[]:[")
R("['물놀이',N0,N0+7],['마이홈',N0+7,L.length]];","];")
R("pick('바지',B.map(k=>[k,k])","pick('바지',(B=>{for(let i=B.length-1;i>=0;i--)if(/스커트/.test(B[i]))B.splice(i,1);return B;})(B).map(k=>[k,k])")  # 치마 흔들림은 높이 숫자를 따로 써서 시안에선 뺀다
R('window.__CV="act"','window.__CV="act";window.__RT=1')
s=s.replace("['전신',1,.5]","['전신',1.16,.54]")
R("['윗몸',.55,.56]","['목',.24,.47],['윗몸',.55,.56]")
import re;D=os.path.dirname(os.path.abspath(f));m=re.search(r'(<script type="application/json" id="chr">)(.*?)(</script>)',s,re.S);h=len(m[2])//2
for i,t in enumerate((m[2][:h],m[2][h:])):open(D+f'/chr{i+1}.txt','w',encoding='utf-8').write(t)
s=s[:m.start(2)]+s[m.end(2):];R('<script type="module">','''<script type="module">document.getElementById('chr').textContent=(await Promise.all(['chr1.txt','chr2.txt'].map(u=>fetch(u).then(r=>r.text())))).join('');\n''')
open(f,'w',encoding='utf-8').write(s);print({k:os.path.getsize(D+'/'+k)//1000 for k in(os.path.basename(f),'chr1.txt','chr2.txt')},'KB')
