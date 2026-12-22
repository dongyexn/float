cd /home/claude/new/hair; for k in "perm hair" "dandy hair2" "bob hair3"; do set -- $k; OUT=/tmp/$1.npz RING=99 python3 $1.py; python3 put.py /tmp/$1.npz $2; done
cat > v9.json <<'J'
[[{"mv":"stand","ry":0,"rx":0.0,"dress":true,"head":"hair","hs":"hair","face":"F12"},0,[0,0.978,0],0.5],[{"ry":-1.5708},0,[0,0.978,0],0.5],[{"ry":3.14159},0,[0,0.978,0],0.5],[{"ry":-0.7,"rx":0.1},0,[0,0.978,0],0.52],[{"hs":"hair2","ry":0,"rx":0},0,[0,0.978,0],0.5],[{"ry":-1.5708},0,[0,0.978,0],0.5],[{"ry":3.14159},0,[0,0.978,0],0.5],[{"ry":-0.7,"rx":0.1},0,[0,0.978,0],0.52],[{"hs":"hair3","ry":0,"rx":0},0,[0,0.978,0],0.5],[{"ry":-1.5708},0,[0,0.978,0],0.5],[{"ry":3.14159},0,[0,0.978,0],0.5],[{"ry":-0.7,"rx":0.1},0,[0,0.978,0],0.52]]
J
cd .. && timeout 170 python3 zs.py hair/o9.png "$(cat hair/v9.json)" 4; ls -la index.html
