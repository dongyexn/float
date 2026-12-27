/* ================= 우산(2026-12-27) =================
   비 오는 날 주민 60%와 내 캐릭터가 쓴다. 비가 오면 꺼내서 앞으로 뻗어 펴고 머리 위로 올리고, 그치면 앞으로 내려 접은 뒤 잠깐 옆에 들고 다니다 넣는다. 내 캐릭터는 동작 창의 '우산'으로 언제든 편다/접는다.
   모양: 접힘 f(0 폄 → 1 접음)마다 한 벌씩 미리 만들어 바꿔 끼운다(모두 함께 쓴다). 살은 길이를 지킨 채 꼭지에서 아래로 꺾이고, 살 사이 천은 안으로 처졌다가 자루에 돌돌 말린다. 자루는 접으면서 짧아진다(접이식 — 긴 채로 접으면 키만 하다)
   흐름: q = 0 없음 · 1 옆에 들기 · 2 앞으로 뻗기 · 3 머리 위. 언제 바뀌어도 지금 자리에서 이어진다 */
const UMC=['#e85d5d','#4a90d9','#f2c94c','#6fbf73','#9b7fd1','#40434b','#f2efe8','#f08a4b'];
const rgOf=p=>{if(p.rg===undefined){const i=PPL?PPL.P.indexOf(p):0,R=pRnd((typeof META!=='undefined'&&META?META.cur:'')+'|rain|'+i),r=R();p.rg=p.monk||r<.6?'umb':'';p.umc=UMC[Math.floor(R()*UMC.length)];}return p.rg;};
/* 자루는 늘 천 한가운데. L 손잡이에서 꼭대기까지, D 천 깊이, R 천 반지름, k 접었을 때 길이 배율.
   손 자리 h = ikArm 값(머리가 어깨보다 세 배 넓어 머리 위로 들 때는 손을 오른쪽 앞 45도로 내밀고 자루를 바깥으로 5도만 눕힌다), g = 손잡이에서 쥔 자리까지, d = 자루 방향(없으면 tx·tz로 눕힌 방향) */
const UMA={h:[.380,.500,.380,.6,-1,-.3,1.85],tx:.045,tz:.085,L:1.24,D:.42,R:.90,k:.42,
 front:{h:[.125,.425,.420,.7,-1,-.2,2.05],g:.05,d:[.26,.52,.86],up:.85/* 펼 때는 더 위로: 천이 땅에 닿지 않게 */},side:{h:[.270,.385,.130,.6,-.5,-1,1.12],g:-.03,gx:.018/* 갈고리가 휘기 시작하는 자리를 쥔다 */,d:[-.05,-.53,.85]/* 손잡이를 쥐고 끝을 앞 아래로 늘어뜨린다. 다리가 짧아 곧게 늘어뜨리면 땅에 끌린다 */},
 lh:.165/* 접고 펼 때 거드는 왼손: 오른손에서 자루를 따라 이만큼 위 */};
const UMN=16,UMO=2/* 펼 때 살짝 더 젖혀지는 단계 수 */,UMF=[],UMM=new Map();
const umGeo=i=>{let G=UMF[i+UMO];if(G)return G;const f=i/UMN,cl=Math.max(0,f),ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x);},mix=(a,b,t)=>a+(b-a)*t;
 const NP=8,SG=8,M=NP*SG,RW=12,W1=1.42,L=UMA.L*mix(1,UMA.k+.02,ss(.45,1,cl)),kl=mix(1,UMA.k,ss(.45,1,cl)),pos=[],idx=[],col=[],rib=[],rr=[0],yy=[0];
 /* 살 하나의 옆모습: 펼친 곡선의 마디 길이는 그대로 두고 꺾인 각만 자루 쪽으로 */
 {const Ro=u=>UMA.R*Math.sin(u*W1)/Math.sin(W1),Yo=u=>-UMA.D*(1-Math.cos(u*W1))/(1-Math.cos(W1)),fc=1.478;let r=0,y=0;for(let j=1;j<=RW;j++){const dr=Ro(j/RW)-Ro((j-1)/RW),dy=Yo(j/RW)-Yo((j-1)/RW),s=Math.hypot(dr,dy)*kl,a0=Math.atan2(-dy,dr),a=mix(a0,fc,f);r+=s*Math.cos(a);y-=s*Math.sin(a);rr.push(r);yy.push(y);}}
 const sg=.46*ss(.05,.60,cl),wr=ss(.55,1,cl),op=1-ss(0,.35,cl),tw=1.15*wr;
 for(let j=0;j<=RW;j++)for(let q=0;q<M;q++){const u=j/RW,g=(q%SG)/SG,s=4*g*(1-g),saw=g<.72?g/.72:(1-g)/.28,a=q/M*Math.PI*2+tw*u;
  let R=rr[j]*mix((1-.035*s*u*u*op)*(1-sg*s*Math.min(1,u*2.2)),1,wr);if(wr>0){const Rc=.017+.052*Math.pow(u,.8)*(1-.16*ss(.72,.80,u)*(1-ss(.84,.94,u)))/* 묶은 자리는 잘록 */;R=mix(R,Rc*(.88+.24*saw*Math.min(1,u*5)*(1-.6*ss(.72,.78,u)*(1-ss(.82,.90,u)))),wr);}
  const y=L+yy[j]+(-.012*s*Math.sin(u*Math.PI*.8)+.012*s*u**4)*op-.055*s*u*u*sg*2*(1-wr)-.030*saw*wr*u**6;pos.push(R*Math.sin(a),y,R*Math.cos(a));
  const c=(q%SG?1:.90)*(j===RW?.88:1)*(1-.16*wr*(1-saw));col.push(c,c,c);if(!(q%SG))(rib[q/SG]||(rib[q/SG]=[])).push([R*Math.sin(a),y-.012*(1-wr),R*Math.cos(a)]);}
 for(let j=0;j<RW;j++)for(let q=0;q<M;q++){const a=j*M+q,b=j*M+(q+1)%M,c=b+M,d=a+M;idx.push(a,c,b,a,d,c);}
 const cg=new THREE.BufferGeometry();cg.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));cg.setAttribute('color',new THREE.Float32BufferAttribute(col,3));cg.setIndex(idx);cg.computeVertexNormals();
 /* 대·손잡이·살은 천 색을 타지 않는 둘째 재질: 은빛 대, 나무 갈고리 손잡이, 살 여덟과 끝의 방울, 접은 뒤 묶는 띠 */const H=new THREE.Group(),ad=(m,x=0,y=0,z=0)=>{m.position.set(x,y,z);H.add(m);return m;},W_=0xb98457,SV=0xdfe5e8;ad(pR([[0,.09],[.018,.09],[.016,L-.02],[0,L-.01]],SV,12,.004,.35));ad(pT([[-.140,.045,0],[-.137,-.005,0],[-.112,-.055,0],[-.070,-.074,0],[-.028,-.055,0],[-.003,-.005,0],[0,.05,0],[0,.115,0]],.027,W_,26,.35));ad(pE(.027,1,1,1,W_,.35,10,8),-.140,.047,0);ad(pR([[0,.110],[.0285,.110],[.0285,.128],[.019,.136],[0,.136]],0xf0c65a,14,.004,.35));ad(pR([[0,-.03],[.045,-.025],[.030,0],[.016,.01],[.013,.065],[0,.075]],SV,14,.006,.35),0,L,0);
 /* 미끄러지는 고리(펼치면 위, 접으면 손잡이 쪽) */ad(pR([[0,-.022],[.030,-.022],[.034,-.012],[.027,.018],[0,.018]],0x8b949c,14,.005,.35),0,mix(L-.34,.165,cl),0);
 for(const q of rib){if(wr<.9)ad(pT(q.filter((_,j)=>j%3===0&&j),.0055,SV,6,.35));ad(pE(.013,1,1,1,0xfffaf0,.35,7,5),q[RW][0],q[RW][1]+.008,q[RW][2]);}
 if(i===UMN){const y=L+yy[RW]*.79;ad(pR([[.054,-.014],[.0625,-.011],[.0625,.011],[.054,.014]],0xfffaf0,20,.003,.5),0,y,0);ad(pE(.011,1,1,.6,0xf0c65a,.35,8,6),0,y,.063);}
 prBake(H);const A=cg.attributes,hs=H.children.map(m=>m.geometry),n=[pos.length/3];G=new THREE.BufferGeometry();for(const k of['position','normal','color']){const P=[A[k].array,...hs.map(g=>g.attributes[k].array)],C=new Float32Array(P.reduce((s,x)=>s+x.length,0));let o=0;for(const x of P){C.set(x,o);o+=x.length;}G.setAttribute(k,new THREE.BufferAttribute(C,3));}
 const I=idx.slice();let b=n[0];for(const g of hs){for(const v of g.index.array)I.push(v+b);b+=g.attributes.position.count;}G.setIndex(I);G.addGroup(0,idx.length,0);G.addGroup(idx.length,I.length-idx.length,1);UMF[i+UMO]=G;return G;};
const umMat=c=>{let m=UMM.get(c);if(!m){m=new THREE.MeshStandardMaterial({vertexColors:true,color:c,emissive:new THREE.Color(c).multiplyScalar(.1),roughness:.55,metalness:0,side:THREE.DoubleSide});m.userData.keep=1;UMM.set(c,m);}return m;};
const umQt=[new THREE.Quaternion(),new THREE.Quaternion(),new THREE.Quaternion(),new THREE.Quaternion(),new THREE.Quaternion(),new THREE.Quaternion()],umV=[new THREE.Vector3(),new THREE.Vector3(),new THREE.Vector3()];
/* 지금 우산이 필요한가 */const umNeed=p=>{const r=rgOf(p)==='umb',w=ENV.wx==='rain';if(p.umX!==w){p.umX=w;p.umW=undefined;}/* 날씨가 바뀌면 손으로 편 것은 잊는다 */return p.umW===undefined?w&&r:p.umW;};
/* 내 캐릭터: 펴고 접기 */const umTog=p=>{const on=umNeed(p);p.umW=!on;need=true;return p.umW;};
const umOff=o=>{const u=o.um;if(!u||!u.visible)return;u.visible=false;/* 늘여 둔 팔을 제 길이로 */for(const s of['R','L'])if(!o.act){o.B['forearm'+s].b.position.copy(o.B['forearm'+s].p0);o.B['upper_arm'+s].b.userData.free=false;}};
/* 흐름만 나아간다(팔은 umArm이 다른 동작 뒤에 놓는다). hard = 물속·벽 타기·들렸을 때처럼 곧바로 치울 때, stow = 접으면 들고 다니지 않고 바로 넣을 때 → 우산이 보이면 참 */
const umTick=(o,p,hard,stow)=>{const n=window.__WVT??UT.value;let S=o.us;const on=!hard&&umNeed(p);if(!S||n-S.u>.6||n<S.u||hard){/* 안 보이던 사이 바뀐 것은 이어 그리지 않는다 */S=o.us={q:on?3:0,x:on?1:0,u:n,on,w:0,c:0,op:on};o.umk=on;if(!on)umOff(o);return on;}
 const dt=Math.min(.1,n-S.u);S.u=n;if(S.on!==on){S.on=on;S.w=S.q>0&&S.q<3||p===CTL?.05:.2+p.r*1.6;/* 다 같이 한꺼번에 펴지 않게 */}if(S.w>0){S.w-=dt;if(S.w>0)return S.q>0;}
 if(on){S.op=true;if(S.q<2)S.q=Math.min(2,S.q+dt/(S.q<1?.16:.34));else{if(S.x<1){if(S.x===0&&p===CTL&&SND)SND.fx('cloth',1.3,.7);S.x=Math.min(1,S.x+dt/.30);}if(S.x>.45)S.q=Math.min(3,S.q+dt/.46);}S.c=stow?0:p===CTL?9:8+p.r*12;}
 else if(S.q>0){if(S.op){S.op=false;}if(S.q>2){S.q=Math.max(2,S.q-dt/.50);if(S.q<2.3&&S.x>0)S.x=Math.max(0,S.x-dt/.52);if(S.q===2&&S.x>0)S.q=2.0001;}else if(S.x>0)S.x=Math.max(0,S.x-dt/.52);else if(S.q>1)S.q=Math.max(1,S.q-dt/.42);else{if(stow)S.c=0;S.c-=dt;if(S.c<=0||S.q<1)S.q=Math.max(0,S.q-dt/.22);}}
 S.o=Math.min(1,Math.max(0,(S.o===undefined?+on:S.o)+(on?dt:-dt)/.22));if(S.q<3||S.x<1)need=true;o.umk=S.q>0;if(!o.umk)umOff(o);return o.umk;};
const umArm=(o,p)=>{const S=o.us;let u=o.um;if(!S||S.q<=0)return;if(!u){const hb=o.B.handR&&o.B.handR.b||o.g.getObjectByName('handR');if(!hb)return;u=new THREE.Mesh(umGeo(0),[umMat(p.umc||UMC[0]),prM(.35)]);u.name='umb01';u.frustumCulled=false;u.userData.keep=1;u.raycast=()=>{};hb.add(u);o.um=u;const D=u.userData;D.sc=o.g.getWorldScale(umV[0]).x/hb.getWorldScale(umV[1]).x;}
 u.visible=true;const A=UMA,x=S.x,f=S.on?1-(()=>{const t=x-1,c=1.9;return 1+(c+1)*t*t*t+c*t*t;})()/* 팡: 살짝 넘쳤다 돌아온다 */:1-es(x);u.geometry=umGeo(Math.max(-UMO,Math.min(UMN,Math.round(f*UMN))));
 const q=S.q,up=q>2?es(q-2):0,fr=q>2?1:q>1?es(q-1):0,w=q<1?es(q):1,[qo,qf,qs,qa,qb,qc]=umQt,U=o.B.upper_armR.b,F=o.B.forearmR.b;
 const h=A.side.h.map((v,i)=>{const a=v+(A.front.h[i]-v)*fr;return a+(A.h[i]-a)*up;});if(fr<1){/* 들고 걸을 때 팔이 조금 흔들린다 */const m=(1-fr)*Math.min(1,p.mv||0);h[2]+=.045*m*Math.sin(p.ph||0);}
 if(w<1){qa.copy(U.quaternion);qb.copy(F.quaternion);}ikArm(o,'R',...h);if(w<1){U.quaternion.slerp(qa,1-w);F.quaternion.slerp(qb,1-w);}
 /* 기울기는 매번 지금 손 방향에서 잰다(한 번만 재면 몸을 숙이거나 걸을 때 우산이 눕는다) */const hb=u.parent;hb.updateWorldMatrix(true,false);const dir=(Q,d)=>Q.setFromUnitVectors(_Y,umV[0].set(d[0],d[1],d[2]).normalize());{const m=.075*Math.min(1,p.mv||0)*Math.sin(p.ph||0);dir(qs,[A.side.d[0],A.side.d[1]+m*.6,A.side.d[2]+m]);}/* 걸음에 맞춰 끝이 살짝 흔들린다 */const lo=A.front.d[1]*Math.pow(x,1.3)+.04*(1-x),oo=S.o===undefined?+S.on:S.o;dir(qf,[A.front.d[0],lo+(A.front.up-lo)*es(oo)*Math.min(1,.16+x*1.5)/* 접힐수록 끝을 내린다: 천이 얼굴을 스치지 않게 */,A.front.d[2]]);qo.setFromEuler(new THREE.Euler(A.tx,0,A.tz));qc.copy(qs).slerp(qf,fr).slerp(qo,up);
 u.quaternion.copy(hb.getWorldQuaternion(qa).invert()).multiply(o.g.getWorldQuaternion(qb)).multiply(qc);const k=u.userData.sc*(w<1?.25+.75*w:1),hat=p.cz&&p.cz.hat&&p.cz.hat!=='없음'?1+.13*up/* 모자가 천에 걸리지 않게 조금 높이 */:1,g=A.side.g+(A.front.g-A.side.g)*fr;u.scale.set(k,k*hat,k);
 u.position.copy(hb.position).normalize().multiplyScalar(.0585)/* 손목 → 주먹 한가운데 */.add(umV[0].set(A.side.gx*(1-fr),-g,0).multiplyScalar(w<1?.25+.75*w:1).applyQuaternion(u.quaternion));
 /* 접고 펼 때 왼손이 자루를 함께 쥔다 */const lw=o.act||p.pat>0?0:es(Math.min(1,(3-q)/.45))*es(Math.min(1,Math.max(0,(q-1.45)/.5)));if(lw>0){const UL=o.B.upper_armL.b,FL=o.B.forearmL.b;qa.copy(UL.quaternion);qb.copy(FL.quaternion);const c=o.g.worldToLocal(hb.localToWorld(umV[1].copy(hb.position).normalize().multiplyScalar(.0585))),d=umV[2].set(0,1,0).applyQuaternion(qc);c.addScaledVector(d,A.lh+.05*x);ikArm(o,'L',c.x,c.y,c.z,.7,-1,-.2,1+.7*lw);if(lw<1){UL.quaternion.slerp(qa,1-lw);FL.quaternion.slerp(qb,1-lw);}}
 else if(q<3&&!o.act)o.B.forearmL.b.position.copy(o.B.forearmL.p0);};
