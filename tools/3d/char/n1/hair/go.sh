cd /home/claude/new/hair && python3 style.py && python3 put.py && cd .. && timeout 100 python3 zs.py hair/o.png "$(cat hair/${1:-v8.json})" 4
