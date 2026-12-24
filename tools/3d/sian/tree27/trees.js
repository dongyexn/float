/* 나무 시안 3차(2026-12-24 밤): 쁘띠 플래닛 화면을 확대해 보고 '짓는 방식'만 따름(모양·텍스처를 옮기지 않음).
   수관 = 또렷한 둥근 송이 여럿. 송이 = 둥글고 도톰한 잎을 위에서 아래로 줄 맞춰 겹침. 잎 밑동(윗줄에 가린 곳)과 송이 사이는 짙은 그늘.
   전나무 = 치맛단처럼 벌어지는 층, 층마다 손가락 모양 큰 잎 두 줄. 줄기 = 짧고 굵고 밑동이 불룩 */
export default function(THREE,mergeGeometries,RoundedBoxGeometry){
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),C=h=>new THREE.Color(h),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=(a,b,x)=>{const t=cl((x-a)/(b-a));return t*t*(3-2*t);};
const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};
const P=a=>a.map(C),ramp=(p,t)=>{t=cl(t)*(p.length-1);const i=Math.min(p.length-2,Math.floor(t));return p[i].clone().lerp(p[i+1],t-i);},TAU=6.28318;
class Bd{constructor(){this.p=[];this.n=[];this.c=[];}
 v(p,n,c){this.p.push(p.x,p.y,p.z);this.n.push(n.x,n.y,n.z);this.c.push(c.r,c.g,c.b);}
 tri(a,b,c){const N=V().crossVectors(b[0].clone().sub(a[0]),c[0].clone().sub(a[0])),d=N.dot(a[1])+N.dot(b[1])+N.dot(c[1]);for(const q of d>=0?[a,b,c]:[a,c,b])this.v(...q);}
 quad(a,b,c,d){this.tri(a,b,c);this.tri(a,c,d);}
 geo(){const g=new THREE.BufferGeometry();for(const [k,a] of [['position',this.p],['normal',this.n],['color',this.c]])g.setAttribute(k,new THREE.Float32BufferAttribute(a,3));return g;}}
const LM=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.78,envMapIntensity:.22,side:THREE.DoubleSide});LM.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <normal_fragment_begin>','#include <normal_fragment_begin>\nnormal=normalize(vNormal);').replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\ntotalEmissiveRadiance+=diffuseColor.rgb*.07;');};
const TM=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.8,envMapIntensity:.35}),WHT=C('#ffffff');
/* 둥근 잎 한 장: 밑동 P에서 D 쪽으로 h, 폭 w. 가운데가 볼록하고 끝이 살짝 들린다. c(v) = 밑동 0 → 끝 1 색 */
const ROWS={round:[[0,.62],[.40,.98],[.72,.96],[.91,.66],[1,.26]],pet:[[0,.50],[.42,.94],[.78,1],[.94,.70],[1,.40]]};
const leaf=(B,p,D,N,w,h,c,{cv=0,pf=ROWS.round,puff=.22,lift=.17}={})=>{const S=V().crossVectors(D,N).normalize(),g=pf.map(([v,k])=>[-1,0,1].map(x=>{const q=p.clone().addScaledVector(D,h*v).addScaledVector(N,-cv*h*h*v*v*.5-cv*Math.pow(x*w*.5*k,2)*.5).addScaledVector(S,x*w*.5*k).addScaledVector(N,(x?0:w*puff*Math.sin(.5+v*2.2))+h*lift*v*v*.9),n=N.clone().addScaledVector(S,x*.62).addScaledVector(D,-.10+.42*v).normalize(),k_=c(v,x);return [q,n,k_];}));
 for(let i=0;i<g.length-1;i++)for(let j=0;j<2;j++)B.quad(g[i][j],g[i][j+1],g[i+1][j+1],g[i+1][j]);};
/* 송이 모음. L = [x,y,z,반지름,세로비,기울기] */
const clumps=(L,pal,{w=.146,h=.166,step=.080,seed=1,y0,y1,pf,sn=0,grad=0,end=1.95}={})=>{const r=rng(seed*97),B=new Bd(),DK=pal[0];
 const lo=y0??Math.min(...L.map(l=>l[1]-l[3])),hi=y1??Math.max(...L.map(l=>l[1]+l[3]));
 const near=(p,s)=>{let m=9;for(const l of L)if(l!==s)m=Math.min(m,Math.hypot(p.x-l[0],(p.y-l[1])/(l[4]||.9),p.z-l[2])/l[3]);return m;};
 for(const s of L){const [cx,cy,cz,R,ky=.9,tl=.35]=s,c0=V(cx,cy,cz),out=V(cx,0,cz),ax=V(0,1,0).addScaledVector(out.lengthSq()>1e-4?out.normalize():V(),tl).normalize(),u=V().crossVectors(ax,Math.abs(ax.x)<.9?V(1,0,0):V(0,0,1)).normalize(),v=V().crossVectors(ax,u);
  const dir=(t,a)=>ax.clone().multiplyScalar(Math.cos(t)).addScaledVector(u,Math.sin(t)*Math.cos(a)).addScaledVector(v,Math.sin(t)*Math.sin(a)),pos=(d,q=1)=>c0.clone().add(V(d.x*R*q,d.y*R*q*ky,d.z*R*q)),nrm=d=>V(d.x,d.y/ky,d.z).normalize();
  const shade=(p,n)=>{const g=cl((p.y-lo)/(hi-lo));return {t:cl(.02+.26*g+.46*(n.y*.5+.5)),ao:(.34+.66*sm(.96,1.40,near(p,s)))*(.50+.50*sm(-.80,.35,n.y)),g};};
  /* 속 */{const g=new THREE.IcosahedronGeometry(1,2),p=g.attributes.position,f=i=>{const d=V(p.getX(i),p.getY(i),p.getZ(i)).normalize(),q=pos(d,.95);return [q,nrm(d),DK.clone().multiplyScalar(.75)];};for(let i=0;i<p.count;i+=3){const a=f(i),b=f(i+1),c=f(i+2);if([a,b,c].every(q=>near(q[0],s)<.80))continue;B.tri(a,b,c);}}
  const dt=step/R,a0=r()*TAU;let k=0;for(let t=end;t>-.02;t-=dt,k++){const top=t<dt*.9,n=top?5:Math.max(5,Math.round(TAU*Math.sin(t)*R/(w*.80)));/* 아래 줄부터 위로 덮는다 */
   for(let i=0;i<n;i++){const a=a0+k*2.4+(i+(r()-.5)*.16)/n*TAU,ts=Math.max(.03,t-h*.36/R),d=dir(ts,a),p=pos(d,top?1.012:.985+.010*(r()-.5)),N=nrm(d),D=dir(ts+.12,a).sub(d).normalize();D.addScaledVector(N,-D.dot(N)).normalize();if(top)p.addScaledVector(D,-h*.22);const mid=p.clone().addScaledVector(D,h*.6);if(near(mid,s)<.93)continue;const S=shade(mid,N),j=.965+r()*.07,W=w*(.93+r()*.14)*(top?1.08:1),H=h*(.94+r()*.12);
    const snow=sn*sm(.38,.62,N.y+(r()-.5)*.14);
    leaf(B,p,D,N,W,H,(vv,x)=>{let t_=S.t+.10*vv;const c=ramp(pal,t_);if(grad){const q=ramp(grad,S.g);c.lerp(q.multiplyScalar(.62+.62*t_),.86);};c.multiplyScalar(j*S.ao*(top?.66+.34*vv:.24+.76*sm(.22,.64,vv)));if(snow)c.lerp(WHT.clone().multiplyScalar(.74+.26*sm(.25,.7,vv)),snow);return c;},{pf,cv:.92/R});}}}
 return [B.geo(),LM];};
/* 손가락 잎: 끝이 둥근 도톰한 잎 셋이 한 손처럼 벌어짐(가운데가 길고 위에 얹힘) */
const FG=[[0,.55],[.42,.86],[.74,1],[.92,.74],[1,.34]];
const frond=(B,p,D,N,w,h,col,{sp=.46,lift=.14}={})=>{const S=V().crossVectors(D,N).normalize();for(const q of [-1,1,0]){const a=q*sp,d=D.clone().multiplyScalar(Math.cos(a)).addScaledVector(S,Math.sin(a)),n=N.clone().addScaledVector(S,q*.22).normalize(),e=q?.93:1;leaf(B,p.clone().addScaledVector(N,q?0:.012),d,n,w*.50,h*(q?.84:1),v=>col(v).multiplyScalar(e),{pf:FG,puff:.26,lift});}};
/* 치맛단 층: [y 위, 층 높이, 단 반지름] 위에서 아래로. 옆선은 아래로 갈수록 벌어진다 */
const skirts=(L,pal,{w=.40,h=.30,seed=1,rows=3,sn=0,f=5,y0,y1,grad=0}={})=>{const r=rng(seed*53),B=new Bd(),lo=y0??Math.min(...L.map(l=>l[0]-l[1])),hi=y1??Math.max(...L.map(l=>l[0]));
 L.forEach(([yt,H,R],k)=>{const last=k===0,r0=last?.004:R*.30,prof=t=>[r0+(R-r0)*(last?Math.pow(t,.95):Math.pow(t,1.7)),yt-H*Math.pow(t,.92)],at=(t,a)=>{const [q,y]=prof(cl(t,0,1.2));return V(Math.cos(a)*q,y,Math.sin(a)*q);},nr=(t,a)=>{const [a0,b0]=prof(Math.max(0,t-.05)),[a1,b1]=prof(t+.05),l=Math.hypot(a1-a0,b1-b0)||1;return V(Math.cos(a)*(b0-b1)/l,(a1-a0)/l,Math.sin(a)*(b0-b1)/l).normalize();};
  /* 속 */const m=18,T=[0,.35,.7,.93],q=T.map(t=>[...Array(m+1)].map((_,i)=>{const a=i/m*TAU;return [at(t,a).multiply(V(.93,1,.93)),nr(t,a),pal[0].clone().multiplyScalar(.62)];}));for(let j=0;j<3;j++)for(let i=0;i<m;i++)B.quad(q[j][i],q[j][i+1],q[j+1][i+1],q[j+1][i]);const dn=V(0,-1,0),dc=pal[0].clone().multiplyScalar(.42),cc=[V(0,yt-H*.74,0),dn,dc];for(let i=0;i<m;i++)B.tri([q[3][i][0],dn,dc],[q[3][i+1][0],dn,dc],cc);
  const sl=Math.hypot(H,R-r0),RW=last?Math.max(2,Math.round(sl/(h*.55))):rows;
  for(let j=RW-1;j>=0;j--){const te=1-(RW-1-j)*(h*.60/sl),tb=Math.max(.02,te-h*.80/sl),n=Math.max(4,Math.round(TAU*prof(te)[0]/(w*.88)));for(let i=0;i<n;i++){const a=(i+(j%2)*.5+k*.31+(r()-.5)*.14)/n*TAU,p=at(tb,a),N=nr(tb,a),D=at(tb+.1,a).sub(p).normalize(),g=cl((p.y-lo)/(hi-lo)),jt=.94+r()*.10,z=.90+r()*.20,wk=Math.min(1,.45+prof(te)[0]/.22);
    /* 윗단 치마 밑은 어둡게 */const un=k>0?sm(0,.42,tb):1,sw=sn*(j===RW-1&&!last?1:.9);
    const ap=last&&j===0;if(ap)p.addScaledVector(D,-h*.10);frond(B,p,D,N,w*z*wk,h*z*(.75+.25*wk),v=>{if(ap)v=.55+.45*v;const c=ramp(pal,.04+.34*g+.44*v);if(grad)c.lerp(ramp(grad,g),.8);c.multiplyScalar(jt*(.34+.66*sm(.10,.62,v))*(.26+.74*Math.max(un,v*.72))*(j===RW-1?1:.90));if(sw)c.lerp(WHT.clone().multiplyScalar(.80+.20*v),sw*(1-sm(.70,.84,v))*(.45+.55*un));return c;}); }}});
 return [B.geo(),LM];};
/* 줄기: 짧고 굵게. 밑동은 네댓 갈래로 불룩, 허리에서 잘록, 위로 다시 벌어짐 */
const trunk=(h,r,pal,{lob=5,ph=.4,up=.35,bx=0,foot=.75}={})=>{const n=40,m=20,B=new Bd(),pt=(t,a)=>{const lb=.5+.5*Math.cos(a*lob+ph),ft=Math.exp(-Math.pow(t/.20,2)),R=r*(1+foot*ft*(.40+.62*Math.pow(lb,.8))+up*Math.pow(cl((t-.55)/.45),1.7)-.05*Math.sin(t*3.14))*(t<.05?.86+.14*Math.sqrt(t/.05):1);return V(Math.cos(a)*R+bx*Math.sin(t*3.1)*.5,h*t-.01,Math.sin(a)*R);},g=[];
 for(let j=0;j<=m;j++){const t=Math.pow(j/m,1.5),row=[];for(let i=0;i<=n;i++){const a=i/n*TAU,p=pt(t,a),N=V().crossVectors(pt(Math.min(1,t+.02),a).sub(pt(Math.max(0,t-.02),a)),pt(t,a+.04).sub(pt(t,a-.04))).normalize();if(N.dot(V(Math.cos(a),0,Math.sin(a)))<0)N.negate();const lb=.5+.5*Math.cos(a*lob+ph),c=ramp(pal,.34+.30*lb*(1-t)+.22*(1-t)-.42*sm(.62,1,t));row.push([p,N,c]);}g.push(row);}
 for(let j=0;j<m;j++)for(let i=0;i<n;i++)B.quad(g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i]);return [B.geo(),TM];};
const limb=(a,b,r0,r1,pal)=>{const A=V(...a),Z=V(...b),m=A.clone().lerp(Z,.5);m.y-=.05;const cv=new THREE.CatmullRomCurve3([A,m,Z]),B=new Bd(),g=[],n=12;for(let j=0;j<=8;j++){const t=j/8,c=cv.getPoint(t),T=cv.getTangent(t).normalize(),u=V().crossVectors(T,V(0,0,1)).normalize(),v=V().crossVectors(T,u),R=r0+(r1-r0)*t;g.push([...Array(n+1)].map((_,i)=>{const q=i/n*TAU,N=u.clone().multiplyScalar(Math.cos(q)).addScaledVector(v,Math.sin(q));return [c.clone().addScaledVector(N,R),N,ramp(pal,.30-.22*t)];}));}for(let j=0;j<8;j++)for(let i=0;i<n;i++)B.quad(g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i]);return [B.geo(),TM];};
const ring=(n,a,f)=>[...Array(n)].map((_,i)=>f(i,a+i/n*TAU));
/* 색 */
const BR=P(['#24110d','#48251c','#693a2a','#865039']),BR2=P(['#2a1b14','#543a2c','#7a5c47','#98785d']);
const GN=P(['#0b4021','#13592a','#1f7a30','#3f9a36','#6cb842']),GL=P(['#124a24','#22702c','#418f30','#6aac38','#94c644']),GS=P(['#185a2a','#2f8432','#58a63a','#84c246','#acd85a']);
const PK=P(['#98305c','#cc4c80','#ec709e','#f994b8','#ffb4cc']),YL=P(['#9a4a0a','#cc760c','#ea9c10','#f8ba1c','#ffd23c']),RD=P(['#7c1c12','#b93a1a','#e2602a','#f88f3c','#ffbb62']),WG=P(['#103f2c','#1f5a3c','#38784e','#5c9566','#86b283']);
const FR=P(['#083528','#0f5236','#1c7043','#348c4e','#5aa95e']),FRs=P(['#083a28','#115634','#22743f','#3c934a','#66b058']),FRa=P(['#0e3d26','#1f5a30','#3b7b3d','#649a4c','#97b964']),FRw=P(['#08362b','#114f3a','#226a49','#3e8659','#64a271']);
const MG=P(['#134a24','#236b2e','#3c8c38','#60aa40','#88c450']),MS=P(['#1e5e2c','#378236','#5ea642','#86c250','#aed868']),MA=P(['#521a0c','#842f12','#b0501c','#d2742c','#ea9a48']),MW=P(['#4e2214','#7c3c20','#a35a32','#c37c4c','#dba172']);
const gY=P(['#f6b912','#f09a12','#dd6a14']),gR=P(['#f39018','#e25c18','#bd3314']);
/* 계절 값: [팔레트, 눈, 위아래 색 띠, 잎 모양] */
const S_=(sp,su,au,wi,gr,pk)=>[{p:sp,pf:pk?ROWS.pet:undefined},{p:su},{p:au,grad:gr},{p:wi,sn:1}];
const cr=(L,o,s)=>clumps(L,s.p,{...o,sn:s.sn||0,grad:s.grad||0,pf:s.pf});
const T={
A:{t:'활엽수',v:[
 ['큰 활엽수','큰 송이 하나를 작은 송이들이 두 겹으로 두름',S_(PK,GN,YL,WG,gY,1),s=>[cr([[.03,1.33,.02,.325,.88,0],...ring(5,.35,(i,a)=>[Math.cos(a)*.37,1.08+[.02,-.03,.04,-.01,.03][i],Math.sin(a)*.33,[.295,.27,.305,.275,.285][i],.86,.40]),...ring(6,.0,(i,a)=>[Math.cos(a)*.45,.83+[.0,.05,-.02,.04,.0,.05][i],Math.sin(a)*.40,[.225,.21,.235,.215,.225,.21][i],.84,.55])],{seed:3},s),trunk(.86,.150,BR,{ph:.5}),...ring(4,.2,(i,a)=>limb([Math.cos(a)*.05,.52,Math.sin(a)*.05],[Math.cos(a)*.34,.84,Math.sin(a)*.34],.062,.034,BR))]],
 ['넓은 활엽수','낮고 넓게. 줄기에서 갈라진 가지가 보임',S_(GS,GL,RD,WG,gR),s=>[cr([[.02,1.18,0,.30,.80,0],...ring(5,.9,(i,a)=>[Math.cos(a)*.44,1.02+[.03,-.03,.05,0,-.02][i],Math.sin(a)*.44,[.25,.235,.255,.24,.23][i],.78,.42])],{seed:6},s),trunk(.62,.150,BR2,{ph:1.3,up:.15}),...ring(5,.9,(i,a)=>limb([Math.cos(a)*.05,.44,Math.sin(a)*.05],[Math.cos(a)*.42,.94,Math.sin(a)*.42],.070,.036,BR2))]],
 ['작은 활엽수','집 앞에 두는 크기. 송이 넷',S_(PK,GL,YL,WG,gY,1),s=>[cr([[0,.90,0,.225,.88,0],...ring(5,.5,(i,a)=>[Math.cos(a)*.235,.72+[.03,-.03,.05,-.01,.02][i],Math.sin(a)*.235,[.185,.17,.19,.175,.18][i],.84,.45])],{seed:4,w:.120,h:.136,step:.068},s),trunk(.56,.115,BR,{ph:.2,lob:4})]]]},
B:{t:'침엽수',v:[
 ['전나무','벌어진 치맛단 넷, 손가락 모양 큰 잎',S_(FRs,FR,FRa,FRw),s=>[skirts([[1.92,.58,.25],[1.52,.52,.41],[1.06,.54,.55]],s.p,{seed:3,sn:s.sn||0}),trunk(.74,.150,BR,{ph:.8,up:0})]],
 ['꼬마 전나무','치맛단 셋. 낮고 통통하게',S_(FRs,FR,FRa,FRw),s=>[skirts([[1.24,.50,.27],[.86,.46,.44]],s.p,{seed:5,w:.36,h:.27,sn:s.sn||0}),trunk(.60,.120,BR,{ph:.3,up:0})]]]},
C:{t:'메타세쿼이아',v:[
 ['메타세쿼이아','좁고 높은 여섯 단, 곧은 붉은 줄기',S_(MS,MG,MA,MW),s=>[skirts([[2.36,.50,.15],[2.02,.42,.225],[1.70,.40,.285],[1.37,.42,.34],[1.02,.44,.385]],s.p,{seed:7,w:.25,h:.215,sn:s.sn||0}),trunk(1.0,.092,P(['#3a1c14','#6e3a28','#96563c','#b57654']),{ph:.4,up:0,foot:1.0,lob:6})]]]}};
return {T,build:(k,i,s=1)=>{const g=new THREE.Group(),v=T[k].v[i];let n=0;for(const [e,m] of v[3](v[2][s])){const q=new THREE.Mesh(e,m);q.castShadow=q.receiveShadow=true;g.add(q);n+=e.attributes.position.count/3;}g.userData.tris=n;return g;}};
}
