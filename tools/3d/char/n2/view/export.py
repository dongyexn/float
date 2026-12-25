import sys,json,subprocess;sys.path.insert(0,'/tmp')
from z import *
S=open('/tmp/s3.py').read();exec(S[S.index('walk='):S.index('def m()')])
def body(expr):return "const Y=(n,a,y)=>{};"+expr
poses=[]
for i in range(13):a=round(-.1+1.5*i/12,4);poses.append("Z('upper_armL',%s,0);Z('upper_armR',-(%s),0);"%(a,a))
import math
for i in range(24):poses.append(walk%(round(i*2*math.pi/24,4),'false'))
poses.append("Q.b15Sit(o);")
for k in(-1,-.5,0,.5,1):poses.append(wave%('(%s)'%k))
G="const B=(a,T)=>{const u=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);let s='';for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode.apply(null,u.subarray(i,i+8192));return btoa(s);};const X=m=>{const g=m.geometry,A=g.attributes,n=A.position.count,ix=g.index.array,use=new Int32Array(n).fill(-1);let c=0;const I=new Uint32Array(ix.length);for(let i=0;i<ix.length;i++){let v=ix[i];if(use[v]<0)use[v]=c++;I[i]=use[v];}const P=new Float32Array(c*3),N=new Float32Array(c*3),J=new Uint8Array(c*4),W=new Float32Array(c*4);for(let v=0;v<n;v++){const k=use[v];if(k<0)continue;for(let q=0;q<3;q++){P[k*3+q]=A.position.getComponent(v,q);N[k*3+q]=A.normal.getComponent(v,q);}for(let q=0;q<4;q++){J[k*4+q]=A.skinIndex.getComponent(v,q);W[k*4+q]=A.skinWeight.getComponent(v,q);}}return{p:B(P),n:B(N),i:B(I),j:B(J),w:B(W)};};"
fx=lambda e,bt,i:"(T,Z,o,Q)=>{%s;o.g.updateMatrixWorld(true);%s const E=window.__EX;let sk;o.g.traverse(m=>{if(m.name==='chrBody')sk=m;});const inv=o.g.matrixWorld.clone().invert(),M=[];sk.skeleton.bones.forEach((b,k)=>{const q=inv.clone().multiply(b.matrixWorld).multiply(sk.skeleton.boneInverses[k]);M.push(...q.elements.map(v=>+v.toFixed(5)));});E['%s'].m.push(M);if(%d===0){const C=__dbg.CHR;if('%s'===''){E.g0=sk.geometry;E[''].b=X(sk);o.g.traverse(m=>{if(m.name==='chrCloth'){E.c0=m.geometry;E[''].c=X(m);}});}else{E.fem.b=X({geometry:C._.btG(E.g0,'fem')});E.fem.c=X({geometry:C._.btG(E.c0,'fem')});}}}"%(e,G,bt,i,bt)
steps=[["eval","(window.__EX={'':{m:[]},fem:{m:[]}},1)"]]
for bt in('','fem'):
    for i,e in enumerate(poses):steps.append(["eval","(__dbg.chShot(Object.assign({},%s,{px:32})),1)"%Z('없음','없음','false',ry=0,fx=fx(e,bt,i),x="z.bt='%s';"%bt)])
steps.append(["save","'data:x;base64,'+btoa(JSON.stringify({m:__EX[''],f:__EX.fem}))","/tmp/bodyex.json"])
json.dump(steps,open('/tmp/ex.json','w'));r=subprocess.run(['python3','/home/claude/dongyexn/float/tools/3d/tcli.py','@/tmp/ex.json'],capture_output=True,text=True).stdout;print(r[-300:],r.count('EXC'),r[r.find('EXC'):][:300])
d=json.load(open('/tmp/bodyex.json'))
for k,v in d.items():print(k,len(v['m']),len(v['m'][0]),{a:len(b) for a,b in v['b'].items()},len(v.get('c',{}).get('p','')))
