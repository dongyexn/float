# 바시티 자켓 보기 페이지: python3 char/n2/view/jacket.py <나올 파일> [jacket|denim|blazer|puffer|gown|job](먼저 mkplay.py). 동작 보기(act.py)와 같은 화면에 자켓용 목록만 띄운다
import sys,os,subprocess
H=os.path.dirname(os.path.abspath(__file__));f=sys.argv[1];K=sys.argv[2] if len(sys.argv)>2 else 'jacket';NM={'denim':'데님 자켓','blazer':'블레이저','puffer':'숏패딩 롱패딩','gown':'의사 가운','job':'직업복'}.get(K,'바시티 자켓');subprocess.run([sys.executable,H+'/act.py',f],check=True);s=open(f,encoding='utf-8').read()
for a,b in(('window.__CV="act"','window.__CV="act";window.__VIEW="'+K+'"'),('<title>FLOAT 동작 보기</title>','<title>FLOAT '+NM+'</title>'),('content="FLOAT 주민의 걷기·달리기·앉기·운전과 인사·꾸벅·박수·만세·춤 같은 동작을 돌려 보는 3D 보기 페이지. 옷·신발·머리를 바꾸고, 느리게 재생하거나 멈춰 한 장면씩 넘기고, 끌어서 돌리고 확대해 본다."','content="FLOAT 주민이 입은 '+NM+('를' if K=='blazer' else '을')+' 돌려 보는 3D 보기 페이지. '+('어깨의 흰 띠 폭과 ' if K=='jacket' else '')+'자켓 색, 안에 입은 옷을 바꾸고, 걷기·달리기·만세 같은 동작을 재생하며 끌어서 돌리고 확대해 본다."')):
    assert s.count(a)==1,a[:40];s=s.replace(a,b)
open(f,'w',encoding='utf-8').write(s)
