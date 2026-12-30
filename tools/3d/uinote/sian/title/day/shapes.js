// 생김새 그림 1단계: node ../../../sian/title/day/shapes.js 를 tools/3d에서 돌리면 /tmp/w/shp.json
const fs=require('fs');const G=new Function('b64e',fs.readFileSync('gen.js','utf8')+';return {genIsland,GSHAPES};')(a=>a);
const g=G.genIsland('city','round',7,64,43);console.error(Object.entries(g).map(([k,v])=>k+':'+(v&&v.length||typeof v)).join(' '));
const o={};for(const s of G.GSHAPES.map(x=>x[0]))o[s]=[7,3,12].map(n=>{const g=G.genIsland('city',s,n,64,43),N=g.N,t=g.terr,c=g.ocean;return {N,L:Array.from({length:N*N},(_,i)=>c[i]?0:t[i]===g.TWA?2:1),h:[...new Set(t)].join()}});
fs.writeFileSync('/tmp/w/shp.json',JSON.stringify(o));console.error(Object.keys(o).join(),o.round[0].h);
