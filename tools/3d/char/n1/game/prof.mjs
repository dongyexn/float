import fs from 'fs';import{load,G}from'./load.mjs';
let s=fs.readFileSync('/home/claude/float/tools/3d/char/char.js','utf8').replace("return {n1:N1,n1Fix,pitFx:","return {pitFx,headW,n1W,n1Body,n1:N1,n1Fix,X1:");fs.writeFileSync('/tmp/cj.js',s);
const P=JSON.parse(fs.readFileSync('/home/claude/float/tools/3d/char/pack.json','utf8'));P.n1=JSON.parse(fs.readFileSync('/home/claude/float/tools/3d/char/n1game.json','utf8'));const js=JSON.stringify(P);document.getElementById=i=>i==='chr'?{textContent:js}:null;
const C=load('/tmp/cj.js'),o={};
for(const z of Object.keys(C.PK.outfits))for(const m of C.PK.outfits[z].m)if(!o[m]){const g=C.legSh(C.meshGeoC(m,'sn'));o[m]={a:G(g),b:G(C.n1W(g))};}
o.body={b:G(C.n1Body('없음/없음'))};fs.writeFileSync('/tmp/prof.json',JSON.stringify(o));console.log(Object.keys(o));
