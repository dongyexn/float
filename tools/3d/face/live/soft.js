/* 얼굴 그림을 게임 텍스처로 굽기 + 은은하게(2026-12-26). k 0 = 벡터 그대로, 1 = 기본, 1.6 = 아주 은은
   선 끝을 풀고(번짐) · 선 둘레 살에 붉은 기가 스미고(물듦) · 가장 짙은 색을 살빛 쪽으로 조금 올리고 · 살의 명암이 비치게 조금 투명하게 */
(()=>{const W=1024,H=768,N=W*H,Q=4,w=W/Q,h=H/Q,cv=document.createElement('canvas');cv.width=W;cv.height=H;const cx=cv.getContext('2d',{willReadFrequently:true}),T=new Float32Array(N*4);
const SK=[222,138,110],WM=[168,104,84];/* 스미는 색 · 짙은 색이 향하는 색 */
/* [1,2,1] 가우스: 한 번에 분산 .5, a로 섞어 세기를 이어지게 */
const bl=(P,w,h,n)=>{for(;n>0;n--){const a=Math.min(1,n),c=1-a*.5,s=a*.25,R=w*4;for(let y=0;y<h;y++){const o=y*R;for(let i=0;i<4;i++){let p=P[o+i],q=p;for(let x=o+i,e=o+R;x<e;x+=4){const t=x+4<e?P[x+4]:q;P[x]=q*c+(p+t)*s;p=q;q=t;}}}
 for(let x=0;x<R;x++){let p=P[x],q=p;for(let y=x,e=R*h;y<e;y+=R){const t=y+R<e?P[y+R]:q;P[y]=q*c+(p+t)*s;p=q;q=t;}}}};
window.FACETEX={W,H,soft:.5/* 2026-12-26 사용자: 또렷(0)과 은은(1)의 중간 */,bake(img,k=this.soft){cx.clearRect(0,0,W,H);cx.drawImage(img,0,0,W,H);const D=cx.getImageData(0,0,W,H).data,P=T,O=new Uint8Array(N*4);for(let i=0;i<N*4;i+=4){const a=D[i+3]/255;P[i]=D[i]*a;P[i+1]=D[i+1]*a;P[i+2]=D[i+2]*a;P[i+3]=a;}
 /* 넓은 번짐(1/4 크기) */const L=new Float32Array(w*h*4);for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=(y*W+x)*4,j=((y>>2)*w+(x>>2))*4;for(let c=0;c<4;c++)L[j+c]+=P[i+c]/16;}
 bl(L,w,h,6);const F=L.slice();bl(F,w,h,60);/* 투명한 곳에 채울 색(밉맵 테두리 방지) */
 if(k>0)bl(P,W,H,k*3);
 const ha=.34*k,al=1-.09*k,up=.27*k,ds=.03*k;for(let y=0;y<H;y++){const v=Math.min(h-1.001,Math.max(0,(y+.5)/Q-.5)),y0=v|0,fy=v-y0;for(let x=0;x<W;x++){const u=Math.min(w-1.001,Math.max(0,(x+.5)/Q-.5)),x0=u|0,fx=u-x0,i=(y*W+x)*4,j=(y0*w+x0)*4,g=c=>(L[j+c]*(1-fx)+L[j+4+c]*fx)*(1-fy)+(L[j+w*4+c]*(1-fx)+L[j+w*4+4+c]*fx)*fy;
  let a=P[i+3],r,G,b;if(a>.002){r=P[i]/a;G=P[i+1]/a;b=P[i+2]/a;}else{const f=((y>>2)*w+(x>>2))*4,q=F[f+3]||1e-6;r=F[f]/q;G=F[f+1]/q;b=F[f+2]/q;a=0;}
  if(k>0){const l=(r*.3+G*.59+b*.11),d=Math.max(0,1-l/170),t=up*d,q=Math.max(0,Math.min(1,Math.max(b-r,G-r)/22)),z=(112-l)*q,p=1-q;/* 푸른·초록 눈은 제 색 그대로 밝히기만 */r+=(WM[0]*p+(r+z)*q-r)*t;G+=(WM[1]*p+(G+z)*q-G)*t;b+=(WM[2]*p+(b+z)*q-b)*t;r+=(l-r)*ds;G+=(l-G)*ds;b+=(l-b)*ds;
   a*=al;const m=g(3),ink=m>.001?1-Math.min(1,(g(0)*.3+g(1)*.59+g(2)*.11)/m/235):0,e=ha*m*(.35+.65*ink)*(1-a),o=a+e;if(o>.001){r=(r*a+SK[0]*e)/o;G=(G*a+SK[1]*e)/o;b=(b*a+SK[2]*e)/o;a=o;}}
  const z=((H-1-y)*W+x)*4;O[z]=r;O[z+1]=G;O[z+2]=b;O[z+3]=a*255+.5;}}return O;}};
})();
