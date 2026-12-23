import re
f='/home/claude/float/tools/3d/char/char.js';s=open('/home/claude/new/game/char_orig.js',encoding='utf-8').read()
def R(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:80];assert n==0 or s.count(a)==n,(s.count(a),a[:80]);s=s.replace(a,b)
# 뼈
R("IV=PK.bones.map(b=>","N1=PK.n1||null,PB=N1?N1.bones:PK.bones,IV=PB.map(b=>")
R("const mkBones=()=>{const L=PK.bones.map((b,i)=>{const o=new THREE.Bone();o.name=BN[i];const pp=b.p>=0?PK.bones[b.p].o:[0,0,0];","const mkBones=()=>{const L=PB.map((b,i)=>{const o=new THREE.Bone();o.name=BN[i];const pp=b.p>=0?PB[b.p].o:[0,0,0];")
R("const HO=PK.bones.find(b=>b.n==='head').o","const HO=PB.find(b=>b.n==='head').o")
# 무늬 셰이더는 옛 자리(op)로 계산한다
R("attribute float part;varying float vPart;varying vec3 vRp;","attribute float part;'+RPD+'varying float vPart;varying vec3 vRp;");R("vRp=position;vPart=part;","vRp='+RP+';vPart=part;")
R("'#include <common>\\nvarying vec3 vVR;').replace('#include <begin_vertex>','#include <begin_vertex>\\nvVR=position;')","'#include <common>\\n'+RPD+'varying vec3 vVR;').replace('#include <begin_vertex>','#include <begin_vertex>\\nvVR='+RP+';')")
R("const dqs=sh=>{","const RPD=PK.n1?'attribute vec3 op;\\n':'',RP=PK.n1?'op':'position';/* N1: 무늬·솔기 선은 옛 몸에서 만든 자리(op)로 그린다 */\nconst dqs=sh=>{")
n1=open('/home/claude/new/game/n1.js',encoding='utf-8').read()
R(" /* 틀: 뼈 + 몸(뼈대 메시).",n1+" /* 틀: 뼈 + 몸(뼈대 메시).")
R("const FG=new THREE.BufferGeometry();FG.setAttribute('position',new THREE.BufferAttribute(P16(PK.quad?PK.quad.fv:PK.face.v),3));FG.setAttribute('normal',new THREE.BufferAttribute(N8(PK.quad?PK.quad.fn:PK.face.n),3));","const FG=new THREE.BufferGeometry();FG.setAttribute('position',new THREE.BufferAttribute(P16(N1?N1.face.p:PK.quad?PK.quad.fv:PK.face.v),3));FG.setAttribute('normal',new THREE.BufferAttribute(N8(N1?N1.face.n:PK.quad?PK.quad.fn:PK.face.n),3));")
R("body=new THREE.SkinnedMesh(bodyG,bodyMat({}))","body=new THREE.SkinnedMesh(n1Body('없음/없음')||bodyG,bodyMat({}))")
# 입히기
R("body.geometry=legSh(bodyGeoQ(key+(z.shoe===false?'':(z.shoe==='sl'||z.shoe==='sd')?'|o':'|s')));","{const bk=key+(z.shoe===false?'':(z.shoe==='sl'||z.shoe==='sd')?'|o':'|s');body.geometry=n1Body(bk)||legSh(bodyGeoQ(bk));}")
R("new THREE.SkinnedMesh(legSh(g),pj?","new THREE.SkinnedMesh(n1W(legSh(g),bt?0:undefined,{top:M.name==='티',tk:k,cr:kind===1&&!/조거|트레이닝/.test(key),lg:/긴팔/.test(key),str:kind===1&&/슬랙스|진$/.test(key)}),pj?")
R("new THREE.SkinnedMesh(legSh(vestGeo()),vestMat","new THREE.SkinnedMesh(n1W(legSh(vestGeo())),vestMat")
R("new THREE.SkinnedMesh(SHK(z)==='sd'&&O.m.some(k=>QP(k)&&longP(k))?sdIn():shoeGeo(SHK(z)),shoeMat","new THREE.SkinnedMesh(n1W(SHK(z)==='sd'&&O.m.some(k=>QP(k)&&longP(k))?sdIn():shoeGeo(SHK(z)),1),shoeMat")
R("return {pitFx,headW,","return {n1:N1,n1Fix,pitFx:N1?n1Rig:pitFx,headW:N1?n1Head:headW,")
R("torso:(y,th)=>torsoSec().Rf(y,th)","torso:N1?n1Torso:(y,th)=>torsoSec().Rf(y,th)")
open(f,'w',encoding='utf-8').write(s)
