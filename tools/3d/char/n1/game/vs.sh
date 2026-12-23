# vs.sh 번호 'JSON' : 시안 하나를 만들어 찍는다
R=/home/claude/float/tools/3d; JV="$2" OUT=/tmp/v$1.json python3 pack.py | grep "목 살\|rror"; cp /tmp/v$1.json $R/char/n1game.json; (cd $R; python3 tcli.py --reload >/dev/null); python3 jw.py /tmp/jw$1.png >/dev/null
