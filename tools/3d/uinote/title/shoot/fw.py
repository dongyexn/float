# 타이틀 그림을 찍을 때만 play.html을 고친다: 폭포를 둑까지 넓히고(끝 돌을 빼면 틈이 드러난다), nb면 풍차 날개를 뺀다
import sys
p='play.html';s=open(p).read();a="XT=sg=>0/* 섬 끝";assert s.count(a)==1
s=s.replace(a,"XT=sg=>capOK(sg)?(sg>0?.27:.1):0/* 섬 끝")
if sys.argv[1:]==['nb']:
    for a,b in (("for(let k=0;k<4;k++){const R=M4(0,HY,HZ","for(let k=0;k<0;k++){const R=M4(0,HY,HZ"),(" sp('mlS',gc('mlHb'"," if(0)sp('mlS',gc('mlHb'"),(";sp('mlS',sph(1,16,11),M4(0,HY,HZ+.066",";if(0)sp('mlS',sph(1,16,11),M4(0,HY,HZ+.066")):
        assert s.count(a)==1,a;s=s.replace(a,b)
open(p,'w').write(s)
