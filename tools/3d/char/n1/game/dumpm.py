"""팔 드는 각도마다 뼈 행렬(쉬는 자세 → 든 자세, 옷 좌표)을 뜬다 → tee/pose.npz"""
import json,subprocess,re,numpy as np
A=[0,.4,.8,1.2,1.6]
js=r"""(()=>{const T=__dbg.T3(),R=[];for(const a of %s){__dbg.chShot({hr:3,px:8,top:'반팔티',fx:(X,Z,o)=>{Z('upper_armL',a);Z('upper_armR',-a);o.g.updateMatrixWorld(true);let m=null;o.g.traverse(q=>{if(q.isSkinnedMesh&&q.name==='chrCloth'&&!m)m=q;});m.skeleton.update();m.updateMatrixWorld(true);const B=m.skeleton.boneMatrices,L=[];for(let i=0;i<m.skeleton.bones.length;i++){const M=new T.Matrix4().fromArray(B,i*16).multiply(m.bindMatrix).premultiply(m.bindMatrixInverse);L.push(M.elements.map(v=>+v.toFixed(6)));}R.push(L);}});}return 'data:,'+btoa(JSON.stringify(R));})()"""%A
json.dump([["save",js,"/tmp/pm.json"]],open('/tmp/pm_s.json','w'));print(subprocess.run(['python3','/home/claude/float/tools/3d/tcli.py','@/tmp/pm_s.json'],capture_output=True,text=True).stdout[-300:])
M=np.array(json.load(open('/tmp/pm.json'))).reshape(len(A),-1,4,4).transpose(0,1,3,2);print(M.shape,np.abs(M[0]-np.eye(4)).max());np.savez('/home/claude/new/tee/pose.npz',M=M,A=A)
