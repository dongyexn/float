/* 나무 시안 4차(2026-12-24 밤, 텍스처): 쁘띠 플래닛 화면을 확대해 보고 '짓는 방식'만 따름(모양·텍스처를 옮기지 않음).
   수관 = 또렷한 둥근 송이 여럿. 송이 = 둥글고 도톰한 잎을 위에서 아래로 줄 맞춰 겹침. 잎 밑동(윗줄에 가린 곳)과 송이 사이는 짙은 그늘.
   전나무 = 치맛단처럼 벌어지는 층, 층마다 손가락 모양 큰 잎 두 줄. 줄기 = 짧고 굵고 밑동이 불룩 */
export default function(THREE,mergeGeometries,RoundedBoxGeometry){
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),C=h=>new THREE.Color(h),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=(a,b,x)=>{const t=cl((x-a)/(b-a));return t*t*(3-2*t);};
const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};
const P=a=>a.map(C),ramp=(p,t)=>{t=cl(t)*(p.length-1);const i=Math.min(p.length-2,Math.floor(t));return p[i].clone().lerp(p[i+1],t-i);},TAU=6.28318;
class Bd{constructor(){this.p=[];this.n=[];this.c=[];this.u=[];}
 v(p,n,c,t){this.u.push(t?t[0]:.5,t?t[1]:.62);this.p.push(p.x,p.y,p.z);this.n.push(n.x,n.y,n.z);this.c.push(c.r,c.g,c.b);}
 tri(a,b,c){const N=V().crossVectors(b[0].clone().sub(a[0]),c[0].clone().sub(a[0])),d=N.dot(a[1])+N.dot(b[1])+N.dot(c[1]);for(const q of d>=0?[a,b,c]:[a,c,b])this.v(...q);}
 quad(a,b,c,d){this.tri(a,b,c);this.tri(a,c,d);}
 geo(){const g=new THREE.BufferGeometry();for(const [k,a] of [['position',this.p],['normal',this.n],['color',this.c]])g.setAttribute(k,new THREE.Float32BufferAttribute(a,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(this.u,2));return g;}}
const WHT=C('#ffffff');
/* ── 그림(그 자리에서 계산) ── 밝기만 담는다. 색은 꼭짓점이 준다 */
const dip=(c,k,d)=>{const a=d.clone().lerp(c,cl(k));if(k>1)a.multiplyScalar(k);return a;};
const h2=(x,y)=>{const v=Math.sin(x*127.1+y*311.7)*43758.5453;return v-Math.floor(v);},vn=(x,y)=>{const X=Math.floor(x),Y=Math.floor(y),a=x-X,b=y-Y,u=a*a*(3-2*a),w=b*b*(3-2*b);return (h2(X,Y)*(1-u)+h2(X+1,Y)*u)*(1-w)+(h2(X,Y+1)*(1-u)+h2(X+1,Y+1)*u)*w;};
const mkT=(n,f,rep)=>{const D=new Uint8Array(n*n*4),H=new Float32Array(n*n);for(let y=0;y<n;y++)for(let x=0;x<n;x++){const [l,a,h]=f((x+.5)/n,(y+.5)/n),i=y*n+x;H[i]=h;const L=Array.isArray(l)?l:[l,l,l];for(let k=0;k<3;k++)D[i*4+k]=Math.max(0,Math.min(255,L[k]*255));D[i*4+3]=cl(a)*255;}
 const M=new Uint8Array(n*n*4),g=(x,y)=>H[(rep?(y+n)%n:cl(y,0,n-1))*n+(rep?(x+n)%n:cl(x,0,n-1))];for(let y=0;y<n;y++)for(let x=0;x<n;x++){const dx=(g(x+1,y)-g(x-1,y))*n*.5,dy=(g(x,y+1)-g(x,y-1))*n*.5,l=Math.hypot(dx,dy,1),i=(y*n+x)*4;M[i]=(-dx/l*.5+.5)*255;M[i+1]=(-dy/l*.5+.5)*255;M[i+2]=(1/l*.5+.5)*255;M[i+3]=255;}
 const mk=(d,srgb)=>{const t=new THREE.DataTexture(d,n,n,THREE.RGBAFormat);t.colorSpace=srgb?THREE.SRGBColorSpace:THREE.NoColorSpace;t.generateMipmaps=true;t.minFilter=THREE.LinearMipmapLinearFilter;t.magFilter=THREE.LinearFilter;t.anisotropy=8;if(rep)t.wrapS=t.wrapT=THREE.RepeatWrapping;t.needsUpdate=true;return t;};return [mk(D,1),mk(M,0)];};
/* 잎 하나의 살: t 밑동→끝, s 가로(-1..1), e 가장자리까지 */
const flesh=(t,s,e,x,y,vq=1)=>{const rib=Math.exp(-Math.pow(s/.055,2))*sm(1.0,.55,t)*(vq?1:.35),v=Math.abs(((t*5.2-Math.abs(s)*.95)%1+1)%1-.5),vein=sm(.10,0,v)*sm(.95,.55,Math.abs(s))*sm(.10,.25,Math.abs(s))*sm(.98,.7,t)*vq,edge=sm(.16,.02,e)*sm(.25,.65,t),brush=vn(x*7+3,y*22)*.6+vn(x*19,y*46+9)*.4-.5;
 return [.80+.13*sm(.10,.75,t)+.05*(1-s*s)+.085*edge-.075*rib-.030*vein+.075*brush,.050*Math.sqrt(Math.max(0,1-s*s*.96))-.010*rib-.004*vein+.010*sm(.0,.12,e)];};
const prof=(t,b=.50,m=.62)=>{/* 둥근 잎 반폭 0..1 */if(t<0||t>1)return 0;return t<m?b+(1-b)*Math.sin(t/m*1.5708):Math.pow(Math.max(0,1-Math.pow((t-m)/(1-m),2.2)),.5);};
/* 둥근 잎 한 장. 끝에 아주 얕은 골 */
const LEAF=mkT(256,(u,v)=>{const x=(u-.5)*2/.97,t=v/.975,w=prof(t,.56,.58),e=w-Math.abs(x),s=w>.02?cl(x/w,-1,1):0,[l,h]=flesh(cl(t),s,Math.max(0,Math.min(e,(1-t)*1.6)),u,v);return [l,.5+e*22,h];});
/* 전나무 손: 다섯 손가락. 가운데가 위. 아래 손가락엔 위 손가락 그림자 */
const HAND=mkT(384,(u,v)=>{const X=(u-.5)*2,Y=v;let L=.55,A=-1,H=0,sh=1;const F=[[-.95,.76,.235],[.95,.76,.235],[-.50,.92,.255],[.50,.92,.255],[0,1.0,.275]];for(const [a,len,wd] of F){const ox=a*.16,ang=a*.66,cx=X*.62-ox*.5,ca=Math.cos(ang),sa=Math.sin(ang),yy=(cx*sa+Y*ca)/(len*.98),xx=(cx*ca-Y*sa)/(wd*.60),w=prof(yy,.60,.70),e=w-Math.abs(xx);
  if(yy>-.05&&yy<1.12&&e<0&&e>-.42&&A>0)L*=1-.46*sm(-.42,0,e)*sm(1.12,.9,yy);if(e>-.06&&w>0){const s=cl(xx/Math.max(w,.02),-1,1),[l,h]=flesh(cl(yy),s,Math.max(0,Math.min(e,(1-yy)*2)),u*1.7+a,v,0);const k=sm(-.05,.02,e);L=L*(1-k)+l*k;H=H*(1-k)+(h*1.3+(a?0:.02))*k;A=Math.max(A,e*wd);}}return [L,.5+A*46,H];});
/* 껍질: 세로로 흐르는 굵은 결, 결 사이 짙은 홈, 홈 옆 밝은 턱 */
const BARK=mkT(512,(u,v)=>{const T=6.28318,w=.22*Math.sin(T*(v*1+.1))+.12*Math.sin(T*(v*3+u*2))+.07*Math.sin(T*(v*2-u*3)),q=(u*9+w)%1,c=Math.abs(((q+1)%1)-.5)*2,id=Math.floor(u*9+w+9)%9,ln=vn(id*3.1+2,v*5+id)*1,gv=sm(.16,.0,1-c)*sm(.30,.55,ln),lip=sm(.42,.22,1-c)*sm(.12,.2,1-c)*sm(.30,.55,ln),n=vn(u*46,v*9)*.5+vn(u*90,v*20+4)*.5-.5;return [.86-.34*gv+.10*lip+.10*n+.05*Math.sin(id*2.4),1,.020*(1-gv)+.006*lip+.004*n];},1);
/* 잔디: 짧은 풀잎이 겹친 결 */
const BL=[];{const r=rng(77);for(let i=0;i<1500;i++)BL.push([r(),r(),.030+r()*.030,.006+r()*.005,(r()-.5)*.9,r()]);}
const GRASS=(()=>{const n=512,L=new Float32Array(n*n).fill(.90),Hh=new Float32Array(n*n);for(const [x,y,l,w,a,b] of BL){const S=Math.ceil(l*n*1.1),ca=Math.cos(a),sa=Math.sin(a);for(let j=-S;j<=S;j++)for(let i=-S;i<=S;i++){const X=i/n,Y=j/n,t=(X*sa+Y*ca)/l,s=(X*ca-Y*sa)/w;if(t<0||t>1)continue;const ww=(1-t)*.9+.1;if(Math.abs(s)>ww)continue;const q=((((y*n|0)+j)%n+n)%n)*n+((((x*n|0)+i)%n+n)%n),k=.55*sm(1,.55,Math.abs(s)/ww);L[q]=L[q]*(1-k)+(.80+.22*t+.06*b)*k;Hh[q]=.004*t*(1-Math.abs(s)/ww);}}return mkT(n,(u,v)=>{const i=((v*n)|0)*n+((u*n)|0);return [L[i]*(.97+.06*vn(u*5,v*5)),1,Hh[i]];},1);})();
/* ── 재질 ── 잎은 테두리 빛과 비치는 빛을 더한다 */
const lfM=([m,n],ns)=>{const M=new THREE.MeshStandardMaterial({vertexColors:true,map:m,normalMap:n,normalScale:new THREE.Vector2(ns,ns),alphaTest:.5,alphaToCoverage:true,roughness:.70,envMapIntensity:.16,side:THREE.DoubleSide});M.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <normal_fragment_begin>','#include <normal_fragment_begin>\nnormal=normalize(vNormal);tbn[2]=normal;').replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\ntotalEmissiveRadiance+=diffuseColor.rgb*diffuseColor.rgb*vec3(.24,.20,.08)+diffuseColor.rgb*.03;/* 잎을 지나온 빛: 그늘이 검지 않고 맑게 */').replace('#include <opaque_fragment>','{float f=1.-clamp(dot(normalize(vNormal),normalize(vViewPosition)),0.,1.);f=f*f*f;float up=smoothstep(-.25,.75,normalize(vNormal).y-normalize(vNormal).x*.35);outgoingLight+=diffuseColor.rgb*vec3(1.25,1.2,.85)*f*up*.95;}\n#include <opaque_fragment>');};return M;};
const LM=lfM(LEAF,.8),FM=lfM(HAND,.9),CM=new THREE.MeshStandardMaterial({vertexColors:true,roughness:1,envMapIntensity:0,side:THREE.DoubleSide});
const TM=new THREE.MeshStandardMaterial({vertexColors:true,map:BARK[0],normalMap:BARK[1],normalScale:new THREE.Vector2(1.1,1.1),roughness:.82,envMapIntensity:.22});
/* 휜 판 한 장: 밑동 p에서 D 쪽으로 h, 폭 w. 송이 곡면(cv)을 따라 휘고 가운데가 볼록, 끝이 살짝 들린다 */
const leaf=(B,p,D,N,w,h,c,{cv=0,sink=0,puff=.10,lift=.17,rows=2,cols=2,spread=.55}={})=>{const S=V().crossVectors(D,N).normalize(),g=[];for(let i=0;i<=rows;i++){const v=i/rows;g.push([...Array(cols+1)].map((_,j)=>{const x=j/cols*2-1,q=p.clone().addScaledVector(D,h*v).addScaledVector(S,x*w*.5).addScaledVector(N,-cv*h*h*v*v*.5-cv*Math.pow(x*w*.5,2)*.5+(1-x*x)*w*puff*(.35+.65*sm(.25,.8,v))+h*lift*v*v*.9-sink*(1-sm(.30,.82,v))),n=N.clone().addScaledVector(S,x*spread).addScaledVector(D,-.10+.42*v).normalize();return [q,n,c(v,x),[j/cols,v]];}));}
 for(let i=0;i<rows;i++)for(let j=0;j<cols;j++)B.quad(g[i][j],g[i][j+1],g[i+1][j+1],g[i+1][j]);};
/* 송이 모음. L = [x,y,z,반지름,세로비,기울기] */
const clumps=(L,pal,{w=.146,h=.166,step=.080,seed=1,y0,y1,sn=0,grad=0,end=1.95}={})=>{const r=rng(seed*97),B=new Bd(),I=new Bd(),DK=pal[0];
 const lo=y0??Math.min(...L.map(l=>l[1]-l[3])),hi=y1??Math.max(...L.map(l=>l[1]+l[3]));
 const occ=(p,n,s)=>{let a=1;for(const l of L){if(l===s)continue;const d=V(l[0]-p.x,l[1]-p.y,l[2]-p.z),q=d.length(),R=l[3]*.96,nl=cl((n.dot(d)/q+.30)/1.30);a*=1-.92*nl*Math.min(1,R*R/(q*q));}return a;};const near=(p,s)=>{let m=9;for(const l of L)if(l!==s)m=Math.min(m,Math.hypot(p.x-l[0],(p.y-l[1])/(l[4]||.9),p.z-l[2])/l[3]);return m;};
 for(const s of L){const [cx,cy,cz,R,ky=.9,tl=.35]=s,c0=V(cx,cy,cz),out=V(cx,0,cz),ax=V(0,1,0).addScaledVector(out.lengthSq()>1e-4?out.normalize():V(),tl).normalize(),u=V().crossVectors(ax,Math.abs(ax.x)<.9?V(1,0,0):V(0,0,1)).normalize(),v=V().crossVectors(ax,u);
  const dir=(t,a)=>ax.clone().multiplyScalar(Math.cos(t)).addScaledVector(u,Math.sin(t)*Math.cos(a)).addScaledVector(v,Math.sin(t)*Math.sin(a)),pos=(d,q=1)=>c0.clone().add(V(d.x*R*q,d.y*R*q*ky,d.z*R*q)),nrm=d=>V(d.x,d.y/ky,d.z).normalize();
  const shade=(p,n)=>{const g=cl((p.y-lo)/(hi-lo));return {t:cl(.02+.26*g+.46*(n.y*.5+.5)),ao:(.20+.80*Math.pow(occ(p,n,s),.8))*(.45+.55*sm(-.85,.25,n.y)),g};};
  /* 속 */{const g=new THREE.IcosahedronGeometry(1,2),p=g.attributes.position,f=i=>{const d=V(p.getX(i),p.getY(i),p.getZ(i)).normalize(),q=pos(d,.93),S=shade(q,nrm(d));let c=ramp(pal,S.t+.02);if(grad)c.lerp(ramp(grad,S.g),.8);c.multiplyScalar(.50*S.ao);if(sn)c.lerp(WHT.clone().multiplyScalar(.62),sm(.38,.62,nrm(d).y));return [q,nrm(d),c];};for(let i=0;i<p.count;i+=3){const a=f(i),b=f(i+1),c=f(i+2);if([a,b,c].every(q=>near(q[0],s)<.80))continue;I.tri(a,b,c);}}
  const dt=step/R,a0=r()*TAU;let k=0;for(let t=end;t>-.02;t-=dt,k++){const top=t<dt*.9,n=top?6:Math.max(5,Math.round(TAU*Math.sin(t)*R/(w*.80)));/* 아래 줄부터 위로 덮는다 */
   for(let i=0;i<n;i++){const a=a0+(k%2)*Math.PI/n+k*.03+(i+(r()-.5)*.10)/n*TAU,ts=Math.max(.03,t-h*.36/R),d=dir(ts,a),p=pos(d,top?1.012:.985+.010*(r()-.5)),N=nrm(d),D=dir(ts+.12,a).sub(d).normalize();D.addScaledVector(N,-D.dot(N)).normalize();if(top)p.addScaledVector(D,-h*.12).addScaledVector(N,.016+i*.0035);const mid=p.clone().addScaledVector(D,h*.6);if(near(mid,s)<.93)continue;const S=shade(mid,N),j=.965+r()*.07,W=w*(.93+r()*.14)*(top?.84:1),H=h*(.94+r()*.12);
    const snow=sn*sm(.36,.56,N.y+(r()-.5)*.10);
    leaf(B,p,D,N,W,H,(vv,x)=>{let t_=S.t+.16*vv;const c=ramp(pal,t_);if(grad){const q=ramp(grad,S.g);c.lerp(q.multiplyScalar(.62+.62*t_),.86);};c.copy(dip(c,S.ao*(top?.80+.20*sm(.1,.6,vv):.12+.88*sm(.22,.62,vv)),grad?ramp(grad,S.g).multiplyScalar(.42):DK)).multiplyScalar(j);if(snow)c.lerp(WHT.clone().multiplyScalar(.74+.26*sm(.25,.7,vv)),snow);return c;},{cv:.95/R,sink:top?0:w*.17*sm(.25,1.0,ts),lift:top?.10:.17*sm(.15,.9,ts),rows:3});}}}
 return [[B.geo(),LM],[I.geo(),CM]];};
/* 손 하나 = 휜 판 한 장에 다섯 손가락 그림 */
const frond=(B,p,D,N,w,h,col)=>leaf(B,p,D,N,w*1.10,h*1.04,v=>col(v),{puff:.13,lift:.21,rows:3,cols:4,spread:.62});
/* 치맛단 층: [y 위, 층 높이, 단 반지름] 위에서 아래로. 옆선은 아래로 갈수록 벌어진다 */
const skirts=(L,pal,{w=.36,h=.29,seed=1,rows=2,sn=0,f=5,y0,y1,grad=0}={})=>{const r=rng(seed*53),B=new Bd(),I=new Bd(),lo=y0??Math.min(...L.map(l=>l[0]-l[1])),hi=y1??Math.max(...L.map(l=>l[0]));
 L.forEach(([yt,H,R],k)=>{const last=k===0,r0=last?.004:R*.30,prof=t=>[r0+(R-r0)*(last?Math.pow(t,.95):Math.pow(t,1.7)),yt-H*Math.pow(t,.92)],at=(t,a)=>{const [q,y]=prof(cl(t,0,1.2));return V(Math.cos(a)*q,y,Math.sin(a)*q);},nr=(t,a)=>{const [a0,b0]=prof(Math.max(0,t-.05)),[a1,b1]=prof(t+.05),l=Math.hypot(a1-a0,b1-b0)||1;return V(Math.cos(a)*(b0-b1)/l,(a1-a0)/l,Math.sin(a)*(b0-b1)/l).normalize();};
  /* 꼭지 */if(last)for(let i=0;i<4;i++){const a=i/4*TAU+.4,p=V(Math.cos(a)*.004,yt+.075,Math.sin(a)*.004),D=V(Math.cos(a)*.32,-.95,Math.sin(a)*.32).normalize(),N=V(Math.cos(a)*.95,.32,Math.sin(a)*.95).normalize();frond(B,p,D,N,w*.40,h*.62,v=>{const c=ramp(pal,.62+.30*v).multiplyScalar(.80+.20*v);if(sn)c.lerp(WHT,sn*(1-sm(.44,.60,v))*.95);return c;});}
  /* 속 */const m=18,T=[0,.35,.7,.93],q=T.map(t=>[...Array(m+1)].map((_,i)=>{const a=i/m*TAU;return [at(t,a).multiply(V(.93,1,.93)),nr(t,a),pal[0].clone().multiplyScalar(.72).lerp(WHT.clone().multiplyScalar(.55),sn*.85)];}));for(let j=0;j<3;j++)for(let i=0;i<m;i++)I.quad(q[j][i],q[j][i+1],q[j+1][i+1],q[j+1][i]);const dn=V(0,-1,0),dc=pal[0].clone().multiplyScalar(.42),cc=[V(0,yt-H*.74,0),dn,dc];for(let i=0;i<m;i++)I.tri([q[3][i][0],dn,dc],[q[3][i+1][0],dn,dc],cc);
  const sl=Math.hypot(H,R-r0),RW=last?Math.max(2,Math.round(sl/(h*.55))):rows;
  for(let j=RW-1;j>=0;j--){const te=1-(RW-1-j)*(h*.60/sl),tb=Math.max(.02,te-h*.80/sl),n=Math.max(4,Math.round(TAU*prof(te)[0]/(w*.88)));for(let i=0;i<n;i++){const a=(i+(j%2)*.5+k*.31+(r()-.5)*.14)/n*TAU,p=at(tb,a),N=nr(tb,a),D=at(tb+.1,a).sub(p).normalize(),g=cl((p.y-lo)/(hi-lo)),jt=.94+r()*.10,z=.90+r()*.20,wk=Math.min(1,.45+prof(te)[0]/.22);
    /* 윗단 치마 밑은 어둡게 */const un=k>0?sm(0,.42,tb):1,sw=sn*(j===RW-1&&!last?1:.9);
    const ap=last&&j===0;if(ap)p.addScaledVector(D,-h*.10);frond(B,p,D,N,w*z*wk,h*z*(.75+.25*wk),v=>{if(ap)v=.55+.45*v;const c=ramp(pal,.04+.34*g+.44*v);if(grad)c.lerp(ramp(grad,g),.8);c.copy(dip(c,(.20+.80*sm(.08,.58,v))*(.22+.78*Math.max(un,v*.75)),pal[0])).multiplyScalar(jt);if(sw)c.lerp(WHT.clone().multiplyScalar(.80+.20*v),sw*(1-sm(.44,.60,v))*(.45+.55*un));return c;}); }}});
 return [[B.geo(),FM],[I.geo(),CM]];};
/* 줄기: 짧고 굵게. 밑동은 네댓 갈래로 불룩, 허리에서 잘록, 위로 다시 벌어짐 */
const trunk=(h,r,pal,{lob=5,ph=.4,up=.35,bx=0,foot=.75}={})=>{const n=40,m=20,B=new Bd(),pt=(t,a)=>{const lb=.5+.5*Math.cos(a*lob+ph),ft=Math.exp(-Math.pow(t/.20,2)),R=r*(1+foot*ft*(.40+.62*Math.pow(lb,.8))+up*Math.pow(cl((t-.55)/.45),1.7)-.05*Math.sin(t*3.14))*(t<.05?.86+.14*Math.sqrt(t/.05):1);return V(Math.cos(a)*R+bx*Math.sin(t*3.1)*.5,h*t-.01,Math.sin(a)*R);},g=[];
 for(let j=0;j<=m;j++){const t=Math.pow(j/m,1.5),row=[];for(let i=0;i<=n;i++){const a=i/n*TAU,p=pt(t,a),N=V().crossVectors(pt(Math.min(1,t+.02),a).sub(pt(Math.max(0,t-.02),a)),pt(t,a+.04).sub(pt(t,a-.04))).normalize();if(N.dot(V(Math.cos(a),0,Math.sin(a)))<0)N.negate();const lb=.5+.5*Math.cos(a*lob+ph),c=ramp(pal,.42+.30*lb*(1-t)+.26*(1-t)-.30*sm(.6,1,t)).multiplyScalar(.62+.38*sm(0,.10,t));row.push([p,N,c,[i/n*2,p.y*1.15]]);}g.push(row);}
 for(let j=0;j<m;j++)for(let i=0;i<n;i++)B.quad(g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i]);return [B.geo(),TM];};
const limb=(a,b,r0,r1,pal)=>{const A=V(...a),Z=V(...b),m=A.clone().lerp(Z,.5);m.y-=.05;const cv=new THREE.CatmullRomCurve3([A,m,Z]),B=new Bd(),g=[],n=12;for(let j=0;j<=8;j++){const t=j/8,c=cv.getPoint(t),T=cv.getTangent(t).normalize(),u=V().crossVectors(T,V(0,0,1)).normalize(),v=V().crossVectors(T,u),R=r0+(r1-r0)*t;g.push([...Array(n+1)].map((_,i)=>{const q=i/n*TAU,N=u.clone().multiplyScalar(Math.cos(q)).addScaledVector(v,Math.sin(q));return [c.clone().addScaledVector(N,R),N,ramp(pal,.36-.24*t),[i/n,t*.6]];}));}for(let j=0;j<8;j++)for(let i=0;i<n;i++)B.quad(g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i]);return [B.geo(),TM];};
const ring=(n,a,f)=>[...Array(n)].map((_,i)=>f(i,a+i/n*TAU));
/* 색 */
const BR=P(['#24110d','#48251c','#693a2a','#865039']),BR2=P(['#2a1b14','#543a2c','#7a5c47','#98785d']);
const GN=P(['#0f5427','#13592a','#1f7a30','#3f9a36','#6cb842']),GL=P(['#1c662a','#22702c','#418f30','#6aac38','#94c644']),GS=P(['#267430','#2f8432','#58a63a','#84c246','#acd85a']);
const PK=P(['#c4517f','#dc6592','#ec709e','#f994b8','#ffb4cc']),YL=P(['#c0660c','#d8820e','#ea9c10','#f8ba1c','#ffd23c']),RD=P(['#a02c14','#b93a1a','#e2602a','#f88f3c','#ffbb62']),WG=P(['#103f2c','#1f5a3c','#38784e','#5c9566','#86b283']);
const FR=P(['#0f5136','#14613c','#268249','#439f54','#6fbb64']),FRs=P(['#155e38','#1b6c3a','#338c45','#54aa50','#84c660']),FRa=P(['#0e3d26','#1f5a30','#3b7b3d','#649a4c','#97b964']),FRw=P(['#08362b','#114f3a','#226a49','#3e8659','#64a271']);
const MG=P(['#1b622c','#236b2e','#3c8c38','#60aa40','#88c450']),MS=P(['#1e5e2c','#378236','#5ea642','#86c250','#aed868']),MA=P(['#8a3414','#ae4c1c','#d06c26','#ea8e38','#fab45c']),MW=P(['#4e2214','#7c3c20','#a35a32','#c37c4c','#dba172']);
const gY=P(['#f6b912','#f09a12','#dd6a14']),gR=P(['#f39018','#e25c18','#bd3314']);
/* 계절 값: [팔레트, 눈, 위아래 색 띠, 잎 모양] */
const S_=(sp,su,au,wi,gr,pk)=>[{p:sp},{p:su},{p:au,grad:gr},{p:wi,sn:1}];
const cr=(L,o,s)=>clumps(L,s.p,{...o,sn:s.sn||0,grad:s.grad||0});
const T={
A:{t:'활엽수',v:[
 ['큰 활엽수','큰 송이 하나를 작은 송이들이 두 겹으로 두름',S_(PK,GN,YL,WG,gY,1),s=>[cr([[.03,1.33,.02,.325,.88,0],...ring(5,.35,(i,a)=>[Math.cos(a)*.37,1.08+[.02,-.03,.04,-.01,.03][i],Math.sin(a)*.33,[.315,.255,.30,.245,.285][i],.86,.40]),...ring(6,.0,(i,a)=>[Math.cos(a)*.45,.83+[.0,.05,-.02,.04,.0,.05][i],Math.sin(a)*.40,[.225,.21,.235,.215,.225,.21][i],.84,.55])],{seed:3},s),trunk(.86,.150,BR,{ph:.5}),...ring(4,.2,(i,a)=>limb([Math.cos(a)*.05,.52,Math.sin(a)*.05],[Math.cos(a)*.34,.84,Math.sin(a)*.34],.062,.034,BR))]],
 ['넓은 활엽수','낮고 넓게. 줄기에서 갈라진 가지가 보임',S_(GS,GL,RD,WG,gR),s=>[cr([[.02,1.18,0,.30,.80,0],...ring(5,.9,(i,a)=>[Math.cos(a)*.44,1.02+[.03,-.03,.05,0,-.02][i],Math.sin(a)*.44,[.25,.235,.255,.24,.23][i],.78,.42])],{seed:6},s),trunk(.62,.150,BR2,{ph:1.3,up:.15}),...ring(5,.9,(i,a)=>limb([Math.cos(a)*.05,.44,Math.sin(a)*.05],[Math.cos(a)*.42,.94,Math.sin(a)*.42],.070,.036,BR2))]],
 ['작은 활엽수','집 앞에 두는 크기. 송이 넷',S_(PK,GL,YL,WG,gY,1),s=>[cr([[0,.90,0,.225,.88,0],...ring(5,.5,(i,a)=>[Math.cos(a)*.235,.72+[.03,-.03,.05,-.01,.02][i],Math.sin(a)*.235,[.185,.17,.19,.175,.18][i],.84,.45])],{seed:4,w:.120,h:.136,step:.068},s),trunk(.56,.115,BR,{ph:.2,lob:4})]]]},
B:{t:'침엽수',v:[
 ['전나무','벌어진 치맛단 넷, 손가락 모양 큰 잎',S_(FRs,FR,FRa,FRw),s=>[skirts([[1.94,.50,.225],[1.56,.42,.365],[1.17,.42,.475],[.78,.40,.565]],s.p,{seed:3,sn:s.sn||0}),trunk(.74,.150,BR,{ph:.8,up:0})]],
 ['꼬마 전나무','치맛단 셋. 낮고 통통하게',S_(FRs,FR,FRa,FRw),s=>[skirts([[1.28,.44,.245],[.93,.38,.375],[.60,.36,.47]],s.p,{seed:5,w:.32,h:.26,sn:s.sn||0}),trunk(.60,.120,BR,{ph:.3,up:0})]]]},
C:{t:'메타세쿼이아',v:[
 ['메타세쿼이아','좁고 높은 여섯 단, 곧은 붉은 줄기',S_(MS,MG,MA,MW),s=>[skirts([[2.36,.50,.15],[2.02,.42,.225],[1.70,.40,.285],[1.37,.42,.34],[1.02,.44,.385]],s.p,{seed:7,w:.24,h:.225,sn:s.sn||0}),trunk(1.0,.092,P(['#3a1c14','#6e3a28','#96563c','#b57654']),{ph:.4,up:0,foot:1.0,lob:6})]]]}};
return {T,GRASS,mkT,vn,sm,build:(k,i,s=1)=>{const g=new THREE.Group(),v=T[k].v[i];let n=0;for(const [e,m] of v[3](v[2][s]).flatMap(q=>Array.isArray(q[0])?q:[q])){const q=new THREE.Mesh(e,m);q.castShadow=q.receiveShadow=true;if(m.alphaTest)q.customDepthMaterial=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,map:m.map,alphaTest:.5,side:THREE.DoubleSide});g.add(q);n+=e.attributes.position.count/3;}g.userData.tris=n;return g;}};
}
