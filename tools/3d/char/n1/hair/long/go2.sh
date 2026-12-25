python3 long.py >/tmp/long.log 2>&1 || { tail -4 /tmp/long.log | cut -c1-300; exit 1; }
tail -1 /tmp/long.log | cut -c1-200; python3 ../bob/reg.py long 긴생머리 && python3 ../game/hput2.py long; cd /home/claude/float/tools/3d && python3 tcli.py --reload | tail -1
