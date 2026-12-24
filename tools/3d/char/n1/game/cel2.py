# 두 단계 살 음영 시험(게임 재질은 안 고침): 완만한 그늘 구간의 면 방향을 '밝은 쪽'과 '그늘 쪽' 둘로만 나눈다
import sys
from gs import go
FX="fx:(T,Z,o)=>{o.g.traverse(m=>{if(m.name!=='chrBody')return;const a=m.material,b=a.clone();b.onBeforeCompile=(s,r)=>{a.onBeforeCompile&&a.onBeforeCompile.call(b,s,r);s.fragmentShader=s.fragmentShader.replace('#include <lights_physical_fragment>','{vec3 up=normalize((viewMatrix*vec4(0.,1.,0.,0.)).xyz);float ny=dot(normal,up);vec3 h=normal-up*ny;float t=smoothstep(-.93,-.83,ny);float y2=mix(-.42,max(ny,-.04-.10*smoothstep(-.3,-.83,ny)),t);normal=normalize(normalize(h+1e-5)*sqrt(max(0.,1.-y2*y2))+up*y2);}\\n#include <lights_physical_fragment>');window.__cel=s.fragmentShader.includes('float y2');};b.customProgramCacheKey=()=>'cel2';m.material=b;});}"
B="hh:.40,f:[0,.68],hc:'#523b30',top:'반팔티',body:'#ece6d8'"
C=["{%s,hr:3,ry:%s,cam:[0,%s,4]"%(B if r<1 else B.replace('[0,.68]','[.035,.68]'),r,c) for r,c in((0,.1),(.6,.1),(1.57,.1),(.75,-.9))]+["{hh:.56,f:[0,.5],hc:'#523b30',top:'반팔티',body:'#3d5a8a',hr:2,ry:.6,cam:[0,.5,4]"]
S=[c+("," + FX if sys.argv[2]=='1' else '')+"}" for c in C]
go(S,'/tmp/x.png',5,420);go(S,sys.argv[1],5,420)
