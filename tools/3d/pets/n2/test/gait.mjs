
import * as THREE from '/tmp/w/node_modules/three/build/three.module.js';import fs from 'fs';
for(const [t,f,j] of [['전','/tmp/w/petkit_v8.mjs','/tmp/w/p8.json'],['후','/home/claude/float/tools/3d/pets/n2/petkit.js','/home/claude/float/tools/3d/pets/n2/pets2.json']]){const {PETKIT,PETV2}=await import(f);const D=JSON.parse(fs.readFileSync(j));const K=PETKIT(THREE);
for(const n of['mix','golden','corgi','kshort','siam']){const p=K.make(D,n,0),S=D[n].scale,v=PETV2[n];let z=0,c=0,l=p.ph,mx=0,sl=0,L=p.r.Lf,hy=[],q=null;for(let k=0;k<900;k++){z+=v/60;p.tick(1/60,{x:0,y:0,z,hd:0,gy:()=>0});if(k>300){if(p.ph<l-.5)c++;mx=Math.max(mx,p.F[0].l);hy.push(p.B[2].position.y);const f=p.F[0];if(q&&f.st===1&&q[1]===1)sl=Math.max(sl,Math.abs(f.z-q[0]));q=[f.z,f.st];}l=p.ph;}
console.log(t,n,'초당 걸음',(c/10).toFixed(1),'보폭/다리',(v*10/c/S/L).toFixed(2),'앞발 높이/다리',(mx/L).toFixed(2),'머리 위아래',((Math.max(...hy)-Math.min(...hy))).toFixed(3),'디딘 발 미끄럼',(sl/S).toFixed(4));}}
