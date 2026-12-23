/* 도로망 규칙 검사(생성 규칙 14판부터): 막다른 길(tips) 0, 길 덩어리 하나(multi 0), 두 단 넘는 턱(cliff) 0 이어야 한다.
   node tools/3d/roadcheck.js [판=18] [full] [보여 줄 줄 수|q] — full: 6종류×11모양×2씨앗×2크기(약 3분) */
const fs=require('fs'),path=require('path');const src=fs.readFileSync(path.join(__dirname,'gen.js'),'utf8');
const b64e=a=>a;const G=new Function('b64e',src+';return {genIsland,GTYPES,GSHAPES};')(b64e);
const ver=+process.argv[2]||18,full=process.argv[3]==='full';
const metr=(g)=>{const N=g.N,K=g.kind,isR=i=>K[i]===1,D4=[[1,0],[-1,0],[0,1],[0,-1]];let n=0,tips=0,iso=0;const lab=new Int32Array(N*N).fill(-1),cs=[];
 for(let i=0;i<N*N;i++){if(!isR(i))continue;n++;const x=i%N,y=(i/N)|0;let d=0;for(const [dx,dy] of D4){const xx=x+dx,yy=y+dy;if(xx>=0&&yy>=0&&xx<N&&yy<N&&isR(yy*N+xx))d++;}if(d===1)tips++;if(d===0)iso++;
  if(lab[i]<0){const q=[i];lab[i]=cs.length;for(let h=0;h<q.length;h++){const j=q[h],a=j%N,b=(j/N)|0;for(const [dx,dy] of D4){const xx=a+dx,yy=b+dy;if(xx<0||yy<0||xx>=N||yy>=N)continue;const k=yy*N+xx;if(isR(k)&&lab[k]<0){lab[k]=cs.length;q.push(k);}}}cs.push(q.length);}}
 /* 높이 차 2단 이상 이웃 도로(못 지나감) */let cliff=0;for(let i=0;i<N*N;i++){if(!isR(i))continue;const x=i%N,y=(i/N)|0;for(const [dx,dy] of [[1,0],[0,1]]){const xx=x+dx,yy=y+dy;if(xx<N&&yy<N&&isR(yy*N+xx)&&Math.abs(g.LVL[i]-g.LVL[yy*N+xx])>1)cliff++;}}
 /* 2×2 도로 덩어리 */let blob=0;for(let y=0;y<N-1;y++)for(let x=0;x<N-1;x++)if(isR(y*N+x)&&isR(y*N+x+1)&&isR((y+1)*N+x)&&isR((y+1)*N+x+1))blob++;
 return {n,tips,iso,comp:cs.length,cs:cs.sort((a,b)=>b-a).slice(0,5),cliff,blob,big:g.big.filter(Boolean).length};};
const T=full?['city','port','resort','ind','farm','forest']:['city','ind','farm'],SH=full?['round','oval','long','twin','crescent','archi','sea','chain','triple','peninsula','atoll']:['round','twin','archi'],SD=full?[777,31]:[777,4242],SZ=process.env.SZ?process.env.SZ.split(",").map(Number):full?[96,160]:[96,160];
const tot={isl:0,tips:0,multi:0,cliff:0,blob:0,n:0,big:0},bad=[];const t0=Date.now();
for(const t of T)for(const s of SH)for(const sd of SD)for(const z of SZ){let g;try{g=G.genIsland(t,s,sd,z,ver);}catch(e){bad.push([t,s,sd,z,'ERR '+e.message]);continue;}const m=metr(g);tot.isl++;tot.tips+=m.tips+m.iso;tot.n+=m.n;tot.cliff+=m.cliff;tot.blob+=m.blob;tot.big+=m.big;if(m.comp>1)tot.multi++;if(m.tips||m.iso||m.comp>1||m.cliff)bad.push([t,s,sd,z,m.tips,m.iso,m.comp,m.cs.join('/'),m.cliff]);}
console.log(JSON.stringify(tot),'ms',Date.now()-t0);if(process.argv[4]!=='q')for(const b of bad.slice(0,+process.argv[4]||30))console.log(b.join(' '));
