# 게임 화면 코드(play/*.js)를 다루는 도구. 조각들은 이름 순서로 그냥 이어 붙여 한 덩어리로 돈다(import·export 없음, 변수 이름을 같이 쓴다).
#   python3 tools/3d/parts.py join OUT.js                 조각을 한 파일로
#   python3 tools/3d/parts.py port MINE.js BASE.js        예전 play_game.js(통짜)를 고치던 작업을 조각으로 옮긴다: MINE=내가 고친 것, BASE=고치기 시작한 때의 것. 겹치면 표시(<<<<<<<)를 남긴다
import glob,os,subprocess,sys,tempfile
D=os.path.dirname(os.path.abspath(__file__))
def files():return sorted(glob.glob(D+'/play/*.js'))
def text():return ''.join(open(f,encoding='utf-8',newline='').read() for f in files())
def port(mine,base):
    F=files();head=[open(f,encoding='utf-8').readline() for f in F];t=tempfile.mktemp('.js');open(t,'w',encoding='utf-8',newline='').write(text())
    # 줄이 길어 줄 단위로 겹치는 일이 잦다 → 겹친 곳은 표시로 남기고 사람이(클로드가) 고른다
    n=subprocess.run(['git','merge-file','-L','지금 본편','-L','시작','-L','내 것',t,base,mine]).returncode
    s=open(t,encoding='utf-8',newline='').read();at=[0]
    for h in head[1:]:
        assert s.count(h)==1,'조각 첫 줄을 못 찾음: '+h[:60]
        at.append(s.index(h))
    at.append(len(s))
    for f,a,b in zip(F,at,at[1:]):open(f,'w',encoding='utf-8',newline='').write(s[a:b])
    print('옮김, 겹친 곳',n)
if __name__=='__main__':
    if sys.argv[1]=='join':open(sys.argv[2],'w',encoding='utf-8',newline='').write(text())
    elif sys.argv[1]=='port':port(sys.argv[2],sys.argv[3])
