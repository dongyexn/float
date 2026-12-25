rm -f /tmp/jw.png
bash vs.sh 1 '{"F":1.0,"U":0.03,"S":0.022,"D":0.012,"K":0.165}'
bash vs.sh 2 '{"F":0.35,"U":0.03,"S":0.02,"D":0.012,"K":0.165}'
bash vs.sh 3 '{"F":0.9,"U":0.03,"S":0.018,"C":0.034,"D":0.002,"K":0.165}'
bash vs.sh 4 '{"F":0.7,"U":0.035,"S":0.022,"C":0.012,"X":0.13,"D":0.010,"K":0.16}'
bash vs.sh 5 '{"F":0.85,"U":0.034,"S":0.018,"D":0.020,"K":0.175,"T":1.22}'
python3 -c "
from PIL import Image
I=[Image.open('/tmp/jw%d.png'%i).convert('RGB') for i in range(6)]
s=Image.new('RGB',(2160,360*6));[s.paste(a,(0,i*360)) for i,a in enumerate(I)];s.save('/tmp/jw.png')"
