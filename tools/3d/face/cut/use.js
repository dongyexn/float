/* 화면·표정·모음에서 쓰는 조각 목록 → use.json (node use.js, pack.py가 읽는다) */
const fs=require('fs');global.window={};global.document={getElementById:()=>({textContent:fs.readFileSync(__dirname+'/'+(process.argv[2]||'parts.json'),'utf8')})};
eval(fs.readFileSync(__dirname+'/parts.js','utf8'));const {P,PICK,FACES,FACE,FX}=window.FP,U=new Set(),add=(k,L)=>{for(const t of L)if(P[k]&&P[k][t])U.add(k+t);},E=['eL','eR'],B=['bL','bR'],K=['kL','kR','kW'];
for(const k of PICK.e)add(k,E);for(const k of PICK.b)add(k,B);for(const k of PICK.m)add(k,['m']);for(const k of PICK.k)add(k,K);/* 눈물(w)은 그림 조각이 없다 */
for(const k of FACES){const f=FACE(k);add(f.e,E);add(f.b,B);add(f.m,['m']);if(f.k)add(f.k,K);}
for(const x of Object.values(FX)){for(const q of [x.e,x.e2,x.R,x.R2])if(q)add(q,E);if(x.m)add(x.m,['m']);if(typeof x.k==='string')add(x.k,K);if(x.k)add('M46',K);}
/* 눈썹이 원래 눈과 떨어진 만큼을 재는 데 제 눈이 있어야 한다 */for(const k of new Set([...PICK.b,...FACES.map(k=>FACE(k).b)]))add(k,E);add('U23',E);
fs.writeFileSync(__dirname+'/use.json',JSON.stringify([...U]));console.log('쓰는 조각',U.size);
