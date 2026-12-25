# 단발만 다시: 모양 → 등록 → 게임 데이터 → 시험 서버
cd /home/claude/new/bob; python3 bob.py >/tmp/bob.log 2>&1 || { tail -4 /tmp/bob.log; exit 1; }; tail -1 /tmp/bob.log | cut -c1-200; python3 reg.py && python3 ../game/hput2.py bob; cd /home/claude/float/tools/3d && python3 tcli.py --reload | tail -1
