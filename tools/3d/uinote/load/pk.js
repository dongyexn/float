/* 떼어 둔 큰 자료 받기(pages.py가 만든 pk/): 이름이 내용 지문이라 폰에 남은 것(Cache 'float-pk')은 묻지 않고 쓴다. 다 받으면 이번 판에 없는 옛 조각을 치운다.
   조각을 못 받으면(그 사이 새 판이 나와 옛 이름이 사라짐) 페이지를 새로 받아 한 번만 다시 연다 */
{const L=@LIST@,LZ=@LAZY@,/* 펫: 품종마다 필요할 때 */all=Object.values(L).flat(),sum=all.reduce((a,x)=>a+x[1],0);let got=0;const up=n=>{got+=n;window.__LD&&__LD.dl(Math.min(1,got/sum));};
const box=self.caches?caches.open('float-pk').catch(()=>null):Promise.resolve(null),url=h=>'pk/'+h+'.bin',ST=window.__PKS={net:0,hit:0};
const un=b=>new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).text();
const net=async([h,z],c)=>{const r=await fetch(url(h));if(!r.ok)throw Error('pk '+r.status+' '+h);const R=r.body.getReader(),P=[];let n=0;for(;;){const {done,value}=await R.read();if(done)break;P.push(value);n+=value.length;up(value.length);}
 const b=await new Blob(P).arrayBuffer(),t=await un(b);ST.net+=n;if(c)c.put(url(h),new Response(b,{headers:{'content-type':'application/octet-stream'}})).catch(()=>{});return t;};
const one=async x=>{const c=await box;if(c)try{const m=await c.match(url(x[0]));if(m){const t=await un(await m.arrayBuffer());ST.hit+=x[1];up(x[1]);return t;}}catch(e){c.delete(url(x[0])).catch(()=>{});}/* 상한 조각은 버리고 다시 받는다 */
 try{return await net(x,c);}catch(e){await new Promise(z=>setTimeout(z,800));return net(x,c);}};
window.__PKP=n=>LZ[n]?one(LZ[n]):Promise.reject(Error('pet '+n));
const job=Promise.all(Object.entries(L).map(async([k,v])=>[k,(await Promise.all(v.map(one))).join('')]));job.catch(()=>{});
window.__PK=async()=>{let R;try{R=await job;}catch(e){const K='isle3d-pkr';let t=0;try{t=+sessionStorage.getItem(K)||0;sessionStorage.setItem(K,String(Date.now()));}catch(_){}
  if(navigator.onLine!==false&&Date.now()-t>60000){await fetch(location.pathname,{cache:'reload'}).catch(()=>{});location.reload();await new Promise(()=>{});}
  window.__LD&&__LD.bad&&__LD.bad();throw e;}
 for(const x of R){document.getElementById(x[0]).textContent=x[1];x[1]='';}/* 원본 글은 바로 놓는다(약 40MB) */const s=document.createElement('script');s.textContent=document.getElementById('fp-code').textContent;document.head.append(s);s.remove();
 const c=await box;if(c){const keep=new Set([...all,...Object.values(LZ)].map(x=>x[0]));c.keys().then(q=>{for(const r of q){const h=/pk\/(\w+)\.bin/.exec(r.url);if(h&&!keep.has(h[1]))c.delete(r);}}).catch(()=>{});}};}
