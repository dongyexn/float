#!/bin/sh
# 사용: sh mkview.sh s01  → s01/view.html, s01/cmp.png, s01/v.png
S=/tmp/claude-0/-home-claude/c78d214b-9fc3-57fb-8e8b-2188ac764626/scratchpad
python3 emb4.py $1/hair.json $1/view.html >/dev/null
sed -i 's#<title>새 헤어 시안 3</title>#<title>헤어 시안 5</title>#; s#<b>새 머리 · 고품질</b>#<b>잎 덩어리 머리 · 고품질</b>#; s#<b>새 머리 · 게임용</b>#<b>잎 덩어리 머리 · 게임용</b>#; s#\#6b4a35#\#7a5040#g' $1/view.html
python3 cmp.py $1/hair.json $1/cmp.png '#b47c64' $1/sheet.png
timeout 280 node $S/vshot.js $S/t3/node_modules/three $1/view.html $1/v 1
python3 -c "
from PIL import Image
ims=[Image.open('$1/v_'+k+'.png').crop((240,80,1040,780)) for k in 'qfsb'];o=Image.new('RGB',(1600,1400))
for i,im in enumerate(ims):o.paste(im,((i%2)*800,(i//2)*700))
o.resize((1200,1050)).save('$1/v.png')"
