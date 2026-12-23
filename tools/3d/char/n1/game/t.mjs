import fs from 'fs';import{load}from'./load.mjs';
let s=fs.readFileSync('/home/claude/float/tools/3d/char/char.js','utf8').replace("return {n1:N1,n1Fix,pitFx:","return {pitFx,headW,n1W,n1Body,n1:N1,n1Fix,X1:");fs.writeFileSync('/tmp/cj.js',s);
const P=JSON.parse(fs.readFileSync('/home/claude/float/tools/3d/char/pack.json','utf8'));P.n1=JSON.parse(fs.readFileSync('/home/claude/float/tools/3d/char/n1game.json','utf8'));const js=JSON.stringify(P);document.getElementById=i=>i==='chr'?{textContent:js}:null;
const C=load('/tmp/cj.js');let t=performance.now(),T0=0;const lap=n=>{const u=performance.now();console.log(n,(u-t).toFixed(0));t=performance.now();};
const z='민소매/스키니진';const O=C.PK.outfits[z].m.map(m=>C.legSh(C.meshGeoC(m,'ch')));lap('옛 옷');const S=C.shoeGeo('ch');lap('옛 신발');C.bodyGeoQ(z+'|s');lap('옛 몸');C.n1Body(z+'|s');lap('새 몸');O.forEach(g=>{C.n1W(g);lap('옮김 '+g.attributes.position.count);});C.n1W(S,1);lap('신발 옮김');
