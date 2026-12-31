/* ---- 일식 조리모(2027-01-01 사용자 사진): 천을 접어 만든 모자. 앞뒤로 뾰족하게 솟은 윗판을 두 장의 옆판이 감싸고, 옆판은 앞에서 겹쳐 밑에서부터 뒤 꼭대기로 비스듬히 올라간다. 옆판 가장자리에는 색 줄.
   좌표는 모자 틀(35-body.js HB: 테두리 타원 rx·rz, 위가 y). 윗판 줄(cr)은 34-hatfit.js가 머리에 맞출 때 쓰는 격자를 겸한다 ---- */
const JCAP=(rx,rz)=>{const NA=96,NR=15,ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x);},P2=Math.PI,
  /* 꼭대기 선: 앞이 뾰족하고 가운데가 조금 꺼지고 뒤가 가장 높다. n = 앞(1)~뒤(-1) */top=n=>.372+.050*ss(.25,1,n)+.150*ss(.20,-1,n),
  pt=(a,y,o=0,k=1)=>{const n=Math.cos(a),c=k<1?.52/* 옆판은 윗판 골과 상관없이 고르게 선다 */:top(n),t=Math.min(1,Math.max(0,y/c)),w=1-k*Math.pow(t,3.2);return[(rx+o)*Math.sin(a)*w,y,(rz+o)*n*(1-(n>0?.10:.03)*t)];},
  /* 옆판 윗선: a = 겹친 쪽 끝(-.46)에서 앞(0)을 지나 뒤(π)로 */eh=a=>.412*(1-Math.pow(1-Math.min(1,Math.max(0,(a+.46)/(P2+.46))),1.7));
  const cr=[];/* 윗판 */for(let j=0;j<NR;j++){const t=j/(NR-1),u=1-Math.pow(1-t,1.35);for(let i=0;i<NA;i++){const a=i/NA*2*P2;cr.push(...pt(a,u*top(Math.cos(a)),-.004));}}
  const parts=[],grid=(G,wrap)=>{const nu=G.length,nv=G[0].length,o={p:[],c:[],f:[]};for(const r of G)for(const q of r){o.p.push(q[0],q[1],q[2]);const c=q[3]??1;o.c.push(c,c,c);}for(let i=0;i+1<nu;i++)for(let j=0;j<(wrap?nv:nv-1);j++){const a=i*nv+j,b=i*nv+(j+1)%nv,c=a+nv,d=b+nv;o.f.push(a,b,d,a,d,c);}return o;};
  {const G=[];for(let j=0;j<NR;j++){const r=[];for(let i=0;i<NA;i++){const k=(j*NA+i)*3;r.push([cr[k],cr[k+1],cr[k+2],j<2?.86:1]);}G.push(r);}parts.push(grid(G,true));}
  const pip=[],NU=64;for(const[s,o,a0]of[[1,.0170,-.46],[-1,.0085,-.46]]){/* s=1(입은 사람 왼쪽)이 위에 겹친다 */const G=[],hs=[-.10,0,.12,.3,.5,.7,.86,.95,1];for(const h of hs){const r=[];for(let i=0;i<=NU;i++){const a=a0+(P2+.02-a0)*i/NU,e=Math.max(.004,eh(a));r.push(h<0?pt(s*a,.004,-.020).concat(.62)/* 안으로 접힌 밑단 */:pt(s*a,h*e,o*(1-.35*h*h),.80).concat(h<.05?.9:1));}G.push(r);}const g=grid(G);if(s<0)for(let t=0;t<g.f.length;t+=3){const q=g.f[t+1];g.f[t+1]=g.f[t+2];g.f[t+2]=q;}parts.push(g);
   /* 색 줄: 옆판 윗선을 따라가는 둥근 줄. 밑에 깔린 쪽은 겹친 자리에서 끝난다 */const T=[],n=72,b0=s>0?a0:.01;for(let i=0;i<=n;i++){const a=b0+(P2+.03-b0)*i/n;T.push(pt(s*a,Math.max(.004,eh(a)),o*.65+.002,.80));}pip.push(T);}
  const tube=T=>{const G=[],M=8,R=.0100,V=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],un=v=>{const l=Math.hypot(...v)||1;return v.map(x=>x/l);},X=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];T.forEach((p,i)=>{const t=un(V(T[Math.min(T.length-1,i+1)],T[Math.max(0,i-1)])),u=un(X(t,[p[0],0,p[2]])),w=X(t,u),e=i===0||i===T.length-1?.3:1,r=[];for(let k=0;k<M;k++){const c=Math.cos(k/M*2*P2)*R*e,s=Math.sin(k/M*2*P2)*R*e;r.push([p[0]+u[0]*c+w[0]*s,p[1]+u[1]*c+w[1]*s,p[2]+u[2]*c+w[2]*s]);}G.push(r);});return grid(G,true);};
  const pp={p:[],f:[]};for(const T of pip){const g=tube(T),b=pp.p.length/3;pp.p.push(...g.p);for(const q of g.f)pp.f.push(q+b);}
  return{parts,cr:{p:cr,NR,NA},top:top(0),pip:pp};},
 /* 줄 색: 어두운 모자엔 밝은 줄, 밝은 모자엔 남색 줄 */jcapPip=h=>{const c=new THREE.Color(h||'#fbf9f3');return Math.pow(c.r*.3+c.g*.59+c.b*.11,1/2.2)<.55?'#f4f1e8':'#2c3550';};
