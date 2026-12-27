/* 프리셋과 표정이 고를 수 있는 파츠만 쓰는지, 조각이 다 실려 있는지: node chk.js */
const fs=require('fs');global.window={};global.document={getElementById:()=>({textContent:fs.readFileSync(__dirname+'/parts.json','utf8')})};eval(fs.readFileSync(__dirname+'/parts.js','utf8'));
const {P,PICK,FACES,FACE,FX}=window.FP,bad=[],T={e:['eL','eR'],b:['bL','bR'],m:['m']},has=(t,k)=>t==='w'?PICK.w.includes(k):t==='k'?P[k]&&(P[k].kW||P[k].kL&&P[k].kR):P[k]&&T[t].every(p=>P[k][p]),S={};
const see=(w,t,k)=>{if(!PICK[t].includes(k))bad.push([w,t,k,'목록에 없음']);if(!has(t,k))bad.push([w,t,k,'조각 없음']);};
for(const t in PICK)for(const k of PICK[t])see('PICK',t,k);for(const n of FACES){const f=FACE(n);for(const t in f)see(n,t,f[t]);const j=JSON.stringify(f);if(S[j])bad.push([n,S[j],'똑같은 프리셋']);S[j]=n;}
for(const [n,x] of Object.entries(FX)){for(const q of ['e','e2','R','R2'])if(x[q])see(n,'e',x[q]);if(x.m)see(n,'m',x.m);if(typeof x.k==='string')see(n,'k',x.k);if(x.w)see(n,'w',x.w);}
for(const k in P)for(const s of ['eL','eR'])if(P[k][s]&&(P[k][s][6]||[]).length!==9)bad.push([k,s,'눈꺼풀 선 없음']);
for(const k of PICK.e)if(!window.FP.SHUT.includes(k)&&!P[k].iL&&!['U03','U20','U04','U10'].includes(k))bad.push([k,'눈동자가 따로 없어 시선이 안 움직임']);
console.log('프리셋',FACES.length,'파츠',Object.fromEntries(Object.entries(PICK).map(([k,v])=>[k,v.length])),bad.length?bad:'모두 파츠 조합');process.exitCode=bad.length?1:0;
