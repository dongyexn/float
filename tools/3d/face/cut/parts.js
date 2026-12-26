/* 원본 그림에서 오린 부위(parts.json)로 얼굴 한 장을 짠다. 자리는 1024×768, 그림은 고치지 않고 옮기기·돌리기·키우기만 한다
   얼굴 f = {e 눈, b 눈썹, m 입, k 홍조, x 꾸밈(지금은 쓰지 않음), t:{e|b|m|k|x:{x 안쪽+, y 아래+, s, r 안쪽 끝이 내려감+}}} — 값은 모두 원본 얼굴 번호 */
(R=>{const P=JSON.parse(document.getElementById('fp-parts').textContent),IM=new Map(),ALL=Object.keys(P),hasE=k=>P[k]&&P[k].eL,D=['L','R'];
const img=(k,t)=>{const id=k+t;let q=IM.get(id);if(q)return q;const e=P[k]&&P[k][t];if(!e)return null;const i=new Image();i.src='data:image/webp;base64,'+e[4];q=i.decode().then(()=>i,()=>i);IM.set(id,q);return q;};
const TEAR=['F17','F19','F31','F35','F40','U14'],WINK=['M46','F16','F21'],GAG=['F27','F36','F15','F23','F28','F29','M18','U02','U04','U06','U08','U09','U10','U11','U12','U18','U19','U20','U22','U23','U24'];
const FACES=ALL.filter(k=>/^[MFU]\d\d$/.test(k)&&hasE(k));
const PICK={e:[...ALL.filter(k=>hasE(k)&&!TEAR.includes(k)&&!WINK.includes(k)&&!GAG.includes(k)&&!/[cs]$/.test(k)&&k!=='U03'),'U03'],b:['M47','M36','M44','M23','M12','M02','U01','F40','U04','U14','U19','F27','F26','M13','U20','F22','F14','F07','F41','U17','F33','F20','U06','F29','M25','F23','F28','M34','F34','F25','F15','F12','F13','F39','F06','F43','U11','U23','U07','U08','U10','U24','U02','U03','F17','U12','F24','F37','M24','M18','M26','M42','M28','M40','M04','M43','F42','M48','M39','F18','M46','M45','M01','M19','M38'],
 m:['M44','F33','F14','F20','F42','M45','F43','F07','M43','M48','M39','M09','M23','F26','U23','M02','M28','M19','M04','F40','F24','M13','F31','F29','F17','M25','F39','M36','M42','M38','F16','M46'],
 k:['F07','M46','U11','F39','F41','U23','U19']};
/* 원본 얼굴 그대로 */
/* 볼이 얼굴을 가로지르던 원본은 U19 하나로 */const WIDE=['M13','F26','F27','F31','F35','F37','U10'];/* 사용자가 솎아낸 조각(2026-12-26)은 모음에서도 가장 닮은 남은 조각으로 */const SW={'b':{'M30':'U04','F31':'F26','F35':'F26','U09':'U14','F19':'U14','F36':'F29','U18':'U12','M09':'M28','F16':'F18'},'m':{'F18':'F14','U03':'F07','U02':'F07','U01':'M09','F41':'F24','U18':'F17','F13':'F39','M34':'M25','M47':'M36','M26':'M42','M01':'M38','M24':'M38','M30':'M38','F21':'M38','U22':'F16','F25':'M36','F34':'M36','F12':'M36','F28':'M36','F06':'M36','F15':'M36','F23':'M36'}};const FACE=k=>{const f={e:k,b:SW.b[k]||k,m:SW.m[k]||k};if(P[k].kL||P[k].kW)f.k=k;else if(WIDE.includes(k))f.k='U19';if(k==='F28')f.k='U23';return f;};
/* 표정: 눈썹은 돌리고 옮기기만, 눈·입은 남긴 원본에서 가져온다. e2 = 속눈썹 있는 얼굴용 */
/* to = 눈썹 전체 기울기를 적어도 여기까지(+ 안쪽이 내려감). 둥근 눈썹도 화난 티가 나게 */const MAD={r:9,to:19,y:9},SAD={r:-9,to:-17,y:-5};
const FX={'기본':{},'미소':{m:'F33',b:{y:-4}},'웃음':{m:'M36',b:{y:-7}},'활짝':{e:'M46c',e2:'F28',m:'M36',b:{y:-9},k:1},'윙크':{R:'M46c',R2:'F28',m:'M38',b:{y:-6}},'씨익':{m:'M42'},'말하기':{m:'F39'},'뿌듯':{e:'M46c',e2:'F29',m:'F29',k:1,b:{y:-8}},
'화남':{m:'M19',b:MAD},'버럭':{m:'M37',b:{r:13,to:24,y:13}},'삐짐':{m:'F24',b:{r:6,to:12,y:6},k:1},'질색':{e:'U18',m:'F17',b:{r:11,y:8}},'슬픔':{m:'M13',b:SAD},'울음':{e:'U14',e2:'F35',m:'F35',b:{r:-12,to:-20,y:-6}},'울먹':{e2:'F40',m:'F31',b:SAD,k:1},
'놀람':{m:'M25',b:{y:-15}},'깜짝':{e:'U06',m:'U06',b:{y:-20}},'부끄러움':{m:'F26',b:{r:-9,y:-3},k:'U19'},'졸림':{e:'U08',m:'U08'},'쿨쿨':{e:'U23',m:'U11'},'시큰둥':{m:'M02',b:{y:7}},'능청':{m:'M09',b:{y:-3}},'꺅':{e:'U02',m:'M36',k:'U19',b:{y:-6}},'메롱':{e:'U22',m:'F16',b:{y:-6}},
'반함':{e:'U10',m:'U10',k:'U19',b:{y:-14}},'반짝':{e:'M44s',e2:'F15',m:'M36',b:{y:-10}},'어질':{e:'U04',m:'U04',b:SAD},'멍':{e:'U20',m:'U20',b:{y:-8}}};
const box=e=>[e[0]+e[2]/2,e[1]+e[3]/2],T0={};
/* 눈 윗선·눈썹 아랫선(16픽셀 칸)을 옮김까지 반영해 다시 센다 */
const line=(e,t,s,top)=>{const o=new Array(64).fill(-1),[cx,cy]=box(e),z=t.s||1,r=(t.r||0)*(s==='L'?1:-1)*Math.PI/180,c=Math.cos(r)*z,n=Math.sin(r)*z,dx=(t.x||0)*(s==='L'?1:-1),dy=t.y||0;e[5].forEach((v,i)=>{if(v<0)return;const X=i*16+8-cx,Y=v-cy,x=cx+X*c-Y*n+dx,y=cy+X*n+Y*c+dy,j=Math.floor(x/16);for(const q of [j,j+1])if(q>=0&&q<64&&(o[q]<0||(top?y<o[q]:y>o[q])))o[q]=y;});return o;};
/* 눈썹 기울기(도): 왼쪽 눈썹 아랫선을 곧은 선으로 본 값 */const tilt=k=>{const l=P[k].bL[5];let n=0,a=0,b=0,c=0,d=0;l.forEach((v,i)=>{if(v<0)return;const x=i*16;n++;a+=x;b+=v;c+=x*x;d+=x*v;});return Math.atan((n*d-a*b)/(n*c-a*a||1))*57.3;};
const gap=(E,B)=>{let g=1e9;for(let i=0;i<64;i++)if(E[i]>=0&&B[i]>=0)g=Math.min(g,E[i]-B[i]);return g;};
const plan=(f,ex='기본')=>{const X=FX[ex]||{},lash=f.e[0]==='F',t=f.t||{},L=[],add=(k,p,s,tr)=>{const e=P[k]&&P[k][p];if(e)L.push([k,p,e,tr||T0,s]);};
 const ek=s=>(s==='R'&&(lash&&X.R2||X.R))||(lash?X.e2||X.e:X.e)||f.e,kk=typeof X.k==='string'?X.k:f.k||(X.k?'M46':null);
 if(kk){const tr=kk===f.k?t.k:T0;if(P[kk].kW)add(kk,'kW','C',tr);for(const s of D)add(kk,'k'+s,s,tr);}
 for(const s of D)add(ek(s),'e'+s,s,t.e);
 if(f.b&&P[f.b]){const u=t.b||T0,xb=X.b||T0,dr=xb.to==null?xb.r||0:Math.sign(xb.r)*Math.min(30,Math.max(Math.abs(xb.r),Math.sign(xb.r)*(xb.to-tilt(f.b)))),tr={x:u.x||0,y:(u.y||0)+(xb.y||0),s:u.s||1,r:(u.r||0)+dr};let up=0;
  /* 눈썹이 눈을 파고들지 않게: 원본에서 떨어져 있던 만큼(최대 20)은 지킨다 */for(const s of D){const b=P[f.b]['b'+s],e=P[ek(s)]&&P[ek(s)]['e'+s],o=P[f.b]['e'+s]||P[f.b+'o']&&P[f.b+'o']['e'+s];if(!b||!e||!e[5])continue;const g0=o&&o[5]?gap(o[5],b[5]):8,w=Math.max(-14,Math.min(20,g0)),g=gap(line(e,t.e||T0,s,1),line(b,tr,s,0));if(g<1e8&&g<w)up=Math.min(up,g-w);}
  if((u.y||0)>0)up=Math.min(0,up+u.y);tr.y+=up;for(const s of D)add(f.b,'b'+s,s,tr);}
 const mk=X.m||f.m;add(mk,'m','C',t.m);return L;};
const paint=async(c,f,ex,Z)=>{const L=plan(f,ex),I=await Promise.all(L.map(q=>img(q[0],q[1])));c.imageSmoothingEnabled=true;c.imageSmoothingQuality='high';L.forEach(([k,p,e,t,s],i)=>{const [cx,cy]=box(e),m=s==='R'?-1:1;c.save();c.scale(Z,Z);c.translate(cx+(t.x||0)*(s==='C'?1:m),cy+(t.y||0));c.rotate((t.r||0)*m*Math.PI/180);c.scale(t.s||1,t.s||1);c.drawImage(I[i],-e[2]/2,-e[3]/2,e[2],e[3]);c.restore();});};
/* 게임 텍스처(원본과 같은 512×384). 투명한 곳엔 가까운 색을 깔아 줄였을 때 테두리가 어두워지지 않게 */
const W=512,H=384,mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c.getContext('2d',{willReadFrequently:true});};
const tex=async(f,ex)=>{const c=mk(W,H);await paint(c,f,ex,.5);const A=c.getImageData(0,0,W,H).data,S=[[128,96],[32,24],[4,3]].map(([w,h])=>{const q=mk(w,h);q.imageSmoothingQuality='high';q.drawImage(c.canvas,0,0,w,h);return [w,h,q.getImageData(0,0,w,h).data];}),O=new Uint8Array(W*H*4);for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=(y*W+x)*4,z=((H-1-y)*W+x)*4;let r=150,g=112,b=98;if(A[i+3]>8){r=A[i];g=A[i+1];b=A[i+2];}else for(const [w,h,q] of S){const j=((y*h/H|0)*w+(x*w/W|0))*4;if(q[j+3]>6){r=q[j];g=q[j+1];b=q[j+2];break;}}O[z]=r;O[z+1]=g;O[z+2]=b;O[z+3]=A[i+3];}return O;};
R.FP={P,PICK,FACES,FACE,FX,TEAR,WINK,GAG,plan,paint,tex,W,H,mk,box};})(window);
