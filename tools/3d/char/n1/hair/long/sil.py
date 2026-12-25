# 정수리 윤곽의 검은 띠 확인: 뒤·비스듬·앞 낮은 각도 → /tmp/sil.png
import sys;sys.path.insert(0,'/home/claude/new/game')
from gs import go
B="hc:'#523629',top:'반팔티',body:'#3d5a8a',hr:5,fk:54,bt:'fem'"
S=["{%s,hh:.12,f:[0,.94],ry:%s,cam:[0,%s,4]}"%(B,a,c) for a,c in((3.1416,.05),(-.9,.35),(2.2,.3),(0,.05))]
go(S,'/tmp/x.png',4,600);go(S,'/tmp/sil.png',4,600)
