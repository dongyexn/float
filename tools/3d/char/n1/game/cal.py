import re,json,subprocess
js=r"""(()=>{const T=__dbg.T3();const out=[];for(const run of [false,true])for(let i=0;i<16;i++){const ph=i*.3927;let r;
const o0=__dbg.chShot({obj:1,hr:3,bot:'슬랙스'});let L=0;
__dbg.chShot({hr:3,px:8,bot:'슬랙스',fx:(A,Z,o,Q)=>{L=Q.b15Gait(o,ph,1,run,false);o.g.updateMatrixWorld(true);const s=o.g.scale.y,v=new T.Vector3();r={run,i,L,s};let mn=9;const per={};
 o.g.traverse(m=>{if(!m.isSkinnedMesh||!m.visible||!m.geometry)return;const P=m.geometry.attributes.position;if(P.count>60000)return;let lo=9,at=null;for(let k=0;k<P.count;k+=1){v.fromBufferAttribute(P,k);if(v.y>.12&&P.count>10)continue;const bx=v.x,bz=v.z,by=v.y;m.applyBoneTransform(k,v);v.applyMatrix4(m.matrixWorld);if(v.y<lo){lo=v.y;at=[+bx.toFixed(3),+by.toFixed(3),+bz.toFixed(3)];}}if(lo<9)per[m.name+P.count]=[+(lo/s).toFixed(4),at];mn=Math.min(mn,lo);});r.mn=+(mn/s).toFixed(4);r.per=undefined;r.k=['L','R'].map(q=>['thigh','shin','foot'].map(n=>{const e=o.B[n+q].b.matrixWorld.elements;return[+(e[13]/s).toFixed(4),+(e[14]/s).toFixed(4)]}));}});out.push(r);}return out.map(x=>(x.run?'R':'W')+x.i+':'+(x.L*1000).toFixed(0)+'/'+((x.mn+x.L)*1000).toFixed(0)).join(' ');})()"""
json.dump([["eval",js]],open('/tmp/cal.json','w'))
r=subprocess.run(['python3','/home/claude/float/tools/3d/tcli.py','@/tmp/cal.json'],capture_output=True,text=True).stdout
print(r)
